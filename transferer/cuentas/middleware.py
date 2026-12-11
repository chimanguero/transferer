from allauth.mfa.models import Authenticator
from django.contrib.auth import logout
from django.http import Http404
from django.shortcuts import redirect, render

from .models import Rol
from .red import desde_red_privada

# Las pantallas de allauth que se usan. El resto (registro libre, correo, recuperación
# por correo, cambio de contraseña propio de allauth) no existe (ADR 0021).
DE_ALLAUTH = {
    "account_login",
    "account_logout",
    "account_inactive",
    "account_reauthenticate",
    "mfa_index",
    "mfa_authenticate",
    "mfa_reauthenticate",
    "mfa_list_webauthn",
    "mfa_add_webauthn",
    "mfa_remove_webauthn",
    "mfa_edit_webauthn",
    "mfa_reauthenticate_webauthn",
    "mfa_view_recovery_codes",
    "mfa_generate_recovery_codes",
    "mfa_download_recovery_codes",
    "usersessions_list",
}

# Mientras falta cambiar la contraseña provisional o registrar la llave
AL_ENTRAR = {
    "account_logout",
    "account_reauthenticate",
    "mfa_reauthenticate",
    "mfa_reauthenticate_webauthn",
    "mfa_add_webauthn",
    "mfa_view_recovery_codes",
    "mfa_download_recovery_codes",
}


class AccesoMiddleware:
    """El orden del ingreso y lo que solo se usa desde la red privada.

    1. Las pantallas de allauth que no se usan no existen.
    2. El panel y el administrador, solo desde la red privada (R25, R26).
    3. Con contraseña provisional, primero se cambia (CU-01.01, CU-01.03).
    4. Sin segundo paso registrado, se registra una llave antes de entrar (CU-01.01).
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, vista, args, kwargs):
        ruta = request.resolver_match
        nombre = ruta.url_name or ""
        de_allauth = (ruta.app_name or "") == "" and nombre.split("_")[0] in {
            "account",
            "mfa",
            "usersessions",
        }
        if de_allauth and nombre not in DE_ALLAUTH:
            raise Http404
        privada = desde_red_privada(request)
        if ruta.namespace == "admin" and not privada:
            raise Http404
        usuario = request.user
        if not usuario.is_authenticated:
            return None
        if usuario.rol == Rol.ADMINISTRADOR and not privada:
            logout(request)
            return render(request, "cuentas/solo_red_privada.html", status=403)
        if ruta.view_name == "cuentas:contrasena" or nombre in AL_ENTRAR:
            return None
        if usuario.contrasena_provisional:
            return redirect("cuentas:contrasena")
        if not Authenticator.objects.filter(
            user=usuario, type=Authenticator.Type.WEBAUTHN
        ).exists():
            return redirect("mfa_add_webauthn")
        return None
