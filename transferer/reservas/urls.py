from django.urls import path

from . import views

app_name = "reservas"

urlpatterns = [
    path("", views.Lista.as_view(), name="lista"),
    path("nueva/", views.Alta.as_view(), name="nueva"),
    path("contactos/", views.Contactos.as_view(), name="contactos"),
    path("<uuid:pk>/", views.Detalle.as_view(), name="detalle"),
    path("<uuid:pk>/editar/", views.Modificacion.as_view(), name="editar"),
    path("<uuid:pk>/cancelar/", views.Cancelar.as_view(), name="cancelar"),
]
