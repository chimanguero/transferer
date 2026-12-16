"""Pruebas de CU-10.04, configurar los parámetros (entrega 1b). Datos inventados."""

from datetime import time, timedelta

import pytest
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone

from transferer.configuracion import parametros
from transferer.configuracion.models import PARAMETROS, Clave, ElementoLista, Parametro
from transferer.despacho import publicacion
from transferer.transversales import avisos
from transferer.transversales.models import RegistroCambio

pytestmark = pytest.mark.django_db

CIERRE = Clave.CIERRE_DE_TURNOS


def cambiar(cliente, clave, valor):
    return cliente.post(
        reverse("admin:configuracion_parametro_change", args=[clave]), {"valor": valor}
    )


def test_cada_parametro_tiene_su_valor_desde_la_instalacion():
    assert set(Parametro.objects.values_list("clave", flat=True)) == set(PARAMETROS)
    assert parametros.cierre_de_turnos() == time(4, 0)
    assert parametros.entero(Clave.FRECUENCIA_GPS) == 30


def test_el_administrador_cambia_un_parametro_y_rige_desde_que_se_guarda(
    administrador,
):
    respuesta = cambiar(administrador, Clave.FRECUENCIA_GPS, "20")
    assert respuesta.status_code == 302
    assert parametros.entero(Clave.FRECUENCIA_GPS) == 20


@pytest.mark.parametrize(
    "clave, valor",
    [
        (Clave.FRECUENCIA_GPS, "0"),
        (Clave.RADIO_PARADA, "-5"),
        (Clave.RADIO_PARADA, "cien"),
        (CIERRE, "25:00"),
        (CIERRE, "4"),
    ],
)
def test_un_dato_invalido_no_se_guarda(administrador, clave, valor):
    anterior = Parametro.objects.get(clave=clave).valor
    respuesta = cambiar(administrador, clave, valor)
    assert respuesta.status_code == 200
    assert respuesta.context["adminform"].form.errors["valor"]
    assert Parametro.objects.get(clave=clave).valor == anterior


def test_la_base_rechaza_un_valor_invalido():
    with pytest.raises(IntegrityError), transaction.atomic():
        Parametro.objects.filter(clave=Clave.RADIO_PARADA).update(valor="0")


def test_no_se_agregan_ni_se_borran_parametros(administrador):
    assert (
        administrador.get(reverse("admin:configuracion_parametro_add")).status_code
        == 403
    )
    url = reverse("admin:configuracion_parametro_delete", args=[CIERRE])
    assert administrador.post(url, {"post": "yes"}).status_code == 403
    assert Parametro.objects.filter(clave=CIERRE).exists()


@pytest.mark.parametrize("rol", ["manager", "direccion"])
def test_solo_el_administrador_ve_los_parametros(request, rol):
    cliente = request.getfixturevalue(rol)
    url = reverse("admin:configuracion_parametro_changelist")
    assert cliente.get(url).status_code == 302


def test_el_registro_guarda_el_valor_anterior_y_el_nuevo(administrador):
    cambiar(administrador, Clave.MARGEN_JORNADA, "90")
    cambio = RegistroCambio.objects.filter(
        entidad="configuracion.parametro", entidad_id=Clave.MARGEN_JORNADA
    ).latest("momento")
    assert cambio.antes["valor"] == "60"
    assert cambio.despues["valor"] == "90"
    assert cambio.usuario.username == "admin"


def test_el_cierre_de_turnos_fija_el_fin_del_dia(administrador):
    ahora = timezone.localtime()
    # El cierre, una hora después de ahora: todavía es el día anterior
    despues = (ahora + timedelta(hours=1)).strftime("%H:%M")
    if despues < ahora.strftime("%H:%M"):
        pytest.skip("Cerca de la medianoche")
    cambiar(administrador, CIERRE, despues)
    assert avisos.dia_en_curso() == ahora.date() - timedelta(days=1)
    assert not publicacion.dia_terminado(ahora.date() - timedelta(days=1))


# Listas (RNF12)


def elemento(nombre="Pinchadura", activo=True):
    return ElementoLista.objects.create(
        lista=ElementoLista.Lista.TIPO_INCIDENCIA, nombre=nombre, activo=activo
    )


def editar(cliente, item, **cambios):
    datos = {"nombre": item.nombre, "orden": item.orden, "activo": "on", **cambios}
    if not datos["activo"]:
        del datos["activo"]
    return cliente.post(
        reverse("admin:configuracion_elementolista_change", args=[item.pk]), datos
    )


def test_el_administrador_agrega_un_elemento(administrador):
    respuesta = administrador.post(
        reverse("admin:configuracion_elementolista_add"),
        {
            "lista": ElementoLista.Lista.TIPO_INCIDENCIA,
            "nombre": "Ruta cortada",
            "orden": 3,
            "activo": "on",
        },
    )
    assert respuesta.status_code == 302
    assert ElementoLista.objects.filter(nombre="Ruta cortada").exists()


def test_un_elemento_no_se_repite_en_su_lista(administrador):
    elemento("Pinchadura")
    otro = elemento("Choque")
    respuesta = editar(administrador, otro, nombre="pinchadura")
    assert respuesta.context["adminform"].form.errors["nombre"]


def test_cada_lista_conserva_un_elemento_activo(administrador):
    ElementoLista.objects.filter(lista=ElementoLista.Lista.TIPO_INCIDENCIA).update(
        activo=False
    )
    unico = elemento()
    respuesta = editar(administrador, unico, activo="")
    assert respuesta.status_code == 200
    unico.refresh_from_db()
    assert unico.activo
    elemento("Choque")
    assert editar(administrador, unico, activo="").status_code == 302
    unico.refresh_from_db()
    assert not unico.activo


def test_un_elemento_no_se_borra(administrador):
    item = elemento()
    url = reverse("admin:configuracion_elementolista_delete", args=[item.pk])
    assert administrador.post(url, {"post": "yes"}).status_code == 403
    assert ElementoLista.objects.filter(pk=item.pk).exists()
