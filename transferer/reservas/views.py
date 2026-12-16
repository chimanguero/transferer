"""Vistas de CU-03: crear, modificar, cancelar y consultar reservas."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.exceptions import ValidationError
from django.db import transaction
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

from . import planilla, recurrentes
from .forms import (
    DATOS_PASAJERO,
    CancelarForm,
    CancelarMoldeForm,
    ImportarForm,
    ModificarMoldeForm,
    MoldeForm,
    PasajerosFormSet,
    ReservaForm,
    contactos_para,
    guardar_pasajeros,
)
from .models import Parte, ParteReserva, Reserva, ReservaRecurrente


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
            .prefetch_related("partes", "pasajeros")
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
    ).prefetch_related("partes__cancelada_por", "pasajeros")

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
        return super().get_context_data(
            original=self.original,
            pasajeros_originales=self.original.pasajeros.count(),
            **kwargs,
        )

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        # Lleva la lista de pasajeros de la original (CU-03.07)
        guardar_pasajeros(
            self.object,
            [
                {d: getattr(p, d) for d in DATOS_PASAJERO}
                for p in self.original.pasajeros.all()
            ],
        )
        return respuesta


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


def propios(pasajero):
    """El lugar y el vuelo propios de cada parte, como los muestra el formulario."""
    datos = {}
    for propio in pasajero.propios.all():
        parte = propio.parte_reserva.parte
        datos[f"{parte}_lugar"] = propio.lugar_propio_id
        datos[f"{parte}_lugar_es"] = propio.lugar_es
        datos[f"{parte}_vuelo"] = propio.vuelo
        datos[f"{parte}_hora_vuelo"] = propio.hora_vuelo
    return datos


class Pasajeros(NoCanceladaMixin, ReservaMixin, TemplateView):
    """CU-03.03. La lista se edita entera y se guarda de una vez. Importar una planilla
    muestra sus pasajeros en lugar de la lista, sin guardar (3B)."""

    permission_required = "reservas.change_reserva"
    template_name = "reservas/pasajeros.html"
    prefijo = "pasajeros"

    def dispatch(self, request, *args, **kwargs):
        self.reserva = get_object_or_404(Reserva, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def formset(self, data=None, initial=None):
        return PasajerosFormSet(
            data, initial=initial, reserva=self.reserva, prefix=self.prefijo
        )

    def inicial(self):
        cargados = [
            {"id": p.pk, **{d: getattr(p, d) for d in DATOS_PASAJERO}, **propios(p)}
            for p in self.reserva.pasajeros.prefetch_related("propios__parte_reserva")
        ]
        # Filas vacías hasta la cantidad de la reserva, y al menos una
        vacias = max(self.reserva.cantidad_pasajeros - len(cargados), 1)
        return cargados + [{} for _ in range(vacias)]

    def get(self, request, *args, **kwargs):
        return self.render_to_response(
            self.get_context_data(formset=self.formset(initial=self.inicial()))
        )

    def post(self, request, *args, **kwargs):
        if "importar" in request.POST:
            return self.importar()
        if "sumar" in request.POST:
            # Una fila más, sin guardar ni perder lo escrito
            datos = request.POST.copy()
            total = f"{self.prefijo}-TOTAL_FORMS"
            try:
                filas = int(datos.get(total) or 0)
            except ValueError:
                filas = 0
            datos[total] = str(min(filas, 199) + 1)
            return self.render_to_response(
                self.get_context_data(formset=self.formset(datos))
            )
        formset = self.formset(request.POST)
        if not formset.is_valid():
            return self.render_to_response(self.get_context_data(formset=formset))
        try:
            self.guardar(lambda: guardar_pasajeros(self.reserva, formset.filas()))
        except ValidationError as error:
            formset.non_form_errors().extend(error.messages)
            return self.render_to_response(self.get_context_data(formset=formset))
        messages.success(self.request, "Lista de pasajeros guardada.")
        self.guardada()
        return redirect("reservas:detalle", self.reserva.pk)

    def guardar(self, guardar):
        """Despacho reacomoda los servicios que cubren la reserva (3D.2)."""
        guardar()

    def guardada(self):
        """Lo que despacho avisa de los servicios que cubren la reserva (5D)."""

    def importar(self):
        form = ImportarForm(self.request.POST, self.request.FILES)
        if form.is_valid():
            try:
                filas = planilla.leer(form.cleaned_data["planilla"])
            except planilla.PlanillaIlegible as error:
                # 3C: la lista no cambia
                form.add_error("planilla", str(error))
            else:
                return self.render_to_response(
                    self.get_context_data(
                        formset=self.formset(initial=filas), importada=len(filas)
                    )
                )
        return self.render_to_response(
            self.get_context_data(
                formset=self.formset(initial=self.inicial()), importar=form
            )
        )

    def get_context_data(self, **kwargs):
        pasajeros = list(self.reserva.pasajeros.all())
        kwargs.setdefault("importar", ImportarForm())
        return super().get_context_data(
            reserva=self.reserva,
            cargados=len(pasajeros),
            completos=sum(p.completo for p in pasajeros),
            **kwargs,
        )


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


# Reservas recurrentes (CU-03.05 y CU-03.06)


def _guardar_molde(molde, form):
    datos = form.cleaned_data
    molde.cliente = datos["cliente"]
    molde.datos = recurrentes.datos_del_formulario(form)
    molde.desde, molde.hasta = datos["desde"], datos["hasta"]
    molde.dias_semana = ",".join(str(d) for d in sorted(datos["dias"]))
    molde.save()


class AltaRecurrente(ReservaMixin, FormView):
    """CU-03.05."""

    permission_required = "reservas.add_reserva"
    form_class = MoldeForm
    template_name = "reservas/molde_formulario.html"

    def form_valid(self, form):
        try:
            with transaction.atomic():
                self.molde = ReservaRecurrente()
                _guardar_molde(self.molde, form)
                generadas = recurrentes.generar(self.molde, form.fechas())
        except ValidationError as error:
            for mensaje in error.messages:
                form.add_error(None, mensaje)
            return self.form_invalid(form)
        messages.success(self.request, f"Reservas generadas: {len(generadas)}.")
        return redirect("reservas:recurrente", self.molde.pk)


class MoldeMixin(ReservaMixin):
    def dispatch(self, request, *args, **kwargs):
        self.molde = get_object_or_404(ReservaRecurrente, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        return super().get_context_data(molde=self.molde, **kwargs)


class DetalleRecurrente(MoldeMixin, TemplateView):
    """Las reservas que generó el molde (CU-03.05, paso 8)."""

    permission_required = "reservas.view_reserva"
    template_name = "reservas/molde_detalle.html"

    def get_context_data(self, **kwargs):
        generadas = sorted(
            self.molde.reservas.prefetch_related("partes"), key=recurrentes.dia
        )
        return super().get_context_data(
            generadas=[(recurrentes.dia(r), r) for r in generadas],
            horas={p: self.molde.datos.get(f"{p}_fecha_hora") for p in Parte.values},
            **kwargs,
        )


class VigenteMixin:
    """El molde cancelado no se modifica ni se vuelve a cancelar."""

    def dispatch(self, request, *args, **kwargs):
        molde = get_object_or_404(ReservaRecurrente, pk=kwargs["pk"])
        if request.user.has_perm("reservas.change_reserva") and not molde.vigente:
            messages.error(request, "El molde está cancelado y no se puede cambiar.")
            return redirect("reservas:recurrente", molde.pk)
        return super().dispatch(request, *args, **kwargs)


class CambioDeMolde:
    """Lo que el cambio del molde hace en cada reserva. Despacho lo extiende para los
    servicios que la cubren (ADR 0003)."""

    def guardar_reserva(self, form, fecha):
        form.save()

    def cancelar_reserva(self, reserva, motivo):
        reserva.cancelar(self.request.user, motivo)

    def servicios_de(self, reserva):
        return []

    def rige_desde(self):
        fecha = parse_date(self.request.GET.get("rige_desde") or "")
        return max(fecha or timezone.localdate(), timezone.localdate())

    def desde_la_fecha(self):
        """Las reservas del molde desde la fecha, con sus servicios (paso 4)."""
        return [
            (fecha, reserva, self.servicios_de(reserva))
            for fecha, reserva in recurrentes.generadas_desde(
                self.molde, self.rige_desde()
            ).items()
            if not reserva.cancelada
        ]


class ModificarRecurrente(CambioDeMolde, VigenteMixin, MoldeMixin, FormView):
    """CU-03.06."""

    permission_required = "reservas.change_reserva"
    form_class = ModificarMoldeForm
    template_name = "reservas/molde_formulario.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["molde"] = self.molde
        kwargs["initial"] = {
            **self.molde.datos,
            "desde": self.molde.desde,
            "hasta": self.molde.hasta,
            "dias": self.molde.dias,
            "rige_desde": self.rige_desde(),
        }
        return kwargs

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            desde_la_fecha=self.desde_la_fecha(),
            volver=reverse("reservas:recurrente", args=[self.molde.pk]),
            **kwargs,
        )

    def form_valid(self, form):
        datos = form.cleaned_data
        plan = recurrentes.planear(
            self.molde,
            recurrentes.datos_del_formulario(form),
            datos["rige_desde"],
            datos["desde"],
            datos["hasta"],
            datos["dias"],
        )
        if plan.salen and not datos["motivo"]:
            form.add_error(
                "motivo",
                f"Salen {len(plan.salen)} días y se cancelan sus reservas: "
                "el motivo es obligatorio.",
            )
            return self.form_invalid(form)
        try:
            # Todo o nada (7C)
            with transaction.atomic():
                for reserva, fecha, nuevos in plan.cambian:
                    form_reserva = ReservaForm(data=nuevos, instance=reserva)
                    if not form_reserva.is_valid():
                        raise ValidationError(recurrentes.errores(fecha, form_reserva))
                    self.guardar_reserva(form_reserva, fecha)
                for reserva in plan.salen:
                    self.cancelar_reserva(reserva, datos["motivo"])
                _guardar_molde(self.molde, form)
                recurrentes.generar(self.molde, plan.entran)
        except ValidationError as error:
            for mensaje in error.messages:
                form.add_error(None, mensaje)
            return self.form_invalid(form)
        messages.success(
            self.request,
            f"Reservas modificadas: {len(plan.cambian)}. Generadas: "
            f"{len(plan.entran)}. Canceladas: {len(plan.salen)}.",
        )
        return redirect("reservas:recurrente", self.molde.pk)


class CancelarRecurrente(CambioDeMolde, VigenteMixin, MoldeMixin, FormView):
    """CU-03.06, 5A."""

    permission_required = "reservas.change_reserva"
    form_class = CancelarMoldeForm
    template_name = "reservas/molde_cancelar.html"

    def get_initial(self):
        return {"rige_desde": self.rige_desde()}

    def get_context_data(self, **kwargs):
        return super().get_context_data(desde_la_fecha=self.desde_la_fecha(), **kwargs)

    def form_valid(self, form):
        fecha, motivo = form.cleaned_data["rige_desde"], form.cleaned_data["motivo"]
        canceladas = 0
        with transaction.atomic():
            for reserva in recurrentes.generadas_desde(self.molde, fecha).values():
                if not reserva.cancelada:
                    self.cancelar_reserva(reserva, motivo)
                    canceladas += 1
            self.molde.cancelado_desde = fecha
            self.molde.save()
        messages.success(
            self.request, f"Molde cancelado. Reservas canceladas: {canceladas}."
        )
        return redirect("reservas:recurrente", self.molde.pk)
