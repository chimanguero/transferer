"""Pruebas de CU-04.10, revertir los cambios (3A a 3G), y de CU-04.08 5A.4, revertir la
cancelación pendiente de un servicio. Decisión 456.

Datos inventados.
"""

import pytest
from django.test import Client
from django.urls import reverse

from tests import test_despacho
from tests.conftest import nuevo_usuario
from tests.test_cancelar_y_copiar import cancelar
from tests.test_despacho import (
    DIA,
    armado,
    asignar,
    editar,
    modificar,
    parte,
    reserva,
)
from tests.test_publicacion import cambios, listo, publicar_dia, url
from transferer.cuentas.models import Rol
from transferer.despacho import publicacion, servicios
from transferer.despacho.models import Servicio, Version
from transferer.reservas.models import Pasajero, Reserva
from transferer.transversales.models import RegistroCambio

pytestmark = pytest.mark.django_db

datos = test_despacho.datos
flota = test_despacho.flota


def recargado(servicio):
    return Servicio.objects.get(pk=servicio.pk)


def pendientes(manager):
    return manager.get(url("despacho:cambios")).context["pendientes"]


def revertir(manager, servicios_):
    return cambios(manager, servicios_, accion="revertir")


def reserva_de(servicio):
    return servicio.reservas.get().parte_reserva.reserva


def mensajes(manager, respuesta):
    return " ".join(str(m) for m in manager.get(respuesta.url).context["messages"])


def sin_pendientes_y_como_publicado(manager, servicio):
    assert not pendientes(manager)
    version = Version.objects.ultima(DIA)
    assert publicacion.foto(recargado(servicio)) == version.foto(servicio)


# 3A. Revertir un servicio


def test_muestra_como_vuelve_antes_de_revertir(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    asignar(manager, servicio, flota["ruben"], flota["combi"])
    respuesta = cambios(manager, [servicio], accion="ver_reversion")
    assert respuesta.status_code == 200
    assert respuesta.context["reversion"]
    contenido = respuesta.content.decode()
    assert "Vuelve a" in contenido
    assert "Marta Ibáñez" in contenido
    # Mostrar no cambia nada
    assert recargado(servicio).chofer == flota["ruben"]


def test_revierte_el_chofer_sin_version_nueva(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    asignar(manager, servicio, flota["ruben"], flota["combi"])
    respuesta = revertir(manager, [servicio])
    assert respuesta.status_code == 302
    assert "Revertido" in mensajes(manager, respuesta)
    assert recargado(servicio).chofer == flota["marta"]
    assert Version.objects.filter(dia=DIA).count() == 1
    sin_pendientes_y_como_publicado(manager, servicio)


def test_revierte_el_horario_y_las_reservas_del_servicio(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    nueva = reserva(datos, "Pareja Gómez", hora="10:45", destino="otro_hotel")
    modificar(
        manager,
        servicio,
        [parte(reserva_de(servicio)), parte(nueva)],
        inicio="10:15",
        fin="12:30",
    )
    revertir(manager, [servicio])
    servicio = recargado(servicio)
    assert servicios.hora(servicio.inicio_estimado) == "10:00"
    assert not parte(nueva).servicios.exists()
    assert servicio.reservas.count() == 1
    sin_pendientes_y_como_publicado(manager, servicio)


def test_revierte_los_cambios_de_la_reserva(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    r = reserva_de(servicio)
    Pasajero.objects.create(reserva=r, nombre="Ana", nacionalidad="Argentina")
    publicar_dia(manager)
    editar(manager, r, observaciones="Silla de ruedas", nombre_referencia="Ríos")
    ana = r.pasajeros.get()
    ana_pk = ana.pk
    ana.delete()
    Pasajero.objects.create(reserva=r, nombre="Juan")
    revertir(manager, [servicio])
    r = Reserva.objects.get(pk=r.pk)
    assert r.nombre_referencia == "Familia Ríos"
    assert r.observaciones == ""
    # La lista vuelve entera, también lo que no baja a la tablet
    [vuelve] = r.pasajeros.all()
    assert (vuelve.pk, vuelve.nacionalidad) == (ana_pk, "Argentina")
    sin_pendientes_y_como_publicado(manager, servicio)


def test_la_reversion_queda_en_el_registro_con_quien(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    asignar(manager, servicio, flota["ruben"], flota["combi"])
    revertir(manager, [servicio])
    ultimo = (
        RegistroCambio.objects.filter(
            entidad="despacho.servicio", entidad_id=str(servicio.pk)
        )
        .order_by("momento")
        .last()
    )
    assert ultimo.usuario.username == "manager"
    assert ultimo.despues["chofer"] == "Marta Ibáñez"


# CU-04.08, 5A.4. La cancelación pendiente


def test_revertir_la_cancelacion_pendiente(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    cancelar(manager, servicio, "Se suspendió la excursión")
    assert recargado(servicio).cancelado
    revertir(manager, [servicio])
    servicio = recargado(servicio)
    assert servicio.cancelado is None
    assert servicio.motivo_cancelacion == ""
    assert servicio.reservas.count() == 1
    assert (servicio.vehiculo, servicio.chofer) == (flota["combi"], flota["marta"])
    sin_pendientes_y_como_publicado(manager, servicio)


# 3C. Conflictos


def test_revertir_que_rompe_rf410_revierte_y_queda_en_conflicto(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    # Marta deja el servicio y toma otro en el mismo horario
    asignar(manager, servicio, flota["ruben"], flota["auto"])
    otro = armado(
        manager,
        [parte(reserva(datos, "Pareja Gómez", hora="10:30", pasajeros=2))],
    )
    asignar(manager, otro, flota["marta"], flota["combi"])
    respuesta = revertir(manager, [servicio])
    assert "quedó en conflicto" in mensajes(manager, respuesta)
    # La marca de revisión, hasta que se resuelva (3F.2)
    servicio = recargado(servicio)
    assert servicio.chofer == flota["marta"]
    assert any("otro servicio" in m for m in servicios.conflictos(servicio))
    assert servicio.en_revision_desde is not None
    assert not publicacion.listo(servicio)


# 3D. Nunca publicado


def test_un_servicio_nunca_publicado_no_se_revierte(manager, datos, flota):
    listo(manager, datos, flota)
    publicar_dia(manager)
    nuevo = listo(manager, datos, flota, nombre="Pareja Gómez", hora="15:30")
    respuesta = revertir(manager, [nuevo])
    assert "Ningún servicio elegido estaba publicado" in mensajes(manager, respuesta)
    assert Servicio.objects.filter(pk=nuevo.pk).exists()


# 3E. Varios servicios con un mismo cambio


def test_una_reserva_repartida_se_revierte_en_todos_sus_servicios(
    manager, datos, flota
):
    r = reserva(datos, "Familia Ríos", pasajeros=6)
    primero = armado(manager, [parte(r)])
    asignar(manager, primero, flota["marta"], flota["combi"])
    segundo = armado(manager, [parte(reserva(datos, "Otra", pasajeros=1))])
    asignar(manager, segundo, flota["ruben"], flota["auto"])
    manager.post(
        reverse("despacho:repartir", args=[parte(r).pk]),
        {f"cantidad_{primero.pk}": 3, f"cantidad_{segundo.pk}": 3},
    )
    publicar_dia(manager)
    manager.post(
        reverse("despacho:repartir", args=[parte(r).pk]),
        {f"cantidad_{primero.pk}": 4, f"cantidad_{segundo.pk}": 2},
    )
    assert set(pendientes(manager)) == {primero, segundo}
    # Elegir uno revierte los dos
    revertir(manager, [primero])
    assert not pendientes(manager)
    cantidades = {f.servicio_id: f.cantidad_pasajeros for f in parte(r).servicios.all()}
    assert cantidades == {primero.pk: 3, segundo.pk: 3}


# 3F.3. Una reserva cubierta dos veces


def test_no_revierte_si_la_reserva_quedaria_cubierta_dos_veces(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    r = reserva_de(servicio)
    publicar_dia(manager)
    # La reserva pasa a otro servicio, sin publicar
    modificar(manager, servicio, [parte(reserva(datos, "Otra", pasajeros=1))])
    otro = armado(manager, [parte(r)], inicio="10:00", fin="12:00")
    respuesta = revertir(manager, [servicio])
    avisos = mensajes(manager, respuesta)
    assert "No se revirtió nada" in avisos
    assert "cubierta dos veces" in avisos
    assert recargado(
        servicio
    ).reservas.get().parte_reserva.reserva.nombre_referencia == ("Otra")
    assert otro.reservas.count() == 1


# 3G. La cancelación de una reserva no se revierte


def test_la_reserva_cancelada_sigue_afuera(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    r = reserva_de(servicio)
    otra = reserva(datos, "Pareja Gómez", pasajeros=2)
    respuesta = modificar(manager, servicio, [parte(r), parte(otra)])
    assert respuesta.status_code == 302, respuesta.context["form"].errors
    publicar_dia(manager)
    assert recargado(servicio).reservas.count() == 2
    manager.post(reverse("reservas:cancelar", args=[otra.pk]), {"motivo": "No viene"})
    asignar(manager, servicio, flota["ruben"], flota["combi"])
    revertir(manager, [servicio])
    servicio = recargado(servicio)
    assert servicio.chofer == flota["marta"]
    assert Reserva.objects.get(pk=otra.pk).cancelada
    assert [f.parte_reserva.reserva for f in servicio.reservas.all()] == [r]
    # Queda pendiente: la cancelación solo se publica
    assert pendientes(manager) == [servicio]


# Versiones publicadas antes de poder revertir


def test_una_version_sin_datos_para_revertir_no_se_revierte(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    version = Version.objects.ultima(DIA)
    # La base no deja cambiar una versión: se simula una vieja con otra versión nueva
    Version.objects.create(
        dia=DIA,
        numero=version.numero + 1,
        hoja_de_ruta={"servicios": version.hoja_de_ruta["servicios"]},
        publicada_por=version.publicada_por,
    )
    asignar(manager, servicio, flota["ruben"], flota["combi"])
    respuesta = revertir(manager, [servicio])
    assert "se publicó antes" in mensajes(manager, respuesta)
    assert recargado(servicio).chofer == flota["ruben"]


def test_direccion_no_revierte(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    asignar(manager, servicio, flota["ruben"], flota["combi"])
    direccion = Client()
    direccion.force_login(nuevo_usuario("direccion", Rol.DIRECCION))
    respuesta = revertir(direccion, [servicio])
    assert respuesta.status_code == 403
    assert recargado(servicio).chofer == flota["ruben"]


def test_revertir_la_cancelacion_saca_la_marca_de_revision(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    # Un conflicto deja la marca; cancelar lo deja pendiente
    Servicio.objects.filter(pk=servicio.pk).update(
        en_revision_desde=servicio.inicio_estimado
    )
    cancelar(manager, servicio, "Se suspendió")
    revertir(manager, [servicio])
    servicio = recargado(servicio)
    assert servicio.cancelado is None
    assert not servicios.conflictos(servicio)
    assert servicio.en_revision_desde is None
