"""Datos de demostración inventados (plan, paso 2.4). Se puede correr varias veces."""

from datetime import datetime, time, timedelta
from decimal import Decimal

from django.conf import settings
from django.contrib.gis.geos import Point
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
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
from transferer.cuentas.models import Chofer
from transferer.despacho import servicios
from transferer.despacho.models import Servicio
from transferer.reservas.models import ParteReserva, Reserva

Lista = ElementoLista.Lista

CLIENTES = [
    ("Agencia Faro Austral", "agencia", "0000 410200", "30-71234567-0"),
    ("Viajes Canal Sur", "agencia", "0000 420300", "30-70987654-1"),
    ("Hotel Bahía Lenga", "hotel", "0000 430400", ""),
    ("Hostería Viento Sur", "hotel", "0000 440500", ""),
    ("Constructora Andina", "empresa", "", "30-65432198-7"),
    ("Mariana Quiroga", "particular", "0000 15 600700", ""),
]

CONTACTOS = [
    ("Lucía Paz", "0000 15 400100", "Agencia Faro Austral"),
    ("Tomás Ruiz", "0000 15 400200", "Agencia Faro Austral"),
    ("Carla Medina", "0000 15 400300", "Viajes Canal Sur"),
    ("Pablo Ortega", "0000 15 400400", None),
]

PROVEEDORES = [
    ("Remises del Canal", "0000 555000"),
    ("Néstor Gallardo", "0000 15 555100"),
]

# Nombre, tipo, país, longitud, latitud
LUGARES = [
    ("Aeropuerto de Ushuaia", "Aeropuerto", "AR", -68.2958, -54.8433),
    ("Muelle Comercial", "Muelle", "AR", -68.3030, -54.8068),
    ("Hotel Bahía Lenga", "Hotel", "AR", -68.3205, -54.8101),
    ("Hostería Viento Sur", "Hotel", "AR", -68.3402, -54.8015),
    ("Centro de esquí Cerro Blanco", "Centro de esquí", "AR", -68.0310, -54.7165),
    ("Tolhuin", "Ciudad", "AR", -67.1970, -54.5110),
    ("Río Grande", "Ciudad", "AR", -67.7095, -53.7877),
    ("Terminal de Punta Arenas", "Ciudad", "CL", -70.9110, -53.1626),
]

# Patente, categoría, capacidad
VEHICULOS = [
    ("AA 101 TR", "Combi", 15),
    ("AA 102 TR", "Combi", 15),
    ("AB 201 TR", "Minibús", 19),
    ("AC 301 TR", "Camioneta", 7),
    ("AD 401 TR", "Auto", 4),
    ("AE 501 TR", "Minibús", 24),
]


# Nombre, apellido, teléfono, vehículo habitual. Sin usuarios de la web: una contraseña
# conocida no puede llegar a una instalación.
CHOFERES = [
    ("Marta", "Ibáñez", "0000 15 700100", "AA 101 TR"),
    ("Diego", "Ferraro", "0000 15 700200", "AA 102 TR"),
    ("Sofía", "Quiroga", "0000 15 700300", "AB 201 TR"),
    ("Rubén", "Acosta", "0000 15 700400", "AE 501 TR"),
    ("Lorena", "Vidal", "0000 15 700500", None),
]


# Nombre de referencia, cliente, tipo de traslado, modalidad, origen, destino,
# pasajeros, quién cobra, moneda, monto y partes. Cada parte: parte, días desde hoy,
# hora, vuelo y hora del vuelo.
RESERVAS = [
    (
        "Familia Ríos",
        "Agencia Faro Austral",
        "transfer_in",
        "individual",
        "Aeropuerto de Ushuaia",
        "Hotel Bahía Lenga",
        4,
        "chofer",
        "ARS",
        "85000",
        [("ida", 1, "10:30", "XX 1001", "10:05")],
    ),
    (
        "Grupo Andes",
        "Viajes Canal Sur",
        "transfer_out",
        "grupal",
        "Hostería Viento Sur",
        "Aeropuerto de Ushuaia",
        12,
        "oficina",
        "USD",
        None,
        [("ida", 1, "06:15", "XX 2002", "08:40")],
    ),
    (
        "Pareja Méndez",
        "Hotel Bahía Lenga",
        "centro_turistico",
        "individual",
        "Hotel Bahía Lenga",
        "Centro de esquí Cerro Blanco",
        2,
        "chofer",
        "ARS",
        "40000",
        [("ida", 1, "09:00", "", None), ("vuelta", 1, "17:30", "", None)],
    ),
    (
        "Crucero Austral",
        "Agencia Faro Austral",
        "desembarque",
        "grupal",
        "Muelle Comercial",
        "Hotel Bahía Lenga",
        15,
        "oficina",
        "USD",
        "600",
        [("ida", 2, "08:00", "", None)],
    ),
    (
        "Equipo de obra",
        "Constructora Andina",
        "interurbano",
        "grupal",
        "Hotel Bahía Lenga",
        "Río Grande",
        7,
        "oficina",
        "ARS",
        "320000",
        [("ida", 2, "07:00", "", None)],
    ),
    (
        "Señora Quiroga",
        "Mariana Quiroga",
        "interurbano",
        "individual",
        "Hotel Bahía Lenga",
        "Terminal de Punta Arenas",
        1,
        "chofer",
        "CLP",
        "95000",
        [("ida", 3, "05:30", "", None)],
    ),
]


# Servicios de mañana: reservas que cubre (nombre y parte), inicio, fin, chofer y
# vehículo. Uno queda sin asignar y la vuelta de Pareja Méndez, sin cubrir.
SERVICIOS = [
    ([("Grupo Andes", "ida")], "06:00", "07:15", "Acosta", "AE 501 TR"),
    ([("Pareja Méndez", "ida")], "08:45", "09:45", "Ibáñez", "AA 101 TR"),
    ([("Familia Ríos", "ida")], "10:15", "11:15", None, None),
]


class Command(BaseCommand):
    help = "Carga datos de demostración inventados. No borra nada y no duplica."

    @transaction.atomic
    def handle(self, *args, **options):
        # Mezclar datos inventados con los reales de una instalación no tiene arreglo
        if not settings.DEBUG:
            raise CommandError("Solo corre en desarrollo (DEBUG activado).")
        for nombre, tipo, telefono, documento in CLIENTES:
            Cliente.objects.update_or_create(
                nombre=nombre,
                defaults={"tipo": tipo, "telefono": telefono, "documento": documento},
            )
        for nombre, telefono, cliente in CONTACTOS:
            Contacto.objects.update_or_create(
                nombre=nombre,
                defaults={
                    "telefono": telefono,
                    "cliente": Cliente.objects.get(nombre=cliente) if cliente else None,
                },
            )
        for nombre, telefono in PROVEEDORES:
            Proveedor.objects.update_or_create(
                nombre=nombre, defaults={"telefono": telefono}
            )
        for nombre, tipo, pais, longitud, latitud in LUGARES:
            Lugar.objects.update_or_create(
                nombre=nombre,
                defaults={
                    "tipo": ElementoLista.objects.get(
                        lista=Lista.TIPO_LUGAR, nombre=tipo
                    ),
                    "pais": pais,
                    "ubicacion": Point(longitud, latitud, srid=4326),
                },
            )
        for patente, categoria, capacidad in VEHICULOS:
            Vehiculo.objects.update_or_create(
                patente=patente,
                defaults={
                    "categoria": ElementoLista.objects.get(
                        lista=Lista.CATEGORIA_VEHICULO, nombre=categoria
                    ),
                    "capacidad": capacidad,
                },
            )
        vehiculo = Vehiculo.objects.get(patente="AE 501 TR")
        if not vehiculo.periodos.exists():
            inicio = timezone.localtime().replace(
                hour=8, minute=0, second=0, microsecond=0
            )
            PeriodoNoDisponible.objects.create(
                vehiculo=vehiculo,
                desde=inicio + timedelta(days=3),
                hasta=inicio + timedelta(days=4, hours=10),
                motivo="Mantenimiento de los 100.000 km",
            )
        for nombre, apellido, telefono, patente in CHOFERES:
            habitual = Vehiculo.objects.get(patente=patente) if patente else None
            chofer = Chofer.objects.filter(
                usuario__nombre=nombre, usuario__apellido=apellido
            ).first()
            if chofer:
                chofer.telefono, chofer.vehiculo_habitual = telefono, habitual
                chofer.save()
            else:
                Chofer.objects.crear(nombre, apellido, telefono, habitual)
        self.reservas()
        self.servicios()
        self.stdout.write(self.style.SUCCESS("Datos de demostración cargados."))

    def reservas(self):
        hoy = timezone.localdate()
        for (
            nombre,
            cliente,
            tipo,
            modalidad,
            origen,
            destino,
            pasajeros,
            quien_cobra,
            moneda,
            monto,
            partes,
        ) in RESERVAS:
            reserva, _ = Reserva.objects.update_or_create(
                nombre_referencia=nombre,
                defaults={
                    "cliente": Cliente.objects.get(nombre=cliente),
                    "tipo_traslado": tipo,
                    "modalidad": modalidad,
                    "sentido": "ida_y_vuelta" if len(partes) == 2 else "ida",
                    "origen": Lugar.objects.get(nombre=origen),
                    "destino": Lugar.objects.get(nombre=destino),
                    "cantidad_pasajeros": pasajeros,
                    "barco": "Crucero de demostración" if tipo == "desembarque" else "",
                    "hora_barco": time(7, 0) if tipo == "desembarque" else None,
                    "quien_cobra": quien_cobra,
                    "moneda": moneda,
                    "monto": Decimal(monto) if monto else None,
                },
            )
            for parte, dias, hora, vuelo, hora_vuelo in partes:
                fecha_hora = datetime.combine(
                    hoy + timedelta(days=dias), time.fromisoformat(hora)
                )
                ParteReserva.objects.update_or_create(
                    reserva=reserva,
                    parte=parte,
                    defaults={
                        "fecha_hora": timezone.make_aware(fecha_hora),
                        "vuelo": vuelo,
                        "hora_vuelo": time.fromisoformat(hora_vuelo)
                        if hora_vuelo
                        else None,
                    },
                )

    def servicios(self):
        manana = timezone.localdate() + timedelta(days=1)
        for cubre, inicio, fin, chofer, patente in SERVICIOS:
            partes = [
                ParteReserva.objects.get(reserva__nombre_referencia=nombre, parte=parte)
                for nombre, parte in cubre
            ]
            if servicios.cubren(partes).exists():
                continue
            servicio = Servicio(
                dia=manana,
                inicio_estimado=timezone.make_aware(
                    datetime.combine(manana, time.fromisoformat(inicio))
                ),
                fin_estimado=timezone.make_aware(
                    datetime.combine(manana, time.fromisoformat(fin))
                ),
                chofer=Chofer.objects.get(usuario__apellido=chofer) if chofer else None,
                vehiculo=Vehiculo.objects.get(patente=patente) if patente else None,
            )
            servicios.guardar_itinerario(servicio, servicios.proponer(partes))
