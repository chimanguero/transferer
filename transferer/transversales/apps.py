from django.apps import AppConfig


class TransversalesConfig(AppConfig):
    name = "transferer.transversales"
    verbose_name = "Avisos, registro de cambios y tareas"

    def ready(self):
        from django.contrib.auth.signals import user_logged_out

        from .registro import conectar

        conectar()
        user_logged_out.connect(cortar_notificaciones, dispatch_uid="cortar-avisos")


def cortar_notificaciones(sender, request, user, **kwargs):
    """Cerrar la sesión corta sus notificaciones (ADR 0011)."""
    from .models import SuscripcionNotificaciones

    clave = getattr(getattr(request, "session", None), "session_key", None)
    if clave:
        SuscripcionNotificaciones.objects.filter(sesion=clave).delete()
