"""Las direcciones de reservas, con las vistas que despacho extiende (ADR 0003)."""

from django.urls import path

from transferer.reservas import views as reservas

from . import views

app_name = "reservas"

urlpatterns = [
    path("", views.ReservaLista.as_view(), name="lista"),
    path("nueva/", reservas.Alta.as_view(), name="nueva"),
    path("contactos/", reservas.Contactos.as_view(), name="contactos"),
    path(
        "recurrentes/nueva/",
        reservas.AltaRecurrente.as_view(),
        name="nueva_recurrente",
    ),
    path(
        "recurrentes/<uuid:pk>/",
        reservas.DetalleRecurrente.as_view(),
        name="recurrente",
    ),
    path(
        "recurrentes/<uuid:pk>/editar/",
        views.ModificarRecurrente.as_view(),
        name="editar_recurrente",
    ),
    path(
        "recurrentes/<uuid:pk>/cancelar/",
        views.CancelarRecurrente.as_view(),
        name="cancelar_recurrente",
    ),
    path("<uuid:pk>/", views.ReservaDetalle.as_view(), name="detalle"),
    path("<uuid:pk>/copiar/", reservas.Copiar.as_view(), name="copiar"),
    path("<uuid:pk>/editar/", views.ReservaModificacion.as_view(), name="editar"),
    path("<uuid:pk>/pasajeros/", views.ReservaPasajeros.as_view(), name="pasajeros"),
    path("<uuid:pk>/cancelar/", views.ReservaCancelar.as_view(), name="cancelar"),
]
