"""Contenido inicial genérico de las listas que usan los catálogos (CU-10.04)."""

from django.db import migrations

LISTAS = {
    "tipo_lugar": ["Aeropuerto", "Muelle", "Hotel", "Centro de esquí", "Ciudad"],
    "categoria_vehiculo": ["Auto", "Camioneta", "Combi", "Minibús"],
}


def cargar(apps, schema_editor):
    ElementoLista = apps.get_model("configuracion", "ElementoLista")
    for lista, nombres in LISTAS.items():
        for orden, nombre in enumerate(nombres):
            ElementoLista.objects.get_or_create(
                lista=lista, nombre=nombre, defaults={"orden": orden}
            )


class Migration(migrations.Migration):
    dependencies = [("configuracion", "0001_initial")]

    operations = [migrations.RunPython(cargar, migrations.RunPython.noop)]
