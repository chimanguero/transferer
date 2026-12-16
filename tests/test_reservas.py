"""Pruebas de CU-03, reservas: camino principal de la entrega 1a. Datos inventados."""

from datetime import datetime, time, timedelta
from decimal import Decimal

import pytest
from django.contrib.gis.geos import Point
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.db.models.signals import post_save
from django.urls import reverse
from django.utils import timezone

from transferer.catalogos.models import Cliente, Contacto, Lugar
from transferer.configuracion.models import ElementoLista
from transferer.reservas.models import ParteReserva, Reserva

pytestmark = pytest.mark.django_db

MANIANA = (timezone.localdate() + timedelta(days=1)).isoformat()


def nuevo_lugar(nombre, tipo="Hotel", pais="AR"):
    return Lugar.objects.create(
        nombre=nombre,
        tipo=ElementoLista.objects.get(
            lista=ElementoLista.Lista.TIPO_LUGAR, nombre=tipo
        ),
        pais=pais,
        ubicacion=Point(-68.30, -54.80, srid=4326),
    )


@pytest.fixture
def catalogo(db):
    cliente = Cliente.objects.create(nombre="Agencia Faro Austral", tipo="agencia")
    return {
        "cliente": cliente,
        "otro_cliente": Cliente.objects.create(
            nombre="Viajes Canal Sur", tipo="agencia"
        ),
        "aeropuerto": nuevo_lugar("Aeropuerto de prueba", "Aeropuerto"),
        "hotel": nuevo_lugar("Hotel Bahía Lenga"),
        "muelle": nuevo_lugar("Muelle de prueba", "Muelle"),
        "chile": nuevo_lugar("Terminal de prueba", "Ciudad", "CL"),
        "contacto": Contacto.objects.create(
            nombre="Lucía Paz", telefono="0000 15 400100", cliente=cliente
        ),
    }


def datos_transfer_in(catalogo, **cambios):
    datos = {
        "cliente": catalogo["cliente"].pk,
        "tipo_traslado": "transfer_in",
        "modalidad": "individual",
        "sentido": "ida",
        "nombre_referencia": "Familia Ríos",
        "origen": catalogo["aeropuerto"].pk,
        "destino": catalogo["hotel"].pk,
        "cantidad_pasajeros": 4,
        "ida_fecha_hora": f"{MANIANA}T10:30",
        "ida_vuelo": "AR 1234",
        "ida_hora_vuelo": "10:05",
        "quien_cobra": "chofer",
        "moneda": "ARS",
        "monto": "85000",
        "contacto": catalogo["contacto"].pk,
        "observaciones": "",
    }
    datos.update(cambios)
    return {k: v for k, v in datos.items() if v is not None}


def crear(manager, catalogo, **cambios):
    respuesta = manager.post(
        reverse("reservas:nueva"), datos_transfer_in(catalogo, **cambios)
    )
    assert respuesta.status_code == 302, respuesta.context["form"].errors
    return Reserva.objects.get(pk=respuesta.url.split("/")[-2])


def errores(respuesta):
    return respuesta.context["form"].errors


def reserva_directa(catalogo, nombre="Grupo Norte", cuando=None, **datos):
    reserva = Reserva.objects.create(
        cliente=datos.pop("cliente", catalogo["cliente"]),
        nombre_referencia=nombre,
        tipo_traslado=datos.pop("tipo_traslado", "centro_turistico"),
        modalidad="grupal",
        sentido="ida",
        origen=datos.pop("origen", catalogo["hotel"]),
        destino=datos.pop("destino", catalogo["muelle"]),
        cantidad_pasajeros=10,
        quien_cobra="oficina",
        monto=Decimal("100"),
        **datos,
    )
    ParteReserva.objects.create(
        reserva=reserva,
        parte="ida",
        fecha_hora=cuando or timezone.now() + timedelta(days=1),
    )
    return reserva


# CU-03.01. Crear una reserva


def test_crea_una_reserva_con_su_parte(manager, catalogo):
    reserva = crear(manager, catalogo)
    assert reserva.nombre_referencia == "Familia Ríos"
    assert reserva.monto == Decimal("85000")
    (ida,) = reserva.partes.all()
    assert ida.parte == "ida"
    assert ida.vuelo == "AR 1234" and ida.hora_vuelo == time(10, 5)
    # En la hora de la operación (R5)
    assert timezone.localtime(ida.fecha_hora).strftime("%H:%M") == "10:30"
    assert not reserva.cancelada


def test_ida_y_vuelta_es_una_sola_reserva_con_dos_partes(manager, catalogo):
    reserva = crear(
        manager,
        catalogo,
        sentido="ida_y_vuelta",
        vuelta_fecha_hora=f"{MANIANA}T18:00",
        vuelta_vuelo="AR 1235",
        vuelta_hora_vuelo="19:40",
    )
    assert [p.parte for p in reserva.partes.all()] == ["ida", "vuelta"]
    assert Reserva.objects.count() == 1


def test_la_vuelta_tiene_que_ser_posterior_a_la_ida(manager, catalogo):
    respuesta = manager.post(
        reverse("reservas:nueva"),
        datos_transfer_in(
            catalogo,
            sentido="ida_y_vuelta",
            vuelta_fecha_hora=f"{MANIANA}T09:00",
            vuelta_vuelo="AR 1235",
            vuelta_hora_vuelo="09:40",
        ),
    )
    assert "vuelta_fecha_hora" in errores(respuesta)
    assert not Reserva.objects.exists()


@pytest.mark.parametrize(
    "falta",
    [
        "cliente",
        "nombre_referencia",
        "tipo_traslado",
        "modalidad",
        "sentido",
        "origen",
        "destino",
        "cantidad_pasajeros",
        "ida_fecha_hora",
        "ida_vuelo",
        "ida_hora_vuelo",
        "quien_cobra",
    ],
)
def test_sin_un_dato_obligatorio_no_guarda_e_indica_el_dato(manager, catalogo, falta):
    respuesta = manager.post(
        reverse("reservas:nueva"), datos_transfer_in(catalogo, **{falta: ""})
    )
    assert respuesta.status_code == 200
    assert falta in errores(respuesta)
    assert not Reserva.objects.exists()


def test_contacto_y_observaciones_son_optativos(manager, catalogo):
    reserva = crear(manager, catalogo, contacto="", observaciones="")
    assert reserva.contacto is None


def test_sin_moneda_es_ars(manager, catalogo):
    reserva = crear(manager, catalogo, moneda=None)
    assert reserva.moneda == "ARS"


def test_si_cobra_el_chofer_el_monto_es_obligatorio(manager, catalogo):
    respuesta = manager.post(
        reverse("reservas:nueva"), datos_transfer_in(catalogo, monto="")
    )
    assert "monto" in errores(respuesta)


def test_cobra_la_oficina_sin_monto_guarda_con_advertencia(manager, catalogo):
    reserva = crear(manager, catalogo, quien_cobra="oficina", monto="")
    assert reserva.monto is None
    assert "Cobra la oficina y falta el monto." in reserva.advertencias


def test_sin_cargo_no_lleva_monto_y_conserva_la_moneda(manager, catalogo):
    reserva = crear(manager, catalogo, quien_cobra="sin_cargo", moneda="USD")
    assert reserva.monto is None
    assert reserva.moneda == "USD"
    assert reserva.advertencias == []


def test_el_monto_no_es_negativo(manager, catalogo):
    respuesta = manager.post(
        reverse("reservas:nueva"), datos_transfer_in(catalogo, monto="-1")
    )
    assert "monto" in errores(respuesta)


def test_cantidad_de_pasajeros_cero_no_guarda(manager, catalogo):
    respuesta = manager.post(
        reverse("reservas:nueva"), datos_transfer_in(catalogo, cantidad_pasajeros=0)
    )
    assert "cantidad_pasajeros" in errores(respuesta)


def test_embarque_pide_el_barco(manager, catalogo):
    datos = {
        "tipo_traslado": "embarque",
        "origen": catalogo["hotel"].pk,
        "destino": catalogo["muelle"].pk,
        "ida_vuelo": "",
        "ida_hora_vuelo": "",
    }
    respuesta = manager.post(
        reverse("reservas:nueva"), datos_transfer_in(catalogo, **datos)
    )
    assert {"barco", "hora_barco"} <= set(errores(respuesta))
    reserva = crear(
        manager, catalogo, barco="Crucero de prueba", hora_barco="17:00", **datos
    )
    assert reserva.barco == "Crucero de prueba"
    assert reserva.partes.get().vuelo == ""


def test_centro_turistico_no_guarda_vuelo_ni_barco(manager, catalogo):
    reserva = crear(
        manager,
        catalogo,
        tipo_traslado="centro_turistico",
        barco="Crucero de prueba",
        hora_barco="17:00",
    )
    assert reserva.barco == "" and reserva.hora_barco is None
    ida = reserva.partes.get()
    assert ida.vuelo == "" and ida.hora_vuelo is None


def test_cruza_a_chile_guarda_con_advertencia_de_lista(manager, catalogo):
    reserva = crear(
        manager,
        catalogo,
        tipo_traslado="interurbano",
        origen=catalogo["hotel"].pk,
        destino=catalogo["chile"].pk,
    )
    assert reserva.cruza_frontera
    assert any("Chile" in a for a in reserva.advertencias)


def test_ofrece_primero_los_contactos_del_cliente(manager, catalogo):
    Contacto.objects.create(nombre="Ana Abril", telefono="0000 1")
    reserva = crear(manager, catalogo)
    respuesta = manager.get(reverse("reservas:editar", args=[reserva.pk]))
    contactos = list(respuesta.context["form"].fields["contacto"].queryset)
    assert contactos[0] == catalogo["contacto"]


def test_no_ofrece_clientes_desactivados(manager, catalogo):
    catalogo["otro_cliente"].activo = False
    catalogo["otro_cliente"].save()
    respuesta = manager.get(reverse("reservas:nueva"))
    clientes = respuesta.context["form"].fields["cliente"].queryset
    assert catalogo["otro_cliente"] not in clientes


# Reglas en la base (modelo de datos, módulo 3)


@pytest.mark.parametrize(
    "cambios",
    [
        {"quien_cobra": "sin_cargo"},
        {"quien_cobra": "chofer", "monto": None},
        {"monto": Decimal("-1")},
        {"cantidad_pasajeros": 0},
        {"moneda": "EUR"},
        {"tipo_traslado": "excursion"},
    ],
)
def test_la_base_rechaza_valores_fuera_de_regla(catalogo, cambios):
    reserva = reserva_directa(catalogo)
    for campo, valor in cambios.items():
        setattr(reserva, campo, valor)
    with pytest.raises(IntegrityError), transaction.atomic():
        reserva.save()


def test_una_parte_cancelada_lleva_motivo_y_quien(catalogo):
    parte = reserva_directa(catalogo).partes.get()
    parte.cancelada = timezone.now()
    with pytest.raises(IntegrityError), transaction.atomic():
        parte.save()


def test_una_reserva_no_repite_la_parte(catalogo):
    reserva = reserva_directa(catalogo)
    with pytest.raises(IntegrityError), transaction.atomic():
        ParteReserva.objects.create(
            reserva=reserva, parte="ida", fecha_hora=timezone.now()
        )


def test_un_cliente_con_reservas_no_se_borra(catalogo):
    reserva_directa(catalogo)
    with pytest.raises(ProtectedError):
        catalogo["cliente"].delete()


# CU-03.02. Modificar una reserva


def test_modifica_los_datos_y_la_parte(manager, catalogo):
    reserva = crear(manager, catalogo)
    respuesta = manager.post(
        reverse("reservas:editar", args=[reserva.pk]),
        datos_transfer_in(
            catalogo, cantidad_pasajeros=6, ida_fecha_hora=f"{MANIANA}T11:00"
        ),
    )
    assert respuesta.status_code == 302
    reserva.refresh_from_db()
    assert reserva.cantidad_pasajeros == 6
    hora = timezone.localtime(reserva.partes.get().fecha_hora)
    assert hora.strftime("%H:%M") == "11:00"


def test_el_formulario_trae_los_datos_de_la_parte(manager, catalogo):
    reserva = crear(manager, catalogo)
    respuesta = manager.get(reverse("reservas:editar", args=[reserva.pk]))
    assert 'value="AR 1234"' in respuesta.content.decode()


def test_cambiar_el_sentido_suma_o_saca_la_parte(manager, catalogo):
    reserva = crear(manager, catalogo)
    url = reverse("reservas:editar", args=[reserva.pk])
    vuelta = {
        "vuelta_fecha_hora": f"{MANIANA}T18:00",
        "vuelta_vuelo": "AR 1235",
        "vuelta_hora_vuelo": "19:40",
    }
    manager.post(url, datos_transfer_in(catalogo, sentido="ida_y_vuelta", **vuelta))
    assert reserva.partes.count() == 2
    manager.post(url, datos_transfer_in(catalogo, sentido="vuelta", **vuelta))
    assert [p.parte for p in reserva.partes.all()] == ["vuelta"]


def test_cambiar_el_tipo_saca_los_datos_que_dejan_de_corresponder(manager, catalogo):
    reserva = crear(manager, catalogo)
    manager.post(
        reverse("reservas:editar", args=[reserva.pk]),
        datos_transfer_in(catalogo, tipo_traslado="interurbano"),
    )
    assert reserva.partes.get().vuelo == ""


def test_modificar_valida_con_las_reglas_del_alta(manager, catalogo):
    reserva = crear(manager, catalogo)
    respuesta = manager.post(
        reverse("reservas:editar", args=[reserva.pk]),
        datos_transfer_in(catalogo, nombre_referencia=""),
    )
    assert "nombre_referencia" in errores(respuesta)
    reserva.refresh_from_db()
    assert reserva.nombre_referencia == "Familia Ríos"


def test_una_reserva_cancelada_no_se_modifica(manager, catalogo, django_user_model):
    reserva = crear(manager, catalogo)
    reserva.cancelar(django_user_model.objects.get(username="manager"), "Error")
    url = reverse("reservas:editar", args=[reserva.pk])
    assert manager.get(url).status_code == 302
    manager.post(url, datos_transfer_in(catalogo, nombre_referencia="Otro"))
    reserva.refresh_from_db()
    assert reserva.nombre_referencia == "Familia Ríos"


# CU-03.04. Cancelar una reserva


def test_cancela_con_motivo_quien_y_cuando(manager, catalogo):
    reserva = crear(
        manager,
        catalogo,
        sentido="ida_y_vuelta",
        vuelta_fecha_hora=f"{MANIANA}T18:00",
        vuelta_vuelo="AR 1235",
        vuelta_hora_vuelo="19:40",
    )
    respuesta = manager.post(
        reverse("reservas:cancelar", args=[reserva.pk]),
        {"que": "entera", "motivo": "El cliente avisó"},
    )
    assert respuesta.status_code == 302
    assert reserva.cancelada
    for parte in reserva.partes.all():
        assert parte.motivo_cancelacion == "El cliente avisó"
        assert parte.cancelada_por.username == "manager"
        assert parte.cancelada is not None
    # No se borra
    assert Reserva.objects.filter(pk=reserva.pk).exists()


def test_cancelar_guarda_cada_parte_para_el_registro_de_cambios(
    manager, catalogo, django_user_model
):
    # El registro de cambios escucha post_save (RF10.3, ADR 0003)
    reserva = crear(
        manager,
        catalogo,
        sentido="ida_y_vuelta",
        vuelta_fecha_hora=f"{MANIANA}T18:00",
        vuelta_vuelo="AR 1235",
        vuelta_hora_vuelo="19:40",
    )
    guardadas = []

    def anotar(sender, instance, **kwargs):
        guardadas.append(instance.parte)

    post_save.connect(anotar, sender=ParteReserva)
    try:
        reserva.cancelar(
            django_user_model.objects.get(username="manager"), "El cliente avisó"
        )
    finally:
        post_save.disconnect(anotar, sender=ParteReserva)
    assert sorted(guardadas) == ["ida", "vuelta"]


def test_sin_motivo_no_cancela(manager, catalogo):
    reserva = crear(manager, catalogo)
    respuesta = manager.post(
        reverse("reservas:cancelar", args=[reserva.pk]), {"motivo": ""}
    )
    assert "motivo" in respuesta.context["form"].errors
    assert not reserva.cancelada


def test_una_reserva_cancelada_no_se_vuelve_a_cancelar(manager, catalogo):
    reserva = crear(manager, catalogo)
    url = reverse("reservas:cancelar", args=[reserva.pk])
    manager.post(url, {"motivo": "Primero"})
    manager.post(url, {"motivo": "Segundo"})
    assert reserva.partes.get().motivo_cancelacion == "Primero"


def test_el_detalle_muestra_la_cancelacion(manager, catalogo):
    reserva = crear(manager, catalogo)
    manager.post(
        reverse("reservas:cancelar", args=[reserva.pk]), {"motivo": "El cliente avisó"}
    )
    contenido = manager.get(reverse("reservas:detalle", args=[reserva.pk])).content
    assert "El cliente avisó" in contenido.decode()


# CU-03.08. Consultar las reservas


def lista(navegador, **filtros):
    respuesta = navegador.get(reverse("reservas:lista"), filtros)
    assert respuesta.status_code == 200
    return [r.nombre_referencia for r in respuesta.context["reservas"]]


def test_lista_desde_hoy_ordenadas_por_hora(manager, catalogo):
    ahora = timezone.now()
    reserva_directa(catalogo, "Más tarde", ahora + timedelta(days=2))
    reserva_directa(catalogo, "Antes", ahora + timedelta(days=1))
    reserva_directa(catalogo, "Pasada", ahora - timedelta(days=2))
    assert lista(manager) == ["Antes", "Más tarde"]
    assert lista(manager, pasadas="1") == ["Pasada", "Antes", "Más tarde"]


def test_busca_sin_tildes_por_nombre_cliente_y_vuelo(manager, catalogo):
    crear(manager, catalogo)
    reserva_directa(catalogo, "Grupo Norte", cliente=catalogo["otro_cliente"])
    assert lista(manager, q="rios") == ["Familia Ríos"]
    assert lista(manager, q="canal sur") == ["Grupo Norte"]
    assert lista(manager, q="ar 1234") == ["Familia Ríos"]


def test_filtra_por_fecha_cliente_tipo_origen_y_destino(manager, catalogo):
    pasado_maniana = timezone.now() + timedelta(days=2)
    crear(manager, catalogo)
    reserva_directa(
        catalogo, "Grupo Norte", pasado_maniana, cliente=catalogo["otro_cliente"]
    )
    assert lista(manager, fecha=MANIANA) == ["Familia Ríos"]
    assert lista(manager, cliente=catalogo["otro_cliente"].pk) == ["Grupo Norte"]
    assert lista(manager, tipo_traslado="transfer_in") == ["Familia Ríos"]
    assert lista(manager, origen=catalogo["hotel"].pk) == ["Grupo Norte"]
    assert lista(manager, destino=catalogo["hotel"].pk) == ["Familia Ríos"]


def test_filtra_por_estado(manager, catalogo, django_user_model):
    crear(manager, catalogo)
    cancelada = reserva_directa(catalogo, "Grupo Norte")
    cancelada.cancelar(django_user_model.objects.get(username="manager"), "Error")
    assert lista(manager, estado="cancelada") == ["Grupo Norte"]
    assert lista(manager, estado="no_cubierta") == ["Familia Ríos"]


def test_ninguna_coincide(manager, catalogo):
    crear(manager, catalogo)
    respuesta = manager.get(reverse("reservas:lista"), {"q": "nadie"})
    assert "Ninguna reserva coincide" in respuesta.content.decode()


def test_el_detalle_muestra_los_datos_y_el_monto(manager, catalogo):
    reserva = crear(manager, catalogo)
    contenido = manager.get(reverse("reservas:detalle", args=[reserva.pk])).content
    contenido = contenido.decode()
    assert "Familia Ríos" in contenido
    assert "ARS 85.000" in contenido
    assert "AR 1234" in contenido


# Permisos: Dirección solo consulta


def test_sin_ingresar_va_al_ingreso(client):
    respuesta = client.get(reverse("reservas:lista"))
    assert respuesta.status_code == 302
    assert respuesta.url.startswith(reverse("account_login"))


def test_direccion_consulta_sin_acciones(direccion, catalogo):
    reserva = reserva_directa(catalogo)
    assert direccion.get(reverse("reservas:lista")).status_code == 200
    respuesta = direccion.get(reverse("reservas:detalle", args=[reserva.pk]))
    assert respuesta.status_code == 200
    assert (
        reverse("reservas:editar", args=[reserva.pk]) not in respuesta.content.decode()
    )


@pytest.mark.parametrize("ruta", ["reservas:editar", "reservas:cancelar"])
def test_direccion_no_cambia_reservas(direccion, catalogo, ruta):
    reserva = reserva_directa(catalogo)
    assert direccion.get(reverse(ruta, args=[reserva.pk])).status_code == 403
    assert (
        direccion.post(reverse(ruta, args=[reserva.pk]), {"motivo": "x"}).status_code
        == 403
    )
    assert not reserva.cancelada


def test_direccion_no_crea_reservas(direccion):
    assert direccion.get(reverse("reservas:nueva")).status_code == 403


def test_el_administrador_tambien_actua(administrador, catalogo):
    assert administrador.get(reverse("reservas:nueva")).status_code == 200


def test_las_fechas_se_muestran_en_la_hora_de_la_operacion(manager, catalogo):
    cuando = timezone.make_aware(datetime.combine(timezone.localdate(), time(23, 30)))
    reserva_directa(catalogo, "Noche", cuando)
    contenido = manager.get(reverse("reservas:lista")).content.decode()
    assert "23:30" in contenido


def test_al_elegir_el_cliente_sus_contactos_pasan_primero(manager, catalogo):
    Contacto.objects.create(nombre="Ana Abril", telefono="0000 1")
    respuesta = manager.get(
        reverse("reservas:contactos"), {"cliente": catalogo["cliente"].pk}
    )
    assert list(respuesta.context["contactos"])[0] == catalogo["contacto"]


def test_el_alta_con_errores_ordena_por_el_cliente_elegido(manager, catalogo):
    Contacto.objects.create(nombre="Ana Abril", telefono="0000 1")
    respuesta = manager.post(
        reverse("reservas:nueva"), datos_transfer_in(catalogo, nombre_referencia="")
    )
    contactos = list(respuesta.context["form"].fields["contacto"].queryset)
    assert contactos[0] == catalogo["contacto"]


def test_direccion_no_pide_contactos(direccion):
    assert direccion.get(reverse("reservas:contactos")).status_code == 403


def test_en_embarque_el_vuelo_va_completo_o_nada(manager, catalogo):
    datos = {
        "tipo_traslado": "embarque",
        "barco": "Crucero de prueba",
        "hora_barco": "17:00",
        "ida_hora_vuelo": "",
    }
    respuesta = manager.post(
        reverse("reservas:nueva"), datos_transfer_in(catalogo, **datos)
    )
    assert "ida_hora_vuelo" in errores(respuesta)
