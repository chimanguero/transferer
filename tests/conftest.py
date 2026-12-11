import pytest
from allauth.mfa.models import Authenticator
from django.core.cache import cache

from transferer.cuentas.models import Rol, Usuario


@pytest.fixture(autouse=True)
def hasheo_rapido(settings):
    """Las pruebas no necesitan el hasheo lento de las contraseñas reales."""
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]


@pytest.fixture(autouse=True)
def cache_limpio():
    """Los límites de intentos se cuentan en el caché; cada prueba arranca de cero."""
    cache.clear()
    yield
    cache.clear()


def dar_llave(usuario):
    """Una llave de acceso registrada (el contenido no importa para estas pruebas)."""
    return Authenticator.objects.create(
        user=usuario, type=Authenticator.Type.WEBAUTHN, data={"name": "Llave de prueba"}
    )


def nuevo_usuario(username, rol, con_llave=True, **datos):
    usuario = Usuario.objects.create_user(
        username=username,
        password="clave-de-prueba-larga",
        rol=rol,
        nombre=datos.pop("nombre", username.capitalize()),
        apellido=datos.pop("apellido", "Prueba"),
        contrasena_provisional=datos.pop("contrasena_provisional", False),
        **datos,
    )
    if con_llave:
        dar_llave(usuario)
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
