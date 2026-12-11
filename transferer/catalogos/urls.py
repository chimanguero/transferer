from django.urls import path

from . import views

app_name = "catalogos"

RUTAS = {
    "cliente": "clientes",
    "contacto": "contactos",
    "proveedor": "proveedores",
    "lugar": "lugares",
    "vehiculo": "vehiculos",
}

urlpatterns = []
for slug, ruta in RUTAS.items():
    catalogo = {"catalogo": slug}
    urlpatterns += [
        path(f"{ruta}/", views.Lista.as_view(), catalogo, name=f"{slug}_lista"),
        path(f"{ruta}/nuevo/", views.Alta.as_view(), catalogo, name=f"{slug}_nuevo"),
        path(
            f"{ruta}/<uuid:pk>/",
            views.Detalle.as_view(),
            catalogo,
            name=f"{slug}_detalle",
        ),
        path(
            f"{ruta}/<uuid:pk>/editar/",
            views.Modificacion.as_view(),
            catalogo,
            name=f"{slug}_editar",
        ),
        path(
            f"{ruta}/<uuid:pk>/desactivar/",
            views.Desactivar.as_view(),
            catalogo,
            name=f"{slug}_desactivar",
        ),
        path(
            f"{ruta}/<uuid:pk>/activar/",
            views.Activar.as_view(),
            catalogo,
            name=f"{slug}_activar",
        ),
        path(
            f"{ruta}/<uuid:pk>/borrar/",
            views.Borrar.as_view(),
            catalogo,
            name=f"{slug}_borrar",
        ),
    ]

urlpatterns += [
    path(
        "vehiculos/<uuid:vehiculo>/periodos/nuevo/",
        views.PeriodoAlta.as_view(),
        name="periodo_nuevo",
    ),
    path(
        "periodos/<uuid:pk>/editar/",
        views.PeriodoModificacion.as_view(),
        name="periodo_editar",
    ),
    path(
        "periodos/<uuid:pk>/borrar/",
        views.PeriodoBorrar.as_view(),
        name="periodo_borrar",
    ),
]
