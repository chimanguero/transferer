"""CU-10.03. El registro de cambios, con filtros y el historial de cada registro."""

from datetime import datetime, timedelta

from django.apps import apps
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.generic import ListView

from .models import Accion, RegistroCambio
from .registro import REGISTRADOS

# Lo que exige un permiso más que el de consulta: los usuarios, con el de verlos; el
# segundo paso, solo el administrador (decisión 453)
RESERVADOS = {
    "cuentas.usuario": "cuentas.view_usuario",
    "mfa.authenticator": "mfa.view_authenticator",
}


def visibles(usuario):
    """Los tipos de registro que ve el usuario."""
    return [
        e for e in REGISTRADOS if e not in RESERVADOS or usuario.has_perm(RESERVADOS[e])
    ]


def _fecha(texto):
    try:
        return parse_date(texto or "")
    except ValueError:
        return None


def _modelo(etiqueta):
    try:
        return apps.get_model(etiqueta)
    except LookupError, ValueError:
        return None


def nombre_de(etiqueta):
    modelo = _modelo(etiqueta)
    return modelo._meta.verbose_name.capitalize() if modelo else etiqueta


def _dato(modelo, campo):
    try:
        return str(modelo._meta.get_field(campo).verbose_name).capitalize()
    except Exception:  # noqa: BLE001 - un dato que ya no existe se ve por su nombre
        return campo


def filas(registro):
    """(dato, antes, después) de lo que figura. Un alta muestra los valores iniciales y
    un borrado los que tenía (CU-10.03)."""
    modelo = _modelo(registro.entidad)
    antes = registro.antes or {}
    despues = registro.despues or {}
    lista = []
    for campo in dict.fromkeys([*antes, *despues]):
        if campo.startswith("_"):
            continue
        a, d = antes.get(campo), despues.get(campo)
        if registro.accion == Accion.CAMBIO and a == d:
            continue
        if registro.accion != Accion.CAMBIO and a is None and d is None:
            continue
        lista.append((_dato(modelo, campo) if modelo else campo, a, d))
    return lista


# Lo que cuelga de cada registro y figura en su historial: (tipo, dato que lo une)
HIJOS = {
    "reservas.reserva": [
        ("reservas.partereserva", "reserva"),
        ("reservas.pasajero", "reserva"),
    ],
    "despacho.servicio": [("despacho.reservaenservicio", "servicio")],
    "catalogos.cliente": [("catalogos.contacto", "cliente")],
    "catalogos.vehiculo": [("catalogos.periodonodisponible", "vehiculo")],
}


def historial(etiqueta, pk):
    """El registro y lo que cuelga de él: las partes y los pasajeros de una reserva,
    las reservas de un servicio, los contactos de un cliente, los períodos de un
    vehículo."""
    condicion = Q(entidad=etiqueta, entidad_id=pk)
    for hijo, campo in HIJOS.get(etiqueta, []):
        referencia = {"_ids": {campo: str(pk)}}
        condicion |= Q(entidad=hijo) & (
            Q(antes__contains=referencia) | Q(despues__contains=referencia)
        )
    return condicion


class Registro(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = "transversales.view_registrocambio"
    template_name = "transversales/registro.html"
    context_object_name = "cambios"
    paginate_by = 50

    def handle_no_permission(self):
        self.raise_exception = self.request.user.is_authenticated
        return super().handle_no_permission()

    def get_queryset(self):
        pedido = self.request.GET
        cambios = RegistroCambio.objects.select_related("usuario").filter(
            entidad__in=visibles(self.request.user)
        )
        desde = _fecha(pedido.get("desde"))
        hasta = _fecha(pedido.get("hasta"))
        if desde:
            cambios = cambios.filter(momento__gte=_inicio(desde))
        if hasta:
            cambios = cambios.filter(momento__lt=_inicio(hasta + timedelta(days=1)))
        if pedido.get("usuario"):
            try:
                cambios = cambios.filter(usuario_id=pedido["usuario"])
                cambios.exists()
            except ValidationError, ValueError:
                cambios = cambios.none()
        entidad, pk = pedido.get("entidad"), pedido.get("id")
        if entidad and pk:
            cambios = cambios.filter(historial(entidad, pk))
        elif entidad:
            cambios = cambios.filter(entidad=entidad)
        return cambios

    def get_context_data(self, **kwargs):
        pedido = self.request.GET
        sin_pagina = pedido.copy()
        sin_pagina.pop("page", None)
        contexto = super().get_context_data(
            entidades=sorted(
                ((e, nombre_de(e)) for e in visibles(self.request.user) if _modelo(e)),
                key=lambda e: e[1],
            ),
            usuarios=get_user_model().objects.filter(
                pk__in=RegistroCambio.objects.values("usuario")
            ),
            filtro=pedido,
            parametros=sin_pagina.urlencode(),
            de=_de(pedido),
            **kwargs,
        )
        for cambio in contexto["cambios"]:
            cambio.filas = filas(cambio)
            cambio.nombre_entidad = nombre_de(cambio.entidad)
            cambio.nombre = (cambio.despues or cambio.antes or {}).get("_nombre", "")
        return contexto


def _inicio(dia):
    return timezone.make_aware(datetime.combine(dia, datetime.min.time()))


def _de(pedido):
    """El registro del historial pedido, para el título."""
    entidad, pk = pedido.get("entidad"), pedido.get("id")
    if not (entidad and pk):
        return None
    ultimo = (
        RegistroCambio.objects.filter(entidad=entidad, entidad_id=pk)
        .order_by("-momento")
        .first()
    )
    nombre = (ultimo.despues or ultimo.antes or {}).get("_nombre") if ultimo else pk
    return f"{nombre_de(entidad)}: {nombre}"
