# Módulo 7. Cobros

Casos de uso del estado de cobro de las reservas, los cobros que registra la oficina, la
equivalencia de un cobro en otra moneda, las cotizaciones y la consulta de los cobros de
un período. Las convenciones están en `README.md`.

CU-07.01, CU-07.02 y CU-07.05 a CU-07.07 corren en la aplicación web. CU-07.03 y CU-07.04
corren en el servidor. Ningún caso de este módulo corre en la tablet. No llevan
extensiones sin señal (R1) ni de tablet apagada (R3).

Los cobros del chofer los registra la tablet (CU-05.08) o la manager en su lugar
(CU-04.13), como hechos del servicio. Los de la oficina y los de un proveedor los registra
la oficina (CU-07.02), como cobros de la reserva, y no bajan a la tablet. Un cobro es de
una sola reserva. Todo monto lleva su moneda: ARS, CLP o USD (R10). Toda reserva tiene
moneda. Un cobro en otra moneda que la de su reserva usa una sola cotización, la del par
de monedas del cobro y de la reserva. Un cobro nunca se modifica ni se borra. Un error se
corrige con un registro nuevo vinculado al original (R9). Cambiar el monto o la moneda de
la reserva no cambia sus cobros. La tablet no muestra equivalencias, cotizaciones ni el
estado de cobro. En la web, la manager y Dirección ven los montos. Dirección solo
consulta.

## CU-07.01. Consultar el estado de cobro de las reservas

| Campo | Contenido |
|---|---|
| Código | CU-07.01 |
| Nombre | Consultar el estado de cobro de las reservas |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF7.1, RF7.8 |
| Restricciones | R5, R9, R10, R13 |

**Objetivo.** Ver el estado de cobro de cada reserva, lo que falta cobrar y los cobros no
realizados.

**Reglas.**

- **Estados de cobro.** Cobrada, pendiente, sin monto, sin cargo o cancelada (RF7.1). El
  estado compara lo que cubren los cobros con el monto de la reserva, en la moneda de la
  reserva. Las reglas están en los diagramas de estados.
- **Cobrada.** La suma de lo que cubren sus cobros llega al monto o lo pasa.
- **Pendiente.** La reserva tiene monto y la suma no llega. Lo que falta cobrar es la
  diferencia, en la moneda de la reserva.
- **Sin monto.** La reserva la cobra la oficina y no tiene monto. Nunca figura como
  cobrada ni como pendiente, y lleva la advertencia de monto faltante (RF3.18). Puede
  recibir cobros, que se muestran. Cuánto cubre cada cobro se calcula al registrarlo.
  Pasa a cobrada o pendiente cuando se carga el monto (CU-03.02). Solo queda sin monto una
  reserva que cobra la oficina. Cuando cobra el chofer o el proveedor, el monto es
  obligatorio.
- **Sin cargo.** La reserva no lleva monto. Figura como "sin cargo", sin advertencia. Un
  cobro registrado con la reserva sin cargo no tiene cuánto cubre. La reserva sigue sin
  cargo. Todos los cobros de una reserva sin cargo figuran destacados para que la manager
  los revise (CU-07.06), también los de una reserva que pasa a ser sin cargo (CU-03.02,
  5G). Si la reserva deja de ser sin cargo, el cobro registrado con la reserva sin cargo
  sigue sin cuánto cubre y queda señalado hasta que la manager lo corrige. El registrado
  antes de que la reserva pasara a ser sin cargo conserva su cuánto cubre y vuelve a
  contar en el estado de cobro (CU-03.02, 5F).
- **Qué cobros suman.** Los del chofer, los de la oficina y los de un proveedor, con los
  valores de su última corrección (CU-07.06). Los cobros anulados no suman (CU-04.13,
  CU-05.10, CU-07.06).
- **Cobros en otra moneda.** Suman lo que cubren en la moneda de la reserva (CU-07.03).
- **Cobros señalados.** Un cobro sin cuánto cubre en la moneda de la reserva no suma y
  queda señalado como advertencia en la reserva. Pasa cuando faltó la cotización
  (CU-07.03, 4A), cuando cambió la moneda de la reserva después del cobro (CU-03.02, 5D)
  o cuando se registró con la reserva sin cargo y la reserva dejó de serlo (CU-03.02,
  5F). La manager corrige el cobro (CU-07.06).
- **Cambio del monto o la moneda de la reserva.** Los cobros no cambian (R9). El estado de
  cobro se recalcula con el monto nuevo.
- **Cobro del proveedor.** Suma por lo que cubre, como cualquier cobro. El estado de cobro
  compara con el monto de la reserva. Si lo que cobra el proveedor no llega al monto, lo
  que falta queda pendiente. El detalle muestra lo que cobra el proveedor en ese
  servicio (CU-04.07). La cuenta con el proveedor queda para la expansión de finanzas.
- **Detalle de la reserva.** Cada cobro con quién lo cobró, quién lo registró, el servicio
  si es de un chofer o de un proveedor, lo recibido con su moneda, el medio de pago, la
  hora del cobro, cuánto cubre y la cotización usada. Las correcciones y las anulaciones,
  vinculadas.
- **Reserva repartida.** El estado es de la reserva, con los cobros de todos sus
  servicios.
- **Reserva cancelada.** Su estado de cobro es "cancelada", con sus cobros (R9). Nunca
  figura entre las reservas con cobro pendiente. Puede recibir cobros de la oficina
  (CU-07.02).
- **Cobros pendientes (RF7.8).** Las reservas de un período con cobro pendiente, con lo
  que falta cobrar en la moneda de cada una. Los cobros anulados no figuran.
- **Cobros no realizados (RF7.8).** Los hechos de cobro no realizado de un período, con la
  reserva, el servicio, el chofer, la hora en que pasó y el motivo. Los anulados no
  figuran.
- **Totales.** Por moneda. Los montos de monedas distintas no se suman (R10).
- **Hora.** Los cobros se muestran con la hora en que pasaron (RNF3), en la hora de la
  operación (R5). Los cobros registrados sin señal cuentan cuando la tablet sincroniza
  (CU-05.13).
- **Servicio cobrado.** Cuando todas sus reservas con monto están cobradas. Las reservas
  sin cargo y las sin monto no cuentan. Las sin monto conservan su advertencia. Un
  servicio sin reservas con monto queda finalizado. Las reglas del estado del servicio
  están en los diagramas de estados.
- **Desde la consulta.** La manager registra un cobro de la oficina o de un proveedor
  (CU-07.02), o corrige o anula un cobro (CU-07.06). El listado se exporta con CU-09.07.
- **Datos visibles.** En la web, la manager y Dirección ven los montos, los cobros y lo
  que falta cobrar. El estado de cobro no baja a la tablet (R13).

## CU-07.02. Registrar un cobro desde la oficina

| Campo | Contenido |
|---|---|
| Código | CU-07.02 |
| Nombre | Registrar un cobro desde la oficina |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF7.2 |
| Restricciones | R5, R9, R10, R11, R13, R14 |

**Precondición.** La manager ingresó a la aplicación web. La reserva existe.

**Postcondición.** Queda un cobro nuevo de la reserva con lo recibido, su moneda, el medio
de pago, la hora del cobro y, si la moneda es otra que la de la reserva, la cotización que
cargó la manager. Queda atribuido a la oficina o al proveedor que lo cobró, con la manager
como quien lo registró y la hora del registro. El servidor calcula cuánto cubre en la
moneda de la reserva (CU-07.03) y el estado de cobro de la reserva se recalcula
(CU-07.01). Ningún cobro existente cambia (R9). El monto, la moneda y quién cobra de la
reserva no cambian.

**Escenario principal.**

1. La manager abre el estado de cobro de una reserva (CU-07.01) o los hechos de un
   servicio (CU-04.12) y pide registrar un cobro.
2. El sistema muestra la reserva con quién cobra, el monto con su moneda, los cobros
   registrados y lo que falta cobrar.
3. La manager indica quién cobró: la oficina o un proveedor.
4. La manager carga lo recibido, elige su moneda (ARS, CLP o USD) y elige el medio de pago
   de una lista configurable (CU-10.04).
5. La manager carga la fecha y la hora del cobro, en la hora de la operación (R5). Si no
   las cambia, son las del momento del registro.
6. Si la moneda del cobro es otra que la de la reserva, el sistema propone la cotización
   del par de monedas vigente a la hora del cobro (CU-07.03, paso 4). La manager la deja o
   carga otra.
7. La manager guarda.
8. El sistema valida el cobro y lo registra, atribuido a quien lo cobró, con la manager
   como quien lo registró y la hora del registro.
9. El servidor calcula cuánto cubre en la moneda de la reserva, con la cotización que
   cargó la manager (CU-07.03).
10. El sistema muestra el cobro con cuánto cubre y la cotización usada, y el estado de
    cobro de la reserva actualizado.

**Extensiones.**

- **1A. La reserva está cancelada.**
  1. Figura como cancelada, con sus cobros (R9).
  2. Puede recibir cobros de la oficina. Ningún servicio la cubre. El sistema no ofrece
     un proveedor (3B).
- **3A. Cobró un proveedor.**
  1. La manager elige el proveedor de un servicio tercerizado que cubre la reserva y que
     tiene fijado lo que cobra el proveedor en ella (CU-04.07).
  2. El sistema muestra lo que cobra el proveedor en ese servicio, en la moneda de la
     reserva.
  3. El cobro queda atribuido a ese proveedor y vinculado a ese servicio. Figura entre los
     hechos del servicio (CU-04.12).
  4. Suma por lo que cubre. El estado de cobro compara con el monto de la reserva, y lo
     que falta queda pendiente (CU-07.01).
- **3B. Ningún servicio tercerizado que cubre la reserva tiene fijado lo que cobra el
  proveedor en ella.**
  1. El sistema no ofrece un proveedor. El cobro es de la oficina.
- **3C. El cobro lo recibió un chofer.**
  1. Lo registra el chofer en la tablet (CU-05.08) o la manager en su lugar, como hecho
     del servicio (CU-04.13).
- **3D. La reserva la cobra el chofer y el pago llegó a la oficina.**
  1. La manager registra el cobro, atribuido a la oficina. Suma al estado de cobro de la
     reserva.
  2. El cobro no baja a la tablet. El chofer sigue viendo el monto a cobrar.
  3. La manager le avisa al chofer por teléfono, por fuera del sistema.
  4. Si el servicio no se inició, la manager cambia quién cobra (CU-03.02) y publica el
     cambio (CU-04.10).
- **4A. Lo recibido es menos o más que lo que falta cobrar.**
  1. El sistema registra lo recibido sin clasificarlo como parcial o excedente. El estado
     de cobro lo calcula el servidor (CU-07.01).
- **4B. El pago llega en varias monedas o por varios medios de pago.**
  1. La manager registra un cobro por cada moneda y medio de pago.
- **4C. Un mismo pago cubre varias reservas.**
  1. La manager registra un cobro en cada reserva. Un cobro es de una sola reserva.
- **5A. La hora es posterior al momento del registro.**
  1. El sistema no guarda e indica la hora.
  2. Vuelve al paso 5.
- **6A. La moneda del cobro es la de la reserva.**
  1. El cobro no lleva cotización. Cubre lo recibido.
- **6B. No hay ninguna cotización del par guardada antes de la hora del cobro.**
  1. El sistema no propone ninguna. La manager carga la cotización.
- **6C. La reserva es sin cargo.**
  1. El cobro no lleva cotización ni cuánto cubre (CU-07.03, 2A).
  2. La reserva sigue sin cargo. El cobro se destaca para que la manager lo revise
     (CU-07.01).
- **6D. La reserva no tiene monto.**
  1. El cobro lleva la cotización si su moneda es otra que la de la reserva. Cuánto cubre
     se calcula al registrarlo, en la moneda de la reserva (CU-07.03, 2B).
  2. La reserva sigue "sin monto" hasta que se carga el monto (CU-03.02).
- **8A. Falta lo recibido, la moneda, el medio de pago o la cotización, o lo recibido o la
  cotización no es mayor que cero.**
  1. La cotización falta cuando la moneda del cobro es otra que la de la reserva y la
     reserva no es sin cargo.
  2. Una devolución no se registra como cobro.
  3. El sistema indica el dato y no guarda.
  4. Vuelve al paso 4.
- **10A. El cobro está mal registrado.**
  1. La manager lo corrige o lo anula (CU-07.06).

**Datos visibles.** En la web, la manager y Dirección ven el cobro con su moneda, quién lo
cobró, quién lo registró, cuánto cubre en la moneda de la reserva y la cotización usada.

**Datos en la tablet.** El cobro de la oficina o de un proveedor no baja a la tablet.
Ningún chofer lo ve (R13).

**Relaciones.**

- Este caso extiende CU-04.07 (3B y 6C) y CU-04.13 (3A y 3E).
- Este caso extiende CU-04.12 (3A).
- Este caso incluye CU-07.03 (9).
- CU-03.02 y CU-04.10 extienden este caso (3D).
- CU-07.06 extiende este caso (10A).

## CU-07.03. Calcular la equivalencia de un cobro

| Campo | Contenido |
|---|---|
| Código | CU-07.03 |
| Nombre | Calcular la equivalencia de un cobro |
| Actor | Sistema (servidor) |
| Nivel | Completo |
| Requisitos | RF7.3 |
| Restricciones | R5, R9, R10, R13 |

**Precondición.** El servidor tiene un cobro de una reserva. Llega con la sincronización
de la tablet (CU-05.13), lo registra la manager (CU-04.13 o CU-07.02) o lo corrige
(CU-07.06).

**Postcondición.** El cobro tiene cuánto cubre en la moneda de la reserva y la cotización
usada, una sola, la del par de monedas del cobro y de la reserva. Su moneda y su monto
originales no cambian (R10). El estado de cobro de la reserva se recalcula (CU-07.01). Un
cambio posterior del monto o la moneda de la reserva no cambia el cobro (CU-03.02, 5D).

**Escenario principal.**

1. El servidor toma el cobro con lo recibido, su moneda, la hora del cobro, quién lo
   cobró y la reserva a la que se imputa.
2. El servidor toma la moneda de la reserva.
3. Si la moneda del cobro es la de la reserva, el cobro cubre lo recibido, sin cotización.
4. Si es otra, el servidor toma la cotización del par de monedas del cobro y de la
   reserva. En un cobro del chofer es la vigente a la hora del cobro. Es la última del
   par guardada antes de esa hora, sea la del BCRA (CU-07.04) o la que fijó la manager
   (CU-07.05).
5. El servidor calcula cuánto cubre con esa cotización y lo redondea a la unidad mínima
   de la moneda de la reserva.
6. El servidor guarda, junto al cobro, cuánto cubre y la cotización usada.
7. El servidor recalcula el estado de cobro de la reserva (CU-07.01).

**Extensiones.**

- **1A. El cobro viene de la tablet.**
  1. La hora del cobro es la de la tablet (RNF3).
  2. Un cobro que llega tarde con la sincronización usa la cotización vigente a la hora en
     que pasó.
- **1B. El cobro lo registró la manager en lugar del chofer (CU-04.13).**
  1. La hora del cobro es la que ella indicó.
  2. Es un cobro del chofer. Usa la cotización vigente a esa hora (paso 4).
- **1C. El cobro es de la oficina o de un proveedor (CU-07.02).**
  1. La hora del cobro es la que indicó la manager.
  2. La cotización es la que cargó la manager. El servidor no busca otra.
- **1D. El cobro tiene una corrección (CU-07.06).**
  1. El servidor calcula con los valores de la última corrección, incluida la cotización
     que cargó la manager, solo para ese cobro.
  2. Si la corrección cambió la reserva, el servidor recalcula también el estado de cobro
     de la reserva anterior.
  3. Si la reserva es sin cargo y el cobro se registró antes de que lo fuera, la
     corrección conserva el cuánto cubre, calculado con sus valores. No sigue en 2A.
- **2A. La reserva es sin cargo.**
  1. El servidor guarda el cobro sin cuánto cubre ni cotización.
  2. La reserva sigue sin cargo. El cobro se destaca para que la manager lo revise
     (CU-07.01).
  3. Si la reserva deja de ser sin cargo (CU-03.02, 5F), el cobro no cambia. Queda
     señalado y no suma hasta que la manager lo corrige (CU-07.06, 2C).
- **2B. La reserva no tiene monto.**
  1. El servidor calcula cuánto cubre en la moneda de la reserva, como en el paso 4.
  2. La reserva sigue "sin monto" hasta que se carga el monto (CU-03.02).
- **4A. No hay ninguna cotización del par guardada antes de la hora de un cobro del
  chofer.**
  1. El servidor guarda el cobro sin cuánto cubre y lo señala como advertencia en el
     estado de cobro de la reserva (CU-07.01).
  2. La manager lo corrige con una cotización (CU-07.06).
- **4B. La hora del cobro es anterior a la carga de la mañana.**
  1. Rige la última cotización del par guardada antes de esa hora.
- **4C. La manager fijó la cotización del día después de la hora del cobro (CU-07.05).**
  1. El servidor usa la que regía a la hora del cobro. El cobro no cambia al fijarse la
     nueva.
  2. Si hace falta, la manager corrige el cobro (CU-07.06).

**Datos visibles.** En la web, la manager y Dirección ven cuánto cubre cada cobro y la
cotización usada (CU-04.12, CU-07.01, CU-07.07).

**Datos en la tablet.** Cuánto cubre un cobro y la cotización no bajan a la tablet. El
chofer no los ve.

**Relaciones.**

- CU-04.13 (3A), CU-05.13 (3A), CU-07.02 (9) y CU-07.06 (7) incluyen este caso.
- CU-07.06 extiende este caso (4A y 4C).

## CU-07.04. Obtener la cotización del día

| Campo | Contenido |
|---|---|
| Código | CU-07.04 |
| Nombre | Obtener la cotización del día |
| Actor | Sistema (servidor) |
| Nivel | Completo |
| Requisitos | RF7.4, RF7.5, RF10.7 |
| Restricciones | R5, R10, R19 |

**Precondición.** La carga automática está activa para al menos un par de monedas de la
operación (CU-07.05).

**Postcondición.** Queda guardada la última cotización que publicó el BCRA de cada par de
monedas con la carga automática activa, con su valor, su fecha de publicación y la hora
desde la que rige. Desde ese momento la usan los cobros del chofer (CU-07.03) y la propone
el registro de un cobro de la oficina (CU-07.02). Los cobros anteriores no cambian. El
registro de cambios guarda la carga (RF10.3).

**Escenario principal.**

1. Cada mañana, a la hora configurada (CU-10.04), el servidor corre la tarea sin
   intervención del administrador (R19).
2. El servidor pide al BCRA la última cotización oficial de cada par de monedas de la
   operación con la carga automática activa.
3. El BCRA responde con el valor de cada par y su fecha de publicación.
4. El servidor guarda cada cotización con el par de monedas, el valor con los decimales
   que publica el BCRA, la fecha de publicación, el BCRA como origen y la hora desde la
   que rige, en la hora de la operación (R5).
5. Cada cotización queda vigente desde ese momento (CU-07.03).

**Extensiones.**

- **2A. La carga automática de un par está desactivada (CU-07.05).**
  1. El servidor no lo pide. Sigue rigiendo la última cotización guardada.
  2. Ese par no da aviso de falla.
- **2B. La manager ya fijó la cotización del día de un par (CU-07.05).**
  1. El servidor no la reemplaza. La que fijó la manager rige el resto del día.
- **2C. El par no incluye ARS.**
  1. El servidor pide la relación entre las dos monedas que publica el BCRA (tipo de
     pase). El ADR de cotizaciones fija de qué publicación sale.
- **3A. El BCRA no responde, responde con un error o no trae la cotización de un par.**
  1. Las cotizaciones que llegaron se guardan como en el paso 4.
  2. El servidor vuelve a pedir las que faltan cada cierto intervalo, hasta una hora
     límite. El intervalo y la hora límite son parámetros (CU-10.04).
  3. Si a la hora límite sigue sin la cotización de un par, el servidor sigue con la
     última guardada de ese par (RF7.5).
  4. El servidor da un aviso a la manager (RF7.5) y otro al administrador (RF10.7), con
     CU-10.01.
  5. La manager puede fijar la cotización del día (CU-07.05).
- **3B. El BCRA no publicó una cotización nueva desde la carga anterior.**
  1. El servidor no guarda nada. Sigue rigiendo la última guardada.
  2. No es una falla y no da aviso.

**Datos visibles.** En la web, la manager ve cada cotización con su origen y desde cuándo
rige (CU-07.05). Los avisos no llevan montos ni datos de pasajeros y contactos.

**Datos en la tablet.** Las cotizaciones no bajan a la tablet. El chofer no las ve.

**Relaciones.**

- Este caso incluye CU-10.01 (3A).

## CU-07.05. Fijar la cotización del día

| Campo | Contenido |
|---|---|
| Código | CU-07.05 |
| Nombre | Fijar la cotización del día |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF7.6 |
| Restricciones | R5, R10 |

**Precondición.** La manager ingresó a la aplicación web.

**Postcondición.** La cotización del par de monedas queda fijada por la manager, con quién
y cuándo. Rige desde ese momento hasta que se guarda otra, con la carga automática de la
mañana siguiente o con otra que fije la manager. La usan los cobros del chofer con hora
posterior (CU-07.03) y la propone el registro de un cobro de la oficina (CU-07.02). Los
cobros anteriores no cambian. Si la manager activó o desactivó la carga automática del
par, queda así. El registro de cambios guarda quién cambió qué y cuándo (RF10.3).

**Escenario principal.**

1. La manager pide ver las cotizaciones.
2. El sistema muestra, por cada par de monedas de la operación, la cotización vigente, su
   origen (BCRA o manager), desde cuándo rige y si la carga automática está activa.
3. La manager elige un par y carga el valor del día.
4. La manager confirma.
5. El sistema guarda la cotización con el par, el valor, la manager como origen y la hora
   del registro como la hora desde la que rige.
6. El sistema muestra la cotización vigente de ese par.

**Extensiones.**

- **2A. No se pudo obtener la cotización del día (CU-07.04, 3A).**
  1. El sistema muestra que rige la última guardada, con su fecha de publicación.
- **3A. La manager desactiva la carga automática de un par.**
  1. El sistema la desactiva. La carga de la mañana deja de pedir ese par (CU-07.04).
  2. Sigue rigiendo la última cotización guardada hasta que la manager fija otra.
  3. Ese par no da aviso de falla.
- **3B. La manager vuelve a activar la carga automática de un par.**
  1. El sistema la activa. La próxima carga de la mañana guarda la cotización del BCRA
     (CU-07.04).
  2. Hasta entonces sigue rigiendo la última guardada.
- **3C. La manager quiere cambiar la cotización de cobros ya registrados.**
  1. Fijar la cotización del día no cambia los cobros anteriores.
  2. La manager los corrige uno por uno (CU-07.06).
- **4A. El valor falta o no es mayor que cero.**
  1. El sistema indica el valor y no guarda.
  2. Vuelve al paso 3.
- **4B. La manager desiste.**
  1. Nada cambia.
- **6A. Llega después un cobro de la tablet con hora anterior a la cotización fijada.**
  1. El cobro usa la cotización que regía a su hora (CU-07.03, 4C).

**Datos en la tablet.** Las cotizaciones no bajan a la tablet. El chofer no las ve.

**Relaciones.**

- CU-07.06 extiende este caso (3C).

## CU-07.06. Corregir un cobro

| Campo | Contenido |
|---|---|
| Código | CU-07.06 |
| Nombre | Corregir un cobro |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF7.7 |
| Restricciones | R5, R9, R10, R13 |

**Precondición.** La manager ingresó a la aplicación web. El cobro existe y no está
anulado.

**Postcondición.** Queda una corrección vinculada al cobro original, con los datos nuevos,
quién la registró y cuándo, o una anulación vinculada, sin motivo. El original se conserva
(R9). El cobro cuenta con los valores de su última corrección. Un cobro anulado no suma.
El servidor recalcula cuánto cubre (CU-07.03) y el estado de cobro de cada reserva
afectada (CU-07.01). El monto, la moneda y quién cobra de la reserva no cambian.

**Escenario principal.**

1. La manager abre un cobro desde los hechos del servicio (CU-04.12), el estado de cobro
   de la reserva (CU-07.01) o los cobros de un período (CU-07.07), y pide corregirlo.
2. El sistema muestra el cobro con los valores de su última corrección: lo recibido con su
   moneda, el medio de pago, quién lo cobró, quién lo registró, la hora del cobro, la
   reserva, cuánto cubre en la moneda de la reserva, la cotización usada y sus
   correcciones anteriores.
3. La manager cambia uno o más de los datos que registró una persona: lo recibido, la
   moneda, el medio de pago, la cotización, la reserva, quién lo cobró o la hora del
   cobro, si la cargó la manager.
4. Si la moneda del cobro y la de la reserva quedan distintas, el sistema propone la
   cotización que usa el cobro o, si cambió el par de monedas, la vigente del par nuevo a
   la hora del cobro. La manager la deja o carga otra.
5. La manager guarda.
6. El sistema registra la corrección vinculada al cobro original, con quién la registró y
   cuándo.
7. El servidor recalcula cuánto cubre con los valores corregidos (CU-07.03).
8. El sistema muestra el cobro con su corrección y el estado de cobro de la reserva
   actualizado.

**Extensiones.**

- **1A. El cobro está mal registrado.**
  1. La manager pide anularlo y confirma. Puede anular cualquier cobro mal registrado. El
     chofer anula los que registró él (CU-05.10).
  2. El sistema registra una anulación vinculada al cobro, sin motivo, con quién la
     registró y cuándo. El original se conserva (R9).
  3. Si el cobro es un hecho del servicio, la anulación es el mismo hecho de anulación de
     CU-04.13 (3D) y CU-05.10. Baja a la tablet con la sincronización (CU-05.13).
  4. El cobro anulado deja de sumar (CU-07.01).
  5. Una anulación no se anula. Si fue un error, el cobro se registra de nuevo (CU-04.13
     o CU-07.02).
- **2A. El cobro ya tiene correcciones.**
  1. La nueva también se vincula al original. El cobro cuenta con la última.
- **2B. El cobro está anulado.**
  1. El sistema no ofrece corregirlo ni anularlo. Un cobro anulado no suma (CU-07.01).
- **2C. El cobro está señalado sin cuánto cubre.**
  1. Pasa cuando faltó la cotización (CU-07.03, 4A), cuando cambió la moneda de la
     reserva después del cobro (CU-03.02, 5D) o cuando se registró con la reserva sin
     cargo y la reserva dejó de serlo (CU-03.02, 5F).
  2. La manager carga la cotización del par de monedas del cobro y de la reserva. Si las
     dos monedas son iguales, el cobro no lleva cotización.
  3. Sigue en el paso 5.
- **2D. El cobro es de una reserva sin cargo.**
  1. Si corresponde a otra reserva, la manager la cambia (paso 3).
  2. Si está mal registrado, la manager lo anula (1A).
- **3A. La moneda del cobro queda igual a la de la reserva.**
  1. El cobro no lleva cotización. Cubre lo recibido.
- **3B. La manager cambia la reserva.**
  1. El cobro pasa a la otra reserva. Un cobro es de una sola reserva.
  2. Cuánto cubre se calcula en la moneda de la reserva nueva.
  3. El servidor recalcula el estado de cobro de las dos reservas (CU-07.03, 1D).
- **3C. La manager cambia quién lo cobró.**
  1. Un proveedor, solo el de un servicio tercerizado que cubre la reserva y tiene fijado
     lo que cobra el proveedor en ella (CU-07.02, 3A).
  2. Un chofer, solo el chofer de un tramo de un servicio que cubre la reserva (CU-04.13,
     3A).
- **5A. Falta un dato, lo recibido o la cotización no es mayor que cero, o la hora es
  posterior al momento del registro.**
  1. El sistema indica el dato y no guarda.
  2. Vuelve al paso 3.
- **5B. La manager desiste.**
  1. Nada cambia.
- **6A. El cobro es del chofer, registrado en la tablet o por la manager en su lugar.**
  1. La corrección baja a la tablet con la sincronización, sin publicación (CU-05.13).
  2. La tablet muestra el cobro con lo recibido, la moneda y el medio de pago corregidos
     (CU-05.08, 7A). La cotización y cuánto cubre no bajan.
  3. Si la corrección saca el cobro de los servicios del chofer, porque cambia la reserva
     o quién lo cobró, la tablet lo muestra como corregido por la oficina, sin los datos
     nuevos.
  4. Si la corrección pasa el cobro a una reserva de otro servicio o a otro chofer, el
     cobro no baja a la tablet de ese servicio ni de ese chofer. Queda en la oficina.
- **6B. El cobro es de la oficina o de un proveedor.**
  1. La corrección no baja a la tablet.

**Datos visibles.** En la web, la manager y Dirección ven el cobro original y sus
correcciones y anulaciones, vinculadas, con quién registró cada una y cuándo (CU-04.12,
CU-07.01, CU-07.07).

**Datos en la tablet.** La corrección y la anulación de un cobro del chofer bajan a la
tablet. Lo recibido lo ve solo el chofer del servicio (R13). Las cotizaciones y cuánto
cubre no bajan. Lo que queda de un día terminado no se muestra a ningún chofer
(CU-05.14). Las correcciones de los cobros de la oficina y de un proveedor no bajan.

**Relaciones.**

- Este caso extiende CU-03.02 (5D, 5F y 5G), CU-04.12 (2C), CU-04.13 (3D), CU-05.08
  (\*A, 5A y 7A), CU-05.10 (3B), CU-07.02 (10A), CU-07.03 (4A y 4C) y CU-07.05 (3C).
- Este caso incluye CU-07.03 (7).

## CU-07.07. Consultar los cobros de un período

| Campo | Contenido |
|---|---|
| Código | CU-07.07 |
| Nombre | Consultar los cobros de un período |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF7.9 |
| Restricciones | R5, R9, R10, R13 |

**Objetivo.** Ver los cobros de un período, por quién cobró, moneda y medio de pago.

**Reglas.**

- **Qué muestra.** Cada cobro con la hora del cobro, la reserva, lo recibido con su
  moneda, el medio de pago, quién lo cobró, quién lo registró, cuánto cubre en la moneda
  de la reserva y la cotización usada.
- **Quién cobró.** El chofer, la oficina o el proveedor, con su nombre. Un cobro que
  registró la manager en lugar del chofer figura atribuido al chofer, con la manager como
  quien lo registró (CU-04.13).
- **Período.** Por la hora en que pasó el cobro (RNF3), en la hora de la operación (R5).
- **Agrupación.** Por quién cobró, por moneda y por medio de pago (RF7.9).
- **Totales.** Por moneda original. Los montos de monedas distintas no se suman. La
  consolidación en pesos argentinos queda para la expansión de finanzas (R10).
- **Correcciones.** El cobro figura con los valores de su última corrección y el original
  vinculado (CU-07.06).
- **Anulados.** Figuran marcados como anulados y no suman (R9).
- **Señalados.** Los cobros que no suman hasta corregirse figuran con su advertencia, sin
  cuánto cubre (CU-07.01). No suman en los totales.
- **En reservas sin cargo.** Todos los cobros figuran destacados. Los registrados con la
  reserva sin cargo, sin cuánto cubre (CU-07.01). Suman como cualquier cobro.
- **Cobros sin señal.** Aparecen cuando la tablet sincroniza (CU-05.13).
- **Desde la consulta.** La manager corrige o anula un cobro (CU-07.06). El listado se
  exporta con CU-09.07.
- **Datos visibles.** En la web, la manager y Dirección ven todos los montos. La consulta
  no baja a la tablet (R13).

## Valores pendientes

Se anotan en `docs/primera-instalacion.md`.

- **Hora de la carga automática (CU-07.04).**
- **Intervalo de los reintentos (CU-07.04).**
- **Hora límite de los reintentos (CU-07.04).**
