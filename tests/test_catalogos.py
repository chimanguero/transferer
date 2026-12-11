"""Pruebas de CU-02, catálogos. Datos inventados (R24)."""

from datetime import datetime, timedelta

import pytest
from django.contrib.gis.geos import Point
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.urls import reverse
from django.utils import timezone

from transferer.catalogos.models import (
    Cliente,
    Contacto,
    Lugar,
    PeriodoNoDisponible,
    Proveedor,
    Vehiculo,
)
from transferer.configuracion.models import ElementoLista

pytestmark = pytest.mark.django_db


def elemento(lista, nombre):
    return ElementoLista.objects.get(lista=lista, nombre=nombre)


def hotel():
    return elemento(ElementoLista.Lista.TIPO_LUGAR, "Hotel")


def combi():
    return elemento(ElementoLista.Lista.CATEGORIA_VEHICULO, "Combi")


def nuevo_cliente(nombre="Agencia Faro Austral", **datos):
    return Cliente.objects.create(
        nombre=nombre, tipo=datos.pop("tipo", Cliente.Tipo.AGENCIA), **datos
    )


def nuevo_vehiculo(patente="AA 100 ZZ", **datos):
    return Vehiculo.objects.create(
        patente=patente, categoria=combi(), capacidad=15, **datos
    )


def nuevo_lugar(nombre="Hotel Bahía Lenga", pais="AR"):
    return Lugar.objects.create(
        nombre=nombre,
        tipo=hotel(),
        pais=pais,
        ubicacion=Point(-68.30, -54.80, srid=4326),
    )


def mensajes(respuesta):
    return [str(m) for m in respuesta.context["messages"]]


# Listas configurables (CU-10.04): contenido inicial genérico


def test_las_listas_traen_valores_iniciales():
    tipos = ElementoLista.objects.filter(lista=ElementoLista.Lista.TIPO_LUGAR)
    categorias = ElementoLista.objects.filter(
        lista=ElementoLista.Lista.CATEGORIA_VEHICULO
    )
    assert {"Aeropuerto", "Muelle", "Hotel", "Centro de esquí", "Ciudad"} <= set(
        tipos.values_list("nombre", flat=True)
    )
    assert {"Auto", "Camioneta", "Combi", "Minibús"} <= set(
        categorias.values_list("nombre", flat=True)
    )


def test_un_elemento_no_se_repite_en_su_lista():
    with pytest.raises(IntegrityError):
        ElementoLista.objects.create(
            lista=ElementoLista.Lista.TIPO_LUGAR, nombre="Hotel"
        )


# Reglas que guarda la base (modelo de datos, módulo 2)


@pytest.mark.parametrize(
    "crear",
    [
        lambda: Cliente.objects.create(nombre="Otro", tipo="crucero"),
        lambda: Lugar.objects.create(
            nombre="Lugar",
            tipo=hotel(),
            pais="UY",
            ubicacion=Point(-68, -54, srid=4326),
        ),
        lambda: Vehiculo.objects.create(
            patente="AB 123 CD", categoria=combi(), capacidad=0
        ),
    ],
    ids=["tipo de cliente", "país", "capacidad"],
)
def test_la_base_rechaza_valores_fuera_de_regla(crear):
    with pytest.raises(IntegrityError):
        crear()


def test_la_patente_no_se_repite_aunque_este_desactivado():
    nuevo_vehiculo(activo=False)
    with pytest.raises(IntegrityError):
        nuevo_vehiculo()


def test_el_periodo_termina_despues_de_empezar():
    vehiculo = nuevo_vehiculo()
    ahora = timezone.now()
    with pytest.raises(IntegrityError):
        PeriodoNoDisponible.objects.create(vehiculo=vehiculo, desde=ahora, hasta=ahora)


def test_un_registro_en_uso_no_se_borra_en_la_base():
    cliente = nuevo_cliente()
    Contacto.objects.create(nombre="Lucía Paz", telefono="0000 400100", cliente=cliente)
    with pytest.raises(ProtectedError), transaction.atomic():
        cliente.delete()
    assert Cliente.objects.filter(pk=cliente.pk).exists()


# Alta, modificación y datos que faltan


def test_alta_de_cliente(manager):
    respuesta = manager.post(
        reverse("catalogos:cliente_nuevo"),
        {"nombre": "Hotel Mirador Austral", "tipo": "hotel", "telefono": "0000 430000"},
    )
    assert respuesta.status_code == 302
    assert Cliente.objects.get(nombre="Hotel Mirador Austral").activo


@pytest.mark.parametrize(
    ("catalogo", "datos", "falta"),
    [
        ("cliente", {"tipo": "hotel"}, "nombre"),
        ("cliente", {"nombre": "Sin tipo"}, "tipo"),
        ("contacto", {"nombre": "Sin teléfono"}, "telefono"),
        ("proveedor", {"telefono": "0000 1"}, "nombre"),
        ("lugar", {"nombre": "Sin ubicación", "pais": "AR"}, "latitud"),
        ("vehiculo", {"patente": "AC 200 BB", "capacidad": 10}, "categoria"),
    ],
)
def test_sin_un_dato_obligatorio_no_guarda_e_indica_el_dato(
    manager, catalogo, datos, falta
):
    respuesta = manager.post(reverse(f"catalogos:{catalogo}_nuevo"), datos)
    assert respuesta.status_code == 200
    assert falta in respuesta.context["form"].errors


def test_capacidad_cero_no_guarda(manager):
    respuesta = manager.post(
        reverse("catalogos:vehiculo_nuevo"),
        {"patente": "AC 200 BB", "categoria": combi().pk, "capacidad": 0},
    )
    assert respuesta.context["form"].errors["capacidad"] == ["Tiene que ser 1 o más."]


def test_patente_repetida_no_guarda_e_indica_el_dato(manager):
    nuevo_vehiculo(activo=False)
    respuesta = manager.post(
        reverse("catalogos:vehiculo_nuevo"),
        {"patente": "aa  100 zz", "categoria": combi().pk, "capacidad": 12},
    )
    assert "patente" in respuesta.context["form"].errors


def test_lugar_con_su_ubicacion(manager):
    manager.post(
        reverse("catalogos:lugar_nuevo"),
        {
            "nombre": "Muelle Comercial",
            "tipo": elemento(ElementoLista.Lista.TIPO_LUGAR, "Muelle").pk,
            "pais": "AR",
            "latitud": "-54.8068",
            "longitud": "-68.3030",
        },
    )
    lugar = Lugar.objects.get(nombre="Muelle Comercial")
    assert lugar.ubicacion.y == pytest.approx(-54.8068)
    assert lugar.ubicacion.x == pytest.approx(-68.3030)


def test_latitud_fuera_de_rango_no_guarda(manager):
    respuesta = manager.post(
        reverse("catalogos:lugar_nuevo"),
        {
            "nombre": "Mal",
            "tipo": hotel().pk,
            "pais": "AR",
            "latitud": "-95",
            "longitud": "-68",
        },
    )
    assert "latitud" in respuesta.context["form"].errors


def test_modificacion(manager):
    proveedor = Proveedor.objects.create(nombre="Remises del Canal")
    manager.post(
        reverse("catalogos:proveedor_editar", args=[proveedor.pk]),
        {"nombre": "Remises del Canal SRL", "telefono": "0000 555000"},
    )
    proveedor.refresh_from_db()
    assert proveedor.nombre == "Remises del Canal SRL"


def test_un_desactivado_no_se_ofrece_al_elegir_su_categoria(manager):
    categoria = combi()
    categoria.activo = False
    categoria.save()
    respuesta = manager.get(reverse("catalogos:vehiculo_nuevo"))
    assert categoria not in respuesta.context["form"].fields["categoria"].queryset


# Nombre repetido: advierte y deja guardar


def test_nombre_repetido_advierte_y_guarda(manager):
    nuevo_cliente("Agencia Faro Austral")
    respuesta = manager.post(
        reverse("catalogos:cliente_nuevo"),
        {"nombre": "agencia faro austral", "tipo": "agencia"},
        follow=True,
    )
    assert Cliente.objects.filter(nombre__iexact="agencia faro austral").count() == 2
    assert any("mismo nombre" in m for m in mensajes(respuesta))


# Desactivar y volver a activar


def test_desactivar_y_activar(manager):
    cliente = nuevo_cliente()
    manager.post(reverse("catalogos:cliente_desactivar", args=[cliente.pk]))
    cliente.refresh_from_db()
    assert not cliente.activo
    manager.post(reverse("catalogos:cliente_activar", args=[cliente.pk]))
    cliente.refresh_from_db()
    assert cliente.activo


def test_la_busqueda_muestra_los_activos_y_a_pedido_los_desactivados(manager):
    nuevo_cliente("Hotel Costa Canal")
    nuevo_cliente("Hostería Viento Sur", activo=False)
    lista = reverse("catalogos:cliente_lista")
    activos = manager.get(lista).context["registros"]
    todos = manager.get(lista, {"desactivados": "1"}).context["registros"]
    assert [c.nombre for c in activos] == ["Hotel Costa Canal"]
    assert {c.nombre for c in todos} == {"Hotel Costa Canal", "Hostería Viento Sur"}
    assert "Desactivado" in manager.get(lista, {"desactivados": "1"}).content.decode()


# Borrado


def test_un_registro_sin_uso_se_borra(manager):
    lugar = nuevo_lugar()
    manager.post(reverse("catalogos:lugar_borrar", args=[lugar.pk]))
    assert not Lugar.objects.filter(pk=lugar.pk).exists()


def test_un_registro_en_uso_no_se_borra_y_se_ofrece_desactivar(manager):
    vehiculo = nuevo_vehiculo()
    PeriodoNoDisponible.objects.create(
        vehiculo=vehiculo,
        desde=timezone.now(),
        hasta=timezone.now() + timedelta(days=1),
    )
    respuesta = manager.post(
        reverse("catalogos:vehiculo_borrar", args=[vehiculo.pk]), follow=True
    )
    assert Vehiculo.objects.filter(pk=vehiculo.pk).exists()
    assert any("desactivar" in m for m in mensajes(respuesta))


# Búsqueda (CU-02.07)


@pytest.mark.parametrize(
    ("catalogo", "texto", "esperado"),
    [
        ("cliente", "faro", "Agencia Faro Austral"),
        ("cliente", "30-71234567-0", "Agencia Faro Austral"),
        ("cliente", "HOSTERIA", "Hostería Viento Sur"),
        ("vehiculo", "100 zz", "AA 100 ZZ"),
        ("lugar", "chile", "Terminal de Punta Arenas"),
        ("lugar", "lenga", "Hotel Bahía Lenga"),
        ("contacto", "400100", "Lucía Paz"),
        ("proveedor", "555", "Remises del Canal"),
    ],
)
def test_busqueda(manager, catalogo, texto, esperado):
    nuevo_cliente(documento="30-71234567-0")
    nuevo_cliente("Hostería Viento Sur", tipo=Cliente.Tipo.HOTEL)
    nuevo_vehiculo()
    nuevo_lugar()
    nuevo_lugar("Terminal de Punta Arenas", pais="CL")
    Contacto.objects.create(nombre="Lucía Paz", telefono="0000 400100")
    Proveedor.objects.create(nombre="Remises del Canal", telefono="0000 555000")
    respuesta = manager.get(reverse(f"catalogos:{catalogo}_lista"), {"q": texto})
    assert [str(r) for r in respuesta.context["registros"]] == [esperado]


def test_filtros(manager):
    agencia = nuevo_cliente()
    nuevo_cliente("Hotel Costa Canal", tipo=Cliente.Tipo.HOTEL)
    Contacto.objects.create(nombre="Lucía Paz", telefono="1", cliente=agencia)
    Contacto.objects.create(nombre="Tomás Ruiz", telefono="2")

    def nombres(catalogo, **filtro):
        respuesta = manager.get(reverse(f"catalogos:{catalogo}_lista"), filtro)
        return [str(r) for r in respuesta.context["registros"]]

    assert nombres("cliente", tipo="hotel") == ["Hotel Costa Canal"]
    assert nombres("contacto", cliente=agencia.pk) == ["Lucía Paz"]
    nuevo_vehiculo()
    Vehiculo.objects.create(
        patente="AD 300 CC",
        categoria=elemento(ElementoLista.Lista.CATEGORIA_VEHICULO, "Auto"),
        capacidad=4,
    )
    assert nombres("vehiculo", categoria=combi().pk) == ["AA 100 ZZ"]
    nuevo_lugar()
    assert nombres("lugar", tipo=hotel().pk) == ["Hotel Bahía Lenga"]


def test_los_contactos_del_cliente_van_primero():
    agencia = nuevo_cliente()
    Contacto.objects.create(nombre="Ana Ajena", telefono="1")
    Contacto.objects.create(nombre="Zoe del Cliente", telefono="2", cliente=agencia)
    assert [c.nombre for c in Contacto.objects.para_cliente(agencia)] == [
        "Zoe del Cliente",
        "Ana Ajena",
    ]


# Períodos no disponibles (CU-02.06)


def test_periodo_no_disponible_desde_el_vehiculo(manager):
    vehiculo = nuevo_vehiculo()
    manager.post(
        reverse("catalogos:periodo_nuevo", args=[vehiculo.pk]),
        {
            "desde": "2027-01-10T08:00",
            "hasta": "2027-01-12T18:00",
            "motivo": "Mantenimiento",
        },
    )
    periodo = vehiculo.periodos.get()
    assert timezone.localtime(periodo.desde).replace(tzinfo=None) == datetime(
        2027, 1, 10, 8
    )
    assert periodo.motivo == "Mantenimiento"


def test_periodo_con_fin_anterior_no_guarda(manager):
    vehiculo = nuevo_vehiculo()
    respuesta = manager.post(
        reverse("catalogos:periodo_nuevo", args=[vehiculo.pk]),
        {"desde": "2027-01-12T08:00", "hasta": "2027-01-10T08:00"},
    )
    assert "hasta" in respuesta.context["form"].errors
    assert not vehiculo.periodos.exists()


def test_varios_periodos_se_cambian_y_se_borran(manager):
    vehiculo = nuevo_vehiculo()
    inicio = timezone.now()
    primero = PeriodoNoDisponible.objects.create(
        vehiculo=vehiculo, desde=inicio, hasta=inicio + timedelta(hours=2)
    )
    PeriodoNoDisponible.objects.create(
        vehiculo=vehiculo,
        desde=inicio + timedelta(days=3),
        hasta=inicio + timedelta(days=4),
    )
    manager.post(
        reverse("catalogos:periodo_editar", args=[primero.pk]),
        {
            "desde": "2027-02-01T08:00",
            "hasta": "2027-02-01T20:00",
            "motivo": "Cubiertas",
        },
    )
    primero.refresh_from_db()
    assert primero.motivo == "Cubiertas"
    manager.post(reverse("catalogos:periodo_borrar", args=[primero.pk]))
    assert vehiculo.periodos.count() == 1


# Permisos: Dirección solo consulta


def test_sin_ingresar_va_al_ingreso(client):
    respuesta = client.get(reverse("catalogos:cliente_lista"))
    assert respuesta.status_code == 302
    assert respuesta.url.startswith(reverse("account_login"))


def test_direccion_busca_y_consulta(direccion):
    cliente = nuevo_cliente()
    assert direccion.get(reverse("catalogos:cliente_lista")).status_code == 200
    assert (
        direccion.get(
            reverse("catalogos:cliente_detalle", args=[cliente.pk])
        ).status_code
        == 200
    )


@pytest.mark.parametrize(
    "accion", ["nuevo", "editar", "desactivar", "activar", "borrar"]
)
def test_direccion_no_cambia_nada(direccion, accion):
    cliente = nuevo_cliente()
    args = [] if accion == "nuevo" else [cliente.pk]
    respuesta = direccion.post(
        reverse(f"catalogos:cliente_{accion}", args=args),
        {"nombre": "X", "tipo": "hotel"},
    )
    assert respuesta.status_code == 403
    cliente.refresh_from_db()
    assert cliente.nombre == "Agencia Faro Austral"
    assert cliente.activo


def test_direccion_no_ve_los_botones_de_cambio(direccion):
    cliente = nuevo_cliente()
    html = direccion.get(
        reverse("catalogos:cliente_detalle", args=[cliente.pk])
    ).content.decode()
    assert reverse("catalogos:cliente_editar", args=[cliente.pk]) not in html


def test_un_registro_relacionado_desactivado_se_muestra_marcado(manager):
    cliente = nuevo_cliente(activo=False)
    contacto = Contacto.objects.create(
        nombre="Lucía Paz", telefono="1", cliente=cliente
    )
    detalle = manager.get(reverse("catalogos:contacto_detalle", args=[contacto.pk]))
    lista = manager.get(reverse("catalogos:contacto_lista"))
    for respuesta in (detalle, lista):
        assert "Agencia Faro Austral (desactivado)" in respuesta.content.decode()
