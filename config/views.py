from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.generic import TemplateView


class Inicio(TemplateView):
    template_name = "inicio.html"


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
