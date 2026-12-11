from django.conf import settings
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from django.views.generic import TemplateView

from . import views

urlpatterns = [
    path("", views.Inicio.as_view(), name="inicio"),
    path("sin-conexion/", views.SinConexion.as_view(), name="sin_conexion"),
    path("manifest.webmanifest", views.Manifiesto.as_view(), name="manifiesto"),
    # En la raíz, para que el service worker abarque toda la webapp
    path("sw.js", views.ServiceWorker.as_view(), name="service_worker"),
    path("catalogos/", include("transferer.catalogos.urls")),
    path("cuentas/", include("transferer.cuentas.urls")),
    path(
        "ingresar/",
        auth_views.LoginView.as_view(template_name="ingresar.html"),
        name="ingresar",
    ),
    path("salir/", auth_views.LogoutView.as_view(), name="salir"),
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
