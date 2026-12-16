"""Registra el resultado de una tarea que corre en el servidor, como la copia nocturna
(CU-10.05). Una falla da el aviso al administrador."""

from django.core.management.base import BaseCommand, CommandError
from django.utils.dateparse import parse_datetime

from transferer.transversales import tareas
from transferer.transversales.models import EjecucionTarea


def _momento(valor):
    if not valor:
        return None
    momento = parse_datetime(valor)
    if momento is None or momento.tzinfo is None:
        raise CommandError(f"Fecha y hora con zona, ISO 8601: {valor}")
    return momento


class Command(BaseCommand):
    help = "Registra el resultado de una tarea del servidor (CU-10.05)."

    def add_arguments(self, parser):
        parser.add_argument("tarea")
        parser.add_argument("resultado", choices=EjecucionTarea.Resultado.values)
        parser.add_argument("--error", default="")
        parser.add_argument(
            "--inicio", help="ISO 8601 con zona, por ejemplo de date -Is"
        )
        parser.add_argument("--fin")

    def handle(self, tarea, resultado, error, inicio, fin, **opciones):
        ejecucion = tareas.registrar(
            tarea, resultado, error, _momento(inicio), _momento(fin)
        )
        self.stdout.write(f"Registrada: {ejecucion}")
