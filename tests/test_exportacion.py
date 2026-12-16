"""Pruebas de CU-09.01 a 09.03: la hoja de ruta, la agenda del día y la agenda de un
chofer, en PDF y Excel. Entrega 1a, tajada 4c (decisiones 414 a 417, ADR 0022).

Datos inventados.
"""

from datetime import time
from io import BytesIO

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone
from openpyxl import load_workbook

from tests import test_despacho
from tests.conftest import nuevo_usuario
from tests.test_despacho import DIA, armado, asignar, editar, parte, reserva
from tests.test_publicacion import listo, publicar_dia
from transferer.catalogos.models import Contacto
from transferer.cuentas.models import Rol
from transferer.despacho.models import Version
from transferer.reportes import exportacion

pytestmark = pytest.mark.django_db

datos = test_despacho.datos
flota = test_despacho.flota


def exportar(cliente, nombre, formato="xlsx", dia=DIA, **extra):
    return cliente.get(
        reverse(f"reportes:{nombre}"),
        {"dia": dia.isoformat(), "formato": formato, **extra},
    )


def mensajes(cliente, respuesta):
    return " ".join(str(m) for m in cliente.get(respuesta.url).context["messages"])


@pytest.fixture
def direccion(db):
    """Dirección en su propio cliente web, aparte del de la manager."""
    cliente = Client()
    cliente.force_login(nuevo_usuario("direccion", Rol.DIRECCION))
    return cliente


def textos(respuesta):
    """Todas las celdas del Excel, como texto."""
    assert respuesta.status_code == 200
    assert respuesta["Content-Type"].startswith(
        "application/vnd.openxmlformats-officedocument.spreadsheetml"
    )
    libro = load_workbook(BytesIO(respuesta.content))
    assert len(libro.worksheets) == 1
    return " | ".join(
        str(celda)
        for fila in libro.active.iter_rows(values_only=True)
        for celda in fila
        if celda is not None
    )


@pytest.fixture
def cobra_chofer(datos):
    """Una reserva con contacto y monto que cobra el chofer."""
    r = reserva(datos, "Pareja Méndez", hora="15:30", pasajeros=2)
    r.quien_cobra = "chofer"
    r.moneda = "USD"
    r.contacto = Contacto.objects.create(
        nombre="Guía Paula", telefono="0000 15 999999", cliente=datos["cliente"]
    )
    r.save()
    return r


def publicado(manager, datos, flota, cobra_chofer):
    """Un día con un servicio de Marta y uno de Rubén, publicado."""
    de_marta = listo(manager, datos, flota)
    de_ruben = armado(manager, [parte(cobra_chofer)], inicio="15:00", fin="17:00")
    asignar(manager, de_ruben, flota["ruben"], flota["auto"])
    publicar_dia(manager)
    return de_marta, de_ruben


# CU-09.01. Exportar la hoja de ruta


def test_el_dia_sin_publicar_no_se_exporta(manager, datos, flota):
    listo(manager, datos, flota)
    respuesta = exportar(manager, "hoja_de_ruta")
    assert respuesta.status_code == 302
    assert respuesta.url.startswith(reverse("despacho:dia"))
    assert "no está publicado" in mensajes(manager, respuesta)


def test_la_hoja_de_ruta_lleva_la_version_y_sus_servicios(
    manager, datos, flota, cobra_chofer
):
    publicado(manager, datos, flota, cobra_chofer)
    texto = textos(exportar(manager, "hoja_de_ruta"))
    assert "Versión 1" in texto
    for esperado in (
        "Familia Ríos",
        "Pareja Méndez",
        "Marta Ibáñez",
        "AA 000 AA",
        "Agencia Faro Austral",
        "Aeropuerto de prueba",
        "Hotel Bahía Lenga",
    ):
        assert esperado in texto
    assert texto.index("Familia Ríos") < texto.index("Pareja Méndez")


def test_la_hoja_de_ruta_no_lleva_montos_ni_contactos(
    manager, datos, flota, cobra_chofer
):
    publicado(manager, datos, flota, cobra_chofer)
    texto = textos(exportar(manager, "hoja_de_ruta"))
    for oculto in ("1.000", "USD", "Guía Paula", "0000 15 999999"):
        assert oculto not in texto


def test_el_pdf_tiene_el_nombre_del_dia_y_la_version(
    manager, datos, flota, cobra_chofer
):
    publicado(manager, datos, flota, cobra_chofer)
    respuesta = exportar(manager, "hoja_de_ruta", formato="pdf")
    assert respuesta.status_code == 200
    assert respuesta["Content-Type"] == "application/pdf"
    assert respuesta.content.startswith(b"%PDF")
    disposicion = respuesta["Content-Disposition"]
    assert "attachment" in disposicion
    assert f"hoja-de-ruta-{DIA.isoformat()}-v1.pdf" in disposicion
    assert respuesta["Cache-Control"] == "no-store"


def test_los_cambios_sin_publicar_no_figuran(manager, datos, flota, cobra_chofer):
    publicado(manager, datos, flota, cobra_chofer)
    editar(manager, cobra_chofer, observaciones="Silla de ruedas")
    assert "Silla de ruedas" not in textos(exportar(manager, "hoja_de_ruta"))


def test_un_servicio_que_nunca_se_publico_no_figura(
    manager, datos, flota, cobra_chofer
):
    publicado(manager, datos, flota, cobra_chofer)
    armado(manager, [parte(reserva(datos, "Grupo Lago Escondido"))])
    assert "Grupo Lago Escondido" not in textos(exportar(manager, "hoja_de_ruta"))


def test_marca_lo_agregado_y_lo_cambiado_desde_la_primera_version(
    manager, datos, flota, cobra_chofer
):
    de_marta, de_ruben = publicado(manager, datos, flota, cobra_chofer)
    nuevo = listo(manager, datos, flota, nombre="Grupo Lago Escondido", hora="18:30")
    editar(manager, cobra_chofer, observaciones="Silla de ruedas")
    manager.post(
        reverse("despacho:cambios") + f"?dia={DIA.isoformat()}",
        {"servicios": [nuevo.pk, de_ruben.pk], "accion": "publicar"},
    )
    texto = textos(exportar(manager, "hoja_de_ruta"))
    assert "Versión 2" in texto
    assert "Silla de ruedas" in texto
    assert texto.count("Agregado") == 1
    assert texto.count("Cambiado") == 1
    assert texto.index("Cambiado") < texto.index("Agregado")


def test_marca_el_servicio_en_revision(manager, datos, flota, cobra_chofer):
    de_marta, _ = publicado(manager, datos, flota, cobra_chofer)
    de_marta.en_revision_desde = timezone.now()
    de_marta.save(update_fields=["en_revision_desde"])
    assert "En revisión por la oficina" in textos(exportar(manager, "hoja_de_ruta"))


def test_direccion_exporta_la_hoja_de_ruta_y_no_las_agendas(
    manager, direccion, datos, flota, cobra_chofer
):
    publicado(manager, datos, flota, cobra_chofer)
    assert exportar(direccion, "hoja_de_ruta").status_code == 200
    assert exportar(direccion, "agenda").status_code == 403
    respuesta = exportar(direccion, "agenda_chofer", chofer=flota["marta"].pk)
    assert respuesta.status_code == 403


def test_sin_ingresar_va_al_ingreso(client, db):
    respuesta = client.get(reverse("reportes:hoja_de_ruta"))
    assert respuesta.status_code == 302
    assert respuesta.url.startswith(reverse("account_login"))


# CU-09.02. Exportar la agenda del día


def test_la_agenda_del_dia_lleva_todos_los_datos(manager, datos, flota, cobra_chofer):
    publicado(manager, datos, flota, cobra_chofer)
    texto = textos(exportar(manager, "agenda"))
    for esperado in (
        "Versión 1",
        "Familia Ríos",
        "Pareja Méndez",
        "Marta Ibáñez",
        "Rubén Acosta",
        "USD 1.000",
        "Guía Paula",
        "0000 15 999999",
    ):
        assert esperado in texto


def test_la_agenda_del_dia_en_pdf(manager, datos, flota, cobra_chofer):
    publicado(manager, datos, flota, cobra_chofer)
    respuesta = exportar(manager, "agenda", formato="pdf")
    assert respuesta.content.startswith(b"%PDF")
    assert f"agenda-{DIA.isoformat()}-v1.pdf" in respuesta["Content-Disposition"]


# CU-09.03. Exportar la agenda de un chofer


def test_la_agenda_del_chofer_lleva_solo_sus_servicios(
    manager, datos, flota, cobra_chofer
):
    publicado(manager, datos, flota, cobra_chofer)
    texto = textos(exportar(manager, "agenda_chofer", chofer=flota["ruben"].pk))
    assert "Rubén Acosta" in texto
    assert "Pareja Méndez" in texto
    assert "Familia Ríos" not in texto
    for esperado in ("USD 1.000", "Guía Paula", "0000 15 999999", "AB 111 BB"):
        assert esperado in texto
    assert "Borrá este archivo al terminar el día." in texto


def test_el_monto_va_solo_si_cobra_el_chofer(manager, datos, flota, cobra_chofer):
    publicado(manager, datos, flota, cobra_chofer)
    texto = textos(exportar(manager, "agenda_chofer", chofer=flota["marta"].pk))
    assert "Familia Ríos" in texto
    assert "1.000" not in texto


def test_el_chofer_sin_servicios_no_tiene_agenda(manager, datos, flota):
    listo(manager, datos, flota)
    publicar_dia(manager)
    respuesta = exportar(manager, "agenda_chofer", chofer=flota["ruben"].pk)
    assert respuesta.status_code == 302
    assert "no tiene servicios" in mensajes(manager, respuesta)


def test_la_agenda_del_chofer_en_pdf(manager, datos, flota, cobra_chofer):
    publicado(manager, datos, flota, cobra_chofer)
    respuesta = exportar(manager, "agenda_chofer", "pdf", chofer=flota["ruben"].pk)
    assert respuesta.content.startswith(b"%PDF")
    assert "agenda-ruben-acosta" in respuesta["Content-Disposition"]


# Desde dónde (CU-09.01 a 09.03, decisión 417)


def test_el_dia_publicado_ofrece_las_exportaciones(
    manager, direccion, datos, flota, cobra_chofer
):
    publicado(manager, datos, flota, cobra_chofer)
    url = reverse("despacho:dia") + f"?dia={DIA.isoformat()}"
    pagina = manager.get(url).content.decode()
    assert reverse("reportes:hoja_de_ruta") in pagina
    assert reverse("reportes:agenda") in pagina
    assert reverse("reportes:agenda_chofer") in pagina
    pagina = direccion.get(url).content.decode()
    assert reverse("reportes:hoja_de_ruta") in pagina
    assert reverse("reportes:agenda") not in pagina


def test_el_dia_sin_publicar_no_ofrece_exportar(manager, datos, flota):
    listo(manager, datos, flota)
    url = reverse("despacho:dia") + f"?dia={DIA.isoformat()}"
    assert reverse("reportes:hoja_de_ruta") not in manager.get(url).content.decode()


def test_lo_que_todas_las_reservas_tienen_igual_va_una_vez(manager, datos, flota):
    """CU-09.01, datos en común: el cliente y el tipo de traslado van en el
    encabezado del servicio; si difieren, en cada reserva."""
    listo(manager, datos, flota)
    otra = reserva(datos, "Pareja Méndez", hora="10:45", pasajeros=2)
    otra.barco = "Crucero de prueba"
    otra.save()
    juntos = armado(
        manager,
        [parte(otra), parte(reserva(datos, "Grupo Lago Escondido", pasajeros=2))],
    )
    asignar(manager, juntos, flota["ruben"], flota["auto"])
    publicar_dia(manager)
    archivo = exportacion.hoja_de_ruta(Version.objects.ultima(DIA))
    solo, mezclado = (
        next(s for s in archivo.servicios if "Marta Ibáñez" in s.encabezado),
        next(s for s in archivo.servicios if "Rubén Acosta" in s.encabezado),
    )
    assert "Agencia Faro Austral" in solo.encabezado
    assert solo.en_encabezado == {1, 2}
    assert solo.filas[0][2] == ""
    assert mezclado.en_encabezado == {1}
    assert {f[2] for f in mezclado.filas} == {
        "Crucero de prueba",
        "Agencia Faro Austral",
    }


def test_el_monto_cero_no_figura(manager, datos, flota, cobra_chofer):
    cobra_chofer.monto = 0
    cobra_chofer.save()
    publicado(manager, datos, flota, cobra_chofer)
    texto = textos(exportar(manager, "agenda_chofer", chofer=flota["ruben"].pk))
    assert "Pareja Méndez" in texto
    assert "USD" not in texto


def test_un_texto_que_empieza_con_igual_no_es_una_formula(
    manager, datos, flota, cobra_chofer
):
    cobra_chofer.nombre_referencia = "=HYPERLINK(1)"
    cobra_chofer.save()
    publicado(manager, datos, flota, cobra_chofer)
    respuesta = exportar(manager, "agenda")
    hoja = load_workbook(BytesIO(respuesta.content)).active
    celdas = [c for fila in hoja.iter_rows() for c in fila if c.value]
    assert all(c.data_type != "f" for c in celdas)
    assert "=HYPERLINK(1)" in [c.value for c in celdas]


def test_el_chofer_con_solo_servicios_cancelados_figura_en_la_lista(
    manager, datos, flota, cobra_chofer
):
    _, de_ruben = publicado(manager, datos, flota, cobra_chofer)
    version = Version.objects.ultima(DIA)
    fotos = version.hoja_de_ruta["servicios"]
    fotos[str(de_ruben.pk)]["cancelado"] = True
    Version.objects.create(
        dia=DIA,
        numero=2,
        hoja_de_ruta={"servicios": fotos},
        publicada_por=version.publicada_por,
    )
    pagina = manager.get(reverse("despacho:dia") + f"?dia={DIA.isoformat()}")
    assert str(flota["ruben"].pk) in dict(pagina.context["choferes_publicados"])
    texto = textos(exportar(manager, "agenda_chofer", chofer=flota["ruben"].pk))
    assert "Cancelado" in texto


def test_una_fecha_que_no_existe_no_rompe(manager, datos, flota):
    """Va a hoy, como un día mal escrito (revisión de guardian-seguridad)."""
    assert (
        manager.get(reverse("despacho:dia"), {"dia": "2026-02-30"}).status_code == 200
    )
    respuesta = manager.get(reverse("reportes:hoja_de_ruta"), {"dia": "2026-02-30"})
    assert respuesta.status_code == 302


def test_el_vuelo_y_el_barco_van_con_su_hora(manager, datos, flota):
    """CU-03.01, 4: los datos propios del traslado, con su hora (decisión 436)."""
    con_vuelo = reserva(datos, "Familia Ríos")
    ida = parte(con_vuelo)
    ida.vuelo = "AR 1234"
    ida.hora_vuelo = time(10, 35)
    ida.save()
    con_barco = reserva(datos, "Pareja Méndez", pasajeros=2)
    con_barco.barco = "Crucero de prueba"
    con_barco.hora_barco = time(7, 0)
    con_barco.save()
    servicio = armado(manager, [ida, parte(con_barco)])
    asignar(manager, servicio, flota["marta"], flota["combi"])
    publicar_dia(manager)
    for nombre in ("hoja_de_ruta", "agenda"):
        texto = textos(exportar(manager, nombre))
        assert "AR 1234, 10:35" in texto
        assert "Crucero de prueba, 07:00" in texto


def test_una_version_sin_las_horas_se_exporta_igual(manager, datos, flota):
    """Las versiones publicadas antes de la decisión 436 no tienen las horas."""
    listo(manager, datos, flota)
    publicar_dia(manager)
    version = Version.objects.ultima(DIA)
    fotos = version.hoja_de_ruta["servicios"]
    for foto in fotos.values():
        for r in foto["reservas"]:
            del r["hora_vuelo"], r["hora_barco"]
    Version.objects.create(
        dia=DIA,
        numero=2,
        hoja_de_ruta={"servicios": fotos},
        publicada_por=version.publicada_por,
    )
    assert "Familia Ríos" in textos(exportar(manager, "agenda"))
