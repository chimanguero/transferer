# Módulo 10. Transversales y configuración

Casos de uso de los avisos, el registro de cambios, los parámetros del sistema y las
tareas automáticas. Las convenciones están en `README.md`.

CU-10.01 y CU-10.05 corren en el servidor. CU-10.02 y CU-10.03 corren en la aplicación
web. CU-10.04 corre en el panel de administración, solo por la red privada (R25). Ningún
caso de este módulo corre en la tablet. No llevan extensiones sin señal (R1) ni de tablet
apagada (R3). Donde figura la manager, también actúa el administrador. Dirección solo
consulta.

Los avisos, el registro de cambios y las tareas automáticas no cambian reservas,
asignaciones, servicios ni sus estados (R6, R8). Ningún caso de este módulo muestra
secretos (R23).

## CU-10.01. Dar un aviso

| Campo | Contenido |
|---|---|
| Código | CU-10.01 |
| Nombre | Dar un aviso |
| Actor | Sistema (servidor) |
| Nivel | Breve |
| Requisitos | RF10.2, RF10.7 |
| Restricciones | R5, R6, R7, R8, R13, R19, R23 |

**Objetivo.** Avisar a la manager de algo de la operación que tiene que atender, y al
administrador de la falla de una tarea automática.

**Reglas.**

- **Avisos a la manager.** El vehículo no llegó a una parada a horario o está detenido
  fuera de una parada (CU-06.04, RF6.6, RF6.7). Un chofer tomó turno en un vehículo
  distinto del de sus servicios del día o en uno con servicios de otro chofer (CU-01.14,
  RF1.20). Al terminar la jornada queda un servicio publicado o iniciado (CU-01.17,
  RF1.21). No se pudo obtener la cotización del día (CU-07.04, 3A, RF7.5).
- **Avisos al administrador.** La falla de una tarea automática (RF10.7): la copia
  nocturna, las actualizaciones, la renovación de certificados y la del mapa de la zona
  (CU-10.05), la carga de las cotizaciones (CU-07.04), la vigilancia de los servicios del
  día (CU-06.04) y la reducción de los recorridos (CU-06.05).
- **Dos avisos.** La falla de la carga de las cotizaciones da un aviso a la manager y otro
  al administrador (CU-07.04, 3A). La detención de la vigilancia avisa solo al
  administrador (CU-06.04, 1D).
- **Cuándo.** Cada caso fija cuándo da su aviso y si lo repite. Este caso lo guarda y lo
  entrega.
- **Desde dónde.** Lo incluyen CU-01.14 (9A y 9B), CU-06.04 (3, 5 y 1D) y CU-07.04 (3A).
  Lo usan CU-01.17 (Un aviso), CU-06.05 (Falla) y CU-10.05 (Falla).
- **Cada aviso.** Se guarda con su tipo, la hora en que se generó, en la hora de la
  operación (R5), y los datos que fija el caso que lo da: el vehículo, el chofer, el
  servicio, la parada, la posición o la tarea.
- **Aviso a la manager.** Se muestra en el despacho a la manager y a Dirección (CU-10.02).
  Se envía como notificación al celular de cada usuario con rol Manager que activó las
  notificaciones (RF10.2).
- **Notificación.** Dice qué pasó, con el vehículo, el chofer, el servicio, la parada y la
  hora que correspondan. No lleva montos, datos de pasajeros, contactos ni posición
  (RF10.2). La del aviso de detención dice desde cuándo está detenido el vehículo
  (CU-06.04).
- **Notificación que no llega.** Si el celular está apagado o sin señal, o el envío falla,
  el aviso queda igual en el despacho (CU-10.02).
- **Dirección.** No recibe notificaciones. Ve los avisos en el despacho (CU-10.02).
- **Aviso al administrador.** Lleva la tarea, la hora de la falla y el error. No lleva
  secretos (R23), montos ni datos de pasajeros y contactos. Llega por correo (ADR 0019).
  No se muestra en el despacho.
- **Sin efecto sobre la operación.** Un aviso no cambia reservas, asignaciones, servicios
  ni sus estados (R8). La manager decide qué hacer (R6).
- **Sin intervención.** El servidor da los avisos solo, sin tareas rutinarias del
  administrador (R19).
- **Datos visibles.** Los avisos a la manager los ven la manager y Dirección en la web. La
  posición del aviso de detención es un dato personal del chofer del turno (R7) y se ve
  solo en el despacho. Los avisos no bajan a la tablet (R13).

## CU-10.02. Ver los avisos

| Campo | Contenido |
|---|---|
| Código | CU-10.02 |
| Nombre | Ver los avisos |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF10.1, RF10.2 |
| Restricciones | R5, R6, R7, R13, R25 |

**Objetivo.** Ver en el despacho los avisos para la manager a medida que se generan.

**Reglas.**

- **Dónde.** En el despacho (CU-04.01, 2E). Los avisos aparecen a medida que se generan
  (RF10.1).
- **Qué muestra.** Cada aviso con su tipo, la hora en que se generó, en la hora de la
  operación (R5), y sus datos (CU-10.01). El más reciente primero.
- **Qué día.** Los avisos del día en curso. Para el servidor, el día en curso va hasta el
  cierre automático de los turnos de la madrugada siguiente (CU-06.04). El usuario elige
  otro día para ver sus avisos.
- **Sin atender.** Los avisos no se marcan como atendidos.
- **Desde un aviso.** El usuario abre lo que señala el aviso: los hechos del servicio
  (CU-04.12), el mapa de la flota (CU-06.02), el recorrido (CU-06.03), el servicio en el
  calendario (CU-04.01) o la recepción de cada versión (CU-04.11). Desde el aviso de la
  cotización, la manager fija la cotización del día (CU-07.05).
- **Aviso de detención.** La posición se ve en el despacho, en el mapa (CU-06.04).
- **Notificaciones en el celular.** La manager las activa desde la aplicación web en cada
  celular donde quiere recibirlas, y las desactiva igual. En iPhone, con la aplicación web
  instalada en la pantalla de inicio (RNF15). Las notificaciones van atadas a la sesión
  del celular. Cerrar esa sesión (CU-01.05) o desactivar al usuario (CU-01.06) las corta.
- **Desde una notificación.** Al tocarla, se abre el aviso en la aplicación web. Sin una
  sesión abierta, pide el ingreso en dos pasos (CU-01.01, R25).
- **Dirección.** Ve los avisos en el despacho. No recibe notificaciones (CU-10.01). Solo
  consulta.
- **Avisos al administrador.** No figuran en el despacho (CU-10.01).
- **Sin efecto.** Ver un aviso no cambia nada. La manager decide qué hacer (R6).
- **Datos visibles.** La manager y Dirección, en la web. Sin montos ni datos de pasajeros
  y contactos. La posición del aviso de detención es un dato personal del chofer del turno
  (R7). Los avisos no bajan a la tablet (R13).

## CU-10.03. Ver el registro de cambios

| Campo | Contenido |
|---|---|
| Código | CU-10.03 |
| Nombre | Ver el registro de cambios |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF10.4 |
| Restricciones | R5, R9, R13, R23 |

**Objetivo.** Ver quién cambió qué y cuándo.

**Reglas.**

- **Qué registra (RF10.3).** Los cambios en reservas, servicios, catálogos, usuarios,
  tablets, cotizaciones, parámetros y lecturas del odómetro. Incluye las publicaciones y
  las reversiones (CU-04.09, CU-04.10).
- **Cada cambio.** Quién lo hizo, cuándo, en la hora de la operación (R5), el registro que
  cambió y, de cada dato, el valor anterior y el nuevo. Un alta muestra los valores
  iniciales. Una desactivación o un borrado muestra los valores que tenía el registro.
- **Cambios del sistema.** Los que el sistema hace solo figuran con el sistema como autor:
  la carga automática de la cotización (CU-07.04).
- **Hechos y cobros.** No figuran. Guardan quién los registró y cuándo, y se corrigen con
  un registro nuevo (R9). Se ven en los hechos del servicio (CU-04.12) y en los cobros
  (CU-07.01, CU-07.07).
- **Turnos, posiciones y confirmaciones.** No figuran. Se ven en el trabajo de los
  choferes (CU-08.01), en los recorridos (CU-06.03) y en la recepción de cada versión
  (CU-04.11).
- **Secretos.** Un cambio de contraseña, de PIN, del segundo paso o de la credencial de
  una tablet figura sin los valores (R23).
- **Consulta.** El usuario filtra por período, por quién hizo el cambio y por tipo de
  registro. Desde una reserva, un servicio, un registro de un catálogo, un usuario o una
  tablet, abre su historial de cambios.
- **Sin cambios.** El registro de cambios no se modifica ni se borra desde la aplicación.
- **Exportación.** El listado se exporta con CU-09.07.
- **Datos visibles.** La manager y Dirección, en la web. Muestra los datos como en la
  pantalla de cada registro, con montos y datos de pasajeros y contactos. Dirección solo
  consulta. El registro de cambios no baja a la tablet (R13).

## CU-10.04. Configurar los parámetros

| Campo | Contenido |
|---|---|
| Código | CU-10.04 |
| Nombre | Configurar los parámetros |
| Actor | Administrador |
| Nivel | Breve |
| Requisitos | RF10.5 |
| Restricciones | R1, R5, R9, R13, R19, R23, R25 |

**Objetivo.** Cambiar los valores que ajustan el sistema a la operación, sin tocar el
código.

**Reglas.**

- **Quién y dónde.** El administrador, en el panel de administración, solo por la red
  privada (R25). Solo él ve y cambia los parámetros (RF10.5).
- **Turnos y jornada.** La hora del cierre automático de los turnos (RF1.18, CU-01.16).
  Fija también el fin del día en la tablet (CU-05.14), el fin del día en curso para el
  servidor (CU-06.04, CU-10.02) y la salida del vehículo del mapa de la flota
  (CU-06.02). El margen de la jornada, que se suma a la hora estimada de fin del último
  servicio no cancelado del día (CU-01.17, RF1.21).
- **Posición y llegada.** La frecuencia del GPS (RF6.1, CU-06.01). El radio de parada, el
  radio de movimiento y el tiempo de la llegada automática (CU-05.04). El radio de
  movimiento y el tiempo de la llegada automática fijan también la detención que corta el
  viaje vacío y el regreso (CU-06.03).
- **Avisos.** El margen del aviso de llegada (CU-06.04, RF6.6). El tiempo del aviso de
  detención, un parámetro propio (CU-06.04, RF6.7). Los dos usan el radio de parada y el
  radio de movimiento.
- **Cotizaciones.** La hora de la carga automática, el intervalo de los reintentos y la
  hora límite de los reintentos (CU-07.04).
- **Estadísticas.** Las horas de operación por día, base de la ocupación por tiempo
  (CU-09.06, RF9.7).
- **Listas (RNF12).** Los medios de pago (CU-04.13, CU-05.08, CU-07.02, CU-07.06), los
  motivos de cobro no realizado (CU-04.13, CU-05.08), los tipos de incidencia (CU-04.13,
  CU-05.09), las categorías de vehículo (CU-02.05) y los tipos de lugar (CU-02.02).
- **Valores.** Cada parámetro tiene un valor desde la instalación. Los de la primera
  instalación están en `docs/primera-instalacion.md`.
- **Datos válidos.** Las frecuencias, los radios, los tiempos, los márgenes, los
  intervalos y las horas de operación por día son mayores que cero, con su unidad. La
  hora del cierre automático, la de la carga automática y la hora límite de los
  reintentos van en la hora de la operación (R5). La hora límite es posterior a la de la
  carga automática. Si no, el sistema indica el dato y no guarda.
- **Elementos de una lista.** El administrador agrega, ordena, desactiva y vuelve a
  activar elementos. Un elemento no se repite en su lista. Cada lista tiene al menos un
  elemento activo. Si no, el sistema indica el dato y no guarda.
- **Sin borrado.** Un elemento no se borra. Se desactiva y deja de ofrecerse. Lo
  registrado con él lo conserva (R9).
- **Desde cuándo rige.** Un cambio rige desde que se guarda. No cambia los hechos, los
  cobros ni los avisos ya registrados (R9).
- **En la tablet.** La frecuencia del GPS, los radios, el tiempo de la llegada
  automática, la hora del cierre automático, los medios de pago, los motivos de cobro no
  realizado y los tipos de incidencia bajan a la tablet con la sincronización (CU-05.13).
  Rigen en la tablet desde que llegan. Sin señal, la tablet sigue con los valores que
  tiene (R1).
- **Registro de cambios.** Guarda quién cambió qué parámetro, el valor anterior y el
  nuevo, y cuándo (RF10.3, CU-10.03).
- **Lo que no es un parámetro.** La carga automática de las cotizaciones de los pares
  con ARS está siempre activa (CU-07.04). El largo del PIN es fijo, de 4 dígitos
  (CU-01.11). Los usuarios, las tablets y los catálogos tienen sus casos (módulos 1 y
  2). Los secretos no son parámetros. Viven donde fija R23.
- **Sin intervención rutinaria.** El administrador cambia un parámetro ante una falla, una
  mejora o un pedido de asistencia (R19, RNF17).
- **Datos visibles.** Los parámetros no llevan montos ni datos de pasajeros y contactos
  (R13).

## CU-10.05. Ejecutar las tareas automáticas

| Campo | Contenido |
|---|---|
| Código | CU-10.05 |
| Nombre | Ejecutar las tareas automáticas |
| Actor | Sistema (servidor) |
| Nivel | Breve |
| Requisitos | RF10.6, RF10.7 |
| Restricciones | R7, R19, R20, R23, R24, R25, R26 |

**Objetivo.** Correr solas en el servidor la copia nocturna de la base de datos, las
actualizaciones y la renovación de certificados, y avisar al administrador si alguna
falla.

**Reglas.**

- **Sin intervención.** Las tareas corren solas, sin tareas rutinarias del administrador
  (R19, RNF17).
- **Qué cubre.** La copia nocturna, las actualizaciones, la renovación de certificados y
  la regeneración del mapa de la zona (ADR 0012).
  La vigilancia de los servicios del día (CU-06.04), la reducción de los recorridos
  (CU-06.05) y la carga de las cotizaciones (CU-07.04) tienen caso propio. El cierre
  automático de los turnos corre en la tablet (CU-01.16).
- **Copia nocturna (RF10.6).** Cada noche, una copia de la base de datos fuera del
  servidor (R20, ADR 0001). Se cifra en el servidor antes de salir.
- **Pérdida máxima.** Ante una pérdida del servidor se pierde como máximo lo cargado ese
  día en la oficina. Lo de las tablets se vuelve a enviar (RNF8, CU-05.13, 9A).
- **Confirmación a las tablets.** Cuando la copia termina bien, el servidor la confirma
  a las tablets con la sincronización. Cada tablet descarta los hechos y las posiciones
  enviados antes de esa copia (RF5.25, CU-05.13, paso 9).
- **Conservación de las copias.** La cantidad de copias que se conservan la fija el
  ADR 0013, dentro de los plazos de R7 y RNF11.
- **Restauración.** Se prueba antes de la puesta en marcha y después de cada cambio en
  las copias (RNF8). La hace el administrador, fuera de este caso. Los secretos para
  restaurar se guardan donde fija R23.
- **Actualizaciones.** Las de seguridad del servidor se aplican dentro de la semana, en
  forma automática donde se pueda (RNF10). Qué se actualiza solo lo fija el ADR 0017.
  Las de la tablet siguen RNF14 y no forman parte de este caso.
- **Certificados.** El certificado HTTPS de la aplicación web se renueva solo antes de
  vencer (R25).
- **Falla.** Si una tarea falla, el sistema da un aviso al administrador con la tarea, la
  hora y el error (CU-10.01, RF10.7). El aviso llega por el canal del ADR 0019. Una tarea
  que no corrió a su hora cuenta como falla. Si el servidor deja de dar señales, el aviso
  lo da el control externo de ese ADR.
- **Copia que falla.** La copia corre de nuevo la noche siguiente. Mientras tanto, las
  tablets conservan lo enviado hasta una copia confirmada (RF5.25).
- **Configuración.** La configuración de las tareas se versiona en el repositorio, sin
  secretos (R26, RNF18).
- **Datos.** Las copias llevan los datos de la empresa, con datos personales. Nunca van al
  repositorio (R24). No bajan a la tablet.

## Valores pendientes

Se anotan en `docs/primera-instalacion.md`. Los de los radios, los tiempos, el margen
del aviso de llegada, las cotizaciones y las horas de operación por día figuran en los
módulos 6, 7 y 9.

- **Margen de la jornada (CU-10.04).**
- **Medios de pago (CU-10.04).**
- **Motivos de cobro no realizado (CU-10.04).**
- **Tipos de incidencia (CU-10.04).**
- **Tipos de lugar (CU-10.04).**
