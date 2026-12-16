"""Vistas de CU-04: el calendario, armar, modificar, asignar y publicar servicios.

También extiende las vistas de reservas con el estado completo y con lo que un cambio de
reserva provoca en sus servicios (ADR 0003, orquestación desde arriba).
"""

import calendar
from datetime import datetime, timedelta

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Exists, F, OuterRef, Q
from django.forms.utils import ErrorDict
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.utils.dateformat import format as formato
from django.utils.dateparse import parse_date, parse_datetime
from django.views.generic import (
    CreateView,
    DetailView,
    FormView,
    TemplateView,
    UpdateView,
)

from transferer.catalogos.models import Proveedor, Vehiculo
from transferer.cuentas.models import Chofer
from transferer.reservas import views as reservas
from transferer.reservas.models import PARTES, ParteReserva

from . import publicacion, reversion, servicios
from .forms import (
    AsignarForm,
    CancelarServicioForm,
    ItinerarioForm,
    RepartirForm,
    TercerizarForm,
)
from .models import ReservaEnServicio, Servicio, Version

VISTAS = {"agenda": "Por chofer", "lista": "Lista"}
PERIODOS = [
    ("Día", "despacho:dia"),
    ("Semana", "despacho:semana"),
    ("Mes", "despacho:mes"),
]
# La agenda muestra al menos este rango de horas (decisión 402)
DESDE, HASTA = 6, 22
# Columnas de cinco minutos
POR_HORA = 12


def dia_pedido(request):
    """El día del pedido, u hoy si falta, está mal escrito o no existe (2026-02-30)."""
    try:
        return parse_date(request.GET.get("dia", "")) or timezone.localdate()
    except ValueError:
        return timezone.localdate()


def al_dia(nombre, dia):
    return redirect(f"{reverse(nombre)}?dia={dia:%Y-%m-%d}")


def del_dia(dia):
    """Los servicios del día con su itinerario y su publicación (CU-04.01, 2)."""
    lista = [
        con_itinerario(s)
        for s in Servicio.objects.filter(dia=dia).select_related(
            "vehiculo", "chofer__usuario", "proveedor"
        )
    ]
    version = Version.objects.ultima(dia)
    terminado = publicacion.dia_terminado(dia)
    return publicacion.marcar(lista, version, terminado), version, terminado


def con_itinerario(servicio):
    """Las paradas, los pasajeros a bordo, los conflictos y las advertencias."""
    servicio.itinerario = servicios.itinerario_actual(servicio)
    cargas = servicios.a_bordo(servicio.itinerario)
    servicio.paradas_en_orden = list(zip(servicio.itinerario, cargas, strict=True))
    servicio.maximo_a_bordo = max(cargas, default=0)
    servicio.pasajeros = sum(
        servicios.cantidad(p) for parada in servicio.itinerario for p in parada.suben
    )
    servicio.motivos_conflicto = servicios.conflictos(servicio, servicio.itinerario)
    servicio.advertencias = list(
        dict.fromkeys(
            advertencia
            for parada in servicio.itinerario
            for p in parada.suben
            for advertencia in p.reserva.advertencias
        )
    )
    return servicio


class ServicioMixin(reservas.ReservaMixin):
    pass


class Dia(ServicioMixin, TemplateView):
    """CU-04.01. El día en curso, por chofer o en lista; la última vista queda."""

    permission_required = "despacho.view_servicio"
    template_name = "despacho/dia.html"
    extra_context = {"periodos": PERIODOS}

    def get_context_data(self, **kwargs):
        dia = dia_pedido(self.request)
        vista = self.request.GET.get("vista")
        if vista in VISTAS:
            self.request.session["vista_despacho"] = vista
        vista = self.request.session.get("vista_despacho", "agenda")
        lista, version, terminado = del_dia(dia)
        sin_cubrir = list(servicios.sin_cubrir(dia))
        return super().get_context_data(
            dia=dia,
            version=version,
            terminado=terminado,
            pendientes=sum(s.pendiente for s in lista),
            anterior=dia - timedelta(days=1),
            siguiente=dia + timedelta(days=1),
            hoy=timezone.localdate(),
            vista=vista,
            vistas=VISTAS,
            servicios=lista,
            sin_cubrir=sin_cubrir,
            agenda=agenda(dia, lista) if vista == "agenda" else None,
            # Para exportar los tercerizados de un proveedor (CU-09.04)
            proveedores=Proveedor.objects.filter(
                pk__in=Servicio.objects.exclude(proveedor=None).values("proveedor")
            ),
            **exportar(lista, version),
            **kwargs,
        )


def exportar(lista, version):
    """Para exportar el día publicado (CU-09.01 a 09.03, decisión 417): los choferes con
    servicios en la versión y lo que no figura en los archivos."""
    if version is None:
        return {}
    choferes = {
        foto["chofer_id"]: foto["chofer"]
        for foto in version.hoja_de_ruta["servicios"].values()
        if foto["chofer_id"]
    }
    return {
        "choferes_publicados": sorted(choferes.items(), key=lambda c: c[1]),
        "afuera": sum(
            1
            for s in lista
            if s.publicada is None and not s.cancelado and not s.pendiente
        ),
    }


def agenda(dia, del_dia):
    """Una fila por chofer y una de servicios sin chofer; las horas de izquierda a
    derecha y cada servicio como un bloque de su duración (decisión 402)."""
    inicio_dia = timezone.make_aware(datetime.combine(dia, datetime.min.time()))

    def minutos(momento):
        return int((momento - inicio_dia).total_seconds() // 60)

    vigentes = [s for s in del_dia if not s.cancelado]
    desde = min([DESDE, *(minutos(s.inicio_estimado) // 60 for s in vigentes)])
    hasta = max([HASTA, *(-(-minutos(s.fin_estimado) // 60) for s in vigentes)])
    hasta = min(max(hasta, desde + 1), 48)

    def bloque(servicio):
        inicio = max(minutos(servicio.inicio_estimado), desde * 60)
        fin = min(minutos(servicio.fin_estimado), hasta * 60)
        return {
            "servicio": servicio,
            "columna": (inicio - desde * 60) // 5 + 1,
            "fin": max((fin - desde * 60) // 5 + 1, (inicio - desde * 60) // 5 + 2),
        }

    choferes = list(
        Chofer.objects.filter(
            Q(usuario__is_active=True) | Q(pk__in=[s.chofer_id for s in vigentes])
        ).select_related("usuario", "vehiculo_habitual")
    )
    filas = [
        {
            "titulo": str(chofer),
            "detalle": chofer.vehiculo_habitual or "",
            "bloques": [bloque(s) for s in vigentes if s.chofer_id == chofer.pk],
        }
        for chofer in choferes
    ]
    sueltos = [
        bloque(s) for s in vigentes if s.chofer_id is None and not s.proveedor_id
    ]
    if sueltos:
        filas.append({"titulo": "Sin chofer", "detalle": "", "bloques": sueltos})
    tercerizados = [bloque(s) for s in vigentes if s.proveedor_id]
    if tercerizados:
        filas.append({"titulo": "Tercerizados", "detalle": "", "bloques": tercerizados})
    return {
        "columnas": (hasta - desde) * POR_HORA,
        "horas": [
            {"hora": f"{h % 24:02d}", "columna": (h - desde) * POR_HORA + 1}
            for h in range(desde, hasta)
        ],
        "filas": filas,
    }


class Detalle(ServicioMixin, DetailView):
    """CU-04.01, 7: el servicio con sus reservas y sus paradas en orden."""

    permission_required = "despacho.view_servicio"
    template_name = "despacho/servicio.html"
    context_object_name = "servicio"
    queryset = Servicio.objects.select_related(
        "vehiculo", "chofer__usuario", "proveedor", "cancelado_por"
    )

    def get_object(self, queryset=None):
        servicio = con_itinerario(super().get_object(queryset))
        version = Version.objects.ultima(servicio.dia)
        terminado = publicacion.dia_terminado(servicio.dia)
        servicio = publicacion.marcar([servicio], version, terminado)[0]
        # Para exportar la lista de la frontera (CU-09.05)
        servicio.cruzan, servicio.advertencias_frontera = servicios.para_la_frontera(
            servicio
        )
        return servicio


class Itinerario(ServicioMixin):
    form_class = ItinerarioForm
    template_name = "despacho/itinerario.html"

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "dia": self.dia()}

    def post(self, request, *args, **kwargs):
        if request.POST.get("accion") == "paradas":
            # Solo vuelve a armar las paradas con las reservas elegidas: sin validar ni
            # mostrar errores, porque la manager todavía no cargó el horario
            form = self.get_form()
            form._errors = ErrorDict()
            return self.render_to_response(self.get_context_data(form=form))
        return super().post(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        motivos = servicios.conflictos(self.object) if self.object else []
        return super().get_context_data(
            dia=self.dia(), motivos_conflicto=motivos, **kwargs
        )

    def form_valid(self, form):
        self.object = form.save()
        publicacion.actualizar_revision(self.object)
        messages.success(self.request, "Guardado.")
        return redirect("despacho:servicio", self.object.pk)


class NoCanceladoMixin:
    """Un servicio cancelado no se modifica ni se asigna (CU-04.04, CU-04.06)."""

    def dispatch(self, request, *args, **kwargs):
        servicio = get_object_or_404(Servicio, pk=kwargs["pk"])
        if request.user.has_perm("despacho.change_servicio") and servicio.cancelado:
            messages.error(request, "El servicio está cancelado y no se puede cambiar.")
            return redirect("despacho:servicio", servicio.pk)
        return super().dispatch(request, *args, **kwargs)


class Armar(Itinerario, CreateView):
    """CU-04.03."""

    permission_required = "despacho.add_servicio"

    def dia(self):
        return dia_pedido(self.request)

    def post(self, request, *args, **kwargs):
        self.object = None
        return super().post(request, *args, **kwargs)


class Modificar(NoCanceladoMixin, Itinerario, UpdateView):
    """CU-04.04, camino principal."""

    permission_required = "despacho.change_servicio"
    model = Servicio

    def dia(self):
        return self.get_object().dia

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        return super().post(request, *args, **kwargs)


class Asignar(NoCanceladoMixin, ServicioMixin, UpdateView):
    """CU-04.06. Los libres primero; el vehículo habitual del chofer, propuesto."""

    permission_required = "despacho.change_servicio"
    model = Servicio
    form_class = AsignarForm
    template_name = "despacho/asignar.html"
    context_object_name = "servicio"

    def form_valid(self, form):
        estaba_tercerizado = Servicio.objects.filter(
            pk=self.object.pk, proveedor__isnull=False
        ).exists()
        with transaction.atomic():
            self.object = form.save()
            cambiaron = servicios.actualizar_montos(self.object)
        publicacion.actualizar_revision(self.object)
        messages.success(self.request, "Guardado.")
        if estaba_tercerizado and cambiaron:
            # Vuelve a cobrar el chofer: que la manager lo revise (CU-04.06, 3B)
            messages.warning(
                self.request,
                "Vuelve a cobrar el chofer en: "
                + ", ".join(str(r) for r in cambiaron)
                + ". Revisá quién cobra cada reserva.",
            )
        return redirect("despacho:servicio", self.object.pk)


class Tercerizar(NoCanceladoMixin, ServicioMixin, UpdateView):
    """CU-04.07: camino principal, 3A, 3B, 5A, 5B y 6B. Afuera: iniciado o finalizado
    (2B, entrega 3), exportar al proveedor (6A, CU-09.04) y sus hechos (6C)."""

    permission_required = "despacho.change_servicio"
    model = Servicio
    form_class = TercerizarForm
    template_name = "despacho/tercerizar.html"
    context_object_name = "servicio"

    def get_context_data(self, **kwargs):
        cobra_el_chofer = [
            r.parte_reserva.reserva
            for r in self.object.reservas.select_related("parte_reserva__reserva")
            if r.monto_a_cobrar is not None
        ]
        return super().get_context_data(cobra_el_chofer=cobra_el_chofer, **kwargs)

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()
            servicios.actualizar_montos(self.object)
        publicacion.actualizar_revision(self.object)
        messages.success(self.request, f"Tercerizado a {self.object.proveedor}.")
        return redirect("despacho:servicio", self.object.pk)


class Repartir(ServicioMixin, FormView):
    """CU-04.05: camino principal, 3A, 3C, 4A, 4B, 5A a 5C, 7A a 7D, 8A y 8B. Afuera:
    iniciado o finalizado (3B, entrega 3) y qué pasajeros van (4C, con CU-03.03)."""

    permission_required = "despacho.change_servicio"
    form_class = RepartirForm
    template_name = "despacho/repartir.html"

    def dispatch(self, request, *args, **kwargs):
        self.parte = get_object_or_404(
            ParteReserva.objects.select_related(
                "reserva__origen", "reserva__destino", "reserva__cliente"
            ),
            pk=kwargs["pk"],
        )
        if request.user.has_perm(self.permission_required) and self.parte.cancelada:
            messages.error(request, "Está cancelada y no se reparte.")
            return redirect("reservas:detalle", self.parte.reserva_id)
        self.dia = timezone.localdate(self.parte.fecha_hora)
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        return {
            **super().get_form_kwargs(),
            "parte": self.parte,
            "servicios_del_dia": list(
                Servicio.objects.vigentes()
                .filter(dia=self.dia)
                .select_related("vehiculo", "chofer__usuario", "proveedor")
            ),
        }

    def get_context_data(self, **kwargs):
        ubicados = sum(
            f.cantidad_pasajeros for f in servicios.reparto(self.parte).values()
        )
        return super().get_context_data(
            parte=self.parte,
            reserva=self.parte.reserva,
            dia=self.dia,
            sin_ubicar=self.parte.reserva.cantidad_pasajeros - ubicados,
            **kwargs,
        )

    def form_valid(self, form):
        try:
            cambiados = servicios.repartir(self.parte, form.cantidades(), form.montos())
        except ValidationError as error:
            for mensaje in error.messages:
                form.add_error(None, mensaje)
            return self.form_invalid(form)
        for servicio in cambiados:
            publicacion.actualizar_revision(servicio)
        messages.success(self.request, "Reparto guardado.")
        return redirect("reservas:detalle", self.parte.reserva_id)


class Cancelar(NoCanceladoMixin, ServicioMixin, FormView):
    """CU-04.08, camino principal. Publicado y de un día que no terminó, la cancelación
    queda pendiente de publicar (5A); de un día terminado, no se publica (2C). Revertir
    llega con la 1b (decisión 444)."""

    permission_required = "despacho.change_servicio"
    form_class = CancelarServicioForm
    template_name = "despacho/servicio_cancelar.html"

    def dispatch(self, request, *args, **kwargs):
        self.servicio = get_object_or_404(Servicio, pk=kwargs["pk"])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        con_itinerario(self.servicio)
        reservas_ = list(
            dict.fromkeys(
                parte.reserva
                for parada in self.servicio.itinerario
                for parte in parada.suben
            )
        )
        return super().get_context_data(
            servicio=self.servicio,
            reservas=reservas_,
            queda_pendiente=self.servicio.publicada is not None
            and not publicacion.dia_terminado(self.servicio.dia),
            **kwargs,
        )

    def form_valid(self, form):
        servicio = servicios.cancelar(
            self.servicio, self.request.user, form.cleaned_data["motivo"]
        )
        version = Version.objects.ultima(servicio.dia)
        terminado = publicacion.dia_terminado(servicio.dia)
        if publicacion.pendiente(servicio, version, terminado):
            messages.success(
                self.request,
                "Servicio cancelado. La cancelación queda pendiente de publicar.",
            )
        else:
            messages.success(self.request, "Servicio cancelado.")
        return redirect("despacho:servicio", servicio.pk)


class Disponibilidad(ServicioMixin, TemplateView):
    """CU-04.02. Vehículos y choferes libres en un horario."""

    permission_required = "despacho.view_servicio"
    template_name = "despacho/disponibilidad.html"

    def get_context_data(self, **kwargs):
        pedido = self.request.GET
        dia = dia_pedido(self.request)
        contexto = {
            "dia": dia,
            "desde": pedido.get("desde", ""),
            "hasta": pedido.get("hasta", ""),
        }
        inicio = parse_datetime(f"{dia}T{contexto['desde']}")
        fin = parse_datetime(f"{dia}T{contexto['hasta']}")
        if inicio and fin:
            inicio, fin = timezone.make_aware(inicio), timezone.make_aware(fin)
            if fin <= inicio:
                fin += timedelta(days=1)
            vehiculos, choferes = servicios.disponibilidad(inicio, fin)
            contexto.update(
                vehiculos=vehiculos,
                choferes=choferes,
                hay_vehiculo_libre=any(not choques for _, choques in vehiculos),
                hay_chofer_libre=any(not choques for _, choques in choferes),
            )
        return super().get_context_data(**contexto, **kwargs)


class Periodo(ServicioMixin, TemplateView):
    """CU-04.01, 4 y 5: los días de una semana o de un mes, con los destacados."""

    permission_required = "despacho.view_servicio"
    extra_context = {"periodos": PERIODOS}

    def get_context_data(self, **kwargs):
        dia = dia_pedido(self.request)
        semanas = self.semanas(dia)
        dias = [d for semana in semanas for d in semana if self.incluye(dia, d)]
        por_dia = {d: [] for d in dias}
        for s in Servicio.objects.filter(dia__in=dias).select_related(
            "vehiculo", "chofer__usuario", "proveedor"
        ):
            por_dia[s.dia].append(con_itinerario(s))
        versiones = {
            v.dia: v for v in Version.objects.filter(dia__in=dias).order_by("numero")
        }
        celdas = {}
        for d, lista in por_dia.items():
            terminado = publicacion.dia_terminado(d)
            publicacion.marcar(lista, versiones.get(d), terminado)
            vigentes = [s for s in lista if not s.cancelado]
            celdas[d] = {
                "dia": d,
                "en_periodo": True,
                "servicios": lista,
                "version": versiones.get(d),
                "terminado": terminado,
                "sin_cubrir": len(servicios.sin_cubrir(d)),
                "en_conflicto": sum(bool(s.motivos_conflicto) for s in vigentes),
                "incompletos": sum(not s.completo for s in vigentes),
                "pendientes": sum(s.pendiente for s in lista),
            }
        return super().get_context_data(
            dia=dia,
            hoy=timezone.localdate(),
            semanas=[[celdas.get(d, {"dia": d}) for d in s] for s in semanas],
            **self.navegacion(dia),
            **kwargs,
        )


class Semana(Periodo):
    template_name = "despacho/semana.html"

    def semanas(self, dia):
        lunes = dia - timedelta(days=dia.weekday())
        return [[lunes + timedelta(days=i) for i in range(7)]]

    def incluye(self, dia, otro):
        return True

    def navegacion(self, dia):
        lunes = dia - timedelta(days=dia.weekday())
        domingo = lunes + timedelta(days=6)
        return {
            "titulo": f"Semana del {formato(lunes, 'j/n')} "
            f"al {formato(domingo, 'j/n')}",
            "desde": lunes,
            "anterior": lunes - timedelta(days=7),
            "siguiente": lunes + timedelta(days=7),
        }


class Mes(Periodo):
    template_name = "despacho/mes.html"

    def semanas(self, dia):
        return calendar.Calendar().monthdatescalendar(dia.year, dia.month)

    def incluye(self, dia, otro):
        return otro.month == dia.month

    def navegacion(self, dia):
        primero = dia.replace(day=1)
        return {
            "titulo": formato(primero, "F \\d\\e Y"),
            "anterior": (primero - timedelta(days=1)).replace(day=1),
            "siguiente": (primero + timedelta(days=31)).replace(day=1),
        }


def _revertir_en(cambios, elegidos, confirmado):
    """CU-04.10, 3A: muestra cómo vuelve cada servicio y, confirmado, lo revierte. El
    servicio que nunca se publicó no tiene nada que revertir (3D)."""
    request = cambios.request
    revertibles = [s for s in elegidos if s.publicada]
    if not revertibles:
        messages.error(request, "Ningún servicio elegido estaba publicado.")
        return al_dia("despacho:cambios", cambios.dia)
    if not confirmado:
        return cambios.render_to_response(
            cambios.get_context_data(
                reversion=True,
                elegidos=revertibles,
                nuevos=[s for s in elegidos if not s.publicada],
            )
        )
    try:
        revertidos = reversion.revertir(cambios.version, revertibles)
    except reversion.NoSeRevierte as error:
        messages.error(request, f"No se revirtió nada. {error}")
        return al_dia("despacho:cambios", cambios.dia)
    en_conflicto = []
    for servicio in revertidos:
        # Con los datos revertidos: la marca sale o queda (3C, 3F.2)
        publicacion.actualizar_revision(servicio, cambios.version)
        if servicios.conflictos(servicio):
            en_conflicto.append(servicio)
    messages.success(
        request,
        "Revertido a la versión publicada: "
        + ", ".join(servicios.texto(s) for s in revertibles)
        + ".",
    )
    for servicio in en_conflicto:
        motivos = " ".join(servicios.conflictos(servicio))
        messages.error(
            request,
            f"{servicios.nombre(servicio)} quedó en conflicto: {motivos} "
            "No se publica hasta resolverlo.",
        )
    return al_dia("despacho:dia", cambios.dia)


def separar(lista):
    """Los que se publican, los que quedan afuera en conflicto y los incompletos."""
    vigentes = [s for s in lista if not s.cancelado]
    return {
        "listos": [s for s in vigentes if s.completo and not s.motivos_conflicto],
        "en_conflicto": [s for s in vigentes if s.motivos_conflicto],
        "incompletos": [
            s for s in vigentes if not s.completo and not s.motivos_conflicto
        ],
    }


class Publicar(ServicioMixin, TemplateView):
    """CU-04.09. El resumen y la primera versión del día."""

    permission_required = "despacho.add_version"
    template_name = "despacho/publicar.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.has_perm(self.permission_required):
            return super().dispatch(request, *args, **kwargs)
        self.dia = dia_pedido(request)
        self.lista, version, terminado = del_dia(self.dia)
        if version:
            messages.info(request, "El día ya está publicado.")
            return al_dia("despacho:cambios", self.dia)
        if terminado:
            messages.error(request, "El día terminó y ya no se publica.")
            return al_dia("despacho:dia", self.dia)
        if not [s for s in self.lista if not s.cancelado]:
            messages.info(request, "El día no tiene servicios y no se publica.")
            return al_dia("despacho:dia", self.dia)
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            dia=self.dia,
            advertencias=publicacion.advertencias_del_dia(self.dia),
            **separar(self.lista),
            **kwargs,
        )

    def post(self, request, *args, **kwargs):
        listos = separar(self.lista)["listos"]
        version = publicacion.publicar(self.dia, listos, request.user)
        if version is None:
            messages.error(request, "Ningún servicio del día se puede publicar.")
            return self.get(request, *args, **kwargs)
        messages.success(request, f"Publicada la versión {version.numero}.")
        return al_dia("despacho:dia", self.dia)


class Cambios(ServicioMixin, TemplateView):
    """CU-04.10: elegir, ver el resumen y publicar los cambios, o revertirlos (3A)."""

    permission_required = "despacho.add_version"
    template_name = "despacho/cambios.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.has_perm(self.permission_required):
            return super().dispatch(request, *args, **kwargs)
        self.dia = dia_pedido(request)
        lista, self.version, self.terminado = del_dia(self.dia)
        if self.version is None:
            return al_dia("despacho:publicar", self.dia)
        self.pendientes = [s for s in lista if s.pendiente]
        self.grupos = publicacion.grupos(self.pendientes)
        for grupo in self.grupos:
            for s in grupo:
                s.junto_con = [otro for otro in grupo if otro != s]
        for s in self.pendientes:
            s.diferencias = publicacion.diferencias(
                s.publicada, publicacion.foto(s, s.itinerario)
            )
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            dia=self.dia,
            version=self.version,
            terminado=self.terminado,
            pendientes=self.pendientes,
            **kwargs,
        )

    def revertir(self, elegidos, confirmado):
        return _revertir_en(self, elegidos, confirmado)

    def post(self, request, *args, **kwargs):
        pedidos = set(request.POST.getlist("servicios"))
        # Se suman los otros servicios que toca el mismo cambio de una reserva (3E)
        elegidos = [
            s
            for grupo in self.grupos
            if any(str(s.pk) in pedidos for s in grupo)
            for s in grupo
        ]
        if not elegidos:
            messages.error(request, "Elegí al menos un servicio.")
            return self.get(request, *args, **kwargs)
        accion = request.POST.get("accion")
        if accion in ("ver_reversion", "revertir"):
            return self.revertir(elegidos, accion == "revertir")
        if accion != "publicar":
            grupos = separar(elegidos)
            juntos = publicacion.juntos(elegidos)
            # Con las cancelaciones pendientes, que separar() no cuenta (CU-04.08, 5A)
            grupos["por_grupo"] = [
                s for s in elegidos if publicacion.publicable(s) and s not in juntos
            ]
            grupos["listos"] = juntos
            for s in grupos["listos"]:
                s.notificados = publicacion.choferes_notificados(s, s.publicada)
            reservas = {
                parte.reserva.pk: parte.reserva
                for s in grupos["listos"]
                for parada in s.itinerario
                for parte in parada.suben
            }
            return self.render_to_response(
                self.get_context_data(
                    resumen=True,
                    elegidos=elegidos,
                    advertencias=[
                        (r, a) for r in reservas.values() for a in r.advertencias
                    ],
                    **grupos,
                )
            )
        version = publicacion.publicar(self.dia, elegidos, request.user)
        if version is None:
            messages.error(request, "Ningún servicio elegido se puede publicar.")
            return al_dia("despacho:cambios", self.dia)
        messages.success(request, f"Publicada la versión {version.numero}.")
        return al_dia("despacho:dia", self.dia)


# Reservas con el estado completo y sus servicios (CU-03.02, CU-03.04, CU-03.08)


class EstadoCompletoMixin:
    estados = servicios.EstadoReserva.choices

    def estado(self, reserva):
        return servicios.EstadoReserva(servicios.estado_reserva(reserva)).label


def _parte_sin_cubrir():
    return servicios.con_cubiertos(
        ParteReserva.objects.filter(reserva=OuterRef("pk"), cancelada__isnull=True)
    ).filter(cubiertos__lt=F("reserva__cantidad_pasajeros"))


class ReservaLista(EstadoCompletoMixin, reservas.Lista):
    def get_queryset(self):
        reservas_ = (
            super()
            .get_queryset()
            .prefetch_related(None)
            .prefetch_related(servicios.PARTES_CON_SERVICIOS, "pasajeros")
        )
        for campo in ["vehiculo", "chofer"]:
            valor = self.request.GET.get(campo)
            if valor:
                reservas_ = reservas_.filter(
                    Exists(
                        ReservaEnServicio.objects.filter(
                            parte_reserva__reserva=OuterRef("pk"),
                            servicio__cancelado__isnull=True,
                            **{f"servicio__{campo}": valor},
                        )
                    )
                )
        return reservas_

    def filtros(self):
        """Suma vehículo y chofer, que salen de los servicios (CU-03.08, 3)."""
        return [
            *super().filtros(),
            ("vehiculo", "Vehículo", [(v.pk, str(v)) for v in Vehiculo.objects.all()]),
            (
                "chofer",
                "Chofer",
                [(c.pk, str(c)) for c in Chofer.objects.select_related("usuario")],
            ),
        ]

    def filtrar_estado(self, reservas_, estado):
        vigente = reservas.con_parte(cancelada__isnull=True)
        con_servicio = Exists(
            ReservaEnServicio.objects.filter(
                parte_reserva__reserva=OuterRef("pk"),
                parte_reserva__cancelada__isnull=True,
                servicio__cancelado__isnull=True,
            )
        )
        sin_cubrir = Exists(_parte_sin_cubrir())
        filtros = {
            "cancelada": ~vigente,
            "no_cubierta": vigente & ~con_servicio,
            "cubierta_en_parte": vigente & con_servicio & sin_cubrir,
            "cubierta": vigente & ~sin_cubrir,
        }
        if estado in filtros:
            return reservas_.filter(filtros[estado])
        return reservas_


class ReservaDetalle(EstadoCompletoMixin, reservas.Detalle):
    template_name = "despacho/reserva_detalle.html"
    queryset = reservas.Detalle.queryset.prefetch_related(None).prefetch_related(
        servicios.PARTES_CON_SERVICIOS, "pasajeros"
    )

    def get_context_data(self, **kwargs):
        return super().get_context_data(servicios=servicios_de(self.object), **kwargs)


def servicios_de(reserva):
    return [
        r.servicio
        for r in servicios.cubren(reserva.partes.all()).order_by(
            "servicio__inicio_estimado"
        )
    ]


class AjusteDeServicios:
    """Lo que un cambio de la reserva provoca en los servicios que la cubren."""

    def ajustar(self, reserva, partes_que_quedan, guardar, controlar=True):
        """Saca las partes que dejan de corresponder (CU-03.02, 6C; CU-03.04, 4),
        guarda y reacomoda los demás servicios. Si alguno rompe RF4.10, no guarda nada
        (CU-03.02, 6A, 6B y 6E)."""
        with transaction.atomic():
            cubiertas = list(servicios.cubren(reserva.partes.all()))
            # La cantidad guardada, antes del cambio (CU-03.02, 6B.1)
            anterior = type(reserva).objects.get(pk=reserva.pk).cantidad_pasajeros
            enteras = {
                r.parte_reserva_id
                for r in cubiertas
                if servicios.entera(r.parte_reserva, anterior)
            }
            afectados = {r.servicio for r in cubiertas}
            antes = {
                s.pk: (actual, servicios.problemas(s, actual))
                for s in afectados
                for actual in [servicios.itinerario_actual(s)]
            }
            for r in cubiertas:
                if r.parte_reserva.parte not in partes_que_quedan:
                    servicios.sacar(r)
            resultado = guardar()
            for servicio in afectados:
                actual, problemas_antes = antes[servicio.pk]
                partes = []
                for r in servicio.reservas.select_related(
                    "parte_reserva__reserva__origen",
                    "parte_reserva__reserva__destino",
                ):
                    parte = r.parte_reserva
                    if parte.pk in enteras:
                        parte.cantidad_en_servicio = parte.reserva.cantidad_pasajeros
                    partes.append(servicios.en_servicio(parte, servicio))
                if not partes:
                    continue
                propuestas = servicios.proponer(partes, actual)
                errores = servicios.nuevos(
                    problemas_antes, servicios.problemas(servicio, propuestas)
                )
                if errores and controlar:
                    raise ValidationError(
                        [f"{servicios.nombre(servicio)}: {e}" for e in errores]
                    )
                servicios.guardar_itinerario(servicio, propuestas)
            for servicio in afectados:
                publicacion.actualizar_revision(servicio)
            return resultado


def reparto_excedido(reserva, nueva):
    """Con menos pasajeros que los repartidos, primero se ajusta el reparto (CU-03.02,
    6B)."""
    anterior = type(reserva).objects.get(pk=reserva.pk).cantidad_pasajeros
    for parte in reserva.partes.filter(cancelada__isnull=True):
        filas = servicios.reparto(parte).values()
        repartidos = sum(f.cantidad_pasajeros for f in filas)
        if not servicios.entera(parte, anterior) and nueva < repartidos:
            return (
                f"La {parte.get_parte_display().lower()} está repartida entre "
                f"servicios con {repartidos} pasajeros. Primero ajustá el reparto."
            )
    return None


class ReservaModificacion(AjusteDeServicios, reservas.Modificacion):
    template_name = "despacho/reserva_formulario.html"

    def form_valid(self, form):
        sentido = form.cleaned_data["sentido"]
        error = reparto_excedido(self.object, form.cleaned_data["cantidad_pasajeros"])
        if error:
            form.add_error("cantidad_pasajeros", error)
            return self.form_invalid(form)
        try:
            self.object = self.ajustar(self.object, PARTES[sentido], form.save)
        except ValidationError as error:
            for mensaje in error.messages:
                form.add_error(None, mensaje)
            return self.form_invalid(form)
        messages.success(self.request, "Guardado.")
        return redirect(self.get_success_url())

    def get_context_data(self, **kwargs):
        return super().get_context_data(servicios=servicios_de(self.object), **kwargs)


class ReservaPasajeros(AjusteDeServicios, reservas.Pasajeros):
    """La lista entra en la hoja de ruta: en un servicio publicado queda pendiente de
    publicar (CU-03.03, 5D). Un lugar propio reacomoda las paradas de los servicios que
    cubren la reserva; si uno deja de cumplir RF4.10, no se guarda (3D.2)."""

    def guardar(self, guardar):
        partes = [p.parte for p in self.reserva.partes_vigentes]
        self.ajustar(self.reserva, partes, guardar)

    def guardada(self):
        pendientes = []
        for servicio in servicios_de(self.reserva):
            version = Version.objects.ultima(servicio.dia)
            if publicacion.pendiente(
                servicio, version, publicacion.dia_terminado(servicio.dia)
            ) and version.foto(servicio):
                pendientes.append(servicios.nombre(servicio))
            publicacion.actualizar_revision(servicio, version)
        if pendientes:
            messages.info(
                self.request,
                "Queda pendiente de publicar en: " + ", ".join(pendientes) + ".",
            )


class ReservaCancelar(AjusteDeServicios, reservas.Cancelar):
    """La reserva sale de los servicios que la cubrían (CU-03.04, 4)."""

    template_name = "despacho/reserva_cancelar.html"

    def form_valid(self, form):
        motivo = form.cleaned_data["motivo"]
        partes = form.partes()
        # La parte que no se cancela sigue en sus servicios (2A)
        quedan = [
            p.parte
            for p in self.reserva.partes_vigentes
            if partes is not None and p.parte not in partes
        ]
        # Cancelar se guarda siempre: no se controla RF4.10 (CU-03.04, 4)
        self.ajustar(
            self.reserva,
            quedan,
            lambda: self.reserva.cancelar(self.request.user, motivo, partes),
            controlar=False,
        )
        messages.success(self.request, reservas.cancelado(partes))
        return redirect("reservas:detalle", self.reserva.pk)

    def get_context_data(self, **kwargs):
        return super().get_context_data(servicios=servicios_de(self.reserva), **kwargs)


class CambioDeMoldeEnServicios(AjusteDeServicios, reservas.CambioDeMolde):
    """El cambio del molde en cada reserva sigue las reglas de CU-03.02 y CU-03.04 en
    sus servicios (CU-03.06, 7 y 5A)."""

    def guardar_reserva(self, form, fecha):
        reserva = form.instance
        error = reparto_excedido(reserva, form.cleaned_data["cantidad_pasajeros"])
        if error:
            raise ValidationError(f"{fecha:%d/%m/%Y}: {error}")
        try:
            self.ajustar(reserva, PARTES[form.cleaned_data["sentido"]], form.save)
        except ValidationError as error:
            raise ValidationError(
                [f"{fecha:%d/%m/%Y}: {m}" for m in error.messages]
            ) from error

    def cancelar_reserva(self, reserva, motivo):
        # Se guarda siempre (CU-03.04, 4)
        self.ajustar(
            reserva,
            [],
            lambda: reserva.cancelar(self.request.user, motivo),
            controlar=False,
        )

    def servicios_de(self, reserva):
        return servicios_de(reserva)


class ModificarRecurrente(CambioDeMoldeEnServicios, reservas.ModificarRecurrente):
    pass


class CancelarRecurrente(CambioDeMoldeEnServicios, reservas.CancelarRecurrente):
    pass
