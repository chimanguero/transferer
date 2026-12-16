"""El registro de cambios (RF10.3, CU-10.03): qué se registra y cómo se ve cada dato.

Las señales de Django quedan solo para esto (ADR 0003). Cada cambio se guarda con
save() o delete(), objeto por objeto, para que el registro lo vea.
"""

from contextvars import ContextVar
from datetime import date, datetime, time
from decimal import Decimal

from django.apps import apps
from django.db.models.signals import post_delete, post_save, pre_save
from django.utils import timezone

from .models import Accion, RegistroCambio

# Quién hace el cambio: lo fija el middleware; vacío, el sistema
usuario_actual = ContextVar("usuario_actual", default=None)

OCULTO = "Sin mostrar"
CAMBIO_OCULTO = "Sin mostrar (cambió)"

# Modelo: (datos que no figuran, secretos que figuran sin valor, R23)
REGISTRADOS = {
    "reservas.reserva": ((), ()),
    "reservas.partereserva": ((), ()),
    "reservas.reservarecurrente": ((), ()),
    # Datos personales: el registro es de solo agregado y no se podrían borrar si el
    # titular lo pide (Ley 25.326). Figura que cambiaron y quién, sin el valor.
    "reservas.pasajero": (("orden",), ("documento", "telefono")),
    "reservas.pasajeroenparte": ((), ()),
    # La marca de revisión y el día se derivan; las paradas se ven en las versiones
    "despacho.servicio": (("en_revision_desde", "dia"), ()),
    "despacho.reservaenservicio": (("parada_subida", "parada_bajada"), ()),
    "despacho.version": (("hoja_de_ruta",), ()),
    "catalogos.cliente": ((), ()),
    "catalogos.contacto": ((), ("telefono",)),
    # Puede ser un chofer independiente: una persona
    "catalogos.proveedor": ((), ("telefono", "email")),
    "catalogos.lugar": ((), ()),
    "catalogos.vehiculo": ((), ()),
    "catalogos.periodonodisponible": ((), ()),
    "cuentas.usuario": (("last_login",), ("password",)),
    "cuentas.chofer": ((), ("pin",)),
    "configuracion.elementolista": ((), ()),
    "configuracion.parametro": ((), ()),
    "mfa.authenticator": (("last_used_at",), ("data",)),
}


def etiqueta(modelo):
    return f"{modelo._meta.app_label}.{modelo._meta.model_name}"


def _valor(valor):
    if valor is None or valor == "":
        return None
    if isinstance(valor, bool):
        return "Sí" if valor else "No"
    if isinstance(valor, datetime):
        # En la hora de la operación (R5)
        return timezone.localtime(valor).strftime("%d/%m/%Y %H:%M")
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    if isinstance(valor, time):
        return valor.strftime("%H:%M")
    if isinstance(valor, Decimal):
        return format(valor.normalize(), "f")
    return str(valor)


def foto(objeto):
    """Los datos como se muestran, más el nombre del registro y las claves de sus
    relaciones. Los secretos van crudos acá; `guardar` los oculta."""
    excluidos, secretos = REGISTRADOS[etiqueta(type(objeto))]
    datos, ids, crudos = {}, {}, {}
    for campo in objeto._meta.concrete_fields:
        if campo.primary_key or campo.name in excluidos:
            continue
        if campo.name in secretos:
            crudos[campo.name] = getattr(objeto, campo.attname)
            continue
        if campo.is_relation:
            clave = getattr(objeto, campo.attname)
            ids[campo.name] = None if clave is None else str(clave)
            datos[campo.name] = (
                None if clave is None else str(getattr(objeto, campo.name))
            )
        elif campo.choices:
            datos[campo.name] = _valor(getattr(objeto, f"get_{campo.name}_display")())
        else:
            datos[campo.name] = _valor(getattr(objeto, campo.attname))
    return {"datos": datos, "ids": ids, "crudos": crudos, "nombre": str(objeto)}


def _con_secretos(foto_, otra=None):
    datos = dict(foto_["datos"])
    for nombre, valor in foto_["crudos"].items():
        cambio = otra is not None and otra["crudos"].get(nombre) != valor
        datos[nombre] = CAMBIO_OCULTO if cambio else (OCULTO if valor else None)
    return datos


def _guardar(objeto, accion, antes=None, despues=None):
    def json(foto_, datos):
        return {**datos, "_nombre": foto_["nombre"], "_ids": foto_["ids"]}

    usuario = usuario_actual.get()
    RegistroCambio.objects.create(
        usuario=usuario if usuario is not None and usuario.pk else None,
        entidad=etiqueta(type(objeto)),
        entidad_id=str(objeto.pk),
        accion=accion,
        antes=json(antes, _con_secretos(antes)) if antes else None,
        despues=json(despues, _con_secretos(despues, antes)) if despues else None,
    )


def _antes(sender, instance, raw=False, **kwargs):
    if raw or instance._state.adding:
        instance._registro_antes = None
        return
    guardado = sender._base_manager.filter(pk=instance.pk).first()
    instance._registro_antes = foto(guardado) if guardado else None


def _despues(sender, instance, created, raw=False, **kwargs):
    if raw:
        return
    antes = getattr(instance, "_registro_antes", None)
    despues = foto(instance)
    if created or antes is None:
        _guardar(instance, Accion.ALTA, despues=despues)
    elif (antes["datos"], antes["crudos"]) != (despues["datos"], despues["crudos"]):
        # Solo si cambió algo que figura: un guardado igual no se registra
        _guardar(instance, Accion.CAMBIO, antes=antes, despues=despues)
    instance._registro_antes = None


def _borrado(sender, instance, **kwargs):
    _guardar(instance, Accion.BORRADO, antes=foto(instance))


def conectar():
    for nombre in REGISTRADOS:
        try:
            modelo = apps.get_model(nombre)
        except LookupError:
            continue
        uid = f"registro-{nombre}"
        pre_save.connect(_antes, sender=modelo, dispatch_uid=f"{uid}-antes")
        post_save.connect(_despues, sender=modelo, dispatch_uid=f"{uid}-despues")
        post_delete.connect(_borrado, sender=modelo, dispatch_uid=f"{uid}-borrado")
