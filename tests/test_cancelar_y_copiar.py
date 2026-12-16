"""Pruebas de la tajada 1a+: cancelar un servicio (CU-04.08), cancelar una parte de
una reserva (CU-03.04, 2A) y copiar una reserva (CU-03.07). Decisiones 441 a 445.

Datos inventados.
"""

from datetime import timedelta

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from tests import test_despacho
from tests.conftest import nuevo_usuario
from tests.test_despacho import (
    DIA,
    armado,
    asignar,
    datos_reserva,
    editar,
    lugares,
    modificar,
    parte,
    reserva,
)
from tests.test_publicacion import cambios, listo, publicar_dia, url
from transferer.cuentas.models import Rol
from transferer.despacho import publicacion, servicios
from transferer.despacho.models import Servicio, Version
from transferer.reservas.models import Reserva

pytestmark = pytest.mark.django_db

datos = test_despacho.datos
flota = test_despacho.flota


def cancelar(cliente, servicio, motivo=""):
    return cliente.post(
        reverse("despacho:cancelar", args=[servicio.pk]), {"motivo": motivo}
    )


def recargado(servicio):
    return Servicio.objects.get(pk=servicio.pk)


def mensajes(respuesta):
    return " ".join(str(m) for m in respuesta.context["messages"])


# CU-04.08. Cancelar un servicio


def test_muestra_las_reservas_que_quedan_sin_cubrir(manager, datos):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    respuesta = manager.get(reverse("despacho:cancelar", args=[servicio.pk]))
    assert respuesta.status_code == 200
    assert [r.nombre_referencia for r in respuesta.context["reservas"]] == [
        "Familia Ríos"
    ]
    assert "quedan sin cubrir" in respuesta.content.decode()


def test_cancela_con_quien_cuando_y_motivo(manager, datos, flota):
    familia = reserva(datos, "Familia Ríos")
    servicio = armado(manager, [parte(familia)])
    asignar(manager, servicio, flota["marta"], flota["combi"])
    respuesta = cancelar(manager, servicio, "Se rompió la combi")
    assert respuesta.status_code == 302
    servicio = recargado(servicio)
    assert servicio.cancelado is not None
    assert servicio.cancelado_por.username == "manager"
    assert servicio.motivo_cancelacion == "Se rompió la combi"
    assert servicio.estado == "cancelado"
    # No se borra (R9)
    assert Servicio.objects.filter(pk=servicio.pk).exists()


def test_el_motivo_es_optativo(manager, datos):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    assert cancelar(manager, servicio).status_code == 302
    assert recargado(servicio).cancelado is not None


def test_las_reservas_salen_y_quedan_sin_cubrir(manager, datos):
    familia = reserva(datos, "Familia Ríos")
    servicio = armado(manager, [parte(familia)])
    cancelar(manager, servicio)
    assert not servicio.reservas.exists()
    assert lugares(servicio) == []
    assert [p.reserva for p in servicios.sin_cubrir(DIA)] == [familia]
    # La reserva sigue vigente
    assert not Reserva.objects.get(pk=familia.pk).cancelada
    detalle = manager.get(reverse("reservas:detalle", args=[familia.pk]))
    assert detalle.context["estado"] == "No cubierta"


def test_libera_el_vehiculo_y_el_chofer(manager, datos, flota):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    asignar(manager, servicio, flota["marta"], flota["combi"])
    cancelar(manager, servicio)
    vehiculos, choferes = servicios.disponibilidad(
        servicio.inicio_estimado, servicio.fin_estimado
    )
    assert dict(vehiculos)[flota["combi"]] == []
    assert dict(choferes)[flota["marta"]] == []
    # Otro servicio en el mismo horario los puede usar
    otro = armado(manager, [parte(reserva(datos, "Pareja Gómez"))])
    asignar(manager, otro, flota["marta"], flota["combi"])
    otro.refresh_from_db()
    assert otro.chofer == flota["marta"]
    assert servicios.conflictos(otro) == []


def test_deja_de_estar_en_conflicto(manager, datos):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    servicios.sacar(servicio.reservas.get())
    assert servicios.conflictos(servicio) == ["No tiene reservas."]
    cancelar(manager, servicio)
    assert servicios.conflictos(recargado(servicio)) == []


def test_un_servicio_cancelado_no_se_vuelve_a_cancelar(manager, datos):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    cancelar(manager, servicio, "Primero")
    respuesta = cancelar(manager, servicio, "Segundo")
    assert respuesta.status_code == 302
    assert recargado(servicio).motivo_cancelacion == "Primero"


def test_cancelar_no_cancela_las_reservas(manager, datos):
    a = reserva(datos, "Familia Ríos")
    b = reserva(datos, "Pareja Gómez", destino="otro_hotel")
    servicio = armado(manager, [parte(a), parte(b)])
    cancelar(manager, servicio)
    assert Reserva.objects.vigentes().count() == 2


def test_direccion_no_cancela(datos, manager):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    direccion = Client()
    direccion.force_login(nuevo_usuario("direccion", Rol.DIRECCION))
    assert cancelar(direccion, servicio).status_code == 403
    assert recargado(servicio).cancelado is None


def test_el_detalle_ofrece_cancelar_solo_si_esta_vigente(manager, datos):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    ruta = reverse("despacho:cancelar", args=[servicio.pk])
    detalle = reverse("despacho:servicio", args=[servicio.pk])
    assert ruta in manager.get(detalle).content.decode()
    cancelar(manager, servicio, "No viajan")
    contenido = manager.get(detalle).content.decode()
    assert ruta not in contenido
    assert "No viajan" in contenido


# CU-04.08, 5A: publicado y de un día que no terminó


def test_publicado_queda_con_la_cancelacion_pendiente(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    respuesta = cancelar(manager, servicio)
    respuesta = manager.get(respuesta.url)
    assert "pendiente de publicar" in mensajes(respuesta)
    marcado = respuesta.context["servicio"]
    assert marcado.cancelacion_pendiente
    assert marcado.pendiente
    assert "Cancelación pendiente" in respuesta.content.decode()
    # La versión publicada no cambia: el chofer sigue viendo el servicio
    (version,) = Version.objects.all()
    assert version.foto(servicio)["cancelado"] is False


def test_la_cancelacion_pendiente_figura_en_los_cambios(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    cancelar(manager, servicio)
    respuesta = manager.get(url("despacho:cambios"))
    (pendiente,) = respuesta.context["pendientes"]
    assert pendiente == servicio
    assert ("Estado", "Publicado", "Cancelado") in pendiente.diferencias


def test_publicar_la_cancelacion_la_lleva_a_la_version_nueva(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    cancelar(manager, servicio, "No viajan")
    resumen = cambios(manager, [servicio], accion="resumen")
    assert resumen.context["listos"] == [servicio]
    assert resumen.context["listos"][0].notificados == ["Marta Ibáñez"]
    respuesta = cambios(manager, [servicio])
    assert respuesta.status_code == 302
    version = Version.objects.ultima(DIA)
    assert version.numero == 2
    foto = version.foto(servicio)
    assert foto["cancelado"] is True
    assert foto["chofer"] == "Marta Ibáñez"
    servicio = recargado(servicio)
    assert not publicacion.pendiente(servicio, version)
    detalle = manager.get(reverse("despacho:servicio", args=[servicio.pk]))
    assert not detalle.context["servicio"].cancelacion_pendiente


def test_al_publicar_la_cancelacion_se_va_la_marca_de_revision(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    # Baja la capacidad del vehículo: entra en revisión (RF5.26)
    flota["combi"].capacidad = 3
    flota["combi"].save()
    manager.get(url("despacho:dia"))
    assert recargado(servicio).en_revision_desde is not None
    cancelar(manager, servicio)
    cambios(manager, [servicio])
    assert recargado(servicio).en_revision_desde is None


def test_con_la_cancelacion_pendiente_no_admite_otros_cambios(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    cancelar(manager, servicio)
    respuesta = asignar(manager, servicio, flota["ruben"], flota["auto"])
    assert respuesta.status_code == 302
    servicio = recargado(servicio)
    assert servicio.chofer == flota["marta"]
    edicion = manager.get(reverse("despacho:modificar", args=[servicio.pk]))
    assert edicion.status_code == 302


def test_la_cancelacion_se_publica_junto_con_el_servicio_que_lleva_la_reserva(
    manager, datos, flota
):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    familia = servicio.reservas.get().parte_reserva
    cancelar(manager, servicio)
    otro = armado(manager, [familia], inicio="10:00", fin="12:00")
    asignar(manager, otro, flota["ruben"], flota["auto"])
    # Comparten la reserva: se publican juntos (CU-04.10, 3E)
    cambios(manager, [servicio])
    version = Version.objects.ultima(DIA)
    assert version.foto(servicio)["cancelado"] is True
    assert version.foto(otro) is not None


def test_sin_publicar_el_dia_se_cancela_directo(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    respuesta = manager.get(cancelar(manager, servicio).url)
    assert not respuesta.context["servicio"].cancelacion_pendiente
    assert "pendiente" not in mensajes(respuesta)


def test_un_servicio_cancelado_que_no_estaba_publicado_no_queda_pendiente(
    manager, datos, flota
):
    listo(manager, datos, flota)
    publicar_dia(manager)
    nuevo = listo(manager, datos, flota, "Pareja Gómez", hora="15:00")
    cancelar(manager, nuevo)
    respuesta = manager.get(url("despacho:cambios"))
    assert respuesta.context["pendientes"] == []


# CU-04.08, 2C: día terminado


def test_en_un_dia_terminado_se_cancela_sin_pendiente(manager, datos, flota):
    antes = timezone.now() - timedelta(days=2)
    servicio = Servicio.objects.create(
        inicio_estimado=antes,
        fin_estimado=antes + timedelta(hours=1),
        vehiculo=flota["combi"],
        chofer=flota["marta"],
    )
    Version.objects.create(
        dia=servicio.dia,
        numero=1,
        hoja_de_ruta={"servicios": {str(servicio.pk): publicacion.foto(servicio)}},
        publicada_por=servicio.chofer.usuario,
    )
    respuesta = manager.get(cancelar(manager, servicio).url)
    marcado = respuesta.context["servicio"]
    assert marcado.cancelado is not None
    assert not marcado.cancelacion_pendiente
    assert "pendiente" not in mensajes(respuesta)


# CU-03.04, 2A: cancelar una parte de una ida y vuelta


def ida_y_vuelta(datos):
    return reserva(datos, "Familia Ríos", sentido="ida_y_vuelta", vuelta="18:00")


def cancelar_reserva(cliente, r, **datos_):
    return cliente.post(reverse("reservas:cancelar", args=[r.pk]), datos_)


def test_en_una_ida_y_vuelta_pide_que_se_cancela(manager, datos):
    r = ida_y_vuelta(datos)
    respuesta = manager.get(reverse("reservas:cancelar", args=[r.pk]))
    assert "que" in respuesta.context["form"].fields
    respuesta = cancelar_reserva(manager, r, motivo="No viajan")
    assert "que" in respuesta.context["form"].errors
    assert not Reserva.objects.get(pk=r.pk).partes.filter(cancelada__isnull=False)


def test_en_una_sola_parte_no_pregunta(manager, datos):
    r = reserva(datos, "Pareja Gómez")
    respuesta = manager.get(reverse("reservas:cancelar", args=[r.pk]))
    assert "que" not in respuesta.context["form"].fields


def test_cancela_solo_la_vuelta_y_la_ida_sigue_vigente(manager, datos):
    r = ida_y_vuelta(datos)
    ida = armado(manager, [parte(r, "ida")])
    vuelta = armado(manager, [parte(r, "vuelta")], inicio="17:30", fin="19:00")
    respuesta = cancelar_reserva(
        manager, r, que="vuelta", motivo="Vuelve por su cuenta"
    )
    assert respuesta.status_code == 302
    r = Reserva.objects.get(pk=r.pk)
    assert not r.cancelada
    assert parte(r, "ida").cancelada is None
    cancelada = parte(r, "vuelta")
    assert cancelada.cancelada is not None
    assert cancelada.motivo_cancelacion == "Vuelve por su cuenta"
    assert cancelada.cancelada_por.username == "manager"
    # La vuelta sale de su servicio; la ida sigue en el suyo
    assert not vuelta.reservas.exists()
    assert ida.reservas.get().parte_reserva.parte == "ida"
    detalle = manager.get(reverse("reservas:detalle", args=[r.pk]))
    assert detalle.context["estado"] == "Cubierta"
    assert "Vuelve por su cuenta" in detalle.content.decode()


def test_cancela_solo_la_ida(manager, datos):
    r = ida_y_vuelta(datos)
    cancelar_reserva(manager, r, que="ida", motivo="Llega por su cuenta")
    assert [p.parte for p in Reserva.objects.get(pk=r.pk).partes_vigentes] == ["vuelta"]


def test_con_una_parte_cancelada_cancelar_cancela_la_otra(manager, datos):
    r = ida_y_vuelta(datos)
    cancelar_reserva(manager, r, que="vuelta", motivo="Primero")
    respuesta = manager.get(reverse("reservas:cancelar", args=[r.pk]))
    assert "que" not in respuesta.context["form"].fields
    cancelar_reserva(manager, r, motivo="Después")
    r = Reserva.objects.get(pk=r.pk)
    assert r.cancelada
    assert parte(r, "vuelta").motivo_cancelacion == "Primero"
    assert parte(r, "ida").motivo_cancelacion == "Después"


def test_la_parte_cancelada_no_cambia_al_modificar_la_reserva(manager, datos):
    r = ida_y_vuelta(datos)
    cancelar_reserva(manager, r, que="vuelta", motivo="Vuelve por su cuenta")
    antes = parte(r, "vuelta").fecha_hora
    respuesta = editar(
        manager,
        r,
        sentido="ida",
        nombre_referencia="Familia Ríos Paz",
        vuelta_fecha_hora=f"{DIA.isoformat()}T20:00",
    )
    assert respuesta.status_code == 302
    r = Reserva.objects.get(pk=r.pk)
    assert r.nombre_referencia == "Familia Ríos Paz"
    # El sentido y la parte cancelada quedan como estaban (R9)
    assert r.sentido == "ida_y_vuelta"
    vuelta = parte(r, "vuelta")
    assert vuelta.fecha_hora == antes
    assert vuelta.cancelada is not None


def test_publicada_la_parte_cancelada_queda_pendiente(manager, datos, flota):
    r = ida_y_vuelta(datos)
    vuelta = armado(manager, [parte(r, "vuelta")], inicio="17:30", fin="19:00")
    asignar(manager, vuelta, flota["marta"], flota["combi"])
    publicar_dia(manager)
    cancelar_reserva(manager, r, que="vuelta", motivo="Vuelve por su cuenta")
    respuesta = manager.get(url("despacho:cambios"))
    assert respuesta.context["pendientes"] == [vuelta]


# CU-03.07. Copiar una reserva


def con_vuelo(datos):
    r = reserva(datos, "Familia Ríos", sentido="ida_y_vuelta", vuelta="18:00")
    r.tipo_traslado = "transfer_in"
    r.observaciones = "Llevan una silla de ruedas"
    r.save()
    for p, vuelo, hora in [("ida", "AR 1234", "10:05"), ("vuelta", "AR 1235", "19:40")]:
        cual = parte(r, p)
        cual.vuelo, cual.hora_vuelo = vuelo, hora
        cual.save()
    return r


def test_el_detalle_ofrece_copiar(manager, datos):
    r = reserva(datos, "Familia Ríos")
    contenido = manager.get(reverse("reservas:detalle", args=[r.pk])).content.decode()
    assert reverse("reservas:copiar", args=[r.pk]) in contenido


def test_copiar_abre_el_alta_con_los_datos_salvo_las_fechas(manager, datos):
    r = con_vuelo(datos)
    respuesta = manager.get(reverse("reservas:copiar", args=[r.pk]))
    assert respuesta.status_code == 200
    form = respuesta.context["form"]
    assert form.instance._state.adding
    inicial = form.initial
    assert inicial["nombre_referencia"] == "Familia Ríos"
    assert inicial["cliente"] == r.cliente_id
    assert inicial["sentido"] == "ida_y_vuelta"
    assert inicial["observaciones"] == "Llevan una silla de ruedas"
    assert inicial["ida_vuelo"] == "AR 1234"
    assert str(inicial["vuelta_hora_vuelo"]) == "19:40:00"
    assert "ida_fecha_hora" not in inicial
    assert "vuelta_fecha_hora" not in inicial
    assert "Copia de" in respuesta.content.decode()


def test_guardar_la_copia_crea_una_reserva_nueva(manager, datos):
    r = con_vuelo(datos)
    otro_dia = DIA + timedelta(days=7)
    datos_ = datos_reserva(
        r,
        ida_fecha_hora=f"{otro_dia.isoformat()}T10:30",
        vuelta_fecha_hora=f"{otro_dia.isoformat()}T18:00",
        ida_vuelo="AR 1234",
        ida_hora_vuelo="10:05",
        vuelta_vuelo="AR 1235",
        vuelta_hora_vuelo="19:40",
    )
    respuesta = manager.post(reverse("reservas:copiar", args=[r.pk]), datos_)
    assert respuesta.status_code == 302
    assert Reserva.objects.count() == 2
    copia = Reserva.objects.exclude(pk=r.pk).get()
    assert copia.nombre_referencia == "Familia Ríos"
    assert parte(copia, "ida").fecha_hora.date() == otro_dia
    # La original no cambia
    assert parte(Reserva.objects.get(pk=r.pk), "ida").fecha_hora.date() == DIA


def test_una_cancelada_se_copia_vigente(manager, datos):
    r = reserva(datos, "Familia Ríos")
    cancelar_reserva(manager, r, motivo="No viajan")
    detalle = manager.get(reverse("reservas:detalle", args=[r.pk])).content.decode()
    assert reverse("reservas:copiar", args=[r.pk]) in detalle
    datos_ = datos_reserva(r, ida_fecha_hora=f"{DIA.isoformat()}T11:00")
    manager.post(reverse("reservas:copiar", args=[r.pk]), datos_)
    copia = Reserva.objects.exclude(pk=r.pk).get()
    assert not copia.cancelada
    assert parte(copia, "ida").motivo_cancelacion == ""


def test_direccion_no_copia(datos, manager):
    r = reserva(datos, "Familia Ríos")
    direccion = Client()
    direccion.force_login(nuevo_usuario("direccion", Rol.DIRECCION))
    assert direccion.get(reverse("reservas:copiar", args=[r.pk])).status_code == 403
    detalle = direccion.get(reverse("reservas:detalle", args=[r.pk])).content.decode()
    assert reverse("reservas:copiar", args=[r.pk]) not in detalle


# Ajustes del contraste


def test_sin_reservas_lo_avisa_y_se_cancela(manager, datos):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    servicios.sacar(servicio.reservas.get())
    respuesta = manager.get(reverse("despacho:cancelar", args=[servicio.pk]))
    assert "no cubre ninguna reserva" in respuesta.content.decode()
    cancelar(manager, servicio)
    assert recargado(servicio).cancelado is not None


def test_la_cancelacion_no_se_publica_si_su_grupo_no_esta_listo(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    familia = servicio.reservas.get().parte_reserva
    pareja = parte(reserva(datos, "Pareja Gómez", pasajeros=1, destino="otro_hotel"))
    otro = armado(manager, [pareja])
    flota["auto"].capacidad = 6
    flota["auto"].save()
    asignar(manager, otro, flota["ruben"], flota["auto"])
    publicar_dia(manager)
    cancelar(manager, servicio)
    # La reserva pasa al otro servicio publicado, que después queda en conflicto
    assert modificar(manager, otro, [familia, pareja]).status_code == 302
    flota["auto"].capacidad = 3
    flota["auto"].save()
    resumen = cambios(manager, [servicio], accion="resumen")
    assert resumen.context["listos"] == []
    assert resumen.context["por_grupo"] == [servicio]
    cambios(manager, [servicio])
    assert Version.objects.ultima(DIA).numero == 1


def test_cancelar_una_parte_reacomoda_el_servicio_que_lleva_otras(manager, datos):
    r = ida_y_vuelta(datos)
    otra = reserva(datos, "Pareja Gómez", hora="18:00", destino="otro_hotel")
    servicio = armado(
        manager, [parte(r, "vuelta"), parte(otra)], inicio="17:30", fin="19:30"
    )
    assert "Hostal Los Ñires" in lugares(servicio)
    cancelar_reserva(manager, r, que="vuelta", motivo="Vuelve por su cuenta")
    assert [x.parte_reserva.reserva for x in servicio.reservas.all()] == [otra]
    assert lugares(servicio) == ["Aeropuerto de prueba", "Hostal Los Ñires"]


def test_copiar_una_reserva_con_una_parte_cancelada_la_copia_entera(manager, datos):
    r = con_vuelo(datos)
    cancelar_reserva(manager, r, que="vuelta", motivo="Vuelve por su cuenta")
    otro_dia = DIA + timedelta(days=7)
    datos_ = datos_reserva(
        r,
        ida_fecha_hora=f"{otro_dia.isoformat()}T10:30",
        vuelta_fecha_hora=f"{otro_dia.isoformat()}T18:00",
        ida_vuelo="AR 1234",
        ida_hora_vuelo="10:05",
        vuelta_vuelo="AR 1235",
        vuelta_hora_vuelo="19:40",
    )
    respuesta = manager.post(reverse("reservas:copiar", args=[r.pk]), datos_)
    assert respuesta.status_code == 302
    copia = Reserva.objects.exclude(pk=r.pk).get()
    assert [p.parte for p in copia.partes_vigentes] == ["ida", "vuelta"]
