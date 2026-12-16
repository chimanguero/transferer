"""El contenido de la hoja de ruta y de las agendas (CU-09.01 a 09.03).

Sale de la foto de la última versión publicada del día (decisión 415). El PDF y el Excel
se dibujan desde el mismo contenido, así llevan los mismos datos (ADR 0022).
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

from django.utils import formats, timezone

from transferer.despacho import publicacion
from transferer.despacho.models import Servicio, Version

AGREGADO = "Agregado"
CAMBIADO = "Cambiado"
CANCELADO = "Cancelado"
EN_REVISION = "En revisión por la oficina"
PEDIDO_DE_BORRADO = "Borrá este archivo al terminar el día."

# Sin montos ni datos de contacto (CU-09.01, R13)
COLUMNAS_HOJA = [
    "Reserva",
    "Tipo de traslado",
    "Cliente o barco",
    "Pasajeros",
    "Sube",
    "Baja",
    "Vuelo",
    "Observaciones",
    "Nombres de los pasajeros",
]
# Lo que ve cualquier chofer en la tablet (CU-09.02, CU-09.03, R13)
COLUMNAS_AGENDA = [
    "Reserva",
    "Tipo de traslado",
    "Barco",
    "Vuelo",
    "Modalidad",
    "Pasajeros",
    "Sube",
    "Baja",
    "Contacto",
    "Teléfono",
    "Observaciones",
    "Monto",
    "Lista de pasajeros",
]


@dataclass
class ServicioExportado:
    inicio: str
    encabezado: list[str]
    marcas: list[str]
    paradas: list[str] = field(default_factory=list)
    filas: list[list[str]] = field(default_factory=list)
    # Columnas que van en el encabezado porque todas las reservas las tienen iguales
    en_encabezado: set[int] = field(default_factory=set)


@dataclass
class Archivo:
    nombre: str
    titulo: str
    subtitulo: str
    columnas: list[str]
    servicios: list[ServicioExportado]
    pie: str = ""


def _hora(valor):
    return f"{datetime.fromisoformat(valor):%H:%M}" if valor else ""


def monto(valor, moneda):
    """Con su moneda (R10). Separador de miles y decimales solo si los hay."""
    if not valor or not Decimal(valor):
        # Sin cargo o cero en este servicio: sin monto (CU-09.03)
        return ""
    numero = Decimal(valor)
    decimales = 0 if numero == numero.to_integral_value() else 2
    texto = formats.number_format(numero, decimales, use_l10n=True, force_grouping=True)
    return f"{moneda} {texto}"


def marcas(foto, primera, en_revision):
    """Los cambios desde la versión 1 del día (CU-09.01) y la revisión (RF5.26)."""
    lista = []
    if foto["cancelado"]:
        lista.append(CANCELADO)
    elif primera is None:
        lista.append(AGREGADO)
    elif foto != primera:
        lista.append(CAMBIADO)
    if en_revision:
        lista.append(EN_REVISION)
    return lista


def _en_comun(valores):
    distintos = set(valores)
    return distintos.pop() if len(distintos) == 1 else None


def _con_hora(dato, hora):
    """El vuelo o el barco con su hora (CU-03.01, 4). Las versiones publicadas antes de
    sumar la hora no la tienen."""
    if not dato:
        return ""
    return f"{dato}, {hora}" if hora else dato


def _vuelo(r):
    return _con_hora(r["vuelo"], r.get("hora_vuelo"))


def _barco(r):
    return _con_hora(r["barco"], r.get("hora_barco"))


def _cliente_o_barco(r):
    return _barco(r) or r["cliente"]


def _fila_hoja(r, comun):
    return [
        r["nombre_referencia"],
        "" if comun["tipo"] else r["tipo_traslado"],
        "" if comun["cliente"] else _cliente_o_barco(r),
        str(r["cantidad_pasajeros"]),
        r["subida"],
        r["bajada"],
        _vuelo(r),
        r["observaciones"] or "",
        _lista(r, completa=False),
    ]


def _fila_agenda(r):
    return [
        r["nombre_referencia"],
        r["tipo_traslado"],
        _barco(r),
        _vuelo(r),
        r["modalidad"],
        str(r["cantidad_pasajeros"]),
        r["subida"],
        r["bajada"],
        r["contacto"] or "",
        r["telefono"] or "",
        r["observaciones"] or "",
        monto(r["monto_a_cobrar"], r["moneda_a_cobrar"]),
        _lista(r),
    ]


def _lista(r, completa=True):
    """Nombre, documento, teléfono y observación de cada pasajero (CU-09.03, R13). La
    hoja de ruta, solo el nombre y la observación (CU-09.01). Las versiones publicadas
    antes de la lista no la tienen."""
    return "\n".join(
        ", ".join(
            dato
            for dato in [
                p["nombre"] or "Sin nombre",
                f"doc. {p['documento']}" if completa and p["documento"] else "",
                f"tel. {p['telefono']}" if completa and p["telefono"] else "",
                p["observacion"],
                p.get("propio", ""),
            ]
            if dato
        )
        for p in r.get("pasajeros", [])
    )


def _quien(foto):
    # Tercerizado, el proveedor en lugar del chofer y el vehículo (CU-09.01, CU-09.02)
    if foto.get("proveedor"):
        return [f"Tercerizado a {foto['proveedor']}"]
    return [foto["chofer"] or "Sin chofer", foto["vehiculo"] or "Sin vehículo"]


def _servicios(version, completo, chofer_id=None):
    fotos = version.hoja_de_ruta["servicios"]
    primera = (
        version
        if version.numero == 1
        else Version.objects.get(dia=version.dia, numero=1)
    ).hoja_de_ruta["servicios"]
    en_revision = {
        str(pk)
        for pk in Servicio.objects.filter(
            pk__in=fotos.keys(), en_revision_desde__isnull=False
        ).values_list("pk", flat=True)
    }
    lista = []
    for pk, foto in fotos.items():
        if chofer_id is not None and foto["chofer_id"] != str(chofer_id):
            continue
        reservas = foto["reservas"]
        horario = f"{_hora(foto['inicio'])} a {_hora(foto['fin'])}"
        en_encabezado = set()
        if completo:
            encabezado = [horario, *_quien(foto)]
            filas = [_fila_agenda(r) for r in reservas]
        else:
            # Lo que todas las reservas tienen igual va una vez (CU-09.01)
            comun = {
                "tipo": _en_comun(r["tipo_traslado"] for r in reservas),
                "cliente": _en_comun(_cliente_o_barco(r) for r in reservas),
            }
            encabezado = [
                horario,
                *_quien(foto),
                *(v for v in (comun["cliente"], comun["tipo"]) if v),
            ]
            filas = [_fila_hoja(r, comun) for r in reservas]
            en_encabezado = {
                indice
                for indice, clave in ((1, "tipo"), (2, "cliente"))
                if comun[clave]
            }
        lista.append(
            ServicioExportado(
                inicio=foto["inicio"],
                encabezado=encabezado,
                marcas=marcas(foto, primera.get(pk), pk in en_revision),
                paradas=[
                    f"{_hora(p['hora'])} {p['lugar']}".strip() for p in foto["paradas"]
                ]
                if completo
                else [],
                filas=filas,
                en_encabezado=en_encabezado,
            )
        )
    return sorted(lista, key=lambda s: s.inicio)


def _subtitulo(version):
    publicada = timezone.localtime(version.publicada)
    return (
        f"Versión {version.numero}, publicada por "
        f"{version.publicada_por.get_full_name()} el {publicada:%d/%m %H:%M}."
    )


def _fecha(dia):
    return formats.date_format(dia, "l j \\d\\e F \\d\\e Y")


def hoja_de_ruta(version):
    """CU-09.01. Sin montos ni datos de contacto."""
    return Archivo(
        nombre=f"hoja-de-ruta-{version.dia.isoformat()}-v{version.numero}",
        titulo=f"Hoja de ruta del {_fecha(version.dia)}",
        subtitulo=_subtitulo(version),
        columnas=COLUMNAS_HOJA,
        servicios=_servicios(version, completo=False),
    )


def agenda(version):
    """CU-09.02. Todos los servicios, con lo que ve cualquier chofer."""
    return Archivo(
        nombre=f"agenda-{version.dia.isoformat()}-v{version.numero}",
        titulo=f"Agenda del {_fecha(version.dia)}",
        subtitulo=_subtitulo(version),
        columnas=COLUMNAS_AGENDA,
        servicios=_servicios(version, completo=True),
    )


def agenda_de_chofer(version, chofer, nombre_archivo):
    """CU-09.03. Solo sus servicios; None si no tiene ninguno."""
    servicios = _servicios(version, completo=True, chofer_id=chofer.pk)
    if not servicios:
        return None
    return Archivo(
        nombre=f"agenda-{nombre_archivo}-{version.dia.isoformat()}-v{version.numero}",
        titulo=f"Agenda de {chofer} del {_fecha(version.dia)}",
        subtitulo=_subtitulo(version),
        columnas=COLUMNAS_AGENDA,
        servicios=servicios,
        pie=PEDIDO_DE_BORRADO,
    )


# CU-09.04 y CU-09.05. Salen de los datos actuales, publicados o no


# Sin montos ni documentos ni teléfonos de pasajeros (RF9.4)
COLUMNAS_TERCERIZADOS = [
    "Reserva",
    "Tipo de traslado",
    "Barco",
    "Vuelo",
    "Modalidad",
    "Pasajeros",
    "Sube",
    "Baja",
    "Contacto",
    "Teléfono",
    "Observaciones",
    "Nombres de los pasajeros",
]
COLUMNAS_FRONTERA = ["Reserva", "Nombre", "Apellido", "Nacionalidad", "Documento"]


def _fila_tercerizado(r):
    return [
        r["nombre_referencia"],
        r["tipo_traslado"],
        _barco(r),
        _vuelo(r),
        r["modalidad"],
        str(r["cantidad_pasajeros"]),
        r["subida"],
        r["bajada"],
        r["contacto"] or "",
        r["telefono"] or "",
        r["observaciones"] or "",
        _lista(r, completa=False),
    ]


def _periodo(desde, hasta):
    if desde == hasta:
        return f"del {_fecha(desde)}"
    return f"del {desde:%d/%m/%Y} al {hasta:%d/%m/%Y}"


def tercerizados(proveedor, servicios_, desde, hasta, nombre_archivo):
    """CU-09.04. Los servicios vigentes tercerizados al proveedor; None si no hay."""
    lista = []
    for servicio in servicios_:
        foto = publicacion.foto(servicio)
        lista.append(
            ServicioExportado(
                inicio=foto["inicio"],
                encabezado=[
                    f"{servicio.dia:%d/%m} {_hora(foto['inicio'])} a "
                    f"{_hora(foto['fin'])}"
                ],
                marcas=[],
                paradas=[
                    f"{_hora(p['hora'])} {p['lugar']}".strip() for p in foto["paradas"]
                ],
                filas=[_fila_tercerizado(r) for r in foto["reservas"]],
            )
        )
    if not lista:
        return None
    return Archivo(
        nombre=f"tercerizados-{nombre_archivo}-{desde.isoformat()}"
        + ("" if desde == hasta else f"-{hasta.isoformat()}"),
        titulo=f"Servicios para {proveedor} {_periodo(desde, hasta)}",
        subtitulo="Datos al "
        f"{timezone.localtime():%d/%m/%Y %H:%M}. Sin el valor de las reservas.",
        columnas=COLUMNAS_TERCERIZADOS,
        servicios=sorted(lista, key=lambda s: s.inicio),
    )


def frontera(servicio, reservas_):
    """CU-09.05. Nombre, apellido, nacionalidad y documento de los pasajeros de las
    reservas del servicio que cruzan a Chile."""
    if servicio.proveedor:
        quien = [f"Tercerizado a {servicio.proveedor}"]
    else:
        quien = [
            servicio.vehiculo.patente if servicio.vehiculo else "Sin vehículo",
            str(servicio.chofer) if servicio.chofer else "Sin chofer",
        ]
    filas = [
        [str(reserva), p.nombre, p.apellido, p.nacionalidad, p.documento]
        for reserva in reservas_
        for p in reserva.pasajeros.all()
    ]
    inicio = timezone.localtime(servicio.inicio_estimado)
    fin = timezone.localtime(servicio.fin_estimado)
    return Archivo(
        nombre=f"frontera-{servicio.dia.isoformat()}-{inicio:%H%M}",
        titulo=f"Lista de pasajeros para la frontera del {_fecha(servicio.dia)}",
        subtitulo=f"Datos al {timezone.localtime():%d/%m/%Y %H:%M}.",
        columnas=COLUMNAS_FRONTERA,
        servicios=[
            ServicioExportado(
                inicio=servicio.inicio_estimado.isoformat(),
                encabezado=[f"{inicio:%H:%M} a {fin:%H:%M}", *quien],
                marcas=[],
                filas=filas,
            )
        ],
        pie=PEDIDO_DE_BORRADO,
    )
