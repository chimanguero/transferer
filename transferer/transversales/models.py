import uuid

from django.conf import settings
from django.contrib.gis.db import models as gis
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Accion(models.TextChoices):
    ALTA = "alta", "Alta"
    CAMBIO = "cambio", "Cambio"
    BORRADO = "borrado", "Borrado"


class RegistroCambio(models.Model):
    """Quién cambió qué y cuándo (RF10.3, CU-10.03). Solo agregado: un trigger de la
    base impide modificarlo y borrarlo (ADR 0014).

    La entidad se guarda por nombre, sin clave foránea, para registrar cualquier tabla.
    `antes` y `despues` guardan los datos como se muestran; `_ids` guarda las claves de
    sus relaciones, para el historial de cada registro.
    """

    Accion = Accion

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
        help_text="Vacío si lo hizo el sistema.",
    )
    entidad = models.CharField(max_length=60)
    entidad_id = models.CharField(max_length=64)
    accion = models.CharField("acción", max_length=10, choices=Accion)
    antes = models.JSONField(null=True, blank=True)
    despues = models.JSONField("después", null=True, blank=True)
    momento = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-momento"]
        verbose_name = "cambio"
        verbose_name_plural = "registro de cambios"
        indexes = [
            models.Index(fields=["entidad", "entidad_id"]),
            models.Index(fields=["-momento"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(accion__in=Accion.values),
                name="registro_accion_valida",
            ),
        ]

    def __str__(self):
        return f"{self.get_accion_display()} de {self.entidad} {self.entidad_id}"


class TipoAviso(models.TextChoices):
    """Los avisos que dan los otros casos (CU-10.01). Cada caso fija cuándo lo da."""

    LLEGADA_TARDE = "llegada_tarde", "No llegó a la parada a horario"
    DETENIDO = "detenido", "Detenido fuera de una parada"
    VEHICULO_DISTINTO = "vehiculo_distinto", "Turno en un vehículo distinto"
    JORNADA_ABIERTA = "jornada_abierta", "Servicio sin terminar al cerrar la jornada"
    FALLA_DE_TAREA = "falla_de_tarea", "Falla de una tarea automática"
    PRUEBA = "prueba", "Aviso de prueba"


class Destinatario(models.TextChoices):
    MANAGER = "manager", "Manager"
    ADMINISTRADOR = "administrador", "Administrador"


class Aviso(models.Model):
    """Algo de la operación que la manager tiene que atender, o la falla de una tarea
    para el administrador (CU-10.01). Nunca cambia reservas, asignaciones ni servicios
    (R6, R8)."""

    Tipo = TipoAviso
    Destinatario = Destinatario

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tipo = models.CharField(max_length=30, choices=TipoAviso)
    destinatario = models.CharField(max_length=20, choices=Destinatario)
    servicio = models.ForeignKey(
        "despacho.Servicio",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
    )
    vehiculo = models.ForeignKey(
        "catalogos.Vehiculo",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
    )
    chofer = models.ForeignKey(
        "cuentas.Chofer",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
    )
    parada = models.ForeignKey(
        "despacho.Parada",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
    )
    # Dato personal del chofer del turno (R7): solo en el despacho, nunca en la
    # notificación
    posicion = gis.PointField("posición", srid=4326, null=True, blank=True)
    detenido_desde = models.DateTimeField(null=True, blank=True)
    tarea = models.CharField(max_length=80, blank=True)
    error = models.TextField(blank=True)
    detalle = models.CharField(max_length=200, blank=True)
    generado = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-generado"]
        indexes = [models.Index(fields=["destinatario", "generado"])]
        constraints = [
            models.CheckConstraint(
                condition=Q(destinatario__in=Destinatario.values),
                name="aviso_destinatario_valido",
            ),
            models.CheckConstraint(
                condition=Q(tipo__in=TipoAviso.values), name="aviso_tipo_valido"
            ),
        ]

    def __str__(self):
        return self.get_tipo_display()


class SuscripcionNotificaciones(models.Model):
    """La suscripción a Web Push de un celular, atada a su sesión (ADR 0011). Cerrar
    la sesión o desactivar al usuario la corta (CU-10.02)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+"
    )
    sesion = models.CharField("sesión", max_length=40, db_index=True)
    endpoint = models.URLField(max_length=500, unique=True)
    p256dh = models.CharField(max_length=200)
    auth = models.CharField(max_length=100)
    creada = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "suscripción a las notificaciones"
        verbose_name_plural = "suscripciones a las notificaciones"

    def __str__(self):
        return f"{self.usuario} ({self.creada:%d/%m/%Y})"


class EjecucionTarea(models.Model):
    """Cada corrida de una tarea automática, del cron o del servidor (CU-10.05, ADR
    0015). La última copia nocturna correcta es la que se confirma a la tablet."""

    class Resultado(models.TextChoices):
        CORRECTA = "correcta", "Correcta"
        FALLA = "falla", "Falla"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tarea = models.CharField(max_length=80)
    inicio = models.DateTimeField()
    fin = models.DateTimeField(null=True, blank=True)
    resultado = models.CharField(max_length=10, choices=Resultado)
    error = models.TextField(blank=True)

    class Meta:
        ordering = ["-inicio"]
        verbose_name = "ejecución de una tarea"
        verbose_name_plural = "ejecuciones de tareas"
        indexes = [models.Index(fields=["tarea", "-inicio"])]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(resultado__in=["correcta", "falla"]),
                name="ejecucion_resultado_valido",
            ),
        ]

    def __str__(self):
        return f"{self.tarea} {self.inicio:%Y-%m-%d %H:%M} {self.resultado}"
