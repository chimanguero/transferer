from django.urls import path

from . import views

app_name = "cuentas"

urlpatterns = [
    path("choferes/", views.ChoferLista.as_view(), name="chofer_lista"),
    path("choferes/nuevo/", views.ChoferAlta.as_view(), name="chofer_nuevo"),
    path("choferes/<uuid:pk>/", views.ChoferDetalle.as_view(), name="chofer_detalle"),
    path(
        "choferes/<uuid:pk>/editar/",
        views.ChoferModificacion.as_view(),
        name="chofer_editar",
    ),
    path(
        "choferes/<uuid:pk>/desactivar/",
        views.ChoferActivo.as_view(activo=False),
        name="chofer_desactivar",
    ),
    path(
        "choferes/<uuid:pk>/activar/",
        views.ChoferActivo.as_view(activo=True),
        name="chofer_activar",
    ),
    path("usuarios/", views.UsuarioLista.as_view(), name="usuario_lista"),
    path(
        "usuarios/<uuid:pk>/restablecer/",
        views.UsuarioRestablecer.as_view(),
        name="usuario_restablecer",
    ),
    path("contrasena/", views.CambioContrasena.as_view(), name="contrasena"),
]
