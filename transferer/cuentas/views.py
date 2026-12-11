"""Vistas de CU-01.03, CU-01.04 y CU-01.07."""

from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.views import PasswordChangeView
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.cache import never_cache
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import CambioContrasenaForm, ChoferForm
from .models import Chofer, Rol, Usuario


class Permiso(LoginRequiredMixin, PermissionRequiredMixin):
    """Sin ingresar, al ingreso; con usuario pero sin permiso, 403."""

    def handle_no_permission(self):
        self.raise_exception = self.request.user.is_authenticated
        return super().handle_no_permission()


# Choferes (CU-01.07)


class ChoferMixin(Permiso):
    model = Chofer

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            puede_cambiar=self.request.user.has_perm("cuentas.change_chofer"),
            puede_agregar=self.request.user.has_perm("cuentas.add_chofer"),
            **kwargs,
        )


class ChoferLista(ChoferMixin, ListView):
    permission_required = "cuentas.view_chofer"
    template_name = "cuentas/chofer_lista.html"
    context_object_name = "registros"

    def get_queryset(self):
        choferes = Chofer.objects.select_related("usuario", "vehiculo_habitual")
        if not self.request.GET.get("desactivados"):
            choferes = choferes.filter(usuario__is_active=True)
        texto = self.request.GET.get("q", "").strip()
        if texto:
            choferes = choferes.filter(
                Q(usuario__nombre__unaccent__icontains=texto)
                | Q(usuario__apellido__unaccent__icontains=texto)
                | Q(telefono__icontains=texto)
            )
        return choferes


class ChoferDetalle(ChoferMixin, DetailView):
    permission_required = "cuentas.view_chofer"
    template_name = "cuentas/chofer_detalle.html"
    context_object_name = "chofer"


class ChoferGuardar(ChoferMixin):
    form_class = ChoferForm
    template_name = "cuentas/chofer_formulario.html"

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        messages.success(self.request, "Guardado.")
        return respuesta

    def get_success_url(self):
        return reverse("cuentas:chofer_detalle", args=[self.object.pk])


class ChoferAlta(ChoferGuardar, CreateView):
    permission_required = "cuentas.add_chofer"


class ChoferModificacion(ChoferGuardar, UpdateView):
    permission_required = "cuentas.change_chofer"


class ChoferActivo(Permiso, View):
    """Desactivar o volver a activar. Un chofer no se borra."""

    permission_required = "cuentas.change_chofer"
    http_method_names = ["post"]
    activo = None

    def post(self, request, pk):
        chofer = get_object_or_404(Chofer, pk=pk)
        chofer.usuario.is_active = self.activo
        chofer.usuario.save(update_fields=["is_active"])
        messages.success(request, "Activado." if self.activo else "Desactivado.")
        return redirect("cuentas:chofer_detalle", pk=pk)


# Usuarios de la web y sus contraseñas (CU-01.04)


def usuarios_que_restablece(usuario):
    """La manager, los de rol Manager o Dirección; el administrador, todos (RF1.4)."""
    roles = [Rol.MANAGER, Rol.DIRECCION]
    if usuario.rol == Rol.ADMINISTRADOR:
        roles.append(Rol.ADMINISTRADOR)
    return Usuario.objects.filter(rol__in=roles)


class UsuarioLista(Permiso, ListView):
    permission_required = "cuentas.restablecer_contrasena"
    template_name = "cuentas/usuario_lista.html"
    context_object_name = "registros"

    def get_queryset(self):
        return usuarios_que_restablece(self.request.user)


@method_decorator(never_cache, name="dispatch")
class UsuarioRestablecer(Permiso, View):
    permission_required = "cuentas.restablecer_contrasena"
    http_method_names = ["post"]

    def post(self, request, pk):
        usuario = get_object_or_404(usuarios_que_restablece(request.user), pk=pk)
        provisional = usuario.restablecer_contrasena()
        if usuario == request.user:
            update_session_auth_hash(request, usuario)
        # Se muestra una sola vez y no se guarda en ningún lado
        return render(
            request,
            "cuentas/usuario_provisional.html",
            {
                "provisionales": [(usuario, provisional)],
                "volver": reverse("cuentas:usuario_lista"),
            },
        )


# Contraseña propia (CU-01.03)


class CambioContrasena(PasswordChangeView):
    form_class = CambioContrasenaForm
    template_name = "cuentas/contrasena.html"
    success_url = reverse_lazy("inicio")

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        usuario = form.user
        usuario.contrasena_provisional = False
        usuario.save(update_fields=["contrasena_provisional"])
        messages.success(self.request, "Contraseña cambiada.")
        return respuesta
