import uuid

from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.utils import timezone
from django.utils.functional import cached_property

from transferer.catalogos.models import Lugar, Proveedor, Vehiculo
from transferer.cuentas.models import Chofer
from transferer.reservas.models import ParteReserva, Pasajero


class EstadoServicio(models.TextChoices):
    """Estado derivado del servicio (estados.md). Iniciado y finalizado llegan con los
    hechos (entrega 3)."""

    BORRADOR = "borrador", "Borrador"
    PLANIFICADO = "planificado", "Planificado"
    PUBLICADO = "publicado", "Publicado"
    CANCELADO = "cancelado", "Cancelado"


class ServicioQuerySet(models.QuerySet):
    def vigentes(self):
        return self.filter(cancelado__isnull=True)

    def superpuestos(self, inicio, fin):
        return self.vigentes().filter(inicio_estimado__lt=fin, fin_estimado__gt=inicio)


class Servicio(models.Model):
    """El movimiento de un vehículo con una o varias reservas (glosario)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    dia = models.DateField("día", editable=False)
    inicio_estimado = models.DateTimeField("inicio estimado")
    fin_estimado = models.DateTimeField("fin estimado")
    vehiculo = models.ForeignKey(
        Vehiculo,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="servicios",
        verbose_name="vehículo",
    )
    chofer = models.ForeignKey(
        Chofer,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="servicios",
    )
    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="servicios",
    )
    en_revision_desde = models.DateTimeField(null=True, blank=True)
    cancelado = models.DateTimeField(null=True, blank=True)
    cancelado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
    )
    motivo_cancelacion = models.CharField(
        "motivo de la cancelación", max_length=200, blank=True
    )

    objects = ServicioQuerySet.as_manager()

    class Meta:
        ordering = ["inicio_estimado"]
        constraints = [
            models.CheckConstraint(
                condition=Q(fin_estimado__gt=F("inicio_estimado")),
                name="servicio_fin_despues_del_inicio",
            ),
            models.CheckConstraint(
                condition=Q(proveedor__isnull=True)
                | Q(vehiculo__isnull=True, chofer__isnull=True),
                name="servicio_tercerizado_sin_vehiculo_ni_chofer",
            ),
            models.CheckConstraint(
                condition=Q(cancelado__isnull=True) | Q(cancelado_por__isnull=False),
                name="servicio_cancelado_con_quien",
            ),
        ]

    def __str__(self):
        inicio = timezone.localtime(self.inicio_estimado)
        fin = timezone.localtime(self.fin_estimado)
        return f"Servicio del {inicio:%d/%m} de {inicio:%H:%M} a {fin:%H:%M}"

    def save(self, *args, **kwargs):
        # Sin viajes nocturnos: el día es siempre la fecha local del inicio
        self.dia = timezone.localdate(self.inicio_estimado)
        if kwargs.get("update_fields") is not None:
            kwargs["update_fields"] = {*kwargs["update_fields"], "dia"}
        super().save(*args, **kwargs)

    @cached_property
    def publicada(self):
        """Su foto en la última versión del día, o None si no está publicado."""
        version = Version.objects.ultima(self.dia)
        return version.foto(self) if version else None

    @property
    def estado(self):
        # Con la cancelación pendiente sigue publicado para las tablets hasta publicarla
        # (CU-04.08, 5A): eso lo marca publicacion.marcar() en cancelacion_pendiente
        if self.cancelado:
            return EstadoServicio.CANCELADO
        if self.publicada is not None:
            return EstadoServicio.PUBLICADO
        if self.completo:
            return EstadoServicio.PLANIFICADO
        return EstadoServicio.BORRADOR

    def get_estado_display(self):
        return EstadoServicio(self.estado).label

    @property
    def completo(self):
        """Tiene vehículo y chofer, o está tercerizado: se puede publicar (2F)."""
        return bool(self.proveedor_id or (self.vehiculo_id and self.chofer_id))


class ParadaQuerySet(models.QuerySet):
    def en_itinerario(self):
        return self.filter(retirada__isnull=True)


class Parada(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    servicio = models.ForeignKey(
        Servicio, on_delete=models.PROTECT, related_name="paradas"
    )
    orden = models.PositiveSmallIntegerField()
    lugar = models.ForeignKey(Lugar, on_delete=models.PROTECT, related_name="+")
    # Una parada que sale del itinerario queda retirada y conserva sus hechos (ER)
    retirada = models.DateTimeField(null=True, blank=True)

    objects = ParadaQuerySet.as_manager()

    class Meta:
        ordering = ["orden"]
        constraints = [
            models.UniqueConstraint(
                fields=["servicio", "orden"],
                condition=Q(retirada__isnull=True),
                name="parada_orden_unico_en_el_itinerario",
            ),
        ]

    def __str__(self):
        return f"{self.orden}. {self.lugar}"


class ReservaEnServicio(models.Model):
    """Lo que lleva un servicio de una parte de la reserva (ER)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    servicio = models.ForeignKey(
        Servicio, on_delete=models.PROTECT, related_name="reservas"
    )
    parte_reserva = models.ForeignKey(
        ParteReserva, on_delete=models.PROTECT, related_name="servicios"
    )
    cantidad_pasajeros = models.PositiveSmallIntegerField("cantidad de pasajeros")
    monto_a_cobrar = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    moneda_a_cobrar = models.CharField(max_length=3, blank=True)
    parada_subida = models.ForeignKey(
        Parada, on_delete=models.PROTECT, related_name="suben"
    )
    parada_bajada = models.ForeignKey(
        Parada, on_delete=models.PROTECT, related_name="bajan"
    )

    class Meta:
        verbose_name = "reserva en servicio"
        verbose_name_plural = "reservas en servicio"
        constraints = [
            models.UniqueConstraint(
                fields=["servicio", "parte_reserva"], name="parte_unica_por_servicio"
            ),
            models.CheckConstraint(
                condition=Q(cantidad_pasajeros__gt=0),
                name="reserva_en_servicio_pasajeros_positivos",
            ),
            models.CheckConstraint(
                condition=Q(monto_a_cobrar__isnull=True) | ~Q(moneda_a_cobrar=""),
                name="reserva_en_servicio_monto_con_moneda",
            ),
        ]

    def __str__(self):
        return str(self.parte_reserva)


class PasajeroEnServicio(models.Model):
    """La parada propia, en el servicio, de un pasajero con lugar propio (CU-03.03,
    3D). Se rearma con el itinerario."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reserva_en_servicio = models.ForeignKey(
        ReservaEnServicio, on_delete=models.CASCADE, related_name="pasajeros_propios"
    )
    pasajero = models.ForeignKey(
        Pasajero, on_delete=models.CASCADE, related_name="en_servicios"
    )
    # Nula cuando la fila diga solo qué pasajeros van, con el reparto (CU-04.05, 4C)
    parada_propia = models.ForeignKey(
        Parada,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="pasajeros_propios",
    )

    class Meta:
        verbose_name = "pasajero en servicio"
        verbose_name_plural = "pasajeros en servicio"
        constraints = [
            models.UniqueConstraint(
                fields=["reserva_en_servicio", "pasajero"],
                name="pasajero_unico_por_reserva_en_servicio",
            ),
        ]

    def __str__(self):
        return str(self.pasajero)


class VersionQuerySet(models.QuerySet):
    def ultima(self, dia):
        return self.filter(dia=dia).order_by("-numero").first()


class Version(models.Model):
    """La hoja de ruta publicada de un día, numerada (RF4.11).

    Guarda la foto de cada servicio publicado, como se publicó por última vez (decisión
    413). Solo agregado: un trigger de la base impide modificarla y borrarla (ADR 0014).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    dia = models.DateField("día")
    numero = models.PositiveSmallIntegerField("número")
    hoja_de_ruta = models.JSONField("hoja de ruta")
    publicada = models.DateTimeField(default=timezone.now)
    publicada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+"
    )

    objects = VersionQuerySet.as_manager()

    class Meta:
        ordering = ["dia", "numero"]
        verbose_name = "versión"
        verbose_name_plural = "versiones"
        constraints = [
            models.UniqueConstraint(
                fields=["dia", "numero"], name="version_unica_por_dia"
            ),
        ]

    def __str__(self):
        return f"Versión {self.numero} del {self.dia:%d/%m/%Y}"

    def foto(self, servicio):
        return self.hoja_de_ruta["servicios"].get(str(servicio.pk))
