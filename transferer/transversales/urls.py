from django.urls import path

from . import views

app_name = "transversales"

urlpatterns = [
    path("", views.Registro.as_view(), name="registro"),
]
