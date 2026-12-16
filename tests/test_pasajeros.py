"""Pruebas de CU-03.03, cargar la lista de pasajeros (1b). Decisiones 454 y 455.

Datos inventados.
"""

from datetime import timedelta
from io import BytesIO

import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from openpyxl import Workbook

from tests import test_despacho
from tests.test_despacho import (
    DIA,
    armado,
    asignar,
    datos_reserva,
    lugar,
    parte,
    reserva,
)
from tests.test_exportacion import direccion, exportar, textos
from tests.test_publicacion import listo, publicar_dia, url
from transferer.catalogos.models import Pais
from transferer.despacho import publicacion
from transferer.despacho.models import Version
from transferer.reservas.models import Pasajero, Reserva
from transferer.transversales.models import RegistroCambio

pytestmark = pytest.mark.django_db

datos = test_despacho.datos
flota = test_despacho.flota
direccion = direccion

ANA = {
    "nombre": "Ana",
    "apellido": "Pérez",
    "nacionalidad": "Argentina",
    "documento": "00000001",
    "telefono": "0000 15 100001",
    "observacion": "Vegetariana",
}
JUAN = {
    "nombre": "Juan",
    "apellido": "Gómez",
    "nacionalidad": "Uruguaya",
    "documento": "00000002",
    "telefono": "",
    "observacion": "",
}


def pagina(r):
    return reverse("reservas:pasajeros", args=[r.pk])


def guardar(cliente, r, filas, extra=None):
    """Como el navegador: cada fila con su id, si ya estaba cargada, y quitar."""
    datos_ = {
        "pasajeros-TOTAL_FORMS": len(filas),
        "pasajeros-INITIAL_FORMS": 0,
    }
    for i, fila in enumerate(filas):
        for campo, valor in fila.items():
            if campo == "quitar":
                if valor:
                    datos_[f"pasajeros-{i}-quitar"] = "on"
                continue
            datos_[f"pasajeros-{i}-{campo}"] = valor
    datos_.update(extra or {})
    return cliente.post(pagina(r), datos_)


def nombres(r):
    return [p.nombre for p in Reserva.objects.get(pk=r.pk).pasajeros.all()]


def a_chile(datos):
    destino = lugar("Hotel de Punta Arenas")
    destino.pais = Pais.CHILE
    destino.save()
    datos["chile"] = destino
    return reserva(datos, "Familia Ríos", pasajeros=2, destino="chile")


def excel(filas):
    libro = Workbook()
    for fila in filas:
        libro.active.append(fila)
    salida = BytesIO()
    libro.save(salida)
    return SimpleUploadedFile("lista.xlsx", salida.getvalue())


def importar(cliente, r, archivo):
    return cliente.post(pagina(r), {"importar": "1", "planilla": archivo})


# Camino principal


def test_el_detalle_ofrece_cargar_la_lista(manager, datos):
    r = reserva(datos, "Familia Ríos")
    contenido = manager.get(reverse("reservas:detalle", args=[r.pk])).content.decode()
    assert pagina(r) in contenido
    assert "Sin pasajeros cargados" in contenido


def test_muestra_la_cantidad_y_filas_hasta_completarla(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=3)
    respuesta = manager.get(pagina(r))
    assert respuesta.status_code == 200
    assert respuesta.context["cargados"] == 0
    assert len(respuesta.context["formset"].forms) == 3


def test_carga_los_pasajeros_y_los_muestra(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    respuesta = guardar(manager, r, [ANA, JUAN])
    assert respuesta.status_code == 302
    assert respuesta.url == reverse("reservas:detalle", args=[r.pk])
    ana, juan = Reserva.objects.get(pk=r.pk).pasajeros.all()
    assert (ana.nombre, ana.documento, ana.observacion) == (
        "Ana",
        "00000001",
        "Vegetariana",
    )
    assert juan.apellido == "Gómez"
    detalle = manager.get(respuesta.url).content.decode()
    assert "Ana Pérez" in detalle
    assert "00000002" in detalle


def test_todos_los_datos_son_optativos_y_las_filas_vacias_no_cuentan(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=3)
    guardar(manager, r, [{"nombre": "Ana"}, {}, {"documento": "00000003"}])
    assert Reserva.objects.get(pk=r.pk).pasajeros.count() == 2


def test_conserva_el_orden_de_carga(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    guardar(manager, r, [{"nombre": "Zoe"}, {"nombre": "Ana"}])
    assert nombres(r) == ["Zoe", "Ana"]


def test_sumar_una_fila_no_guarda_ni_pierde_lo_escrito(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=1)
    respuesta = guardar(manager, r, [ANA], extra={"sumar": "1"})
    assert respuesta.status_code == 200
    formset = respuesta.context["formset"]
    assert len(formset.forms) == 2
    assert 'value="Ana"' in respuesta.content.decode()
    assert not Pasajero.objects.exists()


# 3A. Corregir o quitar


def cargados(r):
    return [
        {"id": p.pk, **{c: getattr(p, c) for c in ANA}}
        for p in Reserva.objects.get(pk=r.pk).pasajeros.all()
    ]


def test_corrige_un_pasajero_sin_crear_otro(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    guardar(manager, r, [ANA, JUAN])
    filas = cargados(r)
    filas[1]["documento"] = "00000009"
    guardar(manager, r, filas)
    pasajeros = list(Reserva.objects.get(pk=r.pk).pasajeros.all())
    assert [p.pk for p in pasajeros] == [f["id"] for f in filas]
    assert pasajeros[1].documento == "00000009"


def test_quita_un_pasajero_que_no_viaja(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    guardar(manager, r, [ANA, JUAN])
    filas = cargados(r)
    filas[0]["quitar"] = True
    guardar(manager, r, filas)
    assert nombres(r) == ["Juan"]


def test_un_id_de_otra_reserva_no_se_guarda(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=1)
    otra = reserva(datos, "Pareja Gómez", pasajeros=1)
    guardar(manager, otra, [ANA])
    ajeno = otra.pasajeros.get()
    respuesta = guardar(manager, r, [{"id": ajeno.pk, "nombre": "Pisado"}])
    assert respuesta.status_code == 200
    assert Pasajero.objects.get(pk=ajeno.pk).nombre == "Ana"
    assert not r.pasajeros.exists()


# 3B y 3C. Importar desde una planilla


def test_importar_un_excel_muestra_los_pasajeros_sin_guardar(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    archivo = excel(
        [
            ["Nombre", "Apellido", "Nacionalidad", "Documento", "Teléfono", "Obs"],
            ["Ana", "Pérez", "Argentina", 30111222, None, "Celíaca"],
            ["Juan", "Gómez", "Uruguaya", "A123", "0000 15 100002"],
        ]
    )
    respuesta = importar(manager, r, archivo)
    assert respuesta.status_code == 200
    assert respuesta.context["importada"] == 2
    iniciales = [f.initial for f in respuesta.context["formset"].forms]
    assert iniciales[0]["documento"] == "30111222"
    assert iniciales[0]["observacion"] == "Celíaca"
    assert iniciales[1]["telefono"] == "0000 15 100002"
    assert not Pasajero.objects.exists()


def test_importar_un_csv_con_punto_y_coma(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    contenido = "Ana;Pérez;Argentina;00000001\nJuan;Gómez;Uruguaya;00000002\n"
    archivo = SimpleUploadedFile("lista.csv", contenido.encode("cp1252"))
    respuesta = importar(manager, r, archivo)
    iniciales = [f.initial for f in respuesta.context["formset"].forms]
    assert [i["apellido"] for i in iniciales] == ["Pérez", "Gómez"]


def test_guardar_lo_importado_reemplaza_la_lista(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    guardar(manager, r, [{"nombre": "Viejo"}])
    contenido = manager.get(pagina(r)).content.decode()
    assert "reemplaza la lista actual" in contenido
    # Lo importado vuelve del navegador sin id
    guardar(manager, r, [ANA, JUAN])
    assert nombres(r) == ["Ana", "Juan"]


@pytest.mark.parametrize(
    "archivo",
    [
        SimpleUploadedFile("lista.xlsx", b"no es un excel"),
        SimpleUploadedFile("lista.pdf", b"%PDF"),
        SimpleUploadedFile("lista.csv", b"Nombre;Apellido\n"),
    ],
    ids=["excel-roto", "otro-formato", "sin-pasajeros"],
)
def test_una_planilla_ilegible_no_cambia_la_lista(manager, datos, archivo):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    guardar(manager, r, [ANA])
    respuesta = importar(manager, r, archivo)
    assert respuesta.status_code == 200
    assert respuesta.context["importar"].errors["planilla"]
    assert "importada" not in respuesta.context
    assert nombres(r) == ["Ana"]


# 5A, 5B y 5C. Advertencias


def test_cruza_a_chile_con_la_lista_incompleta(manager, datos):
    r = a_chile(datos)
    advertencia = "Cruza a Chile y la lista de pasajeros está incompleta."
    assert advertencia in Reserva.objects.get(pk=r.pk).advertencias
    # Dos pasajeros, pero a uno le falta el documento
    guardar(manager, r, [ANA, {**JUAN, "documento": ""}])
    assert advertencia in Reserva.objects.get(pk=r.pk).advertencias


def test_con_la_lista_completa_deja_de_advertir(manager, datos):
    r = a_chile(datos)
    guardar(manager, r, [ANA, JUAN])
    assert Reserva.objects.get(pk=r.pk).advertencias == []


def test_sin_cruzar_a_chile_no_pide_la_lista(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    assert Reserva.objects.get(pk=r.pk).advertencias == []


def test_mas_pasajeros_que_la_reserva_advierte_y_guarda(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=1)
    respuesta = guardar(manager, r, [ANA, JUAN])
    assert respuesta.status_code == 302
    assert Reserva.objects.get(pk=r.pk).advertencias == [
        "La lista tiene 2 pasajeros y la reserva, 1."
    ]


# Precondición y permisos


def test_la_reserva_cancelada_no_carga_la_lista(manager, datos):
    r = reserva(datos, "Familia Ríos")
    r.cancelar(get_user_model().objects.get(username="manager"), "Llueve")
    respuesta = manager.get(pagina(r))
    assert respuesta.status_code == 302
    assert respuesta.url == reverse("reservas:detalle", args=[r.pk])


def test_direccion_ve_la_lista_y_no_la_cambia(manager, direccion, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=1)
    guardar(manager, r, [ANA])
    detalle = direccion.get(reverse("reservas:detalle", args=[r.pk])).content.decode()
    assert "Ana Pérez" in detalle
    assert pagina(r) not in detalle
    assert direccion.get(pagina(r)).status_code == 403


# 5D. Pendiente de publicar y la hoja de ruta


def test_con_un_servicio_publicado_queda_pendiente(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    r = servicio.reservas.get().parte_reserva.reserva
    respuesta = guardar(manager, r, [ANA])
    avisos = " ".join(str(m) for m in manager.get(respuesta.url).context["messages"])
    assert "pendiente de publicar" in avisos
    [pendiente] = manager.get(url("despacho:cambios")).context["pendientes"]
    assert pendiente == servicio
    assert (
        "Familia Ríos: lista de pasajeros",
        "Sin cargar",
        "1 cargados",
    ) in pendiente.diferencias


def test_la_nacionalidad_no_baja_a_la_tablet(manager, datos, flota):
    """La tablet muestra nombre, teléfono, documento y observación (R13)."""
    servicio = listo(manager, datos, flota)
    r = servicio.reservas.get().parte_reserva.reserva
    guardar(manager, r, [ANA])
    publicar_dia(manager)
    filas = cargados(r)
    filas[0]["nacionalidad"] = "Chilena"
    guardar(manager, r, filas)
    assert not manager.get(url("despacho:cambios")).context["pendientes"]
    [en_foto] = publicacion.foto(servicio)["reservas"][0]["pasajeros"]
    assert en_foto == {
        "nombre": "Ana Pérez",
        "documento": "00000001",
        "telefono": "0000 15 100001",
        "observacion": "Vegetariana",
    }


def test_lo_publicado_sin_lista_no_queda_pendiente(manager, datos, flota):
    """Las versiones publicadas antes de la lista no la tienen."""
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    version = Version.objects.ultima(DIA)
    assert "pasajeros" not in version.foto(servicio)["reservas"][0]
    assert not publicacion.pendiente(servicio, version)


def test_una_reserva_repartida_publica_sus_servicios_juntos(manager, datos, flota):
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
    guardar(manager, r, [ANA])
    pendientes = manager.get(url("despacho:cambios")).context["pendientes"]
    assert set(pendientes) == {primero, segundo}
    assert len(publicacion.grupos(pendientes)) == 1


def test_la_hoja_de_ruta_lleva_nombres_y_la_agenda_todo(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    r = servicio.reservas.get().parte_reserva.reserva
    guardar(manager, r, [ANA, {"nombre": "Juan"}])
    publicar_dia(manager)
    agenda = textos(exportar(manager, "agenda"))
    assert "Ana Pérez, doc. 00000001, tel. 0000 15 100001, Vegetariana" in agenda
    assert "Juan" in agenda
    hoja = textos(exportar(manager, "hoja_de_ruta"))
    assert "Ana Pérez, Vegetariana" in hoja
    for oculto in ("00000001", "0000 15 100001"):
        assert oculto not in hoja


# CU-03.07. La copia lleva la lista


def test_la_copia_lleva_la_lista_de_la_original(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    guardar(manager, r, [ANA, JUAN])
    formulario = manager.get(reverse("reservas:copiar", args=[r.pk]))
    assert "Lleva su lista de" in formulario.content.decode()
    otro_dia = DIA + timedelta(days=7)
    datos_ = datos_reserva(r, ida_fecha_hora=f"{otro_dia.isoformat()}T10:30")
    respuesta = manager.post(reverse("reservas:copiar", args=[r.pk]), datos_)
    assert respuesta.status_code == 302
    copia = Reserva.objects.exclude(pk=r.pk).get()
    assert nombres(copia) == ["Ana", "Juan"]
    # Pasajeros nuevos: la original conserva los suyos
    assert nombres(r) == ["Ana", "Juan"]
    assert not set(copia.pasajeros.values_list("pk", flat=True)) & set(
        r.pasajeros.values_list("pk", flat=True)
    )


# RF10.3. El registro de cambios


def test_el_registro_guarda_altas_cambios_y_bajas_de_pasajeros(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    guardar(manager, r, [ANA, JUAN])
    filas = cargados(r)
    filas[0]["telefono"] = "0000 15 100009"
    filas[1]["quitar"] = True
    guardar(manager, r, filas)
    acciones = list(
        RegistroCambio.objects.filter(entidad="reservas.pasajero")
        .order_by("momento")
        .values_list("accion", flat=True)
    )
    assert acciones == ["alta", "alta", "cambio", "borrado"]
    cambio = RegistroCambio.objects.get(entidad="reservas.pasajero", accion="cambio")
    assert cambio.usuario.username == "manager"
    # Datos personales sin el valor (Ley 25.326)
    assert cambio.antes["telefono"] == "Sin mostrar"
    assert cambio.despues["telefono"] == "Sin mostrar (cambió)"
    historial = manager.get(
        reverse("transversales:registro"),
        {"entidad": "reservas.reserva", "id": r.pk},
    ).context["cambios"]
    assert "reservas.pasajero" in {c.entidad for c in historial}


def test_guardar_sin_cambios_no_registra(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=1)
    guardar(manager, r, [ANA])
    antes = RegistroCambio.objects.count()
    guardar(manager, r, cargados(r))
    assert RegistroCambio.objects.count() == antes


# Archivos armados para tumbar el servidor (guardián de seguridad)


def test_una_planilla_de_mas_de_un_mega_no_se_lee(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=1)
    archivo = SimpleUploadedFile("lista.csv", b"Ana;" * 300_000)
    respuesta = importar(manager, r, archivo)
    assert "1 MB" in " ".join(respuesta.context["importar"].errors["planilla"])


def test_un_excel_con_una_fila_lejana_corta_la_lectura(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=1)
    libro = Workbook()
    libro.active["A1"] = "Ana"
    libro.active["A1048576"] = "Lejos"
    salida = BytesIO()
    libro.save(salida)
    respuesta = importar(
        manager, r, SimpleUploadedFile("lista.xlsx", salida.getvalue())
    )
    assert respuesta.status_code == 200
    assert [f.initial["nombre"] for f in respuesta.context["formset"].forms] == ["Ana"]


def test_mas_de_200_filas_no_se_importan(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=1)
    contenido = "".join(f"P{i};X\n" for i in range(201))
    respuesta = importar(
        manager, r, SimpleUploadedFile("lista.csv", contenido.encode())
    )
    assert "más de 200" in " ".join(respuesta.context["importar"].errors["planilla"])


def test_sumar_con_un_total_manipulado_no_da_error(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=1)
    respuesta = manager.post(
        pagina(r),
        {"sumar": "1", "pasajeros-TOTAL_FORMS": "abc", "pasajeros-INITIAL_FORMS": 0},
    )
    assert respuesta.status_code == 200
