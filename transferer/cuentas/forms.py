from django import forms
from django.contrib.auth.forms import PasswordChangeForm

from transferer.catalogos.forms import Formulario
from transferer.catalogos.models import Vehiculo

from .models import Chofer


class ChoferForm(Formulario):
    """Datos del chofer (CU-01.07). El nombre y el apellido van en su usuario."""

    nombre = forms.CharField(max_length=80)
    apellido = forms.CharField(max_length=80)

    class Meta:
        model = Chofer
        fields = ["nombre", "apellido", "telefono", "vehiculo_habitual"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        habitual = self.fields["vehiculo_habitual"]
        habitual.queryset = Vehiculo.objects.filter(activo=True)
        habitual.empty_label = "Sin vehículo habitual"
        if self.instance.pk:
            self.initial["nombre"] = self.instance.usuario.nombre
            self.initial["apellido"] = self.instance.usuario.apellido

    def save(self, commit=True):
        datos = self.cleaned_data
        if self.instance.pk:
            usuario = self.instance.usuario
            usuario.nombre, usuario.apellido = datos["nombre"], datos["apellido"]
            usuario.save(update_fields=["nombre", "apellido"])
            return super().save(commit)
        self.instance = Chofer.objects.crear(
            nombre=datos["nombre"],
            apellido=datos["apellido"],
            telefono=datos["telefono"],
            vehiculo_habitual=datos["vehiculo_habitual"],
        )
        return self.instance


class CambioContrasenaForm(PasswordChangeForm):
    """Cambio de la contraseña propia (CU-01.03), con los textos en voseo."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["old_password"].label = "Contraseña actual"
        self.fields["new_password1"].label = "Contraseña nueva"
        self.fields["new_password2"].label = "Contraseña nueva, otra vez"
        self.error_messages["password_incorrect"] = (
            "La contraseña actual no es correcta."
        )
        self.error_messages["password_mismatch"] = (
            "Las dos contraseñas nuevas no coinciden."
        )
        for campo in self.fields.values():
            campo.error_messages["required"] = "Falta este dato."
