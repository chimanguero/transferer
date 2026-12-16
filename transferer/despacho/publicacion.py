"""Publicación de la hoja de ruta del día (CU-04.09, CU-04.10, RF5.26).

Cada versión guarda la foto de los servicios publicados. Los cambios pendientes salen de
comparar la foto actual de cada servicio con la de la última versión (modelo de datos,
"Versiones como foto").
"""

from datetime import datetime, timedelta

from django.db import transaction
from django.utils import timezone

from transferer.configuracion import parametros
from transferer.reservas.models import ParteReserva

from . import reversion, servicios
from .models import Version


def dia_terminado(dia):
    """Después del cierre automático de los turnos de la madrugada siguiente."""
    cierre = timezone.make_aware(
        datetime.combine(dia + timedelta(days=1), parametros.cierre_de_turnos())
    )
    return timezone.now() >= cierre


# Foto


def _momento(valor):
    return timezone.localtime(valor).isoformat() if valor else None


def _texto(objeto):
    return str(objeto) if objeto else None


def _id(objeto):
    return str(objeto.pk) if objeto else None


def _hora_del_dia(valor):
    return valor.strftime("%H:%M") if valor else None


def foto(servicio, itinerario=None):
    """La hoja de ruta de un servicio, la misma que baja a las tablets (CU-04.09, R13).

    Solo valores de JSON, para compararla con la que guarda la versión.
    """
    if itinerario is None:
        itinerario = servicios.itinerario_actual(servicio)
    en_servicio = {
        r.parte_reserva_id: r
        for r in servicio.reservas.select_related(
            "parte_reserva__reserva__cliente", "parte_reserva__reserva__contacto"
        ).prefetch_related("parte_reserva__reserva__pasajeros")
    }
    reservas = []
    for parada in itinerario:
        for parte in parada.suben:
            reserva = parte.reserva
            en = en_servicio[parte.pk]
            reservas.append(
                {
                    "parte": str(parte.pk),
                    "reserva": str(reserva.pk),
                    "nombre_referencia": reserva.nombre_referencia,
                    "sentido": parte.get_parte_display(),
                    "cliente": str(reserva.cliente),
                    "tipo_traslado": reserva.get_tipo_traslado_display(),
                    "modalidad": reserva.get_modalidad_display(),
                    "barco": reserva.barco,
                    "hora_barco": _hora_del_dia(reserva.hora_barco),
                    "cantidad_pasajeros": en.cantidad_pasajeros,
                    "subida": str(parte.subida),
                    "bajada": str(parte.bajada),
                    "fecha_hora": _momento(parte.fecha_hora),
                    "vuelo": parte.vuelo,
                    "hora_vuelo": _hora_del_dia(parte.hora_vuelo),
                    "contacto": _texto(reserva.contacto),
                    "telefono": reserva.contacto.telefono if reserva.contacto else None,
                    "observaciones": reserva.observaciones,
                    "quien_cobra": reserva.get_quien_cobra_display(),
                    "monto_a_cobrar": _texto(en.monto_a_cobrar),
                    "moneda_a_cobrar": en.moneda_a_cobrar,
                }
            )
            # Sin lista, sin la clave: lo publicado antes de la lista sigue igual
            lista = pasajeros(en.parte_reserva.reserva, parte)
            if lista:
                reservas[-1]["pasajeros"] = lista
    return {
        "inicio": _momento(servicio.inicio_estimado),
        "fin": _momento(servicio.fin_estimado),
        "vehiculo": _texto(servicio.vehiculo),
        "vehiculo_id": _id(servicio.vehiculo),
        "chofer": _texto(servicio.chofer),
        "chofer_id": _id(servicio.chofer),
        "proveedor": _texto(servicio.proveedor),
        "proveedor_id": _id(servicio.proveedor),
        "cancelado": servicio.cancelado is not None,
        "paradas": [_parada(parada) for parada in itinerario],
        "reservas": reservas,
    }


def _parada(parada):
    datos = {
        "lugar": str(parada.lugar),
        "hora": _momento(parada.hora),
        "suben": [str(p.pk) for p in parada.suben],
        "bajan": [str(p.pk) for p in parada.bajan],
    }
    # Solo con pasajeros de lugar propio: lo publicado antes sigue igual (3D)
    for clave, lista in [
        ("suben_propios", parada.suben_propios),
        ("bajan_propios", parada.bajan_propios),
    ]:
        if lista:
            datos[clave] = [f"{p.parte.pk}:{p.pasajero.pk}" for p in lista]
    return datos


def pasajeros(reserva, parte=None):
    """Lo que ve de cada pasajero cualquier chofer (CU-03.03, R13), con su lugar y su
    vuelo propios en la parte, si los tiene (3D)."""
    propios = {}
    if parte is not None:
        propios = {
            p.pasajero_id: p
            for p in parte.pasajeros_propios.select_related("lugar_propio")
        }
    lista = []
    for p in reserva.pasajeros.all():
        datos = {
            "nombre": p.nombre_completo,
            "documento": p.documento,
            "telefono": p.telefono,
            "observacion": p.observacion,
        }
        if p.pk in propios:
            datos["propio"] = propios[p.pk].texto()
        lista.append(datos)
    return lista


# Estado de cada servicio


def listo(servicio):
    """Vigente, con vehículo y chofer o tercerizado, y sin conflicto."""
    return (
        not servicio.cancelado
        and servicio.completo
        and not servicios.conflictos(servicio)
    )


def publicable(servicio):
    """Listo, o publicado y cancelado después: la cancelación se publica siempre
    (CU-04.08, 5A)."""
    return listo(servicio) or bool(
        servicio.cancelado and servicio.publicada is not None
    )


def pendiente(servicio, version, terminado=False, itinerario=None):
    """Cambió después de publicado, o quedó afuera o se armó después y ya está listo
    (estados.md). En un día terminado nada queda pendiente (CU-04.10, *A)."""
    if version is None or terminado:
        return False
    publicada = version.foto(servicio)
    if publicada is None:
        return listo(servicio)
    return foto(servicio, itinerario) != publicada


def marcar(servicios_del_dia, version, terminado):
    """Suma a cada servicio su foto publicada y si tiene cambios pendientes.

    También pone o saca la marca de revisión, porque un conflicto puede venir de un
    catálogo (vehículo no disponible o con menos capacidad), que no conoce despacho.
    """
    for servicio in servicios_del_dia:
        publicada = version.foto(servicio) if version else None
        servicio.__dict__["publicada"] = publicada
        servicio.pendiente = pendiente(
            servicio, version, terminado, getattr(servicio, "itinerario", None)
        )
        # Sigue publicado hasta que se publique la cancelación (CU-04.08, 5A)
        servicio.cancelacion_pendiente = bool(servicio.cancelado and servicio.pendiente)
        if publicada is None or terminado or servicio.cancelado:
            continue
        motivos = getattr(servicio, "motivos_conflicto", None)
        if motivos is None:
            motivos = servicios.conflictos(servicio)
        if motivos and servicio.en_revision_desde is None:
            servicio.en_revision_desde = timezone.now()
            servicio.save(update_fields=["en_revision_desde"])
        elif not motivos and servicio.en_revision_desde and not servicio.pendiente:
            servicio.en_revision_desde = None
            servicio.save(update_fields=["en_revision_desde"])
    return servicios_del_dia


def reservas_de(servicio):
    """Las reservas que lleva ahora y las que llevaba publicado."""
    ahora = {str(r.parte_reserva.reserva_id) for r in servicio.reservas.all()}
    publicada = servicio.publicada or {"reservas": []}
    return ahora | {r["reserva"] for r in publicada["reservas"]}


def grupos(pendientes):
    """Los servicios pendientes que toca un mismo cambio de una reserva van juntos
    (CU-04.10, 2 y 3E): los que comparten alguna reserva quedan en un grupo."""
    lista = []
    for servicio in pendientes:
        reservas = reservas_de(servicio)
        unidos = [g for g in lista if g[1] & reservas]
        nuevo = ([servicio], reservas)
        for g in unidos:
            lista.remove(g)
            nuevo = (g[0] + nuevo[0], g[1] | nuevo[1])
        lista.append(nuevo)
    return [g[0] for g in lista]


def juntos(elegidos):
    """Los elegidos que se publican: si uno de un grupo no está listo, no se publica
    ninguno del grupo (CU-04.10, 3E)."""
    return [
        servicio
        for grupo in grupos(elegidos)
        if all(publicable(s) for s in grupo)
        for servicio in grupo
    ]


def actualizar_revision(servicio, version=None):
    """La marca de revisión (RF5.26). Un servicio publicado de un día que no terminó
    entra en revisión cuando entra en conflicto. La marca se va cuando queda sin
    conflicto y sin cambios pendientes."""
    version = version or Version.objects.ultima(servicio.dia)
    if version is None or dia_terminado(servicio.dia):
        return
    publicada = version.foto(servicio)
    if publicada is None:
        return
    if servicios.conflictos(servicio):
        if servicio.en_revision_desde is None:
            servicio.en_revision_desde = timezone.now()
            servicio.save(update_fields=["en_revision_desde"])
    elif servicio.en_revision_desde and foto(servicio) == publicada:
        servicio.en_revision_desde = None
        servicio.save(update_fields=["en_revision_desde"])


# Publicar


@transaction.atomic
def publicar(dia, elegidos, usuario):
    """La versión nueva con los servicios elegidos que están listos (CU-04.09, 4;
    CU-04.10, 6). Devuelve None si no cambia nada."""
    anterior = (
        Version.objects.select_for_update().filter(dia=dia).order_by("-numero").first()
    )
    fotos = dict(anterior.hoja_de_ruta["servicios"]) if anterior else {}
    # Los datos para revertir (decisión 456); las versiones anteriores no los tienen
    restaurar = dict(anterior.hoja_de_ruta.get("restaurar", {})) if anterior else {}
    cambia = False
    for servicio in juntos(elegidos):
        nueva = foto(servicio)
        if fotos.get(str(servicio.pk)) != nueva:
            fotos[str(servicio.pk)] = nueva
            cambia = True
        restaurar[str(servicio.pk)] = reversion.datos(servicio)
    if not cambia:
        return None
    version = Version.objects.create(
        dia=dia,
        numero=anterior.numero + 1 if anterior else 1,
        hoja_de_ruta={"servicios": fotos, "restaurar": restaurar},
        publicada_por=usuario,
    )
    for servicio in elegidos:
        actualizar_revision(servicio, version)
    return version


def advertencias_del_dia(dia):
    """Las advertencias pendientes de las reservas vigentes del día (CU-04.09, 2)."""
    inicio, fin = servicios.limites_del_dia(dia)
    partes = ParteReserva.objects.filter(
        fecha_hora__gte=inicio, fecha_hora__lt=fin, cancelada__isnull=True
    ).select_related("reserva")
    reservas = {p.reserva_id: p.reserva for p in partes}
    return [
        (reserva, advertencia)
        for reserva in reservas.values()
        for advertencia in reserva.advertencias
    ]


# Diferencias entre lo publicado y lo nuevo (CU-04.10, 2)

CAMPOS_RESERVA = {
    "cantidad_pasajeros": "pasajeros",
    "subida": "sube en",
    "bajada": "baja en",
    "fecha_hora": "fecha y hora",
    "vuelo": "vuelo",
    "hora_vuelo": "hora del vuelo",
    "cliente": "cliente",
    "tipo_traslado": "tipo de traslado",
    "modalidad": "modalidad",
    "barco": "barco",
    "hora_barco": "hora del barco",
    "contacto": "contacto",
    "telefono": "teléfono del contacto",
    "observaciones": "observaciones",
    "quien_cobra": "quién cobra",
    "monto_a_cobrar": "monto a cobrar",
    "moneda_a_cobrar": "moneda",
    "nombre_referencia": "nombre de referencia",
}


def _hora(valor):
    return datetime.fromisoformat(valor).strftime("%H:%M") if valor else ""


def _fecha_hora(valor):
    return datetime.fromisoformat(valor).strftime("%d/%m %H:%M") if valor else ""


def _paradas(foto_):
    return " · ".join(
        f"{p['lugar']} {_hora(p['hora'])}".strip() for p in foto_["paradas"]
    )


def _valor(campo, valor):
    if campo == "fecha_hora":
        return _fecha_hora(valor)
    return "" if valor is None else str(valor)


def _cargados(lista, cambio=False):
    texto = f"{len(lista)} cargados" if lista else "Sin cargar"
    return f"{texto}, con cambios" if cambio else texto


def diferencias(antes, ahora):
    """Filas (qué, lo publicado, lo nuevo). Sin `antes`, el servicio es nuevo."""
    if antes is None:
        return []
    filas = []
    if ahora["cancelado"] and not antes["cancelado"]:
        filas.append(("Estado", "Publicado", "Cancelado"))
    horario = [f"{_hora(f['inicio'])} a {_hora(f['fin'])}" for f in (antes, ahora)]
    if horario[0] != horario[1]:
        filas.append(("Horario", *horario))
    for campo, etiqueta in [
        ("proveedor", "Tercerizado a"),
        ("vehiculo", "Vehículo"),
        ("chofer", "Chofer"),
    ]:
        if antes[campo] != ahora[campo]:
            filas.append((etiqueta, antes[campo] or "-", ahora[campo] or "-"))
    if _paradas(antes) != _paradas(ahora):
        filas.append(("Paradas", _paradas(antes), _paradas(ahora)))
    previas = {r["parte"]: r for r in antes["reservas"]}
    nuevas = {r["parte"]: r for r in ahora["reservas"]}
    for parte, reserva in previas.items():
        if parte not in nuevas:
            filas.append((reserva["nombre_referencia"], "En el servicio", "Sale"))
    for parte, reserva in nuevas.items():
        previa = previas.get(parte)
        nombre = reserva["nombre_referencia"]
        if previa is None:
            filas.append((nombre, "-", "Entra"))
            continue
        lista = [r.get("pasajeros", []) for r in (previa, reserva)]
        if lista[0] != lista[1]:
            # Las versiones publicadas antes de la lista no la tienen
            filas.append(
                (
                    f"{nombre}: lista de pasajeros",
                    _cargados(lista[0]),
                    _cargados(lista[1], cambio=len(lista[0]) == len(lista[1])),
                )
            )
        for campo, etiqueta in CAMPOS_RESERVA.items():
            if previa.get(campo) != reserva.get(campo):
                filas.append(
                    (
                        f"{nombre}: {etiqueta}",
                        _valor(campo, previa.get(campo)) or "-",
                        _valor(campo, reserva.get(campo)) or "-",
                    )
                )
    return filas


def choferes_notificados(servicio, publicada):
    """El chofer del servicio y el que lo deja reciben la notificación (CU-04.10)."""
    nombres = [str(servicio.chofer)] if servicio.chofer else []
    if publicada and publicada["chofer"] and publicada["chofer"] not in nombres:
        nombres.append(publicada["chofer"])
    return nombres
