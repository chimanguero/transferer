"""CU-10.02. Ver los avisos en el despacho y activar las notificaciones del celular."""

import json

from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.http import HttpResponse, HttpResponseBadRequest
from django.utils.dateparse import parse_date
from django.views import View
from django.views.generic import TemplateView

from . import avisos
from .models import SuscripcionNotificaciones


class AvisoMixin(LoginRequiredMixin, PermissionRequiredMixin):
    def handle_no_permission(self):
        self.raise_exception = self.request.user.is_authenticated
        return super().handle_no_permission()


class Avisos(AvisoMixin, TemplateView):
    """Los avisos del día, el más reciente primero. El despacho pide el fragmento cada
    15 segundos (ADR 0016)."""

    permission_required = "transversales.view_aviso"

    def get_template_names(self):
        if self.request.GET.get("parcial"):
            return ["transversales/_avisos.html"]
        return ["transversales/avisos.html"]

    def get_context_data(self, **kwargs):
        dia = parse_date(self.request.GET.get("dia", "")) or avisos.dia_en_curso()
        lista = list(avisos.del_dia(dia))
        for aviso in lista:
            aviso.texto = avisos.texto(aviso)
        return super().get_context_data(
            dia=dia,
            avisos=lista,
            elegido=self.request.GET.get("aviso", ""),
            vapid=settings.VAPID_PUBLICA if avisos.configurado() else "",
            **kwargs,
        )


class Suscripcion(AvisoMixin, View):
    """Activa o desactiva las notificaciones de este celular, atadas a su sesión
    (ADR 0011). Solo la manager las recibe (CU-10.01)."""

    permission_required = "transversales.add_suscripcionnotificaciones"

    def post(self, request):
        try:
            datos = json.loads(request.body)
            endpoint = datos["endpoint"]
            claves = datos.get("keys") or {}
        except ValueError, KeyError, TypeError:
            return HttpResponseBadRequest()
        if not avisos.endpoint_valido(endpoint):
            return HttpResponseBadRequest()
        if datos.get("activar") is False:
            SuscripcionNotificaciones.objects.filter(
                endpoint=endpoint, usuario=request.user
            ).delete()
            return HttpResponse(status=204)
        p256dh, auth = claves.get("p256dh"), claves.get("auth")
        if not (isinstance(p256dh, str) and isinstance(auth, str)):
            return HttpResponseBadRequest()
        if len(endpoint) > 500 or len(p256dh) > 200 or len(auth) > 100:
            return HttpResponseBadRequest()
        existente = SuscripcionNotificaciones.objects.filter(endpoint=endpoint).first()
        if existente and existente.usuario_id != request.user.pk:
            # La de otro usuario no se pisa
            return HttpResponse(status=409)
        SuscripcionNotificaciones.objects.update_or_create(
            endpoint=endpoint,
            defaults={
                "usuario": request.user,
                "sesion": request.session.session_key,
                "p256dh": p256dh,
                "auth": auth,
            },
        )
        return HttpResponse(status=204)
