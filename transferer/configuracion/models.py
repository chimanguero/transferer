import uuid

from django.db import models


class Lista(models.TextChoices):
    TIPO_LUGAR = "tipo_lugar", "Tipo de lugar"
    CATEGORIA_VEHICULO = "categoria_vehiculo", "Categoría de vehículo"
    TIPO_INCIDENCIA = "tipo_incidencia", "Tipo de incidencia"


class ElementoLista(models.Model):
    """Elemento de una lista configurable (CU-10.04). Se desactiva y nunca se borra."""

    Lista = Lista

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lista = models.CharField(max_length=30, choices=Lista)
    nombre = models.CharField(max_length=80)
    orden = models.PositiveSmallIntegerField(default=0)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["lista", "orden", "nombre"]
        verbose_name = "elemento de lista"
        verbose_name_plural = "elementos de lista"
        constraints = [
            models.UniqueConstraint(
                fields=["lista", "nombre"], name="elemento_unico_en_su_lista"
            ),
            models.CheckConstraint(
                condition=models.Q(lista__in=Lista.values), name="elemento_lista_valida"
            ),
        ]

    def __str__(self):
        return self.nombre
