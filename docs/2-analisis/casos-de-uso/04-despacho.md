# Módulo 4. Despacho

Casos de uso del calendario, el armado, la asignación y la cancelación de servicios, la
publicación y los hechos que se consultan o se registran desde la oficina. Las
convenciones están en `README.md`.

Todos los casos corren en la aplicación web. Donde figura la manager, también actúa el
administrador. Ningún caso de este módulo corre en la tablet. No llevan extensiones sin
señal (R1) ni de tablet apagada (R3). Lo que baja a la tablet se indica en
"Datos en la tablet".

## CU-04.01. Consultar el calendario de reservas y servicios

| Campo | Contenido |
|---|---|
| Código | CU-04.01 |
| Nombre | Consultar el calendario de reservas y servicios |
| Actor | Manager, Dirección |
| Nivel | Completo |
| Requisitos | RF4.1, RF4.2, RF4.15, RF4.19 |
| Restricciones | R5, R6, R13 |

**Precondición.** El usuario ingresó a la aplicación web (CU-01.01).

**Postcondición.** Nada cambia.

**Escenario principal.**

1. El usuario abre el despacho.
2. El sistema muestra el día en curso en la hora de la operación (R5). Los servicios van
   en orden de hora, cada uno con su horario estimado, sus paradas, la cantidad de
   pasajeros, el vehículo y el chofer o el proveedor, y su estado (RF4.15).
3. El sistema muestra aparte las reservas del día que ningún servicio cubre o que están
   cubiertas en parte, con los pasajeros que faltan ubicar (RF4.2).
4. El usuario elige la vista por día, semana o mes, y el período.
5. El sistema muestra las reservas y los servicios de cada día del período (RF4.1), con
   los mismos destacados que en el día.
6. El usuario abre un servicio o una reserva.
7. El sistema muestra el detalle del servicio, con sus reservas, sus paradas en orden y
   sus hechos (CU-04.12), o el detalle de la reserva (CU-03.08).

**Extensiones.**

- **2A. Un servicio está en conflicto.**
  1. El sistema lo destaca, con el motivo del conflicto (RF4.19).
  2. Si el servicio estaba publicado, indica que su chofer lo ve en revisión por la
     oficina (RF5.26).
- **2B. Un servicio tiene cambios pendientes de publicar.**
  1. El sistema lo destaca y ofrece publicarlos o, si el servicio ya estaba publicado,
     revertirlos (CU-04.10).
- **2C. El día está publicado.**
  1. El sistema muestra el número de la última versión y cuántos cambios quedan
     pendientes de publicar.
  2. El usuario exporta la hoja de ruta (CU-09.01). La manager exporta también la agenda
     del día (CU-09.02) o la de un chofer (CU-09.03).
- **2D. Una reserva tiene advertencias pendientes.**
  1. El sistema muestra la advertencia en la reserva y en el servicio que la cubre
     (RF3.8, RF3.18).
- **2E. Hay avisos.**
  1. El sistema los muestra en el despacho a medida que se generan (CU-10.02).
- **2F. Un servicio no tiene vehículo y chofer, ni está tercerizado.**
  1. El sistema lo destaca e indica que queda afuera de la publicación hasta tener los
     dos o estar tercerizado.
- **3A. Todas las reservas del día están cubiertas.**
  1. El sistema lo informa.
- **4A. La manager exporta los servicios tercerizados a un proveedor.**
  1. Elige el proveedor y el período.
  2. Sigue en CU-09.04.
- **6A. El usuario es la manager.**
  1. Desde el calendario puede consultar la disponibilidad (CU-04.02), armar un servicio
     (CU-04.03), modificarlo (CU-04.04), repartir una reserva (CU-04.05), asignar
     (CU-04.06), tercerizar (CU-04.07), cancelar (CU-04.08), publicar el día (CU-04.09) o
     los cambios (CU-04.10), cada uno con su precondición.
- **6B. El usuario es Dirección.**
  1. Ve lo mismo que la manager, sin ninguna acción que cambie reservas o servicios.
- **7A. El servicio está cancelado.**
  1. El detalle muestra quién lo canceló, cuándo y el motivo, si se cargó.
- **7B. El servicio tiene una reserva que cruza a Chile y la manager exporta la lista
  para la frontera.**
  1. Sigue en CU-09.05.

**Datos visibles.** En la web, la manager y Dirección ven los montos y los datos de
pasajeros y contactos. R13 rige en la tablet.

**Relaciones.**

- Este caso incluye CU-03.08 y CU-04.12 (7).
- CU-04.02 a CU-04.10 extienden este caso (6A). CU-04.10 también lo extiende (2B).
- CU-10.02 extiende este caso (2E).
- CU-09.01, CU-09.02 y CU-09.03 extienden este caso (2C).
- CU-09.04 extiende este caso (4A).
- CU-09.05 extiende este caso (7B).

## CU-04.02. Consultar la disponibilidad de vehículos y choferes

| Campo | Contenido |
|---|---|
| Código | CU-04.02 |
| Nombre | Consultar la disponibilidad de vehículos y choferes |
| Actor | Manager, Dirección |
| Nivel | Completo |
| Requisitos | RF4.3 |
| Restricciones | R5, R6 |

**Precondición.** El usuario ingresó a la aplicación web.

**Postcondición.** Nada cambia.

**Escenario principal.**

1. El usuario pide la disponibilidad de un día, entre una hora de inicio y una de fin.
2. El sistema muestra los vehículos libres en ese horario, con su categoría y su
   capacidad. Un vehículo está libre si está activo, no está marcado como no disponible
   (CU-02.06) y no tiene otro servicio que se superponga.
3. El sistema muestra los choferes libres en ese horario. Un chofer está libre si está
   activo y no tiene otro servicio que se superponga.

**Extensiones.**

- **1A. El usuario llega desde un servicio (CU-04.06).**
  1. El horario es el del servicio.
  2. El sistema muestra también la cantidad máxima de pasajeros a bordo del servicio,
     tramo por tramo según el orden de las paradas, para compararla con la capacidad de
     cada vehículo.
- **2A. Un vehículo o un chofer tiene un servicio en conflicto en ese horario.**
  1. Ocupa su vehículo y su chofer.
- **2B. Un servicio del horario está tercerizado o cancelado.**
  1. No ocupa vehículos ni choferes de la empresa.
- **2C. Ningún vehículo o ningún chofer está libre.**
  1. El sistema lo informa.
  2. La manager puede tercerizar el servicio (CU-04.07).
- **2D. Un servicio del horario tiene vehículo y no chofer, o al revés.**
  1. Ocupa solo lo que tiene asignado.
- **3A. La manager quiere repartir el trabajo en forma pareja.**
  1. Consulta las horas trabajadas y los servicios de cada chofer en el período
     (CU-08.01).

**Relaciones.**

- Este caso extiende CU-04.01 (6A).
- CU-04.06 incluye este caso.
- CU-04.07 y CU-08.01 extienden este caso (2C y 3A).

## CU-04.03. Armar un servicio

| Campo | Contenido |
|---|---|
| Código | CU-04.03 |
| Nombre | Armar un servicio |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF4.5, RF4.7, RF4.10 |
| Restricciones | R5, R6, R18 |

**Precondición.** La manager ingresó a la aplicación web.

**Postcondición.** El servicio queda registrado con una o varias reservas, sus paradas en
orden y su hora estimada de inicio y de fin, sin vehículo ni chofer. Su estado se deriva
del armado. Las reservas que cubre dejan de figurar como no cubiertas, o quedan cubiertas
en parte. El registro de cambios guarda quién lo armó y cuándo (RF10.3).

**Escenario principal.**

1. La manager elige un día en el calendario (CU-04.01) y pide armar un servicio.
2. El sistema muestra las reservas del día no cubiertas o cubiertas en parte, con su hora,
   origen, destino, cantidad de pasajeros, tipo de traslado y modalidad.
3. La manager elige una o varias reservas.
4. El sistema arma las paradas con el origen y el destino de cada reserva. Comparten
   parada de subida solo las reservas con el mismo origen y la misma hora. Las reservas
   con el mismo destino comparten parada de bajada. Una subida y una bajada en el mismo
   lugar van en paradas distintas.
5. La manager ordena las paradas (RF4.7) y carga la hora estimada de inicio y la de fin,
   en la hora de la operación (R5).
6. La manager guarda.
7. El sistema valida el servicio y lo registra.
8. El sistema muestra el servicio en el calendario, con la cantidad máxima de pasajeros a
   bordo, tramo por tramo según el orden de las paradas. Sus reservas salen de las no
   cubiertas.

**Extensiones.**

- **2A. No queda ninguna reserva sin cubrir en el día.**
  1. El sistema lo informa y no arma el servicio. Un servicio lleva al menos una reserva.
- **3A. La reserva es de ida y vuelta.**
  1. La manager elige la ida o la vuelta. Cada una se cubre con su propio servicio.
- **3B. La manager elige una reserva grupal junto con otras.**
  1. El sistema no guarda. Una reserva grupal no comparte servicio (RF4.10).
  2. Vuelve al paso 3.
- **3C. La reserva tiene más pasajeros de los que van en este servicio.**
  1. La manager reparte la reserva entre varios servicios (CU-04.05).
- **4A. Dos reservas suben en el mismo lugar a horas distintas.**
  1. El sistema arma una parada de subida por cada hora, en el mismo lugar.
- **4B. Una reserva baja en el lugar donde sube otra.**
  1. El sistema arma una parada de bajada y una de subida, en el mismo lugar.
  2. La manager las ordena en el paso 5.
- **5A. Una reserva baja antes de subir.**
  1. Pasa cuando la parada de destino de una reserva queda antes que la de origen.
  2. El sistema no guarda e indica la reserva.
  3. Vuelve al paso 5.
- **5B. La hora de fin no es posterior a la de inicio.**
  1. El sistema no guarda e indica el horario.
  2. Vuelve al paso 5.
- **5C. El orden de las paradas no sigue la hora de sus reservas.**
  1. El sistema guarda sin advertencia.
- **6A. La manager cubre el servicio en el momento.**
  1. Le asigna vehículo, chofer o los dos (CU-04.06), o lo terceriza (CU-04.07).
- **8A. El día ya está publicado.**
  1. El servicio nuevo queda pendiente de publicar (CU-04.10).
  2. Ningún chofer lo ve hasta que se publica.
- **8B. Una reserva del servicio tiene advertencias pendientes.**
  1. El servicio muestra la advertencia (RF3.8, RF3.18). La advertencia nunca impide
     guardar ni publicar.
- **8C. El servicio no tiene vehículo y chofer, ni está tercerizado.**
  1. El servicio queda guardado sin vehículo, sin chofer o sin ninguno.
  2. No se publica hasta tener los dos o estar tercerizado. Hasta entonces queda afuera
     de la publicación y figura en su resumen (CU-04.09 y CU-04.10).

**Datos en la tablet.** El servicio baja a la tablet con la publicación (CU-04.09 o
CU-04.10).

**Relaciones.**

- Este caso extiende CU-04.01 (6A) y CU-04.05 (3D).
- CU-04.05 extiende este caso (3C).
- CU-04.06 y CU-04.07 extienden este caso (6A).
- CU-04.10 extiende este caso (8A).

## CU-04.04. Modificar un servicio

| Campo | Contenido |
|---|---|
| Código | CU-04.04 |
| Nombre | Modificar un servicio |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF4.18, RF4.10, RF4.19 |
| Restricciones | R5, R6, R13, R18 |

**Precondición.** La manager ingresó a la aplicación web. El servicio existe y no está
cancelado.

**Postcondición.** El servicio queda con el horario, las reservas y las paradas nuevos.
Cumple la capacidad y la regla de la reserva grupal de RF4.10. Si el horario nuevo lo
superpone con otro servicio del mismo vehículo o chofer, usa el vehículo cuando no está
disponible o deja una reserva afuera de lo que cubre el servicio, queda en conflicto. Si
estaba en conflicto y el cambio lo resuelve, deja de estarlo. Si estaba publicado, el
cambio queda pendiente de publicar o revertir (CU-04.10) y el chofer sigue viendo la
versión anterior. El registro de cambios guarda quién cambió qué y cuándo (RF10.3).

**Escenario principal.**

1. La manager abre el servicio desde el calendario (CU-04.01) y pide modificarlo.
2. El sistema muestra el horario, las reservas con sus pasajeros, las paradas en orden, el
   vehículo y el chofer o el proveedor y, si está en conflicto, el motivo.
3. La manager cambia la hora estimada de inicio o de fin, suma o saca reservas, o cambia
   el orden de las paradas.
4. La manager guarda.
5. El sistema valida el servicio con las reglas de CU-04.03 y con RF4.10 en el horario
   nuevo, para el vehículo y el chofer que tenga asignados.
6. El sistema registra el cambio y muestra el servicio.

**Extensiones.**

- **2A. El servicio ya se inició.**
  1. El sistema lo muestra sin permitir cambios. El servicio ya se inició (`README.md`,
     "Servicios iniciados"). Sus hechos se registran con CU-04.13.
  2. Si el servicio sigue en otro vehículo, la manager cambia el vehículo y el chofer
     con CU-04.06 (2B).
- **3A. La manager suma una reserva.**
  1. La elige entre las no cubiertas o cubiertas en parte del día del servicio.
  2. El sistema suma su origen y su destino a las paradas, como en CU-04.03, paso 4.
- **3B. La manager saca una reserva.**
  1. La reserva queda no cubierta, o cubierta en parte si está repartida (RF4.2).
  2. Las paradas que quedan sin reservas salen del itinerario.
- **3C. La manager saca todas las reservas.**
  1. El sistema no guarda. Un servicio lleva al menos una reserva.
  2. Para deshacer el servicio, la manager lo cancela (CU-04.08).
- **3D. El servicio está en conflicto porque hay que volver a ordenar sus paradas.**
  1. Pasa cuando cambió el origen, el destino o la hora de una reserva y la reserva pasó a
     una parada propia nueva, o a una parada que ya existía y la deja bajando antes de
     subir (CU-03.02, 6E).
  2. El sistema muestra la parada y el motivo del conflicto.
  3. La manager ordena las paradas y sigue en el paso 4.
- **5A. El horario nuevo deja el servicio en conflicto.**
  1. Pasa cuando el horario nuevo superpone el servicio con otro del mismo vehículo o
     chofer, usa el vehículo cuando no está disponible (CU-02.06) o deja una reserva
     afuera de lo que cubre el servicio.
  2. El sistema guarda el cambio y marca el servicio en conflicto (RF4.19), con el
     motivo y el servicio, la indisponibilidad o la reserva con que choca. El otro
     servicio de la superposición no queda en conflicto.
  3. El servicio conserva su vehículo, su chofer y sus reservas, y se destaca en el
     despacho. No se puede publicar hasta que la manager lo resuelva.
  4. La superposición se resuelve cambiando el horario otra vez, el vehículo o el chofer
     (CU-04.06), o tercerizándolo (CU-04.07). El vehículo no disponible, cambiando el
     horario o el vehículo, o tercerizándolo. La reserva que quedó afuera, cambiando el
     horario o las paradas, o sacándola.
  5. Si el servicio estaba publicado, el chofer sigue viendo la versión anterior, con la
     marca de servicio en revisión por la oficina (RF5.26).
- **5B. El servicio supera la capacidad o junta una reserva grupal con otras.**
  1. Pasa cuando supera la capacidad del vehículo en algún tramo o junta una reserva
     grupal con otras (RF4.10).
  2. El sistema no guarda e indica la regla y la reserva o el tramo con que choca.
  3. Vuelve al paso 3.
- **5C. El servicio está tercerizado.**
  1. El sistema no controla capacidad, superposición ni disponibilidad de vehículos
     (CU-04.07). Sigue controlando que una reserva grupal no comparta servicio, y marca en
     conflicto el servicio que deja una reserva afuera de lo que cubre el servicio (5A).
- **5D. El servicio estaba en conflicto.**
  1. El sistema acepta el cambio si no suma otro incumplimiento. Si lo suma, sigue como
     en 5A o 5B.
- **6A. El servicio estaba en conflicto y el cambio lo resuelve (RF4.19).**
  1. La superposición y el vehículo no disponible se resuelven cambiando el horario. La
     reserva que quedó afuera de lo que cubre el servicio, por un cambio de horario (5A)
     o de la reserva (CU-03.02, 6A), se resuelve cambiando el horario o las paradas, o
     sacándola. Las paradas que hay que volver a ordenar porque cambió el origen, el
     destino o la hora de una reserva (CU-03.02, 6E) se resuelven cuando la manager guarda
     un orden en el que cada reserva sube antes de bajar (3D). La capacidad superada y la
     reserva grupal junto con otras, que llegan por un cambio de la reserva, se resuelven
     sacando reservas. El servicio sin reservas se resuelve sumándole una.
  2. El sistema saca la marca de conflicto.
  3. Si el servicio estaba publicado, el arreglo queda pendiente de publicar (CU-04.10).
     Hasta que se publica, el chofer sigue viendo la versión anterior, con la marca de
     servicio en revisión por la oficina (RF5.26).
- **6B. El servicio estaba en conflicto y el cambio no lo resuelve.**
  1. El servicio sigue en conflicto hasta que no le queda ningún motivo.
- **6C. El servicio estaba publicado.**
  1. El sistema muestra el cambio como pendiente de publicar.
  2. La manager elige seguir editando, publicarlo o revertirlo (CU-04.10).

**Datos en la tablet.** El cambio baja a la tablet con su publicación. Una reserva sumada
lleva sus pasajeros y su contacto al detalle que ve el chofer del servicio, y su monto
solo si cobra el chofer (R13).

**Relaciones.**

- Este caso extiende CU-02.06, CU-03.02 (6A, 6C y 6E), CU-03.04 (4C y 5A) y CU-03.06
  (7C), para resolver los servicios en conflicto. También extiende CU-04.01 (6A),
  CU-04.09 (2E) y CU-04.10 (3F).
- CU-04.06 extiende este caso (2A y 5A). CU-04.07 extiende este caso (5A).
- CU-04.08 extiende este caso (3C).
- CU-04.10 extiende este caso (6A y 6C).
- Este caso extiende CU-04.07 (5A).

## CU-04.05. Repartir una reserva entre servicios

| Campo | Contenido |
|---|---|
| Código | CU-04.05 |
| Nombre | Repartir una reserva entre servicios |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF4.6, RF4.10, RF4.19 |
| Restricciones | R6, R10, R13, R18 |

**Precondición.** La manager ingresó a la aplicación web. La reserva existe y no está
cancelada.

**Postcondición.** La reserva queda repartida entre varios servicios, con la cantidad de
pasajeros de cada uno, cuáles van en cada uno si se indicaron y, si cobra el chofer,
cuánto cobra en cada servicio, en la moneda de la reserva. Si quedan pasajeros sin ubicar,
la reserva figura como cubierta en parte (RF4.2). El registro de cambios guarda quién la
repartió y cuándo (RF10.3).

**Escenario principal.**

1. La manager abre la reserva desde el calendario o desde un servicio, y pide repartirla.
2. El sistema muestra la cantidad de pasajeros, quién cobra y el monto con su moneda, los
   servicios que ya la cubren con los pasajeros y el monto de cada uno, y los pasajeros
   sin ubicar.
3. La manager elige los servicios del reparto entre los del día.
4. La manager carga la cantidad de pasajeros que van en cada servicio y, si quiere,
   cuáles. En cada servicio que no cubría la reserva, el sistema suma su origen y su
   destino a las paradas, como en CU-04.03, paso 4, y la manager las ordena, como en el
   paso 5.
5. Si cobra el chofer, la manager carga cuánto cobra el chofer de cada servicio, en la
   moneda de la reserva (R10).
6. La manager guarda.
7. El sistema valida el reparto y cada servicio con las reglas de CU-04.03 y con RF4.10,
   y registra el reparto.
8. El sistema muestra la reserva con su reparto.

**Extensiones.**

- **3A. La reserva es grupal.**
  1. Cada servicio del reparto lleva solo esta reserva (RF4.10).
- **3B. La reserva es de ida y vuelta.**
  1. La ida y la vuelta se reparten por separado.
- **3C. Un servicio que cubre la reserva ya se inició.**
  1. El reparto no cambia ese servicio. El servicio ya se inició (`README.md`, "Servicios
     iniciados").
  2. La manager reparte entre los servicios que no se iniciaron.
- **3D. Ningún servicio del día sirve para el reparto.**
  1. La manager arma uno nuevo (CU-04.03).
  2. Sigue en el paso 3.
- **4A. La suma de los pasajeros del reparto es menor que la cantidad de la reserva.**
  1. El sistema guarda. La reserva figura como cubierta en parte, con los pasajeros sin
     ubicar (RF4.2).
- **4B. La manager deja un servicio con cero pasajeros.**
  1. La reserva sale de ese servicio. Las paradas que quedan sin reservas salen del
     itinerario.
  2. Si el servicio queda sin reservas, sigue como en CU-04.04, 3C.
- **4C. La manager indica qué pasajeros van en cada servicio (RF4.6).**
  1. Los elige de la lista de pasajeros de la reserva (CU-03.03).
  2. El reparto guarda cuáles van en cada servicio. Si no se indican, el reparto queda
     solo por cantidad.
  3. Si los pasajeros indicados en un servicio no coinciden con la cantidad de ese
     servicio, el sistema muestra una advertencia y deja guardar.
- **5A. La manager deja un servicio con monto cero.**
  1. El sistema lo acepta. El chofer de ese servicio no cobra esta reserva ni ve su monto
     (R13).
- **5B. Cobra la oficina o es sin cargo.**
  1. El reparto no lleva montos.
- **5C. Cobra el chofer y un servicio del reparto está tercerizado.**
  1. En la parte de ese servicio cobra la oficina o el proveedor, según eligió la manager
     al tercerizarlo (CU-04.07, 3B).
  2. En los demás servicios del reparto sigue cobrando el chofer.
- **7A. La suma de los pasajeros del reparto supera la cantidad de la reserva.**
  1. El sistema no guarda e indica la diferencia.
  2. Vuelve al paso 4.
- **7B. Cobra el chofer y la suma de los montos no coincide con el monto de la reserva.**
  1. El sistema no guarda e indica la diferencia.
  2. Vuelve al paso 5.
- **7C. Un servicio del reparto deja de cumplir RF4.10.**
  1. El sistema no guarda e indica la regla, como en CU-04.04, 5B.
  2. En un servicio tercerizado no controla la capacidad. Solo controla que una reserva
     grupal no comparta servicio (CU-04.04, 5C).
  3. Vuelve al paso 3.
- **7D. Un servicio del reparto estaba en conflicto.**
  1. El sistema acepta el reparto si no le suma a ese servicio otro incumplimiento. Si
     lo suma, sigue como en 7C.
- **8A. Un servicio del reparto estaba en conflicto y el reparto lo resuelve (RF4.19).**
  1. Con este caso se resuelven la capacidad superada, la cantidad de la reserva por
     debajo de lo repartido y el monto que hay que volver a repartir (CU-03.02, 6A, 6B y
     6D).
  2. El sistema saca la marca de conflicto.
  3. Si el servicio estaba publicado, el arreglo queda pendiente de publicar (CU-04.10).
     Hasta que se publica, el chofer sigue viendo la versión anterior, con la marca de
     servicio en revisión por la oficina (RF5.26).
- **8B. Un servicio del reparto estaba publicado.**
  1. El sistema muestra el cambio como pendiente de publicar.
  2. La manager elige seguir editando, publicarlo o revertirlo (CU-04.10).
  3. El reparto es un cambio de la reserva. Los servicios que toca se publican o se
     revierten juntos (CU-04.10, 3E).

**Datos en la tablet.** El reparto baja a la tablet con la publicación. Cada chofer del
reparto ve la reserva en el detalle de su servicio, con la cantidad de pasajeros que
lleva y la lista completa de pasajeros de la reserva, con el nombre y el teléfono. Ve el
documento solo si la reserva cruza a Chile, por su origen o su destino. Si el reparto
indica cuáles van en su servicio, los ve resaltados. Si cobra el chofer, cada uno ve solo
lo que cobra en su servicio, con la moneda de la reserva. De los servicios ajenos del
reparto ve solo el resumen, sin montos ni datos de pasajeros y contactos. La tablet borra
los datos de pasajeros y contactos de los días terminados (R13).

**Relaciones.**

- Este caso extiende CU-03.02 (6A, 6B y 6D), CU-03.06 (7C), CU-04.01 (6A), CU-04.03
  (3C), CU-04.09 (2E) y CU-04.10 (3F).
- CU-04.03 extiende este caso (3D).
- CU-04.10 extiende este caso (8A y 8B).
- Este caso extiende CU-04.07 (5A).

## CU-04.06. Asignar vehículo y chofer a un servicio

| Campo | Contenido |
|---|---|
| Código | CU-04.06 |
| Nombre | Asignar vehículo y chofer a un servicio |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF4.8, RF4.10, RF4.19, RF4.20 |
| Restricciones | R5, R6, R9, R13, R18 |

**Precondición.** La manager ingresó a la aplicación web. El servicio existe y no está
cancelado.

**Postcondición.** El servicio queda con el vehículo, el chofer o los dos que eligió la
manager. La asignación no le suma ningún incumplimiento de RF4.10. Si estaba en conflicto
y la asignación lo resuelve, deja de estarlo. Si no, sigue en conflicto. Si estaba
tercerizado, deja de estarlo. En las reservas que cobraba el proveedor, la manager volvió
a elegir quién cobra, y en las demás rige lo que dice cada reserva. Su estado se deriva de
la asignación. Si le falta el vehículo o el chofer, no se publica hasta tener los dos. Si
estaba publicado, el cambio queda pendiente de publicar o revertir (CU-04.10), salvo el
cambio de vehículo en curso, que se publica en el momento (2B). El registro de cambios
guarda quién asignó qué y cuándo (RF10.3).

**Escenario principal.**

1. La manager abre el servicio desde el calendario (CU-04.01) y pide asignarlo.
2. El sistema muestra los vehículos y los choferes libres en el horario del servicio
   (CU-04.02), con la capacidad de cada vehículo y la cantidad máxima de pasajeros a bordo
   del servicio, tramo por tramo según el orden de las paradas.
3. La manager elige un vehículo y un chofer.
4. La manager guarda.
5. El sistema valida RF4.10. El vehículo tiene capacidad para los pasajeros a bordo en
   cada tramo, está disponible en el horario, y ni el vehículo ni el chofer tienen otro
   servicio que se superponga.
6. El sistema registra la asignación y muestra el servicio.

**Extensiones.**

- **2A. El servicio ya se inició y sigue en el mismo vehículo.**
  1. El sistema no permite cambiar la asignación. El servicio ya se inició (`README.md`,
     "Servicios iniciados").
  2. Si otro chofer sigue con el servicio en el mismo vehículo, toma turno en la tablet
     donde el chofer del servicio tiene el turno abierto (CU-01.14). Es un cambio de
     chofer en curso. La asignación no cambia, y el chofer nuevo es el chofer del
     servicio y registra los hechos que faltan (CU-05.03, 1C). Hasta entonces, la manager
     los registra (CU-04.13).
- **2B. El servicio ya se inició y sigue en otro vehículo.**
  1. Es el cambio de vehículo en curso (RF4.20). La manager elige el vehículo y el chofer
     que siguen con el servicio, que pueden ser el mismo chofer o otro.
  2. La manager carga la hora del cambio, en la hora de la operación (R5). El valor
     inicial es la del registro. Si es posterior al momento del registro, anterior al
     primer hecho del servicio o anterior a un cambio de chofer o de vehículo en curso
     anterior del mismo servicio, el sistema no guarda e indica la hora. Si es anterior a
     hechos del tramo anterior, el sistema muestra una advertencia y deja guardar.
  3. El sistema valida RF4.10 para lo que falta del servicio, desde la hora del cambio
     hasta su hora estimada de fin. El vehículo nuevo tiene capacidad para los pasajeros
     a bordo en los tramos que faltan, está disponible, y ni el vehículo ni el chofer
     nuevos tienen otro servicio que se superponga. Si no cumple, sigue como en 5A.
  4. El sistema registra el cambio. Los hechos registrados quedan como están (R9). La
     asignación guarda la hora del cambio como la hora desde la que rige cada vehículo y
     cada chofer.
  5. El sistema publica el cambio en el momento, en una versión nueva, sin que quede
     pendiente de publicar. Los otros cambios pendientes del servicio siguen afuera
     (CU-04.10, 4E).
  6. La versión baja a la tablet del vehículo nuevo con la sincronización. El chofer
     toma turno en esa tablet (CU-01.14) y registra los hechos que faltan (CU-05.03, 1E).
  7. El tramo del vehículo anterior termina a la hora del cambio, sin regreso. El del
     vehículo nuevo empieza a esa hora e incluye su viaje hasta donde sigue el servicio.
     Las posiciones de cada tramo salen de la tablet del vehículo del tramo (CU-06.03).
  8. Los kilómetros de cada tramo suman al vehículo y al chofer del tramo. Las horas de
     uso suman al vehículo del tramo. Los del servicio suman todos sus tramos (CU-06.03).
- **3A. El servicio ya tenía vehículo y chofer.**
  1. La manager cambia uno o los dos (RF4.8).
  2. El vehículo y el chofer anteriores quedan libres en ese horario.
- **3B. El servicio estaba tercerizado.**
  1. La asignación reemplaza al proveedor.
  2. Lo que cobra el proveedor es un dato del servicio y deja de valer (CU-04.07, 3B).
  3. En cada reserva que cobra el proveedor, la manager vuelve a elegir quién cobra: el
     chofer o la oficina, con las reglas del monto de CU-03.02. En una reserva repartida,
     la elección vale solo para la parte de este servicio.
  4. En las demás reservas rige lo que dice cada una sobre quién cobra y el monto. El
     sistema advierte para que la manager lo revise.
- **3C. La manager elige solo el vehículo o solo el chofer.**
  1. El sistema valida RF4.10 con lo que se asigna y guarda.
  2. El servicio no se publica hasta tener los dos. Hasta entonces queda afuera de la
     publicación y figura en su resumen (CU-04.09 y CU-04.10).
- **5A. La asignación no cumple RF4.10.**
  1. El sistema no guarda e indica la regla y el servicio o la indisponibilidad con la
     que choca.
  2. Vuelve al paso 3.
- **5B. El servicio estaba en conflicto.**
  1. El sistema acepta la asignación si no suma otro incumplimiento. Si lo suma, sigue
     como en 5A.
- **6A. El servicio estaba en conflicto y la asignación lo resuelve (RF4.19).**
  1. Con este caso se resuelven el vehículo no disponible (CU-02.06 o CU-04.04, 5A), la
     capacidad superada (CU-03.02, 6A), la superposición que dejó un cambio de horario
     (CU-04.04, 5A), cambiando el vehículo o el chofer.
  2. El sistema saca la marca de conflicto.
  3. Si el servicio estaba publicado, el arreglo queda pendiente de publicar (CU-04.10).
     Hasta que se publica, el chofer sigue viendo la versión anterior, con la marca de
     servicio en revisión por la oficina (RF5.26).
- **6B. El servicio estaba publicado.**
  1. El sistema muestra el cambio como pendiente de publicar.
  2. La manager elige seguir editando, publicarlo o revertirlo (CU-04.10).

**Datos en la tablet.** La asignación baja a la tablet con la publicación. El chofer del
servicio ve el detalle del servicio en cualquier tablet y, solo si cobra el chofer, el
monto de cada reserva o su parte del reparto, con su moneda. Si cambió el chofer, el
anterior ve el servicio como ajeno, en resumen, sin montos ni datos de pasajeros y
contactos (R13). Los dos reciben la notificación de la versión (RF5.4) y confirman que la
vieron (CU-05.02).

En el cambio de vehículo en curso (2B), el chofer que sigue ve el servicio en la tablet
del vehículo nuevo, con los hechos ya registrados. Si cambió el chofer, el anterior lo ve
como ajeno. En el cambio de chofer en curso (2A), el chofer anterior lo ve como ajeno
desde que el chofer nuevo toma turno (CU-05.01, 3D).

**Relaciones.**

- Este caso incluye CU-04.02 (2).
- Este caso extiende CU-02.06, CU-03.02 (6A), CU-03.06 (7C), CU-04.01 (6A), CU-04.03
  (6A), CU-04.04 (2A y 5A), CU-04.07 (6B), CU-04.09 (2D y 2E) y CU-04.10 (3F, 4D y 4E).
- CU-04.10 extiende este caso (6A y 6B).

## CU-04.07. Tercerizar un servicio

| Campo | Contenido |
|---|---|
| Código | CU-04.07 |
| Nombre | Tercerizar un servicio |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF4.9, RF4.19 |
| Restricciones | R6, R10, R13, R14, R18 |

**Precondición.** La manager ingresó a la aplicación web. El servicio existe y no está
cancelado.

**Postcondición.** El servicio queda a cargo del proveedor, sin vehículo ni chofer de la
empresa. Si los tenía, quedan libres en ese horario. En cada reserva que cobraba el
chofer, cobra la oficina o el proveedor, según eligió la manager. En una reserva
repartida, eso vale solo para la parte de este servicio. En las que cobra el proveedor, el
servicio queda con lo que cobra el proveedor, en la moneda de la reserva. Su estado se
deriva de la tercerización. Si estaba publicado, el cambio queda pendiente de publicar o
revertir (CU-04.10). El registro de cambios guarda quién lo tercerizó y cuándo (RF10.3).

**Escenario principal.**

1. La manager abre el servicio desde el calendario (CU-04.01) y pide tercerizarlo.
2. El sistema muestra los proveedores activos.
3. La manager elige el proveedor.
4. La manager guarda.
5. El sistema registra la tercerización y libera el vehículo y el chofer que tenía.
6. El sistema muestra el servicio con su proveedor.

**Extensiones.**

- **2A. El proveedor no está en el catálogo.**
  1. La manager lo da de alta sin salir del servicio (CU-02.03).
  2. Sigue en el paso 3.
- **2B. El servicio ya se inició.**
  1. El sistema no lo terceriza. El servicio ya se inició (`README.md`, "Servicios
     iniciados").
- **3A. El servicio ya estaba tercerizado.**
  1. La manager cambia el proveedor o lo conserva.
  2. En las reservas que cobra el proveedor, vuelve a fijar lo que cobra (3B, paso 5).
- **3B. El servicio tiene reservas que cobra el chofer.**
  1. El sistema advierte a la manager.
  2. Por cada reserva, la manager elige quién cobra: la oficina o el proveedor.
  3. Si la reserva está repartida, la elección vale solo para la parte de este servicio.
     En los demás servicios del reparto sigue cobrando el chofer (CU-04.05, 5C).
  4. Si cobra la oficina, el cobro lo registra la oficina (CU-07.02).
  5. Si cobra el proveedor, la manager fija lo que cobra el proveedor en este servicio,
     en la moneda de la reserva (R10). Puede ser distinto del monto de la reserva.
  6. Lo que cobra el proveedor es un dato del servicio. La reserva conserva su monto, que
     es obligatorio cuando cobra el proveedor (CU-03.02, 6D). Su estado de cobro se
     compara con el monto de la reserva, y lo que el cobro del proveedor no cubre queda
     pendiente (CU-07.01).
  7. El cobro del proveedor lo registra la oficina (CU-07.02), atribuido al proveedor y
     vinculado al servicio. Solo se atribuye un cobro a un proveedor con lo que cobra
     fijado.
- **5A. El servicio estaba en conflicto (RF4.19).**
  1. La tercerización resuelve la capacidad superada, la superposición que dejó un cambio
     de horario (CU-04.04, 5A) y el vehículo no disponible, que dejan de aplicar.
  2. Si el servicio ya estaba tercerizado y cambió el monto, la moneda o quién cobra una
     de sus reservas (CU-03.02, 6D), el conflicto se resuelve cuando la manager vuelve a
     fijar lo que cobra el proveedor (3A y 3B).
  3. El sistema saca la marca de conflicto si no queda otro motivo.
  4. La reserva grupal junto con otras, la reserva fuera de lo que cubre el servicio y el
     servicio sin reservas siguen en conflicto. Se resuelven con CU-04.04 o CU-04.08. El
     monto por volver a repartir sigue en conflicto y se resuelve con CU-04.05.
  5. Si el servicio estaba publicado y se resolvió, el arreglo queda pendiente de publicar
     (CU-04.10). Hasta que se publica, el chofer sigue viendo la versión anterior, con la
     marca de servicio en revisión por la oficina (RF5.26).
- **5B. El servicio estaba publicado.**
  1. El sistema muestra el cambio como pendiente de publicar.
  2. La manager elige seguir editando, publicarlo o revertirlo (CU-04.10).
- **6A. La manager le pasa el servicio al proveedor.**
  1. Exporta los datos del servicio sin el valor de las reservas (CU-09.04). El sistema no
     le envía nada al proveedor, que no tiene usuario (R14).
- **6B. La manager vuelve a cubrir el servicio con la flota propia.**
  1. Le asigna vehículo y chofer (CU-04.06).
  2. Lo que cobra el proveedor, que es un dato del servicio, deja de valer. En las
     reservas que cobra el proveedor, la manager vuelve a elegir quién cobra. En las
     demás rige lo que dice cada reserva y el sistema advierte para que la manager lo
     revise (CU-04.06, 3B).
- **6C. El servicio tercerizado avanza.**
  1. Sus hechos los registra la manager, con lo que informa el proveedor (CU-04.13).
  2. Los cobros que hace el proveedor los registra la oficina (CU-07.02), atribuidos al
     proveedor y vinculados al servicio. Figuran entre los hechos del servicio
     (CU-04.12).

**Datos en la tablet.** El servicio tercerizado baja a la tablet con la publicación, como
servicio ajeno de todos los choferes, sin montos ni datos de pasajeros y contactos (R13).
En el resumen figura como tercerizado, con el proveedor en lugar del vehículo y el chofer.
Ningún chofer de la empresa ve su detalle. Si el servicio estaba publicado con chofer,
ese chofer recibe la notificación de la versión (RF5.4) y confirma que la vio (CU-05.02).

**Relaciones.**

- CU-02.03 extiende este caso (2A).
- CU-07.02 extiende este caso (3B y 6C).
- CU-09.04 extiende este caso (6A).
- CU-04.06 extiende este caso (6B).
- CU-04.13 extiende este caso (6C).
- Este caso extiende CU-02.06, CU-03.02 (6A y 6D), CU-03.06 (7C), CU-04.01 (6A),
  CU-04.02 (2C), CU-04.03 (6A), CU-04.04 (5A), CU-04.09 (2D y 2E) y CU-04.10 (3F y
  4D).
- CU-04.10 extiende este caso (5A y 5B).
- CU-04.04, CU-04.05 y CU-04.08 extienden este caso (5A).

## CU-04.08. Cancelar un servicio

| Campo | Contenido |
|---|---|
| Código | CU-04.08 |
| Nombre | Cancelar un servicio |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF4.14, RF4.19 |
| Restricciones | R6, R9, R18 |

**Precondición.** La manager ingresó a la aplicación web. El servicio existe y no está
cancelado.

**Postcondición.** El servicio queda cancelado o, si estaba publicado, sigue publicado con
la cancelación pendiente (5A) de publicar o revertir (CU-04.10), y queda cancelado al
publicarla. La cancelación guarda quién la hizo, cuándo y el motivo, si se cargó, y no se
borra. Sus reservas salen del servicio, siguen vigentes y figuran como no cubiertas o
cubiertas en parte (RF4.2). El vehículo y el chofer quedan libres en ese horario. Si el
servicio estaba en conflicto, deja de estarlo. El registro de cambios guarda la
cancelación (RF10.3).

**Escenario principal.**

1. La manager abre el servicio desde el calendario (CU-04.01) y pide cancelarlo.
2. El sistema muestra las reservas que cubre y advierte que quedan sin cubrir.
3. La manager carga el motivo, que es optativo, y confirma.
4. El sistema registra la cancelación, saca las reservas del servicio y libera el
   vehículo y el chofer.
5. El sistema muestra el servicio cancelado, o con la cancelación pendiente (5A), y sus
   reservas entre las no cubiertas del día.

**Extensiones.**

- **2A. El servicio ya se inició.**
  1. El sistema no cancela. El servicio ya se inició (`README.md`, "Servicios
     iniciados").
- **2B. El servicio está en conflicto por quedar sin reservas.**
  1. El sistema muestra que no cubre ninguna reserva.
  2. Sigue en el paso 3.
- **3A. La manager desiste.**
  1. El servicio no cambia.
- **4A. También hay que cancelar las reservas.**
  1. La manager cancela cada una con CU-03.04. Cancelar el servicio no cancela reservas.
- **4B. El servicio está tercerizado.**
  1. El aviso al proveedor va por fuera del sistema (R14).
- **5A. El servicio estaba publicado.**
  1. El servicio sigue publicado, con la cancelación pendiente de publicar.
  2. La manager elige seguir editando, publicarla o revertirla (CU-04.10).
  3. Al publicarla, el servicio queda cancelado. La versión nueva lleva la cancelación y
     el chofer recibe la notificación (RF5.4). Si el servicio tenía la marca de revisión,
     se va (RF5.26).
  4. Si la revierte, el servicio sigue publicado, con sus reservas, su vehículo y su
     chofer.
  5. Mientras la cancelación está pendiente, el servicio no admite otros cambios. La
     manager solo la publica o la revierte.
  6. Si el servicio se inicia antes de publicarla, la cancelación se revierte sola. Si no
     se puede revertir, el servicio queda en conflicto y la manager recibe un aviso
     (CU-04.10, 4E).
  7. Si el servicio se inició sin que el servidor lo supiera y la cancelación ya se
     publicó, el servicio sigue cancelado (CU-04.10, 4E).

**Datos en la tablet.** La cancelación baja a la tablet con la publicación. Hasta
entonces, el chofer sigue viendo la versión anterior.

**Relaciones.**

- Este caso extiende CU-02.06, CU-03.02 (6C), CU-03.04 (4C y 5A), CU-03.06 (7C),
  CU-04.01 (6A), CU-04.04 (3C) y CU-04.10 (3D).
- CU-03.04 extiende este caso (4A).
- CU-04.10 extiende este caso (5A).
- Este caso extiende CU-04.07 (5A).

## CU-04.09. Publicar el día

| Campo | Contenido |
|---|---|
| Código | CU-04.09 |
| Nombre | Publicar el día |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF4.11, RF4.19 |
| Restricciones | R1, R4, R6, R12, R13, R18 |

**Precondición.** La manager ingresó a la aplicación web.

**Postcondición.** Queda la primera versión numerada de la hoja de ruta del día, con quién
la publicó y cuándo. Lleva los servicios del día que no están en conflicto y tienen
vehículo y chofer o están tercerizados, y su estado se deriva de la publicación. Los
servicios en conflicto quedan afuera hasta que la manager los resuelve y publica el
arreglo (CU-04.10). Los servicios sin vehículo o sin chofer quedan afuera hasta que la
manager los completa y los publica (CU-04.10). Desde ahora, cada cambio del día se publica
por separado (CU-04.10). El registro de cambios guarda la publicación (RF10.3).

**Escenario principal.**

1. La manager elige el día en el calendario (CU-04.01) y pide publicarlo.
2. El sistema muestra un resumen de la publicación con:
   - Los servicios que se publican, con su vehículo y su chofer o su proveedor.
   - Los servicios en conflicto que quedan afuera, con el motivo de cada uno.
   - Los servicios sin vehículo, sin chofer o sin ninguno que quedan afuera.
   - Las advertencias pendientes del día: reservas que cruzan a Chile sin la lista de
     pasajeros completa (RF3.8), reservas que cobra la oficina sin monto (RF3.18) y
     listas con más pasajeros que la reserva.
3. La manager confirma.
4. El sistema genera la primera versión numerada de la hoja de ruta del día.
5. El sistema muestra el día publicado, con el número de versión y la recepción en cada
   tablet (CU-04.11).

**Extensiones.**

- **1A. El día ya está publicado.**
  1. El sistema lo informa y muestra los cambios pendientes de publicar (CU-04.10).
- **1B. El día no tiene servicios.**
  1. El sistema lo informa y no publica. El día no tiene publicación y el calendario lo
     muestra vacío.
- **2A. No hay advertencias pendientes.**
  1. El resumen lo indica.
- **2B. Hay advertencias pendientes.**
  1. El resumen las muestra. Las advertencias nunca impiden publicar.
- **2C. Hay servicios en conflicto.**
  1. Cada uno bloquea solo su propia publicación. El resto del día se publica.
  2. Cuando la manager resuelve un servicio, su arreglo queda pendiente de publicar
     (CU-04.10).
- **2D. Hay servicios sin vehículo, sin chofer o sin ninguno.**
  1. Cada uno queda afuera de la publicación. El resto del día se publica.
  2. Cuando la manager le asigna los dos (CU-04.06) o lo terceriza (CU-04.07), el
     servicio queda pendiente de publicar (CU-04.10).
- **2E. Ningún servicio del día se puede publicar.**
  1. Pasa cuando todos están en conflicto o les falta el vehículo o el chofer.
  2. El sistema no publica. Lo informa y lista los servicios bloqueados, con el motivo de
     cada uno.
  3. El día sigue sin publicar. Se publica con este caso cuando al menos un servicio
     queda listo. Un servicio queda listo cuando la manager resuelve su conflicto
     (CU-04.04 a CU-04.07), o le asigna vehículo y chofer o lo terceriza (CU-04.06 o
     CU-04.07).
- **3A. La manager resuelve una advertencia antes de publicar.**
  1. Carga la lista de pasajeros (CU-03.03) o el monto de la reserva (CU-03.02).
  2. Vuelve al paso 2.
- **3B. La manager desiste.**
  1. Nada cambia. El día sigue sin publicar.
- **4A. Una tablet no tiene señal.**
  1. La tablet sigue con lo que tenía y baja la versión cuando vuelve la señal
     (CU-05.13).
  2. La manager ve qué tablet no la recibió (CU-04.11).
- **4B. El día es posterior al siguiente.**
  1. La versión queda en el servidor y baja a las tablets cuando el día pasa a ser el
     siguiente (RF5.22).
- **5A. La manager necesita la hoja de ruta fuera del sistema.**
  1. Exporta la hoja de ruta con su número de versión (CU-09.01), la agenda del día
     (CU-09.02) o la de un chofer (CU-09.03) (R12).

**Datos en la tablet.** La versión baja con la sincronización a todas las tablets, con el
detalle de todos los servicios del día (RF5.22). Cada chofer ve, en cualquier tablet, el
detalle de sus servicios propios, con el nombre y el teléfono de los pasajeros y el
documento solo en las reservas que cruzan a Chile. Ve el monto de una reserva solo cuando
la cobra él y, en una reserva repartida, solo lo que cobra en su servicio. De los
servicios ajenos ve un resumen con horario, lugares, vehículo, chofer, cantidad de
pasajeros y modalidad, sin montos ni datos de pasajeros y contactos (R13). Un servicio
tercerizado figura en ese resumen como tercerizado, con el proveedor en lugar del vehículo
y el chofer. Cada chofer con servicios en la versión recibe la notificación (RF5.4) y
confirma que la vio (CU-05.02).

La tablet borra los datos de pasajeros y contactos de los días terminados (CU-05.14).

**Relaciones.**

- Este caso extiende CU-04.01 (6A).
- CU-04.10 extiende este caso (1A, 2C y 2D).
- CU-04.06 y CU-04.07 extienden este caso (2D y 2E). CU-04.04 y CU-04.05 lo extienden
  (2E).
- CU-03.02 y CU-03.03 extienden este caso (3A).
- CU-04.11 extiende este caso (5).
- CU-09.01, CU-09.02 y CU-09.03 extienden este caso (5A).

## CU-04.10. Publicar o revertir los cambios

| Campo | Contenido |
|---|---|
| Código | CU-04.10 |
| Nombre | Publicar o revertir los cambios |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF4.12, RF4.19, RF4.21, RF5.26 |
| Restricciones | R1, R6, R13, R18 |

**Precondición.** La manager ingresó a la aplicación web. El día está publicado.

**Postcondición.** Al publicar, queda una versión nueva numerada de la hoja de ruta del
día, con quién la publicó y cuándo. Actualiza solo los servicios elegidos que se pueden
publicar, cada uno con todos sus cambios, y sus choferes reciben la notificación al
sincronizar. Los cambios de los servicios que quedan afuera siguen pendientes. Al
revertir, cada servicio elegido vuelve a su última versión publicada, sin versión nueva, y
su estado se deriva de la reversión. La cancelación de una reserva no se revierte y queda
pendiente de publicar. Los servicios que toca un mismo cambio de una reserva se publican
o se revierten juntos. El registro de cambios guarda la publicación o la reversión
(RF10.3).

**Escenario principal.**

1. La manager pide ver los cambios pendientes de publicar de un día.
2. El sistema muestra los servicios con cambios pendientes. De cada uno muestra sus
   cambios, con quién los hizo y cuándo, lo publicado y lo nuevo. Destaca los servicios
   en conflicto y los que no tienen vehículo y chofer ni están tercerizados. Agrupa los
   servicios que toca un mismo cambio de una reserva.
3. La manager elige los servicios y pide publicarlos. Cada servicio se publica con todos
   sus cambios juntos.
4. El sistema muestra un resumen de la publicación con:
   - Los servicios que se actualizan y los choferes que reciben la notificación.
   - Los servicios en conflicto que quedan afuera, con el motivo de cada uno.
   - Los servicios sin vehículo, sin chofer o sin ninguno que quedan afuera.
   - Las advertencias pendientes de las reservas de los servicios que se actualizan.
5. La manager confirma.
6. El sistema genera una versión nueva numerada que actualiza solo los servicios elegidos
   que se pueden publicar.
7. El sistema muestra la versión nueva y la recepción en cada tablet (CU-04.11).

**Extensiones.**

- **1A. La manager llega desde el caso que hizo el cambio.**
  1. El sistema muestra el servicio de ese cambio. Vienen de CU-03.02, CU-03.03,
     CU-03.04, CU-03.06 y CU-04.03 a CU-04.08.
- **2A. No hay cambios pendientes.**
  1. El sistema lo informa.
- **3A. La manager elige revertir un servicio.**
  1. El sistema muestra cómo vuelve el servicio a su última versión publicada, con todos
     sus cambios deshechos juntos.
  2. La manager confirma.
  3. El sistema deshace los cambios y registra la reversión, con quién y cuándo.
  4. No genera versión ni notifica.
- **3B. La manager sigue editando.**
  1. Vuelve al caso que hizo el cambio. El cambio sigue pendiente.
- **3C. El servicio revertido estaba en conflicto.**
  1. Si al volver a su versión publicada no le queda ningún motivo de RF4.19, el
     conflicto se va. La marca de servicio en revisión por la oficina se va de la tablet
     con la sincronización.
  2. Si sigue en conflicto por otro motivo, queda en conflicto y con la marca.
- **3D. El servicio nunca se publicó.**
  1. Pasa con un servicio armado después de publicar el día.
  2. No tiene nada que revertir y el sistema no ofrece revertirlo. Se publica cuando está
     listo, o la manager lo cancela (CU-04.08).
- **3E. Un mismo cambio de una reserva toca varios servicios.**
  1. Pasa con el cambio de una reserva repartida. El reparto (CU-04.05) también es un
     cambio de la reserva y agrupa los servicios que toca.
  2. El sistema suma a la elección los otros servicios que toca ese cambio. Se publican
     o se revierten juntos.
  3. Si uno de ellos no se puede publicar (4A o 4D), ninguno se publica. Quedan
     pendientes hasta que se resuelve, o se revierten juntos.
- **3F. Revertir rompe RF4.10 o deja una reserva cubierta dos veces.**
  1. Pasa cuando después del cambio el vehículo o el chofer tomó otro servicio en ese
     horario, o cuando la reserva pasó a otro servicio que no se revierte con este.
  2. El sistema no revierte e indica la regla y el servicio o la reserva con el que
     choca.
  3. La manager resuelve con CU-04.04, CU-04.05, CU-04.06 o CU-04.07, o publica.
- **3G. Entre los cambios está la cancelación de una reserva (CU-03.04).**
  1. La cancelación no se revierte, solo se publica. Si fue un error, la manager carga la
     reserva de nuevo (CU-03.01) o la copia (CU-03.07).
  2. Si el servicio tiene otros cambios, la reversión deshace esos y la reserva cancelada
     sigue afuera del servicio. Si el servicio queda sin reservas, sigue en conflicto
     (3C).
- **4A. Un servicio elegido está en conflicto.**
  1. Bloquea su propia publicación y la de los servicios que comparten con él el cambio
     de una reserva (3E). Quedan afuera y figuran en el resumen.
  2. Si estaba publicado, su chofer sigue viendo la última versión publicada, con la
     marca de servicio en revisión por la oficina (RF5.26), hasta que se publica el
     arreglo.
- **4B. Ningún servicio elegido se puede publicar.**
  1. El sistema informa que no hay nada para publicar y no genera versión.
- **4C. Hay advertencias pendientes.**
  1. El resumen las muestra. Las advertencias nunca impiden publicar.
- **4D. Un servicio elegido no tiene vehículo y chofer, ni está tercerizado.**
  1. Queda afuera y figura en el resumen, hasta que la manager le asigna los dos
     (CU-04.06) o lo terceriza (CU-04.07).
- **4E. Un servicio elegido se inició con cambios pendientes.**
  1. Sus cambios ya no se publican. Queda afuera y figura en el resumen.
  2. La manager puede revertirlo (3A).
  3. Si el servicio sigue en otro vehículo, la manager cambia el vehículo y el chofer con
     CU-04.06 (2B). Ese cambio se publica en el momento, sin pasar por este caso.
  4. Si el cambio pendiente era su cancelación, el servicio no se cancela. El sistema
     revierte la cancelación solo y registra la reversión (CU-04.08, 5A).
  5. Si la reversión rompe RF4.10 o deja una reserva cubierta dos veces (3F), el sistema
     no la revierte. El servicio queda en conflicto (RF4.19) y la manager recibe un aviso
     (RF4.21). La reversión no se reintenta sola. La manager libera el vehículo, el chofer
     o la reserva en el otro servicio con el que choca (CU-04.04 a CU-04.07) y vuelve a
     revertir con 3A.
  6. Si el hecho que inició el servicio llega después de publicada su cancelación, el
     servicio sigue cancelado. El servidor guarda el hecho y la manager lo ve en los
     hechos del servicio (CU-04.12), sin que cambie el estado (CU-05.13, 3B).
- **5A. La manager desiste.**
  1. Los cambios siguen pendientes.
- **6A. El cambio es un servicio armado después de publicar el día.**
  1. La versión nueva lo suma a la hoja de ruta.
- **6B. El cambio es la cancelación de un servicio.**
  1. La versión nueva lleva la cancelación. El servicio, que seguía publicado con la
     cancelación pendiente, queda cancelado (CU-04.08, 5A).
- **6C. Se publica el arreglo de un servicio que tenía la marca de revisión.**
  1. La versión nueva lleva el servicio resuelto y la marca se va (RF5.26).
- **7A. Una tablet no tiene señal.**
  1. El chofer sigue viendo la versión anterior hasta que la tablet sincroniza
     (CU-05.13).
  2. La manager ve qué tablet no la recibió (CU-04.11) y, si es urgente, se comunica por
     teléfono (R18).

**Datos en la tablet.**

- **Versión nueva.** Baja con la sincronización. El chofer de cada servicio actualizado
  recibe la notificación con los cambios destacados (RF5.4) y confirma que los vio
  (CU-05.02). El chofer que deja un servicio también la recibe y la confirma. Lo que ve
  cada chofer sigue las reglas de CU-04.09 (R13).
- **Marca de revisión.** Cuando un servicio publicado entra en conflicto, la marca de
  servicio en revisión por la oficina baja con la sincronización, sin publicación y sin
  cambiar el contenido del servicio. El chofer ve que está en revisión, sin el detalle del
  conflicto, con la última versión publicada (RF5.26). La marca se va cuando se publica
  el arreglo o cuando la reversión saca el conflicto (3C).

**Relaciones.**

- Este caso extiende CU-03.02 (7A), CU-03.03 (5D), CU-03.04 (5B) y CU-03.06 (8A).
- Este caso extiende CU-04.03 (8A), CU-04.04 (6A y 6C), CU-04.05 (8A y 8B), CU-04.06 (6A
  y 6B), CU-04.07 (5A y 5B), CU-04.08 (5A) y CU-04.09 (1A, 2C y 2D).
- Este caso extiende CU-04.01 (2B y 6A).
- CU-04.08 extiende este caso (3D).
- CU-04.04, CU-04.05, CU-04.06 y CU-04.07 extienden este caso (3F).
- CU-03.01 y CU-03.07 extienden este caso (3G).
- CU-04.06 y CU-04.07 extienden este caso (4D).
- CU-04.06 extiende este caso (4E).
- CU-04.11 extiende este caso (7).
- Este caso incluye CU-10.01 (4E).

## CU-04.11. Consultar la recepción de cada versión

| Campo | Contenido |
|---|---|
| Código | CU-04.11 |
| Nombre | Consultar la recepción de cada versión |
| Actor | Manager, Dirección |
| Nivel | Completo |
| Requisitos | RF4.13 |
| Restricciones | R1, R5, R18 |

**Precondición.** El usuario ingresó a la aplicación web. El día está publicado.

**Postcondición.** Nada cambia.

**Escenario principal.**

1. El usuario elige un día publicado y pide ver la recepción.
2. El sistema muestra el número de la última versión del día y, por cada tablet activa,
   el vehículo asociado, la última versión del día que recibió, cuándo la recibió y
   cuándo fue su última sincronización.
3. El sistema muestra, por cada chofer con servicios en el día, la última versión que
   tiene que confirmar y hasta qué versión confirmó, cuándo y en qué tablet (RF5.5). La
   confirmación de una versión cubre las anteriores.
4. El usuario abre una versión.
5. El sistema muestra quién la publicó, cuándo y qué servicios cambió.

**Extensiones.**

- **2A. Una tablet no recibió la última versión.**
  1. El sistema la destaca, con la antigüedad de su última sincronización.
  2. La manager se comunica con el chofer por teléfono si hace falta (R18).
- **3A. Un chofer no confirmó la última versión que cambió sus servicios.**
  1. El sistema lo destaca, con la versión que confirmó por última vez.
- **3B. Una versión no cambió los servicios de un chofer.**
  1. No cuenta entre las que ese chofer tiene que confirmar.
- **3C. La versión es la primera del día.**
  1. Figuran todos los choferes con servicios en ella, que también la confirman
     (CU-05.02).
- **4A. El usuario es Dirección.**
  1. Ve lo mismo que la manager. Solo consulta.

**Datos visibles.** La recepción no muestra montos ni datos de pasajeros y contactos.

**Relaciones.**

- Este caso extiende CU-04.09 (5) y CU-04.10 (7).

## CU-04.12. Consultar los hechos de un servicio

| Campo | Contenido |
|---|---|
| Código | CU-04.12 |
| Nombre | Consultar los hechos de un servicio |
| Actor | Manager, Dirección |
| Nivel | Completo |
| Requisitos | RF4.16 |
| Restricciones | R5, R8, R9, R10, R13 |

**Precondición.** El usuario ingresó a la aplicación web. El servicio existe.

**Postcondición.** Nada cambia.

**Escenario principal.**

1. El usuario abre un servicio desde el calendario (CU-04.01), desde el mapa de la flota
   (CU-06.02) o desde el trabajo de los choferes o el uso de los vehículos (CU-08.01,
   CU-08.02) y pide sus hechos.
2. El sistema muestra el estado del servicio (RF4.15) y sus hechos en orden de hora, cada
   uno con su tipo, la parada o la reserva a la que se refiere y quién lo registró. Lo
   registró el chofer del turno, la manager o, en la llegada automática, la tablet sola.
3. El sistema muestra de cada hecho la hora en que pasó y la hora de llegada al servidor,
   en la hora de la operación (R5). En un hecho de la tablet, la hora en que pasó es la de
   la tablet (RNF3).

**Extensiones.**

- **2A. El servicio no tiene hechos.**
  1. El sistema lo informa y muestra la última sincronización de la tablet donde el chofer
     del servicio tiene el turno abierto, sea o no la del vehículo asignado. Después de un
     cambio de chofer en curso, es la tablet donde tomó turno el chofer nuevo.
  2. Si el chofer del servicio no tiene turno abierto, el sistema lo indica, sin la última
     sincronización.
  3. Los hechos registrados sin señal aparecen cuando la tablet sincroniza.
- **2B. El hecho es una llegada automática.**
  1. El sistema muestra además la posición en que se detectó (R8).
- **2C. El hecho es un cobro.**
  1. El sistema muestra lo recibido con su moneda, el medio de pago y quién lo cobró
     (R10).
  2. Si la moneda es otra que la de la reserva, muestra cuánto cubre en la moneda de la
     reserva y la cotización usada.
  3. Si el cobro está señalado sin cuánto cubre, por falta de cotización, porque cambió
     la moneda de la reserva o porque se registró con la reserva sin cargo y la reserva
     dejó de serlo, figura con su advertencia (CU-07.01).
  4. Si el cobro tiene una corrección (CU-07.06), la muestra vinculada.
  5. Si la reserva es sin cargo, el cobro figura destacado para que la manager lo revise.
     Si se registró con la reserva sin cargo, figura sin cuánto cubre (CU-07.03, 2A).
- **2D. El hecho es un cobro no realizado.**
  1. El sistema muestra el motivo.
- **2E. Un hecho está anulado.**
  1. El sistema muestra el hecho original y, vinculada, la anulación, con quién la
     registró y cuándo. El original se conserva (R9).
- **2F. El hecho lo registró la manager.**
  1. El sistema muestra la hora en que pasó y la hora en que se registró.
- **2G. El servicio está tercerizado y tiene cobros del proveedor.**
  1. Los cobros del proveedor vinculados al servicio (CU-07.02) figuran entre sus hechos,
     atribuidos al proveedor, como en 2C.
- **2H. Una reserva del servicio tiene cobros de la oficina.**
  1. No figuran entre los hechos del servicio. Se ven en el estado de cobro de la
     reserva (CU-07.01).
- **2I. El servicio tuvo un cambio de chofer o de vehículo en curso.**
  1. El sistema muestra cada tramo del servicio, con su vehículo, su chofer y la hora en
     que empezó. Cada hecho figura con el chofer que lo registró.
- **2J. Un hecho no cuenta.**
  1. Figura marcado, con el motivo (CU-05.13, 3B).
- **3A. El usuario es la manager.**
  1. Puede registrar un hecho en lugar del chofer o anular uno (CU-04.13), o registrar un
     cobro de la oficina o de un proveedor (CU-07.02).
- **3B. El usuario quiere ver el recorrido del servicio.**
  1. Lo consulta con CU-06.03.
- **3C. El usuario es Dirección.**
  1. Ve lo mismo que la manager. Solo consulta.

**Datos visibles.** En la web, la manager y Dirección ven los montos de los cobros y los
datos de pasajeros. R13 rige en la tablet.

**Relaciones.**

- CU-04.01 incluye este caso (7).
- CU-04.13 extiende este caso (3A).
- CU-07.02 extiende este caso (3A).
- Este caso extiende CU-06.02 (Desde el mapa), CU-08.01 (Detalle de un chofer) y
  CU-08.02 (Detalle de un vehículo).
- CU-06.03 extiende este caso (3B).
- CU-07.06 extiende este caso (2C).

## CU-04.13. Registrar un hecho en lugar del chofer

| Campo | Contenido |
|---|---|
| Código | CU-04.13 |
| Nombre | Registrar un hecho en lugar del chofer |
| Actor | Manager |
| Nivel | Completo |
| Requisitos | RF4.17, RF5.17 |
| Restricciones | R5, R6, R8, R9, R10, R11, R13 |

**Precondición.** La manager ingresó a la aplicación web. El servicio está en una versión
publicada y no está cancelado.

**Postcondición.** Queda un hecho nuevo del servicio, con quién lo registró, la hora en
que pasó y la hora en que se registró. Un cobro queda atribuido a quien lo cobró. Ningún
hecho existente cambia ni se borra (R9). El estado del servicio se deriva de sus hechos,
incluido el nuevo. Las reservas y las asignaciones no cambian (R6, R8).

**Escenario principal.**

1. La manager abre los hechos del servicio (CU-04.12) y pide registrar uno.
2. El sistema muestra los tipos de hecho: llegada a una parada, pasajeros a bordo, no se
   presentó, entrega de los pasajeros, cobro, cobro no realizado e incidencia.
3. La manager elige el tipo y la parada o la reserva a la que se refiere.
4. La manager carga la hora en que pasó, en la hora de la operación (R5), y los datos
   propios del tipo de hecho.
5. La manager guarda.
6. El sistema valida el hecho y lo registra como un hecho nuevo, con la manager como quien
   lo registró y la hora del registro.
7. El sistema muestra el hecho entre los del servicio y el estado del servicio que se
   deriva de ellos.

**Extensiones.**

- **3A. El hecho es un cobro.**
  1. Es un cobro que recibió un chofer en un servicio, en cualquier reserva del servicio,
     la cobre el chofer o no. El servidor lo imputa a la reserva. El cobro de la oficina y
     el del proveedor se registran con CU-07.02.
  2. La manager indica el chofer que lo cobró, que es el chofer de un tramo del servicio
     (CU-06.03). Carga lo recibido, mayor que cero, su moneda (ARS, CLP o USD) y el medio
     de pago de una lista configurable (CU-10.04) (R10, R11). Una devolución no se
     registra como cobro.
  3. El cobro se atribuye al chofer que lo cobró y guarda a la manager como quien lo
     registró (RF7.9).
  4. El servidor calcula cuánto cubre en la moneda de la reserva, con la cotización
     vigente a la hora del cobro que indicó la manager (CU-07.03).
  5. Si la reserva es sin cargo, el cobro se registra sin cuánto cubre, la reserva sigue
     sin cargo y el cobro se destaca para que la manager lo revise (CU-07.03, 2A).
- **3B. El hecho es un cobro no realizado.**
  1. La manager elige el motivo de una lista configurable (CU-10.04) y puede agregar un
     texto.
- **3C. El hecho es una incidencia.**
  1. La manager elige el tipo de incidencia de una lista configurable (CU-10.04) y puede
     agregar una descripción.
- **3D. La manager anula un hecho mal registrado (RF5.17).**
  1. Elige el hecho entre los del servicio, sea del chofer, de la tablet o propio.
     Incluye la llegada automática mal detectada (R8).
  2. El sistema registra un hecho de anulación vinculado al original, con quién y cuándo.
     El original se conserva (R9).
  3. Para corregir cualquier dato de un cobro o anular un cobro mal registrado, la
     manager usa CU-07.06.
  4. Es el mismo registro de la anulación que hace el chofer en la tablet (CU-05.10).
- **3E. El servicio está tercerizado.**
  1. La manager registra los hechos con lo que informa el proveedor (CU-04.07).
  2. Si el proveedor cobra una reserva, la oficina registra el cobro con CU-07.02,
     atribuido al proveedor y vinculado al servicio.
- **4A. La hora es posterior al momento del registro.**
  1. El sistema no guarda e indica la hora.
  2. Vuelve al paso 4.
- **6A. Falta un dato obligatorio o un dato no es válido.**
  1. Incluye lo recibido de un cobro que no es mayor que cero.
  2. El sistema indica el dato y no guarda.
  3. Vuelve al paso 4.
- **6B. La tablet envía después el mismo hecho, registrado sin señal.**
  1. Quedan los dos hechos (R9).
  2. La manager anula el que sobra (3D).
- **6C. La reserva ya tiene el hecho de pasajeros a bordo, no se presentó o entrega.**
  1. El sistema no lo registra.
  2. Para corregirlo, la manager anula el hecho existente (3D) y registra el nuevo.

**Datos visibles.** En la web, la manager y Dirección ven el monto del cobro con su
moneda.

**Datos en la tablet.** El hecho baja a las tablets con la sincronización, sin
publicación, con la hora que indicó la manager y la hora del registro (RNF3). Cuenta en
lo que falta registrar del servicio (RF5.10). Todo monto lleva su moneda (R10). El monto
a cobrar lo ve solo el chofer del servicio, cuando cobra esa reserva. Lo recibido en un
cobro lo ve solo el chofer del servicio (R13). La corrección de un cobro del chofer
(CU-07.06) también baja, sin la cotización ni cuánto cubre.

**Relaciones.**

- Este caso extiende CU-04.07 (6C) y CU-04.12 (3A).
- Este caso incluye CU-07.03 (3A).
- CU-07.02 extiende este caso (3A y 3E).
- CU-07.06 extiende este caso (3D).
