from django.urls import path

from . import views, vistas_avisos

app_name = "transversales"

urlpatterns = [
    path("registro/", views.Registro.as_view(), name="registro"),
    path("avisos/", vistas_avisos.Avisos.as_view(), name="avisos"),
    path(
        "avisos/notificaciones/",
        vistas_avisos.Suscripcion.as_view(),
        name="notificaciones",
    ),
]
