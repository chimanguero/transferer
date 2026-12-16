"""El mismo archivo en PDF, con WeasyPrint, y en Excel, con openpyxl (ADR 0022)."""

from io import BytesIO

from django.template.loader import render_to_string
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from weasyprint import HTML

PDF = "application/pdf"
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def pdf(archivo):
    html = render_to_string("reportes/archivo.html", {"archivo": archivo})
    return HTML(string=html).write_pdf()


# Una sola hoja compacta, lista para copiar como imagen (CU-09.02)
NEGRITA = Font(bold=True)
TITULO = Font(bold=True, size=14)
SUAVE = Font(color="47524D")
ENCABEZADO_SERVICIO = PatternFill("solid", fgColor="E9EEEC")
ENCABEZADO_COLUMNAS = PatternFill("solid", fgColor="111614")
LINEA = Border(bottom=Side(style="thin", color="CDD6D2"))
AJUSTADO = Alignment(wrap_text=True, vertical="top")


def xlsx(archivo):
    libro = Workbook()
    hoja = libro.active
    hoja.title = "Hoja de ruta" if archivo.nombre.startswith("hoja") else "Agenda"
    ancho = len(archivo.columnas)

    hoja.append([archivo.titulo])
    hoja.cell(hoja.max_row, 1).font = TITULO
    hoja.append([archivo.subtitulo])
    hoja.cell(hoja.max_row, 1).font = SUAVE
    hoja.append([])
    hoja.append(archivo.columnas)
    for columna in range(1, ancho + 1):
        celda = hoja.cell(hoja.max_row, columna)
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = ENCABEZADO_COLUMNAS

    for servicio in archivo.servicios:
        hoja.append([" - ".join([*servicio.encabezado, *servicio.marcas])])
        fila = hoja.max_row
        hoja.merge_cells(start_row=fila, start_column=1, end_row=fila, end_column=ancho)
        hoja.cell(fila, 1).font = NEGRITA
        hoja.cell(fila, 1).fill = ENCABEZADO_SERVICIO
        if servicio.paradas:
            hoja.append(["Paradas: " + "; ".join(servicio.paradas)])
            fila = hoja.max_row
            hoja.merge_cells(
                start_row=fila, start_column=1, end_row=fila, end_column=ancho
            )
            hoja.cell(fila, 1).alignment = AJUSTADO
        for datos in servicio.filas:
            hoja.append(datos)
            for columna in range(1, ancho + 1):
                celda = hoja.cell(hoja.max_row, columna)
                celda.alignment = AJUSTADO
                celda.border = LINEA

    if archivo.pie:
        hoja.append([])
        hoja.append([archivo.pie])
        hoja.cell(hoja.max_row, 1).font = NEGRITA

    for columna, nombre in enumerate(archivo.columnas, start=1):
        largos = [len(nombre)] + [
            len(s.filas[i][columna - 1])
            for s in archivo.servicios
            for i in range(len(s.filas))
        ]
        hoja.column_dimensions[get_column_letter(columna)].width = min(
            max(largos) + 2, 40
        )
    hoja.freeze_panes = "A5"
    # Lo que carga el usuario es texto: nunca una fórmula, aunque empiece con "="
    for fila in hoja.iter_rows():
        for celda in fila:
            if isinstance(celda.value, str):
                celda.data_type = "s"

    salida = BytesIO()
    libro.save(salida)
    return salida.getvalue()
