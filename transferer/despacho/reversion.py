"""Revertir los cambios pendientes de un servicio (CU-04.10, 3A a 3G; CU-04.08, 5A.4).

La foto de la versión guarda lo que ve la tablet, como texto. Para volver atrás, cada
versión guarda también los datos crudos de cada servicio publicado y de sus reservas, en
`hoja_de_ruta["restaurar"]` (decisión 456). Lo publicado antes no se puede revertir.
"""

from django.db import transaction
from django.utils import timezone

from transferer.reservas.models import Pasajero, PasajeroEnParte, Reserva

from . import servicios
from .models import Parada, PasajeroEnServicio, ReservaEnServicio, Servicio

CAMPOS_SERVICIO = ["inicio_estimado", "fin_estimado", "vehiculo", "chofer", "proveedor"]
CAMPOS_PARTE = ["fecha_hora", "vuelo", "hora_vuelo"]


class NoSeRevierte(Exception):
    pass


def _crudo(objeto, campos=None):
    datos = {}
    for campo in objeto._meta.concrete_fields:
        if campo.primary_key or (campos is not None and campo.name not in campos):
            continue
        valor = getattr(objeto, campo.attname)
        datos[campo.attname] = None if valor is None else campo.value_to_string(objeto)
    return datos


def _aplicar(objeto, datos):
    """Pone los datos crudos; devuelve si cambió algo."""
    cambio = False
    for campo in objeto._meta.concrete_fields:
        if campo.attname not in datos:
            continue
        crudo = datos[campo.attname]
        valor = None if crudo is None else campo.to_python(crudo)
        if getattr(objeto, campo.attname) != valor:
            setattr(objeto, campo.attname, valor)
            cambio = True
    return cambio


def _reserva(reserva):
    return {
        "reserva": _crudo(reserva),
        "partes": {str(p.pk): _crudo(p, CAMPOS_PARTE) for p in reserva.partes.all()},
        "pasajeros": [{"id": str(p.pk), **_crudo(p)} for p in reserva.pasajeros.all()],
        "propios": [
            {"id": str(p.pk), **_crudo(p)}
            for p in PasajeroEnParte.objects.filter(pasajero__reserva=reserva)
        ],
    }


def datos(servicio):
    """Lo necesario para volver el servicio y sus reservas a como están ahora."""
    paradas = list(servicio.paradas.en_itinerario().order_by("orden"))
    indice = {p.pk: i for i, p in enumerate(paradas)}
    filas, reservas = [], {}
    for fila in servicio.reservas.select_related(
        "parte_reserva__reserva"
    ).prefetch_related("pasajeros_propios"):
        reserva = fila.parte_reserva.reserva
        filas.append(
            {
                "parte": str(fila.parte_reserva_id),
                "reserva": str(reserva.pk),
                **_crudo(
                    fila, ["cantidad_pasajeros", "monto_a_cobrar", "moneda_a_cobrar"]
                ),
                "subida": indice.get(fila.parada_subida_id),
                "bajada": indice.get(fila.parada_bajada_id),
                "propios": [
                    {
                        "pasajero": str(p.pasajero_id),
                        "parada": indice.get(p.parada_propia_id),
                    }
                    for p in fila.pasajeros_propios.all()
                ],
            }
        )
        if str(reserva.pk) not in reservas:
            reservas[str(reserva.pk)] = _reserva(reserva)
    return {
        "servicio": _crudo(servicio, CAMPOS_SERVICIO),
        "paradas": [str(p.lugar_id) for p in paradas],
        "filas": filas,
        "reservas": reservas,
    }


def _pasajeros(reserva, guardados):
    """La lista como estaba: los que se sumaron salen, los quitados vuelven."""
    actuales = {str(p.pk): p for p in reserva.pasajeros.all()}
    for pk, pasajero in actuales.items():
        if pk not in {g["id"] for g in guardados}:
            pasajero.delete()
    for guardado in guardados:
        pasajero = actuales.get(guardado["id"]) or Pasajero(id=guardado["id"])
        campos = {k: v for k, v in guardado.items() if k != "id"}
        if _aplicar(pasajero, campos) or pasajero._state.adding:
            pasajero.save()


def _propios(reserva, guardados):
    """El lugar y el vuelo propios como estaban (CU-03.03, 3D). Una versión de antes
    no los tiene: no había ninguno."""
    actuales = {
        str(p.pk): p for p in PasajeroEnParte.objects.filter(pasajero__reserva=reserva)
    }
    ids = {g["id"] for g in guardados}
    for pk, propio in actuales.items():
        if pk not in ids:
            propio.delete()
    for guardado in guardados:
        propio = actuales.get(guardado["id"]) or PasajeroEnParte(id=guardado["id"])
        campos = {k: v for k, v in guardado.items() if k != "id"}
        if _aplicar(propio, campos) or propio._state.adding:
            propio.save()


def _controlar(elegidos, restaurar):
    """Lo que impide revertir (3F.3): una reserva que quedaría cubierta dos veces, o
    una que cambió de sentido (caso raro: se corrige a mano)."""
    pks = {s.pk for s in elegidos}
    for servicio in elegidos:
        datos_ = restaurar.get(str(servicio.pk))
        if datos_ is None:
            raise NoSeRevierte(
                f"{servicios.nombre(servicio)} se publicó antes de que se pudiera "
                "revertir. Corregilo a mano o publicalo."
            )
        for pk, guardada in datos_["reservas"].items():
            reserva = Reserva.objects.get(pk=pk)
            if reserva.sentido != guardada["reserva"]["sentido"]:
                raise NoSeRevierte(
                    f"{reserva} cambió de sentido después de publicada. "
                    "Corregila a mano."
                )
        for fila in datos_["filas"]:
            otros = (
                ReservaEnServicio.objects.filter(
                    parte_reserva_id=fila["parte"], servicio__cancelado__isnull=True
                )
                .exclude(servicio__in=pks)
                .select_related("servicio", "parte_reserva__reserva")
            )
            reserva = datos_["reservas"][fila["reserva"]]["reserva"]
            total = int(reserva["cantidad_pasajeros"])
            ocupados = sum(o.cantidad_pasajeros for o in otros)
            if otros and ocupados + int(fila["cantidad_pasajeros"]) > total:
                otro = otros[0]
                raise NoSeRevierte(
                    f"{otro.parte_reserva.reserva} quedaría cubierta dos veces: ya va "
                    f"en el {servicios.texto(otro.servicio)}."
                )


def _servicio(servicio, datos_, ahora):
    servicio = Servicio.objects.select_for_update().get(pk=servicio.pk)
    _aplicar(servicio, datos_["servicio"])
    # La cancelación pendiente se deshace (CU-04.08, 5A.4)
    servicio.cancelado = servicio.cancelado_por = None
    servicio.motivo_cancelacion = ""
    servicio.save()
    for fila in servicio.reservas.all():
        fila.delete()
    for parada in servicio.paradas.en_itinerario():
        parada.retirada = ahora
        parada.save()
    paradas = [
        Parada.objects.create(servicio=servicio, lugar_id=lugar, orden=orden)
        for orden, lugar in enumerate(datos_["paradas"], start=1)
    ]
    for fila in datos_["filas"]:
        reserva = Reserva.objects.prefetch_related("partes").get(pk=fila["reserva"])
        parte = next(p for p in reserva.partes.all() if str(p.pk) == fila["parte"])
        if parte.cancelada:
            # La cancelación de una reserva no se revierte (3G)
            continue
        nueva = ReservaEnServicio(
            servicio=servicio,
            parte_reserva=parte,
            parada_subida=paradas[fila["subida"]],
            parada_bajada=paradas[fila["bajada"]],
        )
        _aplicar(nueva, fila)
        nueva.save()
        for propio in fila.get("propios", []):
            if propio["parada"] is not None:
                PasajeroEnServicio.objects.create(
                    reserva_en_servicio=nueva,
                    pasajero_id=propio["pasajero"],
                    parada_propia=paradas[propio["parada"]],
                )
    # Las paradas que quedaron sin reservas por una parte cancelada salen
    for parada in paradas:
        if not servicios.en_uso(parada):
            parada.retirada = ahora
            parada.save()
    return servicio


@transaction.atomic
def revertir(version, elegidos):
    """Vuelve cada servicio elegido, y sus reservas, a la última versión publicada, sin
    versión nueva (3A). Devuelve los servicios revertidos, recién leídos de la base."""
    restaurar = version.hoja_de_ruta.get("restaurar", {})
    _controlar(elegidos, restaurar)
    ahora = timezone.now()
    hechas = set()
    for servicio in elegidos:
        for pk, guardada in restaurar[str(servicio.pk)]["reservas"].items():
            if pk in hechas:
                continue
            hechas.add(pk)
            reserva = Reserva.objects.prefetch_related("partes").get(pk=pk)
            if reserva.cancelada:
                continue
            if _aplicar(reserva, guardada["reserva"]):
                reserva.save()
            for parte in reserva.partes.all():
                datos_parte = guardada["partes"].get(str(parte.pk))
                if datos_parte and not parte.cancelada and _aplicar(parte, datos_parte):
                    parte.save()
            _pasajeros(reserva, guardada["pasajeros"])
            _propios(reserva, guardada.get("propios", []))
    return [_servicio(s, restaurar[str(s.pk)], ahora) for s in elegidos]
