# Módulo 8. Flota y personal

Casos de uso de las horas trabajadas, los kilómetros y los servicios de cada chofer, de
los kilómetros y las horas de uso de cada vehículo, y del registro del odómetro. Las
convenciones están en `README.md`.

Los tres casos corren en la aplicación web. Ningún caso de este módulo corre en la tablet.
No llevan extensiones sin señal (R1) ni de tablet apagada (R3). Donde figura la manager,
también actúa el administrador. Dirección solo consulta.

Las horas trabajadas salen de los turnos (RF8.1). Los kilómetros y las horas de uso salen
de los tramos de servicio del recorrido (RF6.5, CU-06.03). Los movimientos fuera de los
servicios no suman. Las horas, los kilómetros y los recorridos son datos personales del
chofer de cada turno (R7). Se ven en la web y no bajan a la tablet. Ningún caso de este
módulo lleva montos.

## CU-08.01. Consultar el trabajo de los choferes

| Campo | Contenido |
|---|---|
| Código | CU-08.01 |
| Nombre | Consultar el trabajo de los choferes |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF8.2 |
| Restricciones | R5, R6, R7, R13, R17 |

**Objetivo.** Ver las horas trabajadas, los kilómetros, los servicios y los vehículos
usados por cada chofer en un período.

**Reglas.**

- **Qué muestra.** De cada chofer con turnos o servicios en el período, las horas
  trabajadas, los kilómetros, los servicios y los vehículos usados, en la hora de la
  operación (R5). Figuran también los choferes desactivados con actividad en el período
  (RF2.9).
- **Período.** El usuario elige la fecha de inicio y la de fin. Un turno cuenta entero en
  el día en que empezó, también si cruza la medianoche. Un servicio cuenta en su día.
- **Horas trabajadas (RF8.1).** La suma de la duración de los turnos del chofer. Un turno
  va desde que el chofer toma turno (CU-01.14) hasta que lo cierra (CU-01.15), hasta el
  cierre por otro chofer o hasta el cierre automático.
- **Cierre por otro chofer.** El turno cuenta hasta que otro chofer toma turno en la misma
  tablet (CU-01.14).
- **Cierre automático.** El turno cuenta hasta lo que ocurra más tarde entre el último
  hecho que registró la tablet en el turno y el último movimiento del vehículo en el
  turno (CU-01.16). Figura marcado.
- **Cierre automático sin hechos ni movimiento.** El turno cuenta cero horas y figura
  marcado para que la manager lo revise.
- **Tablet apagada.** El turno sigue abierto. El tiempo con la tablet apagada cuenta
  dentro del turno.
- **Turno olvidado.** Si otra persona mueve el vehículo con un turno abierto, las horas se
  cargan al chofer del turno.
- **Turnos superpuestos.** Si el chofer tiene turnos abiertos a la vez en dos tablets, el
  tiempo superpuesto cuenta una sola vez.
- **Kilómetros.** La suma de los tramos de servicio que recorrió el chofer (RF6.5). Los
  tramos, el vehículo al que suman, el turno sin servicios y los cambios de chofer y de
  vehículo en curso siguen CU-06.03.
- **Servicios.** Los servicios del período en que el chofer es el asignado o el chofer de
  un tramo, con su estado (RF4.15), incluidos los que todavía no se iniciaron. Los
  cancelados y los tercerizados no figuran. Un servicio con un cambio de chofer o de
  vehículo en curso figura en cada chofer de sus tramos, cada uno con su tramo.
- **Servicio sin recorrido.** Un servicio del chofer sin posiciones de su turno figura sin
  kilómetros. Pasa cuando el chofer no tuvo turno abierto y la manager registró los
  hechos en su lugar (CU-04.13).
- **Vehículos usados.** Los vehículos de los turnos del chofer en el período, con las
  horas de turno y los kilómetros en cada uno. El vehículo de un turno es el de la tablet
  donde se tomó (RF1.11).
- **Datos sin señal.** Los turnos, los hechos y las posiciones registrados sin señal
  cuentan cuando la tablet sincroniza (CU-05.13). Un turno cuyo cierre no llegó al
  servidor figura abierto y cuenta hasta lo último recibido de él.
- **Más de 12 meses.** Las horas y los kilómetros son los calculados antes de reducir los
  recorridos (CU-06.05, R7).
- **Detalle de un chofer.** Sus turnos del período, con el vehículo, la hora de inicio y
  de fin y cómo se cerró, y sus servicios con sus kilómetros. Desde un servicio, el
  usuario abre su recorrido (CU-06.03) o sus hechos (CU-04.12).
- **Desde dónde.** Desde la disponibilidad de vehículos y choferes (CU-04.02). La consulta
  no cambia asignaciones (R6). El listado se exporta con CU-09.07.
- **Datos visibles.** En la web, la manager y Dirección. Sin montos ni datos de pasajeros
  y contactos. La consulta no baja a la tablet (R13).

## CU-08.02. Consultar el uso de los vehículos

| Campo | Contenido |
|---|---|
| Código | CU-08.02 |
| Nombre | Consultar el uso de los vehículos |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF8.3 |
| Restricciones | R5, R7, R13, R17 |

**Objetivo.** Ver los kilómetros y las horas de uso de cada vehículo en un período.

**Reglas.**

- **Qué muestra.** De cada vehículo con servicios en el período, los kilómetros y las
  horas de uso, en la hora de la operación (R5). Figuran también los vehículos
  desactivados con servicios en el período (RF2.9).
- **Período.** El usuario elige la fecha de inicio y la de fin. Un servicio cuenta en su
  día.
- **Kilómetros.** La suma de los kilómetros de los tramos de servicio que recorrió el
  vehículo (RF6.5).
- **Horas de uso.** La suma de las horas de uso de los tramos de servicio que recorrió el
  vehículo, desde el inicio hasta el fin de cada tramo (CU-06.03, RF6.5, RNF3).
- **Tramos.** Los tramos de cada servicio, los servicios seguidos, el turno sin servicios,
  el vehículo al que suman y los cambios de chofer y de vehículo en curso siguen
  CU-06.03, en kilómetros y en horas de uso.
- **Tablet apagada en un servicio.** Las horas de uso incluyen el tiempo apagado. Los
  kilómetros del período sin posiciones son la distancia en línea recta (CU-06.03). El
  servicio figura con el recorrido incompleto.
- **Servicio sin recorrido.** Los servicios tercerizados y los que no tienen posiciones
  del turno del chofer de cada tramo no suman kilómetros ni horas de uso. En el cambio de
  vehículo en curso, las posiciones de cada tramo salen de la tablet del vehículo del
  tramo (CU-06.03).
- **Datos sin señal.** Las posiciones registradas sin señal cuentan cuando la tablet
  sincroniza (CU-05.13).
- **Más de 12 meses.** Los kilómetros y las horas de uso son los calculados antes de
  reducir los recorridos (CU-06.05, R7).
- **Detalle de un vehículo.** Sus servicios del período, con el chofer de cada tramo, los
  kilómetros y las horas de uso. Desde un servicio, el usuario abre su recorrido
  (CU-06.03) o sus hechos (CU-04.12).
- **Odómetro.** La consulta muestra las lecturas del período (CU-08.03), aparte. Las
  lecturas no cambian los kilómetros de los servicios, ni los kilómetros de los servicios
  cambian las lecturas.
- **Desde dónde.** El listado se exporta con CU-09.07. La ocupación de la flota está en
  CU-09.06.
- **Datos visibles.** En la web, la manager y Dirección. Sin montos ni datos de pasajeros
  y contactos. La consulta no baja a la tablet (R13).

## CU-08.03. Registrar el odómetro de un vehículo

| Campo | Contenido |
|---|---|
| Código | CU-08.03 |
| Nombre | Registrar el odómetro de un vehículo |
| Actor | Manager |
| Nivel | Breve |
| Requisitos | RF8.4 |
| Restricciones | R5, R6, R13 |

**Objetivo.** Registrar los kilómetros que marca el odómetro de un vehículo.

**Reglas.**

- **Lectura.** El vehículo, los kilómetros del odómetro y la fecha de la lectura, en la
  hora de la operación (R5). Si la manager no cambia la fecha, es la del registro. Queda
  quién la registró y cuándo (RF10.3).
- **Datos válidos.** Los kilómetros son un número entero no negativo. La fecha no es
  posterior al momento del registro. Si no, el sistema indica el dato y no guarda.
- **Orden de las lecturas.** Una lectura no es menor que la anterior en fecha ni mayor que
  la siguiente. Vale al cargar una lectura nueva o pasada y al corregir una. Si no, el
  sistema indica el dato y no guarda.
- **Historial.** Las lecturas del vehículo se conservan, con la última destacada.
- **Corrección.** Una lectura mal cargada se corrige o se borra. El registro de cambios
  guarda quién cambió qué y cuándo (RF10.3). R9 rige solo para hechos y cobros.
- **Odómetro y servicios.** La lectura no cambia los kilómetros ni las horas de uso de los
  servicios (RF6.5) ni los recorridos.
- **Vehículo desactivado.** Conserva sus lecturas (RF2.9).
- **Chofer.** No registra el odómetro. Las lecturas no bajan a la tablet (R6, R13).
- **Desde dónde.** Desde el vehículo (CU-02.05) o desde el uso de los vehículos
  (CU-08.02). Dirección ve las lecturas en CU-08.02.
