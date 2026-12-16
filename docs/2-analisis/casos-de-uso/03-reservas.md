# Módulo 3. Reservas

Casos de uso del alta, la modificación, la cancelación, la copia y la consulta de
reservas, y de las reservas recurrentes. Las convenciones están en `README.md`.

Todos los casos corren en la aplicación web. Donde figura la manager, también actúa el
administrador.

## CU-03.01. Crear una reserva

| Campo | Contenido |
|---|---|
| Código | CU-03.01 |
| Nombre | Crear una reserva |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF3.1, RF3.2, RF3.3, RF3.4, RF3.5, RF3.6, RF3.8, RF3.18 |
| Restricciones | R4, R5, R6, R10, R13 |

**Precondición.** La manager ingresó a la aplicación web (CU-01.01).

**Postcondición.** La reserva queda registrada con quién cobra, su moneda y, si lo lleva,
su monto. No tiene vehículo ni chofer. Ningún servicio la cubre. Aparece entre las
reservas no cubiertas de su día (RF4.2). El registro de cambios guarda quién la creó y
cuándo (RF10.3).

**Escenario principal.**

1. La manager pide crear una reserva.
2. El sistema muestra el formulario. Las fechas y horas están en la hora de la operación
   (R5).
3. La manager elige el cliente, el tipo de traslado, la modalidad y el sentido, y carga
   el nombre de referencia.
4. El sistema pide los datos propios del tipo de traslado. El número y la hora del vuelo
   en transfer-in y transfer-out. El nombre y la hora del barco en embarque y
   desembarque. Un pasajero con otro vuelo lo lleva en la lista de pasajeros (CU-03.03).
5. La manager carga esos datos, el origen, el destino, la fecha, la hora y la cantidad de
   pasajeros. La hora de la reserva es la que asigna la manager. La del vuelo o el barco
   es un dato aparte.
6. La manager elige quién cobra (chofer, oficina o sin cargo), elige la moneda (ARS, CLP
   o USD) y carga el monto. Si no elige la moneda, es ARS.
7. La manager elige el contacto que coordina la búsqueda y carga las observaciones, si
   las hay. El sistema ofrece primero los contactos del cliente de la reserva.
8. La manager guarda.
9. El sistema valida los datos y registra la reserva.
10. El sistema muestra la reserva en el despacho, entre las reservas no cubiertas de su
    día.

**Extensiones.**

- **3A. El cliente no está en el catálogo.**
  1. La manager lo da de alta sin salir de la reserva (CU-02.01).
  2. Sigue en el paso 3 con el cliente nuevo elegido.
- **4A. El tipo de traslado es centro turístico o interurbano.**
  1. El sistema no pide datos propios.
- **5A. El sentido es ida y vuelta.**
  1. La manager carga la fecha y la hora de la ida y las de la vuelta (RF3.4). La vuelta
     es posterior a la ida.
  2. Si el tipo de traslado lleva vuelo, la manager carga el número y la hora del vuelo
     de cada parte.
  3. Sigue siendo una sola reserva.
- **5B. El origen o el destino no está en el catálogo de lugares.**
  1. La manager lo da de alta sin salir de la reserva (CU-02.02).
  2. Sigue en el paso 5.
- **5C. El embarque sale del aeropuerto o el desembarque va al aeropuerto.**
  1. El sistema pide también el número y la hora del vuelo.
  2. La manager los carga. En una ida y vuelta, los de cada parte (5A).
- **6A. Cobra la oficina.**
  1. El monto es optativo.
  2. Sin monto, la reserva lleva una advertencia de monto faltante (RF3.18).
- **6B. Es sin cargo.**
  1. La reserva no lleva monto. Conserva su moneda.
  2. No lleva advertencia de monto faltante.
- **6C. Cobra el chofer y la reserva queda cubierta por un servicio tercerizado.**
  1. Quién cobra no cambia en la reserva. En lo que lleva ese servicio de la reserva
     cobra la oficina (CU-04.07, 3B).
- **7A. El contacto no está en el catálogo.**
  1. La manager lo da de alta sin salir de la reserva (CU-02.04).
  2. Sigue en el paso 7.
- **9A. Falta un dato obligatorio o un dato no es válido.**
  1. Todos los datos son obligatorios, incluido el nombre de referencia, salvo el
     contacto, las observaciones, la lista de pasajeros y el monto cuando cobra la oficina
     o es sin cargo.
  2. Incluye que cobre el chofer sin monto y que la vuelta no sea posterior a la ida.
  3. El sistema indica el dato y no guarda.
  4. Vuelve al paso donde se carga ese dato.
- **9B. La reserva cruza a Chile y no tiene la lista de pasajeros completa.**
  1. El origen o el destino es un lugar de Chile (R4).
  2. El sistema guarda la reserva y muestra la advertencia de lista incompleta (RF3.8).
     La advertencia nunca impide guardar ni publicar.
  3. La manager carga la lista en el momento (CU-03.03) o más tarde.
- **10A. El día de la reserva ya está publicado.**
  1. Ningún servicio cubre la reserva. La hoja de ruta no cambia.
  2. La reserva entra a la hoja de ruta cuando la manager la suma a un servicio (CU-04.03
     o CU-04.04) y publica el cambio (CU-04.10).

**Datos en la tablet.** La reserva baja a la tablet solo cuando la cubre un servicio
publicado. Todos los choferes ven el monto, el nombre de referencia y los datos de
pasajeros (R13).

**Relaciones.**

- CU-02.01, CU-02.02 y CU-02.04 extienden este caso (3A, 5B y 7A).
- CU-03.03 extiende este caso (9B).
- CU-03.07 incluye este caso (4).
- Este caso extiende CU-03.04 (5B) y CU-04.10 (3G).

## CU-03.02. Modificar una reserva

| Campo | Contenido |
|---|---|
| Código | CU-03.02 |
| Nombre | Modificar una reserva |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF3.9, RF3.8, RF3.18, RF4.19 |
| Restricciones | R4, R5, R6, R9, R10, R13, R18 |

**Precondición.** La manager ingresó a la aplicación web. La reserva existe y no está
cancelada.

**Postcondición.** La reserva queda con los datos nuevos y el registro de cambios guarda
quién la cambió, qué y cuándo (RF10.3). Un cambio que haría que un servicio deje de
cubrirla o de cumplir RF4.10, que baje los pasajeros por debajo de lo repartido o que
la deje bajando antes de subir, no se guarda (6A, 6B y 6E). Quedan en conflicto los
servicios que quedaron sin reservas y los que necesitan que la manager vuelva a repartir
el monto. Si servicios publicados la cubren, el cambio queda pendiente en cada uno, para
publicar o revertir por servicio (CU-04.10). Los servicios que toca el cambio van
juntos. Hasta entonces, el chofer sigue viendo la versión anterior. En un servicio
iniciado o finalizado, el cambio baja enseguida a la tablet, sin publicación (5C). En
un servicio de un día terminado, el cambio se guarda directo, sin publicación y sin
bajar a la tablet (5H).

**Escenario principal.**

1. La manager busca la reserva (CU-03.08) y pide modificarla.
2. El sistema muestra la reserva con sus datos y los servicios que la cubren.
3. La manager cambia uno o más datos de los que se cargan en CU-03.01, pasos 3 a 7.
4. La manager guarda.
5. El sistema valida los datos con las reglas de CU-03.01 y registra el cambio.
6. El sistema verifica que cada servicio que cubre la reserva la siga cubriendo y siga
   cumpliendo RF4.10. Si alguno no, no guarda el cambio (6A).
7. El sistema muestra la reserva actualizada.

**Extensiones.**

- **3A. El dato nuevo no está en su catálogo.**
  1. La manager da de alta el cliente, el lugar o el contacto sin salir de la reserva
     (CU-02.01, CU-02.02 o CU-02.04).
  2. Sigue en el paso 3.
- **3B. La reserva fue generada por una reserva recurrente.**
  1. El cambio vale solo para esta reserva, que conserva el vínculo con el molde.
  2. Para cambiar las reservas desde una fecha en adelante, la manager usa CU-03.06.
- **3C. El cambio de tipo de traslado, origen, destino o sentido cambia los datos
  propios.**
  1. El sistema pide los que pasan a corresponder (CU-03.01, paso 4, 5A y 5C). En una ida
     y vuelta, el vuelo va en cada parte.
  2. Los que dejan de corresponder salen de la reserva.
- **3D. La reserva tiene una parte cancelada (CU-03.04, 2A).**
  1. El sentido y los datos de la parte cancelada no cambian (R9).
- **5A. Falta un dato obligatorio o un dato no es válido.**
  1. El sistema indica el dato y no guarda.
  2. Vuelve al paso 3.
- **5B. Después del cambio, la reserva cruza a Chile sin la lista de pasajeros completa.**
  1. El sistema guarda el cambio y muestra la advertencia de lista incompleta (RF3.8).
     La advertencia nunca impide guardar ni publicar.
  2. La manager carga la lista en el momento (CU-03.03) o más tarde.
- **5C. El cambio afecta a un servicio iniciado o finalizado de un día que no terminó.**
  1. El sistema guarda el cambio con las reglas de este caso, incluidas 5D a 5G y 6A a
     6E (`README.md`, "Servicios iniciados o finalizados").
  2. En ese servicio, el cambio no queda pendiente ni se publica.
  3. El cambio baja enseguida a la tablet con la sincronización (CU-05.13, 5F), sin
     versión nueva. Con el servicio iniciado, la tablet le muestra al chofer asignado que
     el servicio fue modificado, con los cambios destacados (CU-05.01, 3E).
  4. Con el servicio finalizado, el cambio baja sin notificación al chofer. Si el cambio
     lo vuelve a iniciado, baja con la notificación, como en el paso 3.
  5. Los hechos ya registrados en el servicio se conservan y cuentan con su hora (R9).
  6. Si el cambio deja el servicio en conflicto, baja igual. El servicio se destaca en el
     despacho hasta que la manager lo resuelve.
  7. La manager puede avisarle al chofer por teléfono (R18).
  8. En los demás servicios que toca el cambio, sigue en 5H o 7A.
- **5D. Cambia el monto o la moneda y la reserva tiene cobros (solo con la expansión de
  finanzas).**
  1. Los cobros no cambian (R9). El estado de cobro de la reserva se recalcula con el
     monto nuevo (CU-07.01).
  2. Si cambia la moneda, cada cobro sin cuánto cubre en la moneda nueva queda señalado
     como advertencia y no suma en el estado de cobro hasta que la manager lo corrige
     (CU-07.06).
- **5E. Después del cambio, la reserva cobra la oficina y no tiene monto.**
  1. El sistema guarda el cambio y muestra la advertencia de monto faltante (RF3.18).
- **5F. La reserva deja de ser sin cargo y tiene cobros (solo con la expansión de
  finanzas).**
  1. Los cobros no cambian (R9).
  2. Los cobros con cuánto cubre en la moneda de la reserva cuentan en su estado de cobro
     (CU-07.01). Los señalados no suman hasta que la manager los corrige (CU-07.06).
- **5G. La reserva pasa a ser sin cargo y tiene cobros (solo con la expansión de
  finanzas).**
  1. Los cobros no cambian (R9).
  2. La reserva los muestra y no los cuenta en su estado de cobro, que pasa a "sin
     cargo" (CU-07.01).
- **5H. El cambio afecta a un servicio de un día terminado.**
  1. El sistema guarda el cambio con las reglas de este caso, en cualquier estado del
     servicio.
  2. En ese servicio, el cambio no queda pendiente, no se publica, no baja a la tablet y
     no se le notifica al chofer (CU-05.14).
  3. Los hechos ya registrados en el servicio se conservan y cuentan con su hora (R9).
  4. Si el cambio deja el servicio en conflicto, el servicio se destaca en el despacho
     hasta que la manager lo resuelve. No lleva la marca de revisión.
  5. En los demás servicios que toca el cambio, sigue en 5C o 7A.
- **6A. Un servicio dejaría de cubrir la reserva o de cumplir RF4.10.**
  1. Pasa cuando un cambio de fecha u hora deja a la reserva fuera de lo que cubre el
     servicio. También cuando el servicio supera la capacidad del vehículo. En un servicio
     tercerizado no se controla la capacidad (CU-04.04, 5C). Las paradas de la reserva,
     cuando cambia su origen, su destino o su hora, siguen en 6E.
  2. El sistema no guarda el cambio e indica la regla y el servicio que choca (RF4.10).
  3. La manager primero mueve la reserva: la saca del servicio (CU-04.04) o la reparte
     (CU-04.05). Después vuelve a cambiarla desde el paso 3.
- **6B. Cambia la cantidad de pasajeros.**
  1. Si sube y la reserva está en un solo servicio, los pasajeros nuevos entran en ese
     servicio. Si se pasa la capacidad del vehículo, sigue en 6A.
  2. Si sube y la reserva está repartida, los pasajeros nuevos quedan sin cubrir. La
     reserva aparece como cubierta en parte (RF4.2) y la manager los ubica con CU-04.05.
  3. Si baja por debajo de lo repartido entre servicios, el sistema no guarda el cambio e
     indica el reparto. La manager primero ajusta el reparto (CU-04.05) y vuelve a
     cambiar la cantidad.
- **6C. Cambia el sentido de la reserva.**
  1. La parte que se saca de la reserva sale del servicio que la cubría. Las paradas que
     quedan sin reservas salen del itinerario.
  2. Si ese servicio queda sin reservas, el sistema lo marca en conflicto (RF4.19). La
     manager decide si lo cancela (CU-04.08) o le suma otra reserva (CU-04.04).
  3. Si la parte que queda deja de encajar en su servicio, ese servicio sigue en 6A.
- **6D. Cambia el monto, la moneda o quién cobra.**
  1. Si la reserva está repartida y después del cambio cobra el chofer, el sistema marca
     en conflicto los servicios del reparto (RF4.19) hasta que la manager vuelve a
     repartir el monto entre ellos (CU-04.05).
  2. Si la reserva está repartida y pasa a cobrar la oficina o queda sin cargo, los
     servicios del reparto dejan de llevar monto y no quedan en conflicto por el reparto.
  3. Si la reserva pasa a cobrar el chofer y la cubre un servicio tercerizado, en lo que
     lleva ese servicio de la reserva cobra la oficina (CU-04.07, 3B).
  4. En los demás casos, el cambio no deja ningún servicio en conflicto.
- **6E. Cambia el origen, el destino o la hora de la reserva.**
  1. Si cambia el origen o la hora y el servicio tiene otra parada de subida en el origen
     de la reserva y a su hora, la reserva pasa a esa parada.
  2. Si no la tiene, la reserva pasa a una parada de subida propia, en su origen. Si ya
     tenía una parada propia y cambió solo la hora, sigue en esa parada, con la hora
     nueva.
  3. Si cambia el destino y el servicio tiene otra parada de bajada en el destino nuevo,
     la reserva pasa a esa parada. Si no la tiene, pasa a una parada de bajada propia, en
     su destino nuevo.
  4. Una parada propia nueva queda en el lugar del itinerario de la parada que la reserva
     deja. La manager la puede mover después (CU-04.04).
  5. La parada que queda sin reservas sale del itinerario. Los pasajeros con lugar propio
     siguen en la parada de su lugar (CU-03.03, 3D).
  6. El cambio de parada no deja el servicio en conflicto. Si la reserva quedaría
     bajando antes de subir, el sistema no guarda el cambio e indica la reserva y el
     servicio (RF4.10). La manager primero ordena las paradas del servicio (CU-04.04) y
     vuelve a cambiar la reserva.
- **7A. Un servicio publicado de un día que no terminó cubre la reserva.**
  1. El sistema muestra el cambio como pendiente de publicar.
  2. La manager elige seguir editando, publicarlo o revertirlo (CU-04.10). Se publica o
     se revierte por servicio, y los servicios que toca este cambio van juntos. Publicar
     actualiza solo los servicios afectados y notifica a sus choferes.
  3. Si el servicio quedó en conflicto (6C o 6D), no se puede publicar hasta
     resolverlo. Hasta que se publica el arreglo, el chofer sigue viendo la versión
     anterior, con la marca de servicio en revisión por la oficina (RF5.26).

**Datos en la tablet.** Un cambio de la reserva llega a la tablet con la publicación.
Con el servicio iniciado o finalizado, baja enseguida, sin publicación (5C). En un día
terminado, no baja (5H). Todos los choferes ven el monto (R13).

**Relaciones.**

- CU-02.01, CU-02.02 y CU-02.04 extienden este caso (3A).
- CU-03.03 extiende este caso (5B).
- Con la expansión de finanzas, CU-07.06 extiende este caso (5D y 5F).
- CU-04.04 y CU-04.08 extienden este caso (6C).
- CU-04.04 extiende este caso (6E).
- CU-04.04 extiende este caso (6A).
- CU-04.05 extiende este caso (6A, 6B y 6D).
- CU-04.10 extiende este caso (7A).
- CU-03.06 incluye este caso (7).
- Este caso extiende CU-04.09 (3A).
- Este caso extiende CU-03.08 (6C).
- Con la expansión de finanzas, este caso extiende CU-07.02 (3C).

## CU-03.03. Cargar la lista de pasajeros

| Campo | Contenido |
|---|---|
| Código | CU-03.03 |
| Nombre | Cargar la lista de pasajeros |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF3.7, RF3.17, RF3.8, RF4.19 |
| Restricciones | R4, R6, R13, R18 |

**Precondición.** La manager ingresó a la aplicación web. La reserva existe y no está
cancelada.

**Postcondición.** La reserva queda con su lista de pasajeros, completa o no. Si un lugar
propio deja una reserva bajando antes de subir, no se guarda (3D). Si
un servicio publicado cubre la reserva, el cambio queda pendiente de publicar (5D). Con
el servicio iniciado o finalizado, baja enseguida a la tablet (5E). El registro de
cambios guarda quién la cambió y cuándo (RF10.3).

**Escenario principal.**

1. La manager abre la reserva (CU-03.08) y pide cargar la lista de pasajeros.
2. El sistema muestra la lista actual, la cantidad de pasajeros de la reserva y cuántos
   hay cargados.
3. La manager agrega pasajeros con nombre, apellido, nacionalidad, documento, teléfono y
   una observación de texto libre. Todos los datos son opcionales.
4. La manager guarda.
5. El sistema registra la lista y la muestra.

**Extensiones.**

- **3A. Un pasajero ya cargado tiene un error o no viaja.**
  1. La manager corrige sus datos o lo quita de la lista.
  2. Sigue en el paso 4.
- **3B. La manager importa la lista desde una planilla (RF3.17).**
  1. La manager elige el archivo. El formato de la planilla lo fija el diseño.
  2. Si la lista ya tenía pasajeros cargados, el sistema advierte que la importación la
     reemplaza.
  3. El sistema lee los pasajeros y los muestra en lugar de la lista anterior.
  4. Sigue en el paso 3.
- **3C. El sistema no puede leer la planilla.**
  1. El sistema lo indica y la lista no cambia.
  2. Vuelve al paso 3.
- **3D. Un pasajero sube o baja en otro lugar, o viaja en otro vuelo, que la reserva.**
  1. La manager le carga su propio lugar de subida o de bajada, del catálogo de lugares
     (CU-02.02), o su propio vuelo, con el número y la hora. En una ida y vuelta, el
     lugar y el vuelo de cada parte.
  2. El pasajero sube o baja en la parada de su lugar. Si un servicio cubre la reserva,
     el sistema arma sus paradas como en CU-04.03, paso 4, y sigue como en CU-03.02, 6E.
     Una parada propia nueva va después de la de su reserva. Si el pasajero queda
     bajando antes de subir, no se guarda. En una reserva repartida, el lugar propio no
     arma paradas.
  3. El vuelo propio no cambia la hora de la reserva ni las paradas.
- **5A. La reserva cruza a Chile y la lista queda incompleta.**
  1. La lista está completa cuando tiene tantos pasajeros como la cantidad de la reserva,
     cada uno con nombre, apellido, nacionalidad y documento.
  2. El sistema guarda la lista y muestra la advertencia de lista incompleta (RF3.8).
     La advertencia nunca impide guardar ni publicar.
- **5B. La reserva cruza a Chile y la lista queda completa.**
  1. El sistema deja de mostrar la advertencia de lista incompleta.
- **5C. La lista tiene más pasajeros que la cantidad de la reserva.**
  1. El sistema guarda la lista y muestra una advertencia. La advertencia nunca impide
     guardar ni publicar.
- **5D. Un servicio publicado cubre la reserva.**
  1. El sistema muestra el cambio como pendiente de publicar.
  2. La manager elige seguir editando, publicarlo o revertirlo (CU-04.10). Se publica o
     se revierte por servicio. Si la reserva está repartida, los servicios del reparto
     van juntos.
- **5E. Un servicio iniciado o finalizado cubre la reserva.**
  1. El cambio baja enseguida a la tablet, sin publicación, como en CU-03.02, 5C. Con el
     servicio finalizado, baja sin notificación al chofer, salvo que lo vuelva a
     iniciado.

**Datos en la tablet.** Los pasajeros bajan a la tablet con la hoja de ruta publicada o,
con el servicio iniciado o finalizado, enseguida (5E). Todos los choferes ven, en el
detalle, el nombre, el teléfono, el documento y la observación de cada pasajero, y su
lugar y su vuelo propios, si los tiene. La tablet los borra de los días terminados, una
vez enviados los hechos (RF5.23, R13). Las agendas llevan los mismos datos (R13).

**Relaciones.**

- Este caso extiende CU-03.01 (9B), CU-03.02 (5B), CU-03.05 (8A), CU-03.06 (7D) y
  CU-04.09 (3A).
- CU-02.02 extiende este caso (3D).
- CU-04.10 extiende este caso (5D).
- Este caso extiende CU-03.08 (6C).

## CU-03.04. Cancelar una reserva

| Campo | Contenido |
|---|---|
| Código | CU-03.04 |
| Nombre | Cancelar una reserva |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF3.11, RF4.19 |
| Restricciones | R6, R9, R18 |

**Precondición.** La manager ingresó a la aplicación web. La reserva existe y no está
cancelada.

**Postcondición.** La reserva queda cancelada, con el motivo, quién la canceló y cuándo.
No se borra ni se reactiva. Sale de los servicios que la cubrían. Los servicios que
quedaron sin reservas quedan en conflicto. Su estado se deriva de la cancelación y deja de
contar entre las reservas por cubrir. El registro de cambios guarda la cancelación
(RF10.3).

**Escenario principal.**

1. La manager abre la reserva (CU-03.08) y pide cancelarla.
2. El sistema muestra los servicios que la cubren y pide el motivo.
3. La manager carga el motivo y confirma.
4. El sistema registra la cancelación con el motivo, quién y cuándo, y saca la reserva de
   los servicios que la cubrían. Las paradas que quedan sin reservas salen del
   itinerario.
5. El sistema muestra la reserva cancelada.

**Extensiones.**

- **2A. La reserva es de ida y vuelta.**
  1. El sistema pide qué se cancela: la reserva entera, solo la ida o solo la vuelta.
  2. Si se cancela una parte, la otra sigue vigente.
- **2B. Un servicio que cubre lo que se cancela ya se inició o finalizó.**
  1. El sistema cancela igual. La reserva sale del servicio, que conserva sus hechos
     (R9).
  2. En ese servicio, la cancelación no queda pendiente. Baja enseguida a la tablet, sin
     publicación, como en CU-03.02, 5C. Con el servicio finalizado, baja sin
     notificación al chofer.
  3. Si el servicio queda sin reservas, sigue en 4C.
- **3A. La manager no carga el motivo.**
  1. El sistema no cancela. El motivo es obligatorio.
- **3B. La manager desiste.**
  1. La reserva no cambia.
- **4A. La reserva fue generada por una reserva recurrente.**
  1. Se cancela solo esta reserva. Las de los otros días no cambian.
  2. Para cancelar desde una fecha en adelante, la manager usa CU-03.06.
- **4B. La reserva tiene cobros registrados (solo con la expansión de finanzas).**
  1. Los cobros se conservan tal como están (R9).
  2. La reserva figura como cancelada, con sus cobros, y nunca entre las reservas con
     cobro pendiente (CU-07.01). Puede recibir cobros de la oficina (CU-07.02).
- **4C. Un servicio queda sin reservas.**
  1. El sistema marca el servicio en conflicto (RF4.19).
  2. La manager decide si lo cancela (CU-04.08) o le suma otra reserva (CU-04.04).
- **5A. Quedan servicios con otras reservas.**
  1. La manager decide si modifica cada uno (CU-04.04) o lo cancela (CU-04.08).
- **5B. Un servicio publicado cubría la reserva.**
  1. El sistema muestra la cancelación como pendiente de publicar.
  2. La manager la publica en el momento o más tarde (CU-04.10). La cancelación no se
     revierte. Si fue un error, la manager carga la reserva de nuevo (CU-03.01) o la
     copia (CU-03.07).
  3. Se publica por servicio, y los servicios que cubrían la reserva van juntos. Publicar
     actualiza solo esos servicios y notifica a sus choferes.
  4. Si un servicio quedó en conflicto (4C), ninguno de los que cubrían la reserva se
     publica hasta resolverlo. Hasta que se publica el arreglo, el chofer sigue viendo la
     versión anterior, con la marca de servicio en revisión por la oficina (RF5.26).
  5. Si el servicio se inicia antes de publicarse la cancelación, queda en conflicto, con
     la cancelación pendiente. El servicio no admite otros cambios hasta que la manager
     publica la cancelación (CU-04.10, 4E).

**Datos en la tablet.** La cancelación baja a la tablet con la publicación o, con el
servicio iniciado o finalizado, enseguida (2B).

**Relaciones.**

- CU-04.04 y CU-04.08 extienden este caso (4C y 5A).
- CU-04.10 extiende este caso (5B).
- CU-03.01 y CU-03.07 extienden este caso (5B).
- CU-03.06 incluye este caso (5A y 5B).
- Este caso extiende CU-04.08 (4A).
- Este caso extiende CU-03.08 (6C).

## CU-03.05. Crear una reserva recurrente

| Campo | Contenido |
|---|---|
| Código | CU-03.05 |
| Nombre | Crear una reserva recurrente |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF3.12, RF3.8 |
| Restricciones | R4, R5, R6, R10, R13 |

**Precondición.** La manager ingresó a la aplicación web.

**Postcondición.** El molde queda registrado, con una reserva generada por cada día del
rango que cae en los días de la semana elegidos. Cada reserva conserva el vínculo con el
molde y se edita por separado. Ninguna tiene vehículo ni chofer, y aparecen entre las
reservas no cubiertas de su día (RF4.2). El registro de cambios guarda quién creó el
molde y cuándo (RF10.3).

**Escenario principal.**

1. La manager pide crear una reserva recurrente.
2. El sistema muestra el formulario del molde.
3. La manager carga los datos de la reserva como en CU-03.01, pasos 3 a 7, con la hora sin
   fecha. El monto, si lo lleva, es el de cada reserva por día, con su moneda (R10).
4. La manager carga el rango de fechas y los días de la semana.
5. La manager guarda.
6. El sistema valida los datos con las reglas de CU-03.01 y registra el molde.
7. El sistema genera una reserva por cada día del rango que cae en uno de los días
   elegidos.
8. El sistema muestra las reservas generadas.

**Extensiones.**

- **3A. El sentido es ida y vuelta.**
  1. La manager carga la hora de la ida y la de la vuelta. La vuelta es el mismo día que
     la ida y posterior a ella.
  2. Cada reserva generada lleva su ida y su vuelta (RF3.4).
  3. Una vuelta en otro día es una reserva aparte.
- **3B. El cliente, un lugar o el contacto no está en su catálogo.**
  1. La manager lo da de alta sin salir del molde (CU-02.01, CU-02.02 o CU-02.04).
  2. Sigue en el paso 3.
- **6A. Falta un dato obligatorio o un dato no es válido.**
  1. El sistema indica el dato y no guarda.
  2. Vuelve al paso donde se carga ese dato.
- **7A. Ningún día del rango cae en los días elegidos.**
  1. El sistema lo indica y no genera reservas.
  2. Vuelve al paso 4.
- **8A. Las reservas cruzan a Chile.**
  1. Ninguna tiene lista de pasajeros. El sistema muestra la advertencia de lista
     incompleta en cada una (RF3.8). La advertencia nunca impide guardar ni publicar.
  2. La manager carga la lista de cada reserva en el momento (CU-03.03) o más tarde.
- **8B. Alguno de los días ya está publicado.**
  1. Ningún servicio cubre las reservas generadas. La hoja de ruta no cambia.

**Datos en la tablet.** Como en CU-03.01. Cada reserva baja a la tablet cuando la cubre un
servicio publicado, y todos los choferes ven el monto (R13).

**Relaciones.**

- CU-02.01, CU-02.02 y CU-02.04 extienden este caso (3B).
- CU-03.03 extiende este caso (8A).

## CU-03.06. Modificar o cancelar una reserva recurrente

| Campo | Contenido |
|---|---|
| Código | CU-03.06 |
| Nombre | Modificar o cancelar una reserva recurrente |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF3.13, RF3.8, RF4.19 |
| Restricciones | R4, R5, R6, R9, R10, R13, R18 |

**Precondición.** La manager ingresó a la aplicación web. El molde existe y no está
cancelado.

**Postcondición.** El molde queda con los datos nuevos desde la fecha elegida. Las
reservas generadas desde esa fecha quedan modificadas o canceladas, incluidas las que se
habían modificado por separado. Las anteriores no cambian. Las reservas canceladas salen
de sus servicios. Un cambio que haría que un servicio deje de cubrir una reserva o de
cumplir RF4.10, incluida una reserva que quedaría bajando antes de subir, no se guarda
(7C). Los servicios que quedaron sin reservas o con un reparto del monto por volver a
hacer quedan en conflicto (7F). El registro de cambios guarda quién cambió qué y cuándo
(RF10.3).

**Escenario principal.**

1. La manager abre el molde, o una reserva generada por él, y pide modificarlo.
2. El sistema pide la fecha desde la que rige el cambio.
3. La manager elige la fecha.
4. El sistema muestra las reservas generadas desde esa fecha y los servicios que las
   cubren.
5. La manager cambia los datos del molde, los de CU-03.05, pasos 3 y 4, con sus reglas.
6. La manager guarda.
7. El sistema valida los datos y aplica el cambio a cada reserva generada desde esa fecha,
   con las reglas de CU-03.02.
8. El sistema muestra las reservas afectadas.

**Extensiones.**

- **3A. La fecha es pasada.**
  1. El sistema no la acepta.
  2. Vuelve al paso 3.
- **5A. La manager cancela el molde desde la fecha.**
  1. La manager carga el motivo y confirma.
  2. El sistema cancela cada reserva generada desde esa fecha con las reglas de CU-03.04.
     Cada reserva cancelada sale de sus servicios. Las paradas que quedan sin reservas
     salen del itinerario.
  3. Una reserva con un servicio que ya se inició sigue como en 7E.
  4. El molde no genera más reservas.
- **5B. Cambia el rango de fechas o los días de la semana.**
  1. El sistema genera las reservas de los días que entran.
  2. La manager carga el motivo, y el sistema cancela las reservas de los días que salen
     con las reglas de CU-03.04. Cada reserva cancelada sale de sus servicios. Las paradas
     que quedan sin reservas salen del itinerario.
- **5C. El dato nuevo no está en su catálogo.**
  1. La manager lo da de alta sin salir del molde (CU-02.01, CU-02.02 o CU-02.04).
  2. Sigue en el paso 5.
- **7A. Falta un dato obligatorio o un dato no es válido.**
  1. El sistema indica el dato y no guarda.
  2. Vuelve al paso 5.
- **7B. Una reserva desde la fecha se había modificado por separado (CU-03.02).**
  1. El cambio del molde pisa solo los datos que cambian en el molde. Si cambia el
     sentido, también las horas de las partes.
  2. Lo demás que se cambió a mano en esa reserva se conserva.
- **7C. Un servicio dejaría de cubrir una reserva o de cumplir RF4.10.**
  1. El sistema no guarda ningún cambio del molde (todo o nada) e indica la regla y los
     servicios que chocan, como en CU-03.02, 6A y 6E.
  2. La manager primero mueve las reservas que chocan (CU-04.04 o CU-04.05) y vuelve a
     cambiar el molde.
- **7D. Después del cambio, las reservas cruzan a Chile sin la lista completa.**
  1. El sistema guarda el cambio y muestra la advertencia de lista incompleta en cada una
     (RF3.8). La advertencia nunca impide guardar ni publicar.
  2. La manager carga la lista de cada reserva en el momento (CU-03.03) o más tarde.
- **7E. Un servicio que cubre una de las reservas ya se inició o finalizó.**
  1. Pasa cuando la fecha elegida es hoy.
  2. El sistema aplica el cambio igual. En ese servicio, el cambio baja enseguida a la
     tablet, sin publicación, como en CU-03.02, 5C. La cancelación sigue CU-03.04, 2B.
- **7F. El cambio de molde deja servicios en conflicto.**
  1. El sistema guarda el cambio. Pasa cuando cambió el sentido, como en CU-03.02, 6C, o
     el monto, la moneda o quién cobra en una reserva repartida o que cubre un servicio
     tercerizado, como en CU-03.02, 6D.
  2. Los servicios quedan en conflicto (RF4.19). La manager los resuelve cuando quiera,
     con CU-04.04, CU-04.05, CU-04.06, CU-04.07 o CU-04.08.
- **8A. Un servicio publicado cubre alguna de las reservas.**
  1. El sistema muestra los cambios como pendientes de publicar.
  2. La manager elige seguir editando, publicarlos o revertirlos (CU-04.10). Se publica
     o se revierte por servicio, y los servicios que toca el cambio de una misma reserva
     van juntos.
  3. Las reservas canceladas (5A y 5B) no se revierten, solo se publican (CU-03.04, 5B).
  4. Si un servicio quedó en conflicto, no se puede publicar hasta resolverlo. Hasta que
     se publica el arreglo, el chofer sigue viendo la versión anterior, con la marca de
     servicio en revisión por la oficina (RF5.26).

**Datos en la tablet.** Como en CU-03.02.

**Relaciones.**

- Este caso incluye CU-03.02 (7) y CU-03.04 (5A y 5B).
- CU-02.01, CU-02.02 y CU-02.04 extienden este caso (5C).
- CU-03.03 extiende este caso (7D).
- CU-04.04 y CU-04.05 extienden este caso (7C).
- CU-04.04, CU-04.05, CU-04.06, CU-04.07 y CU-04.08 extienden este caso (7F).
- CU-04.10 extiende este caso (8A).
- Este caso extiende CU-03.08 (6C).

## CU-03.07. Copiar una reserva

| Campo | Contenido |
|---|---|
| Código | CU-03.07 |
| Nombre | Copiar una reserva |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF3.16 |
| Restricciones | R4, R5, R6, R10, R13 |

**Precondición.** La manager ingresó a la aplicación web. La reserva original existe,
cancelada o no.

**Postcondición.** Queda registrada una reserva nueva, sin vínculo con la original ni con
un molde, con las mismas condiciones que deja CU-03.01. Lleva la lista de pasajeros de la
original y no lleva cobros. La original no cambia.

**Escenario principal.**

1. La manager abre la reserva (CU-03.08) y pide copiarla.
2. El sistema abre el formulario de una reserva nueva con todos los datos de la original,
   incluida la lista de pasajeros, salvo la fecha y los cobros.
3. La manager carga la fecha y cambia lo que haga falta, como en CU-03.01, pasos 3 a 7,
   con sus extensiones.
4. Sigue CU-03.01 desde el paso 8.

**Extensiones.**

- **2A. La original fue generada por una reserva recurrente.**
  1. La copia no queda vinculada al molde.
- **2B. La original está cancelada.**
  1. La copia no lleva la cancelación.
- **3A. La manager desiste.**
  1. El sistema no crea nada.

**Datos en la tablet.** Como en CU-03.01 y CU-03.03.

**Relaciones.**

- Este caso incluye CU-03.01 (4).
- Este caso extiende CU-03.04 (5B) y CU-04.10 (3G).
- Este caso extiende CU-03.08 (6C).

## CU-03.08. Consultar las reservas

| Campo | Contenido |
|---|---|
| Código | CU-03.08 |
| Nombre | Consultar las reservas |
| Actor | Manager, Dirección |
| Nivel | Completo |
| Requisitos | RF3.14, RF3.15 |
| Restricciones | R5, R10 |

**Precondición.** El usuario ingresó a la aplicación web (CU-01.01).

**Postcondición.** Nada cambia.

**Escenario principal.**

1. El usuario pide la lista de reservas.
2. El sistema muestra las reservas con su fecha y hora, nombre de referencia, cliente,
   tipo de traslado, cantidad de pasajeros y estado de la reserva (RF3.15).
3. El usuario busca por texto, incluido el nombre de referencia, o filtra por fecha,
   cliente, tipo de traslado, estado, vehículo, chofer, origen y destino. El vehículo y el
   chofer son los de los servicios que cubren la reserva.
4. El sistema muestra las reservas que coinciden.
5. El usuario abre una.
6. El sistema muestra el detalle: sus datos, quién cobra, la moneda y el monto, la
   lista de pasajeros con sus advertencias y los servicios que la cubren, con el estado de
   cada uno.

**Extensiones.**

- **4A. Ninguna reserva coincide.**
  1. El sistema lo informa.
- **4B. El usuario exporta el listado.**
  1. Sigue en CU-09.07.
- **6A. La reserva está cancelada.**
  1. El detalle muestra el motivo, quién la canceló y cuándo.
- **6B. La reserva fue generada por una reserva recurrente.**
  1. El detalle muestra el vínculo con el molde.
- **6C. El usuario es la manager.**
  1. Desde el detalle puede modificar la reserva (CU-03.02), cargar la lista de pasajeros
     (CU-03.03), cancelarla (CU-03.04), copiarla (CU-03.07) o cambiar el molde
     (CU-03.06), cada uno con su precondición.
  2. Si la reserva está cancelada, solo puede copiarla o cambiar el molde.
- **6D. El usuario es Dirección.**
  1. Ve lo mismo que la manager, sin ninguna acción que cambie la reserva. Dirección
     consulta y no modifica (`03-descripcion-general.md`, rol Dirección).

**Datos visibles.** En la web, la manager y Dirección ven el monto y los datos de
pasajeros y contactos. R13 rige en la tablet.

**Relaciones.**

- CU-03.02, CU-03.03, CU-03.04, CU-03.06 y CU-03.07 extienden este caso (6C).
- CU-04.01 incluye este caso (7).
- CU-09.07 extiende este caso (4B).
