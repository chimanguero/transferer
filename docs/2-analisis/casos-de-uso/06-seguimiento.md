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
  (CU-01.14) hasta que se cierra (CU-01.14, CU-01.15, CU-01.16). Fuera del turno no
  registra nada (R7, R17).
- **Frecuencia.** La fija un parámetro (CU-10.04).
- **Cada posición.** Se guarda en la tablet al momento, con un identificador único, la
  hora de la tablet, el vehículo de la tablet y el chofer del turno (RNF3).
- **Sin intervención del chofer.** Corre en segundo plano, también con la navegación
  abierta (CU-05.11). No pide ningún toque (R22).
- **Sin posición del GPS.** La tablet no guarda posición en ese momento.
- **Sin señal.** Las posiciones se guardan en la tablet y suben cuando vuelve la señal
  (CU-05.13, RF5.20). El servidor ignora las que ya tenía (RNF2).
- **Tablet apagada.** Mientras está apagada no registra posiciones, y ese período queda
  sin recorrido. Lo guardado antes no se pierde (R3). Al encender, la aplicación se abre
  sola (RF5.24) y, con el turno abierto, sigue registrando sin pedir el PIN.
- **Conservación.** La tablet conserva las posiciones enviadas hasta que el servidor
  confirma una copia nocturna posterior (RF5.25).
- **Datos.** Las posiciones no llevan montos ni datos de pasajeros y contactos (R13).
- **Usos.** El mapa del servicio arrancado (CU-05.03), la llegada automática (CU-05.04),
  el mapa de la flota (CU-06.02), los recorridos y sus kilómetros (CU-06.03, RF6.5) y los
  avisos (CU-06.04). La posición no cambia reservas ni asignaciones (R8).

## CU-06.02. Ver el mapa de la flota

| Campo | Contenido |
|---|---|
| Código | CU-06.02 |
| Nombre | Ver el mapa de la flota |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF6.2 |
| Restricciones | R5, R7, R17 |

**Objetivo.** Ver dónde está cada vehículo en turno, con el chofer y el servicio
arrancado.

**Reglas.**

- **Qué muestra.** De cada vehículo con un chofer en turno, la última posición recibida,
  su antigüedad, el chofer y el servicio arrancado, en la hora de la operación (R5).
- **Antigüedad.** Se cuenta desde la hora en que pasó la última posición recibida (RNF3).
- **Vehículos sin turno.** No aparecen (R7, R17).
- **Fin del turno.** El vehículo sale del mapa cuando el cierre del turno llega al
  servidor o a la hora del cierre automático de los turnos (RF1.18).
- **Sin servicio arrancado.** El mapa muestra el vehículo y el chofer, sin servicio.
- **Servicios tercerizados.** No aparecen.
- **Chofer en otro vehículo.** El mapa muestra el vehículo en el que está en turno. El
  aviso de que tomó turno en un vehículo distinto del de sus servicios, o en uno con
  servicios de otro chofer, lo da CU-01.14 (RF1.20).
- **Actualización.** El mapa se actualiza a medida que llegan posiciones.
- **Datos visibles.** Sin montos ni datos de pasajeros y contactos.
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
| Restricciones | R5, R7, R17 |

**Objetivo.** Ver en un mapa el recorrido de un vehículo en un período o de un servicio.

**Reglas.**

- **Recorrido.** Las posiciones en orden de la hora en que pasaron (RNF3), en la hora de
  la operación (R5), con el chofer de cada turno y los kilómetros (RF6.5).
- **De un vehículo.** El usuario elige el vehículo y el período. Solo hay posiciones de
  los turnos (R7). Entre turnos no hay recorrido. Los kilómetros son la suma de los
  tramos de servicio que recorrió en el período.
- **De un servicio.** Las posiciones de sus tramos de servicio, del turno del chofer de
  cada tramo, con sus paradas y sus llegadas.
- **Kilómetros de un servicio.** Incluyen el viaje vacío hasta su primera parada, el
  itinerario y el regreso después de la última parada.
- **Primera y última parada.** La primera y la última con una llegada registrada y no
  anulada, sea cual sea el orden del itinerario.
- **Detención.** El vehículo está detenido cuando sus posiciones no salen del radio de
  movimiento (CU-05.04). La detención que corta el viaje vacío y el regreso dura al menos
  el tiempo de la llegada automática.
- **Viaje vacío.** Empieza en la última detención antes de salir hacia la primera parada.
  Si el turno no tiene ninguna detención antes, empieza con el turno.
- **Regreso.** Termina en la primera detención después de salir de la última parada. Si
  el turno se cierra antes, termina con el turno.
- **Servicios seguidos.** Los tramos de dos servicios no se superponen. El recorrido entre
  la última parada de un servicio y la primera del siguiente cuenta una sola vez, como
  viaje vacío del siguiente. El viaje vacío nunca empieza antes de la última llegada del
  servicio anterior en el mismo turno.
- **Horas de uso.** Cada servicio cuenta el tiempo de los mismos tramos que sus
  kilómetros, desde el inicio del viaje vacío, o desde un cambio de chofer o de vehículo
  en curso, hasta el fin del regreso, o hasta el cambio.
- **Kilómetros por vehículo y por chofer.** La suma de los tramos de servicio que recorrió
  cada uno. Los movimientos fuera de los servicios no suman. Un turno sin servicios no
  suma kilómetros a ningún servicio. El recorrido del vehículo muestra sus posiciones.
- **Chofer del servicio.** El recorrido y los kilómetros del servicio salen de las
  posiciones de la tablet donde el chofer del servicio tiene el turno abierto, sea o no
  la del vehículo asignado, salvo en el cambio de vehículo en curso, donde las posiciones
  de cada tramo salen de la tablet del vehículo del tramo. Sin turno abierto del chofer
  del servicio, el servicio no tiene recorrido. Las posiciones de otro chofer en el
  vehículo asignado son de su turno y no cuentan para el servicio.
- **Vehículo de los kilómetros.** Los kilómetros de un servicio suman al vehículo que
  hizo el recorrido, el de la tablet de donde salen las posiciones, sea o no el asignado.
- **Cambio de chofer en curso.** Si otro chofer toma turno en la tablet donde el chofer
  del servicio tiene el turno abierto, con el servicio arrancado (CU-01.14), el servicio
  tiene un tramo por chofer. Hasta el cambio, con las posiciones del turno del chofer
  anterior. Desde el cambio, con las del turno del nuevo.
- **Cambio de vehículo en curso.** Si la manager cambia el vehículo y el chofer del
  servicio arrancado (CU-04.06, 2B), el servicio tiene un tramo por vehículo. La hora del
  cambio la carga la manager. Las posiciones de cada tramo salen de la tablet del
  vehículo del tramo. El tramo anterior termina a la hora del cambio, sin regreso. El
  nuevo empieza a esa hora e incluye el viaje del vehículo nuevo hasta donde sigue el
  servicio.
- **Tramos de un servicio.** Los kilómetros de cada tramo suman al vehículo y al chofer
  del tramo. Las horas de uso, al vehículo. Los del servicio suman todos sus tramos.
- **Datos sin señal.** El recorrido muestra las posiciones que llegaron al servidor. Las
  que la tablet guardó sin señal aparecen cuando sincroniza (CU-05.13).
- **Tablet apagada en un servicio.** El período apagado queda sin posiciones. Las horas
  de uso cuentan ese tiempo. Sus kilómetros son la distancia en línea recta entre la
  última posición antes del apagado y la primera después. El servicio figura con el
  recorrido incompleto.
- **Servicios tercerizados.** No tienen recorrido.
- **Recorridos de más de 12 meses.** Muestran las posiciones que se conservan y los
  kilómetros calculados antes de reducirlos (CU-06.05).
- **Datos visibles.** Sin montos ni datos de pasajeros y contactos.
- **Desde dónde.** Desde el mapa de la flota (CU-06.02), desde los hechos de un servicio
  (CU-04.12) o desde el trabajo de los choferes y el uso de los vehículos (CU-08.01,
  CU-08.02). Dirección solo consulta.

## CU-06.04. Vigilar los servicios del día

| Campo | Contenido |
|---|---|
| Código | CU-06.04 |
| Nombre | Vigilar los servicios del día |
| Actor | Sistema (servidor) |
| Nivel | Completo |
| Requisitos | RF6.6, RF6.7, RF6.9, RF10.7 |
| Restricciones | R1, R5, R6, R7, R8, R16, R17, R19 |

**Precondición.** Hay servicios publicados en el día en curso. Para el servidor, el día en
curso va hasta la hora del cierre automático de los turnos de la madrugada siguiente
(RF1.18).

**Postcondición.** Quedan los avisos dados a la manager o al administrador (CU-10.01). Las
reservas, las asignaciones, los servicios y sus estados no cambian (R8).

**Escenario principal.**

1. En cada sincronización de una tablet (CU-05.13) y cada minuto, el servidor revisa los
   servicios del día en curso que están publicados o arrancados, según su última versión
   publicada.
2. De cada parada sin una llegada registrada y no anulada, el servidor compara su hora
   prevista más un margen configurable (CU-10.04) con la hora actual, en la hora de la
   operación (R5). La hora prevista de una parada de subida es la hora de sus reservas.
   La de la última parada es la hora estimada de fin del servicio. El servidor no estima
   la hora de llegada (R16).
3. Pasados la hora prevista y el margen, el servidor da un aviso a la manager (CU-10.01)
   con el vehículo, el chofer, el servicio, la parada, su hora prevista, la última
   sincronización de la tablet donde el chofer del servicio tiene el turno abierto y la
   hora de su última posición (RF6.6). Da un solo aviso por parada.
4. De cada servicio arrancado, el servidor revisa las posiciones recibidas de la tablet
   donde el chofer del servicio tiene el turno abierto (CU-06.01), sea o no la del
   vehículo asignado.
5. Si el vehículo está detenido fuera de las paradas del servicio más de un tiempo
   configurable (CU-10.04), el servidor da un aviso a la manager (CU-10.01) con el
   vehículo, el chofer, el servicio, la posición, desde cuándo está detenido y la hora de
   su última posición (RF6.7). Usa los mismos radios que la llegada automática
   (CU-05.04). El vehículo está detenido cuando sus posiciones no salen del radio de
   movimiento. Está fuera de las paradas cuando no está dentro del radio de parada de
   ninguna. Da un solo aviso por detención.
6. La manager ve los avisos en el despacho (CU-10.02) y decide qué hacer (R6).

**Extensiones.**

- **1A. El servicio está tercerizado.**
  1. El servidor no lo vigila.
  2. La manager registra sus llegadas con lo que informa el proveedor (CU-04.13).
- **1B. El servicio está cancelado, finalizado o cobrado.**
  1. El servidor no lo revisa.
- **1C. El servicio tiene cambios pendientes de publicar o la marca de revisión.**
  1. El servidor lo revisa según la última versión publicada, la que tiene el chofer
     (RF5.26).
- **1D. La vigilancia se detiene.**
  1. El sistema da un aviso al administrador (CU-10.01, RF10.7).
  2. El sistema da un aviso a la manager de que los vehículos están sin vigilancia
     (CU-10.01, RF6.9).
  3. Cuando la vigilancia vuelve a correr, el sistema da un aviso a la manager de que los
     vehículos vuelven a estar vigilados (CU-10.01, RF6.9).
  4. Sigue en el paso 1.
- **2A. La llegada se registró en la tablet sin señal y no llegó al servidor.**
  1. El servidor da el aviso igual. La última sincronización y la última posición
     indican la antigüedad de los datos de la tablet (R1).
  2. Cuando la llegada sube (CU-05.13), la manager la ve con la hora en que pasó
     (CU-04.12).
- **2B. La llegada la registró la manager (CU-04.13).**
  1. Cuenta igual que la de la tablet.
- **2C. Se anula la llegada de una parada (CU-05.10, CU-04.13).**
  1. La parada vuelve a estar sin llegada. Sigue en el paso 2.
  2. Pasados su hora prevista y el margen, el servidor da otro aviso por esa parada.
- **2D. La parada es de bajada y no es la última del servicio.**
  1. No tiene hora prevista ni da aviso de llegada.
- **2E. Dentro del margen se registró la llegada a otra parada del mismo servicio.**
  1. Pasa cuando la llegada a otra parada del servicio, registrada y no anulada, es
     posterior a la hora prevista de la parada y anterior al fin de su margen.
  2. El servidor no da el aviso de llegada de esa parada.
- **4A. El chofer del servicio no tiene turno abierto.**
  1. No hay posiciones del servicio (R7) ni aviso de detención.
  2. El aviso de llegada a horario sigue (paso 2), sin la última sincronización ni la
     última posición.
  3. Si otro chofer está en turno en el vehículo asignado sin un cambio de chofer en
     curso, sus posiciones son de su turno y no cuentan para el servicio. El aviso de que
     tomó turno en un vehículo con servicios de otro chofer lo da CU-01.14 (RF1.20).
- **4B. El chofer del servicio está en turno en otro vehículo.**
  1. El servidor usa las posiciones de ese turno, las del vehículo en el que está, salvo
     en el cambio de vehículo en curso (4F).
  2. El aviso de que tomó turno en un vehículo distinto del de sus servicios lo da
     CU-01.14 (RF1.20).
- **4C. El chofer está en turno sin un servicio arrancado.**
  1. No hay aviso de detención.
- **4D. Las posiciones llegan tarde, con la sincronización.**
  1. El servidor revisa las posiciones que recibió, en orden de la hora en que pasaron
     (RNF3).
  2. Da el aviso de detención solo si la detención sigue en la última posición recibida.
     Una detención ya terminada se ve en el recorrido (CU-06.03).
- **4E. Otro chofer toma turno en la tablet con el servicio arrancado (CU-01.14).**
  1. Es un cambio de chofer en curso. Desde el cambio, el chofer nuevo es el chofer del
     servicio.
  2. El servidor usa las posiciones de su turno, como el recorrido (CU-06.03). El aviso
     del paso 3 lleva la última sincronización de la tablet donde tomó turno.
- **4F. La manager cambió el vehículo y el chofer del servicio arrancado (CU-04.06, 2B).**
  1. Desde la hora del cambio, el servidor revisa el servicio con el vehículo y el chofer
     nuevos, con las posiciones de la tablet del vehículo nuevo, como el recorrido
     (CU-06.03).
- **5A. El vehículo está detenido dentro del radio de parada de una parada del servicio.**
  1. No hay aviso de detención. La llegada la detecta la tablet (CU-05.04).

**Datos visibles.** Los avisos a la manager los ven la manager y Dirección en el despacho
(CU-10.02). Ningún aviso lleva montos ni datos de pasajeros y contactos. La notificación
al celular llega solo a la manager, sin montos, datos de pasajeros y contactos ni posición
(RF10.2). La del aviso de detención dice desde cuándo está detenido el vehículo. La
posición se ve en el despacho. Los avisos no bajan a la tablet.

**Relaciones.**

- Este caso incluye CU-10.01 (3, 5 y 1D).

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

- **Tarea automática.** Corre sola en el servidor, una vez por noche, sin intervención del
  administrador (R19).
- **Qué se reduce.** Las posiciones con más de 12 meses desde la hora en que pasaron
  (RNF3).
- **Qué se conserva.** La posición inicial y final de cada turno y de cada servicio, con
  su viaje vacío y su regreso, más una posición cada 5 minutos (R7).
- **Kilómetros y horas.** Los kilómetros y las horas de uso de cada servicio (RF6.5) y
  las horas de cada turno (RF8.1) se calculan antes de reducir y se conservan (R7).
- **Hechos.** La reducción no toca los hechos. La posición de una llegada automática queda
  con su hecho (R9).
- **Falla.** El sistema avisa al administrador (CU-10.01, RF10.7). Lo que quedó sin
  reducir se reduce en la próxima ejecución.

## Valores pendientes

Se miden en la prueba de campo y se anotan en `docs/primera-instalacion.md`.

- **Margen del aviso de llegada (CU-06.04).**
- **Radio de parada (CU-05.04, CU-06.04).** Distancia a una parada dentro de la cual el
  vehículo detenido llega a ella. Fija también qué detención está fuera de las paradas.
- **Radio de movimiento (CU-05.04, CU-06.04).** Distancia dentro de la cual las
  posiciones indican que el vehículo está detenido.
- **Tiempo de la llegada automática (CU-05.04, CU-06.03).** Fija también cuánto dura la
  detención que corta el viaje vacío y el regreso. En la prueba de campo se revisa si
  sirve para los dos usos.
- **Tiempo del aviso de detención (CU-06.04).** Propio, distinto del de la llegada
  automática.
