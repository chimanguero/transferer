"""Pruebas de CU-09.04, exportar los servicios tercerizados a un proveedor, y CU-09.05,
exportar la lista de pasajeros para la frontera (1b). Decisión 458.

Datos inventados.
"""

from datetime import timedelta

import pytest
from django.test import Client
from django.urls import reverse

from tests import test_despacho
from tests.conftest import nuevo_usuario
from tests.test_despacho import DIA, armado, asignar, lugar, parte, reserva
from tests.test_exportacion import textos
from tests.test_publicacion import listo, publicar_dia
from tests.test_tercerizar import proveedor, tercerizar
from transferer.catalogos.models import Contacto, Pais, Proveedor
from transferer.cuentas.models import Rol
from transferer.reservas.models import Pasajero

pytestmark = pytest.mark.django_db

datos = test_despacho.datos
flota = test_despacho.flota
proveedor = proveedor

TERCERIZADOS = reverse("reportes:tercerizados")
FRONTERA = reverse("reportes:frontera")


def pasajero(r, nombre, **datos_):
    return Pasajero.objects.create(reserva=r, nombre=nombre, **datos_)


def mensajes(cliente, respuesta):
    return " ".join(str(m) for m in cliente.get(respuesta.url).context["messages"])


@pytest.fixture
def tercerizado(manager, datos, proveedor):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    r.contacto = Contacto.objects.create(
        nombre="Guía Paula", telefono="0000 15 999999", cliente=datos["cliente"]
    )
    r.observaciones = "Llevan esquíes"
    r.save()
    pasajero(r, "Ana", apellido="Pérez", documento="00000001", telefono="0000 15 1")
    pasajero(r, "Juan", observacion="Celíaco")
    servicio = armado(manager, [parte(r)])
    tercerizar(manager, servicio, proveedor)
    return servicio


# CU-09.04. Servicios tercerizados


def test_un_servicio_tercerizado_sin_publicar(manager, tercerizado):
    texto = textos(
        manager.get(TERCERIZADOS, {"servicio": tercerizado.pk, "formato": "xlsx"})
    )
    for esperado in (
        "Remises del Canal",
        "Familia Ríos",
        "Guía Paula",
        "0000 15 999999",
        "Llevan esquíes",
        "Ana Pérez",
        "Juan, Celíaco",
        "Hotel Bahía Lenga",
    ):
        assert esperado in texto


def test_no_lleva_montos_documentos_ni_telefonos_de_pasajeros(manager, tercerizado):
    texto = textos(
        manager.get(TERCERIZADOS, {"servicio": tercerizado.pk, "formato": "xlsx"})
    )
    for oculto in ("1.000", "ARS", "00000001", "0000 15 1 "):
        assert oculto not in texto


def test_el_pdf(manager, tercerizado):
    respuesta = manager.get(
        TERCERIZADOS, {"servicio": tercerizado.pk, "formato": "pdf"}
    )
    assert respuesta.content.startswith(b"%PDF")
    assert respuesta["Cache-Control"] == "no-store"


def test_los_del_proveedor_en_el_periodo(manager, datos, proveedor, tercerizado):
    otro_dia = DIA + timedelta(days=3)
    r = reserva(datos, "Pareja Gómez")
    r.partes.update(fecha_hora=r.partes.get().fecha_hora + timedelta(days=3))
    segundo = armado(manager, [parte(r)], dia=otro_dia)
    tercerizar(manager, segundo, proveedor)
    ajeno = armado(manager, [parte(reserva(datos, "Otro proveedor", hora="11:00"))])
    tercerizar(manager, ajeno, Proveedor.objects.create(nombre="Traslados Sur"))
    texto = textos(
        manager.get(
            TERCERIZADOS,
            {
                "proveedor": proveedor.pk,
                "desde": DIA.isoformat(),
                "hasta": otro_dia.isoformat(),
                "formato": "xlsx",
            },
        )
    )
    assert "Familia Ríos" in texto and "Pareja Gómez" in texto
    assert "Otro proveedor" not in texto
    solo_el_dia = textos(
        manager.get(
            TERCERIZADOS,
            {"proveedor": proveedor.pk, "desde": DIA.isoformat(), "formato": "xlsx"},
        )
    )
    assert "Pareja Gómez" not in solo_el_dia


def test_sin_servicios_lo_informa(manager, proveedor, db):
    respuesta = manager.get(
        TERCERIZADOS, {"proveedor": proveedor.pk, "desde": DIA.isoformat()}
    )
    assert respuesta.status_code == 302
    assert "no tiene servicios tercerizados" in mensajes(manager, respuesta)


def test_los_cancelados_no_figuran(manager, proveedor, tercerizado):
    manager.post(reverse("despacho:cancelar", args=[tercerizado.pk]), {"motivo": "x"})
    respuesta = manager.get(
        TERCERIZADOS, {"proveedor": proveedor.pk, "desde": DIA.isoformat()}
    )
    assert respuesta.status_code == 302


def test_un_servicio_propio_no_se_exporta_al_proveedor(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    assert manager.get(TERCERIZADOS, {"servicio": servicio.pk}).status_code == 404


def test_un_periodo_al_reves_o_muy_largo_no_se_exporta(manager, proveedor, db):
    for desde, hasta in (
        (DIA, DIA - timedelta(days=1)),
        (DIA, DIA + timedelta(days=90)),
    ):
        respuesta = manager.get(
            TERCERIZADOS,
            {
                "proveedor": proveedor.pk,
                "desde": desde.isoformat(),
                "hasta": hasta.isoformat(),
            },
        )
        assert "hasta dos meses" in mensajes(manager, respuesta)


def test_desde_el_servicio_y_el_despacho(manager, proveedor, tercerizado):
    detalle = manager.get(reverse("despacho:servicio", args=[tercerizado.pk]))
    assert f"{TERCERIZADOS}?servicio={tercerizado.pk}" in detalle.content.decode()
    dia = manager.get(reverse("despacho:dia"), {"dia": DIA.isoformat()})
    assert proveedor in dia.context["proveedores"]


def test_direccion_no_exporta(tercerizado):
    direccion = Client()
    direccion.force_login(nuevo_usuario("direccion", Rol.DIRECCION))
    assert direccion.get(TERCERIZADOS, {"servicio": tercerizado.pk}).status_code == 403
    assert direccion.get(FRONTERA, {"servicio": tercerizado.pk}).status_code == 403


# CU-09.05. Lista para la frontera


@pytest.fixture
def a_chile(manager, datos, flota):
    chile = lugar("Hotel de Punta Arenas")
    chile.pais = Pais.CHILE
    chile.save()
    datos["chile"] = chile
    cruza = reserva(datos, "Familia Ríos", pasajeros=2, destino="chile")
    pasajero(cruza, "Ana", apellido="Pérez", nacionalidad="Argentina", documento="0001")
    pasajero(cruza, "Juan", apellido="Gómez", nacionalidad="Uruguaya", documento="0002")
    local = reserva(datos, "Pareja Local", pasajeros=1)
    pasajero(local, "Lucía", apellido="Sosa", documento="0003")
    servicio = armado(manager, [parte(cruza), parte(local)])
    asignar(manager, servicio, flota["marta"], flota["combi"])
    return servicio


def test_la_lista_lleva_solo_las_reservas_que_cruzan(manager, a_chile):
    texto = textos(manager.get(FRONTERA, {"servicio": a_chile.pk, "formato": "xlsx"}))
    for esperado in ("Ana", "Pérez", "Argentina", "0001", "Uruguaya", "AA 000 AA"):
        assert esperado in texto
    assert "Marta Ibáñez" in texto
    assert "Lucía" not in texto and "0003" not in texto


def test_tercerizado_lleva_el_proveedor(manager, a_chile, proveedor):
    tercerizar(manager, a_chile, proveedor)
    texto = textos(manager.get(FRONTERA, {"servicio": a_chile.pk, "formato": "xlsx"}))
    assert "Tercerizado a Remises del Canal" in texto


def test_sin_reservas_que_crucen_no_se_exporta(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    respuesta = manager.get(FRONTERA, {"servicio": servicio.pk})
    assert respuesta.status_code == 302
    assert "no lleva reservas que crucen" in mensajes(manager, respuesta)


def test_las_advertencias_se_ven_en_el_servicio_y_no_impiden(manager, a_chile):
    cruza = Pasajero.objects.get(nombre="Juan").reserva
    Pasajero.objects.filter(nombre="Juan").update(documento="")
    publicar_dia(manager)
    pasajero(cruza, "Tercero", apellido="X", nacionalidad="Y", documento="0009")
    detalle = manager.get(reverse("despacho:servicio", args=[a_chile.pk]))
    contenido = detalle.content.decode()
    assert "cambios sin publicar" in contenido
    assert "La lista tiene 3 pasajeros y la reserva, 2." in contenido
    assert f"{FRONTERA}?servicio={a_chile.pk}" in contenido
    respuesta = manager.get(FRONTERA, {"servicio": a_chile.pk, "formato": "pdf"})
    assert respuesta.content.startswith(b"%PDF")


def test_incompleta_advierte_y_exporta_lo_que_hay(manager, a_chile):
    Pasajero.objects.filter(nombre="Juan").delete()
    detalle = manager.get(reverse("despacho:servicio", args=[a_chile.pk]))
    assert "lista de pasajeros está incompleta" in detalle.content.decode()
    texto = textos(manager.get(FRONTERA, {"servicio": a_chile.pk, "formato": "xlsx"}))
    assert "Ana" in texto


def test_repartida_advierte_que_va_la_lista_completa(manager, datos, flota, a_chile):
    cruza = Pasajero.objects.get(nombre="Ana").reserva
    otro = armado(manager, [parte(reserva(datos, "Otra", pasajeros=1))])
    asignar(manager, otro, flota["ruben"], flota["auto"])
    manager.post(
        reverse("despacho:repartir", args=[parte(cruza).pk]),
        {f"cantidad_{a_chile.pk}": 1, f"cantidad_{otro.pk}": 1},
    )
    detalle = manager.get(reverse("despacho:servicio", args=[otro.pk]))
    assert "va la lista completa" in detalle.content.decode()
    texto = textos(manager.get(FRONTERA, {"servicio": otro.pk, "formato": "xlsx"}))
    assert "Ana" in texto and "Juan" in texto
