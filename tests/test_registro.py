"""Pruebas de CU-10.03, el registro de cambios (RF10.3, RF10.4). Decisión 452.

Datos inventados.
"""

from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.db import DatabaseError, transaction
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from tests import test_despacho
from tests.conftest import nuevo_usuario
from tests.test_despacho import armado, asignar, parte, reserva
from tests.test_publicacion import listo, publicar_dia
from tests.test_reservas import catalogo as _catalogo
from tests.test_reservas import crear
from transferer.catalogos.models import Contacto, Proveedor
from transferer.cuentas.models import Chofer, Rol
from transferer.reservas.models import Pasajero
from transferer.transversales.models import RegistroCambio
from transferer.transversales.registro import usuario_actual

pytestmark = pytest.mark.django_db

datos = test_despacho.datos
flota = test_despacho.flota
catalogo = _catalogo


def de(entidad):
    return RegistroCambio.objects.filter(entidad=entidad).order_by("momento")


def registro(cliente, **filtros):
    return cliente.get(reverse("transversales:registro"), filtros)


# Qué registra y cómo


def test_un_alta_guarda_quien_cuando_y_los_valores_iniciales(manager, catalogo):
    antes = timezone.now()
    r = crear(manager, catalogo)
    (alta,) = de("reservas.reserva")
    assert alta.accion == "alta"
    assert alta.usuario.username == "manager"
    assert alta.momento >= antes
    assert alta.entidad_id == str(r.pk)
    assert alta.antes is None
    assert alta.despues["nombre_referencia"] == "Familia Ríos"
    assert alta.despues["cliente"] == "Agencia Faro Austral"
    assert alta.despues["tipo_traslado"] == "Transfer-in"
    # La parte, con la hora de la operación (R5)
    (parte_,) = de("reservas.partereserva")
    assert parte_.despues["fecha_hora"].endswith("10:30")


def test_un_cambio_guarda_el_valor_anterior_y_el_nuevo(manager, catalogo):
    r = crear(manager, catalogo)
    from tests.test_reservas import datos_transfer_in

    manager.post(
        reverse("reservas:editar", args=[r.pk]),
        datos_transfer_in(catalogo, nombre_referencia="Familia Ríos Paz"),
    )
    cambio = de("reservas.reserva").last()
    assert cambio.accion == "cambio"
    assert cambio.antes["nombre_referencia"] == "Familia Ríos"
    assert cambio.despues["nombre_referencia"] == "Familia Ríos Paz"
    respuesta = registro(manager, entidad="reservas.reserva", id=r.pk)
    (primero, *_) = respuesta.context["cambios"]
    assert primero.filas == [
        ("Nombre de referencia", "Familia Ríos", "Familia Ríos Paz")
    ]


def test_guardar_sin_cambios_no_registra(manager, catalogo):
    r = crear(manager, catalogo)
    total = RegistroCambio.objects.count()
    r.save()
    assert RegistroCambio.objects.count() == total


def test_una_desactivacion_y_un_borrado_muestran_los_valores(manager):
    proveedor = Proveedor.objects.create(nombre="Remises del Canal")
    manager.post(reverse("catalogos:proveedor_desactivar", args=[proveedor.pk]))
    cambio = de("catalogos.proveedor").last()
    assert (cambio.antes["activo"], cambio.despues["activo"]) == ("Sí", "No")
    manager.post(reverse("catalogos:proveedor_borrar", args=[proveedor.pk]))
    borrado = de("catalogos.proveedor").last()
    assert borrado.accion == "borrado"
    assert borrado.despues is None
    assert borrado.antes["nombre"] == "Remises del Canal"


def test_lo_que_hace_el_sistema_va_sin_usuario(db):
    usuario_actual.set(None)
    Proveedor.objects.create(nombre="Remises del Canal")
    assert de("catalogos.proveedor").get().usuario is None


def test_servicios_y_reservas_en_servicio(manager, datos, flota):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    asignar(manager, servicio, flota["marta"], flota["combi"])
    cambio = de("despacho.servicio").last()
    assert cambio.despues["chofer"] == "Marta Ibáñez"
    assert cambio.antes["chofer"] is None
    assert de("despacho.reservaenservicio").first().despues["cantidad_pasajeros"] == "4"


def test_la_marca_de_revision_no_figura(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    total = de("despacho.servicio").count()
    flota["combi"].capacidad = 3
    flota["combi"].save()
    manager.get(reverse("despacho:dia") + f"?dia={servicio.dia.isoformat()}")
    servicio.refresh_from_db()
    assert servicio.en_revision_desde is not None
    assert de("despacho.servicio").count() == total


def test_las_publicaciones_figuran_sin_la_hoja_de_ruta(manager, datos, flota):
    listo(manager, datos, flota)
    publicar_dia(manager)
    (alta,) = de("despacho.version")
    assert alta.despues["numero"] == "1"
    assert alta.despues["publicada_por"]
    assert "hoja_de_ruta" not in alta.despues


# Secretos (R23)


def test_la_contrasena_figura_sin_valor(manager):
    usuario = nuevo_usuario("pedro", Rol.MANAGER)
    usuario.set_password("otra-clave-larga-123")
    usuario.save()
    cambio = de("cuentas.usuario").last()
    assert cambio.antes["password"] == "Sin mostrar"
    assert cambio.despues["password"] == "Sin mostrar (cambió)"
    assert "pbkdf2" not in str(cambio.antes) + str(cambio.despues)
    assert "otra-clave" not in str(cambio.despues)


def test_el_pin_figura_sin_valor(db, flota):
    chofer = Chofer.objects.get(pk=flota["marta"].pk)
    chofer.pin = "hash-de-prueba"
    chofer.save()
    cambio = de("cuentas.chofer").last()
    assert cambio.despues["pin"] == "Sin mostrar (cambió)"
    assert "hash-de-prueba" not in str(cambio.despues)


def test_el_ingreso_no_registra_un_cambio_del_usuario(db):
    usuario = nuevo_usuario("pedro", Rol.MANAGER)
    total = de("cuentas.usuario").count()
    usuario.last_login = timezone.now()
    usuario.save()
    assert de("cuentas.usuario").count() == total


# Sin cambios: solo agregado (ADR 0014)


def test_la_base_no_deja_modificar_ni_borrar_el_registro(db):
    Proveedor.objects.create(nombre="Remises del Canal")
    cambio = RegistroCambio.objects.get()
    with pytest.raises(DatabaseError), transaction.atomic():
        RegistroCambio.objects.filter(pk=cambio.pk).update(entidad="otra")
    with pytest.raises(DatabaseError), transaction.atomic():
        RegistroCambio.objects.filter(pk=cambio.pk).delete()


# Consulta


def test_filtra_por_tipo_por_quien_y_por_periodo(manager, catalogo):
    crear(manager, catalogo)
    usuario_actual.set(None)
    Proveedor.objects.create(nombre="Remises del Canal")
    solo_reservas = registro(manager, entidad="reservas.reserva").context["cambios"]
    assert {c.entidad for c in solo_reservas} == {"reservas.reserva"}
    gerente = RegistroCambio.objects.filter(usuario__isnull=False).first().usuario
    del_gerente = registro(manager, usuario=gerente.pk).context["cambios"]
    assert all(c.usuario == gerente for c in del_gerente)
    hoy = timezone.localdate()
    assert registro(manager, desde=hoy, hasta=hoy).context["cambios"]
    maniana = hoy + timedelta(days=1)
    assert not registro(manager, desde=maniana).context["cambios"]


def test_el_historial_de_una_reserva_incluye_sus_partes(manager, catalogo):
    r = crear(manager, catalogo)
    otra = crear(manager, catalogo, nombre_referencia="Pareja Gómez")
    cambios = registro(manager, entidad="reservas.reserva", id=r.pk).context["cambios"]
    assert {c.entidad for c in cambios} == {"reservas.reserva", "reservas.partereserva"}
    assert str(otra.pk) not in {c.entidad_id for c in cambios}
    detalle = manager.get(reverse("reservas:detalle", args=[r.pk])).content.decode()
    assert f"entidad=reservas.reserva&amp;id={r.pk}" in detalle


def test_el_historial_de_un_servicio_incluye_sus_reservas(manager, datos):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    cambios = registro(manager, entidad="despacho.servicio", id=servicio.pk)
    entidades = {c.entidad for c in cambios.context["cambios"]}
    assert entidades == {"despacho.servicio", "despacho.reservaenservicio"}
    assert "Historial de" in cambios.content.decode()


def test_direccion_consulta(manager, catalogo):
    crear(manager, catalogo)
    direccion = Client()
    direccion.force_login(nuevo_usuario("direccion", Rol.DIRECCION))
    respuesta = registro(direccion)
    assert respuesta.status_code == 200
    assert respuesta.context["cambios"]


def test_sin_ingresar_no_se_ve(client, db):
    respuesta = client.get(reverse("transversales:registro"))
    assert respuesta.status_code == 302


# Ajustes de la revisión de seguridad


def test_direccion_no_ve_los_cambios_de_usuarios_ni_del_segundo_paso(manager):
    nuevo_usuario("pedro", Rol.MANAGER)
    direccion = Client()
    direccion.force_login(nuevo_usuario("direccion", Rol.DIRECCION))
    cambios = registro(direccion, entidad="cuentas.usuario").context["cambios"]
    assert list(cambios) == []
    entidades = {e for e, _ in registro(direccion).context["entidades"]}
    assert "cuentas.usuario" not in entidades
    assert "mfa.authenticator" not in entidades
    # La manager ve los usuarios, no el segundo paso
    assert registro(manager, entidad="cuentas.usuario").context["cambios"]
    entidades = {e for e, _ in registro(manager).context["entidades"]}
    assert "mfa.authenticator" not in entidades


def test_filtros_invalidos_no_rompen(manager, catalogo):
    crear(manager, catalogo)
    assert registro(manager, usuario="abc").status_code == 200
    assert registro(manager, desde="2026-02-30", hasta="x").status_code == 200
    assert registro(manager, entidad="nada", id="abc").status_code == 200


# Ajustes del contraste


def test_el_historial_de_un_catalogo_no_trae_otras_tablas(manager, datos, catalogo):
    crear(manager, catalogo)
    cliente = catalogo["cliente"]
    cambios = registro(manager, entidad="catalogos.cliente", id=cliente.pk)
    entidades = {c.entidad for c in cambios.context["cambios"]}
    assert entidades <= {"catalogos.cliente", "catalogos.contacto"}
    assert "catalogos.contacto" in entidades
    detalle = manager.get(reverse("catalogos:cliente_detalle", args=[cliente.pk]))
    assert f"entidad=catalogos.cliente&amp;id={cliente.pk}" in detalle.content.decode()


def test_el_chofer_no_lo_ve(db, client, flota):
    # El chofer no entra a la web (CU-01.01) ni ve el registro (R13)
    client.force_login(flota["marta"].usuario)
    respuesta = client.get(reverse("transversales:registro"))
    assert respuesta.status_code in (302, 403)
    assert "cambios" not in (respuesta.context or {})


def test_el_segundo_paso_figura_sin_valor(db):
    from allauth.mfa.models import Authenticator

    usuario = nuevo_usuario("pedro", Rol.MANAGER, con_llave=False)
    llave = Authenticator.objects.create(
        user=usuario,
        type=Authenticator.Type.WEBAUTHN,
        data={"name": "Llave de prueba", "secreto": "no-ver"},
    )
    alta = de("mfa.authenticator").get(entidad_id=str(llave.pk))
    assert alta.despues["data"] == "Sin mostrar"
    assert "no-ver" not in str(alta.despues)


def test_el_alta_de_un_usuario_figura_sin_la_contrasena(db):
    nuevo_usuario("pedro", Rol.MANAGER)
    alta = de("cuentas.usuario").filter(accion="alta").last()
    assert alta.despues["username"] == "pedro"
    assert alta.despues["password"] in ("Sin mostrar", None)


def test_el_momento_se_ve_en_la_hora_de_la_operacion(manager, catalogo):
    crear(manager, catalogo)
    respuesta = registro(manager)
    cambio = respuesta.context["cambios"][0]
    esperado = timezone.localtime(cambio.momento).strftime("%d/%m/%Y %H:%M")
    assert esperado in respuesta.content.decode()


# Datos personales: figura que cambiaron y quién, sin el valor (Ley 25.326)


def test_los_datos_personales_figuran_sin_valor(manager, catalogo):
    r = crear(manager, catalogo)
    token = usuario_actual.set(get_user_model().objects.get(username="manager"))
    try:
        pasajero = Pasajero.objects.create(
            reserva=r, nombre="Ana", documento="00000001", telefono="0000 15 100001"
        )
        pasajero.telefono = "0000 15 100009"
        pasajero.save()
        contacto = Contacto.objects.create(
            nombre="Guía Paula", telefono="0000 15 999999", cliente=r.cliente
        )
        contacto.telefono = "0000 15 999990"
        contacto.save()
        Proveedor.objects.create(
            nombre="Remises del Sur", telefono="0000 15 888888", email="x@example.com"
        )
    finally:
        usuario_actual.reset(token)
    alta, cambio = de("reservas.pasajero")
    assert alta.despues["documento"] == "Sin mostrar"
    assert alta.despues["nombre"] == "Ana"
    assert cambio.usuario.username == "manager"
    assert cambio.antes["telefono"] == "Sin mostrar"
    assert cambio.despues["telefono"] == "Sin mostrar (cambió)"
    assert cambio.despues["documento"] == "Sin mostrar"
    assert de("catalogos.contacto").last().despues["telefono"] == (
        "Sin mostrar (cambió)"
    )
    (prov,) = de("catalogos.proveedor")
    assert prov.despues["email"] == "Sin mostrar"
    guardado = " ".join(str((c.antes, c.despues)) for c in RegistroCambio.objects.all())
    for valor in (
        "00000001",
        "0000 15 100001",
        "0000 15 100009",
        "0000 15 999999",
        "0000 15 999990",
        "0000 15 888888",
        "x@example.com",
    ):
        assert valor not in guardado
