"""Dar un aviso (CU-10.01): se guarda y se entrega.

El aviso a la manager se muestra en el despacho (CU-10.02) y sale como notificación Web
Push a cada celular de un usuario con rol Manager que la activó (ADR 0011). El aviso al
administrador sale por correo (ADR 0019) y no figura en el despacho. Si la entrega
falla, el aviso queda guardado igual.
"""

import json
import logging
from datetime import datetime, timedelta
from urllib.parse import urlsplit

import requests
from django.conf import settings
from django.contrib.sessions.models import Session
from django.core.mail import send_mail
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from transferer.configuracion import parametros
from transferer.cuentas.models import Rol

from .models import Aviso, Destinatario, SuscripcionNotificaciones

registro = logging.getLogger(__name__)


# El error de una tarea, sin la traza: puede llevar rutas o datos del entorno (R23)
LARGO_DEL_ERROR = 500


def dar(tipo, destinatario=Destinatario.MANAGER, **datos):
    """Guarda el aviso y lo entrega cuando la transacción se confirma."""
    if datos.get("error"):
        datos["error"] = str(datos["error"])[:LARGO_DEL_ERROR]
    aviso = Aviso.objects.create(tipo=tipo, destinatario=destinatario, **datos)
    transaction.on_commit(lambda: entregar(aviso))
    return aviso


def entregar(aviso):
    if aviso.destinatario == Destinatario.ADMINISTRADOR:
        _correo(aviso)
    else:
        notificar(aviso)


def _hora(valor):
    return timezone.localtime(valor).strftime("%H:%M") if valor else ""


def texto(aviso):
    """Qué pasó, con el vehículo, el chofer, el servicio, la parada y la hora. Sin
    montos, datos de pasajeros, contactos ni posición (RF10.2)."""
    partes = [aviso.get_tipo_display()]
    if aviso.vehiculo:
        partes.append(str(aviso.vehiculo))
    if aviso.chofer:
        partes.append(str(aviso.chofer))
    if aviso.servicio:
        servicio = aviso.servicio
        partes.append(
            f"servicio de {_hora(servicio.inicio_estimado)} a "
            f"{_hora(servicio.fin_estimado)}"
        )
    if aviso.parada:
        partes.append(f"parada {aviso.parada.lugar}")
    if aviso.detenido_desde:
        partes.append(f"detenido desde las {_hora(aviso.detenido_desde)}")
    if aviso.detalle:
        partes.append(aviso.detalle)
    return f"{_hora(aviso.generado)} - " + ". ".join(partes) + "."


# Notificaciones a la manager (ADR 0011)


# Los servicios de notificaciones de los navegadores (RNF15). El servidor solo les
# envía a ellos: nunca a una dirección de la red privada ni a otra cualquiera.
SERVICIOS_PUSH = (
    "fcm.googleapis.com",
    "updates.push.services.mozilla.com",
    ".push.apple.com",
    ".notify.windows.com",
)


def endpoint_valido(endpoint):
    if not isinstance(endpoint, str) or len(endpoint) > 500:
        return False
    try:
        partes = urlsplit(endpoint)
        puerto = partes.port
    except ValueError:
        return False
    host = (partes.hostname or "").lower()
    return (
        partes.scheme == "https"
        and not partes.username
        and not partes.password
        and puerto in (None, 443)
        and any(
            host.endswith(s) if s.startswith(".") else host == s for s in SERVICIOS_PUSH
        )
    )


def _sesion_http():
    sesion = requests.Session()
    # Sin redirecciones: el pedido no sale del servicio de notificaciones
    sesion.max_redirects = 0
    return sesion


def configurado():
    return bool(settings.VAPID_PRIVADA and settings.VAPID_PUBLICA)


def vigentes():
    """Las suscripciones de una sesión abierta de un usuario activo con rol Manager.
    Las de sesiones cerradas o vencidas, o de usuarios desactivados, se borran."""
    abiertas = set(
        Session.objects.filter(expire_date__gt=timezone.now()).values_list(
            "session_key", flat=True
        )
    )
    lista = []
    for suscripcion in SuscripcionNotificaciones.objects.select_related("usuario"):
        usuario = suscripcion.usuario
        if not usuario.is_active or suscripcion.sesion not in abiertas:
            suscripcion.delete()
        elif usuario.rol == Rol.MANAGER:
            lista.append(suscripcion)
    return lista


def notificar(aviso):
    if not configurado():
        return
    from pywebpush import WebPushException, webpush

    contenido = json.dumps(
        {
            "titulo": "Transferer",
            "texto": texto(aviso),
            "url": f"{reverse('transversales:avisos')}?aviso={aviso.pk}",
        }
    )
    sesion_http = _sesion_http()
    for suscripcion in vigentes():
        if not endpoint_valido(suscripcion.endpoint):
            suscripcion.delete()
            continue
        try:
            webpush(
                subscription_info={
                    "endpoint": suscripcion.endpoint,
                    "keys": {"p256dh": suscripcion.p256dh, "auth": suscripcion.auth},
                },
                data=contenido,
                vapid_private_key=settings.VAPID_PRIVADA,
                vapid_claims={"sub": settings.VAPID_CONTACTO},
                ttl=3600,
                timeout=10,
                requests_session=sesion_http,
            )
        except WebPushException as error:
            respuesta = getattr(error, "response", None)
            if respuesta is not None and respuesta.status_code in (404, 410):
                # El navegador la dio de baja
                suscripcion.delete()
            else:
                registro.warning("No salió la notificación del aviso %s", aviso.pk)
        except Exception:
            # El aviso queda en el despacho aunque la notificación no salga (CU-10.01)
            registro.warning("No salió la notificación del aviso %s", aviso.pk)


# Avisos al administrador (ADR 0019)


def _correo(aviso):
    destinos = settings.AVISOS_ADMINISTRADOR
    if not destinos:
        registro.error("Aviso al administrador sin destinatario: %s", aviso.tarea)
        return
    cuerpo = "\n".join(
        linea
        for linea in [
            f"Tarea: {aviso.tarea}" if aviso.tarea else "",
            f"Hora: {timezone.localtime(aviso.generado):%d/%m/%Y %H:%M}",
            f"Error: {aviso.error}" if aviso.error else "",
            aviso.detalle,
        ]
        if linea
    )
    try:
        send_mail(
            f"Transferer: {aviso.get_tipo_display().lower()}",
            cuerpo,
            None,
            destinos,
        )
    except Exception:
        registro.exception("No salió el correo del aviso %s", aviso.pk)


# El día de los avisos (CU-10.02)


def limites(dia):
    """Para el servidor, el día va hasta el cierre de turnos de la madrugada siguiente
    (CU-06.04)."""
    zona = timezone.get_current_timezone()
    desde = datetime.combine(dia, parametros.cierre_de_turnos(), tzinfo=zona)
    return desde, desde + timedelta(days=1)


def dia_en_curso():
    ahora = timezone.localtime()
    dia = ahora.date()
    if ahora.time() < parametros.cierre_de_turnos():
        dia -= timedelta(days=1)
    return dia


def del_dia(dia):
    desde, hasta = limites(dia)
    return Aviso.objects.filter(
        destinatario=Destinatario.MANAGER, generado__gte=desde, generado__lt=hasta
    ).select_related("servicio", "vehiculo", "chofer__usuario", "parada__lugar")
