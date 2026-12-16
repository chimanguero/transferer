"""Pruebas de CU-03.03, 3D: lugar y vuelo propios de un pasajero (1b). Decisión 462.

Datos inventados.
"""

import pytest
from django.urls import reverse

from tests import test_despacho
from tests.test_despacho import DIA, armado, lugares, parte, reserva
from tests.test_exportacion import exportar, textos
from tests.test_pasajeros import ANA, JUAN, guardar, pagina
from tests.test_publicacion import cambios, listo, publicar_dia
from transferer.despacho import publicacion, servicios
from transferer.despacho.models import PasajeroEnServicio, Servicio, Version
from transferer.reservas.models import PasajeroEnParte

pytestmark = pytest.mark.django_db

datos = test_despacho.datos
flota = test_despacho.flota


def con_propio(pasajero, parte_="ida", lugar=None, es="", vuelo="", hora=""):
    return {
        **pasajero,
        f"{parte_}_lugar": lugar.pk if lugar else "",
        f"{parte_}_lugar_es": es,
        f"{parte_}_vuelo": vuelo,
        f"{parte_}_hora_vuelo": hora,
    }


def errores(respuesta):
    return [f.errors for f in respuesta.context["formset"].forms]


# Carga


def test_la_lista_ofrece_lugar_y_vuelo_propios_por_parte(manager, datos):
    r = reserva(datos, "Familia Ríos", sentido="ida_y_vuelta", vuelta="18:00")
    form = manager.get(pagina(r)).context["formset"].forms[0]
    assert [nombre for nombre, _ in form.propios()] == ["Ida", "Vuelta"]


def test_guarda_el_lugar_y_el_vuelo_propios(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    respuesta = guardar(
        manager,
        r,
        [
            con_propio(
                ANA, lugar=datos["otro_hotel"], es="bajada", vuelo="AR 10", hora="09:00"
            ),
            JUAN,
        ],
    )
    assert respuesta.status_code == 302
    propio = PasajeroEnParte.objects.get()
    assert propio.pasajero.nombre == "Ana"
    assert propio.lugar_propio == datos["otro_hotel"]
    assert propio.texto() == "baja en Hostal Los Ñires, vuelo AR 10 09:00"
    # Al volver a abrir, se ven
    form = manager.get(pagina(r)).context["formset"].forms[0]
    assert form.initial["ida_lugar"] == datos["otro_hotel"].pk


@pytest.mark.parametrize(
    "cambios_, campo",
    [
        ({"lugar": "otro_hotel"}, "ida_lugar_es"),
        ({"es": "bajada"}, "ida_lugar"),
        ({"vuelo": "AR 10"}, "ida_hora_vuelo"),
    ],
)
def test_un_dato_propio_a_medias_no_se_guarda(manager, datos, cambios_, campo):
    r = reserva(datos, "Familia Ríos")
    if "lugar" in cambios_:
        cambios_["lugar"] = datos[cambios_["lugar"]]
    respuesta = guardar(manager, r, [con_propio(ANA, **cambios_)])
    assert respuesta.status_code == 200
    assert campo in errores(respuesta)[0]
    assert not r.pasajeros.exists()


def test_vaciar_los_datos_propios_los_quita(manager, datos):
    r = reserva(datos, "Familia Ríos")
    guardar(manager, r, [con_propio(ANA, lugar=datos["otro_hotel"], es="bajada")])
    pasajero = r.pasajeros.get()
    guardar(manager, r, [{**con_propio(ANA), "id": pasajero.pk}])
    assert not PasajeroEnParte.objects.exists()


# Paradas (3D.2)


def test_el_pasajero_baja_en_la_parada_de_su_lugar(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=4)
    guardar(manager, r, [con_propio(ANA, lugar=datos["otro_hotel"], es="bajada")])
    servicio = armado(manager, [parte(r)])
    assert lugares(servicio) == [
        "Aeropuerto de prueba",
        "Hotel Bahía Lenga",
        "Hostal Los Ñires",
    ]
    itinerario = servicios.itinerario_actual(servicio)
    assert servicios.a_bordo(itinerario) == [4, 1, 0]
    propio = PasajeroEnServicio.objects.get()
    assert propio.parada_propia.lugar == datos["otro_hotel"]


def test_comparte_la_subida_del_mismo_lugar_y_hora(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    otra = reserva(datos, "Grupo Norte", origen="muelle", pasajeros=3)
    guardar(manager, r, [con_propio(ANA, lugar=datos["muelle"], es="subida")])
    servicio = armado(manager, [parte(r), parte(otra)])
    itinerario = servicios.itinerario_actual(servicio)
    muelle = next(p for p in itinerario if p.lugar == datos["muelle"])
    assert [p.pasajero.nombre for p in muelle.suben_propios] == ["Ana"]
    assert [p.reserva for p in muelle.suben] == [otra]


def test_cargarlo_con_el_servicio_armado_reacomoda_las_paradas(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=4)
    servicio = armado(manager, [parte(r)])
    guardar(manager, r, [con_propio(ANA, lugar=datos["muelle"], es="subida")])
    # La subida propia, justo después de la de su reserva
    assert lugares(servicio) == [
        "Aeropuerto de prueba",
        "Muelle de prueba",
        "Hotel Bahía Lenga",
    ]
    assert servicios.a_bordo(servicios.itinerario_actual(servicio)) == [3, 4, 0]


def test_si_queda_bajando_antes_de_subir_no_se_guarda(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=4)
    armado(
        manager,
        [parte(r)],
    )
    guardar(manager, r, [con_propio(ANA, lugar=datos["muelle"], es="subida")])
    servicio = Servicio.objects.get()
    # La manager pone la subida propia después de la bajada de la reserva
    itinerario = servicios.itinerario_actual(servicio)
    ordenes = {p.clave: i for i, p in enumerate(itinerario, start=1)}
    muelle = next(p.clave for p in itinerario if p.lugar == datos["muelle"])
    hotel = next(p.clave for p in itinerario if p.lugar == datos["hotel"])
    ordenes[muelle], ordenes[hotel] = ordenes[hotel], ordenes[muelle]
    respuesta = test_despacho.modificar(manager, servicio, [parte(r)], ordenes=ordenes)
    assert respuesta.status_code == 200
    assert any(
        "Ana Pérez de Familia Ríos baja antes de subir" in e
        for e in test_despacho.errores(respuesta)
    )


def test_en_una_reserva_repartida_no_se_aplica(manager, datos, flota):
    r = reserva(datos, "Familia Ríos", pasajeros=6)
    guardar(manager, r, [con_propio(ANA, lugar=datos["otro_hotel"], es="bajada")])
    primero = armado(manager, [parte(r)])
    segundo = armado(manager, [parte(reserva(datos, "Otra", pasajeros=1))])
    manager.post(
        reverse("despacho:repartir", args=[parte(r).pk]),
        {f"cantidad_{primero.pk}": 3, f"cantidad_{segundo.pk}": 3},
    )
    assert "Hostal Los Ñires" not in lugares(primero)
    assert not PasajeroEnServicio.objects.exists()


def test_sacar_la_reserva_retira_la_parada_propia(manager, datos):
    r = reserva(datos, "Familia Ríos", pasajeros=2)
    guardar(manager, r, [con_propio(ANA, lugar=datos["otro_hotel"], es="bajada")])
    servicio = armado(manager, [parte(r)])
    servicios.sacar(servicio.reservas.get())
    assert lugares(servicio) == []


# Hoja de ruta, exportación y reversión


def test_la_foto_lleva_el_lugar_propio(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    r = servicio.reservas.get().parte_reserva.reserva
    guardar(manager, r, [con_propio(ANA, lugar=datos["otro_hotel"], es="bajada")])
    foto = publicacion.foto(Servicio.objects.get(pk=servicio.pk))
    [pasajero] = foto["reservas"][0]["pasajeros"]
    assert pasajero["propio"] == "baja en Hostal Los Ñires"
    ultima = foto["paradas"][-1]
    assert ultima["lugar"] == "Hostal Los Ñires"
    assert len(ultima["bajan_propios"]) == 1


def test_sin_propios_la_foto_no_cambia(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    foto = publicacion.foto(servicio)
    assert all("suben_propios" not in p for p in foto["paradas"])


def test_la_hoja_de_ruta_muestra_el_lugar_propio(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    r = servicio.reservas.get().parte_reserva.reserva
    guardar(manager, r, [con_propio(ANA, lugar=datos["otro_hotel"], es="bajada")])
    publicar_dia(manager)
    celdas = textos(exportar(manager, "agenda"))
    assert "baja en Hostal Los Ñires" in celdas


def test_revertir_quita_el_lugar_propio_y_su_parada(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    r = servicio.reservas.get().parte_reserva.reserva
    guardar(manager, r, [ANA])
    publicar_dia(manager)
    pasajero = r.pasajeros.get()
    guardar(
        manager,
        r,
        [
            {
                **con_propio(ANA, lugar=datos["otro_hotel"], es="bajada"),
                "id": pasajero.pk,
            }
        ],
    )
    assert "Hostal Los Ñires" in lugares(servicio)
    respuesta = cambios(manager, [servicio], accion="revertir")
    assert respuesta.status_code == 302
    assert "Hostal Los Ñires" not in lugares(servicio)
    assert not PasajeroEnParte.objects.exists()
    assert not publicacion.pendiente(servicio, Version.objects.ultima(DIA))


def test_el_registro_guarda_el_lugar_propio(manager, datos):
    from transferer.transversales.models import RegistroCambio

    r = reserva(datos, "Familia Ríos")
    guardar(manager, r, [con_propio(ANA, lugar=datos["otro_hotel"], es="bajada")])
    assert RegistroCambio.objects.filter(entidad="reservas.pasajeroenparte").exists()


def test_la_carga_cuenta_al_pasajero_en_su_parada(manager, datos):
    """Por tramo: Ana sube en el muelle, después de los otros cuatro."""
    r = reserva(datos, "Familia Ríos", pasajeros=5)
    guardar(manager, r, [con_propio(ANA, lugar=datos["muelle"], es="subida")])
    servicio = armado(manager, [parte(r)])
    assert servicios.a_bordo(servicios.itinerario_actual(servicio)) == [4, 5, 0]
