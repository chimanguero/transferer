import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission

CATALOGOS = [
    "cliente",
    "contacto",
    "proveedor",
    "lugar",
    "vehiculo",
    "periodonodisponible",
]


def _usuario(username, acciones):
    usuario = get_user_model().objects.create_user(
        username=username, password="clave-de-prueba"
    )
    codigos = [f"{accion}_{modelo}" for modelo in CATALOGOS for accion in acciones]
    usuario.user_permissions.set(
        Permission.objects.filter(
            content_type__app_label="catalogos", codename__in=codigos
        )
    )
    return usuario


@pytest.fixture
def manager(client, db):
    """Cliente web con permisos de alta, cambio y borrado en los catálogos."""
    client.force_login(_usuario("manager", ["view", "add", "change", "delete"]))
    return client


@pytest.fixture
def direccion(client, db):
    """Cliente web que solo consulta los catálogos (CU-02.07)."""
    client.force_login(_usuario("direccion", ["view"]))
    return client
