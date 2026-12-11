import pytest

from transferer.cuentas.models import Rol, Usuario


@pytest.fixture(autouse=True)
def hasheo_rapido(settings):
    """Las pruebas no necesitan el hasheo lento de las contraseñas reales."""
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]


def nuevo_usuario(username, rol, **datos):
    usuario = Usuario.objects.create_user(
        username=username,
        password="clave-de-prueba-larga",
        rol=rol,
        nombre=datos.pop("nombre", username.capitalize()),
        apellido=datos.pop("apellido", "Prueba"),
        contrasena_provisional=datos.pop("contrasena_provisional", False),
        **datos,
    )
    return usuario


@pytest.fixture
def manager(client, db):
    """Cliente web con el rol Manager."""
    client.force_login(nuevo_usuario("manager", Rol.MANAGER))
    return client


@pytest.fixture
def direccion(client, db):
    """Cliente web con el rol Dirección, que solo consulta."""
    client.force_login(nuevo_usuario("direccion", Rol.DIRECCION))
    return client


@pytest.fixture
def administrador(client, db):
    """Cliente web con el rol Administrador."""
    client.force_login(nuevo_usuario("admin", Rol.ADMINISTRADOR))
    return client
