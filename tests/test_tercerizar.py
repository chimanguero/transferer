"""Pruebas de CU-04.07, tercerizar un servicio (1b): camino principal, 3A, 3B, 5A, 5B y
6B, y lo tercerizado en la agenda y en la hoja de ruta. Decisión 446.

Datos inventados.
"""

from decimal import Decimal

import pytest
from django.urls import reverse

from tests import test_despacho
from tests.test_despacho import DIA, armado, asignar, parte, reserva
from tests.test_publicacion import cambios, listo, publicar_dia, url
from transferer.catalogos.models import PeriodoNoDisponible, Proveedor
from transferer.despacho import publicacion, servicios
from transferer.despacho.models import Servicio, Version
from transferer.reportes import exportacion

pytestmark = pytest.mark.django_db

datos = test_despacho.datos
flota = test_despacho.flota


@pytest.fixture
def proveedor(db):
    return Proveedor.objects.create(nombre="Remises del Canal")


def tercerizar(cliente, servicio, proveedor):
    return cliente.post(
        reverse("despacho:tercerizar", args=[servicio.pk]),
        {"proveedor": proveedor.pk if proveedor else ""},
    )


def recargado(servicio):
    return Servicio.objects.get(pk=servicio.pk)


def que_cobra_el_chofer(datos, nombre="Familia Ríos", hora="10:30"):
    r = reserva(datos, nombre, hora=hora)
    r.quien_cobra = "chofer"
    r.monto = Decimal("85000")
    r.save()
    return r


def mensajes(respuesta):
    return " ".join(str(m) for m in respuesta.context["messages"])


# Camino principal


def test_muestra_los_proveedores_activos(manager, datos, proveedor):
    Proveedor.objects.create(nombre="Traslados del Fin", activo=False)
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    respuesta = manager.get(reverse("despacho:tercerizar", args=[servicio.pk]))
    assert respuesta.status_code == 200
    assert list(respuesta.context["form"].fields["proveedor"].queryset) == [proveedor]


def test_terceriza_y_libera_el_vehiculo_y_el_chofer(manager, datos, flota, proveedor):
    servicio = listo(manager, datos, flota)
    respuesta = tercerizar(manager, servicio, proveedor)
    assert respuesta.status_code == 302
    servicio = recargado(servicio)
    assert servicio.proveedor == proveedor
    assert servicio.vehiculo is None and servicio.chofer is None
    assert servicio.completo
    vehiculos, choferes = servicios.disponibilidad(
        servicio.inicio_estimado, servicio.fin_estimado
    )
    assert dict(vehiculos)[flota["combi"]] == []
    assert dict(choferes)[flota["marta"]] == []
    detalle = manager.get(reverse("despacho:servicio", args=[servicio.pk]))
    assert "Remises del Canal" in detalle.content.decode()


def test_el_proveedor_es_obligatorio(manager, datos):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    respuesta = tercerizar(manager, servicio, None)
    assert "proveedor" in respuesta.context["form"].errors
    assert recargado(servicio).proveedor is None


def test_un_servicio_cancelado_no_se_terceriza(manager, datos, proveedor):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    manager.post(reverse("despacho:cancelar", args=[servicio.pk]), {"motivo": ""})
    assert tercerizar(manager, servicio, proveedor).status_code == 302
    assert recargado(servicio).proveedor is None


def test_el_detalle_ofrece_tercerizar(manager, datos):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    detalle = manager.get(reverse("despacho:servicio", args=[servicio.pk]))
    assert reverse("despacho:tercerizar", args=[servicio.pk]) in (
        detalle.content.decode()
    )


# 3A. Ya estaba tercerizado


def test_cambia_el_proveedor(manager, datos, proveedor):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    tercerizar(manager, servicio, proveedor)
    otro = Proveedor.objects.create(nombre="Traslados del Fin")
    tercerizar(manager, servicio, otro)
    assert recargado(servicio).proveedor == otro


def test_un_proveedor_desactivado_se_conserva(manager, datos, proveedor):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    tercerizar(manager, servicio, proveedor)
    proveedor.activo = False
    proveedor.save()
    respuesta = manager.get(reverse("despacho:tercerizar", args=[servicio.pk]))
    assert proveedor in respuesta.context["form"].fields["proveedor"].queryset
    assert tercerizar(manager, servicio, proveedor).status_code == 302


# 3B. Reservas que cobra el chofer


def test_advierte_y_pasa_a_cobrar_la_oficina(manager, datos, proveedor):
    r = que_cobra_el_chofer(datos)
    servicio = armado(manager, [parte(r)])
    en_servicio = servicio.reservas.get()
    assert en_servicio.monto_a_cobrar == Decimal("85000")
    respuesta = manager.get(reverse("despacho:tercerizar", args=[servicio.pk]))
    assert respuesta.context["cobra_el_chofer"] == [r]
    tercerizar(manager, servicio, proveedor)
    en_servicio.refresh_from_db()
    assert en_servicio.monto_a_cobrar is None
    assert en_servicio.moneda_a_cobrar == ""
    # La reserva conserva su monto y su moneda
    r.refresh_from_db()
    assert (r.quien_cobra, r.monto, r.moneda) == ("chofer", Decimal("85000"), "ARS")


def test_modificar_un_tercerizado_no_vuelve_a_cobrar_el_chofer(
    manager, datos, proveedor
):
    r = que_cobra_el_chofer(datos)
    servicio = armado(manager, [parte(r)])
    tercerizar(manager, servicio, proveedor)
    test_despacho.modificar(manager, servicio, [parte(r)], inicio="10:15")
    assert servicio.reservas.get().monto_a_cobrar is None


# 5A. Conflictos


def test_resuelve_la_capacidad_superada(manager, datos, flota, proveedor):
    servicio = listo(manager, datos, flota)
    flota["combi"].capacidad = 3
    flota["combi"].save()
    assert servicios.conflictos(recargado(servicio))
    tercerizar(manager, servicio, proveedor)
    assert servicios.conflictos(recargado(servicio)) == []


def test_sin_reservas_sigue_en_conflicto(manager, datos, proveedor):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    servicios.sacar(servicio.reservas.get())
    tercerizar(manager, servicio, proveedor)
    assert servicios.conflictos(recargado(servicio)) == ["No tiene reservas."]


def test_publicado_y_resuelto_sigue_en_revision_hasta_publicar(
    manager, datos, flota, proveedor
):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    flota["combi"].capacidad = 3
    flota["combi"].save()
    manager.get(url("despacho:dia"))
    assert recargado(servicio).en_revision_desde is not None
    tercerizar(manager, servicio, proveedor)
    assert recargado(servicio).en_revision_desde is not None
    cambios(manager, [servicio])
    assert recargado(servicio).en_revision_desde is None


# 5B. Publicado


def test_publicado_queda_pendiente_y_avisa_al_chofer(manager, datos, flota, proveedor):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    tercerizar(manager, servicio, proveedor)
    respuesta = manager.get(url("despacho:cambios"))
    (pendiente,) = respuesta.context["pendientes"]
    assert ("Tercerizado a", "-", "Remises del Canal") in pendiente.diferencias
    resumen = cambios(manager, [servicio], accion="resumen")
    assert resumen.context["listos"][0].notificados == ["Marta Ibáñez"]
    cambios(manager, [servicio])
    foto = Version.objects.ultima(DIA).foto(servicio)
    assert foto["proveedor"] == "Remises del Canal"
    assert foto["chofer"] is None
    assert not publicacion.pendiente(recargado(servicio), Version.objects.ultima(DIA))


# 6B. Vuelve a la flota propia


def test_asignar_reemplaza_al_proveedor_y_vuelve_a_cobrar_el_chofer(
    manager, datos, flota, proveedor
):
    r = que_cobra_el_chofer(datos)
    servicio = armado(manager, [parte(r)])
    tercerizar(manager, servicio, proveedor)
    respuesta = asignar(manager, servicio, flota["marta"], flota["combi"])
    servicio = recargado(servicio)
    assert servicio.proveedor is None
    assert servicio.reservas.get().monto_a_cobrar == Decimal("85000")
    aviso = mensajes(manager.get(respuesta.url))
    assert "Vuelve a cobrar el chofer en: Familia Ríos" in aviso


def test_sin_reservas_que_cobre_el_chofer_no_advierte(manager, datos, flota, proveedor):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    tercerizar(manager, servicio, proveedor)
    respuesta = asignar(manager, servicio, flota["marta"], flota["combi"])
    assert "Vuelve a cobrar" not in mensajes(manager.get(respuesta.url))


# El tercerizado en el despacho y en los archivos


def test_la_agenda_lo_muestra_en_su_propia_fila(manager, datos, proveedor):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    tercerizar(manager, servicio, proveedor)
    manager.get(url("despacho:dia") + "&vista=agenda")
    respuesta = manager.get(url("despacho:dia"))
    filas = {f["titulo"]: f for f in respuesta.context["agenda"]["filas"]}
    assert "Sin chofer" not in filas
    (bloque,) = filas["Tercerizados"]["bloques"]
    assert bloque["servicio"] == servicio


def test_la_hoja_de_ruta_lleva_el_proveedor(manager, datos, flota, proveedor):
    servicio = listo(manager, datos, flota)
    tercerizar(manager, servicio, proveedor)
    publicar_dia(manager)
    archivo = exportacion.hoja_de_ruta(Version.objects.get())
    (exportado,) = archivo.servicios
    assert "Tercerizado a Remises del Canal" in exportado.encabezado
    assert "Sin chofer" not in exportado.encabezado


# Ajustes del contraste


def test_resuelve_el_vehiculo_no_disponible(manager, datos, flota, proveedor):
    servicio = listo(manager, datos, flota)
    PeriodoNoDisponible.objects.create(
        vehiculo=flota["combi"],
        desde=test_despacho.en("09:00"),
        hasta=test_despacho.en("11:00"),
        motivo="Taller",
    )
    assert servicios.conflictos(recargado(servicio))
    tercerizar(manager, servicio, proveedor)
    assert servicios.conflictos(recargado(servicio)) == []


def test_no_figura_en_la_agenda_de_ningun_chofer(manager, datos, flota, proveedor):
    servicio = listo(manager, datos, flota)
    tercerizar(manager, servicio, proveedor)
    otro = listo(manager, datos, flota, "Pareja Gómez", hora="15:00")
    publicar_dia(manager)
    version = Version.objects.get()
    archivo = exportacion.agenda_de_chofer(version, flota["marta"], "marta")
    assert [s.inicio for s in archivo.servicios] == [
        exportacion.agenda(version).servicios[1].inicio
    ]
    assert otro.chofer == flota["marta"]
    completa = exportacion.agenda(version)
    assert "Tercerizado a Remises del Canal" in completa.servicios[0].encabezado


def test_asignar_sin_elegir_nada_conserva_el_proveedor(manager, datos, proveedor):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    tercerizar(manager, servicio, proveedor)
    asignar(manager, servicio)
    assert recargado(servicio).proveedor == proveedor


def test_asignar_solo_el_chofer_reemplaza_al_proveedor(
    manager, datos, flota, proveedor
):
    r = que_cobra_el_chofer(datos)
    servicio = armado(manager, [parte(r)])
    tercerizar(manager, servicio, proveedor)
    asignar(manager, servicio, flota["marta"])
    servicio = recargado(servicio)
    assert servicio.proveedor is None
    assert servicio.reservas.get().monto_a_cobrar == Decimal("85000")


def test_la_vuelta_sigue_sin_monto_al_volver_a_la_flota(
    manager, datos, flota, proveedor
):
    r = reserva(datos, "Familia Ríos", sentido="ida_y_vuelta", vuelta="11:30")
    r.quien_cobra, r.monto = "chofer", Decimal("85000")
    r.save()
    servicio = armado(manager, [parte(r, "ida"), parte(r, "vuelta")])
    tercerizar(manager, servicio, proveedor)
    asignar(manager, servicio, flota["marta"], flota["combi"])
    montos = {
        x.parte_reserva.parte: x.monto_a_cobrar
        for x in recargado(servicio).reservas.all()
    }
    assert montos == {"ida": Decimal("85000"), "vuelta": None}


def test_el_pendiente_muestra_que_deja_de_cobrar_el_chofer(
    manager, datos, flota, proveedor
):
    r = que_cobra_el_chofer(datos)
    servicio = armado(manager, [parte(r)])
    asignar(manager, servicio, flota["marta"], flota["combi"])
    publicar_dia(manager)
    tercerizar(manager, servicio, proveedor)
    (pendiente,) = manager.get(url("despacho:cambios")).context["pendientes"]
    assert ("Familia Ríos: monto a cobrar", "85000.00", "-") in pendiente.diferencias
