"""Tablas de solo agregado (ADR 0014): cada modelo marcado tiene su trigger.

Un modelo es de solo agregado si su docstring dice "solo agregado". Su migración crea el
trigger `<tabla>_solo_agregado`. La instalación además le saca UPDATE, DELETE y TRUNCATE
al rol de la aplicación en su `permisos.sql` (decisión 435): cada tabla que esta prueba
lista se suma ahí.
"""

import re

import pytest
from django.apps import apps
from django.db import connection

pytestmark = pytest.mark.django_db

MARCA = re.compile(r"solo\s+agregado", re.IGNORECASE)


def marcadas():
    return {
        m._meta.db_table
        for m in apps.get_models()
        if m.__module__.startswith("transferer.") and MARCA.search(m.__doc__ or "")
    }


def con_trigger():
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT tgrelid::regclass::text FROM pg_trigger "
            "WHERE tgname LIKE '%%\\_solo\\_agregado' AND NOT tgisinternal"
        )
        return {fila[0] for fila in cursor.fetchall()}


def test_hay_tablas_de_solo_agregado():
    assert {"despacho_version", "transversales_registrocambio"} <= marcadas()


def test_cada_modelo_de_solo_agregado_tiene_su_trigger():
    assert marcadas() - con_trigger() == set()


def test_cada_trigger_es_de_un_modelo_marcado():
    assert con_trigger() - marcadas() == set()
