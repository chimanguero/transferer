"""Pruebas de CU-04.09 y CU-04.10 (camino principal), de la marca de revisión (RF5.26) y
de la semana y el mes del calendario (CU-04.01, 4). Entrega 1a, tajada 4b.

Datos inventados.
"""

from datetime import timedelta
from decimal import Decimal

import pytest
from django.db import DatabaseError, transaction
from django.urls import reverse
from django.utils import timezone

from tests import test_despacho
from tests.conftest import nuevo_usuario
from tests.test_despacho import (
    DIA,
    armado,
    asignar,
    editar,
    en,
    modificar,
    parte,
    reserva,
)
from transferer.cuentas.models import Rol
from transferer.despacho import publicacion
from transferer.despacho.models import Servicio, Version

pytestmark = pytest.mark.django_db

# Las mismas fixtures que las pruebas del despacho
datos = test_despacho.datos
flota = test_despacho.flota


def url(nombre, dia=DIA):
    return f"{reverse(nombre)}?dia={dia.isoformat()}"


def listo(manager, datos, flota, nombre="Familia Ríos", hora="10:30", chofer="marta"):
    """Un servicio armado y asignado, listo para publicar."""
    h = int(hora[:2])
    servicio = armado(
        manager,
        [parte(reserva(datos, nombre, hora=hora))],
        inicio=f"{h:02d}:00",
        fin=f"{h + 2:02d}:00",
    )
    vehiculo = flota["combi"] if chofer == "marta" else flota["auto"]
    asignar(manager, servicio, flota[chofer], vehiculo)
    servicio.refresh_from_db()
    return servicio


def publicar_dia(manager, dia=DIA):
    return manager.post(url("despacho:publicar", dia))


def cambios(manager, servicios_, accion="publicar", dia=DIA):
    return manager.post(
        url("despacho:cambios", dia),
        {"servicios": [s.pk for s in servicios_], "accion": accion},
    )


# CU-04.09. Publicar el día


def test_el_resumen_separa_lo_que_se_publica_y_lo_que_queda_afuera(
    manager, datos, flota
):
    publicable = listo(manager, datos, flota)
    incompleto = armado(manager, [parte(reserva(datos, "Pareja Méndez"))])
    respuesta = manager.get(url("despacho:publicar"))
    assert respuesta.status_code == 200
    assert respuesta.context["listos"] == [publicable]
    assert respuesta.context["incompletos"] == [incompleto]
    assert not Version.objects.exists()


def test_publicar_genera_la_version_1_con_los_servicios_listos(manager, datos, flota):
    publicable = listo(manager, datos, flota)
    incompleto = armado(manager, [parte(reserva(datos, "Pareja Méndez"))])
    respuesta = publicar_dia(manager)
    assert respuesta.status_code == 302
    version = Version.objects.get()
    assert (version.dia, version.numero) == (DIA, 1)
    assert version.publicada_por.username == "manager"
    assert version.foto(publicable)["chofer"] == "Marta Ibáñez"
    assert version.foto(incompleto) is None
    publicable.refresh_from_db()
    assert publicable.estado == "publicado"
    incompleto.refresh_from_db()
    assert incompleto.estado == "borrador"


def test_el_servicio_en_conflicto_queda_afuera(manager, datos, flota):
    publicable = listo(manager, datos, flota)
    en_conflicto = listo(manager, datos, flota, "Pareja Méndez", "10:30", "ruben")
    # Sin reservas queda en conflicto (RF4.19)
    modificar(manager, en_conflicto, [])
    respuesta = manager.get(url("despacho:publicar"))
    assert respuesta.context["en_conflicto"] == [en_conflicto]
    publicar_dia(manager)
    version = Version.objects.get()
    assert version.foto(publicable) and version.foto(en_conflicto) is None


def test_sin_servicios_listos_no_publica(manager, datos):
    armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    respuesta = publicar_dia(manager)
    assert respuesta.status_code == 200
    assert "Ningún servicio" in respuesta.content.decode()
    assert not Version.objects.exists()


def test_un_dia_sin_servicios_no_se_publica(manager):
    respuesta = manager.get(url("despacho:publicar"))
    assert respuesta.status_code == 302
    assert respuesta.url == url("despacho:dia")


def test_un_dia_publicado_lleva_a_los_cambios(manager, datos, flota):
    listo(manager, datos, flota)
    publicar_dia(manager)
    respuesta = manager.get(url("despacho:publicar"))
    assert respuesta.url == url("despacho:cambios")
    publicar_dia(manager)
    assert Version.objects.count() == 1


def test_un_dia_terminado_no_se_publica(manager, flota):
    antes = timezone.localdate() - timedelta(days=2)
    servicio = Servicio.objects.create(
        inicio_estimado=timezone.now() - timedelta(days=2),
        fin_estimado=timezone.now() - timedelta(days=2) + timedelta(hours=1),
        vehiculo=flota["combi"],
        chofer=flota["marta"],
    )
    assert servicio.dia == antes
    respuesta = publicar_dia(manager, antes)
    assert respuesta.status_code == 302
    assert not Version.objects.exists()


def test_las_advertencias_figuran_y_no_impiden_publicar(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    reserva_ = parte(reserva(datos, "Grupo Andes", hora="15:00")).reserva
    reserva_.monto = None
    reserva_.save()
    respuesta = manager.get(url("despacho:publicar"))
    assert (reserva_, "Cobra la oficina y falta el monto.") in respuesta.context[
        "advertencias"
    ]
    publicar_dia(manager)
    assert Version.objects.get().foto(servicio)


def test_direccion_no_publica(manager, datos, flota):
    listo(manager, datos, flota)
    manager.force_login(nuevo_usuario("direccion", Rol.DIRECCION))
    assert manager.get(url("despacho:publicar")).status_code == 403
    assert manager.post(url("despacho:publicar")).status_code == 403
    assert manager.get(url("despacho:cambios")).status_code == 403
    assert not Version.objects.exists()


# Solo agregado (ADR 0014)


def test_la_base_no_deja_modificar_ni_borrar_una_version(manager, datos, flota):
    listo(manager, datos, flota)
    publicar_dia(manager)
    version = Version.objects.get()
    with pytest.raises(DatabaseError), transaction.atomic():
        Version.objects.filter(pk=version.pk).update(numero=2)
    with pytest.raises(DatabaseError), transaction.atomic():
        Version.objects.filter(pk=version.pk).delete()


# CU-04.10. Publicar los cambios


def test_un_cambio_despues_de_publicar_queda_pendiente(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    dia = manager.get(url("despacho:dia"))
    assert dia.context["pendientes"] == 0
    modificar(
        manager,
        servicio,
        [parte(servicio.reservas.get().parte_reserva.reserva)],
        inicio="10:15",
        fin="12:00",
    )
    dia = manager.get(url("despacho:dia"))
    assert dia.context["pendientes"] == 1
    assert dia.context["servicios"][0].pendiente


def test_los_cambios_muestran_lo_publicado_y_lo_nuevo(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    asignar(manager, servicio, flota["ruben"], flota["combi"])
    respuesta = manager.get(url("despacho:cambios"))
    [pendiente] = respuesta.context["pendientes"]
    assert ("Chofer", "Marta Ibáñez", "Rubén Acosta") in pendiente.diferencias


def test_un_cambio_de_la_reserva_deja_pendiente_su_servicio(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    editar(manager, reserva_de(servicio), observaciones="Silla de ruedas")
    [pendiente] = manager.get(url("despacho:cambios")).context["pendientes"]
    assert pendiente == servicio
    assert (
        "Familia Ríos: observaciones",
        "-",
        "Silla de ruedas",
    ) in pendiente.diferencias


def test_cambiar_la_hora_del_vuelo_deja_pendiente_su_servicio(manager, datos, flota):
    """La hora del vuelo va en la foto de la versión (decisión 436)."""
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    editar(
        manager,
        reserva_de(servicio),
        tipo_traslado="transfer_in",
        ida_vuelo="AR 1234",
        ida_hora_vuelo="10:35",
    )
    [pendiente] = manager.get(url("despacho:cambios")).context["pendientes"]
    assert pendiente == servicio
    assert ("Familia Ríos: hora del vuelo", "-", "10:35") in pendiente.diferencias


def reserva_de(servicio):
    return servicio.reservas.get().parte_reserva.reserva


def test_publicar_los_cambios_genera_una_version_nueva(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    otro = listo(manager, datos, flota, "Pareja Méndez", "15:00", "ruben")
    publicar_dia(manager)
    asignar(manager, servicio, flota["ruben"], flota["auto"])
    asignar(manager, otro, flota["marta"], flota["combi"])
    resumen = cambios(manager, [servicio], accion="resumen")
    assert resumen.status_code == 200
    assert resumen.context["listos"] == [servicio]
    assert resumen.context["listos"][0].notificados == ["Rubén Acosta", "Marta Ibáñez"]
    assert Version.objects.count() == 1
    respuesta = cambios(manager, [servicio])
    assert respuesta.status_code == 302
    version = Version.objects.ultima(DIA)
    assert version.numero == 2
    assert version.foto(servicio)["chofer"] == "Rubén Acosta"
    # El no elegido sigue con lo publicado y pendiente
    assert version.foto(otro)["chofer"] == "Rubén Acosta"
    [pendiente] = manager.get(url("despacho:cambios")).context["pendientes"]
    assert pendiente == otro


def test_un_servicio_armado_despues_de_publicar_queda_pendiente(manager, datos, flota):
    listo(manager, datos, flota)
    publicar_dia(manager)
    nuevo = listo(manager, datos, flota, "Pareja Méndez", "15:00", "ruben")
    [pendiente] = manager.get(url("despacho:cambios")).context["pendientes"]
    assert pendiente == nuevo and pendiente.diferencias == []
    cambios(manager, [nuevo])
    assert Version.objects.ultima(DIA).foto(nuevo)


def test_un_servicio_elegido_en_conflicto_queda_afuera(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    modificar(manager, servicio, [])
    resumen = cambios(manager, [servicio], accion="resumen")
    assert resumen.context["en_conflicto"] == [servicio]
    assert not resumen.context["listos"]
    cambios(manager, [servicio])
    assert Version.objects.count() == 1


def test_sin_elegir_no_publica(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    asignar(manager, servicio, flota["ruben"], flota["auto"])
    respuesta = cambios(manager, [])
    assert respuesta.status_code == 200
    assert Version.objects.count() == 1


def test_sin_publicar_el_dia_los_cambios_llevan_a_publicar(manager, datos, flota):
    listo(manager, datos, flota)
    respuesta = manager.get(url("despacho:cambios"))
    assert respuesta.url == url("despacho:publicar")


def test_en_un_dia_terminado_nada_queda_pendiente(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    asignar(manager, servicio, flota["ruben"], flota["auto"])
    version = Version.objects.get()
    servicio.refresh_from_db()
    assert publicacion.pendiente(servicio, version, terminado=True) is False
    assert publicacion.pendiente(servicio, version) is True


# Marca de revisión (RF5.26)


def test_un_servicio_publicado_que_entra_en_conflicto_queda_en_revision(
    manager, datos, flota
):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    modificar(manager, servicio, [])
    servicio.refresh_from_db()
    assert servicio.en_revision_desde is not None
    # Resuelto, la marca sigue hasta que se publica el arreglo
    modificar(manager, servicio, [parte(reserva(datos, "Pareja Méndez"))])
    servicio.refresh_from_db()
    assert servicio.en_revision_desde is not None
    cambios(manager, [servicio])
    servicio.refresh_from_db()
    assert servicio.en_revision_desde is None


def test_un_servicio_sin_publicar_no_queda_en_revision(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    modificar(manager, servicio, [])
    servicio.refresh_from_db()
    assert servicio.en_revision_desde is None


# Monto a cobrar (decisión 412)


def test_cobra_el_chofer_el_monto_va_en_la_ida(manager, datos):
    r = reserva(datos, "Familia Ríos", sentido="ida_y_vuelta", vuelta="18:00")
    r.quien_cobra = "chofer"
    r.monto = Decimal("50000")
    r.moneda = "CLP"
    r.save()
    ida = armado(manager, [parte(r, "ida")])
    vuelta = armado(manager, [parte(r, "vuelta")], inicio="17:30", fin="19:00")
    en_ida = ida.reservas.get()
    assert (en_ida.monto_a_cobrar, en_ida.moneda_a_cobrar) == (Decimal("50000"), "CLP")
    en_vuelta = vuelta.reservas.get()
    assert (en_vuelta.monto_a_cobrar, en_vuelta.moneda_a_cobrar) == (None, "")


def test_cobra_la_oficina_el_servicio_no_lleva_monto(manager, datos):
    servicio = armado(manager, [parte(reserva(datos, "Familia Ríos"))])
    assert servicio.reservas.get().monto_a_cobrar is None


# CU-04.01, 4. Semana y mes


def test_la_semana_muestra_cada_dia_con_sus_servicios(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    reserva(datos, "Pareja Méndez", hora="15:00")
    respuesta = manager.get(url("despacho:semana"))
    assert respuesta.status_code == 200
    [semana] = respuesta.context["semanas"]
    assert len(semana) == 7
    [celda] = [c for c in semana if c["dia"] == DIA]
    assert celda["servicios"] == [servicio]
    assert celda["sin_cubrir"] == 1


def test_el_mes_muestra_los_destacados_de_cada_dia(manager, datos, flota):
    listo(manager, datos, flota)
    armado(
        manager,
        [parte(reserva(datos, "Pareja Méndez", hora="15:00"))],
        inicio="15:00",
        fin="17:00",
    )
    publicar_dia(manager)
    respuesta = manager.get(url("despacho:mes"))
    assert respuesta.status_code == 200
    celdas = [c for semana in respuesta.context["semanas"] for c in semana]
    [celda] = [c for c in celdas if c["dia"] == DIA and c.get("en_periodo")]
    assert celda["version"].numero == 1
    assert celda["incompletos"] == 1
    assert celda["pendientes"] == 0


def test_direccion_ve_la_semana_y_el_mes(direccion):
    assert direccion.get(url("despacho:semana")).status_code == 200
    assert direccion.get(url("despacho:mes")).status_code == 200


# CU-04.10, 2 y 3E. Los servicios que toca un mismo cambio de una reserva


def ida_y_vuelta(manager, datos, flota):
    r = reserva(datos, "Familia Ríos", sentido="ida_y_vuelta", vuelta="16:00")
    ida = armado(manager, [parte(r, "ida")])
    vuelta = armado(manager, [parte(r, "vuelta")], inicio="15:00", fin="17:00")
    asignar(manager, ida, flota["marta"], flota["combi"])
    asignar(manager, vuelta, flota["ruben"], flota["auto"])
    return r, ida, vuelta


def test_un_cambio_de_la_reserva_publica_sus_servicios_juntos(manager, datos, flota):
    r, ida, vuelta = ida_y_vuelta(manager, datos, flota)
    publicar_dia(manager)
    editar(manager, r, observaciones="Silla de ruedas")
    pendientes = manager.get(url("despacho:cambios")).context["pendientes"]
    assert {s.pk for s in pendientes} == {ida.pk, vuelta.pk}
    cambios(manager, [ida])
    version = Version.objects.ultima(DIA)
    assert version.numero == 2
    for s in (ida, vuelta):
        assert version.foto(s)["reservas"][0]["observaciones"] == "Silla de ruedas"


def test_si_uno_del_grupo_no_se_puede_publicar_no_sale_ninguno(manager, datos, flota):
    r, ida, vuelta = ida_y_vuelta(manager, datos, flota)
    publicar_dia(manager)
    editar(manager, r, observaciones="Silla de ruedas")
    asignar(manager, vuelta)
    resumen = cambios(manager, [ida], accion="resumen")
    assert resumen.context["listos"] == []
    assert resumen.context["por_grupo"] == [ida]
    cambios(manager, [ida])
    assert Version.objects.count() == 1


def test_la_ida_y_la_vuelta_de_dias_distintos_se_publican_cada_una_con_su_dia(
    manager, datos, flota
):
    """Se publican juntas solo si son del mismo día (decisión 413)."""
    lunes = DIA + timedelta(days=-DIA.weekday() % 7)
    viernes = lunes + timedelta(days=4)
    r = reserva(datos, "Familia Ríos", sentido="ida_y_vuelta")
    for cual, hora, dia in (("ida", "10:30", lunes), ("vuelta", "16:00", viernes)):
        p = parte(r, cual)
        p.fecha_hora = en(hora, dia)
        p.save()
    ida = armado(manager, [parte(r, "ida")], dia=lunes)
    vuelta = armado(
        manager, [parte(r, "vuelta")], inicio="15:00", fin="17:00", dia=viernes
    )
    asignar(manager, ida, flota["marta"], flota["combi"])
    asignar(manager, vuelta, flota["ruben"], flota["auto"])
    publicar_dia(manager, lunes)
    publicar_dia(manager, viernes)
    editar(manager, r, observaciones="Silla de ruedas")
    # El viernes deja de estar listo: con la regla entre días bloquearía al lunes
    asignar(manager, vuelta)

    pendientes = manager.get(url("despacho:cambios", lunes)).context["pendientes"]
    assert [s.pk for s in pendientes] == [ida.pk]
    cambios(manager, [ida], dia=lunes)
    del_lunes = Version.objects.ultima(lunes)
    assert del_lunes.numero == 2
    assert del_lunes.foto(ida)["reservas"][0]["observaciones"] == "Silla de ruedas"

    assert Version.objects.ultima(viernes).numero == 1
    pendientes = manager.get(url("despacho:cambios", viernes)).context["pendientes"]
    assert [s.pk for s in pendientes] == [vuelta.pk]


def test_un_conflicto_que_viene_del_catalogo_pone_la_marca(manager, datos, flota):
    servicio = listo(manager, datos, flota)
    publicar_dia(manager)
    combi = flota["combi"]
    combi.capacidad = 2
    combi.save()
    manager.get(url("despacho:dia"))
    servicio.refresh_from_db()
    assert servicio.en_revision_desde is not None
    combi.capacidad = 15
    combi.save()
    manager.get(url("despacho:dia"))
    servicio.refresh_from_db()
    assert servicio.en_revision_desde is None
