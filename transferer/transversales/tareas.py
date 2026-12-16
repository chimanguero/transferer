"""Tareas automáticas (CU-10.05, ADR 0015).

El contenedor de cron corre `manage.py cron`, que cada minuto ejecuta las tareas que
tocan y manda la señal de vida al control externo (ADR 0019). Las tareas del servidor
(la copia nocturna) corren en el host y registran su resultado con
`manage.py registrar_tarea`. Toda corrida queda en EjecucionTarea; una falla, o una
tarea que no corrió a su hora, da un aviso al administrador.
"""

import logging
from dataclasses import dataclass
from datetime import timedelta

import requests
from django.conf import settings
from django.utils import timezone

from . import avisos
from .models import Destinatario, EjecucionTarea, TipoAviso

registro = logging.getLogger(__name__)
Resultado = EjecucionTarea.Resultado

COPIA = "copia_nocturna"
VIGILAR = "vigilar_la_copia"
# Una copia por noche: sin una correcta en este lapso, no corrió a su hora
LAPSO_DE_LA_COPIA = timedelta(hours=26)
NO_CORRIO = "No corrió a su hora."


def _falla(tarea, error, inicio=None, fin=None):
    ejecucion = EjecucionTarea.objects.create(
        tarea=tarea,
        inicio=inicio or timezone.now(),
        fin=fin or timezone.now(),
        resultado=Resultado.FALLA,
        error=str(error)[: avisos.LARGO_DEL_ERROR],
    )
    avisos.dar(
        TipoAviso.FALLA_DE_TAREA,
        Destinatario.ADMINISTRADOR,
        tarea=tarea,
        error=ejecucion.error,
    )
    return ejecucion


def ejecutar(tarea, funcion):
    """Corre la tarea y registra el resultado. Un error no corta al cron."""
    inicio = timezone.now()
    try:
        funcion()
    except Exception as error:
        registro.exception("Falló la tarea %s", tarea)
        return _falla(tarea, f"{type(error).__name__}: {error}", inicio)
    return EjecucionTarea.objects.create(
        tarea=tarea, inicio=inicio, fin=timezone.now(), resultado=Resultado.CORRECTA
    )


def registrar(tarea, resultado, error="", inicio=None, fin=None):
    """El resultado de una tarea que corre en el servidor, fuera de Django."""
    if resultado == Resultado.FALLA:
        return _falla(tarea, error or "Sin detalle.", inicio, fin)
    return EjecucionTarea.objects.create(
        tarea=tarea,
        inicio=inicio or timezone.now(),
        fin=fin or timezone.now(),
        resultado=Resultado.CORRECTA,
    )


def vigilar_la_copia():
    """Sin una copia correcta en el lapso, avisa una vez por lapso. Sin ninguna copia
    registrada, cuenta desde que el cron empezó a vigilar: un timer que nunca se
    instaló también avisa."""
    ultima = EjecucionTarea.objects.filter(tarea=COPIA).order_by("-inicio").first()
    if ultima is None:
        ultima = EjecucionTarea.objects.filter(tarea=VIGILAR).order_by("inicio").first()
    if ultima is None:
        return
    correcta = (
        EjecucionTarea.objects.filter(tarea=COPIA, resultado=Resultado.CORRECTA)
        .order_by("-inicio")
        .values_list("inicio", flat=True)
        .first()
    )
    desde = correcta or ultima.inicio
    if timezone.now() - desde < LAPSO_DE_LA_COPIA:
        return
    # Ya avisó en este lapso: la falla registrada después de la última correcta
    ya_avisada = EjecucionTarea.objects.filter(
        tarea=COPIA,
        resultado=Resultado.FALLA,
        error=NO_CORRIO,
        inicio__gte=timezone.now() - LAPSO_DE_LA_COPIA,
    ).exists()
    if not ya_avisada:
        _falla(COPIA, NO_CORRIO)


@dataclass
class Programada:
    nombre: str
    funcion: object
    cada: timedelta


# Las tareas del cron. La vigilancia de los servicios (CU-06.04) y la reducción de los
# recorridos (CU-06.05) se suman con sus casos.
PROGRAMADAS = [
    Programada(VIGILAR, vigilar_la_copia, timedelta(hours=1)),
]


def correr_programadas(ahora=None):
    """Las tareas que no corrieron en su intervalo."""
    ahora = ahora or timezone.now()
    corridas = []
    for programada in PROGRAMADAS:
        ultima = (
            EjecucionTarea.objects.filter(tarea=programada.nombre)
            .values_list("inicio", flat=True)
            .first()
        )
        if ultima is None or ahora - ultima >= programada.cada:
            corridas.append(ejecutar(programada.nombre, programada.funcion))
    return corridas


def latido():
    """La señal de vida al control externo (ADR 0019). Sin dirección, no hace nada."""
    url = settings.LATIDO_URL
    if not url:
        return False
    if not url.startswith("https://"):
        # La dirección lleva un token: nunca en claro
        registro.warning("La señal de vida necesita una dirección https")
        return False
    try:
        requests.get(url, timeout=10, allow_redirects=False)
    except requests.RequestException:
        # Si no llega, el control externo avisa: no hace falta otro aviso
        registro.warning("No salió la señal de vida")
        return False
    return True
