from django import forms
from django.contrib.gis.geos import Point
from django.core.validators import MinValueValidator

from transferer.configuracion.models import ElementoLista

from .models import Cliente, Contacto, Lugar, PeriodoNoDisponible, Proveedor, Vehiculo


class Formulario(forms.ModelForm):
    """Textos en voseo y la opción vacía de las listas en castellano."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.error_messages["required"] = "Falta este dato."
            if isinstance(campo, forms.ModelChoiceField):
                campo.empty_label = "Elegí una opción"
            elif isinstance(campo, forms.TypedChoiceField) and campo.choices:
                campo.choices = [("", "Elegí una opción"), *campo.choices[1:]]
            # Incluye DecimalField
            if isinstance(campo, forms.IntegerField):
                campo.error_messages["min_value"] = (
                    "Tiene que ser %(limit_value)s o más."
                )
                campo.error_messages["max_value"] = (
                    "Tiene que ser %(limit_value)s o menos."
                )


class ClienteForm(Formulario):
    class Meta:
        model = Cliente
        fields = ["nombre", "tipo", "telefono", "email", "documento", "condicion_iva"]


class ContactoForm(Formulario):
    class Meta:
        model = Contacto
        fields = ["nombre", "telefono", "cliente"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["cliente"].queryset = activos_mas_actual(
            Cliente, self.instance.cliente_id
        )


class ProveedorForm(Formulario):
    class Meta:
        model = Proveedor
        fields = ["nombre", "telefono", "email"]


class LugarForm(Formulario):
    # La ubicación se carga con coordenadas hasta que exista el mapa propio (ADR 0012)
    latitud = forms.DecimalField(
        max_digits=9, decimal_places=6, min_value=-90, max_value=90
    )
    longitud = forms.DecimalField(
        max_digits=9, decimal_places=6, min_value=-180, max_value=180
    )

    class Meta:
        model = Lugar
        fields = ["nombre", "tipo", "pais", "latitud", "longitud"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["tipo"].queryset = elementos_activos(
            ElementoLista.Lista.TIPO_LUGAR, self.instance.tipo_id
        )
        if self.instance.ubicacion:
            self.initial["latitud"] = round(self.instance.ubicacion.y, 6)
            self.initial["longitud"] = round(self.instance.ubicacion.x, 6)

    def _post_clean(self):
        datos = self.cleaned_data
        if "latitud" in datos and "longitud" in datos:
            self.instance.ubicacion = Point(
                float(datos["longitud"]), float(datos["latitud"]), srid=4326
            )
        super()._post_clean()


class VehiculoForm(Formulario):
    class Meta:
        model = Vehiculo
        fields = ["patente", "categoria", "capacidad"]
        error_messages = {
            "patente": {
                "unique": "Ya hay un vehículo con esa patente, activo o desactivado."
            }
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["categoria"].queryset = elementos_activos(
            ElementoLista.Lista.CATEGORIA_VEHICULO, self.instance.categoria_id
        )
        capacidad = self.fields["capacidad"]
        capacidad.min_value = 1
        capacidad.widget.attrs["min"] = 1
        capacidad.validators.append(MinValueValidator(1))

    def clean_patente(self):
        return " ".join(self.cleaned_data["patente"].upper().split())


class PeriodoForm(Formulario):
    class Meta:
        model = PeriodoNoDisponible
        fields = ["desde", "hasta", "motivo"]
        widgets = {
            "desde": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
            ),
            "hasta": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
            ),
        }

    def clean(self):
        datos = super().clean()
        desde, hasta = datos.get("desde"), datos.get("hasta")
        if desde and hasta and hasta <= desde:
            self.add_error("hasta", "El fin tiene que ser posterior al inicio.")
        return datos


def activos_mas_actual(modelo, actual_id):
    """Los activos, más el que ya tiene el registro aunque esté desactivado."""
    return modelo.objects.filter(activo=True) | modelo.objects.filter(pk=actual_id)


def elementos_activos(lista, actual_id):
    elementos = ElementoLista.objects.filter(lista=lista)
    return elementos.filter(activo=True) | elementos.filter(pk=actual_id)
