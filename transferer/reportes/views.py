"""Vistas de CU-09.01 a 09.03: generar el archivo y descargarlo, sin guardarlo ni
registrar quién exporta (ADR 0022)."""

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.dateparse import parse_date
from django.utils.text import slugify
from django.views import View

from transferer.catalogos.models import Proveedor
from transferer.cuentas.models import Chofer
from transferer.despacho import servicios
from transferer.despacho.models import Servicio, Version
from transferer.despacho.views import dia_pedido
from transferer.reservas.views import ReservaMixin

from . import exportacion, formatos

FORMATOS = {"pdf": (formatos.pdf, formatos.PDF), "xlsx": (formatos.xlsx, formatos.XLSX)}


class Exportar(ReservaMixin, View):
    sin_servicios = "El día no tiene servicios publicados para exportar."

    def archivo(self, version):
        raise NotImplementedError

    def volver(self, dia, mensaje):
        messages.info(self.request, mensaje)
        return redirect(f"{reverse('despacho:dia')}?dia={dia:%Y-%m-%d}")

    def get(self, request, *args, **kwargs):
        dia = dia_pedido(request)
        generar, tipo = FORMATOS.get(request.GET.get("formato"), FORMATOS["pdf"])
        version = Version.objects.ultima(dia)
        if version is None:
            return self.volver(dia, "El día no está publicado y no se exporta.")
        archivo = self.archivo(version)
        if archivo is None:
            return self.volver(dia, self.sin_servicios)
        extension = "pdf" if tipo == formatos.PDF else "xlsx"
        respuesta = HttpResponse(generar(archivo), content_type=tipo)
        respuesta["Content-Disposition"] = (
            f'attachment; filename="{archivo.nombre}.{extension}"'
        )
        # Lleva datos de pasajeros y montos: que no quede en ningún caché (R13)
        respuesta["Cache-Control"] = "no-store"
        return respuesta


class HojaDeRuta(Exportar):
    """CU-09.01. La manager y Dirección."""

    permission_required = "despacho.view_servicio"

    def archivo(self, version):
        return exportacion.hoja_de_ruta(version)


class Agenda(Exportar):
    """CU-09.02. Solo la manager, que la comparte con los choferes."""

    permission_required = "despacho.add_version"

    def archivo(self, version):
        return exportacion.agenda(version)


class AgendaDeChofer(Exportar):
    """CU-09.03. Solo la manager, que elige el chofer."""

    permission_required = "despacho.add_version"

    def archivo(self, version):
        try:
            chofer = Chofer.objects.select_related("usuario").get(
                pk=self.request.GET.get("chofer")
            )
        except (Chofer.DoesNotExist, ValueError, ValidationError) as error:
            raise Http404 from error
        self.sin_servicios = f"{chofer} no tiene servicios publicados ese día."
        return exportacion.agenda_de_chofer(version, chofer, slugify(str(chofer)))


def descargar(archivo, formato):
    generar, tipo = FORMATOS.get(formato, FORMATOS["pdf"])
    extension = "pdf" if tipo == formatos.PDF else "xlsx"
    respuesta = HttpResponse(generar(archivo), content_type=tipo)
    respuesta["Content-Disposition"] = (
        f'attachment; filename="{archivo.nombre}.{extension}"'
    )
    # Datos de pasajeros y contactos: que no quede en ningún caché (R13)
    respuesta["Cache-Control"] = "no-store"
    return respuesta


def _servicio(pk):
    try:
        return Servicio.objects.select_related(
            "vehiculo", "chofer__usuario", "proveedor"
        ).get(pk=pk, cancelado__isnull=True)
    except (Servicio.DoesNotExist, ValueError, ValidationError) as error:
        raise Http404 from error


class Tercerizados(ReservaMixin, View):
    """CU-09.04. Desde un servicio tercerizado, ese servicio; desde el despacho, los del
    proveedor en el período. Sale de los datos actuales, publicados o no."""

    permission_required = "despacho.add_version"

    def get(self, request, *args, **kwargs):
        pedido = request.GET
        if pedido.get("servicio"):
            servicio = _servicio(pedido["servicio"])
            if servicio.proveedor is None:
                raise Http404
            proveedor, lista = servicio.proveedor, [servicio]
            desde = hasta = servicio.dia
        else:
            try:
                proveedor = Proveedor.objects.get(pk=pedido.get("proveedor"))
            except (Proveedor.DoesNotExist, ValueError, ValidationError) as error:
                raise Http404 from error
            desde = parse_date(pedido.get("desde") or "") or dia_pedido(request)
            hasta = parse_date(pedido.get("hasta") or "") or desde
            if hasta < desde or (hasta - desde).days > 62:
                messages.error(request, "Elegí un período de hasta dos meses.")
                return redirect(f"{reverse('despacho:dia')}?dia={desde:%Y-%m-%d}")
            lista = list(
                Servicio.objects.vigentes()
                .filter(proveedor=proveedor, dia__gte=desde, dia__lte=hasta)
                .order_by("inicio_estimado")
            )
        archivo = exportacion.tercerizados(
            proveedor, lista, desde, hasta, slugify(str(proveedor))
        )
        if archivo is None:
            messages.info(
                request, f"{proveedor} no tiene servicios tercerizados en ese período."
            )
            return redirect(f"{reverse('despacho:dia')}?dia={desde:%Y-%m-%d}")
        return descargar(archivo, pedido.get("formato"))


class Frontera(ReservaMixin, View):
    """CU-09.05. Lleva documentos: solo la manager."""

    permission_required = "despacho.add_version"

    def get(self, request, *args, **kwargs):
        servicio = _servicio(request.GET.get("servicio"))
        reservas, _ = servicios.para_la_frontera(servicio)
        if not reservas:
            messages.info(request, "El servicio no lleva reservas que crucen a Chile.")
            return redirect("despacho:servicio", servicio.pk)
        archivo = exportacion.frontera(servicio, reservas)
        return descargar(archivo, request.GET.get("formato"))
