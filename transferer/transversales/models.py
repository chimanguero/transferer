import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


class Accion(models.TextChoices):
    ALTA = "alta", "Alta"
    CAMBIO = "cambio", "Cambio"
    BORRADO = "borrado", "Borrado"


class RegistroCambio(models.Model):
    """Quién cambió qué y cuándo (RF10.3, CU-10.03). Solo agregado: un trigger de la
    base impide modificarlo y borrarlo (ADR 0014).

    La entidad se guarda por nombre, sin clave foránea, para registrar cualquier tabla.
    `antes` y `despues` guardan los datos como se muestran; `_ids` guarda las claves de
    sus relaciones, para el historial de cada registro.
    """

    Accion = Accion

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
        help_text="Vacío si lo hizo el sistema.",
    )
    entidad = models.CharField(max_length=60)
    entidad_id = models.CharField(max_length=64)
    accion = models.CharField("acción", max_length=10, choices=Accion)
    antes = models.JSONField(null=True, blank=True)
    despues = models.JSONField("después", null=True, blank=True)
    momento = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-momento"]
        verbose_name = "cambio"
        verbose_name_plural = "registro de cambios"
        indexes = [
            models.Index(fields=["entidad", "entidad_id"]),
            models.Index(fields=["-momento"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(accion__in=Accion.values),
                name="registro_accion_valida",
            ),
        ]

    def __str__(self):
        return f"{self.get_accion_display()} de {self.entidad} {self.entidad_id}"
