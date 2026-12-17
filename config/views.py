from django.conf import settings
from django.shortcuts import redirect
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.cache import never_cache
from django.views.generic import TemplateView


class Inicio(View):
    """La raíz: al ingreso o, con la sesión iniciada, adonde lleva el ingreso."""

    def get(self, request):
        if request.user.is_authenticated:
            return redirect(settings.LOGIN_REDIRECT_URL)
        return redirect(settings.LOGIN_URL)


class SinConexion(TemplateView):
    template_name = "sin-conexion.html"


class Manifiesto(TemplateView):
    template_name = "manifest.webmanifest"
    content_type = "application/manifest+json"


# El navegador tiene que ver cada versión nueva del service worker apenas se publica.
@method_decorator(never_cache, name="dispatch")
class ServiceWorker(TemplateView):
    template_name = "sw.js"
    content_type = "text/javascript"
