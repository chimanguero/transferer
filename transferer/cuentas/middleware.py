from django.shortcuts import redirect
from django.urls import reverse


class ContrasenaProvisionalMiddleware:
    """Con contraseña provisional, el usuario la cambia antes de entrar (CU-01.01)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        usuario = request.user
        if usuario.is_authenticated and usuario.contrasena_provisional:
            permitidas = {reverse("cuentas:contrasena"), reverse("salir")}
            if request.path not in permitidas and not request.path.startswith(
                "/static/"
            ):
                return redirect("cuentas:contrasena")
        return self.get_response(request)
