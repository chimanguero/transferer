"""Pruebas de CU-04.05, repartir una reserva entre servicios (1b), y de CU-03.02 6B y 6D
con una reserva repartida. Decisiones 448 a 451.

Datos inventados.
"""

from decimal import Decimal

import pytest
from django.test import Client
from django.urls import reverse

from tests import test_despacho
from tests.conftest import nuevo_usuario
from tests.test_despacho import (
    DIA,
    armado,
    asignar,
    datos_reserva,
    editar,
    lugares,
    parte,
    reserva,
)
from tests.test_publicacion import publicar_dia, url
from transferer.catalogos.models import Proveedor
from transferer.cuentas.models import Rol
from transferer.despacho import servicios
from transferer.despacho.models import ReservaEnServicio, Servicio

pytestmark = pytest.mark.django_db

datos = test_despacho.datos
flota = test_despacho.flota


def repartir(cliente, p, reparto):
    """`reparto`: {servicio: pasajeros} o {servicio: (pasajeros, monto)}. Como el
    navegador, manda todos los servicios del día; los que no figuran, en cero."""
    datos_ = {}
    for s in Servicio.objects.vigentes().filter(dia=DIA):
        valor = reparto.get(s, 0)
        cantidad, monto = valor if isinstance(valor, tuple) else (valor, None)
        datos_[f"cantidad_{s.pk}"] = cantidad
        if monto is not None:
            datos_[f"monto_{s.pk}"] = monto
    return cliente.post(reverse("despacho:repartir", args=[p.pk]), datos_)


def lleva(servicio, p):
    fila = ReservaEnServicio.objects.filter(servicio=servicio, parte_reserva=p).first()
    return (fila.cantidad_pasajeros, fila.monto_a_cobrar) if fila else None


def errores(respuesta):
    return " ".join(respuesta.context["form"].non_field_errors())


def que_cobra_el_chofer(datos, nombre="Familia Ríos", pasajeros=6, **kwargs):
    r = reserva(datos, nombre, pasajeros=pasajeros, **kwargs)
    r.quien_cobra, r.monto = "chofer", Decimal("90000")
    r.save()
    return r


@pytest.fixture
def dos(manager, datos):
    """Familia Ríos, de 6, en un servicio; otro servicio a la misma hora con otra
    reserva."""
    r = reserva(datos, "Familia Ríos", pasajeros=6)
    primero = armado(manager, [parte(r)])
    segundo = armado(
        manager, [parte(reserva(datos, "Pareja Gómez", pasajeros=2, destino="muelle"))]
    )
    return r, primero, segundo


# Camino principal


def test_muestra_los_servicios_del_dia_y_los_sin_ubicar(manager, dos):
    r, primero, segundo = dos
    respuesta = manager.get(reverse("despacho:repartir", args=[parte(r).pk]))
    assert respuesta.status_code == 200
    filas = {f["servicio"]: f for f in respuesta.context["form"].filas}
    assert set(filas) == {primero, segundo}
    assert filas[primero]["cantidad"].value() == 6
    assert filas[segundo]["cantidad"].value() == 0
    assert respuesta.context["sin_ubicar"] == 0


def test_reparte_entre_dos_servicios(manager, datos, dos):
    r, primero, segundo = dos
    respuesta = repartir(manager, parte(r), {primero: 4, segundo: 2})
    assert respuesta.status_code == 302
    assert lleva(primero, parte(r)) == (4, None)
    assert lleva(segundo, parte(r)) == (2, None)
    # El segundo suma las paradas de la reserva
    assert "Hotel Bahía Lenga" in lugares(segundo)
    assert list(servicios.sin_cubrir(DIA)) == []
    detalle = manager.get(reverse("reservas:detalle", args=[r.pk]))
    assert detalle.context["estado"] == "Cubierta"
    contenido = manager.get(reverse("despacho:servicio", args=[segundo.pk]))
    assert "de <span" in contenido.content.decode()


def test_la_carga_a_bordo_cuenta_lo_que_lleva_el_servicio(manager, dos):
    r, primero, segundo = dos
    repartir(manager, parte(r), {primero: 4, segundo: 2})
    respuesta = manager.get(reverse("despacho:servicio", args=[segundo.pk]))
    assert respuesta.context["servicio"].pasajeros == 4
    assert respuesta.context["servicio"].maximo_a_bordo == 4


def test_4a_si_suma_menos_queda_cubierta_en_parte(manager, dos):
    r, primero, segundo = dos
    repartir(manager, parte(r), {primero: 3, segundo: 1})
    (sin,) = servicios.sin_cubrir(DIA)
    assert sin.faltan == 2
    detalle = manager.get(reverse("reservas:detalle", args=[r.pk]))
    assert detalle.context["estado"] == "Cubierta en parte"


def test_4b_cero_saca_la_reserva_del_servicio(manager, dos):
    r, primero, segundo = dos
    repartir(manager, parte(r), {primero: 4, segundo: 2})
    repartir(manager, parte(r), {primero: 6})
    assert lleva(segundo, parte(r)) is None
    assert "Hotel Bahía Lenga" not in lugares(segundo)
    assert lleva(primero, parte(r)) == (6, None)


def test_4b_un_servicio_que_queda_sin_reservas_queda_en_conflicto(manager, dos):
    r, primero, segundo = dos
    repartir(manager, parte(r), {segundo: 6})
    assert servicios.conflictos(primero) == ["No tiene reservas."]


def test_7a_si_suma_mas_no_guarda(manager, dos):
    r, primero, segundo = dos
    respuesta = repartir(manager, parte(r), {primero: 5, segundo: 3})
    assert "sobran 2" in errores(respuesta)
    assert lleva(primero, parte(r)) == (6, None)
    assert lleva(segundo, parte(r)) is None


def test_una_parte_cancelada_no_se_reparte(manager, dos):
    r, primero, segundo = dos
    manager.post(reverse("reservas:cancelar", args=[r.pk]), {"motivo": "No viajan"})
    respuesta = manager.get(reverse("despacho:repartir", args=[parte(r).pk]))
    assert respuesta.status_code == 302


def test_direccion_no_reparte(manager, dos):
    r, primero, segundo = dos
    direccion = Client()
    direccion.force_login(nuevo_usuario("direccion", Rol.DIRECCION))
    respuesta = direccion.get(reverse("despacho:repartir", args=[parte(r).pk]))
    assert respuesta.status_code == 403


def test_el_detalle_de_la_reserva_ofrece_repartir(manager, dos):
    r, primero, segundo = dos
    contenido = manager.get(reverse("reservas:detalle", args=[r.pk])).content.decode()
    assert reverse("despacho:repartir", args=[parte(r).pk]) in contenido


# 3A. Ida y vuelta


def test_3a_la_ida_y_la_vuelta_se_reparten_por_separado(manager, datos):
    r = reserva(
        datos, "Familia Ríos", pasajeros=6, sentido="ida_y_vuelta", vuelta="11:30"
    )
    primero = armado(manager, [parte(r, "ida"), parte(r, "vuelta")])
    segundo = armado(manager, [parte(reserva(datos, "Pareja Gómez", pasajeros=2))])
    repartir(manager, parte(r, "vuelta"), {primero: 4, segundo: 2})
    assert lleva(primero, parte(r, "ida")) == (6, None)
    assert lleva(primero, parte(r, "vuelta")) == (4, None)
    assert lleva(segundo, parte(r, "ida")) is None


# 5. Montos


def test_5_cobra_el_chofer_y_reparte_el_monto(manager, datos):
    r = que_cobra_el_chofer(datos)
    primero = armado(manager, [parte(r)])
    segundo = armado(manager, [parte(reserva(datos, "Pareja Gómez", pasajeros=2))])
    respuesta = repartir(
        manager, parte(r), {primero: (4, "60000"), segundo: (2, "30000")}
    )
    assert respuesta.status_code == 302
    assert lleva(primero, parte(r)) == (4, Decimal("60000"))
    assert lleva(segundo, parte(r)) == (2, Decimal("30000"))
    assert servicios.conflictos(primero) == []


def test_7b_si_los_montos_no_suman_no_guarda(manager, datos):
    r = que_cobra_el_chofer(datos)
    primero = armado(manager, [parte(r)])
    segundo = armado(manager, [parte(reserva(datos, "Pareja Gómez", pasajeros=2))])
    respuesta = repartir(
        manager, parte(r), {primero: (4, "60000"), segundo: (2, "20000")}
    )
    assert "la diferencia es 10000" in errores(respuesta)
    assert lleva(segundo, parte(r)) is None


def test_falta_el_monto_de_un_servicio_elegido(manager, datos):
    r = que_cobra_el_chofer(datos)
    primero = armado(manager, [parte(r)])
    segundo = armado(manager, [parte(reserva(datos, "Pareja Gómez", pasajeros=2))])
    respuesta = repartir(manager, parte(r), {primero: (4, "90000"), segundo: 2})
    assert f"monto_{segundo.pk}" in respuesta.context["form"].errors


def test_5a_acepta_un_monto_cero(manager, datos):
    r = que_cobra_el_chofer(datos)
    primero = armado(manager, [parte(r)])
    segundo = armado(manager, [parte(reserva(datos, "Pareja Gómez", pasajeros=2))])
    repartir(manager, parte(r), {primero: (4, "90000"), segundo: (2, "0")})
    assert lleva(segundo, parte(r)) == (2, Decimal("0"))


def test_5b_cobra_la_oficina_sin_montos(manager, dos):
    r, primero, segundo = dos
    respuesta = manager.get(reverse("despacho:repartir", args=[parte(r).pk]))
    assert not respuesta.context["form"].lleva_monto
    assert all(f["monto"] is None for f in respuesta.context["form"].filas)


def test_5c_en_un_tercerizado_cobra_la_oficina(manager, datos):
    r = que_cobra_el_chofer(datos)
    primero = armado(manager, [parte(r)])
    segundo = armado(manager, [parte(reserva(datos, "Pareja Gómez", pasajeros=2))])
    proveedor = Proveedor.objects.create(nombre="Remises del Canal")
    manager.post(
        reverse("despacho:tercerizar", args=[segundo.pk]), {"proveedor": proveedor.pk}
    )
    respuesta = repartir(manager, parte(r), {primero: (4, "90000"), segundo: 2})
    assert respuesta.status_code == 302
    assert lleva(segundo, parte(r)) == (2, None)
    assert lleva(primero, parte(r)) == (4, Decimal("90000"))
    assert servicios.conflictos(primero) == []


# 7C y 7D. RF4.10


def test_7c_si_supera_la_capacidad_no_guarda_nada(manager, datos, flota, dos):
    r, primero, segundo = dos
    asignar(manager, segundo, flota["ruben"], flota["auto"])
    respuesta = repartir(manager, parte(r), {primero: 3, segundo: 3})
    assert "capacidad" in errores(respuesta)
    assert lleva(primero, parte(r)) == (6, None)
    assert lleva(segundo, parte(r)) is None


def test_7c_fuera_del_horario_del_servicio_no_guarda(manager, datos, dos):
    r, primero, segundo = dos
    tarde = armado(
        manager,
        [parte(reserva(datos, "Grupo Andes", hora="15:30"))],
        inicio="15:00",
        fin="17:00",
    )
    respuesta = repartir(manager, parte(r), {primero: 4, tarde: 2})
    assert "fuera del horario" in errores(respuesta)
    assert lleva(tarde, parte(r)) is None


def test_7d_lo_que_ya_chocaba_no_impide_guardar(manager, datos, flota, dos):
    r, primero, segundo = dos
    asignar(manager, segundo, flota["ruben"], flota["auto"])
    flota["auto"].capacidad = 1
    flota["auto"].save()
    respuesta = repartir(manager, parte(r), {primero: 6})
    assert respuesta.status_code == 302


# 8B. Publicado


def test_8b_los_servicios_del_reparto_quedan_pendientes_y_juntos(
    manager, datos, flota, dos
):
    r, primero, segundo = dos
    asignar(manager, primero, flota["marta"], flota["combi"])
    asignar(manager, segundo, flota["ruben"], flota["auto"])
    publicar_dia(manager)
    repartir(manager, parte(r), {primero: 4, segundo: 2})
    respuesta = manager.get(url("despacho:cambios"))
    pendientes = respuesta.context["pendientes"]
    assert set(pendientes) == {primero, segundo}
    assert pendientes[0].junto_con


# CU-03.02, 6B y 6D, con la reserva repartida


def test_6b_si_baja_por_debajo_de_lo_repartido_no_guarda(manager, dos):
    r, primero, segundo = dos
    repartir(manager, parte(r), {primero: 4, segundo: 2})
    respuesta = editar(manager, r, cantidad_pasajeros=5)
    assert "Primero ajustá el reparto" in str(
        respuesta.context["form"].errors["cantidad_pasajeros"]
    )


def test_6b_si_sube_repartida_los_nuevos_quedan_sin_cubrir(manager, dos):
    r, primero, segundo = dos
    repartir(manager, parte(r), {primero: 4, segundo: 2})
    assert editar(manager, r, cantidad_pasajeros=8).status_code == 302
    assert lleva(primero, parte(r)) == (4, None)
    assert lleva(segundo, parte(r)) == (2, None)
    (sin,) = servicios.sin_cubrir(DIA)
    assert sin.faltan == 2


def test_6b_si_sube_en_un_solo_servicio_entran_ahi(manager, dos):
    r, primero, segundo = dos
    assert editar(manager, r, cantidad_pasajeros=7).status_code == 302
    assert lleva(primero, parte(r)) == (7, None)


def test_6d_si_pasa_a_cobrar_el_chofer_queda_en_conflicto(manager, dos):
    r, primero, segundo = dos
    repartir(manager, parte(r), {primero: 4, segundo: 2})
    editar(manager, r, quien_cobra="chofer", monto="90000")
    motivo = "Hay que volver a repartir el monto de Familia Ríos."
    assert motivo in servicios.conflictos(primero)
    assert motivo in servicios.conflictos(segundo)
    repartir(manager, parte(r), {primero: (4, "50000"), segundo: (2, "40000")})
    assert servicios.conflictos(primero) == []


def test_6d_si_cambia_el_monto_repartido_queda_en_conflicto(manager, datos):
    r = que_cobra_el_chofer(datos)
    primero = armado(manager, [parte(r)])
    segundo = armado(manager, [parte(reserva(datos, "Pareja Gómez", pasajeros=2))])
    repartir(manager, parte(r), {primero: (4, "60000"), segundo: (2, "30000")})
    editar(manager, r, monto="100000")
    assert servicios.conflictos(primero) == [
        "Hay que volver a repartir el monto de Familia Ríos."
    ]


def test_6d_si_pasa_a_cobrar_la_oficina_se_van_los_montos(manager, datos):
    r = que_cobra_el_chofer(datos)
    primero = armado(manager, [parte(r)])
    segundo = armado(manager, [parte(reserva(datos, "Pareja Gómez", pasajeros=2))])
    repartir(manager, parte(r), {primero: (4, "60000"), segundo: (2, "30000")})
    editar(manager, r, quien_cobra="oficina")
    assert lleva(primero, parte(r)) == (4, None)
    assert servicios.conflictos(primero) == []


# Decisión 451: armar con una parte cubierta en parte


def test_armar_con_una_parte_cubierta_en_parte_lleva_los_sin_ubicar(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=6)
    primero = armado(manager, [parte(r)])
    repartir(manager, parte(r), {primero: 4})
    nuevo = armado(manager, [parte(r)])
    assert lleva(nuevo, parte(r)) == (2, None)
    assert lleva(primero, parte(r)) == (4, None)


def test_editar_conserva_los_datos_del_reparto(manager, dos):
    r, primero, segundo = dos
    repartir(manager, parte(r), {primero: 4, segundo: 2})
    datos_ = datos_reserva(r, observaciones="Llevan una silla de ruedas")
    manager.post(reverse("reservas:editar", args=[r.pk]), datos_)
    assert lleva(primero, parte(r)) == (4, None)
    assert lleva(segundo, parte(r)) == (2, None)


# Ajustes del contraste


def test_lo_repartido_en_un_solo_servicio_se_conserva(manager, dos):
    r, primero, segundo = dos
    repartir(manager, parte(r), {primero: 4})
    # Editar el servicio y editar la reserva no lo vuelven a la reserva entera
    test_despacho.modificar(manager, primero, [parte(r)], inicio="10:15")
    assert lleva(primero, parte(r)) == (4, None)
    editar(manager, r, observaciones="Llevan una silla de ruedas")
    assert lleva(primero, parte(r)) == (4, None)
    respuesta = editar(manager, r, cantidad_pasajeros=3)
    assert "Primero ajustá el reparto" in str(
        respuesta.context["form"].errors["cantidad_pasajeros"]
    )


def test_6b_si_baja_entera_en_un_solo_servicio_baja_ahi(manager, dos):
    r, primero, segundo = dos
    assert editar(manager, r, cantidad_pasajeros=5).status_code == 302
    assert lleva(primero, parte(r)) == (5, None)


def test_8a_el_reparto_resuelve_la_capacidad_y_queda_pendiente(
    manager, datos, flota, dos
):
    r, primero, segundo = dos
    flota["auto"].capacidad = 6
    flota["auto"].save()
    asignar(manager, primero, flota["ruben"], flota["auto"])
    asignar(manager, segundo, flota["marta"], flota["combi"])
    publicar_dia(manager)
    flota["auto"].capacidad = 4
    flota["auto"].save()
    manager.get(url("despacho:dia"))
    assert Servicio.objects.get(pk=primero.pk).en_revision_desde is not None
    repartir(manager, parte(r), {primero: 4, segundo: 2})
    assert servicios.conflictos(Servicio.objects.get(pk=primero.pk)) == []
    respuesta = manager.get(url("despacho:cambios"))
    assert primero in respuesta.context["pendientes"]
    # Sigue en revisión hasta publicar el arreglo (RF5.26)
    assert Servicio.objects.get(pk=primero.pk).en_revision_desde is not None


def test_cancelar_un_servicio_del_reparto_conserva_el_otro(manager, dos):
    r, primero, segundo = dos
    repartir(manager, parte(r), {primero: 4, segundo: 2})
    manager.post(reverse("despacho:cancelar", args=[segundo.pk]), {"motivo": ""})
    assert lleva(primero, parte(r)) == (4, None)
    faltan = {p.reserva: p.faltan for p in servicios.sin_cubrir(DIA)}
    assert faltan[r] == 2


def test_la_hoja_de_ruta_lleva_lo_de_cada_servicio(manager, datos, flota):
    from transferer.despacho.models import Version
    from transferer.reportes import exportacion

    r = que_cobra_el_chofer(datos)
    primero = armado(manager, [parte(r)])
    segundo = armado(manager, [parte(reserva(datos, "Pareja Gómez", pasajeros=2))])
    repartir(manager, parte(r), {primero: (4, "90000"), segundo: (2, "0")})
    asignar(manager, primero, flota["marta"], flota["combi"])
    asignar(manager, segundo, flota["ruben"], flota["auto"])
    publicar_dia(manager)
    version = Version.objects.get()
    assert version.foto(primero)["reservas"][0]["cantidad_pasajeros"] == 4
    agenda = exportacion.agenda(version)
    textos = [" ".join(f) for s in agenda.servicios for f in s.filas]
    assert any("Familia Ríos" in t and "ARS 90.000" in t for t in textos)
    familia_en_el_segundo = [
        t for t in textos if "Familia Ríos" in t and "ARS" not in t
    ]
    assert familia_en_el_segundo


def test_el_armado_muestra_los_sin_ubicar(manager, dos):
    r, primero, segundo = dos
    repartir(manager, parte(r), {primero: 4})
    respuesta = manager.get(reverse("despacho:armar") + f"?dia={DIA.isoformat()}")
    assert "sin ubicar" in respuesta.content.decode()


def test_7c_el_mensaje_nombra_el_servicio(manager, flota, dos):
    r, primero, segundo = dos
    asignar(manager, segundo, flota["ruben"], flota["auto"])
    respuesta = repartir(manager, parte(r), {primero: 3, segundo: 3})
    assert "Servicio de 10:00 a 12:00:" in errores(respuesta)
