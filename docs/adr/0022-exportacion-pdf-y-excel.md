# ADR 0022 - Exportación a PDF con WeasyPrint y a Excel con openpyxl

Estado: aceptado
Fecha: 2026-12-16

## Contexto

La manager exporta la hoja de ruta, la agenda del día y la agenda de un chofer
(CU-09.01 a 09.03). Cada archivo sale en PDF y en Excel, con el mismo contenido. La
exportación se mantiene en todas las versiones del sistema (R12). En Excel, la agenda del
día es una sola hoja compacta, con formato, lista para copiar y pegar como imagen en un
mensaje (CU-09.02).

Pesan además estas condiciones:

- **Una sola persona.** Pocas tecnologías e interfaz generada en el servidor (R19,
  ADR 0002).
- **Escala chica.** Archivos de un día, con hasta 60 reservas (R21).
- **Datos reales.** Los archivos llevan montos y datos de pasajeros y contactos (R13). El
  sistema no registra quién exporta ni cuándo (CU-09). Nada de eso va al repositorio
  (R24).

## Opciones consideradas

Para el PDF:

- **WeasyPrint.** Convierte HTML y CSS en PDF. Usa las plantillas de Django, el mismo
  motor que el resto de la aplicación web. No necesita un navegador. Pide librerías del
  sistema en la imagen.
- **Chromium con Playwright.** Descartada. Suma un navegador sin cabeza a la imagen, con
  mucho peso y más superficie de ataque.
- **ReportLab.** Descartada. El PDF se dibuja a mano desde el código, sin plantillas.

Para el Excel:

- **openpyxl.** Escribe archivos .xlsx nativos, con formato.
- **CSV.** Descartada. No lleva formato, y CU-09.02 pide una hoja compacta con formato.

## Decisión

El PDF se genera con WeasyPrint, a partir de plantillas HTML de Django. El Excel se genera
con openpyxl, en formato .xlsx.

Reglas operativas:

- **Mismo contenido.** El PDF y el Excel de cada caso llevan los mismos datos (R12).
- **De la última versión publicada.** Los archivos salen de la foto JSON de la última
  versión publicada del día. Los cambios sin publicar no figuran. La marca de revisión
  sale del servicio actual. Agregado, cambiado y cancelado salen de comparar con la foto
  de la versión 1.
- **En el pedido.** Los archivos se generan en el pedido, sin cola de tareas. Son archivos
  de un día, chicos.
- **Sin guardar.** Los archivos no se guardan en el servidor. Se generan y se descargan.
- **Pruebas.** Usan datos inventados (R24).

## Consecuencias

- **Imagen.** El Dockerfile suma `libpango-1.0-0`, `libpangoft2-1.0-0`,
  `libharfbuzz-subset0` y `fonts-dejavu-core` al `apt-get`. La imagen crece del orden de
  40 a 60 MB.
- **Dependencias.** Suma WeasyPrint y openpyxl, que Dependabot actualiza (ADR 0017).
- **Gunicorn.** Una exportación a PDF ocupa un worker unos instantes. Por eso el paso 2.5
  corre Gunicorn con 3 workers.
- **Plan.** La tajada 4c aplica esta decisión (CU-09.01 a 09.03).

## Se reabre si

- Generar un archivo tarda tanto que bloquea a otros usuarios con 3 workers.
- WeasyPrint deja de mantenerse o no reproduce el formato que piden los casos de uso.
