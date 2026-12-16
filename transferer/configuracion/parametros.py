"""Lectura de los parámetros (CU-10.04). Rige el valor guardado; si falta la fila, el
inicial."""

import datetime

from .models import HORA, PARAMETROS, Clave, Parametro


def _valor(clave):
    fila = Parametro.objects.filter(clave=clave).values_list("valor", flat=True).first()
    return fila or PARAMETROS[clave][1]


def entero(clave):
    return int(_valor(clave))


def hora(clave):
    assert PARAMETROS[clave][0] == HORA
    return datetime.time.fromisoformat(_valor(clave))


def cierre_de_turnos():
    """Ahí termina el día anterior (CU-01.16)."""
    return hora(Clave.CIERRE_DE_TURNOS)
