# Módulo 9. Reportes y estadísticas

Casos de uso de la exportación de la hoja de ruta, las agendas, los servicios
tercerizados y la lista de pasajeros para la frontera, de las estadísticas de un período y
de la exportación de cualquier listado. Las convenciones están en `README.md`.

Los siete casos corren en la aplicación web. Ningún caso de este módulo corre en la
tablet. No llevan extensiones sin señal (R1) ni de tablet apagada (R3). Donde figura la
manager, también actúa el administrador. Dirección solo consulta, y exporta la hoja de
ruta, las estadísticas y los listados que ve.

Ningún caso cambia reservas, servicios, hechos ni cobros. El sistema genera el archivo y
el usuario lo descarga. Lo comparte por fuera del sistema, que no envía nada a choferes,
proveedores ni terceros (R14, R18). El sistema no registra quién exporta ni cuándo. Los
archivos se generan en PDF y en Excel. Los horarios van en la hora de la operación (R5).
Todo monto lleva su moneda, y los montos de monedas distintas no se suman. La
consolidación en pesos argentinos queda para la expansión de finanzas (R10). Cada caso
fija lo que lleva su archivo de montos y de datos de pasajeros y contactos, según R13. Los
archivos llevan datos reales de la empresa y nunca van al repositorio. Las pruebas y las
demostraciones usan datos inventados (R24).

## CU-09.01. Exportar la hoja de ruta

| Campo | Contenido |
|---|---|
| Código | CU-09.01 |
| Nombre | Exportar la hoja de ruta |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF9.1 |
| Restricciones | R5, R12, R13, R24 |

**Objetivo.** Exportar a PDF y Excel la hoja de ruta de un día, con su número de versión.

**Reglas.**

- **Qué exporta.** La última versión publicada de la hoja de ruta del día, con la fecha,
  el número de versión y quién la publicó (RF9.1). Los servicios van en orden de hora.
- **Formatos.** PDF y Excel, con el mismo contenido. La exportación se mantiene en todas
  las versiones del sistema (R12).
- **Día sin publicar.** No se exporta. El sistema lo informa.
- **Cada servicio.** La hora y el chofer y el vehículo o, si está tercerizado, el
  proveedor.
- **Cada reserva.** El nombre de referencia, el tipo de traslado, el cliente o, en
  embarque y desembarque, el barco, los nombres de los pasajeros, la cantidad de
  pasajeros, el origen y el destino, el vuelo, si lo lleva, y las observaciones.
- **Datos en común.** Si todas las reservas del servicio tienen el mismo tipo de
  traslado, el mismo cliente o el mismo barco, el servicio lo muestra una vez.
- **Pasajero con lugar o vuelo propio.** Figura con su nombre, su lugar y su vuelo
  (CU-03.03, 3D).
- **Sin montos ni datos de contacto.** No lleva montos, teléfonos ni documentos (R13).
- **Cambios desde la primera versión.** Los servicios agregados o cambiados desde la
  primera versión del día figuran marcados. Los cancelados, con otra marca.
- **Cambios pendientes y servicios afuera.** Los cambios sin publicar no figuran. Un
  servicio en conflicto o sin vehículo y chofer que nunca se publicó no figura. Al
  exportar, el sistema informa los cambios pendientes de publicar (CU-04.10) y los
  servicios que quedaron afuera de la publicación.
- **Servicio en revisión.** Un servicio publicado que después entró en conflicto figura
  con su última versión publicada y la marca de servicio en revisión por la oficina, como
  en la tablet (RF5.26).
- **Servicio cancelado.** Si la versión lleva su cancelación, figura cancelado.
- **Cambio de chofer en curso.** No cambia la asignación ni genera una versión. El
  servicio figura con el chofer asignado. El chofer de cada tramo se ve en los hechos del
  servicio (CU-04.12, 2I).
- **Día posterior al siguiente.** Se exporta igual (CU-04.09, 4B).
- **Desde dónde.** Desde un día publicado en el calendario (CU-04.01) o al publicar el
  día (CU-04.09, 5A).
- **Datos visibles.** La manager y Dirección. De los pasajeros, el archivo lleva solo los
  nombres, con su lugar y su vuelo propios.

## CU-09.02. Exportar la agenda del día

| Campo | Contenido |
|---|---|
| Código | CU-09.02 |
| Nombre | Exportar la agenda del día |
| Actor | Manager |
| Nivel | Breve |
| Requisitos | RF9.2 |
| Restricciones | R5, R12, R13, R18, R24 |

**Objetivo.** Generar el archivo con el resumen de todos los servicios de un día, para que
la manager lo comparta con los choferes.

**Reglas.**

- **Qué lleva.** Los servicios del día de la última versión publicada, con los cambios de
  chofer en curso, en orden de hora y con el número de la versión. De cada servicio, el
  resumen que la tablet muestra de los servicios ajenos: horario, lugares, vehículo,
  chofer del servicio, cantidad de pasajeros y modalidad (CU-05.01).
- **Formatos.** PDF y Excel. En Excel, una sola hoja compacta, lista para copiar y pegar
  como imagen en un mensaje.
- **Sin montos ni datos de pasajeros.** No lleva montos, nombres de referencia ni datos de
  pasajeros y contactos (R13).
- **Día sin publicar, cambios pendientes y servicios afuera.** Como en la hoja de ruta
  (CU-09.01).
- **Servicio tercerizado.** Figura como tercerizado, con el proveedor en lugar del
  vehículo y el chofer.
- **Servicio cancelado.** Si la versión lleva su cancelación, figura cancelado.
- **Cambios desde la primera versión.** Como en la hoja de ruta (CU-09.01).
- **Cambio de chofer en curso.** Desde que el chofer nuevo toma turno con el servicio
  iniciado (CU-01.14), el servicio figura con él como chofer del servicio.
- **Compartir.** La manager comparte el archivo con los choferes por fuera del sistema. El
  sistema no envía nada (R18).
- **Archivo ya compartido.** No cambia con las versiones nuevas. Ante una versión nueva,
  la manager exporta otro.
- **Desde dónde.** Desde un día publicado en el calendario (CU-04.01) o al publicar el
  día (CU-04.09, 5A).
- **Datos visibles.** Lo genera la manager. Lleva lo mismo que cualquier chofer ve en la
  tablet de los servicios ajenos (R13).

## CU-09.03. Exportar la agenda de un chofer

| Campo | Contenido |
|---|---|
| Código | CU-09.03 |
| Nombre | Exportar la agenda de un chofer |
| Actor | Manager |
| Nivel | Breve |
| Requisitos | RF9.3 |
| Restricciones | R5, R10, R12, R13, R18, R24 |

**Objetivo.** Generar el archivo con el detalle de los servicios de un chofer en un día,
para que la manager se lo comparta.

**Reglas.**

- **Qué lleva.** Los servicios del día de la última versión publicada, con los cambios de
  chofer en curso, en los que el chofer es el chofer del servicio, en orden de hora, con
  el número de la versión. De cada servicio, el horario, las paradas en orden, el vehículo
  y, de cada reserva, el nombre de referencia, el tipo de traslado con sus datos propios,
  la modalidad, la cantidad de pasajeros, el contacto con su teléfono, las observaciones
  y los nombres de los pasajeros.
- **Formatos.** PDF y Excel, con el mismo contenido.
- **Datos de pasajeros.** Los nombres, con el lugar y el vuelo propios de quien los tiene
  (CU-03.03, 3D). Sin documentos ni teléfonos de pasajeros, también en las reservas que
  cruzan a Chile (R13).
- **Montos.** El monto de cada reserva que cobra el chofer, con su moneda (R10, R13). En
  una reserva repartida, solo lo que cobra en ese servicio. Las reservas que cobra la
  oficina o el proveedor, las sin cargo y las que tienen monto cero en ese servicio no
  llevan monto.
- **Reserva repartida.** Lleva la cantidad de pasajeros de ese servicio y los nombres de
  toda la reserva, con los de ese servicio resaltados si el reparto los indica (CU-05.01,
  4D).
- **Pedido de borrado.** El archivo lleva una línea que pide borrarlo al terminar el día.
  El sistema no lo controla.
- **Servicios ajenos.** No figuran. El resumen de toda la empresa está en la agenda del
  día (CU-09.02).
- **Servicio tercerizado.** No figura en la agenda de ningún chofer.
- **Día sin publicar, cambios pendientes y servicios afuera.** Como en la hoja de ruta
  (CU-09.01).
- **Servicio en revisión.** Figura con la marca de servicio en revisión por la oficina,
  como en la hoja de ruta (CU-09.01).
- **Servicio cancelado.** Si la versión lleva su cancelación, figura cancelado.
- **Cambios desde la primera versión.** Como en la hoja de ruta (CU-09.01).
- **Cambio de chofer en curso.** Desde que el chofer nuevo toma turno con el servicio
  iniciado (CU-01.14), el servicio figura en su agenda y sale de la del anterior, como en
  la tablet (CU-05.01, 3D y 3E).
- **Chofer sin servicios en el día.** El sistema lo informa y no genera la agenda.
- **Respaldo de la tablet (R12).** Si la tablet falla en la ruta, el chofer sigue con la
  agenda. La manager registra los hechos en su lugar (CU-04.13).
- **Compartir.** La manager comparte el archivo con el chofer por fuera del sistema. El
  sistema no envía nada (R18).
- **Archivo ya compartido.** No cambia con las versiones nuevas. Ante una versión que
  cambia los servicios del chofer, la manager exporta otro.
- **Desde dónde.** Desde un día publicado en el calendario (CU-04.01) o al publicar el
  día (CU-04.09, 5A). La manager elige el chofer.
- **Datos visibles.** La genera la manager para un chofer. Lleva lo que ese chofer ve de
  sus servicios en la tablet, sin documentos ni teléfonos de pasajeros (R13).

## CU-09.04. Exportar los servicios tercerizados a un proveedor

| Campo | Contenido |
|---|---|
| Código | CU-09.04 |
| Nombre | Exportar los servicios tercerizados a un proveedor |
| Actor | Manager |
| Nivel | Breve |
| Requisitos | RF9.4 |
| Restricciones | R5, R10, R13, R14, R24 |

**Objetivo.** Exportar los datos de los servicios tercerizados a un proveedor, sin el
valor de las reservas, para que la manager se los pase.

**Reglas.**

- **Qué servicios.** Los servicios tercerizados al proveedor que elige la manager, en el
  día o el período que elige, sin los cancelados. Desde un servicio tercerizado, solo ese
  servicio (CU-04.07, 6A).
- **Datos actuales.** El archivo sale de los datos actuales de cada servicio, publicados o
  no. Si un servicio tiene cambios pendientes de publicar, el sistema muestra una
  advertencia y exporta. Ninguna advertencia impide exportar.
- **Formatos.** PDF y Excel, con el mismo contenido.
- **Cada servicio.** El horario estimado y las paradas en orden. De cada reserva, el
  nombre de referencia, el tipo de traslado con sus datos propios, la modalidad, la
  cantidad de pasajeros, el contacto con su teléfono, las observaciones y los nombres de
  los pasajeros, con el lugar y el vuelo propios de quien los tiene (CU-03.03, 3D).
- **Lo que cobra el proveedor.** En cada reserva que cobra el proveedor, lo que cobra en
  ese servicio, con su moneda (CU-04.07, 3B; R10).
- **Sin el valor de las reservas.** No lleva el monto de las reservas ni sus cobros
  (RF9.4).
- **Documentos.** No lleva documentos ni teléfonos de pasajeros. La lista para la
  frontera se exporta con CU-09.05.
- **Reserva repartida.** Lleva la cantidad de pasajeros de la parte de ese servicio y los
  nombres de toda la reserva, con los de ese servicio resaltados si el reparto los indica.
- **Proveedor sin servicios.** Si el proveedor no tiene servicios tercerizados en el día
  o el período, el sistema lo informa y no genera el archivo.
- **Compartir.** El proveedor no tiene usuario. La manager le pasa el archivo por fuera
  del sistema (R14).
- **Cambios y cancelaciones.** El archivo ya pasado no cambia. Si el servicio cambia, la
  manager exporta otro. Si se cancela, el aviso al proveedor va por fuera del sistema
  (CU-04.08, 4B).
- **Desde dónde.** Desde un servicio tercerizado (CU-04.07, 6A) o desde el calendario
  (CU-04.01), eligiendo el proveedor y el período.
- **Datos visibles.** Lo genera la manager. No baja a la tablet (R13).

## CU-09.05. Exportar la lista de pasajeros para la frontera

| Campo | Contenido |
|---|---|
| Código | CU-09.05 |
| Nombre | Exportar la lista de pasajeros para la frontera |
| Actor | Manager |
| Nivel | Breve |
| Requisitos | RF9.5 |
| Restricciones | R4, R5, R13, R24 |

**Objetivo.** Exportar la lista de pasajeros de un servicio con alguna reserva que cruza a
Chile, para el cruce de la frontera.

**Reglas.**

- **Qué servicio.** Un servicio no cancelado con al menos una reserva que cruza a Chile,
  por el país de su origen o de su destino (R4). Puede estar tercerizado.
- **Datos actuales.** La lista sale de los datos actuales del servicio y de sus reservas.
  Si el servicio tiene cambios pendientes de publicar, el sistema muestra una advertencia
  y exporta.
- **Formatos.** PDF y Excel, con el mismo contenido.
- **Qué reservas.** Solo las reservas del servicio que cruzan a Chile.
- **Cada pasajero.** Nombre, apellido, nacionalidad y documento, de la lista que cargó la
  manager (CU-03.03).
- **Vehículo y chofer.** La patente del vehículo y el nombre del chofer o, si el servicio
  está tercerizado, el proveedor. Con un cambio de chofer en curso, figura el chofer del
  servicio.
- **Reserva repartida.** Van los pasajeros que el reparto indica para este servicio. Si
  no se indicaron, va la lista completa de la reserva y el sistema muestra una
  advertencia.
- **Lista incompleta.** Si una reserva que cruza a Chile no tiene la lista completa, el
  sistema muestra la advertencia (RF3.8) y exporta lo que hay.
- **Lista con más pasajeros que la reserva.** El sistema muestra la advertencia y
  exporta.
- **Advertencias.** Ninguna advertencia impide exportar.
- **Corrección.** La manager corrige la lista (CU-03.03) y exporta otra.
- **Compartir.** La manager comparte el archivo por fuera del sistema.
- **Desde dónde.** Desde el servicio en el calendario (CU-04.01).
- **Datos visibles.** Lo genera la manager. Lleva datos personales de los pasajeros,
  incluido el documento. No baja a la tablet (R13).

## CU-09.06. Consultar las estadísticas de un período

| Campo | Contenido |
|---|---|
| Código | CU-09.06 |
| Nombre | Consultar las estadísticas de un período |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF9.6, RF9.7, RF9.8, RF9.9 |
| Restricciones | R5, R7, R9, R10, R13 |

**Objetivo.** Ver las reservas y los pasajeros, la ocupación de la flota, los servicios
tercerizados y los cobros registrados y pendientes de un período.

**Reglas.**

- **Período.** El usuario elige la fecha de inicio y la de fin, en la hora de la
  operación (R5). Una reserva cuenta en su fecha, un servicio en su día y un cobro en la
  hora en que pasó (RNF3).
- **Reservas y pasajeros (RF9.6).** La cantidad de reservas y de pasajeros del período,
  por tipo de traslado y por cliente. Los pasajeros de cada reserva son su cantidad.
- **Ida y vuelta.** Una reserva de ida y vuelta cuenta una vez, en la fecha de la
  primera parte no cancelada.
- **Reservas canceladas.** Figuran aparte y no suman en las reservas ni en los
  pasajeros. Una reserva de ida y vuelta figura entre las canceladas solo si se cancelan
  las dos partes.
- **No se presentaron.** Los pasajeros de las reservas con un hecho de no se presentó, no
  anulado, figuran aparte (CU-05.06).
- **Ocupación por tiempo (RF9.7).** De cada vehículo, sus horas de uso sobre las horas de
  operación por día, un parámetro (CU-10.04), por la cantidad de días del período en que
  el vehículo estuvo activo y no marcado como no disponible (CU-02.06). Las horas de uso
  son las de sus tramos de servicio (RF6.5, CU-06.03).
- **Ocupación por asientos (RF9.7).** De cada vehículo, el promedio de sus servicios
  del período que se iniciaron (iniciados o finalizados). En cada servicio, la cantidad
  máxima de pasajeros a bordo registrados, sobre la capacidad del vehículo.
- **Horas de uso por tramo.** Con un cambio de chofer en curso, el vehículo cuenta los
  tramos de los dos choferes (CU-08.02).
- **Servicios sin horas de uso.** Los tercerizados, los cancelados, los que no se
  iniciaron y los que no tienen posiciones del turno del chofer de cada tramo no suman
  tiempo (CU-08.02). Estos últimos figuran sin recorrido.
- **Recorrido incompleto.** Las horas de uso incluyen el tiempo con la tablet apagada. El
  servicio figura con el recorrido incompleto (CU-06.03).
- **Más de 12 meses.** Las horas de uso son las calculadas antes de reducir los
  recorridos (CU-06.05, R7).
- **Servicios tercerizados (RF9.8).** Por proveedor, la cantidad de servicios
  tercerizados del período, de sus reservas y de sus pasajeros, y lo que cobra el
  proveedor, por moneda (CU-04.07, 3B). Los cancelados no figuran. De una reserva
  repartida cuenta la parte de cada servicio. No se calcula el saldo con el proveedor,
  que queda para la expansión de finanzas.
- **Cobros registrados (RF9.9).** Los cobros del período, con lo recibido y su moneda,
  por moneda. Cada cobro cuenta con los valores de su última corrección (CU-07.06). Los
  anulados no suman (R9). Los registrados sin señal cuentan cuando la tablet sincroniza
  (CU-05.13).
- **Cobros de una reserva cancelada.** Figuran en los cobros registrados, con la reserva
  marcada como cancelada (CU-07.01).
- **Cobros pendientes (RF9.9).** Las reservas del período con cobro pendiente, con lo que
  falta cobrar en la moneda de cada una, por moneda (CU-07.01). Las reservas sin monto
  figuran aparte, con su advertencia (RF3.18). Las sin cargo y las canceladas nunca
  figuran como pendientes.
- **Cobros señalados.** No suman en ningún total. Figuran aparte, con su advertencia,
  hasta que la manager los corrige (CU-07.06, 2C).
- **Cobros de una reserva sin cargo.** Figuran en los cobros registrados y suman como
  cualquier cobro. No cuentan en el estado de cobro de la reserva (CU-07.01).
- **Totales.** Por moneda. Los montos de monedas distintas no se suman. La
  consolidación en pesos argentinos queda para la expansión de finanzas (R10).
- **Registros desactivados.** Los clientes, los vehículos y los proveedores desactivados
  figuran si tuvieron actividad en el período (RF2.9).
- **Desde dónde.** Desde cada estadística, el usuario abre su detalle: las reservas
  (CU-03.08), el uso de los vehículos (CU-08.02), el estado de cobro (CU-07.01) o los
  cobros del período (CU-07.07). La estadística se exporta con CU-09.07.
- **Datos visibles.** En la web, la manager y Dirección ven los montos. Las estadísticas
  no llevan datos de pasajeros y contactos ni bajan a la tablet (R13).

## CU-09.07. Exportar un listado o una estadística

| Campo | Contenido |
|---|---|
| Código | CU-09.07 |
| Nombre | Exportar un listado o una estadística |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF9.10 |
| Restricciones | R5, R7, R10, R13, R24 |

**Objetivo.** Exportar a PDF y Excel cualquier listado o estadística de la aplicación web.

**Reglas.**

- **Qué exporta.** El listado o la estadística que el usuario tiene en pantalla, con la
  búsqueda, los filtros y el período que eligió. Entre ellos, los catálogos (CU-02.07),
  las reservas (CU-03.08), el estado de cobro (CU-07.01), los cobros de un período
  (CU-07.07), el trabajo de los choferes (CU-08.01), el uso de los vehículos (CU-08.02),
  las estadísticas (CU-09.06) y el registro de cambios (CU-10.03).
- **Formatos.** PDF y Excel, con el mismo contenido.
- **Encabezado.** El nombre del listado, la búsqueda, los filtros y el período, y la
  fecha y la hora en que se generó, en la hora de la operación (R5).
- **Mismos datos.** El archivo lleva los mismos datos que el usuario ve, con sus marcas:
  anulado, señalado, en conflicto, con cobros pendientes y recorrido incompleto.
- **Montos.** Cada monto con su moneda. Los totales, por moneda. Los montos de monedas
  distintas no se suman (R10).
- **Listado vacío.** El sistema lo informa y no genera el archivo.
- **Datos visibles.** Dirección exporta lo mismo que ve. Ningún archivo baja a la tablet
  (R13).

## Valores pendientes

Se anotan en `docs/primera-instalacion.md`.

- **Horas de operación por día (CU-09.06).**
