"""Usuarios de la web en el panel de administración (CU-01.06), del administrador."""

from django import forms
from django.contrib import admin
from django.template.response import TemplateResponse
from django.urls import reverse
from django.utils.cache import add_never_cache_headers

from .models import ROLES_WEB, Rol, Usuario, contrasena_provisional


class UsuarioAdminForm(forms.ModelForm):
    rol = forms.ChoiceField(choices=[(r.value, r.label) for r in ROLES_WEB])

    class Meta:
        model = Usuario
        fields = ["username", "nombre", "apellido", "rol", "is_active"]
        labels = {"is_active": "Activo"}

    usuario_que_edita = None

    def clean(self):
        datos = super().clean()
        if (
            self.usuario_que_edita
            and self.instance.pk == self.usuario_que_edita.pk
            and (not datos.get("is_active") or datos.get("rol") != Rol.ADMINISTRADOR)
        ):
            raise forms.ValidationError(
                "El administrador no se desactiva ni se quita el rol a sí mismo (R26)."
            )
        return datos


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    form = UsuarioAdminForm
    list_display = ["username", "nombre", "apellido", "rol", "is_active"]
    list_filter = ["rol", "is_active"]
    search_fields = ["username", "nombre", "apellido"]
    actions = ["restablecer_contrasena", "restablecer_segundo_paso"]

    def get_queryset(self, request):
        # Los choferes se gestionan en la web (CU-01.07)
        return super().get_queryset(request).exclude(rol=Rol.CHOFER)

    def get_form(self, request, obj=None, **kwargs):
        formulario = super().get_form(request, obj, **kwargs)
        formulario.usuario_que_edita = request.user
        return formulario

    def has_delete_permission(self, request, obj=None):
        # Un usuario no se borra; se desactiva
        return False

    def save_model(self, request, obj, form, change):
        if not change:
            provisional = contrasena_provisional()
            obj.set_password(provisional)
            obj.contrasena_provisional = True
            request.provisionales = [(obj, provisional)]
        super().save_model(request, obj, form, change)

    def response_add(self, request, obj, post_url_continue=None):
        return self._mostrar(request, request.provisionales)

    @admin.action(description="Restablecer la contraseña (CU-01.04)")
    def restablecer_contrasena(self, request, queryset):
        return self._mostrar(
            request, [(u, u.restablecer_contrasena()) for u in queryset]
        )

    @admin.action(description="Restablecer el segundo paso (CU-01.08)")
    def restablecer_segundo_paso(self, request, queryset):
        for usuario in queryset:
            usuario.restablecer_segundo_paso()
        self.message_user(
            request,
            "Segundo paso restablecido. En el próximo ingreso se registra una llave.",
        )

    def _mostrar(self, request, provisionales):
        """La provisional se dibuja en esta respuesta, sin mensajes ni redirección."""
        respuesta = TemplateResponse(
            request,
            "cuentas/usuario_provisional.html",
            {
                "provisionales": provisionales,
                "volver": reverse("admin:cuentas_usuario_changelist"),
            },
        )
        add_never_cache_headers(respuesta)
        return respuesta


# Las llaves, los códigos, las sesiones y el correo se manejan solo por sus casos de uso
# (CU-01.02, CU-01.05, CU-01.08). Desde el panel no se tocan a mano. Los roles son fijos
# y no hay grupos (ADR 0021).
def _sacar_del_panel():
    from allauth.account.models import EmailAddress
    from allauth.mfa.models import Authenticator
    from allauth.usersessions.models import UserSession
    from django.contrib.auth.models import Group

    for modelo in (Authenticator, UserSession, EmailAddress, Group):
        if admin.site.is_registered(modelo):
            admin.site.unregister(modelo)


_sacar_del_panel()
