"""Pruebas de CU-01.01 y 01.05: ingreso con usuario y contraseña, sesiones, red privada.

Sin segundo paso (ADR 0026): el orden del ingreso, el bloqueo, la red privada y las
pantallas que no existen.
"""

import pytest
from django.test import Client
from django.urls import NoReverseMatch, reverse

from tests.conftest import nuevo_usuario
from transferer.cuentas.models import Chofer, Rol
from transferer.cuentas.red import ip_del_cliente

pytestmark = pytest.mark.django_db

CLAVE = "clave-de-prueba-larga"
DE_INTERNET = "200.45.10.20"
DE_LA_VPN = "10.8.0.2"


def ingresar(cliente, username, clave=CLAVE, **extra):
    return cliente.post(
        reverse("account_login"), {"login": username, "password": clave}, **extra
    )


def ingresado(cliente):
    """Completó el ingreso (aunque después el sistema le pida cambiar la contraseña)."""
    return "_auth_user_id" in cliente.session


def entro(respuesta):
    """El ingreso lleva directo al despacho del día: no hay segundo paso (ADR 0026)."""
    return respuesta.status_code == 302 and respuesta.url == reverse("despacho:dia")


def adentro(cliente, **extra):
    """Puede usar el sistema: llega a los catálogos sin que lo desvíen."""
    return cliente.get(reverse("catalogos:cliente_lista"), **extra).status_code == 200


# Primer paso (CU-01.01)


def test_usuario_o_contrasena_incorrectos_no_dice_cual(client):
    nuevo_usuario("manager", Rol.MANAGER)
    mal_usuario = ingresar(client, "nadie").content.decode()
    mala_clave = ingresar(client, "manager", "otra-clave").content.decode()
    assert "no coinciden" in mal_usuario
    assert "no coinciden" in mala_clave
    assert not adentro(client)


def test_un_usuario_desactivado_no_ingresa(client):
    nuevo_usuario("manager", Rol.MANAGER, is_active=False)
    ingresar(client, "manager")
    assert not adentro(client)


def test_un_chofer_no_ingresa(client):
    Chofer.objects.crear("Marta", "Ibáñez", "0000 15 1")
    assert not ingresar(client, "").context["form"].is_valid()
    assert not adentro(client)


# Sin segundo paso (ADR 0026)


def test_usuario_y_contrasena_alcanzan_para_entrar_aunque_tenga_llave(client):
    nuevo_usuario("manager", Rol.MANAGER)  # con una llave registrada de antes
    assert entro(ingresar(client, "manager"))
    assert adentro(client)


def test_sin_llave_tambien_entra(client):
    nuevo_usuario("nueva", Rol.DIRECCION, con_llave=False)
    assert entro(ingresar(client, "nueva"))
    assert adentro(client)


def test_con_contrasena_provisional_primero_la_cambia_y_entra(client):
    nuevo_usuario("nueva", Rol.MANAGER, con_llave=False, contrasena_provisional=True)
    ingresar(client, "nueva")
    respuesta = client.get(reverse("catalogos:cliente_lista"))
    assert respuesta.url == reverse("cuentas:contrasena")
    client.post(
        reverse("cuentas:contrasena"),
        {
            "old_password": CLAVE,
            "new_password1": "otra-clave-bien-larga-2027",
            "new_password2": "otra-clave-bien-larga-2027",
        },
    )
    assert adentro(client)


# Bloqueo tras intentos fallidos (RNF9)


def test_despues_de_varios_intentos_fallidos_se_bloquea_un_rato(client):
    usuario = nuevo_usuario("manager", Rol.MANAGER)
    for _ in range(5):
        ingresar(client, "manager", "otra-clave")
    respuesta = ingresar(client, "manager")
    assert respuesta.status_code in (200, 429)
    assert not entro(respuesta)
    assert usuario.is_active


def test_el_bloqueo_no_es_permanente(client, settings):
    from django.core.cache import cache

    nuevo_usuario("manager", Rol.MANAGER)
    for _ in range(5):
        ingresar(client, "manager", "otra-clave")
    cache.clear()  # pasa el tiempo del bloqueo
    assert entro(ingresar(client, "manager"))


# Red privada (R25, R26)


def test_el_administrador_no_ingresa_desde_internet_ni_confirma_la_contrasena(client):
    nuevo_usuario("admin", Rol.ADMINISTRADOR)
    buena = ingresar(client, "admin", REMOTE_ADDR=DE_INTERNET)
    mala = ingresar(Client(), "admin", "otra-clave", REMOTE_ADDR=DE_INTERNET)
    assert buena.status_code == mala.status_code == 200
    assert "no coinciden" in buena.content.decode()
    assert "red privada" not in buena.content.decode()
    assert not ingresado(client)


def test_el_administrador_ingresa_desde_la_red_privada(client):
    nuevo_usuario("admin", Rol.ADMINISTRADOR)
    assert entro(ingresar(client, "admin", REMOTE_ADDR=DE_LA_VPN))


def test_una_sesion_de_administrador_desde_internet_se_cierra(client):
    client.force_login(nuevo_usuario("admin", Rol.ADMINISTRADOR))
    respuesta = client.get(reverse("catalogos:cliente_lista"), REMOTE_ADDR=DE_INTERNET)
    assert respuesta.status_code == 403
    assert not adentro(client, REMOTE_ADDR=DE_LA_VPN)


def test_el_panel_no_existe_desde_internet(administrador):
    assert administrador.get("/admin/", REMOTE_ADDR=DE_INTERNET).status_code == 404
    assert administrador.get("/admin/", REMOTE_ADDR=DE_LA_VPN).status_code == 200


def test_la_manager_entra_desde_internet(client):
    usuario = nuevo_usuario("manager", Rol.MANAGER)
    client.force_login(usuario)
    assert adentro(client, REMOTE_ADDR=DE_INTERNET)


def test_el_panel_no_tiene_un_ingreso_propio(client):
    respuesta = client.get("/admin/login/", REMOTE_ADDR=DE_LA_VPN)
    assert respuesta.status_code == 302
    assert respuesta.url.startswith(reverse("account_login"))


def test_la_direccion_inventada_en_x_forwarded_for_no_cuenta(rf, settings):
    settings.PROXIES_CONFIABLES = ["172.18.0.0/16"]
    # Sin pasar por el proxy, la cabecera se ignora
    directo = rf.get("/", REMOTE_ADDR=DE_INTERNET, HTTP_X_FORWARDED_FOR=DE_LA_VPN)
    assert ip_del_cliente(directo) == DE_INTERNET
    # Por el proxy, cuenta la última dirección que agregó el proxy, no la inventada
    por_caddy = rf.get(
        "/",
        REMOTE_ADDR="172.18.0.5",
        HTTP_X_FORWARDED_FOR=f"{DE_LA_VPN}, {DE_INTERNET}",
    )
    assert ip_del_cliente(por_caddy) == DE_INTERNET


# Pantallas de allauth que no se usan (ADR 0021 y 0026)


@pytest.mark.parametrize(
    "nombre",
    [
        "account_signup",
        "account_reset_password",
        "account_change_password",
        "account_set_password",
        "account_email",
        "mfa_index",
        "mfa_authenticate",
        "mfa_add_webauthn",
        "mfa_list_webauthn",
        "mfa_view_recovery_codes",
        "mfa_generate_recovery_codes",
    ],
)
def test_lo_que_no_se_usa_no_existe(client, nombre):
    try:
        url = reverse(nombre)
    except NoReverseMatch:
        return
    assert client.get(url).status_code == 404
    client.force_login(nuevo_usuario("manager", Rol.MANAGER))
    assert client.get(url).status_code == 404


# Sesiones (CU-01.05)


def test_ve_sus_sesiones_y_cierra_las_otras(client):
    usuario = nuevo_usuario("manager", Rol.MANAGER)
    otro_equipo = Client()
    otro_equipo.force_login(usuario)
    assert adentro(otro_equipo)
    client.force_login(usuario)
    lista = client.get(reverse("usersessions_list"))
    assert lista.status_code == 200
    assert len(lista.context["sessions"]) == 2
    client.post(reverse("usersessions_list"))
    assert adentro(client)
    assert not adentro(otro_equipo)


def test_salir_cierra_la_sesion(client):
    client.force_login(nuevo_usuario("manager", Rol.MANAGER))
    client.post(reverse("account_logout"))
    assert not adentro(client)


def test_el_bloqueo_por_ip_cuenta_al_cliente_y_no_al_proxy(client, settings):
    settings.PROXIES_CONFIABLES = ["172.18.0.0/16"]
    nuevo_usuario("manager", Rol.MANAGER)
    nuevo_usuario("otra", Rol.MANAGER)
    por_caddy = {"REMOTE_ADDR": "172.18.0.5"}
    for _ in range(10):
        ingresar(Client(), "nadie", "x", HTTP_X_FORWARDED_FOR="200.1.1.1", **por_caddy)
    respuesta = ingresar(client, "otra", HTTP_X_FORWARDED_FOR="200.2.2.2", **por_caddy)
    assert entro(respuesta)


def test_detras_de_caddy_se_bloquea_la_ip_atacante_y_la_otra_sigue_entrando(settings):
    """RNF9 sin CrowdSec: el límite por IP de allauth ve la IP real que pasa Caddy."""
    settings.PROXIES_CONFIABLES = ["172.30.10.10"]
    nuevo_usuario("manager", Rol.MANAGER)
    nuevo_usuario("otra", Rol.MANAGER)
    caddy = {"REMOTE_ADDR": "172.30.10.10"}
    atacante = {"HTTP_X_FORWARDED_FOR": "200.1.1.1", **caddy}
    legitima = {"HTTP_X_FORWARDED_FOR": "200.2.2.2", **caddy}
    # Nombres distintos: el bloqueo que se prueba es el de la IP, no el del usuario
    for n in range(10):
        ingresar(Client(), f"nadie{n}", "x", **atacante)

    # Con la contraseña buena, la IP atacante no pasa: allauth devuelve el formulario
    bloqueada = ingresar(Client(), "manager", **atacante)
    assert bloqueada.status_code == 200
    assert "Demasiados intentos fallidos" in bloqueada.content.decode()

    assert entro(ingresar(Client(), "otra", **legitima))

    # Un X-Forwarded-For que no viene de Caddy no se cree: no bloquea a otro
    inventado = {"HTTP_X_FORWARDED_FOR": "200.2.2.2", "REMOTE_ADDR": "200.9.9.9"}
    assert entro(ingresar(Client(), "manager", **inventado))


@pytest.mark.parametrize(
    "ruta",
    [
        "/admin/mfa/authenticator/",
        "/admin/usersessions/usersession/",
        "/admin/account/emailaddress/",
        "/admin/auth/group/",
    ],
)
def test_el_panel_no_toca_llaves_sesiones_correo_ni_grupos(administrador, ruta):
    assert administrador.get(ruta, REMOTE_ADDR=DE_LA_VPN).status_code == 404


def test_el_cambio_de_contrasena_del_panel_va_al_propio(administrador):
    respuesta = administrador.get("/admin/password_change/", REMOTE_ADDR=DE_LA_VPN)
    assert respuesta.url == reverse("cuentas:contrasena")


# La raíz del sitio


def test_la_raiz_lleva_al_ingreso_sin_sesion(client):
    assert client.get(reverse("inicio")).url == reverse("account_login")


def test_la_raiz_lleva_al_dia_con_la_sesion_iniciada(client):
    client.force_login(nuevo_usuario("manager", Rol.MANAGER))
    assert client.get(reverse("inicio")).url == reverse("despacho:dia")


# Las pantallas de la cuenta (CU-01.02 a CU-01.05)

PANTALLAS_DE_LA_CUENTA = ["cuentas:contrasena", "usersessions_list"]


@pytest.mark.parametrize("pantalla", PANTALLAS_DE_LA_CUENTA)
def test_las_pantallas_de_la_cuenta_se_abren(client, pantalla):
    client.force_login(nuevo_usuario("manager", Rol.MANAGER))
    assert client.get(reverse(pantalla)).status_code == 200
