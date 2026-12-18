"""Pruebas de CU-01.03, 01.04, 01.06 y 01.07: roles, usuarios, choferes y contraseñas.

El segundo paso, las sesiones y el bloqueo (CU-01.01, 01.02, 01.05 y 01.08) van en la
tajada 2b. Datos inventados (R24).
"""

import pytest
from django.contrib import admin
from django.contrib.admin.sites import AdminSite
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import RequestFactory
from django.urls import reverse

from tests.conftest import dar_llave, nuevo_usuario
from transferer.catalogos.models import Vehiculo
from transferer.configuracion.models import ElementoLista
from transferer.cuentas.admin import UsuarioAdmin
from transferer.cuentas.models import Chofer, Rol, Usuario

pytestmark = pytest.mark.django_db


def nuevo_vehiculo(patente="AA 100 ZZ", activo=True):
    categoria = ElementoLista.objects.get(
        lista=ElementoLista.Lista.CATEGORIA_VEHICULO, nombre="Combi"
    )
    return Vehiculo.objects.create(
        patente=patente, categoria=categoria, capacidad=15, activo=activo
    )


def nuevo_chofer(nombre="Marta", apellido="Ibáñez", **datos):
    return Chofer.objects.crear(
        nombre=nombre,
        apellido=apellido,
        telefono=datos.pop("telefono", "0000 15 1"),
        **datos,
    )


def mensajes(respuesta):
    return [str(m) for m in respuesta.context["messages"]]


# Roles fijos (RF1.8, CU-01.06)


@pytest.mark.parametrize(
    ("rol", "permiso", "tiene"),
    [
        (Rol.MANAGER, "catalogos.change_cliente", True),
        (Rol.MANAGER, "cuentas.add_chofer", True),
        (Rol.MANAGER, "cuentas.restablecer_contrasena", True),
        (Rol.MANAGER, "cuentas.add_usuario", False),
        (Rol.DIRECCION, "catalogos.view_cliente", True),
        (Rol.DIRECCION, "catalogos.change_cliente", False),
        (Rol.DIRECCION, "cuentas.view_chofer", True),
        (Rol.DIRECCION, "cuentas.change_chofer", False),
        (Rol.DIRECCION, "cuentas.restablecer_contrasena", False),
        (Rol.ADMINISTRADOR, "cuentas.add_usuario", True),
        (Rol.ADMINISTRADOR, "catalogos.change_cliente", True),
    ],
)
def test_los_permisos_salen_del_rol(rol, permiso, tiene):
    assert nuevo_usuario("alguien", rol).has_perm(permiso) is tiene


def test_un_usuario_desactivado_no_tiene_permisos():
    usuario = nuevo_usuario("manager", Rol.MANAGER, is_active=False)
    assert not usuario.has_perm("catalogos.view_cliente")


def test_un_permiso_suelto_no_suma():
    from django.contrib.auth.models import Permission

    usuario = nuevo_usuario("direccion", Rol.DIRECCION)
    usuario.user_permissions.add(Permission.objects.get(codename="change_cliente"))
    usuario = Usuario.objects.get(pk=usuario.pk)
    assert not usuario.has_perm("catalogos.change_cliente")


def test_solo_el_administrador_entra_al_panel():
    assert nuevo_usuario("admin", Rol.ADMINISTRADOR).is_staff
    assert not nuevo_usuario("manager", Rol.MANAGER).is_staff


def test_el_rol_esta_en_la_lista():
    with pytest.raises(IntegrityError):
        nuevo_usuario("raro", "supervisor")


# Choferes (CU-01.07)


def test_el_chofer_no_tiene_usuario_ni_contrasena():
    chofer = nuevo_chofer()
    usuario = chofer.usuario
    assert usuario.rol == Rol.CHOFER
    assert usuario.username is None
    assert not usuario.has_usable_password()
    assert chofer.pin is None


def test_un_usuario_de_la_web_tiene_nombre_de_usuario():
    with pytest.raises(IntegrityError):
        Usuario.objects.create(rol=Rol.MANAGER, nombre="Sin", apellido="Usuario")


def test_un_chofer_no_tiene_nombre_de_usuario():
    with pytest.raises(IntegrityError):
        Usuario.objects.create(
            rol=Rol.CHOFER, username="chofer", nombre="Con", apellido="Usuario"
        )


def test_el_chofer_no_ingresa_a_la_web():
    from transferer.cuentas.backends import RolBackend

    usuario = nuevo_chofer().usuario
    usuario.set_password("una-clave-cualquiera")
    assert not RolBackend().user_can_authenticate(usuario)
    assert not usuario.has_perm("catalogos.view_cliente")


def test_alta_de_chofer(manager):
    vehiculo = nuevo_vehiculo()
    respuesta = manager.post(
        reverse("cuentas:chofer_nuevo"),
        {
            "nombre": "Diego",
            "apellido": "Ferraro",
            "telefono": "0000 15 2",
            "vehiculo_habitual": vehiculo.pk,
        },
    )
    assert respuesta.status_code == 302
    chofer = Chofer.objects.get(usuario__apellido="Ferraro")
    assert chofer.vehiculo_habitual == vehiculo
    assert chofer.usuario.is_active


@pytest.mark.parametrize("falta", ["nombre", "apellido", "telefono"])
def test_sin_un_dato_del_chofer_no_guarda(manager, falta):
    datos = {"nombre": "Diego", "apellido": "Ferraro", "telefono": "0000 15 2"}
    datos.pop(falta)
    respuesta = manager.post(reverse("cuentas:chofer_nuevo"), datos)
    assert falta in respuesta.context["form"].errors
    assert not Chofer.objects.exists()


def test_el_vehiculo_habitual_es_optativo_y_solo_de_los_activos(manager):
    activo = nuevo_vehiculo()
    desactivado = nuevo_vehiculo("AB 200 YY", activo=False)
    opciones = (
        manager.get(reverse("cuentas:chofer_nuevo"))
        .context["form"]
        .fields["vehiculo_habitual"]
    )
    assert not opciones.required
    assert activo in opciones.queryset
    assert desactivado not in opciones.queryset


def test_modificacion_de_chofer(manager):
    chofer = nuevo_chofer()
    manager.post(
        reverse("cuentas:chofer_editar", args=[chofer.pk]),
        {"nombre": "Marta", "apellido": "Ibáñez Sosa", "telefono": "0000 15 9"},
    )
    chofer.refresh_from_db()
    assert chofer.usuario.apellido == "Ibáñez Sosa"
    assert chofer.telefono == "0000 15 9"


def test_desactivar_y_activar_chofer(manager):
    chofer = nuevo_chofer()
    manager.post(reverse("cuentas:chofer_desactivar", args=[chofer.pk]))
    chofer.usuario.refresh_from_db()
    assert not chofer.usuario.is_active
    lista = manager.get(reverse("cuentas:chofer_lista")).context["registros"]
    assert chofer not in lista
    manager.post(reverse("cuentas:chofer_activar", args=[chofer.pk]))
    chofer.usuario.refresh_from_db()
    assert chofer.usuario.is_active


def test_un_chofer_no_se_borra():
    with pytest.raises(Exception):  # noqa: B017
        reverse("cuentas:chofer_borrar", args=["00000000-0000-0000-0000-000000000000"])


def test_busqueda_de_choferes(manager):
    nuevo_chofer()
    nuevo_chofer("Diego", "Ferraro")
    respuesta = manager.get(reverse("cuentas:chofer_lista"), {"q": "ibanez"})
    assert [str(c) for c in respuesta.context["registros"]] == ["Marta Ibáñez"]


def test_el_detalle_muestra_si_eligio_el_pin(manager):
    chofer = nuevo_chofer()
    html = manager.get(
        reverse("cuentas:chofer_detalle", args=[chofer.pk])
    ).content.decode()
    assert "Todavía no eligió su PIN" in html
    assert "0000 15 1" in html


def test_el_pin_no_se_carga_desde_la_web(manager):
    campos = manager.get(reverse("cuentas:chofer_nuevo")).context["form"].fields
    assert "pin" not in campos


def test_direccion_consulta_choferes_y_no_los_cambia(direccion):
    chofer = nuevo_chofer()
    assert direccion.get(reverse("cuentas:chofer_lista")).status_code == 200
    assert (
        direccion.get(reverse("cuentas:chofer_detalle", args=[chofer.pk])).status_code
        == 200
    )
    for nombre, args in [
        ("chofer_nuevo", []),
        ("chofer_editar", [chofer.pk]),
        ("chofer_desactivar", [chofer.pk]),
    ]:
        assert (
            direccion.post(reverse(f"cuentas:{nombre}", args=args)).status_code == 403
        )


# Contraseña provisional y cambio propio (CU-01.03)


def test_con_contrasena_provisional_pide_cambiarla(client):
    usuario = nuevo_usuario("nueva", Rol.MANAGER, contrasena_provisional=True)
    client.force_login(usuario)
    respuesta = client.get(reverse("catalogos:cliente_lista"))
    assert respuesta.status_code == 302
    assert respuesta.url == reverse("cuentas:contrasena")


def test_cambiar_la_contrasena_propia(client):
    usuario = nuevo_usuario("nueva", Rol.MANAGER, contrasena_provisional=True)
    client.force_login(usuario)
    respuesta = client.post(
        reverse("cuentas:contrasena"),
        {
            "old_password": "clave-de-prueba-larga",
            "new_password1": "otra-clave-bien-larga-2027",
            "new_password2": "otra-clave-bien-larga-2027",
        },
    )
    assert respuesta.status_code == 302
    usuario.refresh_from_db()
    assert usuario.check_password("otra-clave-bien-larga-2027")
    assert not usuario.contrasena_provisional
    assert client.get(reverse("catalogos:cliente_lista")).status_code == 200


def test_la_contrasena_nueva_cumple_las_reglas(client):
    usuario = nuevo_usuario("nueva", Rol.MANAGER)
    client.force_login(usuario)
    respuesta = client.post(
        reverse("cuentas:contrasena"),
        {
            "old_password": "clave-de-prueba-larga",
            "new_password1": "1234",
            "new_password2": "1234",
        },
    )
    assert "new_password2" in respuesta.context["form"].errors


@pytest.mark.parametrize(
    "clave, valida",
    [
        ("panchito22", True),  # común, pero con letras, números y 8 o más
        ("nueva2026", True),  # parecida al usuario
        ("abc12345", True),
        ("abc1234", False),  # corta
        ("panchitos", False),  # sin números
        ("12345678", False),  # sin letras
    ],
)
def test_la_contrasena_pide_8_caracteres_con_letras_y_numeros(client, clave, valida):
    usuario = nuevo_usuario("nueva", Rol.MANAGER)
    client.force_login(usuario)
    client.post(
        reverse("cuentas:contrasena"),
        {
            "old_password": "clave-de-prueba-larga",
            "new_password1": clave,
            "new_password2": clave,
        },
    )
    usuario.refresh_from_db()
    assert usuario.check_password(clave) is valida


def test_cambiar_la_contrasena_cierra_las_otras_sesiones(client):
    from django.test import Client

    usuario = nuevo_usuario("nueva", Rol.MANAGER)
    otro_equipo = Client()
    otro_equipo.force_login(usuario)
    client.force_login(usuario)
    client.post(
        reverse("cuentas:contrasena"),
        {
            "old_password": "clave-de-prueba-larga",
            "new_password1": "otra-clave-bien-larga-2027",
            "new_password2": "otra-clave-bien-larga-2027",
        },
    )
    assert client.get(reverse("catalogos:cliente_lista")).status_code == 200
    assert otro_equipo.get(reverse("catalogos:cliente_lista")).status_code == 302


# Restablecer la contraseña de un usuario (CU-01.04)


def test_la_manager_restablece_la_contrasena_de_direccion(manager):
    duenio = nuevo_usuario("duenio", Rol.DIRECCION)
    respuesta = manager.post(
        reverse("cuentas:usuario_restablecer", args=[duenio.pk]), follow=True
    )
    provisional = respuesta.context["provisionales"][0][1]
    assert "no-store" in respuesta["Cache-Control"]
    duenio.refresh_from_db()
    assert duenio.check_password(provisional)
    assert duenio.contrasena_provisional
    assert provisional in respuesta.content.decode()


def test_la_manager_no_restablece_la_del_administrador(manager):
    admin_ = nuevo_usuario("admin2", Rol.ADMINISTRADOR)
    respuesta = manager.post(reverse("cuentas:usuario_restablecer", args=[admin_.pk]))
    assert respuesta.status_code == 404


def test_el_administrador_restablece_la_de_otro_administrador(administrador):
    otro = nuevo_usuario("admin2", Rol.ADMINISTRADOR)
    respuesta = administrador.post(
        reverse("cuentas:usuario_restablecer", args=[otro.pk])
    )
    assert respuesta.status_code == 200


def test_direccion_no_restablece_contrasenas(direccion):
    otra = nuevo_usuario("manager2", Rol.MANAGER)
    respuesta = direccion.post(reverse("cuentas:usuario_restablecer", args=[otra.pk]))
    assert respuesta.status_code == 403


def test_restablecer_cierra_sus_sesiones(manager):
    from django.test import Client

    duenio = nuevo_usuario("duenio", Rol.DIRECCION)
    equipo_del_duenio = Client()
    equipo_del_duenio.force_login(duenio)
    manager.post(reverse("cuentas:usuario_restablecer", args=[duenio.pk]))
    assert equipo_del_duenio.get(reverse("catalogos:cliente_lista")).status_code == 302


def test_la_lista_de_usuarios_no_incluye_choferes(manager):
    nuevo_chofer()
    nuevo_usuario("duenio", Rol.DIRECCION)
    registros = manager.get(reverse("cuentas:usuario_lista")).context["registros"]
    assert {u.rol for u in registros} <= {Rol.MANAGER, Rol.DIRECCION}


# Usuarios en el panel de administración (CU-01.06)


def _admin_request(usuario):
    request = RequestFactory().post("/admin/")
    request.user = usuario
    request.session = {}
    request._messages = type("M", (), {"add": lambda *a, **k: None})()
    return request


def test_el_alta_en_el_panel_muestra_la_provisional_una_vez(administrador):
    respuesta = administrador.post(
        reverse("admin:cuentas_usuario_add"),
        {
            "username": "nueva",
            "nombre": "Ana",
            "apellido": "Paz",
            "rol": Rol.MANAGER,
            "is_active": "on",
        },
    )
    usuario = Usuario.objects.get(username="nueva")
    provisional = respuesta.context["provisionales"][0][1]
    assert usuario.check_password(provisional)
    assert usuario.contrasena_provisional
    assert "no-store" in respuesta["Cache-Control"]
    # Ni en la cookie de mensajes ni en la sesión
    assert provisional not in str(respuesta.cookies)
    assert provisional not in str(dict(administrador.session))


def test_la_accion_del_panel_restablece_sin_mensajes(administrador):
    duenio = nuevo_usuario("duenio", Rol.DIRECCION)
    respuesta = administrador.post(
        reverse("admin:cuentas_usuario_changelist"),
        {"action": "restablecer_contrasena", "_selected_action": [duenio.pk]},
    )
    provisional = respuesta.context["provisionales"][0][1]
    duenio.refresh_from_db()
    assert duenio.check_password(provisional)
    assert provisional not in str(respuesta.cookies)


@pytest.mark.parametrize("rol", [Rol.DIRECCION, Rol.MANAGER])
def test_un_ex_administrador_no_conserva_permisos(client, rol):
    usuario = Usuario.objects.create_superuser("inicial", None, "clave-de-prueba-larga")
    dar_llave(usuario)
    assert usuario.has_perm("cuentas.add_usuario")
    usuario.rol = rol
    usuario.save()
    usuario = Usuario.objects.get(pk=usuario.pk)
    assert not usuario.is_superuser
    assert not usuario.has_perm("cuentas.add_usuario")
    client.force_login(usuario)
    assert client.get(reverse("admin:index")).status_code == 302
    if rol == Rol.DIRECCION:
        assert client.post(reverse("catalogos:cliente_nuevo")).status_code == 403


def test_el_panel_no_borra_usuarios():
    administrador = nuevo_usuario("admin", Rol.ADMINISTRADOR)
    modelo_admin = UsuarioAdmin(Usuario, AdminSite())
    assert not modelo_admin.has_delete_permission(_admin_request(administrador))


def test_no_se_desactiva_el_ultimo_administrador():
    unico = nuevo_usuario("admin", Rol.ADMINISTRADOR)
    unico.is_active = False
    with pytest.raises(ValidationError):
        unico.full_clean()


def test_el_administrador_no_se_desactiva_a_si_mismo():
    yo = nuevo_usuario("admin", Rol.ADMINISTRADOR)
    nuevo_usuario("admin2", Rol.ADMINISTRADOR)
    modelo_admin = UsuarioAdmin(Usuario, AdminSite())
    formulario = modelo_admin.get_form(_admin_request(yo), yo)(
        instance=yo,
        data={
            "username": "admin",
            "nombre": "Admin",
            "apellido": "Prueba",
            "rol": Rol.ADMINISTRADOR,
            "is_active": False,
        },
    )
    formulario.usuario_que_edita = yo
    assert not formulario.is_valid()


def test_los_choferes_no_aparecen_en_el_panel_de_usuarios():
    administrador = nuevo_usuario("admin", Rol.ADMINISTRADOR)
    nuevo_chofer()
    modelo_admin = UsuarioAdmin(Usuario, AdminSite())
    roles = set(
        modelo_admin.get_queryset(_admin_request(administrador)).values_list(
            "rol", flat=True
        )
    )
    assert Rol.CHOFER not in roles


def test_el_panel_registra_el_modelo_de_usuario():
    assert isinstance(admin.site._registry[Usuario], UsuarioAdmin)
