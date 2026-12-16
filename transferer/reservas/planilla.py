"""Leer la lista de pasajeros de una planilla (CU-03.03, 3B y 3C).

Formato: una fila por pasajero con las columnas nombre, apellido, nacionalidad,
documento, teléfono y observación, en ese orden. Si la primera fila es de títulos, se
salta. Excel (.xlsx) o texto separado por comas o punto y coma (.csv).
"""

import csv
import io
import zipfile
from itertools import islice

from openpyxl import load_workbook

COLUMNAS = [
    "nombre",
    "apellido",
    "nacionalidad",
    "documento",
    "telefono",
    "observacion",
]
TITULOS = {"nombre", "nombres", "apellido", "apellidos"}
# Una lista de un vehículo, con margen
MAXIMO = 200
# Topes para que un archivo armado no tumbe el servidor
MAXIMO_BYTES = 1024 * 1024
MAXIMO_DESCOMPRIMIDO = 20 * 1024 * 1024
# Filas leídas como máximo, contando las vacías y la de títulos
LEIDAS = MAXIMO * 2 + 1


class PlanillaIlegible(Exception):
    pass


def _texto(valor):
    if valor is None:
        return ""
    if isinstance(valor, float) and valor.is_integer():
        # Excel guarda los documentos y teléfonos como números
        valor = int(valor)
    return str(valor).strip()


def _filas_excel(contenido):
    mensaje = "El archivo no es una planilla de Excel válida."
    try:
        with zipfile.ZipFile(io.BytesIO(contenido)) as comprimido:
            total = sum(i.file_size for i in comprimido.infolist())
        if total > MAXIMO_DESCOMPRIMIDO:
            raise PlanillaIlegible("La planilla es demasiado grande.")
        libro = load_workbook(io.BytesIO(contenido), read_only=True, data_only=True)
        try:
            hoja = libro.worksheets[0]
            filas = hoja.iter_rows(values_only=True, max_col=len(COLUMNAS))
            return [list(fila) for fila in islice(filas, LEIDAS)]
        finally:
            libro.close()
    except PlanillaIlegible:
        raise
    except Exception as error:
        # Un archivo roto o armado a mano puede fallar de muchas formas (3C)
        raise PlanillaIlegible(mensaje) from error


def _filas_csv(contenido):
    for codificacion in ("utf-8-sig", "cp1252"):
        try:
            texto = contenido.decode(codificacion)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise PlanillaIlegible("No se pudo leer el texto del archivo.")
    primera = texto.split("\n", 1)[0]
    separador = ";" if primera.count(";") > primera.count(",") else ","
    try:
        lector = csv.reader(io.StringIO(texto), delimiter=separador)
        return list(islice(lector, LEIDAS))
    except csv.Error as error:
        raise PlanillaIlegible("El archivo no es un CSV válido.") from error


def leer(archivo):
    """Los pasajeros de la planilla, como diccionarios con las COLUMNAS."""
    nombre = (archivo.name or "").lower()
    if archivo.size > MAXIMO_BYTES:
        raise PlanillaIlegible("La planilla pesa más de 1 MB.")
    contenido = archivo.read()
    if nombre.endswith(".xlsx"):
        filas = _filas_excel(contenido)
    elif nombre.endswith((".csv", ".txt")):
        filas = _filas_csv(contenido)
    else:
        raise PlanillaIlegible("La planilla tiene que ser un archivo .xlsx o .csv.")
    filas = [[_texto(v) for v in fila][: len(COLUMNAS)] for fila in filas]
    filas = [fila for fila in filas if any(fila)]
    # Las vacías no cuentan; si se cortó la lectura, la planilla era más larga
    if len(filas) > MAXIMO + 1:
        raise PlanillaIlegible(f"La planilla tiene más de {MAXIMO} filas.")
    if filas and filas[0][0].lower() in TITULOS:
        filas = filas[1:]
    if not filas:
        raise PlanillaIlegible("La planilla no tiene pasajeros.")
    if len(filas) > MAXIMO:
        raise PlanillaIlegible(f"La planilla tiene más de {MAXIMO} filas.")
    return [
        dict(zip(COLUMNAS, fila + [""] * (len(COLUMNAS) - len(fila)), strict=True))
        for fila in filas
    ]
