from django.conf import settings
from django.contrib import admin
from django.urls import path
from django.views.generic import TemplateView

from . import views

urlpatterns = [
    path("", views.Inicio.as_view(), name="inicio"),
    path("sin-conexion/", views.SinConexion.as_view(), name="sin_conexion"),
    path("manifest.webmanifest", views.Manifiesto.as_view(), name="manifiesto"),
    # En la raíz, para que el service worker abarque toda la webapp
    path("sw.js", views.ServiceWorker.as_view(), name="service_worker"),
    path("admin/", admin.site.urls),
]

# Pantallas de referencia del mundo visual, con datos inventados (DESIGN.md)
if settings.DEBUG:
    urlpatterns += [
        path(
            "muestrario/despacho/",
            TemplateView.as_view(template_name="muestrario/despacho.html"),
        ),
        path(
            "muestrario/servicio-iniciado/",
            TemplateView.as_view(template_name="muestrario/servicio-iniciado.html"),
        ),
    ]
