from django import forms
from django.utils import timezone

from transferer.catalogos.forms import activos_mas_actual
from transferer.catalogos.models import Proveedor, Vehiculo
from transferer.cuentas.models import Chofer
from transferer.reservas.models import ParteReserva

from . import servicios
from .models import Servicio

CAMPO_HORA = forms.DateTimeInput(
    attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
)


class OpcionesPartes(forms.ModelMultipleChoiceField):
    def label_from_instance(self, parte):
        return str(parte)


class ItinerarioForm(forms.ModelForm):
    """Armar (CU-04.03) o modificar (CU-04.04) un servicio: reservas, paradas y horario.

    Las paradas se arman solas con las reservas elegidas. La manager las ordena con un
    número por parada; si cambian las reservas, el formulario vuelve a mostrarse con las
    paradas nuevas antes de guardar.
    """

    partes = OpcionesPartes(
        queryset=ParteReserva.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Reservas",
    )

    class Meta:
        model = Servicio
        fields = ["inicio_estimado", "fin_estimado"]
        widgets = {"inicio_estimado": CAMPO_HORA, "fin_estimado": CAMPO_HORA}

    def __init__(self, *args, dia, **kwargs):
        super().__init__(*args, **kwargs)
        self.dia = dia
        for campo in self.fields.values():
            campo.error_messages["required"] = "Falta este dato."
            campo.error_messages["invalid"] = "Revisá la fecha y la hora."
        self.actual = servicios.itinerario_actual(self.instance)
        propias = {p.pk for parada in self.actual for p in parada.suben}
        sin_cubrir = list(servicios.sin_cubrir(dia))
        # Las cubiertas en parte, con los pasajeros sin ubicar (decisión 451)
        self.sin_ubicar = {
            p.pk: p.faltan for p in sin_cubrir if p.cubiertos and p.pk not in propias
        }
        candidatas = {p.pk for p in sin_cubrir} | propias
        self.fields["partes"].queryset = (
            ParteReserva.objects.filter(pk__in=candidatas)
            .select_related("reserva__cliente", "reserva__origen", "reserva__destino")
            .order_by("fecha_hora")
        )
        if not self.is_bound:
            self.initial["partes"] = list(propias)
        self.propuestas = self._proponer()
        if self.is_bound and not self.data.get("inicio_estimado"):
            # Para el primer armado, la hora de la primera reserva elegida
            horas = [p.hora for p in self.propuestas if p.hora]
            if horas:
                self.data = self.data.copy()
                self.data["inicio_estimado"] = timezone.localtime(min(horas)).strftime(
                    "%Y-%m-%dT%H:%M"
                )

    @property
    def candidatas(self):
        partes = list(self.fields["partes"].queryset)
        for parte in partes:
            parte.sin_ubicar = self.sin_ubicar.get(parte.pk)
        return partes

    def _elegidas(self):
        if self.is_bound:
            elegidas = set(self.data.getlist(self.add_prefix("partes")))
        else:
            elegidas = {str(pk) for pk in self.initial.get("partes", [])}
        return [
            servicios.en_servicio(p, self.instance)
            for p in self.fields["partes"].queryset
            if str(p.pk) in elegidas
        ]

    def _ordenes(self):
        ordenes = {}
        for clave, valor in self.data.items() if self.is_bound else []:
            if clave.startswith("orden-"):
                try:
                    ordenes[clave.removeprefix("orden-")] = int(valor)
                except ValueError:
                    continue
        return ordenes

    def _proponer(self):
        return servicios.proponer(self._elegidas(), self.actual, self._ordenes())

    @property
    def paradas(self):
        """Las paradas propuestas con su número de orden y los pasajeros a bordo."""
        cargas = servicios.a_bordo(self.propuestas)
        return [
            (orden, parada, carga)
            for orden, (parada, carga) in enumerate(
                zip(self.propuestas, cargas, strict=True), start=1
            )
        ]

    def clean(self):
        datos = super().clean()
        if not datos.get("partes") and self.instance._state.adding:
            raise forms.ValidationError("Elegí al menos una reserva.")
        mostradas = set(self.data.getlist("clave"))
        if mostradas != {p.clave for p in self.propuestas}:
            # Cambiaron las reservas: primero se muestran las paradas nuevas
            raise forms.ValidationError(
                "Cambiaron las paradas. Revisá el orden y volvé a guardar.",
                code="paradas",
            )
        if self.errors:
            return datos
        # El ModelForm copia los datos a la instancia recién después de clean()
        self.instance.inicio_estimado = datos["inicio_estimado"]
        self.instance.fin_estimado = datos["fin_estimado"]
        antes = []
        if not self.instance._state.adding:
            guardado = Servicio.objects.get(pk=self.instance.pk)
            antes = servicios.problemas(guardado, self.actual)
        for mensaje in servicios.nuevos(
            antes, servicios.problemas(self.instance, self.propuestas)
        ):
            self.add_error(None, mensaje)
        return datos

    def save(self, commit=True):
        return servicios.guardar_itinerario(self.instance, self.propuestas)


class AsignarForm(forms.ModelForm):
    """CU-04.06. Vehículo, chofer o los dos; reemplaza al proveedor."""

    class Meta:
        model = Servicio
        fields = ["chofer", "vehiculo"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        servicio = self.instance
        self.vehiculos, self.choferes = servicios.disponibilidad(
            servicio.inicio_estimado, servicio.fin_estimado, excluir=servicio
        )
        self.fields["vehiculo"].queryset = Vehiculo.objects.filter(activo=True)
        self.fields["chofer"].queryset = Chofer.objects.filter(usuario__is_active=True)
        self.fields["vehiculo"].required = False
        self.fields["chofer"].required = False
        self.itinerario = servicios.itinerario_actual(servicio)
        self.maximo = max(servicios.a_bordo(self.itinerario), default=0)
        # El habitual se propone solo si está libre (CU-04.06, 3D)
        self.libres = {v.pk for v, choques in self.vehiculos if not choques}
        habitual = servicio.chofer.vehiculo_habitual_id if servicio.chofer else None
        if not self.is_bound and not servicio.vehiculo and habitual in self.libres:
            self.initial["vehiculo"] = habitual

    def clean(self):
        datos = super().clean()
        if self.errors:
            return datos
        guardado = Servicio.objects.get(pk=self.instance.pk)
        antes = servicios.problemas(guardado, self.itinerario)
        self.instance.chofer = datos.get("chofer")
        self.instance.vehiculo = datos.get("vehiculo")
        # Reemplaza al proveedor solo si se elige vehículo o chofer (CU-04.06, 3B)
        if self.instance.chofer or self.instance.vehiculo:
            self.instance.proveedor = None
        for mensaje in servicios.nuevos(
            antes, servicios.problemas(self.instance, self.itinerario)
        ):
            self.add_error(None, mensaje)
        return datos


class CancelarServicioForm(forms.Form):
    """CU-04.08. El motivo es optativo."""

    motivo = forms.CharField(label="Motivo", max_length=200, required=False)


class TercerizarForm(forms.ModelForm):
    """CU-04.07. El proveedor reemplaza al vehículo y al chofer, que quedan libres."""

    class Meta:
        model = Servicio
        fields = ["proveedor"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        proveedor = self.fields["proveedor"]
        proveedor.required = True
        proveedor.queryset = activos_mas_actual(Proveedor, self.instance.proveedor_id)
        proveedor.error_messages["required"] = "Elegí el proveedor."

    def clean(self):
        datos = super().clean()
        self.instance.vehiculo = None
        self.instance.chofer = None
        return datos


class RepartirForm(forms.Form):
    """CU-04.05. Pasajeros y, si cobra el chofer, monto de la parte en cada servicio del
    día. Cero saca la parte del servicio (4B)."""

    def __init__(self, *args, parte, servicios_del_dia, **kwargs):
        super().__init__(*args, **kwargs)
        self.parte = parte
        self.reserva = parte.reserva
        self.lleva_monto = servicios.lleva_monto(parte)
        actuales = servicios.reparto(parte)
        self.filas = []
        for servicio in servicios_del_dia:
            fila = actuales.get(servicio)
            cantidad = forms.IntegerField(
                label="Pasajeros",
                min_value=0,
                max_value=self.reserva.cantidad_pasajeros,
                required=False,
                initial=fila.cantidad_pasajeros if fila else 0,
            )
            self.fields[f"cantidad_{servicio.pk}"] = cantidad
            con_monto = self.lleva_monto and not servicio.proveedor_id
            if con_monto:
                self.fields[f"monto_{servicio.pk}"] = forms.DecimalField(
                    label=f"Cobra el chofer ({self.reserva.moneda})",
                    min_value=0,
                    max_digits=12,
                    decimal_places=2,
                    required=False,
                    initial=fila.monto_a_cobrar if fila else None,
                )
            self.filas.append(
                {
                    "servicio": servicio,
                    "cantidad": self[f"cantidad_{servicio.pk}"],
                    "monto": self[f"monto_{servicio.pk}"] if con_monto else None,
                }
            )

    def cantidades(self):
        return {
            f["servicio"]: self.cleaned_data.get(f"cantidad_{f['servicio'].pk}") or 0
            for f in self.filas
        }

    def montos(self):
        return {
            f["servicio"]: self.cleaned_data.get(f"monto_{f['servicio'].pk}")
            if self.cantidades()[f["servicio"]] and f["monto"] is not None
            else None
            for f in self.filas
        }

    def clean(self):
        datos = super().clean()
        if self.errors:
            return datos
        cantidades = self.cantidades()
        total = sum(cantidades.values())
        pedida = self.reserva.cantidad_pasajeros
        if total > pedida:
            # 7A
            raise forms.ValidationError(
                f"El reparto suma {total} pasajeros y la reserva tiene {pedida}: "
                f"sobran {total - pedida}."
            )
        elegidos = [f for f in self.filas if cantidades[f["servicio"]]]
        if not self.lleva_monto or any(f["monto"] is None for f in elegidos):
            # Cobra la oficina, es sin cargo o hay un tercerizado (5B, decisión 450)
            return datos
        for f in elegidos:
            if datos.get(f"monto_{f['servicio'].pk}") is None:
                self.add_error(f"monto_{f['servicio'].pk}", "Falta el monto.")
        if self.errors:
            return datos
        suma = sum(datos[f"monto_{f['servicio'].pk}"] for f in elegidos)
        if elegidos and suma != self.reserva.monto:
            # 7B
            raise forms.ValidationError(
                f"Los montos suman {suma:g} y la reserva tiene {self.reserva.monto:g} "
                f"{self.reserva.moneda}: la diferencia es "
                f"{abs(self.reserva.monto - suma):g}."
            )
        return datos
