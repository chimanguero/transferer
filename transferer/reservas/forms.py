from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import transaction
from django.utils import timezone

from transferer.catalogos.forms import Formulario, activos_mas_actual
from transferer.catalogos.models import Cliente, Contacto, Lugar

from .models import (
    CON_BARCO,
    CON_VUELO,
    DIAS_SEMANA,
    PARTES,
    LugarEs,
    Parte,
    ParteReserva,
    Pasajero,
    PasajeroEnParte,
    Reserva,
    fechas,
)

FECHA_HORA = forms.DateTimeInput(
    attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
)
HORA = forms.TimeInput(attrs={"type": "time"}, format="%H:%M")


class ReservaForm(Formulario):
    """CU-03.01 y CU-03.02. Cada parte (ida, vuelta) lleva su fecha, hora y vuelo."""

    ida_fecha_hora = forms.DateTimeField(
        label="Fecha y hora de la ida", required=False, widget=FECHA_HORA
    )
    ida_vuelo = forms.CharField(label="Vuelo de la ida", max_length=20, required=False)
    ida_hora_vuelo = forms.TimeField(
        label="Hora del vuelo de la ida", required=False, widget=HORA
    )
    vuelta_fecha_hora = forms.DateTimeField(
        label="Fecha y hora de la vuelta", required=False, widget=FECHA_HORA
    )
    vuelta_vuelo = forms.CharField(
        label="Vuelo de la vuelta", max_length=20, required=False
    )
    vuelta_hora_vuelo = forms.TimeField(
        label="Hora del vuelo de la vuelta", required=False, widget=HORA
    )

    class Meta:
        model = Reserva
        fields = [
            "cliente",
            "tipo_traslado",
            "modalidad",
            "sentido",
            "nombre_referencia",
            "origen",
            "destino",
            "cantidad_pasajeros",
            "barco",
            "hora_barco",
            "quien_cobra",
            "moneda",
            "monto",
            "contacto",
            "observaciones",
        ]
        widgets = {
            "hora_barco": HORA,
            "observaciones": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        reserva = self.instance
        self.fields["cliente"].queryset = activos_mas_actual(
            Cliente, reserva.cliente_id
        )
        for campo in ["origen", "destino"]:
            self.fields[campo].queryset = activos_mas_actual(
                Lugar, getattr(reserva, f"{campo}_id")
            )
        cliente = (
            self.data.get("cliente")
            or reserva.cliente_id
            or self.initial.get("cliente")
        )
        self.fields["contacto"].queryset = contactos_para(cliente, reserva.contacto_id)
        cantidad = self.fields["cantidad_pasajeros"]
        cantidad.min_value = 1
        cantidad.widget.attrs["min"] = 1
        cantidad.validators.append(MinValueValidator(1))
        self.fields["monto"].widget.attrs["min"] = 0
        self.fields["monto"].validators.append(MinValueValidator(0))
        # Sin elegir, es ARS (CU-03.01, paso 6)
        self.fields["moneda"].choices = Reserva.Moneda.choices
        self.fields["moneda"].required = False
        if reserva.pk:
            for parte in reserva.partes.all():
                for dato in ["fecha_hora", "vuelo", "hora_vuelo"]:
                    self.initial[f"{parte.parte}_{dato}"] = getattr(parte, dato)
                    # La parte cancelada no cambia (R9) y fija el sentido
                    if parte.cancelada:
                        self.fields[f"{parte.parte}_{dato}"].disabled = True
                        self.fields["sentido"].disabled = True

    def clean_moneda(self):
        return self.cleaned_data["moneda"] or Reserva.Moneda.ARS

    def clean(self):
        datos = super().clean()
        tipo = datos.get("tipo_traslado")
        partes = PARTES.get(datos.get("sentido"), [])
        for parte in partes:
            if not datos.get(f"{parte}_fecha_hora"):
                self.add_error(f"{parte}_fecha_hora", "Falta este dato.")
            vuelo = [datos.get(f"{parte}_{d}") for d in ["vuelo", "hora_vuelo"]]
            # Obligatorio en transfer-in y transfer-out; en los demás, completo o nada
            if tipo in CON_VUELO or any(vuelo):
                for dato, valor in zip(["vuelo", "hora_vuelo"], vuelo, strict=True):
                    if not valor:
                        self.add_error(f"{parte}_{dato}", "Falta este dato.")
        # Los datos que no corresponden salen de la reserva (CU-03.02, 3C)
        for parte in set(Parte.values) - set(partes):
            for dato in ["fecha_hora", "vuelo", "hora_vuelo"]:
                datos[f"{parte}_{dato}"] = None
        if tipo not in CON_VUELO | CON_BARCO:
            for parte in Parte.values:
                datos[f"{parte}_vuelo"] = datos[f"{parte}_hora_vuelo"] = None
        if tipo in CON_BARCO:
            for dato in ["barco", "hora_barco"]:
                if not datos.get(dato):
                    self.add_error(dato, "Falta este dato.")
        else:
            datos["barco"], datos["hora_barco"] = "", None
        ida, vuelta = datos.get("ida_fecha_hora"), datos.get("vuelta_fecha_hora")
        if ida and vuelta and vuelta <= ida:
            self.add_error(
                "vuelta_fecha_hora", "La vuelta tiene que ser posterior a la ida."
            )
        quien = datos.get("quien_cobra")
        if quien == Reserva.QuienCobra.CHOFER and datos.get("monto") is None:
            self.add_error("monto", "Si cobra el chofer, falta el monto.")
        if quien == Reserva.QuienCobra.SIN_CARGO:
            # Sin monto y conserva su moneda (CU-03.01, 6B)
            datos["monto"] = None
        return datos

    @transaction.atomic
    def save(self, commit=True):
        reserva = super().save()
        partes = PARTES[reserva.sentido]
        # Sin servicios todavía, la parte que deja de corresponder se borra
        reserva.partes.exclude(parte__in=partes).delete()
        canceladas = set(
            reserva.partes.filter(cancelada__isnull=False).values_list(
                "parte", flat=True
            )
        )
        for parte in [p for p in partes if p not in canceladas]:
            ParteReserva.objects.update_or_create(
                reserva=reserva,
                parte=parte,
                defaults={
                    "fecha_hora": self.cleaned_data[f"{parte}_fecha_hora"],
                    "vuelo": self.cleaned_data[f"{parte}_vuelo"] or "",
                    "hora_vuelo": self.cleaned_data[f"{parte}_hora_vuelo"],
                },
            )
        return reserva


# Un año como máximo, para no generar miles de reservas de un error de tipeo
DIAS_MAXIMOS = 366
FECHA = forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")


class MoldeForm(ReservaForm):
    """CU-03.05. Los datos de CU-03.01 con la hora de cada parte, sin fecha, más el
    rango y los días de la semana. Los campos de las partes conservan el nombre, así
    valen las reglas y la plantilla de la reserva."""

    ida_fecha_hora = forms.TimeField(
        label="Hora de la ida", required=False, widget=HORA
    )
    vuelta_fecha_hora = forms.TimeField(
        label="Hora de la vuelta", required=False, widget=HORA
    )
    desde = forms.DateField(label="Desde", widget=FECHA)
    hasta = forms.DateField(label="Hasta", widget=FECHA)
    dias = forms.TypedMultipleChoiceField(
        label="Días de la semana",
        choices=DIAS_SEMANA,
        coerce=int,
        widget=forms.CheckboxSelectMultiple,
        error_messages={"required": "Elegí al menos un día."},
    )

    exige_dias = True

    def __init__(self, *args, molde=None, **kwargs):
        if molde is not None:
            kwargs.setdefault(
                "initial",
                {
                    **molde.datos,
                    "desde": molde.desde,
                    "hasta": molde.hasta,
                    "dias": molde.dias,
                },
            )
        super().__init__(*args, **kwargs)
        self.molde = molde

    def clean(self):
        datos = super().clean()
        # La vuelta, el mismo día que la ida y después (3A): lo controla la reserva
        desde, hasta = datos.get("desde"), datos.get("hasta")
        if desde and hasta:
            if hasta < desde:
                self.add_error("hasta", "Tiene que ser igual o posterior a desde.")
            elif (hasta - desde).days >= DIAS_MAXIMOS:
                self.add_error("hasta", "El rango no puede pasar de un año.")
            elif self.exige_dias and datos.get("dias") and not self.fechas():
                # 7A
                self.add_error("dias", "Ningún día del rango cae en los días elegidos.")
        return datos

    def fechas(self):
        datos = self.cleaned_data
        return fechas(datos["desde"], datos["hasta"], datos["dias"])

    def save(self, commit=True):
        raise NotImplementedError("El molde se guarda con recurrentes.crear().")


class ModificarMoldeForm(MoldeForm):
    """CU-03.06. Los datos del molde, la fecha desde la que rige el cambio y el motivo
    para los días que salen (5B)."""

    rige_desde = forms.DateField(label="Rige desde", widget=FECHA)
    motivo = forms.CharField(
        label="Motivo, si salen días", max_length=200, required=False
    )
    # Desde la fecha, el rango puede quedar sin días: salen todos
    exige_dias = False

    def clean_rige_desde(self):
        fecha = self.cleaned_data["rige_desde"]
        if fecha < timezone.localdate():
            # 3A
            raise ValidationError("No puede ser una fecha pasada.")
        return fecha


class CancelarMoldeForm(forms.Form):
    """CU-03.06, 5A."""

    rige_desde = forms.DateField(label="Desde", widget=FECHA)
    motivo = forms.CharField(
        label="Motivo",
        max_length=200,
        error_messages={"required": "El motivo es obligatorio."},
    )

    def clean_rige_desde(self):
        fecha = self.cleaned_data["rige_desde"]
        if fecha < timezone.localdate():
            raise ValidationError("No puede ser una fecha pasada.")
        return fecha


def contactos_para(cliente_id, actual_id=None):
    """Primero los contactos del cliente elegido (CU-03.01, paso 7)."""
    contactos = activos_mas_actual(Contacto, actual_id)
    try:
        return contactos.para_cliente(Cliente.objects.get(pk=cliente_id))
    except Cliente.DoesNotExist, ValueError, ValidationError:
        return contactos


ENTERA = "entera"


class CancelarForm(forms.Form):
    """CU-03.04. En una ida y vuelta con las dos partes vigentes, pide qué se cancela
    (2A)."""

    que = forms.ChoiceField(
        label="Qué se cancela",
        choices=[
            (ENTERA, "La reserva entera"),
            (Parte.IDA, "Solo la ida"),
            (Parte.VUELTA, "Solo la vuelta"),
        ],
        widget=forms.RadioSelect,
        error_messages={"required": "Elegí qué se cancela."},
    )
    motivo = forms.CharField(
        label="Motivo",
        max_length=200,
        error_messages={"required": "El motivo es obligatorio."},
    )

    def __init__(self, *args, reserva, **kwargs):
        super().__init__(*args, **kwargs)
        if len(reserva.partes_vigentes) < 2:
            del self.fields["que"]

    def partes(self):
        """Las partes que se cancelan, o None si es la reserva entera."""
        que = self.cleaned_data.get("que", ENTERA)
        return None if que == ENTERA else [que]


# Lista de pasajeros (CU-03.03)

DATOS_PASAJERO = [
    "nombre",
    "apellido",
    "nacionalidad",
    "documento",
    "telefono",
    "observacion",
]


DATOS_PROPIOS = ["lugar", "lugar_es", "vuelo", "hora_vuelo"]


class PasajeroForm(forms.Form):
    """Una fila de la lista. Todos los datos son opcionales; la fila vacía no cuenta.
    Por cada parte vigente, el lugar y el vuelo propios del pasajero (3D)."""

    id = forms.UUIDField(required=False, widget=forms.HiddenInput)
    quitar = forms.BooleanField(label="Quitar", required=False)

    def __init__(self, *args, partes=(), lugares=None, **kwargs):
        super().__init__(*args, **kwargs)
        for dato in DATOS_PASAJERO:
            modelo = Pasajero._meta.get_field(dato)
            self.fields[dato] = forms.CharField(
                label=modelo.verbose_name.capitalize(),
                max_length=modelo.max_length,
                required=False,
            )
        self.partes = list(partes)
        for parte in self.partes:
            nombre = Parte(parte).label.lower()
            self.fields[f"{parte}_lugar"] = forms.ModelChoiceField(
                label=f"Lugar propio en la {nombre}",
                queryset=lugares if lugares is not None else Lugar.objects.none(),
                required=False,
            )
            self.fields[f"{parte}_lugar_es"] = forms.ChoiceField(
                label=f"El lugar propio de la {nombre} es de",
                choices=[("", "---------"), *LugarEs.choices],
                required=False,
            )
            self.fields[f"{parte}_vuelo"] = forms.CharField(
                label=f"Vuelo propio en la {nombre}", max_length=20, required=False
            )
            self.fields[f"{parte}_hora_vuelo"] = forms.TimeField(
                label=f"Hora del vuelo propio en la {nombre}",
                required=False,
                widget=HORA,
            )
        # Los datos, los propios, el id y quitar, al final
        self.order_fields(
            [
                *DATOS_PASAJERO,
                *[f"{p}_{d}" for p in self.partes for d in DATOS_PROPIOS],
                "id",
                "quitar",
            ]
        )

    def clean(self):
        datos = super().clean()
        for parte in self.partes:
            lugar, es = datos.get(f"{parte}_lugar"), datos.get(f"{parte}_lugar_es")
            if lugar and not es:
                self.add_error(
                    f"{parte}_lugar_es", "Elegí si es de subida o de bajada."
                )
            if es and not lugar:
                self.add_error(f"{parte}_lugar", "Falta el lugar.")
            vuelo, hora = datos.get(f"{parte}_vuelo"), datos.get(f"{parte}_hora_vuelo")
            if vuelo and not hora:
                self.add_error(f"{parte}_hora_vuelo", "Falta la hora del vuelo.")
            if hora and not vuelo:
                self.add_error(f"{parte}_vuelo", "Falta el número del vuelo.")
        return datos

    def campos_del_pasajero(self):
        return [self[d] for d in DATOS_PASAJERO]

    def propios(self):
        """Por parte, sus cuatro campos, para la plantilla."""
        return [
            (Parte(p).label, [self[f"{p}_{d}"] for d in DATOS_PROPIOS])
            for p in self.partes
        ]

    def con_propios(self):
        datos = getattr(self, "cleaned_data", None)
        if datos is None:
            return any(
                self.initial.get(f"{p}_{d}") for p in self.partes for d in DATOS_PROPIOS
            )
        return any(datos.get(f"{p}_{d}") for p in self.partes for d in DATOS_PROPIOS)

    def vacia(self):
        datos = getattr(self, "cleaned_data", {})
        return not any(datos.get(d) for d in DATOS_PASAJERO) and not self.con_propios()


class BasePasajerosFormSet(forms.BaseFormSet):
    def __init__(self, *args, reserva, **kwargs):
        self.reserva = reserva
        partes = [p.parte for p in reserva.partes_vigentes]
        lugares = activos_mas_actual(Lugar, None)
        kwargs["form_kwargs"] = {"partes": partes, "lugares": lugares}
        super().__init__(*args, **kwargs)

    def clean(self):
        if any(self.errors):
            return
        propios = {p.pk for p in self.reserva.pasajeros.all()}
        for form in self.forms:
            pk = form.cleaned_data.get("id")
            if pk and pk not in propios:
                raise ValidationError(
                    "La lista cambió mientras la editabas. Recargala."
                )

    def filas(self):
        """Los pasajeros que quedan, en orden, sin las filas vacías ni las quitadas."""
        return [
            form.cleaned_data
            for form in self.forms
            if not form.cleaned_data.get("quitar") and not form.vacia()
        ]


PasajerosFormSet = forms.formset_factory(
    PasajeroForm, formset=BasePasajerosFormSet, extra=0, max_num=200
)


@transaction.atomic
def guardar_pasajeros(reserva, filas):
    """Guarda la lista, uno por uno con save() y delete() para que el registro de
    cambios lo vea (RF10.3). Las filas sin id son pasajeros nuevos; los cargados que no
    vienen, se quitan (3A, o la importación que reemplaza la lista, 3B)."""
    actuales = {p.pk: p for p in reserva.pasajeros.select_for_update()}
    quedan = {}
    for orden, fila in enumerate(filas, start=1):
        pasajero = actuales.get(fila.get("id")) or Pasajero(reserva=reserva)
        datos = {d: fila.get(d) or "" for d in DATOS_PASAJERO}
        datos["orden"] = orden
        if pasajero.pk not in actuales or any(
            getattr(pasajero, c) != v for c, v in datos.items()
        ):
            for campo, valor in datos.items():
                setattr(pasajero, campo, valor)
            pasajero.save()
        quedan[pasajero.pk] = (pasajero, fila)
    for pk, pasajero in actuales.items():
        if pk not in quedan:
            pasajero.delete()
    for pasajero, fila in quedan.values():
        _guardar_propios(reserva, pasajero, fila)


def _guardar_propios(reserva, pasajero, fila):
    """Sincroniza el lugar y el vuelo propios de cada parte que trae la fila. Una parte
    que la fila no trae, no cambia."""
    actuales = {
        p.parte_reserva.parte: p
        for p in pasajero.propios.select_related("parte_reserva")
    }
    for parte in reserva.partes_vigentes:
        claves = [f"{parte.parte}_{d}" for d in DATOS_PROPIOS]
        if not any(c in fila for c in claves):
            continue
        lugar = fila.get(f"{parte.parte}_lugar")
        datos = {
            "lugar_propio": lugar,
            "lugar_es": fila.get(f"{parte.parte}_lugar_es") or "" if lugar else "",
            "vuelo": fila.get(f"{parte.parte}_vuelo") or "",
            "hora_vuelo": fila.get(f"{parte.parte}_hora_vuelo"),
        }
        actual = actuales.get(parte.parte)
        if not (lugar or datos["vuelo"]):
            if actual:
                actual.delete()
            continue
        if actual and all(getattr(actual, c) == v for c, v in datos.items()):
            continue
        actual = actual or PasajeroEnParte(pasajero=pasajero, parte_reserva=parte)
        for campo, valor in datos.items():
            setattr(actual, campo, valor)
        actual.save()


class ImportarForm(forms.Form):
    planilla = forms.FileField(
        label="Planilla",
        error_messages={"required": "Elegí el archivo."},
        widget=forms.ClearableFileInput(attrs={"accept": ".xlsx,.csv"}),
    )
