"""El proceso del contenedor de cron (ADR 0015): cada minuto, las tareas que tocan y,
cada LATIDO_MINUTOS, la señal de vida. Si el proceso se detiene, falta la señal y el
control externo avisa (ADR 0019)."""

import time

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import close_old_connections

from transferer.transversales import tareas


class Command(BaseCommand):
    help = "Corre las tareas automáticas cada minuto (CU-10.05)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--una-vez", action="store_true", help="Una sola vuelta, para probar."
        )

    def handle(self, *args, una_vez=False, **opciones):
        vuelta = 0
        while True:
            try:
                tareas.correr_programadas()
                if vuelta % max(settings.LATIDO_MINUTOS, 1) == 0:
                    tareas.latido()
            except Exception:
                # Un error de la base no corta el proceso: sigue en la próxima vuelta
                tareas.registro.exception("Falló una vuelta del cron")
            if una_vez:
                return
            # Una conexión caída no arrastra a la vuelta siguiente
            close_old_connections()
            vuelta += 1
            time.sleep(60 - time.time() % 60)
