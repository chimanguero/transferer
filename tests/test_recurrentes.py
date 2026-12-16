"""Pruebas de CU-03.05 y CU-03.06, reservas recurrentes (1b). Datos inventados."""

from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from tests.test_despacho import armado, en, lugar
from transferer.catalogos.models import Cliente
from transferer.despacho import servicios
from transferer.reservas.models import Reserva, ReservaRecurrente
from transferer.transversales.models import RegistroCambio

pytestmark = pytest.mark.django_db

HOY = timezone.localdate()
# El próximo lunes, al menos mañana
LUNES = HOY + timedelta(days=7 - HOY.weekday())


def dia(n):
    return LUNES + timedelta(days=n)


@pytest.fixture
def datos(db):
    return {
        "cliente": Cliente.objects.create(
            nombre="Agencia Faro Austral", tipo="agencia"
        ),
        "hotel": lugar("Hotel Bahía Lenga"),
        "museo": lugar("Museo de prueba", "Ciudad"),
    }


def molde(datos, **cambios):
    valores = {
        "cliente": datos["cliente"].pk,
        "tipo_traslado": "centro_turistico",
        "modalidad": "individual",
        "sentido": "ida",
        "nombre_referencia": "Excursión al museo",
        "origen": datos["hotel"].pk,
        "destino": datos["museo"].pk,
        "cantidad_pasajeros": 6,
        "ida_fecha_hora": "10:30",
        "quien_cobra": "oficina",
        "moneda": "ARS",
        "monto": "50000",
        "observaciones": "",
        "desde": dia(0).isoformat(),
        # Dos semanas: lunes y miércoles
        "hasta": dia(13).isoformat(),
        "dias": ["0", "2"],
    }
    valores.update(cambios)
    return {k: v for k, v in valores.items() if v is not None}


def crear(manager, datos, **cambios):
    respuesta = manager.post(
        reverse("reservas:nueva_recurrente"), molde(datos, **cambios)
    )
    assert respuesta.status_code == 302, respuesta.context["form"].errors
    return ReservaRecurrente.objects.get(pk=respuesta.url.split("/")[-2])


def generadas(m):
    return sorted(m.reservas.all(), key=lambda r: r.partes.first().fecha_hora)


def modificar(manager, m, rige_desde=None, **cambios):
    valores = {
        **m.datos,
        "desde": m.desde.isoformat(),
        "hasta": m.hasta.isoformat(),
        "dias": [str(d) for d in m.dias],
        "rige_desde": (rige_desde or HOY).isoformat(),
        **cambios,
    }
    return manager.post(reverse("reservas:editar_recurrente", args=[m.pk]), valores)


def errores(respuesta):
    return respuesta.context["form"].errors


# CU-03.05. Crear una reserva recurrente


def test_genera_una_reserva_por_dia_elegido(manager, datos):
    m = crear(manager, datos)
    reservas = generadas(m)
    assert [timezone.localtime(r.partes.get().fecha_hora) for r in reservas] == [
        en("10:30", dia(n)) for n in [0, 2, 7, 9]
    ]
    assert all(r.recurrente == m and r.monto == 50000 for r in reservas)
    # Sin servicios: quedan entre las no cubiertas
    assert not any(servicios.cubren(r.partes.all()).exists() for r in reservas)
    assert m.get_dias_display() == "lunes, miércoles"


def test_muestra_las_reservas_generadas_y_cada_una_lleva_al_molde(manager, datos):
    m = crear(manager, datos)
    respuesta = manager.get(reverse("reservas:recurrente", args=[m.pk]))
    assert len(respuesta.context["generadas"]) == 4
    reserva = generadas(m)[0]
    detalle = manager.get(reverse("reservas:detalle", args=[reserva.pk]))
    assert reverse("reservas:recurrente", args=[m.pk]) in detalle.content.decode()


def test_ida_y_vuelta_el_mismo_dia(manager, datos):
    m = crear(manager, datos, sentido="ida_y_vuelta", vuelta_fecha_hora="17:00")
    reserva = generadas(m)[0]
    assert timezone.localtime(reserva.partes.get(parte="vuelta").fecha_hora) == en(
        "17:00", dia(0)
    )


def test_la_vuelta_antes_de_la_ida_no_se_guarda(manager, datos):
    respuesta = manager.post(
        reverse("reservas:nueva_recurrente"),
        molde(datos, sentido="ida_y_vuelta", vuelta_fecha_hora="09:00"),
    )
    assert "vuelta_fecha_hora" in errores(respuesta)
    assert not ReservaRecurrente.objects.exists()


def test_falta_un_dato_obligatorio(manager, datos):
    respuesta = manager.post(
        reverse("reservas:nueva_recurrente"),
        molde(datos, tipo_traslado="transfer_in"),
    )
    assert "ida_vuelo" in errores(respuesta)
    assert not Reserva.objects.exists()


def test_ningun_dia_del_rango_cae_en_los_elegidos(manager, datos):
    respuesta = manager.post(
        reverse("reservas:nueva_recurrente"),
        molde(datos, hasta=dia(1).isoformat(), dias=["4"]),
    )
    assert errores(respuesta)["dias"] == [
        "Ningún día del rango cae en los días elegidos."
    ]
    assert not Reserva.objects.exists()


def test_el_rango_no_pasa_de_un_anio(manager, datos):
    respuesta = manager.post(
        reverse("reservas:nueva_recurrente"),
        molde(datos, hasta=(dia(0) + timedelta(days=400)).isoformat()),
    )
    assert "hasta" in errores(respuesta)
    assert not Reserva.objects.exists()


def test_las_que_cruzan_a_chile_llevan_la_advertencia(manager, datos):
    datos["museo"] = lugar("Terminal de prueba", "Ciudad")
    datos["museo"].pais = "CL"
    datos["museo"].save()
    m = crear(manager, datos)
    assert all(r.advertencias for r in generadas(m))


def test_la_direccion_no_crea(direccion, datos):
    respuesta = direccion.post(reverse("reservas:nueva_recurrente"), molde(datos))
    assert respuesta.status_code == 403


def test_el_registro_guarda_quien_creo_el_molde(manager, datos):
    m = crear(manager, datos)
    assert RegistroCambio.objects.filter(
        entidad="reservas.reservarecurrente", entidad_id=str(m.pk)
    ).exists()


# CU-03.06. Modificar o cancelar una reserva recurrente


def test_el_cambio_rige_desde_la_fecha(manager, datos):
    m = crear(manager, datos)
    respuesta = modificar(manager, m, rige_desde=dia(7), ida_fecha_hora="11:00")
    assert respuesta.status_code == 302, errores(respuesta)
    horas = [timezone.localtime(r.partes.get().fecha_hora) for r in generadas(m)]
    assert horas == [
        en("10:30", dia(0)),
        en("10:30", dia(2)),
        en("11:00", dia(7)),
        en("11:00", dia(9)),
    ]
    m.refresh_from_db()
    assert m.datos["ida_fecha_hora"] == "11:00"


def test_la_fecha_pasada_no_se_acepta(manager, datos):
    m = crear(manager, datos)
    respuesta = modificar(manager, m, rige_desde=HOY - timedelta(days=1))
    assert "rige_desde" in errores(respuesta)


def test_muestra_las_reservas_desde_la_fecha(manager, datos):
    m = crear(manager, datos)
    respuesta = manager.get(
        reverse("reservas:editar_recurrente", args=[m.pk])
        + f"?rige_desde={dia(7).isoformat()}"
    )
    assert [f for f, _, _ in respuesta.context["desde_la_fecha"]] == [dia(7), dia(9)]


def test_pisa_solo_lo_que_cambia_en_el_molde(manager, datos):
    m = crear(manager, datos)
    a_mano = generadas(m)[2]
    a_mano.observaciones = "Llevan un cochecito"
    a_mano.cantidad_pasajeros = 8
    a_mano.save()
    respuesta = modificar(manager, m, monto="60000")
    assert respuesta.status_code == 302, errores(respuesta)
    a_mano.refresh_from_db()
    assert a_mano.monto == 60000
    assert a_mano.observaciones == "Llevan un cochecito"
    assert a_mano.cantidad_pasajeros == 8


def test_salen_dias_y_se_cancelan_con_motivo(manager, datos):
    m = crear(manager, datos)
    sin_motivo = modificar(manager, m, hasta=dia(6).isoformat())
    assert "motivo" in errores(sin_motivo)
    assert not any(r.cancelada for r in generadas(m))
    respuesta = modificar(
        manager, m, hasta=dia(6).isoformat(), motivo="Termina la temporada"
    )
    assert respuesta.status_code == 302, errores(respuesta)
    assert [r.cancelada for r in generadas(m)] == [False, False, True, True]
    assert generadas(m)[3].cancelacion.motivo_cancelacion == "Termina la temporada"


def test_entran_dias_y_se_generan(manager, datos):
    m = crear(manager, datos)
    respuesta = modificar(manager, m, dias=["0", "2", "4"])
    assert respuesta.status_code == 302, errores(respuesta)
    assert m.reservas.count() == 6


def test_un_dia_cancelado_a_mano_no_se_vuelve_a_generar(
    manager, datos, django_user_model
):
    m = crear(manager, datos)
    cancelada = generadas(m)[1]
    cancelada.cancelar(django_user_model.objects.get(), "No viajan")
    respuesta = modificar(manager, m, monto="60000")
    assert respuesta.status_code == 302, errores(respuesta)
    assert m.reservas.count() == 4
    cancelada.refresh_from_db()
    assert cancelada.monto == 50000


def test_cancelar_el_molde_desde_una_fecha(manager, datos):
    m = crear(manager, datos)
    respuesta = manager.post(
        reverse("reservas:cancelar_recurrente", args=[m.pk]),
        {"rige_desde": dia(7).isoformat(), "motivo": "El cliente dejó de operar"},
    )
    assert respuesta.status_code == 302
    assert [r.cancelada for r in generadas(m)] == [False, False, True, True]
    m.refresh_from_db()
    assert m.cancelado_desde == dia(7)
    # Cancelado, no se modifica
    otra = modificar(manager, m, monto="1")
    assert otra.status_code == 302
    assert all(r.monto == 50000 for r in generadas(m))


def test_cancelar_pide_el_motivo(manager, datos):
    m = crear(manager, datos)
    respuesta = manager.post(
        reverse("reservas:cancelar_recurrente", args=[m.pk]),
        {"rige_desde": dia(7).isoformat()},
    )
    assert "motivo" in errores(respuesta)


# Con servicios (CU-03.06, 7 y 5A)


def test_el_cambio_reacomoda_el_servicio(manager, datos):
    m = crear(manager, datos)
    reserva = generadas(m)[0]
    servicio = armado(manager, [reserva.partes.get()], dia=dia(0))
    respuesta = modificar(manager, m, ida_fecha_hora="11:00")
    assert respuesta.status_code == 302, errores(respuesta)
    parte = reserva.partes.get()
    assert timezone.localtime(parte.fecha_hora) == en("11:00", dia(0))
    assert servicios.cubren([parte]).get().servicio == servicio


def test_si_un_servicio_deja_de_cumplir_no_se_guarda_nada(manager, datos):
    m = crear(manager, datos)
    reserva = generadas(m)[2]
    armado(manager, [reserva.partes.get()], dia=dia(7))
    respuesta = modificar(manager, m, ida_fecha_hora="18:00")
    assert respuesta.status_code == 200
    assert respuesta.context["form"].non_field_errors()
    horas = {timezone.localtime(r.partes.get().fecha_hora).time() for r in generadas(m)}
    assert {h.strftime("%H:%M") for h in horas} == {"10:30"}
    m.refresh_from_db()
    assert m.datos["ida_fecha_hora"] == "10:30"


def test_la_reserva_cancelada_sale_de_su_servicio(manager, datos):
    m = crear(manager, datos)
    reserva = generadas(m)[2]
    armado(manager, [reserva.partes.get()], dia=dia(7))
    manager.post(
        reverse("reservas:cancelar_recurrente", args=[m.pk]),
        {"rige_desde": dia(7).isoformat(), "motivo": "Sin cupo"},
    )
    assert not servicios.cubren(reserva.partes.all()).exists()


def test_las_pantallas_se_abren(manager, datos):
    m = crear(manager, datos)
    armado(manager, [generadas(m)[0].partes.get()], dia=dia(0))
    for url in [
        reverse("reservas:nueva_recurrente"),
        reverse("reservas:recurrente", args=[m.pk]),
        reverse("reservas:editar_recurrente", args=[m.pk]),
        reverse("reservas:cancelar_recurrente", args=[m.pk]),
        reverse("reservas:lista"),
    ]:
        assert manager.get(url).status_code == 200, url
