"""Vistas de CU-03: crear, modificar, cancelar y consultar reservas."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import Exists, OuterRef, Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.generic import (
    CreateView,
    DetailView,
    FormView,
    ListView,
    TemplateView,
    UpdateView,
)

from transferer.catalogos.models import Cliente, Lugar

from .forms import CancelarForm, ReservaForm, contactos_para
from .models import Parte, ParteReserva, Reserva


def con_parte(**filtro):
    """Alguna parte de la reserva cumple el filtro."""
    return Exists(ParteReserva.objects.filter(reserva=OuterRef("pk"), **filtro))


class ReservaMixin(LoginRequiredMixin, PermissionRequiredMixin):
    def handle_no_permission(self):
        # Sin ingresar, al ingreso; con usuario pero sin permiso, 403
        self.raise_exception = self.request.user.is_authenticated
        return super().handle_no_permission()


class EstadoMixin:
    """Reservas solo sabe si está cancelada. El estado completo depende de los
    servicios y lo calcula despacho, que extiende estas vistas (ADR 0003)."""

    estados = [("vigente", "Vigente"), ("cancelada", "Cancelada")]

    def estado(self, reserva):
        return "Cancelada" if reserva.cancelada else "Vigente"


class Lista(EstadoMixin, ReservaMixin, ListView):
    """CU-03.08. Por defecto, desde hoy en adelante."""

    permission_required = "reservas.view_reserva"
    template_name = "reservas/lista.html"
    context_object_name = "reservas"
    paginate_by = 50

    def get_queryset(self):
        pedido = self.request.GET
        reservas = (
            Reserva.objects.con_inicio()
            .select_related("cliente", "origen", "destino")
            .prefetch_related("partes")
            .order_by("inicio")
        )
        fecha = parse_date(pedido.get("fecha", ""))
        if fecha:
            reservas = reservas.filter(con_parte(fecha_hora__date=fecha))
        elif not pedido.get("pasadas"):
            hoy = timezone.localtime().replace(
                hour=0, minute=0, second=0, microsecond=0
            )
            reservas = reservas.filter(con_parte(fecha_hora__gte=hoy))
        texto = pedido.get("q", "").strip()
        if texto:
            # Sin distinguir mayúsculas ni tildes, como los catálogos (CU-02.07)
            condicion = con_parte(vuelo__unaccent__icontains=texto)
            for campo in ["nombre_referencia", "cliente__nombre", "barco"]:
                condicion |= Q(**{f"{campo}__unaccent__icontains": texto})
            reservas = reservas.filter(condicion)
        for campo in ["cliente", "tipo_traslado", "origen", "destino"]:
            valor = pedido.get(campo)
            if valor:
                reservas = reservas.filter(**{campo: valor})
        return self.filtrar_estado(reservas, pedido.get("estado"))

    def filtros(self):
        lugares = [(lugar.pk, lugar.nombre) for lugar in Lugar.objects.all()]
        return [
            ("cliente", "Cliente", [(c.pk, c.nombre) for c in Cliente.objects.all()]),
            ("tipo_traslado", "Tipo de traslado", Reserva.TipoTraslado.choices),
            ("estado", "Estado", self.estados),
            ("origen", "Origen", lugares),
            ("destino", "Destino", lugares),
        ]

    def filtrar_estado(self, reservas, estado):
        vigente = con_parte(cancelada__isnull=True)
        if estado == "cancelada":
            return reservas.filter(~vigente)
        if estado == "vigente":
            return reservas.filter(vigente)
        return reservas

    def get_context_data(self, **kwargs):
        pedido = self.request.GET
        filtros = [(*f, pedido.get(f[0], "")) for f in self.filtros()]
        sin_pagina = pedido.copy()
        sin_pagina.pop("page", None)
        contexto = super().get_context_data(
            filtros=filtros,
            buscando=any(pedido.get(f) for f in pedido if f != "page"),
            parametros=sin_pagina.urlencode(),
            **kwargs,
        )
        for reserva in contexto["reservas"]:
            reserva.etiqueta_estado = self.estado(reserva)
        return contexto


class Detalle(EstadoMixin, ReservaMixin, DetailView):
    permission_required = "reservas.view_reserva"
    template_name = "reservas/detalle.html"
    context_object_name = "reserva"
    queryset = Reserva.objects.select_related(
        "cliente", "origen", "destino", "contacto"
    ).prefetch_related("partes__cancelada_por")

    def get_context_data(self, **kwargs):
        return super().get_context_data(estado=self.estado(self.object), **kwargs)


class GuardarMixin(ReservaMixin):
    form_class = ReservaForm
    template_name = "reservas/formulario.html"

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        messages.success(self.request, "Guardado.")
        return respuesta

    def get_success_url(self):
        return reverse("reservas:detalle", args=[self.object.pk])


class Alta(GuardarMixin, CreateView):
    permission_required = "reservas.add_reserva"


class Copiar(Alta):
    """CU-03.07. El alta con los datos de la original, salvo las fechas. Sin vínculo
    con la original."""

    def dispatch(self, request, *args, **kwargs):
        self.original = get_object_or_404(Reserva, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_initial(self):
        inicial = {
            campo: self.original.serializable_value(campo)
            for campo in ReservaForm.Meta.fields
        }
        for parte in self.original.partes.all():
            inicial[f"{parte.parte}_vuelo"] = parte.vuelo
            inicial[f"{parte.parte}_hora_vuelo"] = parte.hora_vuelo
        return inicial

    def get_context_data(self, **kwargs):
        return super().get_context_data(original=self.original, **kwargs)


class NoCanceladaMixin:
    """La reserva cancelada no se modifica ni se vuelve a cancelar (CU-03.02, 03.04)."""

    def dispatch(self, request, *args, **kwargs):
        reserva = get_object_or_404(Reserva, pk=kwargs["pk"])
        if request.user.has_perm("reservas.change_reserva") and reserva.cancelada:
            messages.error(request, "La reserva está cancelada y no se puede cambiar.")
            return redirect("reservas:detalle", reserva.pk)
        return super().dispatch(request, *args, **kwargs)


class Modificacion(NoCanceladaMixin, GuardarMixin, UpdateView):
    permission_required = "reservas.change_reserva"
    model = Reserva


class Cancelar(NoCanceladaMixin, ReservaMixin, FormView):
    """CU-03.04, la reserva entera. Pide el motivo y no se reactiva."""

    permission_required = "reservas.change_reserva"
    form_class = CancelarForm
    template_name = "reservas/cancelar.html"

    def dispatch(self, request, *args, **kwargs):
        self.reserva = get_object_or_404(Reserva, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "reserva": self.reserva}

    def get_context_data(self, **kwargs):
        return super().get_context_data(reserva=self.reserva, **kwargs)

    def form_valid(self, form):
        partes = form.partes()
        self.reserva.cancelar(self.request.user, form.cleaned_data["motivo"], partes)
        messages.success(self.request, cancelado(partes))
        return redirect("reservas:detalle", self.reserva.pk)


def cancelado(partes):
    if partes is None:
        return "Reserva cancelada."
    return f"{Parte(partes[0]).label} cancelada. La otra parte sigue vigente."


class Contactos(ReservaMixin, TemplateView):
    """Las opciones de contacto, ordenadas al cambiar el cliente del formulario."""

    permission_required = "reservas.add_reserva"
    template_name = "reservas/contactos.html"

    def get_context_data(self, **kwargs):
        pedido = self.request.GET
        return super().get_context_data(
            contactos=contactos_para(pedido.get("cliente")),
            elegido=pedido.get("contacto", ""),
            **kwargs,
        )
