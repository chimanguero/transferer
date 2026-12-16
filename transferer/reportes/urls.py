from django.urls import path

from . import views

app_name = "reportes"

urlpatterns = [
    path("hoja-de-ruta/", views.HojaDeRuta.as_view(), name="hoja_de_ruta"),
    path("agenda/", views.Agenda.as_view(), name="agenda"),
    path("agenda-de-chofer/", views.AgendaDeChofer.as_view(), name="agenda_chofer"),
]
