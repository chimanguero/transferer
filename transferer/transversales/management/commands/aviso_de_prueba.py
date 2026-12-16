"""Da un aviso de prueba, para verificar la entrega (plan, T4)."""

from django.core.management.base import BaseCommand

from transferer.transversales import avisos
from transferer.transversales.models import Destinatario, TipoAviso


class Command(BaseCommand):
    help = "Da un aviso de prueba a la manager o, con --administrador, por correo."

    def add_arguments(self, parser):
        parser.add_argument("--administrador", action="store_true")

    def handle(self, *args, administrador=False, **opciones):
        destinatario = (
            Destinatario.ADMINISTRADOR if administrador else Destinatario.MANAGER
        )
        aviso = avisos.dar(
            TipoAviso.PRUEBA,
            destinatario,
            tarea="aviso_de_prueba" if administrador else "",
            detalle="Si lo ves, los avisos llegan.",
        )
        self.stdout.write(f"Aviso de prueba dado: {aviso.pk}")
