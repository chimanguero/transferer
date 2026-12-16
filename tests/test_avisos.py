"""Pruebas de CU-10.01, dar un aviso, y CU-10.02, ver los avisos (1b, sin tablets).
Decisión 457.

Datos inventados.
"""

import json
from datetime import datetime, timedelta
from io import StringIO
from unittest import mock

import pytest
from django.contrib.gis.geos import Point
from django.contrib.sessions.models import Session
from django.core import mail
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import Client
from django.urls import reverse
from django.utils import timezone
from pywebpush import WebPushException

from tests import test_despacho
from tests.conftest import nuevo_usuario
from tests.test_publicacion import listo
from transferer.configuracion import parametros
from transferer.cuentas.models import Rol
from transferer.despacho.models import Servicio
from transferer.transversales import avisos
from transferer.transversales.correo import MsmtpBackend
from transferer.transversales.models import (
    Aviso,
    Destinatario,
    SuscripcionNotificaciones,
    TipoAviso,
)

pytestmark = pytest.mark.django_db

datos = test_despacho.datos
flota = test_despacho.flota

URL = reverse("transversales:avisos")
NOTIFICACIONES = reverse("transversales:notificaciones")


@pytest.fixture
def vapid(settings):
    settings.VAPID_PUBLICA = "clave-publica-de-prueba"
    settings.VAPID_PRIVADA = "clave-privada-de-prueba"


def en_el_dia(hora, dia=None):
    dia = dia or avisos.dia_en_curso()
    return datetime.combine(
        dia,
        datetime.strptime(hora, "%H:%M").time(),
        tzinfo=timezone.get_current_timezone(),
    )


def fragmento(cliente, **extra):
    return cliente.get(URL, {"parcial": 1, **extra})


def suscribir(cliente, endpoint="https://fcm.googleapis.com/fcm/send/abc"):
    return cliente.post(
        NOTIFICACIONES,
        json.dumps({"endpoint": endpoint, "keys": {"p256dh": "clave", "auth": "auth"}}),
        content_type="application/json",
    )


# CU-10.01. Dar un aviso


def test_un_aviso_a_la_manager_se_ve_en_el_despacho(
    manager, datos, flota, django_capture_on_commit_callbacks
):
    servicio = listo(manager, datos, flota)
    with django_capture_on_commit_callbacks(execute=True):
        avisos.dar(
            TipoAviso.DETENIDO,
            servicio=servicio,
            vehiculo=flota["combi"],
            chofer=flota["marta"],
            detenido_desde=timezone.now() - timedelta(minutes=12),
            posicion=Point(-68.3, -54.8, srid=4326),
        )
    respuesta = fragmento(manager)
    assert respuesta.status_code == 200
    contenido = respuesta.content.decode()
    assert "Detenido fuera de una parada" in contenido
    assert "AA 000 AA" in contenido
    assert "Marta Ibáñez" in contenido
    assert "detenido desde las" in contenido
    assert reverse("despacho:servicio", args=[servicio.pk]) in contenido
    # Sin efecto sobre la operación (R6, R8)
    assert Servicio.objects.get(pk=servicio.pk).chofer == flota["marta"]


def test_el_texto_no_lleva_posicion_montos_ni_pasajeros(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    aviso = avisos.dar(
        TipoAviso.LLEGADA_TARDE,
        servicio=servicio,
        posicion=Point(-68.3, -54.8, srid=4326),
    )
    texto = avisos.texto(aviso)
    assert "-68" not in texto and "-54" not in texto
    assert "Familia Ríos" not in texto
    assert "1000" not in texto


def test_el_mas_reciente_primero_y_solo_los_del_dia(manager):
    hoy = avisos.dia_en_curso()
    Aviso.objects.create(
        tipo=TipoAviso.PRUEBA,
        destinatario=Destinatario.MANAGER,
        detalle="primero",
        generado=en_el_dia("10:00"),
    )
    Aviso.objects.create(
        tipo=TipoAviso.PRUEBA,
        destinatario=Destinatario.MANAGER,
        detalle="segundo",
        generado=en_el_dia("11:00"),
    )
    Aviso.objects.create(
        tipo=TipoAviso.PRUEBA,
        destinatario=Destinatario.MANAGER,
        detalle="de ayer",
        generado=en_el_dia("10:00", hoy - timedelta(days=1)),
    )
    lista = [a.detalle for a in fragmento(manager).context["avisos"]]
    assert lista == ["segundo", "primero"]
    ayer = fragmento(manager, dia=(hoy - timedelta(days=1)).isoformat())
    assert [a.detalle for a in ayer.context["avisos"]] == ["de ayer"]


def test_la_madrugada_es_del_dia_anterior(manager):
    """El día va hasta el cierre de los turnos de la madrugada siguiente (CU-10.02)."""
    hoy = avisos.dia_en_curso()
    cierre = parametros.cierre_de_turnos()
    antes_del_cierre = datetime.combine(
        hoy + timedelta(days=1), cierre, tzinfo=timezone.get_current_timezone()
    ) - timedelta(minutes=5)
    Aviso.objects.create(
        tipo=TipoAviso.PRUEBA,
        destinatario=Destinatario.MANAGER,
        detalle="madrugada",
        generado=antes_del_cierre,
    )
    assert [a.detalle for a in fragmento(manager).context["avisos"]] == ["madrugada"]


def test_el_aviso_al_administrador_va_por_correo_y_no_al_despacho(
    manager, settings, django_capture_on_commit_callbacks
):
    settings.AVISOS_ADMINISTRADOR = ["admin@example.com"]
    with django_capture_on_commit_callbacks(execute=True):
        avisos.dar(
            TipoAviso.FALLA_DE_TAREA,
            Destinatario.ADMINISTRADOR,
            tarea="copia_nocturna",
            error="Sin espacio en el disco",
        )
    assert not fragmento(manager).context["avisos"]
    [correo] = mail.outbox
    assert correo.to == ["admin@example.com"]
    assert "copia_nocturna" in correo.body
    assert "Sin espacio en el disco" in correo.body


def test_sin_destino_del_correo_el_aviso_queda_guardado(
    settings, db, django_capture_on_commit_callbacks
):
    settings.AVISOS_ADMINISTRADOR = []
    with django_capture_on_commit_callbacks(execute=True):
        avisos.dar(TipoAviso.FALLA_DE_TAREA, Destinatario.ADMINISTRADOR, tarea="x")
    assert Aviso.objects.count() == 1
    assert not mail.outbox


def test_el_correo_sale_con_msmtp_sin_secretos():
    mensaje = mail.EmailMessage("Asunto", "Cuerpo", "de@example.com", ["a@example.com"])
    with mock.patch("subprocess.run") as correr:
        assert MsmtpBackend().send_messages([mensaje]) == 1
    comando = correr.call_args.args[0]
    assert comando[0] == "msmtp"
    assert b"Cuerpo" in correr.call_args.kwargs["input"]


# Notificaciones Web Push (ADR 0011)


def test_la_manager_activa_las_notificaciones_de_su_sesion(manager, vapid):
    contenido = manager.get(URL).content.decode()
    assert "data-notificaciones" in contenido
    assert suscribir(manager).status_code == 204
    suscripcion = SuscripcionNotificaciones.objects.get()
    assert suscripcion.usuario.username == "manager"
    assert suscripcion.sesion == manager.session.session_key


def test_desactivar_borra_la_suscripcion(manager, vapid):
    suscribir(manager)
    respuesta = manager.post(
        NOTIFICACIONES,
        json.dumps(
            {"endpoint": "https://fcm.googleapis.com/fcm/send/abc", "activar": False}
        ),
        content_type="application/json",
    )
    assert respuesta.status_code == 204
    assert not SuscripcionNotificaciones.objects.exists()


@pytest.mark.parametrize(
    "cuerpo",
    [
        "no es json",
        json.dumps({"keys": {}}),
        json.dumps({"endpoint": "http://inseguro.example.com", "keys": {}}),
        json.dumps(
            {"endpoint": "https://fcm.googleapis.com/fcm/send/x", "keys": {"auth": 1}}
        ),
    ],
)
def test_una_suscripcion_mal_formada_no_se_guarda(manager, cuerpo):
    respuesta = manager.post(NOTIFICACIONES, cuerpo, content_type="application/json")
    assert respuesta.status_code == 400
    assert not SuscripcionNotificaciones.objects.exists()


def test_direccion_ve_los_avisos_y_no_recibe_notificaciones(direccion, vapid):
    assert fragmento(direccion).status_code == 200
    assert "data-notificaciones" not in direccion.get(URL).content.decode()
    assert suscribir(direccion).status_code == 403


def test_el_chofer_no_ve_los_avisos(db, flota):
    cliente = Client()
    cliente.force_login(flota["marta"].usuario)
    assert cliente.get(URL).status_code in (302, 403)


def test_sin_configurar_no_ofrece_activarlas(manager, settings):
    settings.VAPID_PRIVADA = ""
    contenido = manager.get(URL).content.decode()
    assert "no están configuradas" in contenido


def test_la_notificacion_sale_a_cada_sesion_abierta_de_la_manager(
    manager, vapid, django_capture_on_commit_callbacks
):
    suscribir(manager)
    with mock.patch("pywebpush.webpush") as enviar:
        with django_capture_on_commit_callbacks(execute=True):
            aviso = avisos.dar(TipoAviso.PRUEBA, detalle="Probando")
    [llamada] = enviar.call_args_list
    assert llamada.kwargs["subscription_info"]["endpoint"] == (
        "https://fcm.googleapis.com/fcm/send/abc"
    )
    contenido = json.loads(llamada.kwargs["data"])
    assert "Probando" in contenido["texto"]
    assert str(aviso.pk) in contenido["url"]


def test_cerrar_la_sesion_corta_las_notificaciones(manager, vapid):
    suscribir(manager)
    manager.post(reverse("account_logout"))
    assert not SuscripcionNotificaciones.objects.exists()


def test_una_sesion_cerrada_desde_otro_lado_no_recibe(manager, vapid):
    suscribir(manager)
    Session.objects.filter(session_key=manager.session.session_key).delete()
    with mock.patch("pywebpush.webpush") as enviar:
        avisos.notificar(avisos.dar(TipoAviso.PRUEBA))
    assert not enviar.called
    assert not SuscripcionNotificaciones.objects.exists()


def test_un_usuario_desactivado_no_recibe(manager, vapid):
    suscribir(manager)
    usuario = SuscripcionNotificaciones.objects.get().usuario
    usuario.is_active = False
    usuario.save()
    with mock.patch("pywebpush.webpush") as enviar:
        avisos.notificar(avisos.dar(TipoAviso.PRUEBA))
    assert not enviar.called


def test_si_la_notificacion_falla_el_aviso_queda(manager, vapid):
    suscribir(manager)
    with mock.patch("pywebpush.webpush", side_effect=RuntimeError("sin red")):
        avisos.notificar(avisos.dar(TipoAviso.PRUEBA))
    assert Aviso.objects.count() == 1
    assert SuscripcionNotificaciones.objects.exists()


def test_una_suscripcion_vencida_se_borra(manager, vapid):
    suscribir(manager)
    vencida = WebPushException("Gone", response=mock.Mock(status_code=410))
    with mock.patch("pywebpush.webpush", side_effect=vencida):
        avisos.notificar(avisos.dar(TipoAviso.PRUEBA))
    assert not SuscripcionNotificaciones.objects.exists()


# El despacho y los comandos


def test_el_despacho_pide_los_avisos_cada_15_segundos(manager):
    contenido = manager.get(reverse("despacho:dia")).content.decode()
    assert f"{URL}?parcial=1" in contenido
    assert 'hx-trigger="every 15s"' in fragmento(manager).content.decode()


def test_el_comando_de_claves_vapid(db):
    salida = StringIO()
    call_command("claves_vapid", stdout=salida)
    lineas = dict(linea.split("=", 1) for linea in salida.getvalue().split())
    assert len(lineas["VAPID_PUBLICA"]) == 87
    assert len(lineas["VAPID_PRIVADA"]) == 43


def test_el_aviso_de_prueba(db, settings):
    settings.AVISOS_ADMINISTRADOR = ["admin@example.com"]
    call_command("aviso_de_prueba", stdout=StringIO())
    call_command("aviso_de_prueba", "--administrador", stdout=StringIO())
    assert set(Aviso.objects.values_list("destinatario", flat=True)) == {
        "manager",
        "administrador",
    }


def test_un_aviso_desconocido_lo_rechaza_la_base(db):
    with pytest.raises(IntegrityError), transaction.atomic():
        Aviso.objects.create(tipo="inventado", destinatario=Destinatario.MANAGER)


# Revisión de seguridad: el servidor solo llama a los servicios de notificaciones


@pytest.mark.parametrize(
    "endpoint",
    [
        "https://10.8.0.1/push",
        "https://localhost/push",
        "https://fcm.googleapis.com.example.com/x",
        "https://fcm.googleapis.com:8443/x",
        "https://usuario:clave@fcm.googleapis.com/x",
    ],
)
def test_solo_acepta_servicios_de_notificaciones(manager, endpoint):
    assert suscribir(manager, endpoint).status_code == 400
    assert not SuscripcionNotificaciones.objects.exists()


def test_acepta_los_servicios_de_los_navegadores(manager):
    for endpoint in (
        "https://updates.push.services.mozilla.com/wpush/v2/abc",
        "https://web.push.apple.com/abc",
        "https://wns2-par02p.notify.windows.com/w/?token=abc",
    ):
        assert suscribir(manager, endpoint).status_code == 204


def test_no_pisa_la_suscripcion_de_otro_usuario(manager, db):
    suscribir(manager)
    otra = Client()
    otra.force_login(nuevo_usuario("otra_manager", Rol.MANAGER))
    assert suscribir(otra).status_code == 409
    assert SuscripcionNotificaciones.objects.get().usuario.username == "manager"


def test_el_error_de_una_tarea_se_recorta(db):
    aviso = avisos.dar(
        TipoAviso.FALLA_DE_TAREA, Destinatario.ADMINISTRADOR, error="x" * 5000
    )
    assert len(aviso.error) == avisos.LARGO_DEL_ERROR


def test_la_notificacion_no_sigue_redirecciones(manager, vapid):
    suscribir(manager)
    with mock.patch("pywebpush.webpush") as enviar:
        avisos.notificar(avisos.dar(TipoAviso.PRUEBA))
    assert enviar.call_args.kwargs["requests_session"].max_redirects == 0
