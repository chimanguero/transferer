"""Reglas propias del ingreso con allauth (ADR 0021 y 0026, CU-01.01)."""

from allauth.account.adapter import DefaultAccountAdapter
from allauth.account.internal.stagekit import clear_login
from allauth.mfa.adapter import DefaultMFAAdapter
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


class SinSegundoPaso(DefaultMFAAdapter):
    """El ingreso es con usuario y contraseña (ADR 0026).

    Las llaves que ya estaban registradas quedan en la base, pero no se piden.
    """

    def is_mfa_enabled(self, user, types=None):
        return False
