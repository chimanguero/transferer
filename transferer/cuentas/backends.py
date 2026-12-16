"""Permisos por rol, fijos (RF1.8, CU-01.06, ADR 0021)."""

from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import Permission

from .models import Rol
from .red import desde_red_privada

CATALOGOS = [
    "cliente",
    "contacto",
    "proveedor",
    "lugar",
    "vehiculo",
    "periodonodisponible",
]


def _permisos(app, modelos, acciones):
    return {f"{app}.{accion}_{modelo}" for modelo in modelos for accion in acciones}


CONSULTA = _permisos("catalogos", CATALOGOS, ["view"]) | {
    "cuentas.view_chofer",
    "reservas.view_reserva",
    "despacho.view_servicio",
    "transversales.view_registrocambio",
    "transversales.view_aviso",
}

PERMISOS = {
    Rol.DIRECCION: CONSULTA,
    Rol.MANAGER: CONSULTA
    | _permisos("catalogos", CATALOGOS, ["add", "change", "delete"])
    | {
        "cuentas.add_chofer",
        "cuentas.change_chofer",
        "cuentas.view_usuario",
        "cuentas.restablecer_contrasena",
        "reservas.add_reserva",
        "reservas.change_reserva",
        "despacho.add_servicio",
        "despacho.change_servicio",
        "despacho.add_version",
        # Las notificaciones de los avisos, solo la manager (CU-10.01)
        "transversales.add_suscripcionnotificaciones",
    },
    Rol.CHOFER: set(),
}


class RolBackend(ModelBackend):
    """Autentica con usuario y contraseña. Los permisos salen solo del rol."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        usuario = super().authenticate(request, username, password, **kwargs)
        # Desde afuera de la red privada, el administrador recibe el mismo error que
        # una contraseña incorrecta: no confirma ni la contraseña ni el rol (R25, R26).
        if (
            usuario is not None
            and usuario.rol == Rol.ADMINISTRADOR
            and (request is None or not desde_red_privada(request))
        ):
            return None
        return usuario

    def user_can_authenticate(self, user):
        # Los choferes no ingresan a la web (CU-01.01)
        return super().user_can_authenticate(user) and user.rol != Rol.CHOFER

    def get_user_permissions(self, user_obj, obj=None):
        return set()

    def get_group_permissions(self, user_obj, obj=None):
        return set()

    def get_all_permissions(self, user_obj, obj=None):
        if not user_obj.is_active or user_obj.is_anonymous or obj is not None:
            return set()
        if user_obj.rol == Rol.ADMINISTRADOR:
            # Todos los permisos, incluidos los de la manager
            if not hasattr(user_obj, "_permisos_admin"):
                user_obj._permisos_admin = {
                    f"{app}.{codigo}"
                    for app, codigo in Permission.objects.values_list(
                        "content_type__app_label", "codename"
                    )
                }
            return user_obj._permisos_admin
        return PERMISOS.get(user_obj.rol, set())
