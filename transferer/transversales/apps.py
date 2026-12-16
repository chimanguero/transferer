from django.apps import AppConfig


class TransversalesConfig(AppConfig):
    name = "transferer.transversales"
    verbose_name = "Avisos, registro de cambios y tareas"

    def ready(self):
        from .registro import conectar

        conectar()
