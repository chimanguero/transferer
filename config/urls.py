from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView, TemplateView

from . import views

# El ingreso al panel pasa por el ingreso con dos pasos (ADR 0021)
admin.site.login = RedirectView.as_view(pattern_name="account_login", query_string=True)
# Y el cambio de contraseña, por el propio (CU-01.03)
admin.site.password_change = RedirectView.as_view(pattern_name="cuentas:contrasena")

urlpatterns = [
    path("", views.Inicio.as_view(), name="inicio"),
    path("sin-conexion/", views.SinConexion.as_view(), name="sin_conexion"),
    path("manifest.webmanifest", views.Manifiesto.as_view(), name="manifiesto"),
    # En la raíz, para que el service worker abarque toda la webapp
    path("sw.js", views.ServiceWorker.as_view(), name="service_worker"),
    path("despacho/", include("transferer.despacho.urls")),
    path("reportes/", include("transferer.reportes.urls")),
    # Reservas con el estado que calcula despacho (ADR 0003)
    path("reservas/", include("transferer.despacho.urls_reservas")),
    path("catalogos/", include("transferer.catalogos.urls")),
    path("cuentas/", include("transferer.cuentas.urls")),
    path("registro/", include("transferer.transversales.urls")),
    path("acceso/", include("allauth.urls")),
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
