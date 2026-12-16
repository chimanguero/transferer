from django.urls import path

from . import views

app_name = "despacho"

urlpatterns = [
    path("", views.Dia.as_view(), name="dia"),
    path("semana/", views.Semana.as_view(), name="semana"),
    path("mes/", views.Mes.as_view(), name="mes"),
    path("publicar/", views.Publicar.as_view(), name="publicar"),
    path("cambios/", views.Cambios.as_view(), name="cambios"),
    path("disponibilidad/", views.Disponibilidad.as_view(), name="disponibilidad"),
    path("servicios/nuevo/", views.Armar.as_view(), name="armar"),
    path("servicios/<uuid:pk>/", views.Detalle.as_view(), name="servicio"),
    path("servicios/<uuid:pk>/editar/", views.Modificar.as_view(), name="modificar"),
    path("servicios/<uuid:pk>/asignar/", views.Asignar.as_view(), name="asignar"),
    path("partes/<uuid:pk>/repartir/", views.Repartir.as_view(), name="repartir"),
    path(
        "servicios/<uuid:pk>/tercerizar/",
        views.Tercerizar.as_view(),
        name="tercerizar",
    ),
    path("servicios/<uuid:pk>/cancelar/", views.Cancelar.as_view(), name="cancelar"),
]
