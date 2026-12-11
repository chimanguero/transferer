"""Vistas de CU-02: alta, modificación, desactivación, borrado y búsqueda."""

import unicodedata
from dataclasses import dataclass, field

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.postgres.lookups import Unaccent
from django.db.models import ProtectedError, Q, Value
from django.db.models.functions import Lower
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from transferer.configuracion.models import ElementoLista

from . import forms
from .models import Cliente, Contacto, Lugar, PeriodoNoDisponible, Proveedor, Vehiculo


@dataclass
class Filtro:
    nombre: str
    titulo: str
    opciones: callable


@dataclass
class Config:
    slug: str
    modelo: type
    formulario: type
    titulo: str
    busqueda: list[str]
    columnas: list[tuple[str, str]]
    filtros: list[Filtro] = field(default_factory=list)
    nombre_campo: str = "nombre"


def _elementos(lista):
    return lambda: [(e.pk, e.nombre) for e in ElementoLista.objects.filter(lista=lista)]


CATALOGOS = {
    c.slug: c
    for c in [
        Config(
            "cliente",
            Cliente,
            forms.ClienteForm,
            "Clientes",
            ["nombre", "documento"],
            [
                ("Nombre", "nombre"),
                ("Tipo", "get_tipo_display"),
                ("Teléfono", "telefono"),
            ],
            [Filtro("tipo", "Tipo", lambda: Cliente.Tipo.choices)],
        ),
        Config(
            "contacto",
            Contacto,
            forms.ContactoForm,
            "Contactos",
            ["nombre", "telefono"],
            [("Nombre", "nombre"), ("Teléfono", "telefono"), ("Cliente", "cliente")],
            [
                Filtro(
                    "cliente",
                    "Cliente",
                    lambda: [(c.pk, c.nombre) for c in Cliente.objects.all()],
                )
            ],
        ),
        Config(
            "proveedor",
            Proveedor,
            forms.ProveedorForm,
            "Proveedores",
            ["nombre", "telefono"],
            [("Nombre", "nombre"), ("Teléfono", "telefono"), ("Correo", "email")],
        ),
        Config(
            "lugar",
            Lugar,
            forms.LugarForm,
            "Lugares",
            ["nombre"],
            [("Nombre", "nombre"), ("Tipo", "tipo"), ("País", "get_pais_display")],
            [Filtro("tipo", "Tipo", _elementos(ElementoLista.Lista.TIPO_LUGAR))],
        ),
        Config(
            "vehiculo",
            Vehiculo,
            forms.VehiculoForm,
            "Vehículos",
            ["patente"],
            [
                ("Patente", "patente"),
                ("Categoría", "categoria"),
                ("Capacidad", "capacidad"),
            ],
            [
                Filtro(
                    "categoria",
                    "Categoría",
                    _elementos(ElementoLista.Lista.CATEGORIA_VEHICULO),
                )
            ],
            nombre_campo="patente",
        ),
    ]
}


def paises_que_contienen(texto):
    """Los códigos de país cuyo nombre contiene el texto, sin tildes (CU-02.07)."""
    buscado = normalizar(texto)
    return [
        codigo for codigo, nombre in Lugar.Pais.choices if buscado in normalizar(nombre)
    ]


def normalizar(texto):
    sin_tildes = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in sin_tildes if not unicodedata.combining(c)).casefold()


def _permiso(modelo, accion):
    return f"catalogos.{accion}_{modelo._meta.model_name}"


class CatalogoMixin(LoginRequiredMixin, PermissionRequiredMixin):
    """Toma la configuración del catálogo de la URL. Dirección solo tiene `view`."""

    accion = "view"
    raise_exception = False

    def dispatch(self, request, *args, **kwargs):
        self.catalogo = CATALOGOS[kwargs["catalogo"]]
        self.model = self.catalogo.modelo
        return super().dispatch(request, *args, **kwargs)

    def get_permission_required(self):
        return [_permiso(self.model, self.accion)]

    def handle_no_permission(self):
        # Sin ingresar, al ingreso; con usuario pero sin permiso, 403
        self.raise_exception = self.request.user.is_authenticated
        return super().handle_no_permission()

    def get_context_data(self, **kwargs):
        usuario = self.request.user
        return super().get_context_data(
            catalogo=self.catalogo,
            catalogos=CATALOGOS.values(),
            puede_cambiar=usuario.has_perm(_permiso(self.model, "change")),
            puede_agregar=usuario.has_perm(_permiso(self.model, "add")),
            puede_borrar=usuario.has_perm(_permiso(self.model, "delete")),
            **kwargs,
        )

    def url(self, accion, *args):
        return reverse(f"catalogos:{self.catalogo.slug}_{accion}", args=args)


class Lista(CatalogoMixin, ListView):
    template_name = "catalogos/lista.html"
    context_object_name = "registros"

    def get_queryset(self):
        registros = self.model.objects.all()
        if not self.request.GET.get("desactivados"):
            registros = registros.filter(activo=True)
        texto = self.request.GET.get("q", "").strip()
        if texto:
            # Sin distinguir mayúsculas ni tildes (CU-02.07)
            condicion = Q()
            for campo in self.catalogo.busqueda:
                condicion |= Q(**{f"{campo}__unaccent__icontains": texto})
            if self.model is Lugar:
                condicion |= Q(pais__in=paises_que_contienen(texto))
            registros = registros.filter(condicion)
        for filtro in self.catalogo.filtros:
            valor = self.request.GET.get(filtro.nombre)
            if valor:
                registros = registros.filter(**{filtro.nombre: valor})
        return registros

    def get_context_data(self, **kwargs):
        filtros = [
            (f, f.opciones(), self.request.GET.get(f.nombre, ""))
            for f in self.catalogo.filtros
        ]
        return super().get_context_data(filtros=filtros, **kwargs)


class Detalle(CatalogoMixin, DetailView):
    template_name = "catalogos/detalle.html"
    context_object_name = "registro"

    def get_context_data(self, **kwargs):
        datos = []
        for nombre, campo in self.catalogo.formulario.base_fields.items():
            if nombre == "longitud":
                continue
            if nombre == "latitud":
                punto = self.object.ubicacion
                datos.append(("Ubicación", f"{punto.y:.6f}, {punto.x:.6f}"))
                continue
            valor = getattr(self.object, f"get_{nombre}_display", None)
            valor = valor() if valor else getattr(self.object, nombre)
            datos.append((campo.label or nombre, valor))
        return super().get_context_data(datos=datos, **kwargs)


class GuardarMixin:
    template_name = "catalogos/formulario.html"

    def get_form_class(self):
        return self.catalogo.formulario

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        campo = self.catalogo.nombre_campo
        repetidos = (
            self.model.objects.exclude(pk=self.object.pk)
            .annotate(valor=Lower(Unaccent(campo)))
            .filter(valor=Lower(Unaccent(Value(getattr(self.object, campo)))))
        )
        if campo == "nombre" and repetidos.exists():
            messages.warning(
                self.request,
                f"Ya existe otro registro con el mismo nombre: {self.object}.",
            )
        messages.success(self.request, "Guardado.")
        return respuesta

    def get_success_url(self):
        return self.url("detalle", self.object.pk)


class Alta(GuardarMixin, CatalogoMixin, CreateView):
    accion = "add"


class Modificacion(GuardarMixin, CatalogoMixin, UpdateView):
    accion = "change"


class Accion(CatalogoMixin, View):
    """Acción por POST sobre un registro."""

    http_method_names = ["post"]

    def post(self, request, catalogo, pk):
        self.object = get_object_or_404(self.model, pk=pk)
        return self.hacer()


class Desactivar(Accion):
    accion = "change"

    def hacer(self):
        self.object.activo = False
        self.object.save(update_fields=["activo"])
        messages.success(self.request, "Desactivado.")
        return redirect(self.url("detalle", self.object.pk))


class Activar(Accion):
    accion = "change"

    def hacer(self):
        self.object.activo = True
        self.object.save(update_fields=["activo"])
        messages.success(self.request, "Activado.")
        return redirect(self.url("detalle", self.object.pk))


class Borrar(Accion):
    accion = "delete"

    def hacer(self):
        try:
            self.object.delete()
        except ProtectedError:
            messages.error(
                self.request,
                "Está en uso y no se puede borrar. Se puede desactivar.",
            )
            return redirect(self.url("detalle", self.object.pk))
        messages.success(self.request, "Borrado.")
        return redirect(self.url("lista"))


# Períodos no disponibles de un vehículo (CU-02.06)


class PeriodoMixin(LoginRequiredMixin, PermissionRequiredMixin):
    model = PeriodoNoDisponible
    form_class = forms.PeriodoForm
    template_name = "catalogos/periodo.html"

    def handle_no_permission(self):
        self.raise_exception = self.request.user.is_authenticated
        return super().handle_no_permission()

    def get_success_url(self):
        return reverse("catalogos:vehiculo_detalle", args=[self.object.vehiculo_id])


class PeriodoAlta(PeriodoMixin, CreateView):
    permission_required = "catalogos.add_periodonodisponible"

    def dispatch(self, request, *args, **kwargs):
        self.vehiculo = get_object_or_404(Vehiculo, pk=kwargs["vehiculo"])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        return super().get_context_data(vehiculo=self.vehiculo, **kwargs)

    def form_valid(self, form):
        form.instance.vehiculo = self.vehiculo
        return super().form_valid(form)


class PeriodoModificacion(PeriodoMixin, UpdateView):
    permission_required = "catalogos.change_periodonodisponible"

    def get_context_data(self, **kwargs):
        return super().get_context_data(vehiculo=self.object.vehiculo, **kwargs)


class PeriodoBorrar(PeriodoMixin, View):
    permission_required = "catalogos.delete_periodonodisponible"
    http_method_names = ["post"]

    def post(self, request, pk):
        self.object = get_object_or_404(PeriodoNoDisponible, pk=pk)
        url = self.get_success_url()
        self.object.delete()
        messages.success(request, "Período borrado.")
        return redirect(url)
