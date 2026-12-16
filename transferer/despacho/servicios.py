"""Armado, itinerario y reglas de los servicios (CU-04.02 a CU-04.06, RF4.10, RF4.19).

Los cambios se guardan objeto por objeto con save() o delete(), para que el registro de
cambios los vea (ADR 0003).
"""

from dataclasses import dataclass, field
from datetime import datetime, time, timedelta

from django.db import models, transaction
from django.db.models import F, Prefetch, Q, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone

from transferer.catalogos.models import PeriodoNoDisponible, Vehiculo
from transferer.cuentas.models import Chofer
from transferer.reservas.models import Parte, ParteReserva, QuienCobra, Sentido

from .models import Parada, ReservaEnServicio, Servicio

SUBIDA, BAJADA = "subida", "bajada"


def hora(momento):
    return timezone.localtime(momento).strftime("%H:%M")


def limites_del_dia(dia):
    inicio = timezone.make_aware(datetime.combine(dia, time.min))
    return inicio, inicio + timedelta(days=1)


# Itinerario


def clave_subida(parte):
    """Comparten subida los del mismo lugar y la misma hora (CU-04.03, 4)."""
    momento = timezone.localtime(parte.fecha_hora)
    return f"s-{parte.subida.pk}-{momento:%Y%m%d%H%M}"


def clave_bajada(parte):
    return f"b-{parte.bajada.pk}"


@dataclass
class ParadaPropuesta:
    clave: str
    tipo: str
    lugar: object
    existente: Parada | None = None
    suben: list = field(default_factory=list)
    bajan: list = field(default_factory=list)

    @property
    def hora(self):
        """La de sus reservas, en una subida. La de una bajada se deriva."""
        if self.suben:
            return self.suben[0].fecha_hora
        return None


def _cantidad(parte):
    # Sin reparto (1a), la parte va entera en un servicio (decisión 408)
    return parte.reserva.cantidad_pasajeros


def monto_a_cobrar(parte, servicio=None):
    """Cuando cobra el chofer, el monto entero va en el servicio de la ida; el de la
    vuelta va sin monto (decisión 412). El reparto llega con CU-04.05. En un servicio
    tercerizado cobra la oficina (CU-04.07, 3B)."""
    reserva = parte.reserva
    vuelta = reserva.sentido == Sentido.IDA_Y_VUELTA and parte.parte == Parte.VUELTA
    tercerizado = servicio is not None and servicio.proveedor_id
    if reserva.quien_cobra != QuienCobra.CHOFER or vuelta or tercerizado:
        return None, ""
    return reserva.monto, reserva.moneda


def actualizar_montos(servicio):
    """Vuelve a calcular lo que cobra el chofer en cada reserva del servicio, al
    tercerizarlo o al volver a la flota propia (CU-04.07, 3B; CU-04.06, 3B). Devuelve
    las reservas que cambiaron."""
    cambiaron = []
    for en_servicio in servicio.reservas.select_related("parte_reserva__reserva"):
        monto, moneda = monto_a_cobrar(en_servicio.parte_reserva, servicio)
        if (en_servicio.monto_a_cobrar, en_servicio.moneda_a_cobrar) != (monto, moneda):
            en_servicio.monto_a_cobrar = monto
            en_servicio.moneda_a_cobrar = moneda
            en_servicio.save()
            cambiaron.append(en_servicio.parte_reserva.reserva)
    return cambiaron


def itinerario_actual(servicio):
    """Las paradas del servicio en orden, con sus claves según los datos guardados."""
    if servicio._state.adding:
        return []
    paradas = (
        servicio.paradas.en_itinerario()
        .select_related("lugar")
        .prefetch_related(
            Prefetch(
                "suben",
                queryset=ReservaEnServicio.objects.select_related(
                    "parte_reserva__reserva__origen", "parte_reserva__reserva__destino"
                ),
            ),
            Prefetch(
                "bajan",
                queryset=ReservaEnServicio.objects.select_related(
                    "parte_reserva__reserva__origen", "parte_reserva__reserva__destino"
                ),
            ),
        )
    )
    itinerario = []
    for parada in paradas:
        suben = [r.parte_reserva for r in parada.suben.all()]
        bajan = [r.parte_reserva for r in parada.bajan.all()]
        if suben:
            clave, tipo = clave_subida(suben[0]), SUBIDA
        elif bajan:
            clave, tipo = clave_bajada(bajan[0]), BAJADA
        else:
            clave, tipo = f"x-{parada.pk}", BAJADA
        itinerario.append(
            ParadaPropuesta(clave, tipo, parada.lugar, parada, suben, bajan)
        )
    return itinerario


def proponer(partes, actual=(), ordenes=None):
    """Las paradas para esas partes (CU-04.03, 4; CU-04.04, 3A y 3B; CU-03.02, 6E).

    Las paradas actuales que siguen conservan su orden. Una parada nueva de una reserva
    que deja otra queda en su lugar del itinerario; las demás nuevas van al final, las
    subidas por hora y después las bajadas. `ordenes` es el orden que eligió la manager.
    """
    actuales = {p.clave: (i, p) for i, p in enumerate(actual)}
    dejadas = {}
    for i, parada in enumerate(actual):
        for parte in parada.suben:
            dejadas[(parte.pk, SUBIDA)] = (i, parada)
        for parte in parada.bajan:
            dejadas[(parte.pk, BAJADA)] = (i, parada)
    necesarias = {clave_subida(p) for p in partes} | {clave_bajada(p) for p in partes}

    propuestas = {}
    posiciones = {}
    reusadas = []
    for parte in sorted(partes, key=lambda p: p.fecha_hora):
        for tipo, clave, lugar in [
            (SUBIDA, clave_subida(parte), parte.subida),
            (BAJADA, clave_bajada(parte), parte.bajada),
        ]:
            if clave not in propuestas:
                existente = actuales[clave][1].existente if clave in actuales else None
                dejada = dejadas.get((parte.pk, tipo))
                if (
                    existente is None
                    and dejada
                    and dejada[1].clave not in necesarias
                    and dejada[1].lugar == lugar
                    and dejada[1].existente not in reusadas
                ):
                    # Su parada propia, que cambió solo de hora, sigue siendo la misma
                    # (CU-03.02, 6E)
                    existente = dejada[1].existente
                    reusadas.append(existente)
                propuestas[clave] = ParadaPropuesta(clave, tipo, lugar, existente)
                if clave in actuales:
                    posiciones[clave] = (actuales[clave][0], 0, 0)
                elif dejada:
                    posiciones[clave] = (dejada[0], 1, 0)
                else:
                    posiciones[clave] = (
                        len(actual),
                        0 if tipo == SUBIDA else 1,
                        len(posiciones),
                    )
            lista = (
                propuestas[clave].suben if tipo == SUBIDA else propuestas[clave].bajan
            )
            lista.append(parte)

    orden = sorted(propuestas, key=lambda c: posiciones[c])
    if ordenes:
        orden = sorted(
            orden,
            key=lambda c: (ordenes.get(c, float("inf")), orden.index(c)),
        )
    return [propuestas[c] for c in orden]


def a_bordo(propuestas):
    """Pasajeros a bordo al salir de cada parada, según el orden."""
    cargas, carga = [], 0
    for parada in propuestas:
        carga += sum(_cantidad(p) for p in parada.suben)
        carga -= sum(_cantidad(p) for p in parada.bajan)
        cargas.append(carga)
    return cargas


# Reglas (RF4.10) y conflictos (RF4.19)

CONFLICTOS = {"capacidad", "no_disponible"}


def problemas(servicio, propuestas):
    """Lo que rompe RF4.10, como (tipo, objeto, mensaje). El objeto identifica el
    problema aunque el mensaje cambie: el vehículo, el período, el otro servicio o la
    reserva."""
    lista = []
    inicio, fin = servicio.inicio_estimado, servicio.fin_estimado
    if inicio and fin and fin <= inicio:
        lista.append(
            ("horario", None, "La hora de fin tiene que ser posterior a la de inicio.")
        )
        return lista
    posicion = {}
    for i, parada in enumerate(propuestas):
        for parte in parada.suben:
            posicion.setdefault(parte.pk, [None, None])[0] = i
        for parte in parada.bajan:
            posicion.setdefault(parte.pk, [None, None])[1] = i
    partes = {p.pk: p for parada in propuestas for p in parada.suben}
    for pk, (subida, bajada) in posicion.items():
        if subida is not None and bajada is not None and bajada < subida:
            lista.append(("orden", pk, f"{partes[pk].reserva} baja antes de subir."))
    for parte in partes.values():
        if inicio and fin and not inicio <= parte.fecha_hora <= fin:
            lista.append(
                (
                    "fuera",
                    parte.pk,
                    f"{parte.reserva} es a las {hora(parte.fecha_hora)}, fuera del "
                    "horario del servicio.",
                )
            )
    if servicio.proveedor_id or not (inicio and fin):
        return lista
    vehiculo = servicio.vehiculo
    if vehiculo:
        cargas = a_bordo(propuestas)
        if max(cargas, default=0) > vehiculo.capacidad:
            i = cargas.index(max(cargas))
            tramo = f"Entre {propuestas[i].lugar}" + (
                f" y {propuestas[i + 1].lugar}" if i + 1 < len(propuestas) else ""
            )
            lista.append(
                (
                    "capacidad",
                    vehiculo.pk,
                    f"{tramo} lleva {cargas[i]} pasajeros a bordo y {vehiculo} tiene "
                    f"capacidad para {vehiculo.capacidad}.",
                )
            )
        for periodo in vehiculo.periodos.filter(desde__lt=fin, hasta__gt=inicio):
            lista.append(
                ("no_disponible", periodo.pk, f"{vehiculo} {texto_periodo(periodo)}.")
            )
    otros = Servicio.objects.superpuestos(inicio, fin).exclude(pk=servicio.pk)
    if vehiculo:
        for otro in otros.filter(vehiculo=vehiculo):
            lista.append(
                (
                    "superpuesto",
                    ("vehiculo", otro.pk),
                    f"{vehiculo} tiene otro servicio en ese horario: {texto(otro)}.",
                )
            )
    if servicio.chofer_id:
        for otro in otros.filter(chofer=servicio.chofer):
            lista.append(
                (
                    "superpuesto",
                    ("chofer", otro.pk),
                    f"{servicio.chofer} tiene otro servicio en ese horario: "
                    f"{texto(otro)}.",
                )
            )
    return lista


def nuevos(antes, despues):
    """En un servicio en conflicto se controla solo lo que el cambio cambia (RF4.10)."""
    ya = {(tipo, objeto) for tipo, objeto, _ in antes}
    return [mensaje for tipo, objeto, mensaje in despues if (tipo, objeto) not in ya]


def conflictos(servicio, propuestas=None):
    """Por qué el servicio está en conflicto (RF4.19). No impide guardar."""
    if servicio.cancelado:
        return []
    propuestas = itinerario_actual(servicio) if propuestas is None else propuestas
    lista = [] if propuestas else ["No tiene reservas."]
    return lista + [
        mensaje
        for tipo, _, mensaje in problemas(servicio, propuestas)
        if tipo in CONFLICTOS
    ]


def nombre(servicio):
    return (
        f"Servicio de {hora(servicio.inicio_estimado)} a {hora(servicio.fin_estimado)}"
    )


def texto(servicio):
    return f"el de {hora(servicio.inicio_estimado)} a {hora(servicio.fin_estimado)}"


def texto_periodo(periodo):
    desde = timezone.localtime(periodo.desde)
    hasta = timezone.localtime(periodo.hasta)
    return f"no está disponible del {desde:%d/%m %H:%M} al {hasta:%d/%m %H:%M}"


# Guardar


@transaction.atomic
def guardar_itinerario(servicio, propuestas):
    """Guarda el servicio, sus paradas en orden y las partes que cubre."""
    servicio.save()
    ahora = timezone.now()
    usadas = {p.existente.pk for p in propuestas if p.existente}
    # Primero fuera del rango, para no chocar con el orden único del itinerario
    for parada in servicio.paradas.en_itinerario():
        if parada.pk in usadas:
            parada.orden += 1000
        else:
            parada.retirada = ahora
        parada.save()
    paradas = {}
    for orden, propuesta in enumerate(propuestas, start=1):
        parada = propuesta.existente or Parada(servicio=servicio, lugar=propuesta.lugar)
        parada.orden = orden
        parada.save()
        paradas[propuesta.clave] = parada

    partes = {}
    for propuesta in propuestas:
        for parte in propuesta.suben:
            partes.setdefault(parte.pk, [parte, None, None])[1] = paradas[
                propuesta.clave
            ]
        for parte in propuesta.bajan:
            partes.setdefault(parte.pk, [parte, None, None])[2] = paradas[
                propuesta.clave
            ]
    for reserva_en_servicio in servicio.reservas.all():
        if reserva_en_servicio.parte_reserva_id not in partes:
            reserva_en_servicio.delete()
    for parte, subida, bajada in partes.values():
        monto, moneda = monto_a_cobrar(parte, servicio)
        ReservaEnServicio.objects.update_or_create(
            servicio=servicio,
            parte_reserva=parte,
            defaults={
                "cantidad_pasajeros": _cantidad(parte),
                "monto_a_cobrar": monto,
                "moneda_a_cobrar": moneda,
                "parada_subida": subida,
                "parada_bajada": bajada,
            },
        )
    return servicio


@transaction.atomic
def sacar(reserva_en_servicio):
    """La parte sale del servicio; las paradas sin reservas salen del itinerario."""
    servicio = reserva_en_servicio.servicio
    reserva_en_servicio.delete()
    for parada in servicio.paradas.en_itinerario():
        if not (parada.suben.exists() or parada.bajan.exists()):
            parada.retirada = timezone.now()
            parada.save()


@transaction.atomic
def cancelar(servicio, usuario, motivo=""):
    """CU-04.08: guarda quién, cuándo y el motivo, y saca sus reservas. El vehículo y el
    chofer quedan anotados para la notificación y libres, porque un servicio cancelado
    no ocupa su horario."""
    servicio = Servicio.objects.select_for_update().get(pk=servicio.pk)
    if servicio.cancelado:
        return servicio
    for reserva_en_servicio in servicio.reservas.all():
        sacar(reserva_en_servicio)
    servicio.cancelado = timezone.now()
    servicio.cancelado_por = usuario
    servicio.motivo_cancelacion = motivo
    servicio.save()
    return servicio


def cubren(partes):
    """Las partes en servicios vigentes."""
    return ReservaEnServicio.objects.filter(
        parte_reserva__in=partes, servicio__cancelado__isnull=True
    ).select_related("servicio", "parte_reserva")


# Disponibilidad (CU-04.02)


def disponibilidad(inicio, fin, excluir=None):
    """Vehículos y choferes activos, los libres primero, con qué choca cada uno."""
    otros = (
        Servicio.objects.superpuestos(inicio, fin)
        .filter(proveedor__isnull=True)
        .select_related("vehiculo", "chofer")
    )
    if excluir is not None and excluir.pk:
        otros = otros.exclude(pk=excluir.pk)
    otros = list(otros)
    periodos = list(PeriodoNoDisponible.objects.filter(desde__lt=fin, hasta__gt=inicio))

    vehiculos = []
    for vehiculo in Vehiculo.objects.filter(activo=True).select_related("categoria"):
        choques = [
            f"No disponible: {texto_periodo(p).removeprefix('no está disponible ')}"
            for p in periodos
            if p.vehiculo_id == vehiculo.pk
        ] + [f"Servicio {texto(s)}" for s in otros if s.vehiculo_id == vehiculo.pk]
        vehiculos.append((vehiculo, choques))
    choferes = []
    for chofer in Chofer.objects.filter(usuario__is_active=True).select_related(
        "usuario", "vehiculo_habitual"
    ):
        choques = [f"Servicio {texto(s)}" for s in otros if s.chofer_id == chofer.pk]
        choferes.append((chofer, choques))
    return (
        sorted(vehiculos, key=lambda v: bool(v[1])),
        sorted(choferes, key=lambda c: bool(c[1])),
    )


# Reservas por cubrir (RF4.2) y estado de la reserva


class EstadoReserva(models.TextChoices):
    """Estado derivado de la reserva (estados.md). Iniciada y finalizada llegan con la
    entrega 3."""

    NO_CUBIERTA = "no_cubierta", "No cubierta"
    EN_PARTE = "cubierta_en_parte", "Cubierta en parte"
    CUBIERTA = "cubierta", "Cubierta"
    CANCELADA = "cancelada", "Cancelada"


VIGENTE = Q(servicios__servicio__cancelado__isnull=True)


def con_cubiertos(partes):
    return partes.annotate(
        cubiertos=Coalesce(Sum("servicios__cantidad_pasajeros", filter=VIGENTE), 0)
    )


def sin_cubrir(dia):
    """Las partes vigentes del día que ningún servicio cubre, o cubre en parte."""
    inicio, fin = limites_del_dia(dia)
    partes = con_cubiertos(
        ParteReserva.objects.filter(
            cancelada__isnull=True, fecha_hora__gte=inicio, fecha_hora__lt=fin
        )
    ).filter(cubiertos__lt=F("reserva__cantidad_pasajeros"))
    partes = partes.select_related(
        "reserva__cliente", "reserva__origen", "reserva__destino"
    ).order_by("fecha_hora")
    for parte in partes:
        parte.faltan = parte.reserva.cantidad_pasajeros - parte.cubiertos
    return partes


def estado_reserva(reserva):
    """El estado completo, con las partes y sus servicios ya cargados."""
    vigentes = reserva.partes_vigentes
    if not vigentes:
        return EstadoReserva.CANCELADA
    cubiertos = [
        sum(
            r.cantidad_pasajeros
            for r in parte.servicios.all()
            if r.servicio.cancelado is None
        )
        for parte in vigentes
    ]
    if not any(cubiertos):
        return EstadoReserva.NO_CUBIERTA
    if all(c >= reserva.cantidad_pasajeros for c in cubiertos):
        return EstadoReserva.CUBIERTA
    return EstadoReserva.EN_PARTE


PARTES_CON_SERVICIOS = Prefetch(
    "partes",
    queryset=ParteReserva.objects.select_related("cancelada_por").prefetch_related(
        Prefetch(
            "servicios",
            queryset=ReservaEnServicio.objects.select_related("servicio"),
        )
    ),
)
