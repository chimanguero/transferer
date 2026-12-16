"""Pruebas de CU-10.05, tareas automáticas (entrega 1b). Datos inventados."""

from datetime import timedelta
from io import StringIO
from unittest import mock

import pytest
import requests
from django.core import mail
from django.core.management import CommandError, call_command
from django.utils import timezone

from transferer.transversales import tareas
from transferer.transversales.models import (
    Aviso,
    Destinatario,
    EjecucionTarea,
    TipoAviso,
)

pytestmark = pytest.mark.django_db

Resultado = EjecucionTarea.Resultado


@pytest.fixture(autouse=True)
def correo(settings):
    settings.AVISOS_ADMINISTRADOR = ["admin@example.com"]
    settings.MAILERS = {
        "default": {"BACKEND": "django.core.mail.backends.locmem.EmailBackend"}
    }


def avisos_de_falla():
    return Aviso.objects.filter(
        tipo=TipoAviso.FALLA_DE_TAREA, destinatario=Destinatario.ADMINISTRADOR
    )


def test_una_tarea_correcta_queda_registrada():
    ejecucion = tareas.ejecutar("prueba", lambda: None)
    assert ejecucion.resultado == Resultado.CORRECTA
    assert ejecucion.fin >= ejecucion.inicio
    assert not avisos_de_falla().exists()


def test_una_tarea_que_falla_da_el_aviso_al_administrador(
    django_capture_on_commit_callbacks,
):
    def rota():
        raise RuntimeError("disco lleno")

    with django_capture_on_commit_callbacks(execute=True):
        ejecucion = tareas.ejecutar("prueba", rota)
    assert ejecucion.resultado == Resultado.FALLA
    assert "disco lleno" in ejecucion.error
    aviso = avisos_de_falla().get()
    assert aviso.tarea == "prueba"
    assert "disco lleno" in aviso.error
    assert mail.outbox[0].to == ["admin@example.com"]


def test_las_programadas_corren_una_vez_por_intervalo():
    assert len(tareas.correr_programadas()) == 1
    assert tareas.correr_programadas() == []
    mas_tarde = timezone.now() + timedelta(hours=1, minutes=1)
    assert len(tareas.correr_programadas(mas_tarde)) == 1


# La copia nocturna corre en el servidor y registra su resultado


def test_registrar_una_copia_correcta():
    salida = StringIO()
    call_command(
        "registrar_tarea",
        "copia_nocturna",
        "correcta",
        "--inicio",
        "2026-12-16T02:30:00-03:00",
        stdout=salida,
    )
    ejecucion = EjecucionTarea.objects.get(tarea="copia_nocturna")
    assert ejecucion.resultado == Resultado.CORRECTA
    assert ejecucion.inicio.isoformat().startswith("2026-12-16T05:30")
    assert not avisos_de_falla().exists()


def test_registrar_una_copia_que_falla_avisa():
    call_command(
        "registrar_tarea", "copia_nocturna", "falla", "--error", "Sin acceso al Drive"
    )
    assert avisos_de_falla().get().error == "Sin acceso al Drive"


def test_la_fecha_sin_zona_no_se_acepta():
    with pytest.raises(CommandError):
        call_command(
            "registrar_tarea", "copia_nocturna", "correcta", "--inicio", "2026-12-16"
        )


def copia(hace, resultado=Resultado.CORRECTA):
    momento = timezone.now() - hace
    return EjecucionTarea.objects.create(
        tarea=tareas.COPIA, inicio=momento, fin=momento, resultado=resultado
    )


def test_sin_copias_registradas_no_avisa_al_empezar():
    tareas.vigilar_la_copia()
    assert not avisos_de_falla().exists()


def test_un_timer_que_nunca_corrio_avisa():
    """Sin ninguna copia, cuenta desde que el cron empezó a vigilar."""
    hace = timezone.now() - timedelta(hours=27)
    EjecucionTarea.objects.create(
        tarea=tareas.VIGILAR, inicio=hace, fin=hace, resultado=Resultado.CORRECTA
    )
    tareas.vigilar_la_copia()
    assert avisos_de_falla().get().error == tareas.NO_CORRIO


def test_una_copia_reciente_no_avisa():
    copia(timedelta(hours=20))
    tareas.vigilar_la_copia()
    assert not avisos_de_falla().exists()


def test_la_copia_que_no_corrio_a_su_hora_avisa_una_vez():
    copia(timedelta(hours=27))
    tareas.vigilar_la_copia()
    tareas.vigilar_la_copia()
    aviso = avisos_de_falla().get()
    assert aviso.tarea == tareas.COPIA
    assert aviso.error == tareas.NO_CORRIO


def test_sin_ninguna_copia_correcta_tambien_avisa():
    copia(timedelta(hours=30), Resultado.FALLA)
    tareas.vigilar_la_copia()
    assert avisos_de_falla().filter(error=tareas.NO_CORRIO).count() == 1


# Señal de vida (ADR 0019)


def test_sin_direccion_no_hay_latido(settings):
    settings.LATIDO_URL = ""
    assert tareas.latido() is False


def test_el_latido_llama_al_control_externo(settings):
    settings.LATIDO_URL = "https://latidos.example.com/ping/prueba"
    with mock.patch.object(tareas.requests, "get") as get:
        assert tareas.latido() is True
    get.assert_called_once_with(settings.LATIDO_URL, timeout=10, allow_redirects=False)


def test_el_latido_no_sale_en_claro(settings):
    settings.LATIDO_URL = "http://latidos.example.com/ping/prueba"
    with mock.patch.object(tareas.requests, "get") as get:
        assert tareas.latido() is False
    get.assert_not_called()


def test_un_latido_que_no_sale_no_corta_el_cron(settings):
    settings.LATIDO_URL = "https://latidos.example.com/ping/prueba"
    with mock.patch.object(
        tareas.requests, "get", side_effect=requests.ConnectionError
    ):
        assert tareas.latido() is False


def test_una_vuelta_del_cron(settings):
    settings.LATIDO_URL = "https://latidos.example.com/ping/prueba"
    with mock.patch.object(tareas.requests, "get") as get:
        call_command("cron", "--una-vez")
    assert EjecucionTarea.objects.filter(tarea="vigilar_la_copia").exists()
    get.assert_called_once()
