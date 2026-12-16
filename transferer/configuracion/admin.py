"""Parámetros y listas en el panel de administración, solo del administrador (CU-10.04).
Nada se borra: un elemento de lista se desactiva."""

import re

from django import forms
from django.contrib import admin

from .models import (
    FORMATO_ENTERO,
    FORMATO_HORA,
    HORA,
    ElementoLista,
    Parametro,
)


class ParametroForm(forms.ModelForm):
    class Meta:
        model = Parametro
        fields = ["valor"]

    def clean_valor(self):
        valor = self.cleaned_data["valor"].strip()
        if self.instance.unidad == HORA:
            if not re.match(FORMATO_HORA, valor):
                raise forms.ValidationError(
                    "Una hora de 00:00 a 23:59, en la hora de la operación."
                )
        elif not re.match(FORMATO_ENTERO, valor):
            raise forms.ValidationError(
                f"Un número entero mayor que cero, en {self.instance.unidad}."
            )
        return valor


@admin.register(Parametro)
class ParametroAdmin(admin.ModelAdmin):
    form = ParametroForm
    list_display = ["__str__", "valor", "unidad"]
    readonly_fields = ["clave", "unidad"]
    fields = ["clave", "valor", "unidad"]

    def has_add_permission(self, request):
        # Los parámetros son fijos: vienen con la instalación
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class ElementoListaForm(forms.ModelForm):
    class Meta:
        model = ElementoLista
        fields = ["lista", "nombre", "orden", "activo"]

    def clean(self):
        datos = super().clean()
        lista = datos.get("lista") or self.instance.lista
        nombre = datos.get("nombre")
        if (
            nombre
            and ElementoLista.objects.filter(lista=lista, nombre__iexact=nombre)
            .exclude(pk=self.instance.pk)
            .exists()
        ):
            self.add_error("nombre", "Ya está en la lista.")
        if self.instance.pk and self.instance.activo and not datos.get("activo"):
            otros = ElementoLista.objects.filter(lista=lista, activo=True).exclude(
                pk=self.instance.pk
            )
            if not otros.exists():
                raise forms.ValidationError(
                    "Cada lista tiene al menos un elemento activo."
                )
        return datos


@admin.register(ElementoLista)
class ElementoListaAdmin(admin.ModelAdmin):
    form = ElementoListaForm
    list_display = ["nombre", "lista", "orden", "activo"]
    list_editable = ["orden"]
    list_filter = ["lista", "activo"]
    search_fields = ["nombre"]

    def get_readonly_fields(self, request, obj=None):
        # Un elemento no cambia de lista: lo registrado con él la conserva
        return ["lista"] if obj else []

    def has_delete_permission(self, request, obj=None):
        return False
