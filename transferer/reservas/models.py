import datetime
import uuid

from django.conf import settings
from django.db import models, transaction
from django.db.models import Min, Q
from django.utils import timezone

from transferer.catalogos.models import Cliente, Contacto, Lugar, Pais


class TipoTraslado(models.TextChoices):
    TRANSFER_IN = "transfer_in", "Transfer-in"
    TRANSFER_OUT = "transfer_out", "Transfer-out"
    EMBARQUE = "embarque", "Embarque"
    DESEMBARQUE = "desembarque", "Desembarque"
    CENTRO_TURISTICO = "centro_turistico", "Centro turístico"
    INTERURBANO = "interurbano", "Interurbano"


# Los datos propios de cada tipo de traslado (RF3.3)
CON_VUELO = {TipoTraslado.TRANSFER_IN, TipoTraslado.TRANSFER_OUT}
CON_BARCO = {TipoTraslado.EMBARQUE, TipoTraslado.DESEMBARQUE}


class Modalidad(models.TextChoices):
    GRUPAL = "grupal", "Grupal"
    INDIVIDUAL = "individual", "Individual"


class Sentido(models.TextChoices):
    IDA = "ida", "Ida"
    VUELTA = "vuelta", "Vuelta"
    IDA_Y_VUELTA = "ida_y_vuelta", "Ida y vuelta"


class QuienCobra(models.TextChoices):
    CHOFER = "chofer", "Chofer"
    OFICINA = "oficina", "Oficina"
    SIN_CARGO = "sin_cargo", "Sin cargo"


class Moneda(models.TextChoices):
    ARS = "ARS", "ARS"
    CLP = "CLP", "CLP"
    USD = "USD", "USD"


class Parte(models.TextChoices):
    IDA = "ida", "Ida"
    VUELTA = "vuelta", "Vuelta"


PARTES = {
    Sentido.IDA: [Parte.IDA],
    Sentido.VUELTA: [Parte.VUELTA],
    Sentido.IDA_Y_VUELTA: [Parte.IDA, Parte.VUELTA],
}


class ReservaQuerySet(models.QuerySet):
    def con_inicio(self):
        """La fecha y hora de su primera parte, para ordenar y mostrar."""
        return self.annotate(inicio=Min("partes__fecha_hora"))

    def canceladas(self):
        return self.exclude(partes__cancelada__isnull=True)

    def vigentes(self):
        return self.filter(partes__cancelada__isnull=True).distinct()


class Reserva(models.Model):
    TipoTraslado = TipoTraslado
    Modalidad = Modalidad
    Sentido = Sentido
    QuienCobra = QuienCobra
    Moneda = Moneda

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cliente = models.ForeignKey(
        Cliente, on_delete=models.PROTECT, related_name="reservas"
    )
    nombre_referencia = models.CharField("nombre de referencia", max_length=120)
    tipo_traslado = models.CharField(
        "tipo de traslado", max_length=20, choices=TipoTraslado
    )
    modalidad = models.CharField(max_length=20, choices=Modalidad)
    sentido = models.CharField(max_length=20, choices=Sentido)
    origen = models.ForeignKey(Lugar, on_delete=models.PROTECT, related_name="+")
    destino = models.ForeignKey(Lugar, on_delete=models.PROTECT, related_name="+")
    cantidad_pasajeros = models.PositiveSmallIntegerField("cantidad de pasajeros")
    barco = models.CharField(max_length=80, blank=True)
    hora_barco = models.TimeField("hora del barco", null=True, blank=True)
    quien_cobra = models.CharField("quién cobra", max_length=20, choices=QuienCobra)
    moneda = models.CharField(max_length=3, choices=Moneda, default=Moneda.ARS)
    monto = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    contacto = models.ForeignKey(
        Contacto,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="reservas",
    )
    observaciones = models.TextField(blank=True)
    # El molde que la generó (CU-03.05). Se edita por separado y conserva el vínculo
    recurrente = models.ForeignKey(
        "ReservaRecurrente",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="reservas",
    )

    objects = ReservaQuerySet.as_manager()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo_traslado__in=TipoTraslado.values),
                name="reserva_tipo_traslado_valido",
            ),
            models.CheckConstraint(
                condition=Q(modalidad__in=Modalidad.values),
                name="reserva_modalidad_valida",
            ),
            models.CheckConstraint(
                condition=Q(sentido__in=Sentido.values), name="reserva_sentido_valido"
            ),
            models.CheckConstraint(
                condition=Q(quien_cobra__in=QuienCobra.values),
                name="reserva_quien_cobra_valido",
            ),
            models.CheckConstraint(
                condition=Q(moneda__in=Moneda.values), name="reserva_moneda_valida"
            ),
            models.CheckConstraint(
                condition=Q(cantidad_pasajeros__gt=0),
                name="reserva_pasajeros_positivos",
            ),
            models.CheckConstraint(
                condition=~Q(quien_cobra=QuienCobra.SIN_CARGO) | Q(monto__isnull=True),
                name="reserva_sin_cargo_sin_monto",
            ),
            models.CheckConstraint(
                condition=~Q(quien_cobra=QuienCobra.CHOFER) | Q(monto__isnull=False),
                name="reserva_chofer_con_monto",
            ),
            models.CheckConstraint(
                condition=Q(monto__isnull=True) | Q(monto__gte=0),
                name="reserva_monto_no_negativo",
            ),
        ]

    def __str__(self):
        return self.nombre_referencia

    @property
    def partes_vigentes(self):
        return [p for p in self.partes.all() if p.cancelada is None]

    @property
    def cancelada(self):
        """Cancelada cuando lo están todas sus partes (modelo de datos).

        Es lo único del estado que se sabe acá. El estado completo depende de los
        servicios y lo calcula despacho (ADR 0003, estados derivados hacia abajo).
        """
        return not self.partes_vigentes

    @property
    def cancelacion(self):
        """La parte cancelada que tiene el motivo, quién y cuándo, para mostrarla."""
        return next((p for p in self.partes.all() if p.cancelada), None)

    @property
    def cruza_frontera(self):
        return Pais.CHILE in (self.origen.pais, self.destino.pais)

    @property
    def advertencias(self):
        """Advertencias que nunca impiden guardar ni publicar (RF3.8, RF3.18)."""
        lista = self.advertencias_de_la_lista
        if self.quien_cobra == QuienCobra.OFICINA and self.monto is None:
            lista.append("Cobra la oficina y falta el monto.")
        return lista

    @property
    def advertencias_de_la_lista(self):
        """Las de la lista de pasajeros (CU-03.03, 5A y 5C; CU-09.05)."""
        lista = []
        pasajeros = list(self.pasajeros.all())
        completos = [p for p in pasajeros if p.completo]
        if self.cruza_frontera and len(completos) < self.cantidad_pasajeros:
            lista.append("Cruza a Chile y la lista de pasajeros está incompleta.")
        if len(pasajeros) > self.cantidad_pasajeros:
            # CU-03.03, 5C
            lista.append(
                f"La lista tiene {len(pasajeros)} pasajeros y la reserva, "
                f"{self.cantidad_pasajeros}."
            )
        return lista

    @transaction.atomic
    def cancelar(self, usuario, motivo, partes=None):
        """Cancela sus partes vigentes, o solo las pedidas (2A), con el motivo, quién y
        cuándo (CU-03.04).

        Parte por parte con save(), para que el registro de cambios lo vea (ADR 0003).
        """
        ahora = timezone.now()
        vigentes = self.partes.filter(cancelada__isnull=True)
        if partes is not None:
            vigentes = vigentes.filter(parte__in=partes)
        for parte in vigentes:
            parte.cancelada = ahora
            parte.cancelada_por = usuario
            parte.motivo_cancelacion = motivo
            parte.save()


class ParteReserva(models.Model):
    """La ida o la vuelta de una reserva: fecha y hora, vuelo y cancelación."""

    Parte = Parte

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reserva = models.ForeignKey(
        Reserva, on_delete=models.PROTECT, related_name="partes"
    )
    parte = models.CharField(max_length=10, choices=Parte)
    fecha_hora = models.DateTimeField("fecha y hora")
    vuelo = models.CharField(max_length=20, blank=True)
    hora_vuelo = models.TimeField("hora del vuelo", null=True, blank=True)
    cancelada = models.DateTimeField(null=True, blank=True)
    cancelada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
    )
    motivo_cancelacion = models.CharField(
        "motivo de la cancelación", max_length=200, blank=True
    )

    class Meta:
        # La ida antes que la vuelta
        ordering = ["fecha_hora"]
        verbose_name = "parte de la reserva"
        verbose_name_plural = "partes de la reserva"
        constraints = [
            models.UniqueConstraint(
                fields=["reserva", "parte"], name="parte_unica_por_reserva"
            ),
            models.CheckConstraint(
                condition=Q(parte__in=Parte.values), name="parte_valida"
            ),
            models.CheckConstraint(
                condition=Q(cancelada__isnull=True)
                | (Q(cancelada_por__isnull=False) & ~Q(motivo_cancelacion="")),
                name="parte_cancelada_con_motivo",
            ),
        ]

    def __str__(self):
        return f"{self.reserva}, {self.get_parte_display().lower()}"

    @property
    def subida(self):
        """En una ida y vuelta, la vuelta va del destino al origen."""
        if self.parte == Parte.VUELTA and self.reserva.sentido == Sentido.IDA_Y_VUELTA:
            return self.reserva.destino
        return self.reserva.origen

    @property
    def bajada(self):
        if self.parte == Parte.VUELTA and self.reserva.sentido == Sentido.IDA_Y_VUELTA:
            return self.reserva.origen
        return self.reserva.destino


class Pasajero(models.Model):
    """Un pasajero de la lista de la reserva (CU-03.03). Todos los datos son
    opcionales."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reserva = models.ForeignKey(
        Reserva, on_delete=models.PROTECT, related_name="pasajeros"
    )
    # El orden en que la manager los cargó o en que venían en la planilla
    orden = models.PositiveSmallIntegerField(default=0)
    nombre = models.CharField(max_length=80, blank=True)
    apellido = models.CharField(max_length=80, blank=True)
    nacionalidad = models.CharField(max_length=60, blank=True)
    documento = models.CharField(max_length=40, blank=True)
    telefono = models.CharField("teléfono", max_length=40, blank=True)
    observacion = models.CharField("observación", max_length=200, blank=True)

    class Meta:
        ordering = ["orden", "apellido", "nombre"]

    def __str__(self):
        return self.nombre_completo or "Sin nombre"

    @property
    def nombre_completo(self):
        return " ".join(p for p in [self.nombre, self.apellido] if p)

    @property
    def completo(self):
        """Con los datos que pide cruzar a Chile (CU-03.03, 5A)."""
        return all([self.nombre, self.apellido, self.nacionalidad, self.documento])


class LugarEs(models.TextChoices):
    SUBIDA = "subida", "Subida"
    BAJADA = "bajada", "Bajada"


class PasajeroEnParte(models.Model):
    """El lugar y el vuelo propios de un pasajero en una parte, si difieren de los de
    la reserva (CU-03.03, 3D). Un lugar propio por parte, de subida o de bajada."""

    LugarEs = LugarEs

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    pasajero = models.ForeignKey(
        Pasajero, on_delete=models.CASCADE, related_name="propios"
    )
    parte_reserva = models.ForeignKey(
        ParteReserva, on_delete=models.PROTECT, related_name="pasajeros_propios"
    )
    lugar_propio = models.ForeignKey(
        Lugar, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    lugar_es = models.CharField(
        "el lugar es de", max_length=10, choices=LugarEs, blank=True
    )
    vuelo = models.CharField(max_length=20, blank=True)
    hora_vuelo = models.TimeField("hora del vuelo", null=True, blank=True)

    class Meta:
        verbose_name = "lugar y vuelo propios"
        verbose_name_plural = "lugares y vuelos propios"
        constraints = [
            models.UniqueConstraint(
                fields=["pasajero", "parte_reserva"], name="propio_unico_por_parte"
            ),
            models.CheckConstraint(
                condition=(
                    Q(lugar_propio__isnull=True, lugar_es="")
                    | Q(lugar_propio__isnull=False, lugar_es__in=LugarEs.values)
                ),
                name="propio_lugar_es_valido",
            ),
        ]

    def __str__(self):
        return f"{self.pasajero} en {self.parte_reserva.get_parte_display().lower()}"

    def texto(self):
        """Para la hoja de ruta y las agendas."""
        partes = []
        if self.lugar_propio_id:
            verbo = "sube" if self.lugar_es == LugarEs.SUBIDA else "baja"
            partes.append(f"{verbo} en {self.lugar_propio}")
        if self.vuelo:
            hora = f" {self.hora_vuelo:%H:%M}" if self.hora_vuelo else ""
            partes.append(f"vuelo {self.vuelo}{hora}")
        return ", ".join(partes)


DIAS_SEMANA = [
    (0, "Lunes"),
    (1, "Martes"),
    (2, "Miércoles"),
    (3, "Jueves"),
    (4, "Viernes"),
    (5, "Sábado"),
    (6, "Domingo"),
]


def fechas(desde, hasta, dias):
    """Los días del rango que caen en los días de la semana elegidos."""
    cantidad = (hasta - desde).days + 1
    todas = (desde + datetime.timedelta(days=n) for n in range(max(cantidad, 0)))
    return [f for f in todas if f.weekday() in dias]


class ReservaRecurrente(models.Model):
    """El molde de una reserva que se repite (CU-03.05). `datos` guarda los de una
    reserva, con la hora de cada parte y sin fecha, como los carga el formulario."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cliente = models.ForeignKey(
        Cliente, on_delete=models.PROTECT, related_name="recurrentes"
    )
    datos = models.JSONField()
    desde = models.DateField()
    hasta = models.DateField()
    # Los días de la semana, de 0 (lunes) a 6 (domingo), separados por comas
    dias_semana = models.CharField("días de la semana", max_length=13)
    # Desde qué día no genera más reservas (CU-03.06, 5A)
    cancelado_desde = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "reserva recurrente"
        verbose_name_plural = "reservas recurrentes"
        constraints = [
            models.CheckConstraint(
                condition=Q(hasta__gte=models.F("desde")),
                name="recurrente_hasta_desde",
            ),
        ]

    def __str__(self):
        return self.datos.get("nombre_referencia", "Reserva recurrente")

    @property
    def dias(self):
        return [int(d) for d in self.dias_semana.split(",") if d]

    @property
    def vigente(self):
        return self.cancelado_desde is None

    def get_dias_display(self):
        nombres = dict(DIAS_SEMANA)
        return ", ".join(nombres[d].lower() for d in self.dias)
