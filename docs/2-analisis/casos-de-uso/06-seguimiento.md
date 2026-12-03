# Módulo 6. Seguimiento de la flota

Casos de uso del registro de las posiciones, el mapa de la flota, los recorridos, los
avisos que salen de horarios y posiciones, y la reducción de los recorridos antiguos. Las
convenciones están en `README.md`.

CU-06.01 corre en la tablet. CU-06.02 y CU-06.03 corren en la aplicación web. CU-06.04 y
CU-06.05 corren en el servidor. Donde figura la manager, también actúa el administrador.

Las posiciones se registran solo durante el turno (R7, R17) y son datos personales del
chofer del turno. En la web las ven la manager y Dirección. La posición no cambia reservas
ni asignaciones. De ella solo sale la llegada automática a una parada (CU-05.04, R8). Los
avisos no cambian reservas, asignaciones ni estados.

## CU-06.01. Registrar la posición del vehículo

| Campo | Contenido |
|---|---|
| Código | CU-06.01 |
| Nombre | Registrar la posición del vehículo |
| Actor | Sistema (tablet) |
| Nivel | Breve |
| Requisitos | RF6.1 |
| Restricciones | R1, R3, R5, R7, R8, R13, R17, R22 |

**Objetivo.** Guardar la posición del vehículo, con su hora, durante el turno.

**Reglas.**

- **Solo durante el turno.** La tablet registra posiciones desde que un chofer toma turno
  (CU-01.14) hasta que se cierra (CU-01.15, CU-01.16). Fuera del turno no registra nada
  (R7, R17).
- **Frecuencia.** La fija un parámetro (CU-10.04).
- **Cada posición.** Se guarda en la tablet al momento, con un identificador único, la
  hora de la tablet, el vehículo de la tablet y el chofer del turno (RNF3). Se atribuye
  al chofer del turno.
- **Sin intervención del chofer.** Corre en segundo plano, también con la navegación
  abierta (CU-05.11). No pide ningún toque (R22).
- **Sin posición del GPS.** La tablet no guarda posición en ese momento.
- **Sin señal.** Las posiciones se guardan en la tablet y suben
  cuando vuelve la señal (CU-05.13, RF5.20). El servidor ignora las que ya tenía (RNF2).
- **Tablet apagada.** Mientras está apagada no registra posiciones, y ese tramo queda sin
  recorrido. Lo guardado antes no se pierde (R3). Al encender, la aplicación se abre sola
  (RF5.24) y, con el turno abierto, sigue registrando sin pedir el PIN.
- **Conservación.** La tablet conserva las posiciones enviadas hasta que el servidor
  confirma una copia nocturna posterior (RF5.25).
- **Datos.** Las posiciones no llevan montos ni datos de pasajeros y contactos (R13).
- **Usos.** El mapa del servicio en curso (CU-05.03), la llegada automática (CU-05.04), el
  mapa de la flota (CU-06.02), los recorridos y sus kilómetros (CU-06.03, RF6.5) y los
  avisos (CU-06.04). La posición no cambia reservas ni asignaciones (R8).

## CU-06.02. Ver el mapa de la flota

| Campo | Contenido |
|---|---|
| Código | CU-06.02 |
| Nombre | Ver el mapa de la flota |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF6.2 |
| Restricciones | R5, R7, R13, R17 |

**Objetivo.** Ver dónde está cada vehículo en turno, con el chofer y el servicio en curso.

**Reglas.**

- **Qué muestra.** De cada vehículo con un chofer en turno, la última posición recibida,
  su antigüedad, el chofer y el servicio en curso, en la hora de la operación (R5).
- **Antigüedad.** Se cuenta desde la hora en que pasó la última posición recibida (RNF3).
- **Vehículos sin turno.** No aparecen. Un vehículo fuera de turno no se ve (R7, R17).
- **Fin del turno.** El vehículo sale del mapa cuando el cierre del turno llega al
  servidor.
- **Sin servicio en curso.** El mapa muestra el vehículo y el chofer, sin servicio.
- **Servicios tercerizados.** No aparecen.
- **Chofer en otro vehículo.** El mapa muestra el vehículo en el que está en turno. El
  aviso lo da CU-01.14 (RF1.20).
- **Actualización.** El mapa se actualiza a medida que llegan posiciones.
- **Datos visibles.** Sin montos ni datos de pasajeros y contactos (R13).
- **Desde el mapa.** El usuario abre el recorrido del vehículo o del servicio (CU-06.03)
  o los hechos del servicio (CU-04.12). Dirección solo consulta.

## CU-06.03. Consultar un recorrido

| Campo | Contenido |
|---|---|
| Código | CU-06.03 |
| Nombre | Consultar un recorrido |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF6.3, RF6.4 |
| Restricciones | R5, R7, R13, R17 |

**Objetivo.** Ver en un mapa el recorrido de un vehículo en un período o de un servicio.

**Reglas.**

- **Recorrido.** Las posiciones en orden de la hora en que pasaron (RNF3), en la hora de
  la operación (R5), con el chofer de cada turno y los kilómetros recorridos (RF6.5).
- **De un vehículo.** El usuario elige el vehículo y el período. Solo hay posiciones de
  los turnos (R7). Entre turnos no hay recorrido.
- **De un servicio.** Las posiciones del turno del chofer mientras el servicio estuvo en
  curso, con sus paradas y sus llegadas. Qué pone un servicio en curso y qué lo termina
  lo fijan los diagramas de estados.
- **Lo recibido.** El recorrido muestra las posiciones que llegaron al servidor. Las que
  la tablet guardó sin señal aparecen cuando sincroniza (CU-05.13).
- **Tablet apagada.** El tramo queda sin posiciones.
- **Servicios tercerizados.** No tienen recorrido.
- **Recorridos de más de 12 meses.** Muestran las posiciones que se conservan y los
  kilómetros calculados antes de reducirlos (CU-06.05).
- **Datos visibles.** Sin montos ni datos de pasajeros y contactos (R13).
- **Desde dónde.** Desde el mapa de la flota (CU-06.02) o desde los hechos de un servicio
  (CU-04.12). Dirección solo consulta.

## CU-06.04. Vigilar los servicios en curso

| Campo | Contenido |
|---|---|
| Código | CU-06.04 |
| Nombre | Vigilar los servicios en curso |
| Actor | Sistema (servidor) |
| Nivel | Completo |
| Requisitos | RF6.6, RF6.7 |
| Restricciones | R1, R5, R6, R7, R8, R13, R16, R17 |

**Precondición.** Hay servicios publicados en el día en curso.

**Postcondición.** Quedan los avisos dados a la manager (CU-10.01). Las reservas, las
asignaciones, los servicios y sus estados no cambian (R8).

**Escenario principal.**

1. El servidor revisa en forma continua los servicios del día en curso que están
   publicados, en espera o en curso, según su última versión publicada.
2. De cada parada sin una llegada registrada y no anulada, el servidor compara su hora
   prevista con la hora actual, en la hora de la operación (R5). No estima la hora de
   llegada (R16).
3. Pasada la hora prevista de una parada sin llegada, el servidor da un aviso a la
   manager (CU-10.01) con el vehículo, el chofer, el servicio, la parada, su hora
   prevista, la última sincronización de la tablet del vehículo y la hora de su última
   posición (RF6.6).
4. De cada servicio en curso, el servidor revisa las posiciones recibidas del turno del
   chofer del servicio (CU-06.01).
5. Si el vehículo está detenido fuera de las paradas del servicio más de un tiempo
   configurable, el servidor da un aviso a la manager (CU-10.01) con el vehículo, el
   chofer, el servicio, la posición, desde cuándo está detenido y la hora de su última
   posición (RF6.7).
6. La manager ve los avisos en el despacho (CU-10.02) y decide qué hacer (R6).

**Extensiones.**

- **1A. El servicio está tercerizado.**
  1. No tiene tablet de la flota ni posiciones (R17). No hay aviso de detención.
  2. Queda abierto si da el aviso de llegada a horario (ver Preguntas abiertas).
- **1B. El servicio está cancelado, finalizado o cobrado.**
  1. El servidor no lo revisa.
- **1C. El servicio tiene cambios pendientes de publicar o la marca de revisión.**
  1. El servidor lo revisa según la última versión publicada, la que tiene el chofer
     (RF5.26).
- **2A. La llegada se registró en la tablet sin señal y no llegó al servidor.**
  1. El servidor da el aviso igual. La última sincronización y la última posición
     indican la antigüedad de los datos de la tablet (R1).
  2. Cuando la llegada sube (CU-05.13), la manager la ve con la hora en que pasó
     (CU-04.12).
- **2B. La llegada la registró la manager (CU-04.13).**
  1. Cuenta igual que la de la tablet.
- **2C. Se anula la llegada de una parada (CU-05.10, CU-04.13).**
  1. La parada vuelve a estar sin llegada. Sigue en el paso 2.
- **4A. El chofer del servicio no tiene turno abierto.**
  1. No hay posiciones (R7) ni aviso de detención.
  2. El aviso de llegada a horario sigue (paso 2).
- **4B. El chofer del servicio está en turno en otro vehículo.**
  1. El servidor usa las posiciones de ese turno, las del vehículo en el que está.
  2. El aviso del cambio de vehículo lo da CU-01.14 (RF1.20).
- **4C. El chofer está en turno sin un servicio en curso.**
  1. No hay aviso de detención.
- **4D. Las posiciones llegan tarde, con la sincronización.**
  1. El servidor revisa las posiciones que recibió, en orden de la hora en que pasaron
     (RNF3).
- **5A. El vehículo está detenido cerca de una parada del servicio.**
  1. No hay aviso de detención. La llegada la detecta la tablet (CU-05.04).

**Datos visibles.** Los avisos los ven la manager y Dirección en el despacho (CU-10.02).
La notificación al celular llega solo a la manager (RF10.2). Ningún aviso lleva montos ni
datos de pasajeros y contactos (R13). La posición del vehículo es un dato personal del
chofer del turno (R7). Los avisos no bajan a la tablet.

**Relaciones.**

- Este caso incluye CU-10.01 (3 y 5).

## CU-06.05. Reducir los recorridos antiguos

| Campo | Contenido |
|---|---|
| Código | CU-06.05 |
| Nombre | Reducir los recorridos antiguos |
| Actor | Sistema (servidor) |
| Nivel | Breve |
| Requisitos | RF6.8, RF10.7 |
| Restricciones | R7, R9, R19 |

**Objetivo.** Reducir el recorrido guardado de más de 12 meses a lo que fija R7.

**Reglas.**

- **Tarea automática.** Corre sola en el servidor, sin intervención del administrador
  (R19).
- **Qué se reduce.** Las posiciones con más de 12 meses desde la hora en que pasaron
  (RNF3).
- **Qué se conserva.** La posición inicial y final de cada turno y de cada servicio, más
  una posición cada 5 minutos (R7).
- **Kilómetros y horas.** Los kilómetros por vehículo, por turno y por servicio (RF6.5) y
  las horas se calculan antes de reducir y se conservan (R7).
- **Hechos.** La reducción no toca los hechos. La posición de una llegada automática queda
  con su hecho (R9).
- **Falla.** El sistema avisa al administrador (CU-10.01, RF10.7). Lo que quedó sin
  reducir se reduce en la próxima ejecución.

## Preguntas abiertas

- **Hora prevista de una parada (CU-06.04).** El servicio tiene hora estimada de inicio y
  de fin, y cada reserva su hora. La parada no tiene hora propia. Recomendación: la
  primera parada toma la hora estimada de inicio del servicio, cada parada de subida la
  hora de sus reservas y la última la hora estimada de fin. Las demás no dan aviso.
- **Margen del aviso de llegada (CU-06.04).** Si el aviso sale apenas pasa la hora
  prevista o después de un margen. Recomendación: un margen configurable, con el valor a
  medir en la prueba de campo y anotado en `docs/primera-instalacion.md`.
- **Detención fuera de una parada (CU-06.04).** Faltan el radio que define "detenido", el
  que define "cerca de una parada" y el tiempo del aviso. Recomendación: usar los mismos
  radios que la detección de la llegada, con el tiempo del aviso como parámetro propio, y
  medir los valores en la prueba de campo.
- **Repetición de los avisos (CU-06.04).** Cuántas veces avisa la misma parada o la misma
  detención. Recomendación: un aviso por parada y por detención, y uno nuevo si se anula
  la llegada de una parada con la hora prevista ya pasada.
- **Detenciones que se conocen tarde (CU-06.04).** Si las posiciones llegan con la
  sincronización y muestran una detención que ya terminó. Recomendación: avisar solo si
  la detención sigue en la última posición recibida. La detención pasada se ve en el
  recorrido.
- **Servicios tercerizados (CU-06.04).** Si dan el aviso de llegada a horario, sin tablet
  y con las llegadas que carga la manager. Recomendación: no vigilarlos.
- **Frecuencia de las tareas (CU-06.04, CU-06.05).** Cada cuánto revisa el servidor los
  servicios y cada cuánto corre la reducción. Recomendación: la revisión en cada
  sincronización y a intervalos cortos, y la reducción una vez por día, de noche.
- **Copias con recorridos completos (CU-06.05).** Las copias nocturnas guardan las
  posiciones sin reducir. Recomendación: que ninguna copia se conserve más de 12 meses,
  y fijarlo en el ADR de las copias.
- **Nombre de CU-06.04.** El aviso de llegada a horario alcanza también la primera parada
  de un servicio que todavía no está en curso. Recomendación: llamarlo "Vigilar los
  servicios del día".
