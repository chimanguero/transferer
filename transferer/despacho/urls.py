from django.urls import path

from . import views

app_name = "despacho"

urlpatterns = [
    path("", views.Dia.as_view(), name="dia"),
    path("disponibilidad/", views.Disponibilidad.as_view(), name="disponibilidad"),
    path("servicios/nuevo/", views.Armar.as_view(), name="armar"),
    path("servicios/<uuid:pk>/", views.Detalle.as_view(), name="servicio"),
    path("servicios/<uuid:pk>/editar/", views.Modificar.as_view(), name="modificar"),
    path("servicios/<uuid:pk>/asignar/", views.Asignar.as_view(), name="asignar"),
]
