import uuid

from django.contrib.auth.models import AbstractUser, UserManager
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models import Q
from django.utils.crypto import get_random_string

from transferer.catalogos.models import Vehiculo


class Rol(models.TextChoices):
    """Un rol por usuario, fijo (RF1.8, CU-01.06)."""

    MANAGER = "manager", "Manager"
    DIRECCION = "direccion", "Dirección"
    ADMINISTRADOR = "administrador", "Administrador"
    CHOFER = "chofer", "Chofer"


ROLES_WEB = [Rol.MANAGER, Rol.DIRECCION, Rol.ADMINISTRADOR]


def contrasena_provisional():
    """Doce caracteres sin los que se confunden al dictarlos (0, O, 1, l, I)."""
    letras = "abcdefghjkmnpqrstuvwxyz23456789"
    return "-".join(get_random_string(4, letras) for _ in range(3))


class UsuarioManager(UserManager):
    def create_superuser(self, username, email=None, password=None, **extra):
        extra.update(
            rol=Rol.ADMINISTRADOR, is_superuser=True, contrasena_provisional=False
        )
        return self._create_user(username, email, password, **extra)

    def _create_user(self, username, email, password, **extra):
        # Sin correo (ADR 0021). El panel y los permisos salen del rol.
        extra.pop("is_staff", None)
        extra.pop("is_superuser", None)
        usuario = self.model(username=username, **extra)
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario


class Usuario(AbstractUser):
    """Usuario del sistema: de la web (manager, Dirección, administrador) o chofer."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # Nulo en un chofer, que no ingresa a la web
    username = models.CharField(
        "nombre de usuario",
        max_length=150,
        unique=True,
        null=True,
        blank=True,
        validators=[UnicodeUsernameValidator()],
        error_messages={"unique": "Ya hay un usuario con ese nombre de usuario."},
    )
    nombre = models.CharField(max_length=80)
    apellido = models.CharField(max_length=80)
    rol = models.CharField(max_length=20, choices=Rol)
    contrasena_provisional = models.BooleanField("contraseña provisional", default=True)

    first_name = None
    last_name = None
    email = None

    EMAIL_FIELD = None
    REQUIRED_FIELDS = ["nombre", "apellido"]

    objects = UsuarioManager()

    class Meta:
        ordering = ["apellido", "nombre"]
        verbose_name = "usuario"
        permissions = [
            ("restablecer_contrasena", "Restablecer la contraseña de un usuario")
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(rol__in=Rol.values), name="usuario_rol_valido"
            ),
            models.CheckConstraint(
                condition=Q(rol=Rol.CHOFER, username__isnull=True)
                | (~Q(rol=Rol.CHOFER) & Q(username__isnull=False)),
                name="usuario_nombre_solo_en_la_web",
            ),
        ]

    def __str__(self):
        return self.get_full_name()

    @property
    def is_staff(self):
        """El panel de administración es del administrador (CU-01.06)."""
        return self.rol == Rol.ADMINISTRADOR

    @property
    def is_superuser(self):
        """Sale del rol: un cambio de rol no deja permisos de más (ADR 0021)."""
        return self.rol == Rol.ADMINISTRADOR

    def get_full_name(self):
        return f"{self.nombre} {self.apellido}".strip()

    def get_short_name(self):
        return self.nombre

    def clean(self):
        super().clean()
        if self._deja_sin_administrador():
            raise ValidationError(
                "Tiene que quedar al menos un administrador activo (R26)."
            )

    def _deja_sin_administrador(self):
        era_admin_activo = Usuario.objects.filter(
            pk=self.pk, rol=Rol.ADMINISTRADOR, is_active=True
        ).exists()
        sigue = self.rol == Rol.ADMINISTRADOR and self.is_active
        otros = Usuario.objects.filter(rol=Rol.ADMINISTRADOR, is_active=True).exclude(
            pk=self.pk
        )
        return era_admin_activo and not sigue and not otros.exists()

    def restablecer_contrasena(self):
        """Contraseña provisional nueva (CU-01.04). Cierra sus sesiones abiertas."""
        provisional = contrasena_provisional()
        self.set_password(provisional)
        self.contrasena_provisional = True
        self.save(update_fields=["password", "contrasena_provisional"])
        return provisional

    def restablecer_segundo_paso(self):
        """Quita las llaves y los códigos y cierra sus sesiones (CU-01.08)."""
        from allauth.mfa.models import Authenticator
        from allauth.usersessions.models import UserSession

        with transaction.atomic():
            Authenticator.objects.filter(user=self).delete()
            for sesion in UserSession.objects.filter(user=self):
                sesion.end()


class ChoferManager(models.Manager):
    @transaction.atomic
    def crear(self, nombre, apellido, telefono, vehiculo_habitual=None):
        usuario = Usuario(rol=Rol.CHOFER, nombre=nombre, apellido=apellido)
        usuario.set_unusable_password()
        usuario.contrasena_provisional = False
        usuario.save()
        return self.create(
            usuario=usuario, telefono=telefono, vehiculo_habitual=vehiculo_habitual
        )


class Chofer(models.Model):
    """Datos de un usuario con rol Chofer (CU-01.07). Usa la tablet con su PIN."""

    usuario = models.OneToOneField(
        Usuario,
        on_delete=models.PROTECT,
        primary_key=True,
        limit_choices_to={"rol": Rol.CHOFER},
        related_name="chofer",
    )
    telefono = models.CharField("teléfono", max_length=40)
    vehiculo_habitual = models.ForeignKey(
        Vehiculo,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="choferes_habituales",
        verbose_name="vehículo habitual",
    )
    # Resumen del PIN que elige el chofer en la tablet; nulo hasta elegirlo (ER)
    pin = models.CharField(max_length=128, null=True, blank=True, editable=False)  # noqa: DJ001
    pin_restablecido = models.DateTimeField(null=True, blank=True, editable=False)

    objects = ChoferManager()

    class Meta:
        ordering = ["usuario__apellido", "usuario__nombre"]
        verbose_name_plural = "choferes"

    def __str__(self):
        return str(self.usuario)

    @property
    def activo(self):
        return self.usuario.is_active
