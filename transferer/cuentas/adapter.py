"""Reglas propias del ingreso con allauth (ADR 0021, CU-01.01)."""

from allauth.account.adapter import DefaultAccountAdapter
from allauth.account.internal.stagekit import clear_login
from allauth.mfa.models import Authenticator
from django.shortcuts import render

from .models import Rol
from .red import desde_red_privada, ip_del_cliente


class AdaptadorCuentas(DefaultAccountAdapter):
    def is_open_for_signup(self, request):
        # Los usuarios los da de alta el administrador (CU-01.06)
        return False

    def get_client_ip(self, request):
        # Una sola fuente para la IP real: los límites de intentos (RNF9) y la lista
        # de sesiones (CU-01.05) cuentan al cliente, no a Caddy.
        return ip_del_cliente(request)

    def pre_login(self, request, user, **kwargs):
        # Segunda defensa: RolBackend ya rechaza al administrador desde afuera.
        if user.rol == Rol.ADMINISTRADOR and not desde_red_privada(request):
            clear_login(request)
            return render(request, "cuentas/solo_red_privada.html", status=403)
        return super().pre_login(request, user, **kwargs)

    def is_reauthentication_required(self, *, app):
        # El primer registro de la llave, justo después del ingreso, no pide la
        # contraseña de nuevo: sin llave el usuario todavía no usa el sistema.
        # Con una llave registrada, cambiar el segundo paso la pide (CU-01.02).
        usuario = getattr(self.request, "user", None)
        if (
            app == "allauth.mfa"
            and usuario is not None
            and usuario.is_authenticated
            and not Authenticator.objects.filter(
                user=usuario, type=Authenticator.Type.WEBAUTHN
            ).exists()
        ):
            return False
        return super().is_reauthentication_required(app=app)
