"""Pruebas de CU-04, despacho: armar, modificar y asignar servicios (entrega 1a, 4a).

También lo que un cambio de reserva provoca en sus servicios (CU-03.02, 6; CU-03.04).
Datos inventados.
"""

from datetime import datetime, timedelta
from decimal import Decimal

import pytest
from django.contrib.gis.geos import Point
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone

from tests.conftest import nuevo_usuario
from transferer.catalogos.models import Cliente, Lugar, PeriodoNoDisponible, Vehiculo
from transferer.configuracion.models import ElementoLista
from transferer.cuentas.models import Chofer, Rol
from transferer.despacho import servicios
from transferer.despacho.models import Parada, ReservaEnServicio, Servicio
from transferer.reservas.models import ParteReserva, Reserva

pytestmark = pytest.mark.django_db

DIA = timezone.localdate() + timedelta(days=1)


def en(hora, dia=DIA):
    """Fecha y hora en la hora de la operación (R5)."""
    return timezone.make_aware(
        datetime.combine(dia, datetime.strptime(hora, "%H:%M").time())
    )


def local(hora, dia=DIA):
    return f"{dia.isoformat()}T{hora}"


def lugar(nombre, tipo="Hotel"):
    return Lugar.objects.create(
        nombre=nombre,
        tipo=ElementoLista.objects.get(
            lista=ElementoLista.Lista.TIPO_LUGAR, nombre=tipo
        ),
        pais="AR",
        ubicacion=Point(-68.30, -54.80, srid=4326),
    )


def vehiculo(patente, capacidad=15):
    return Vehiculo.objects.create(
        patente=patente,
        categoria=ElementoLista.objects.get(
            lista=ElementoLista.Lista.CATEGORIA_VEHICULO, nombre="Combi"
        ),
        capacidad=capacidad,
    )


@pytest.fixture
def datos(db):
    return {
        "cliente": Cliente.objects.create(
            nombre="Agencia Faro Austral", tipo="agencia"
        ),
        "aeropuerto": lugar("Aeropuerto de prueba", "Aeropuerto"),
        "hotel": lugar("Hotel Bahía Lenga"),
        "otro_hotel": lugar("Hostal Los Ñires"),
        "muelle": lugar("Muelle de prueba", "Muelle"),
    }


@pytest.fixture
def flota(db):
    combi = vehiculo("AA 000 AA", 15)
    auto = vehiculo("AB 111 BB", 4)
    return {
        "combi": combi,
        "auto": auto,
        "marta": Chofer.objects.crear("Marta", "Ibáñez", "0000 15 000001", combi),
        "ruben": Chofer.objects.crear("Rubén", "Acosta", "0000 15 000002"),
    }


def reserva(
    datos,
    nombre,
    hora="10:30",
    pasajeros=4,
    origen="aeropuerto",
    destino="hotel",
    sentido="ida",
    vuelta=None,
):
    r = Reserva.objects.create(
        cliente=datos["cliente"],
        nombre_referencia=nombre,
        tipo_traslado="centro_turistico",
        modalidad="individual",
        sentido=sentido,
        origen=datos[origen],
        destino=datos[destino],
        cantidad_pasajeros=pasajeros,
        quien_cobra="oficina",
        monto=Decimal("1000"),
    )
    if sentido != "vuelta":
        ParteReserva.objects.create(reserva=r, parte="ida", fecha_hora=en(hora))
    if sentido != "ida":
        ParteReserva.objects.create(
            reserva=r, parte="vuelta", fecha_hora=en(vuelta or hora)
        )
    return r


def parte(r, cual="ida"):
    return r.partes.get(parte=cual)


def armar(cliente, partes, inicio="10:00", fin="12:00", ordenes=None, dia=DIA):
    """Primero arma las paradas y después guarda con el orden propuesto o el dado."""
    url = reverse("despacho:armar") + f"?dia={dia.isoformat()}"
    previa = cliente.post(url, {"partes": [p.pk for p in partes], "accion": "paradas"})
    assert previa.status_code == 200
    form = previa.context["form"]
    datos = {
        "partes": [p.pk for p in partes],
        "clave": [p.clave for p in form.propuestas],
        "inicio_estimado": local(inicio, dia),
        "fin_estimado": local(fin, dia),
        "accion": "guardar",
    }
    for orden, propuesta in enumerate(form.propuestas, start=1):
        datos[f"orden-{propuesta.clave}"] = (ordenes or {}).get(propuesta.clave, orden)
    return cliente.post(url, datos)


def armado(cliente, partes, **kwargs):
    respuesta = armar(cliente, partes, **kwargs)
    assert respuesta.status_code == 302, respuesta.context["form"].errors
    return Servicio.objects.get(pk=respuesta.url.split("/")[-2])


def lugares(servicio):
    return [p.lugar.nombre for p in servicio.paradas.en_itinerario()]


def errores(respuesta):
    return respuesta.context["form"].non_field_errors()


# CU-04.03. Armar un servicio


def test_arma_un_servicio_con_sus_paradas_y_sin_asignar(manager, datos):
    familia = reserva(datos, "Familia Ríos")
    servicio = armado(manager, [parte(familia)])
    assert lugares(servicio) == ["Aeropuerto de prueba", "Hotel Bahía Lenga"]
    assert servicio.dia == DIA
    assert servicio.estado == "borrador"
    (en_servicio,) = servicio.reservas.all()
    assert en_servicio.cantidad_pasajeros == 4
    assert en_servicio.parada_subida.lugar == datos["aeropuerto"]
    assert en_servicio.parada_bajada.lugar == datos["hotel"]
    # Sale de las no cubiertas
    assert list(servicios.sin_cubrir(DIA)) == []


def test_preparar_las_paradas_no_guarda(manager, datos):
    familia = reserva(datos, "Familia Ríos")
    url = reverse("despacho:armar") + f"?dia={DIA.isoformat()}"
    respuesta = manager.post(url, {"partes": [parte(familia).pk], "accion": "paradas"})
    assert respuesta.status_code == 200
    assert not Servicio.objects.exists()
    # Propone como inicio la hora de la primera reserva
    assert respuesta.context["form"]["inicio_estimado"].value() == local("10:30")


def test_misma_subida_y_hora_comparten_parada(manager, datos):
    a = reserva(datos, "Familia Ríos")
    b = reserva(datos, "Pareja Gómez", destino="otro_hotel")
    servicio = armado(manager, [parte(a), parte(b)])
    assert lugares(servicio) == [
        "Aeropuerto de prueba",
        "Hotel Bahía Lenga",
        "Hostal Los Ñires",
    ]


def test_misma_subida_a_otra_hora_es_otra_parada(manager, datos):
    a = reserva(datos, "Familia Ríos", hora="10:30")
    b = reserva(datos, "Pareja Gómez", hora="11:00")
    servicio = armado(manager, [parte(a), parte(b)])
    assert lugares(servicio) == [
        "Aeropuerto de prueba",
        "Aeropuerto de prueba",
        "Hotel Bahía Lenga",
    ]


def test_bajada_y_subida_en_el_mismo_lugar_son_paradas_distintas(manager, datos):
    a = reserva(datos, "Familia Ríos", hora="10:30")
    b = reserva(datos, "Pareja Gómez", hora="11:00", origen="hotel", destino="muelle")
    servicio = armado(manager, [parte(a), parte(b)])
    assert lugares(servicio) == [
        "Aeropuerto de prueba",
        "Hotel Bahía Lenga",
        "Hotel Bahía Lenga",
        "Muelle de prueba",
    ]


def test_la_manager_ordena_las_paradas(manager, datos):
    a = reserva(datos, "Familia Ríos")
    b = reserva(datos, "Pareja Gómez", destino="otro_hotel")
    claves = {
        "b-" + str(datos["hotel"].pk): 3,
        "b-" + str(datos["otro_hotel"].pk): 2,
    }
    servicio = armado(manager, [parte(a), parte(b)], ordenes=claves)
    assert lugares(servicio) == [
        "Aeropuerto de prueba",
        "Hostal Los Ñires",
        "Hotel Bahía Lenga",
    ]


def test_una_reserva_que_baja_antes_de_subir_no_se_guarda(manager, datos):
    a = reserva(datos, "Familia Ríos")
    ordenes = {servicios.clave_bajada(parte(a)): 1, servicios.clave_subida(parte(a)): 2}
    respuesta = armar(manager, [parte(a)], ordenes=ordenes)
    assert respuesta.status_code == 200
    assert "Familia Ríos baja antes de subir." in errores(respuesta)
    assert not Servicio.objects.exists()


def test_el_fin_tiene_que_ser_posterior_al_inicio(manager, datos):
    a = reserva(datos, "Familia Ríos")
    respuesta = armar(manager, [parte(a)], inicio="12:00", fin="12:00")
    assert "La hora de fin tiene que ser posterior a la de inicio." in errores(
        respuesta
    )


def test_la_reserva_tiene_que_quedar_dentro_del_horario(manager, datos):
    a = reserva(datos, "Familia Ríos", hora="10:30")
    respuesta = armar(manager, [parte(a)], inicio="11:00", fin="12:00")
    assert any("fuera del horario" in e for e in errores(respuesta))


def test_sin_reservas_no_arma(manager, datos):
    url = reverse("despacho:armar") + f"?dia={DIA.isoformat()}"
    respuesta = manager.post(
        url,
        {
            "inicio_estimado": local("10:00"),
            "fin_estimado": local("11:00"),
            "accion": "guardar",
        },
    )
    assert "Elegí al menos una reserva." in errores(respuesta)


def test_si_cambian_las_reservas_muestra_las_paradas_antes_de_guardar(manager, datos):
    a = reserva(datos, "Familia Ríos")
    url = reverse("despacho:armar") + f"?dia={DIA.isoformat()}"
    respuesta = manager.post(
        url,
        {
            "partes": [parte(a).pk],
            "inicio_estimado": local("10:00"),
            "fin_estimado": local("11:00"),
            "accion": "guardar",
        },
    )
    assert respuesta.status_code == 200
    assert not Servicio.objects.exists()
    assert len(respuesta.context["form"].propuestas) == 2


def test_ida_y_vuelta_cada_parte_en_su_servicio(manager, datos):
    r = reserva(
        datos, "Familia Ríos", sentido="ida_y_vuelta", hora="10:30", vuelta="18:00"
    )
    ida = armado(manager, [parte(r, "ida")])
    vuelta = armado(manager, [parte(r, "vuelta")], inicio="17:30", fin="19:00")
    assert lugares(ida) == ["Aeropuerto de prueba", "Hotel Bahía Lenga"]
    # La vuelta va del destino al origen
    assert lugares(vuelta) == ["Hotel Bahía Lenga", "Aeropuerto de prueba"]
    assert servicios.estado_reserva(Reserva.objects.get(pk=r.pk)) == "cubierta"


def test_las_reservas_de_otro_dia_no_se_ofrecen(manager, datos):
    a = reserva(datos, "Familia Ríos")
    url = reverse("despacho:armar") + f"?dia={(DIA + timedelta(days=1)).isoformat()}"
    respuesta = manager.get(url)
    assert parte(a) not in respuesta.context["form"].fields["partes"].queryset


# CU-04.06. Asignar vehículo y chofer


def asignar(cliente, servicio, chofer=None, vehiculo=None):
    return cliente.post(
        reverse("despacho:asignar", args=[servicio.pk]),
        {
            "chofer": chofer.pk if chofer else "",
            "vehiculo": vehiculo.pk if vehiculo else "",
        },
    )


def test_asigna_vehiculo_y_chofer_y_queda_planificado(manager, datos, flota):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    respuesta = asignar(manager, servicio, flota["marta"], flota["combi"])
    assert respuesta.status_code == 302
    servicio.refresh_from_db()
    assert servicio.estado == "planificado"
    assert servicio.chofer == flota["marta"] and servicio.vehiculo == flota["combi"]


def test_solo_el_chofer_queda_en_borrador(manager, datos, flota):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    asignar(manager, servicio, flota["ruben"])
    servicio.refresh_from_db()
    assert servicio.estado == "borrador" and not servicio.completo


def test_propone_el_vehiculo_habitual_del_chofer(manager, datos, flota):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    asignar(manager, servicio, flota["marta"])
    respuesta = manager.get(reverse("despacho:asignar", args=[servicio.pk]))
    assert respuesta.context["form"]["vehiculo"].value() == flota["combi"].pk


def test_sin_capacidad_no_guarda(manager, datos, flota):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos", pasajeros=6))])
    respuesta = asignar(manager, servicio, flota["ruben"], flota["auto"])
    assert respuesta.status_code == 200
    assert any("capacidad para 4" in e for e in errores(respuesta))
    servicio.refresh_from_db()
    assert servicio.vehiculo is None


def test_chofer_con_otro_servicio_superpuesto_no_guarda(manager, datos, flota):
    uno = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    otro = armado(
        manager,
        [parte(reserva(datos, "Pareja Gómez", hora="11:30"))],
        inicio="11:00",
        fin="13:00",
    )
    asignar(manager, uno, flota["marta"], flota["combi"])
    respuesta = asignar(manager, otro, flota["marta"])
    assert any("otro servicio en ese horario" in e for e in errores(respuesta))


def test_vehiculo_no_disponible_no_guarda(manager, datos, flota):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    PeriodoNoDisponible.objects.create(
        vehiculo=flota["combi"], desde=en("09:00"), hasta=en("10:30"), motivo="Taller"
    )
    respuesta = asignar(manager, servicio, flota["marta"], flota["combi"])
    assert any("no está disponible" in e for e in errores(respuesta))


def test_muestra_primero_los_libres_y_con_que_chocan_los_otros(manager, datos, flota):
    uno = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    otro = armado(manager, [parte(reserva(datos, "Pareja Gómez", hora="11:00"))])
    asignar(manager, uno, flota["marta"], flota["combi"])
    form = manager.get(reverse("despacho:asignar", args=[otro.pk])).context["form"]
    assert [c for c, _ in form.choferes] == [flota["ruben"], flota["marta"]]
    assert form.choferes[1][1] == ["Servicio el de 10:00 a 12:00"]
    assert form.vehiculos[-1][0] == flota["combi"]


def test_un_servicio_cancelado_no_ocupa(manager, datos, flota, django_user_model):
    uno = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    asignar(manager, uno, flota["marta"], flota["combi"])
    uno.refresh_from_db()
    uno.cancelado = timezone.now()
    uno.cancelado_por = django_user_model.objects.get(username="manager")
    uno.save()
    vehiculos, choferes = servicios.disponibilidad(en("10:00"), en("12:00"))
    assert dict(choferes)[flota["marta"]] == []
    assert dict(vehiculos)[flota["combi"]] == []


# CU-04.04. Modificar un servicio


def modificar(cliente, servicio, partes, inicio="10:00", fin="12:00", ordenes=None):
    url = reverse("despacho:modificar", args=[servicio.pk])
    previa = cliente.post(url, {"partes": [p.pk for p in partes], "accion": "paradas"})
    form = previa.context["form"]
    datos = {
        "partes": [p.pk for p in partes],
        "clave": [p.clave for p in form.propuestas],
        "inicio_estimado": local(inicio),
        "fin_estimado": local(fin),
        "accion": "guardar",
    }
    for orden, propuesta in enumerate(form.propuestas, start=1):
        datos[f"orden-{propuesta.clave}"] = (ordenes or {}).get(propuesta.clave, orden)
    return cliente.post(url, datos)


def test_modifica_el_horario(manager, datos):
    a = reserva(datos, "Familia Ríos")
    servicio = armado(manager, [parte(a)])
    respuesta = modificar(manager, servicio, [parte(a)], inicio="10:15", fin="11:30")
    assert respuesta.status_code == 302
    servicio.refresh_from_db()
    assert timezone.localtime(servicio.fin_estimado).strftime("%H:%M") == "11:30"


def test_suma_una_reserva_no_cubierta(manager, datos):
    a = reserva(datos, "Familia Ríos")
    b = reserva(datos, "Pareja Gómez", destino="otro_hotel")
    servicio = armado(manager, [parte(a)])
    form = manager.get(reverse("despacho:modificar", args=[servicio.pk])).context[
        "form"
    ]
    assert set(form.fields["partes"].queryset) == {parte(a), parte(b)}
    modificar(manager, servicio, [parte(a), parte(b)])
    assert servicio.reservas.count() == 2
    assert "Hostal Los Ñires" in lugares(servicio)


def test_saca_una_reserva_y_sus_paradas_quedan_retiradas(manager, datos):
    a = reserva(datos, "Familia Ríos")
    b = reserva(datos, "Pareja Gómez", destino="otro_hotel")
    servicio = armado(manager, [parte(a), parte(b)])
    modificar(manager, servicio, [parte(a)])
    assert lugares(servicio) == ["Aeropuerto de prueba", "Hotel Bahía Lenga"]
    # La parada que sale del itinerario queda retirada, no se borra
    retirada = Parada.objects.get(servicio=servicio, retirada__isnull=False)
    assert retirada.lugar == datos["otro_hotel"]
    assert servicios.estado_reserva(Reserva.objects.get(pk=b.pk)) == "no_cubierta"


def test_sacar_todas_las_reservas_deja_el_servicio_en_conflicto(manager, datos):
    a = reserva(datos, "Familia Ríos")
    servicio = armado(manager, [parte(a)])
    respuesta = modificar(manager, servicio, [])
    assert respuesta.status_code == 302
    assert servicios.conflictos(servicio) == ["No tiene reservas."]


def test_el_horario_nuevo_que_superpone_no_guarda(manager, datos, flota):
    uno = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    b = reserva(datos, "Pareja Gómez", hora="13:30")
    otro = armado(manager, [parte(b)], inicio="13:00", fin="14:00")
    asignar(manager, uno, flota["marta"], flota["combi"])
    asignar(manager, otro, flota["marta"], flota["combi"])
    respuesta = modificar(manager, otro, [parte(b)], inicio="11:30", fin="14:00")
    assert any("otro servicio en ese horario" in e for e in errores(respuesta))


def test_en_conflicto_se_controla_solo_lo_que_cambia(manager, datos, flota):
    a = reserva(datos, "Familia Ríos")
    servicio = armado(manager, [parte(a)])
    asignar(manager, servicio, flota["marta"], flota["combi"])
    # Marcar el vehículo no disponible se guarda siempre y deja el servicio en conflicto
    PeriodoNoDisponible.objects.create(
        vehiculo=flota["combi"], desde=en("09:00"), hasta=en("13:00")
    )
    servicio.refresh_from_db()
    assert any("no está disponible" in m for m in servicios.conflictos(servicio))
    # Cambiar el orden o el horario sin tocar el conflicto se guarda igual
    respuesta = modificar(manager, servicio, [parte(a)], inicio="10:00", fin="12:00")
    assert respuesta.status_code == 302


def test_un_servicio_cancelado_no_se_modifica(manager, datos, django_user_model):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    servicio.cancelado = timezone.now()
    servicio.cancelado_por = django_user_model.objects.get(username="manager")
    servicio.save()
    respuesta = manager.get(reverse("despacho:modificar", args=[servicio.pk]))
    assert respuesta.status_code == 302


# CU-04.01 y CU-04.02. El despacho del día y la disponibilidad


def test_el_dia_muestra_servicios_y_reservas_sin_cubrir(manager, datos, flota):
    a = reserva(datos, "Familia Ríos")
    reserva(datos, "Pareja Gómez", hora="15:00")
    servicio = armado(manager, [parte(a)])
    asignar(manager, servicio, flota["marta"], flota["combi"])
    respuesta = manager.get(
        reverse("despacho:dia"), {"dia": DIA.isoformat(), "vista": "lista"}
    )
    assert [s.pk for s in respuesta.context["servicios"]] == [servicio.pk]
    assert [p.reserva.nombre_referencia for p in respuesta.context["sin_cubrir"]] == [
        "Pareja Gómez"
    ]
    contenido = respuesta.content.decode()
    assert "Faltan ubicar" in contenido and "Marta Ibáñez" in contenido


def test_la_agenda_tiene_una_fila_por_chofer_y_una_sin_chofer(manager, datos, flota):
    uno = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    armado(
        manager,
        [parte(reserva(datos, "Pareja Gómez", hora="15:00"))],
        inicio="14:30",
        fin="16:00",
    )
    asignar(manager, uno, flota["marta"], flota["combi"])
    respuesta = manager.get(
        reverse("despacho:dia"), {"dia": DIA.isoformat(), "vista": "agenda"}
    )
    filas = respuesta.context["agenda"]["filas"]
    titulos = [f["titulo"] for f in filas]
    assert "Marta Ibáñez" in titulos and "Rubén Acosta" in titulos
    assert titulos[-1] == "Sin chofer"
    (bloque,) = next(f for f in filas if f["titulo"] == "Marta Ibáñez")["bloques"]
    # Desde las 6: 10:00 es la columna 4 * 12 + 1
    assert bloque["columna"] == 49 and bloque["fin"] == 73


def test_recuerda_la_ultima_vista(manager, datos):
    manager.get(reverse("despacho:dia"), {"vista": "lista"})
    assert manager.get(reverse("despacho:dia")).context["vista"] == "lista"


def test_el_servicio_sin_vehiculo_ni_chofer_se_destaca(manager, datos):
    armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    respuesta = manager.get(
        reverse("despacho:dia"), {"dia": DIA.isoformat(), "vista": "lista"}
    )
    assert "queda afuera de la publicación" in respuesta.content.decode()


def test_direccion_ve_el_despacho_sin_acciones(manager, datos):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    direccion = manager
    direccion.force_login(nuevo_usuario("direccion", Rol.DIRECCION))
    respuesta = direccion.get(reverse("despacho:dia"), {"dia": DIA.isoformat()})
    assert respuesta.status_code == 200
    assert "Armar servicio" not in respuesta.content.decode()
    detalle = direccion.get(reverse("despacho:servicio", args=[servicio.pk]))
    assert "Modificar" not in detalle.content.decode()
    assert direccion.get(reverse("despacho:armar")).status_code == 403
    assert (
        direccion.get(reverse("despacho:asignar", args=[servicio.pk])).status_code
        == 403
    )


def test_sin_ingresar_va_al_ingreso(client):
    respuesta = client.get(reverse("despacho:dia"))
    assert respuesta.status_code == 302 and "acceso" in respuesta.url


def test_disponibilidad_de_un_horario(manager, datos, flota):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    asignar(manager, servicio, flota["marta"], flota["combi"])
    respuesta = manager.get(
        reverse("despacho:disponibilidad"),
        {"dia": DIA.isoformat(), "desde": "11:00", "hasta": "13:00"},
    )
    vehiculos = dict(respuesta.context["vehiculos"])
    assert vehiculos[flota["auto"]] == []
    assert vehiculos[flota["combi"]] == ["Servicio el de 10:00 a 12:00"]


def test_detalle_con_paradas_y_pasajeros_a_bordo(manager, datos):
    a = reserva(datos, "Familia Ríos", pasajeros=4)
    b = reserva(datos, "Pareja Gómez", pasajeros=2, destino="otro_hotel")
    servicio = armado(manager, [parte(a), parte(b)])
    respuesta = manager.get(reverse("despacho:servicio", args=[servicio.pk]))
    s = respuesta.context["servicio"]
    assert [carga for _, carga in s.paradas_en_orden] == [6, 2, 0]
    assert s.maximo_a_bordo == 6


# Reservas con el estado completo (CU-03.08) y sus servicios (CU-03.02, CU-03.04)


def test_la_lista_de_reservas_muestra_el_estado_completo(manager, datos):
    a = reserva(datos, "Familia Ríos")
    reserva(datos, "Pareja Gómez")
    armado(manager, [parte(a)])
    respuesta = manager.get(reverse("reservas:lista"), {"estado": "cubierta"})
    assert [r.nombre_referencia for r in respuesta.context["reservas"]] == [
        "Familia Ríos"
    ]
    assert "Cubierta" in respuesta.content.decode()
    no_cubiertas = manager.get(reverse("reservas:lista"), {"estado": "no_cubierta"})
    assert [r.nombre_referencia for r in no_cubiertas.context["reservas"]] == [
        "Pareja Gómez"
    ]


def test_ida_y_vuelta_con_una_parte_cubierta_esta_cubierta_en_parte(manager, datos):
    r = reserva(datos, "Familia Ríos", sentido="ida_y_vuelta", vuelta="18:00")
    armado(manager, [parte(r, "ida")])
    respuesta = manager.get(reverse("reservas:lista"), {"estado": "cubierta_en_parte"})
    assert [x.nombre_referencia for x in respuesta.context["reservas"]] == [
        "Familia Ríos"
    ]
    detalle = manager.get(reverse("reservas:detalle", args=[r.pk]))
    assert detalle.context["estado"] == "Cubierta en parte"
    assert len(detalle.context["servicios"]) == 1


def test_cancelar_la_reserva_la_saca_de_sus_servicios(manager, datos):
    a = reserva(datos, "Familia Ríos")
    servicio = armado(manager, [parte(a)])
    manager.post(reverse("reservas:cancelar", args=[a.pk]), {"motivo": "No viajan"})
    assert not servicio.reservas.exists()
    assert lugares(servicio) == []
    assert servicios.conflictos(servicio) == ["No tiene reservas."]


def datos_reserva(r, **cambios):
    ida = r.partes.filter(parte="ida").first()
    vuelta = r.partes.filter(parte="vuelta").first()
    datos = {
        "cliente": r.cliente_id,
        "nombre_referencia": r.nombre_referencia,
        "tipo_traslado": r.tipo_traslado,
        "modalidad": r.modalidad,
        "sentido": r.sentido,
        "origen": r.origen_id,
        "destino": r.destino_id,
        "cantidad_pasajeros": r.cantidad_pasajeros,
        "quien_cobra": r.quien_cobra,
        "moneda": r.moneda,
        "monto": r.monto,
        "observaciones": "",
    }
    if ida:
        datos["ida_fecha_hora"] = timezone.localtime(ida.fecha_hora).strftime(
            "%Y-%m-%dT%H:%M"
        )
    if vuelta:
        datos["vuelta_fecha_hora"] = timezone.localtime(vuelta.fecha_hora).strftime(
            "%Y-%m-%dT%H:%M"
        )
    datos.update(cambios)
    return {k: v for k, v in datos.items() if v is not None}


def editar(cliente, r, **cambios):
    return cliente.post(
        reverse("reservas:editar", args=[r.pk]), datos_reserva(r, **cambios)
    )


def test_cambiar_el_sentido_saca_la_parte_de_su_servicio(manager, datos):
    r = reserva(datos, "Familia Ríos", sentido="ida_y_vuelta", vuelta="18:00")
    vuelta = armado(manager, [parte(r, "vuelta")], inicio="17:30", fin="19:00")
    respuesta = editar(manager, r, sentido="ida", vuelta_fecha_hora=None)
    assert respuesta.status_code == 302
    assert not vuelta.reservas.exists()
    assert servicios.conflictos(vuelta) == ["No tiene reservas."]
    assert list(
        Reserva.objects.get(pk=r.pk).partes.values_list("parte", flat=True)
    ) == ["ida"]


def test_mas_pasajeros_de_los_que_entran_no_guarda(manager, datos, flota):
    r = reserva(datos, "Familia Ríos", pasajeros=4)
    servicio = armado(manager, [parte(r)])
    asignar(manager, servicio, flota["ruben"], flota["auto"])
    respuesta = editar(manager, r, cantidad_pasajeros=6)
    assert respuesta.status_code == 200
    assert any("capacidad para 4" in e for e in errores(respuesta))
    assert Reserva.objects.get(pk=r.pk).cantidad_pasajeros == 4


def test_mas_pasajeros_que_entran_pasan_al_servicio(manager, datos, flota):
    r = reserva(datos, "Familia Ríos", pasajeros=4)
    servicio = armado(manager, [parte(r)])
    asignar(manager, servicio, flota["marta"], flota["combi"])
    assert editar(manager, r, cantidad_pasajeros=8).status_code == 302
    assert servicio.reservas.get().cantidad_pasajeros == 8


def test_la_hora_fuera_del_servicio_no_guarda(manager, datos):
    r = reserva(datos, "Familia Ríos", hora="10:30")
    armado(manager, [parte(r)])
    respuesta = editar(manager, r, ida_fecha_hora=local("15:00"))
    assert respuesta.status_code == 200
    assert any("fuera del horario" in e for e in errores(respuesta))


def test_cambiar_el_destino_mueve_la_bajada_al_mismo_lugar_del_itinerario(
    manager, datos
):
    a = reserva(datos, "Familia Ríos")
    b = reserva(datos, "Pareja Gómez", destino="muelle")
    servicio = armado(manager, [parte(a), parte(b)])
    assert lugares(servicio) == [
        "Aeropuerto de prueba",
        "Hotel Bahía Lenga",
        "Muelle de prueba",
    ]
    assert editar(manager, a, destino=datos["otro_hotel"].pk).status_code == 302
    assert lugares(servicio) == [
        "Aeropuerto de prueba",
        "Hostal Los Ñires",
        "Muelle de prueba",
    ]


def test_el_dia_es_la_fecha_local_del_inicio(db):
    # A las 22 en la hora de la operación ya es el día siguiente en UTC
    servicio = Servicio.objects.create(
        inicio_estimado=en("22:00"), fin_estimado=en("23:00")
    )
    assert servicio.dia == DIA
    otro_dia = DIA + timedelta(days=1)
    servicio.inicio_estimado = en("10:00", otro_dia)
    servicio.fin_estimado = en("11:00", otro_dia)
    servicio.save(update_fields=["inicio_estimado", "fin_estimado"])
    servicio.refresh_from_db()
    assert servicio.dia == otro_dia


# Reglas en la base


def test_el_fin_posterior_al_inicio_esta_en_la_base(db):
    with pytest.raises(IntegrityError), transaction.atomic():
        Servicio.objects.create(inicio_estimado=en("10:00"), fin_estimado=en("09:00"))


def test_un_servicio_tercerizado_no_lleva_vehiculo_en_la_base(db, flota):
    from transferer.catalogos.models import Proveedor

    proveedor = Proveedor.objects.create(nombre="Remises de prueba")
    with pytest.raises(IntegrityError), transaction.atomic():
        Servicio.objects.create(
            inicio_estimado=en("10:00"),
            fin_estimado=en("11:00"),
            proveedor=proveedor,
            vehiculo=flota["combi"],
        )


def test_el_orden_es_unico_entre_las_paradas_del_itinerario(db, datos):
    servicio = Servicio.objects.create(
        inicio_estimado=en("10:00"), fin_estimado=en("11:00")
    )
    Parada.objects.create(
        servicio=servicio, orden=1, lugar=datos["hotel"], retirada=timezone.now()
    )
    Parada.objects.create(servicio=servicio, orden=1, lugar=datos["hotel"])
    with pytest.raises(IntegrityError), transaction.atomic():
        Parada.objects.create(servicio=servicio, orden=1, lugar=datos["muelle"])


def test_una_parte_va_una_vez_por_servicio_en_la_base(manager, datos):
    a = reserva(datos, "Familia Ríos")
    servicio = armado(manager, [parte(a)])
    existente = servicio.reservas.get()
    with pytest.raises(IntegrityError), transaction.atomic():
        ReservaEnServicio.objects.create(
            servicio=servicio,
            parte_reserva=parte(a),
            cantidad_pasajeros=1,
            parada_subida=existente.parada_subida,
            parada_bajada=existente.parada_bajada,
        )


# Ajustes del contraste


def test_cancelar_una_reserva_de_un_servicio_en_conflicto_se_guarda(
    manager, datos, flota
):
    a = reserva(datos, "Familia Ríos", pasajeros=4)
    b = reserva(datos, "Pareja Gómez", pasajeros=4, destino="otro_hotel")
    servicio = armado(manager, [parte(a), parte(b)])
    asignar(manager, servicio, flota["marta"], flota["combi"])
    # Baja la capacidad del vehículo: el servicio queda en conflicto (RF4.19)
    flota["combi"].capacidad = 3
    flota["combi"].save()
    respuesta = manager.post(
        reverse("reservas:cancelar", args=[a.pk]), {"motivo": "No"}
    )
    assert respuesta.status_code == 302
    assert Reserva.objects.get(pk=a.pk).cancelada


def test_un_conflicto_que_ya_tenia_no_impide_guardar_aunque_cambie(
    manager, datos, flota
):
    a = reserva(datos, "Familia Ríos", pasajeros=4)
    b = reserva(datos, "Pareja Gómez", pasajeros=4, destino="otro_hotel")
    servicio = armado(manager, [parte(a), parte(b)])
    asignar(manager, servicio, flota["marta"], flota["combi"])
    flota["combi"].capacidad = 3
    flota["combi"].save()
    # Sacar una reserva baja el máximo a bordo sin resolver el exceso
    respuesta = modificar(manager, servicio, [parte(a)])
    assert respuesta.status_code == 302


def test_el_exceso_de_capacidad_indica_el_tramo(manager, datos, flota):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos", pasajeros=6))])
    respuesta = asignar(manager, servicio, flota["ruben"], flota["auto"])
    assert any(
        e.startswith("Entre Aeropuerto de prueba y Hotel Bahía Lenga lleva 6")
        for e in errores(respuesta)
    )


def test_no_propone_el_habitual_si_no_esta_libre(manager, datos, flota):
    uno = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    otro = armado(manager, [parte(reserva(datos, "Pareja Gómez", hora="11:00"))])
    asignar(manager, uno, flota["ruben"], flota["combi"])
    asignar(manager, otro, flota["marta"])
    form = manager.get(reverse("despacho:asignar", args=[otro.pk])).context["form"]
    assert form["vehiculo"].value() is None


def test_la_parada_propia_que_cambia_de_hora_sigue_siendo_la_misma(manager, datos):
    a = reserva(datos, "Familia Ríos", hora="10:30")
    servicio = armado(manager, [parte(a)])
    subida = servicio.reservas.get().parada_subida
    assert editar(manager, a, ida_fecha_hora=local("10:45")).status_code == 302
    assert servicio.reservas.get().parada_subida == subida
    assert not Parada.objects.filter(servicio=servicio, retirada__isnull=False).exists()


def test_filtra_reservas_por_chofer(manager, datos, flota):
    a = reserva(datos, "Familia Ríos")
    reserva(datos, "Pareja Gómez")
    servicio = armado(manager, [parte(a)])
    asignar(manager, servicio, flota["marta"], flota["combi"])
    respuesta = manager.get(reverse("reservas:lista"), {"chofer": flota["marta"].pk})
    assert [r.nombre_referencia for r in respuesta.context["reservas"]] == [
        "Familia Ríos"
    ]


def test_disponibilidad_avisa_si_no_hay_nadie_libre(manager, datos, flota):
    flota["auto"].activo = False
    flota["auto"].save()
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    asignar(manager, servicio, flota["marta"], flota["combi"])
    respuesta = manager.get(
        reverse("despacho:disponibilidad"),
        {"dia": DIA.isoformat(), "desde": "10:00", "hasta": "11:00"},
    )
    assert "Ningún vehículo está libre" in respuesta.content.decode()
