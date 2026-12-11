import uuid

from django.contrib.gis.db import models
from django.core.validators import MinValueValidator
from django.db.models import Case, Q, Value, When

from transferer.configuracion.models import ElementoLista


class Catalogo(models.Model):
    """Datos comunes a los catálogos: identificador y desactivación (RF2.9)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    activo = models.BooleanField(default=True)

    class Meta:
        abstract = True


class TipoCliente(models.TextChoices):
    AGENCIA = "agencia", "Agencia"
    HOTEL = "hotel", "Hotel"
    EMPRESA = "empresa", "Empresa"
    PARTICULAR = "particular", "Particular"


class Pais(models.TextChoices):
    ARGENTINA = "AR", "Argentina"
    CHILE = "CL", "Chile"


class Cliente(Catalogo):
    Tipo = TipoCliente

    nombre = models.CharField(max_length=120)
    tipo = models.CharField(max_length=20, choices=Tipo)
    telefono = models.CharField("teléfono", max_length=40, blank=True)
    email = models.EmailField("correo", blank=True)
    # Datos fiscales (R15)
    documento = models.CharField(max_length=20, blank=True)
    condicion_iva = models.CharField(
        "condición frente al IVA", max_length=40, blank=True
    )

    class Meta:
        ordering = ["nombre"]
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo__in=TipoCliente.values), name="cliente_tipo_valido"
            )
        ]

    def __str__(self):
        return self.nombre


class ContactoQuerySet(models.QuerySet):
    def para_cliente(self, cliente):
        """Primero los contactos del cliente, al elegir el de una reserva (CU-02.04)."""
        return self.annotate(
            del_cliente=Case(When(cliente=cliente, then=Value(0)), default=Value(1))
        ).order_by("del_cliente", "nombre")


class Contacto(Catalogo):
    """Guía o TC que designa una empresa contratante."""

    nombre = models.CharField(max_length=120)
    telefono = models.CharField("teléfono", max_length=40)
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="contactos",
    )

    objects = ContactoQuerySet.as_manager()

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Proveedor(Catalogo):
    """Empresa o chofer independiente al que se tercerizan servicios."""

    nombre = models.CharField(max_length=120)
    telefono = models.CharField("teléfono", max_length=40, blank=True)
    email = models.EmailField("correo", blank=True)

    class Meta:
        ordering = ["nombre"]
        verbose_name_plural = "proveedores"

    def __str__(self):
        return self.nombre


class Lugar(Catalogo):
    Pais = Pais

    nombre = models.CharField(max_length=120)
    tipo = models.ForeignKey(
        ElementoLista,
        on_delete=models.PROTECT,
        limit_choices_to={"lista": ElementoLista.Lista.TIPO_LUGAR},
        related_name="+",
    )
    # Un lugar de Chile hace que la reserva cruce la frontera (R4)
    pais = models.CharField("país", max_length=2, choices=Pais)
    ubicacion = models.PointField("ubicación", srid=4326)

    class Meta:
        ordering = ["nombre"]
        verbose_name_plural = "lugares"
        constraints = [
            models.CheckConstraint(
                condition=Q(pais__in=Pais.values), name="lugar_pais_valido"
            )
        ]

    def __str__(self):
        return self.nombre


class Vehiculo(Catalogo):
    patente = models.CharField(max_length=12, unique=True)
    categoria = models.ForeignKey(
        ElementoLista,
        on_delete=models.PROTECT,
        limit_choices_to={"lista": ElementoLista.Lista.CATEGORIA_VEHICULO},
        related_name="+",
        verbose_name="categoría",
    )
    capacidad = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)], help_text="Pasajeros, sin contar al chofer."
    )

    class Meta:
        ordering = ["patente"]
        verbose_name = "vehículo"
        constraints = [
            models.CheckConstraint(
                condition=Q(capacidad__gt=0), name="vehiculo_capacidad_positiva"
            ),
        ]

    def __str__(self):
        return self.patente


class PeriodoNoDisponible(models.Model):
    """Período en que un vehículo no está disponible (CU-02.06). Se cambia o borra."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vehiculo = models.ForeignKey(
        Vehiculo, on_delete=models.PROTECT, related_name="periodos"
    )
    desde = models.DateTimeField()
    hasta = models.DateTimeField()
    motivo = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["desde"]
        verbose_name = "período no disponible"
        verbose_name_plural = "períodos no disponibles"
        constraints = [
            models.CheckConstraint(
                condition=Q(hasta__gt=models.F("desde")), name="periodo_hasta_despues"
            )
        ]

    def __str__(self):
        return f"{self.vehiculo} no disponible"
