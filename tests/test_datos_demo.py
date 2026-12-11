"""Pruebas del comando de datos de demostración (plan, paso 2.4)."""

import pytest
from django.core.management import CommandError, call_command

from transferer.catalogos.models import Cliente, Contacto, Lugar, Proveedor, Vehiculo
from transferer.cuentas.models import Chofer, Usuario
from transferer.despacho.models import Parada, ReservaEnServicio, Servicio
from transferer.reservas.models import ParteReserva, Reserva

pytestmark = pytest.mark.django_db

MODELOS = [
    Cliente,
    Contacto,
    Proveedor,
    Lugar,
    Vehiculo,
    Chofer,
    Reserva,
    ParteReserva,
    Servicio,
    Parada,
    ReservaEnServicio,
]


@pytest.fixture(autouse=True)
def desarrollo(settings):
    settings.DEBUG = True


@pytest.fixture(autouse=True)
def desarrollo(settings):
    settings.DEBUG = True


def cantidades():
    return {modelo.__name__: modelo.objects.count() for modelo in MODELOS}


def test_carga_cada_catalogo():
    call_command("datos_demo")
    assert all(cantidad > 0 for cantidad in cantidades().values())


def test_correrlo_dos_veces_no_duplica():
    call_command("datos_demo")
    antes = cantidades()
    call_command("datos_demo")
    assert cantidades() == antes


def test_hay_lugares_de_los_dos_paises():
    call_command("datos_demo")
    assert set(Lugar.objects.values_list("pais", flat=True)) == {"AR", "CL"}


def test_no_crea_usuarios_de_la_web():
    call_command("datos_demo")
    assert not Usuario.objects.exclude(rol="chofer").exists()


def test_no_corre_en_produccion(settings):
    settings.DEBUG = False
    with pytest.raises(CommandError):
        call_command("datos_demo")
    assert not Cliente.objects.exists()
