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


class Clave(models.TextChoices):
    """Los parámetros de CU-10.04. Cada uno tiene su fila desde la instalación."""

    CIERRE_DE_TURNOS = "cierre_de_turnos", "Cierre automático de los turnos"
    MARGEN_JORNADA = "margen_jornada", "Margen de la jornada"
    FRECUENCIA_GPS = "frecuencia_gps", "Frecuencia del GPS"
    RADIO_PARADA = "radio_parada", "Radio de parada"
    RADIO_MOVIMIENTO = "radio_movimiento", "Radio de movimiento"
    TIEMPO_LLEGADA = "tiempo_llegada", "Tiempo de la llegada automática"
    MARGEN_AVISO_LLEGADA = "margen_aviso_llegada", "Margen del aviso de llegada"
    TIEMPO_AVISO_DETENCION = "tiempo_aviso_detencion", "Tiempo del aviso de detención"
    HORAS_OPERACION = "horas_operacion", "Horas de operación por día"


HORA = "hora"
# Unidad y valor inicial de cada parámetro. La hora va en la hora de la operación (R5);
# los demás son enteros mayores que cero. Cada instalación ajusta los suyos.
PARAMETROS = {
    Clave.CIERRE_DE_TURNOS: (HORA, "04:00"),
    Clave.MARGEN_JORNADA: ("minutos", "60"),
    Clave.FRECUENCIA_GPS: ("segundos", "30"),
    Clave.RADIO_PARADA: ("metros", "100"),
    Clave.RADIO_MOVIMIENTO: ("metros", "50"),
    Clave.TIEMPO_LLEGADA: ("segundos", "60"),
    Clave.MARGEN_AVISO_LLEGADA: ("minutos", "15"),
    Clave.TIEMPO_AVISO_DETENCION: ("minutos", "20"),
    Clave.HORAS_OPERACION: ("horas", "14"),
}
FORMATO_HORA = r"^([01][0-9]|2[0-3]):[0-5][0-9]$"
FORMATO_ENTERO = r"^[1-9][0-9]{0,5}$"


class Parametro(models.Model):
    """Un valor que ajusta el sistema a la operación (CU-10.04). Lo cambia solo el
    administrador; rige desde que se guarda."""

    Clave = Clave

    clave = models.CharField(max_length=40, primary_key=True, choices=Clave)
    valor = models.CharField(max_length=10)
    unidad = models.CharField(max_length=10, editable=False)

    class Meta:
        ordering = ["clave"]
        verbose_name = "parámetro"
        verbose_name_plural = "parámetros"
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(unidad=HORA, valor__regex=FORMATO_HORA)
                    | (~models.Q(unidad=HORA) & models.Q(valor__regex=FORMATO_ENTERO))
                ),
                name="parametro_valor_valido",
            ),
            models.CheckConstraint(
                condition=models.Q(clave__in=Clave.values),
                name="parametro_clave_valida",
            ),
        ]

    def __str__(self):
        return self.get_clave_display()
