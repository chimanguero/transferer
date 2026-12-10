import os
import subprocess

import pytest
from django.apps import apps
from django.conf import settings
from django.db import connection

MODULOS = [
    "configuracion",
    "catalogos",
    "cuentas",
    "reservas",
    "despacho",
    "ejecucion",
    "seguimiento",
    "flota",
    "transversales",
    "reportes",
]


def test_zona_horaria_de_la_instalacion():
    assert settings.TIME_ZONE == os.environ["ZONA_HORARIA"]
    assert settings.USE_TZ


@pytest.mark.parametrize("modulo", MODULOS)
def test_cada_modulo_es_una_app(modulo):
    assert apps.is_installed(f"transferer.{modulo}")


@pytest.mark.django_db
def test_la_base_tiene_postgis():
    with connection.cursor() as cursor:
        cursor.execute("SELECT postgis_version()")
        assert cursor.fetchone()[0]


def test_las_capas_se_respetan():
    resultado = subprocess.run(["lint-imports"], capture_output=True, text=True)
    assert resultado.returncode == 0, resultado.stdout
