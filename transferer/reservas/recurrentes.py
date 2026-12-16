"""Reservas recurrentes (CU-03.05 y CU-03.06).

El molde guarda los datos del formulario de una reserva, con la hora de cada parte y sin
fecha. Cada reserva se genera pasando esos datos, con la fecha del día, por el mismo
formulario de CU-03.01: valen sus reglas.
"""

import datetime
from dataclasses import dataclass, field

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from .forms import ReservaForm
from .models import Parte, Reserva, fechas

HORAS = [f"{p}_fecha_hora" for p in Parte.values]
CAMPOS = [
    *ReservaForm.Meta.fields,
    *[f"{p}_{d}" for p in Parte.values for d in ["fecha_hora", "vuelo", "hora_vuelo"]],
]


def crudo(valor):
    """El valor como lo manda el formulario."""
    if valor is None:
        return ""
    if isinstance(valor, models.Model):
        return str(valor.pk)
    if isinstance(valor, datetime.datetime):
        return timezone.localtime(valor).strftime("%Y-%m-%dT%H:%M")
    if isinstance(valor, datetime.time):
        return valor.strftime("%H:%M")
    return str(valor)


def datos_del_formulario(form):
    return {c: crudo(form.cleaned_data.get(c)) for c in CAMPOS}


def datos_de(reserva):
    """Los datos actuales de una reserva, como los mostraría su formulario."""
    form = ReservaForm(instance=reserva)
    return {c: crudo(form.get_initial_for_field(form.fields[c], c)) for c in CAMPOS}


def con_fecha(datos, fecha):
    """Los datos del molde con la fecha del día en cada parte."""
    datos = dict(datos)
    for hora in HORAS:
        if datos.get(hora):
            datos[hora] = f"{fecha.isoformat()}T{datos[hora]}"
    return datos


def dia(reserva):
    """El día de la reserva: el de su primera parte."""
    return min(timezone.localdate(p.fecha_hora) for p in reserva.partes.all())


def generar(molde, fechas_):
    """Una reserva por día, vinculada al molde (CU-03.05, paso 7)."""
    generadas = []
    for fecha in fechas_:
        form = ReservaForm(
            data=con_fecha(molde.datos, fecha), instance=Reserva(recurrente=molde)
        )
        if not form.is_valid():
            raise ValidationError(errores(fecha, form))
        generadas.append(form.save())
    return generadas


def errores(fecha, form):
    return [
        f"{fecha:%d/%m/%Y}: {mensaje}"
        for lista in form.errors.values()
        for mensaje in lista
    ]


def mezclar(actuales, anteriores, nuevos, fecha):
    """Los datos de una reserva con lo que cambió en el molde. Lo demás que se cambió a
    mano en la reserva se conserva (CU-03.06, 7B)."""
    cambiados = {c for c in CAMPOS if nuevos.get(c, "") != anteriores.get(c, "")}
    # Con otro sentido, las horas de las partes salen del molde
    if "sentido" in cambiados:
        cambiados |= set(HORAS)
    datos = dict(actuales)
    for campo in cambiados:
        valor = nuevos.get(campo, "")
        if campo in HORAS and valor:
            valor = f"{fecha.isoformat()}T{valor}"
        datos[campo] = valor
    return datos


@dataclass
class Plan:
    """Lo que hace un cambio del molde desde una fecha (CU-03.06)."""

    cambian: list = field(default_factory=list)  # (reserva, fecha, datos nuevos)
    entran: list = field(default_factory=list)  # fechas
    salen: list = field(default_factory=list)  # reservas

    @property
    def afectadas(self):
        return len(self.cambian) + len(self.entran) + len(self.salen)


def generadas_desde(molde, fecha):
    """Las reservas del molde desde la fecha, por día, con las canceladas."""
    por_dia = {}
    for reserva in molde.reservas.prefetch_related("partes"):
        dia_ = dia(reserva)
        if dia_ >= fecha:
            por_dia[dia_] = reserva
    return dict(sorted(por_dia.items()))


def planear(molde, nuevos, rige_desde, desde, hasta, dias):
    plan = Plan()
    quedan = {f for f in fechas(desde, hasta, dias) if f >= rige_desde}
    generadas = generadas_desde(molde, rige_desde)
    for fecha, reserva in generadas.items():
        if reserva.cancelada:
            continue
        if fecha not in quedan:
            plan.salen.append(reserva)
            continue
        actuales = datos_de(reserva)
        datos = mezclar(actuales, molde.datos, nuevos, fecha)
        if datos != actuales:
            plan.cambian.append((reserva, fecha, datos))
    # Un día con una reserva cancelada a mano no se vuelve a generar
    plan.entran = sorted(quedan - set(generadas))
    return plan
