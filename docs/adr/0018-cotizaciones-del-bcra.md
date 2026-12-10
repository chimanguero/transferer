# ADR 0018 - Cotizaciones del BCRA: API de Estadísticas Cambiarias

Estado: aceptado
Fecha: 2026-12-08

## Contexto

Un cobro en otra moneda que la de su reserva guarda cuánto cubre en la moneda de la
reserva, con una sola cotización del par (R10). Cada mañana el servidor guarda la
cotización oficial de las monedas de la operación (RF7.4, CU-07.04). Si no la obtiene,
sigue vigente la última guardada y el sistema avisa (RF7.5). La manager puede fijar la
cotización del día (CU-07.05). La hora de la carga y los reintentos son parámetros
(CU-10.04).

La fuente es la API pública de Estadísticas Cambiarias del BCRA, versión 1.0. Según su
manual oficial no pide autenticación y controla el tráfico por dirección IP.

## Opciones consideradas

- **Campo `tipoCotizacion`.** Da los pesos por unidad de la moneda. El manual no lo
  define con palabras. Se comprobó con los datos: en el EUR, `tipoPase` multiplicado
  por la cotización del USD da su `tipoCotizacion`. Es lo que R10 necesita para los
  pares con ARS.
- **Campo `tipoPase`.** Es la equivalencia contra el dólar. Descartada: no da pesos.
- **Pares sin ARS, como USD y CLP entre sí.** Descartada la carga automática. Los carga
  la manager en cada cobro (CU-07.02, 6B) o al corregir un cobro (CU-07.06, 2C).

## Decisión

El servidor obtiene las cotizaciones de USD y CLP con la API de Estadísticas Cambiarias
del BCRA y guarda el campo `tipoCotizacion`, en pesos por unidad de la moneda.

- **Consulta del día.** `GET https://api.bcra.gob.ar/estadisticascambiarias/v1.0/Cotizaciones?fecha=AAAA-MM-DD`.
  Sin `fecha` devuelve la última publicada. La respuesta trae `results.fecha` y
  `results.detalle[]`, y cada elemento del detalle trae `codigoMoneda`, `descripcion`,
  `tipoPase` y `tipoCotizacion`.
- **Consulta por moneda.** `GET https://api.bcra.gob.ar/estadisticascambiarias/v1.0/Cotizaciones/{moneda}?fechadesde=AAAA-MM-DD&fechahasta=AAAA-MM-DD`.
  Devuelve las cotizaciones de una moneda en un rango de fechas.

Reglas operativas:

- **Sin autenticación.** La tarea no usa ni guarda ninguna clave.
- **Control de tráfico por IP.** La tarea hace una consulta por día, con todas las
  monedas.
- **Consulta con la fecha del día.** La tarea pide `Cotizaciones?fecha=` con la fecha de
  la operación. Sin fecha, la API devuelve la última publicada, que en un día sin
  publicación es la de un día anterior.
- **Días sin publicación.** En un fin de semana o un feriado la API responde 200 con
  `fecha` nula y `detalle` vacío. No es una falla. Sigue vigente la última publicada,
  sin reintentos ni aviso (CU-07.04, 3B).
- **Fallas.** Un error o la falta de respuesta en un día hábil sigue CU-07.04, 3A:
  reintentos hasta la hora límite y avisos a la manager y al administrador.
- **Pares sin ARS.** No tienen carga automática ni cotización vigente.
- **Parámetros.** La hora de la carga, el intervalo de los reintentos y la hora límite
  los fija el administrador (CU-10.04).

## Consecuencias

- **Expansión de finanzas.** Las cotizaciones salen de la primera versión junto con los
  cobros. La decisión se aplica cuando se construya esa expansión.
- **Tarea programada.** La carga corre como una tarea del ADR 0015 y deja su ejecución en
  `EjecucionTarea`.
- **Pruebas.** Las pruebas usan respuestas de ejemplo, con datos inventados, para el día
  con cotización, el día vacío y el error (R24).
- **Documentos.** CU-07.04 y CU-10.04 ya dicen lo mismo que este ADR. Si cambia la
  versión de la API, cambia el endpoint de este ADR.

## Se reabre si

- El BCRA cambia o retira la API, o empieza a pedir autenticación.
- El control de tráfico por IP bloquea las consultas de la tarea.
