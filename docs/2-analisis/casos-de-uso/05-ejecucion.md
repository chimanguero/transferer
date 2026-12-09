# Módulo 5. Ejecución del servicio

Casos de uso de la aplicación del chofer: la hoja de ruta, la confirmación de cada
versión, el servicio iniciado, los hechos del viaje, la sincronización y el borrado de
los datos de los días terminados. Las convenciones están en `README.md`, incluidas las
extensiones `*A` y `*B`.

Todos los casos corren en la tablet. Los del chofer piden un turno abierto (CU-01.14) y se
refieren a los servicios propios del chofer del turno según la última versión que recibió
la tablet y los cambios de los servicios iniciados o finalizados (CU-05.13, 5F). Un
servicio es propio del chofer asignado. Los demás son ajenos.

Si otro chofer toma turno en el vehículo con un servicio iniciado, el servicio sigue
siendo del chofer asignado y es ajeno para el chofer del turno. La manager recibe el
aviso de RF1.20 (CU-01.14, 9B) y le cambia el chofer al servicio (CU-04.06, 2A) o
registra los hechos que faltan en lugar del chofer (CU-04.13). Los hechos que registró la
tablet cuentan con su hora.

Si el chofer asignado sigue en otro vehículo, toma turno en la tablet de ese vehículo
(CU-01.14). Ve el servicio como propio, con los hechos ya registrados, y registra los que
faltan. La asignación no cambia sola. La manager puede cambiar el vehículo del servicio
(CU-04.06, 2A).

La manager puede cambiar un servicio iniciado o finalizado. El cambio baja con la
sincronización, sin publicación. En un servicio iniciado, la tablet le muestra al chofer
asignado que el servicio fue modificado (CU-05.01, 3E). En un servicio finalizado, el
cambio baja sin notificación, salvo que lo vuelva a iniciado.

El chofer puede recorrer las paradas en otro orden que el del itinerario. Las llegadas,
automáticas o a mano, se registran en cualquier orden, sin advertencias. El orden del
itinerario no cambia.

Cada hecho que registra el chofer se guarda en la tablet al momento del toque, con un
identificador único, la hora de la tablet y el chofer del turno (RNF3), y sube con la
sincronización (CU-05.13). La tablet muestra de cada hecho la hora en que pasó. Un hecho
simple se registra con un toque. Un hecho con datos se carga eligiendo de listas
configurables (CU-10.04), con texto libre optativo, y se confirma con un toque (RNF12).

El chofer registra hechos. Nunca cambia reservas ni asignaciones, ni cambia a mano el
estado de un servicio (R6). El estado del servicio se deriva de sus hechos, incluida la
llegada automática (R8). Los hechos que la manager registra o anula desde la web
(CU-04.13) bajan con la sincronización y cuentan igual que los de la tablet.

## CU-05.01. Ver la hoja de ruta

| Campo | Contenido |
|---|---|
| Código | CU-05.01 |
| Nombre | Ver la hoja de ruta |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF5.1, RF5.2, RF5.3, RF5.21, RF5.22, RF5.26 |
| Restricciones | R1, R3, R5, R6, R10, R13, R22 |

**Precondición.** El chofer tomó turno en la tablet (CU-01.14).

**Postcondición.** Nada cambia.

**Escenario principal.**

1. El chofer pide la hoja de ruta.
2. La tablet muestra la hoja de ruta del día en curso con lo que tiene guardado, con el
   número de la versión, en la hora de la operación (R5). Muestra también cuántos hechos
   faltan enviar y cuándo fue la última sincronización (RF5.21).
3. La tablet muestra los servicios del día en orden de hora, cada uno con su estado.
4. De cada servicio propio, la tablet muestra el detalle: el horario, las paradas en
   orden, el vehículo y, de cada reserva, el nombre de referencia, el tipo de traslado con
   sus datos propios, la modalidad, la cantidad de pasajeros, el contacto con su
   teléfono, las observaciones y la lista de pasajeros con el nombre, el teléfono, la
   observación y, si los tiene, el lugar y el vuelo propios.
5. De cada servicio ajeno, la tablet muestra un resumen con horario, lugares, vehículo,
   chofer asignado, cantidad de pasajeros y modalidad, sin montos, nombres de referencia
   ni datos de pasajeros y contactos (R13).
6. El chofer elige ver solo sus servicios o los de toda la empresa.
7. El chofer abre un servicio propio.
8. La tablet muestra su detalle y sus hechos, con quién registró cada uno y la hora en
   que pasó.

**Extensiones.**

- **\*A. Sin señal.**
  1. La tablet muestra lo que tiene guardado. El caso funciona igual (RF5.20).
  2. Lo publicado después de la última sincronización llega cuando vuelve la señal
     (CU-05.13).
- **\*B. La tablet se apaga.**
  1. El caso no registra nada. No se pierde nada.
  2. Al encender, la aplicación se abre sola (RF5.24). El turno sigue abierto y la tablet
     no pide el PIN. El turno solo se cierra con CU-01.14, CU-01.15 o CU-01.16.
- **1A. Hay una versión que el chofer no confirmó.**
  1. La tablet muestra la notificación de la versión (CU-05.02).
- **2A. La tablet no tiene la hoja de ruta del día en curso.**
  1. Pasa cuando el día no se publicó o la tablet todavía no lo bajó.
  2. La tablet lo informa, con la hora de la última sincronización.
- **2B. El chofer pide el día siguiente.**
  1. Si está publicado y la tablet lo bajó, lo muestra igual que el día en curso (RF5.2).
  2. Si no, la tablet informa que no está publicado o que todavía no llegó.
- **3A. El chofer no tiene servicios en el día.**
  1. La tablet lo informa y muestra el resumen de los servicios de toda la empresa.
- **3B. Un servicio propio tiene la marca de revisión por la oficina.**
  1. Pasa con un servicio publicado en conflicto, o con un servicio iniciado con su
     cancelación o la de una de sus reservas pendiente (CU-04.10, 4E).
  2. La tablet muestra que el servicio está en revisión por la oficina, sin el detalle
     (RF5.26), con lo que tiene guardado.
  3. La marca se va cuando baja la versión con el arreglo, cuando la reversión saca el
     conflicto o cuando se publica o se revierte la cancelación (CU-04.10). En un
     servicio publicado, también se va cuando se inicia sin una cancelación pendiente.
- **3C. Un servicio está cancelado en la versión.**
  1. La tablet lo muestra cancelado.
- **3D. El chofer tomó turno en un vehículo con un servicio iniciado de otro chofer.**
  1. La tablet muestra el servicio como ajeno, en resumen, sin montos ni datos de
     pasajeros y contactos (R13). El chofer no registra sus hechos.
  2. La manager recibe el aviso de RF1.20 (CU-01.14, 9B). Le cambia el chofer al
     servicio (CU-04.06, 2A), y el servicio pasa a ser propio del chofer del turno (3E), o
     registra los hechos que faltan (CU-04.13).
- **3E. La oficina cambió un servicio propio iniciado o finalizado.**
  1. El cambio baja con la sincronización, sin versión nueva (CU-05.13, 5F). Pasa
     también con los cambios pendientes de un servicio que se inicia (CU-04.10, 4E).
  2. Con el servicio iniciado, la tablet muestra el servicio con los datos nuevos y una
     notificación de servicio modificado, con los cambios destacados (RF5.4). Si el
     servicio se canceló, lo muestra cancelado.
  3. Con el servicio finalizado, la tablet muestra los datos nuevos sin notificación. Si
     el cambio lo vuelve a iniciado (CU-04.04, 2A), muestra la notificación como en el
     paso 2.
  4. La notificación sigue a la vista hasta que el chofer la cierra con un toque. No
     sube ninguna confirmación. Si el chofer no está en turno, espera a que tome turno.
  5. Si el cambio le saca el servicio al chofer, porque cambió el chofer o se tercerizó,
     la tablet lo muestra como ajeno, en resumen (R13). Si se lo suma, lo muestra con su
     detalle y los hechos ya registrados.
  6. La manager puede avisarle además por teléfono (R18).
- **4A. Una reserva la cobra el chofer.**
  1. La tablet muestra el monto con su moneda (RF5.3, R10).
  2. Si la reserva está repartida, muestra solo lo que cobra en este servicio.
  3. Si la manager cambió el monto, la moneda o el sin cargo con el servicio iniciado o
     finalizado, la tablet muestra los nuevos desde que bajan (3E).
- **4B. Una reserva la cobra la oficina, es sin cargo o tiene monto cero en este
  servicio.**
  1. La tablet no muestra monto.
- **4C. Una reserva cruza a Chile, por su origen o su destino.**
  1. La lista de pasajeros de esa reserva muestra también el documento (R13).
- **4D. Una reserva está repartida.**
  1. La tablet muestra la cantidad de pasajeros que van en este servicio y la lista
     completa de pasajeros de la reserva.
  2. Si el reparto indica cuáles van en este servicio, los muestra resaltados.
- **5A. Un servicio ajeno está tercerizado.**
  1. El resumen lo muestra como tercerizado, con el proveedor en lugar del vehículo y el
     chofer.
- **7A. El chofer abre su servicio iniciado.**
  1. Sigue en CU-05.03.
- **8A. El chofer quiere llamar al contacto de una reserva.**
  1. Sigue en CU-05.12.
- **8B. Un hecho lo registró la oficina.**
  1. La tablet lo muestra con la manager como quien lo registró y, como hora en que
     pasó, la que ella indicó en la web (RNF3).

**Datos en la tablet.** La tablet guarda el detalle de todos los servicios del día en
curso y, una vez publicado, del siguiente (RF5.22). A cada chofer le muestra solo lo que
le corresponde. Ve los montos solo de las reservas que cobra él. Ve los nombres de
referencia y los datos de pasajeros y contactos solo de las reservas de sus servicios
propios, y el documento solo de los pasajeros de las reservas que cruzan a Chile. Al
cerrarse el turno no queda nada del chofer en pantalla (CU-01.14, CU-01.15, CU-01.16).
Los nombres de referencia y los datos de pasajeros y contactos de los días terminados se
borran (CU-05.14).

**Relaciones.**

- CU-05.02 extiende este caso (1A).
- CU-05.03 extiende este caso (7A).
- CU-05.12 extiende este caso (8A).
- Este caso extiende CU-05.13 (5F).

## CU-05.02. Confirmar una versión

| Campo | Contenido |
|---|---|
| Código | CU-05.02 |
| Nombre | Confirmar una versión |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF5.4, RF5.5 |
| Restricciones | R1, R3, R13, R18, R22 |

**Precondición.** La tablet recibió una versión que un chofer tiene que confirmar. Es la
primera versión de un día en el que tiene servicios, o una versión que cambia, suma o
saca servicios suyos.

**Postcondición.** La confirmación queda guardada en la tablet, con la versión, el chofer,
la tablet y la hora de la tablet, y sube con la sincronización. Cubre las versiones
anteriores del mismo día (RF5.5). La manager la ve en CU-04.11. Los servicios y las
reservas no cambian.

**Escenario principal.**

1. Con ese chofer en turno, la tablet muestra la notificación de la última versión, con el
   día y su número.
2. El chofer abre la notificación.
3. La tablet muestra los servicios del chofer que cambiaron, se sumaron o se sacaron desde
   la última versión que confirmó, con los cambios destacados.
4. El chofer confirma que la vio con un toque.
5. La tablet guarda la confirmación y saca la notificación.

**Extensiones.**

- **\*A. Sin señal.**
  1. Una versión baja solo con señal. La notificación llega después de una
     sincronización (CU-05.13).
  2. La confirmación se guarda en la tablet y sube cuando vuelve la señal. Hasta entonces
     la manager la ve sin confirmar (CU-04.11).
- **\*B. La tablet se apaga.**
  1. Antes del paso 4, la versión sigue sin confirmar. Al encender, la aplicación se abre
     sola (RF5.24) y la notificación vuelve a mostrarse.
  2. Después del paso 4, la confirmación ya quedó guardada.
- **1A. La versión llega con otro chofer en turno.**
  1. La notificación espera a que el chofer de esos servicios tome turno. El chofer del
     turno no la ve (R13).
  2. Si ese chofer toma turno en otra tablet que tiene la versión, la notificación se
     muestra en esa tablet.
- **1B. El chofer no confirmó ninguna versión del día.**
  1. En el paso 3, la tablet muestra todos los servicios del chofer en ese día.
  2. Vale también para el día siguiente.
- **1C. La tablet tiene varias versiones del mismo día sin confirmar.**
  1. La tablet muestra una sola notificación, la de la última versión.
  2. Al confirmarla, quedan cubiertas las anteriores (RF5.5).
- **2A. El chofer no abre la notificación.**
  1. La notificación sigue a la vista hasta que la confirma.
- **3A. La versión le saca un servicio al chofer.**
  1. La tablet muestra el servicio que deja. Desde esta versión es un servicio ajeno o
     cancelado y el chofer ve solo su resumen (R13).
- **3B. La versión le suma un servicio o le asigna uno que era de otro chofer.**
  1. La tablet muestra el detalle del servicio, con el monto solo de las reservas que
     cobra él (RF5.3).
- **3C. La versión publica el arreglo de un servicio con la marca de revisión.**
  1. La tablet muestra el servicio resuelto y la marca se va (RF5.26).
- **4A. El chofer ya confirmó la versión en otra tablet.**
  1. Si la confirmación ya bajó a esta tablet, al tomar turno o con la sincronización,
     la tablet no muestra la notificación (CU-05.13).
  2. Si no bajó, la vuelve a mostrar. Confirmar de nuevo no cambia nada en los servicios.

**Datos en la tablet.** La notificación y los cambios que muestra son solo del chofer del
turno. Siguen las reglas de CU-05.01 sobre montos y datos de pasajeros y contactos (R13).

**Relaciones.**

- Este caso extiende CU-05.01 (1A) y CU-05.13 (5A).

## CU-05.03. Ver el servicio iniciado

| Campo | Contenido |
|---|---|
| Código | CU-05.03 |
| Nombre | Ver el servicio iniciado |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF5.6, RF5.7, RF5.10 |
| Restricciones | R1, R3, R6, R8, R13, R16, R22 |

**Precondición.** El chofer tomó turno en la tablet.

**Postcondición.** Nada cambia.

**Escenario principal.**

1. El chofer pide su servicio iniciado.
2. La tablet muestra el servicio iniciado del chofer, con sus paradas en orden y sus
   reservas, y un mapa con las paradas y la posición del vehículo (RF5.6).
3. La tablet marca como visitadas las paradas con una llegada registrada y no anulada.
4. La tablet muestra lo que falta registrar para completar el servicio (RF5.10):
   - La llegada a cada parada.
   - Los pasajeros a bordo o la ausencia de cada reserva, en su primera parada de subida.
   - La entrega de cada reserva, en su última parada de bajada.
   - El cobro o el cobro no realizado de cada reserva que cobra el chofer.
5. La tablet actualiza la posición, las paradas visitadas y lo que falta registrar con
   cada hecho nuevo, incluidas las llegadas automáticas (CU-05.04) y los hechos de la
   oficina (CU-05.13), y con cada cambio del servicio que baja de la oficina (CU-05.01,
   3E).
6. El chofer registra hechos desde esta vista (CU-05.05 a CU-05.10), abre la navegación
   (CU-05.11) o llama al contacto de una reserva (CU-05.12).

**Extensiones.**

- **\*A. Sin señal.**
  1. El mapa usa la zona de operación guardada en la tablet (RF5.7). La posición sale
     del GPS y no necesita señal.
  2. El caso funciona igual (RF5.20). Los hechos de la oficina llegan cuando vuelve la
     señal.
- **\*B. La tablet se apaga.**
  1. El caso no registra nada. No se pierde nada y los hechos registrados antes siguen en
     la tablet.
  2. Al encender, la aplicación se abre sola (RF5.24) y el chofer vuelve al paso 1.
- **1A. Ningún servicio del chofer está iniciado.**
  1. La tablet muestra el próximo servicio del chofer en el día, y el chofer registra en
     él los hechos que correspondan.
  2. Un servicio se inicia con su primer hecho, incluida la llegada automática (CU-05.04).
     Las reglas del estado del servicio están en los diagramas de estados.
- **1B. Al chofer no le quedan servicios en el día.**
  1. La tablet lo informa y muestra la hoja de ruta (CU-05.01).
- **1C. El chofer tomó turno en un vehículo con un servicio iniciado de otro chofer.**
  1. Ese servicio no es del chofer. La tablet lo muestra como ajeno (CU-05.01, 3D) y no
     lo muestra en esta vista.
  2. La asignación no cambia sola (R6). La manager le cambia el chofer al servicio
     (CU-04.06, 2A) o registra los hechos que faltan (CU-04.13). Si se lo asigna al
     chofer del turno, el servicio aparece en esta vista, con los hechos ya registrados.
- **1D. El chofer tomó turno en otro vehículo con su servicio iniciado.**
  1. La tablet muestra el servicio como su servicio iniciado, con los hechos ya
     registrados en la otra tablet (CU-05.13, 1B), y el chofer registra los que faltan.
  2. La asignación no cambia sola (R6). La manager recibe el aviso de que tomó turno en
     un vehículo distinto del de sus servicios (CU-01.14, RF1.20) y puede cambiar el
     vehículo del servicio (CU-04.06, 2A).
- **2A. La tablet no tiene posición del GPS.**
  1. El mapa muestra las paradas sin la posición del vehículo.
- **2B. La zona de operación no está guardada en la tablet.**
  1. La tablet muestra la lista de paradas sin mapa, con una advertencia.
  2. El servicio y lo que falta registrar se muestran igual.
- **2C. El servicio tiene la marca de revisión por la oficina.**
  1. Pasa cuando se inició con su cancelación o la de una de sus reservas pendiente
     (CU-04.10, 4E). Un servicio iniciado no lleva la marca por otros conflictos.
  2. La tablet muestra la marca, sin el detalle (RF5.26).
  3. El chofer registra hechos en el servicio igual que sin la marca. La manager los ve
     con el servicio (CU-04.12).
- **3A. Una llegada fue anulada.**
  1. La parada vuelve a figurar sin visitar y su llegada vuelve a lo que falta registrar.
- **3B. Las llegadas no siguen el orden del itinerario.**
  1. La tablet marca las paradas visitadas igual, sin advertencias.
- **4A. Una reserva no la cobra el chofer o tiene monto cero en este servicio.**
  1. Su cobro no figura en lo que falta registrar.
- **4B. Una reserva no se presentó.**
  1. Su entrega y su cobro no figuran en lo que falta registrar. No le queda nada por
     registrar.
- **4C. Una reserva tiene un cobro registrado.**
  1. El cobro sale de lo que falta registrar. Si la reserva quedó cobrada lo calcula el
     servidor (CU-07.01).
- **4D. No falta registrar nada.**
  1. La tablet lo indica. El estado del servicio se deriva de sus hechos (R6).

**Datos en la tablet.** La vista muestra solo servicios propios del chofer del turno, con
los montos y los datos de pasajeros y contactos que fija CU-05.01 (R13).

**Relaciones.**

- Este caso extiende CU-05.01 (7A).
- CU-05.05 a CU-05.12 extienden este caso (6).

## CU-05.04. Detectar la llegada a una parada

| Campo | Contenido |
|---|---|
| Código | CU-05.04 |
| Nombre | Detectar la llegada a una parada |
| Actor | Sistema (tablet) |
| Nivel | Completo |
| Requisitos | RF5.8 |
| Restricciones | R1, R3, R5, R6, R7, R8, R9, R22 |

**Precondición.** Hay un chofer en turno en la tablet y la tablet registra la posición del
vehículo (CU-06.01).

**Postcondición.** Queda un hecho automático de llegada a la parada, con la hora de la
tablet, la posición y el chofer del turno, guardado en la tablet. La parada figura como
visitada y su llegada sale de lo que falta registrar. El estado del servicio se deriva de
sus hechos. Las reservas y las asignaciones no cambian (R8).

**Escenario principal.**

1. La tablet registra las posiciones del vehículo durante el turno (CU-06.01).
2. El vehículo queda detenido, durante un tiempo configurable, dentro del radio de
   parada de una parada sin llegada del servicio iniciado del chofer del turno. Está
   detenido cuando sus posiciones no salen del radio de movimiento. El tiempo y los dos
   radios son parámetros (CU-10.04).
3. La tablet registra la llegada como un hecho automático, con un identificador único, la
   hora, la posición y el chofer del turno.
4. La tablet marca la parada como visitada y actualiza lo que falta registrar (CU-05.03).
5. El hecho sube con la sincronización (CU-05.13).

**Extensiones.**

- **\*A. Sin señal.**
  1. El GPS no necesita señal. La detección funciona igual y el hecho sube cuando vuelve
     la señal.
- **\*B. La tablet se apaga.**
  1. Antes del paso 3, no queda ninguna llegada. Al encender, con el turno abierto, la
     detección vuelve a empezar con las posiciones nuevas.
  2. Después del paso 3, la llegada ya quedó guardada.
- **2A. El vehículo pasa cerca de la parada sin quedar detenido el tiempo configurado.**
  1. La tablet no registra la llegada. El chofer la registra a mano (CU-05.05).
- **2B. La parada ya tiene una llegada registrada y no anulada.**
  1. La tablet no registra otra, sea la anterior del chofer, de la tablet o de la oficina.
- **2C. La parada no es del servicio iniciado del chofer.**
  1. Si el chofer no tiene un servicio iniciado, la tablet detecta la llegada en las
     paradas de su próximo servicio propio del día, como en el paso 2. Con esa llegada,
     el servicio se inicia.
  2. Si la parada es de un servicio ajeno o de otro servicio propio, la tablet no
     registra nada.
  3. Las reglas del estado del servicio están en los diagramas de estados.
- **2D. La llegada a la parada se anuló antes.**
  1. La parada vuelve a estar sin llegada. La tablet la puede detectar de nuevo.
- **2E. Hay varias paradas sin llegada dentro del radio de parada.**
  1. La tablet registra la llegada a la próxima en el orden del itinerario.
- **2F. La parada no es la próxima en el orden del itinerario.**
  1. La tablet registra la llegada igual, sin advertencias.
- **2G. Después de una llegada, el vehículo sigue detenido en el radio de otra parada sin
  llegada.**
  1. Pasa con dos paradas en el mismo lugar.
  2. La tablet registra la llegada a la otra parada como en el paso 2, con la hora en que
     la detecta.
  3. Si la llegada está mal detectada, se anula (3A). La parada vuelve a estar sin llegada
     (2D).
- **3A. La llegada está mal detectada.**
  1. El chofer la anula (CU-05.10). La manager también la puede anular desde la web
     (CU-04.13).
- **3B. La oficina registró la misma llegada y baja después con la sincronización.**
  1. Quedan las dos (R9). El chofer anula la automática (CU-05.10), o la manager anula
     una de las dos desde la web (CU-04.13).

**Datos en la tablet.** La posición de la llegada queda con el hecho. Se registra solo
durante el turno (R7).

**Relaciones.**

- CU-05.05 extiende este caso (2A).
- CU-05.10 extiende este caso (3A y 3B).

## CU-05.05. Registrar la llegada a una parada

| Campo | Contenido |
|---|---|
| Código | CU-05.05 |
| Nombre | Registrar la llegada a una parada |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF5.9 |
| Restricciones | R1, R3, R5, R6, R8, R9, R22 |

**Precondición.** El chofer tomó turno en la tablet. El servicio es suyo, está en la
tablet y no está cancelado.

**Postcondición.** Queda un hecho de llegada a la parada registrado por el chofer, con la
hora de la tablet, guardado en la tablet. La parada figura como visitada y su llegada sale
de lo que falta registrar. El estado del servicio se deriva de sus hechos. Las reservas y
las asignaciones no cambian (R6).

**Escenario principal.**

1. En su servicio (CU-05.03), el chofer ve sin llegada una parada a la que llegó.
2. Con el vehículo detenido, el chofer toca la llegada de esa parada (R22).
3. La tablet guarda la llegada al momento, con un identificador único, la hora y el
   chofer del turno.
4. La tablet marca la parada como visitada y actualiza lo que falta registrar.
5. El hecho sube con la sincronización (CU-05.13).

**Extensiones.**

- **\*A. Sin señal.**
  1. El caso funciona igual (RF5.20). El hecho sube cuando vuelve la señal.
- **\*B. La tablet se apaga.**
  1. Antes del paso 3, no queda ninguna llegada. Al encender, la aplicación se abre sola
     (RF5.24) y el chofer vuelve al paso 1.
  2. Después del paso 3, la llegada ya quedó guardada.
- **1A. La parada ya tiene una llegada registrada.**
  1. La tablet la muestra visitada y no ofrece registrar otra.
  2. Si la llegada está mal, el chofer la anula (CU-05.10) y vuelve al paso 1.
- **1B. El chofer registra la llegada tiempo después de llegar.**
  1. La hora es la del toque (RNF3).
  2. Si hace falta la hora real, la manager registra la llegada con esa hora y anula la
     del chofer desde la web (CU-04.13).
- **1C. La parada no es la próxima en el orden del itinerario.**
  1. La tablet registra la llegada igual, sin advertencias. El orden del itinerario no
     cambia.
- **2A. El chofer tocó la parada equivocada.**
  1. Anula la llegada (CU-05.10) y registra la correcta.

**Relaciones.**

- Este caso extiende CU-05.03 (6) y CU-05.04 (2A).
- CU-05.10 extiende este caso (1A y 2A).
- Este caso extiende CU-05.10 (3E).

## CU-05.06. Registrar la búsqueda de los pasajeros

| Campo | Contenido |
|---|---|
| Código | CU-05.06 |
| Nombre | Registrar la búsqueda de los pasajeros |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF5.11, RF5.12 |
| Restricciones | R1, R3, R4, R6, R8, R9, R13, R22 |

**Precondición.** El chofer tomó turno en la tablet. El servicio es suyo, está en la
tablet y no está cancelado.

**Postcondición.** Queda un hecho de pasajeros a bordo o de no se presentó de la reserva,
registrado por el chofer, con la hora de la tablet, guardado en la tablet. Sale de lo que
falta registrar. El estado del servicio se deriva de sus hechos. La reserva no cambia
(R6, R8).

**Escenario principal.**

1. En la parada de subida, la tablet muestra las reservas que suben, cada una con la
   cantidad de pasajeros y la lista de pasajeros. Ofrece "a bordo" de cada reserva en su
   primera parada de subida del itinerario.
2. Con el vehículo detenido, el chofer toca "a bordo" en una reserva (R22).
3. La tablet guarda el hecho de pasajeros a bordo, con la cantidad de pasajeros de la
   reserva en este servicio, un identificador único, la hora y el chofer del turno.
4. La tablet actualiza lo que falta registrar.
5. El chofer repite los pasos 2 a 4 con cada reserva de la parada.
6. Los hechos suben con la sincronización (CU-05.13).

**Extensiones.**

- **\*A. Sin señal.**
  1. El caso funciona igual (RF5.20). Los hechos suben cuando vuelve la señal.
- **\*B. La tablet se apaga.**
  1. Lo registrado antes del apagado sigue en la tablet. La reserva en la que no se llegó
     a tocar queda sin hecho.
  2. Al encender, la aplicación se abre sola (RF5.24) y el chofer sigue en el paso 1.
- **1A. La reserva está repartida.**
  1. La tablet muestra la cantidad de pasajeros que van en este servicio y la lista
     completa, con los de este servicio resaltados si el reparto los indica.
- **1B. La reserva cruza a Chile, por su origen o su destino.**
  1. La lista muestra también el documento de cada pasajero (R13).
- **1C. La parada no tiene una llegada registrada.**
  1. La tablet deja registrar la búsqueda. La llegada sigue en lo que falta registrar.
- **1D. Los pasajeros no aparecen.**
  1. El chofer llama al contacto de la reserva (CU-05.12).
- **1E. Un pasajero de la reserva tiene su propio lugar de subida (CU-03.03, 3D).**
  1. La tablet lo muestra en la parada de su lugar, con su lugar y su vuelo propios.
  2. Los pasajeros a bordo o la ausencia de la reserva se registran una sola vez, en la
     primera de sus paradas de subida en el orden del itinerario.
- **2A. La reserva no se presentó.**
  1. El chofer toca "no se presentó" en la reserva.
  2. La tablet guarda el hecho de no se presentó y sigue en el paso 4.
  3. La reserva sigue vigente.
- **2B. Suben menos pasajeros que los de la reserva en este servicio.**
  1. El chofer indica cuántos subieron y confirma con un toque.
  2. La tablet guarda el hecho de pasajeros a bordo con esa cantidad y sigue en el
     paso 4.
  3. La reserva no cambia. La manager ve la diferencia en los hechos del servicio
     (CU-04.12).
- **2C. La reserva ya tiene un hecho de pasajeros a bordo o de no se presentó.**
  1. La tablet no ofrece registrar otro. Si está mal, el chofer lo anula (CU-05.10) y lo
     registra de nuevo.
- **3A. El chofer tocó la reserva o el hecho equivocado.**
  1. Anula el hecho (CU-05.10) y registra el correcto.

**Datos en la tablet.** El chofer ve el nombre, el teléfono, la observación y el lugar y
el vuelo propios de los pasajeros de sus reservas, y el documento solo en las que cruzan
a Chile (R13). Se borran de los días terminados (CU-05.14).

**Relaciones.**

- Este caso extiende CU-05.03 (6) y CU-05.10 (3E).
- CU-05.12 extiende este caso (1D).
- CU-05.10 extiende este caso (2C y 3A).

## CU-05.07. Registrar la entrega de los pasajeros

| Campo | Contenido |
|---|---|
| Código | CU-05.07 |
| Nombre | Registrar la entrega de los pasajeros |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF5.13 |
| Restricciones | R1, R3, R6, R8, R9, R22 |

**Precondición.** El chofer tomó turno en la tablet. El servicio es suyo, está en la
tablet y no está cancelado.

**Postcondición.** Queda un hecho de entrega de los pasajeros de la reserva, registrado
por el chofer, con la hora de la tablet, guardado en la tablet. Sale de lo que falta
registrar. El estado del servicio se deriva de sus hechos. La reserva no cambia (R6, R8).

**Escenario principal.**

1. En la parada de bajada, la tablet muestra las reservas que bajan. Ofrece la entrega de
   cada reserva en su última parada de bajada del itinerario.
2. Con el vehículo detenido, el chofer toca "entregados" en una reserva (R22).
3. La tablet guarda el hecho de entrega, con un identificador único, la hora y el chofer
   del turno.
4. La tablet actualiza lo que falta registrar.
5. El chofer repite los pasos 2 a 4 con cada reserva de la parada.
6. Los hechos suben con la sincronización (CU-05.13).

**Extensiones.**

- **\*A. Sin señal.**
  1. El caso funciona igual (RF5.20). Los hechos suben cuando vuelve la señal.
- **\*B. La tablet se apaga.**
  1. Lo registrado antes del apagado sigue en la tablet. La reserva en la que no se llegó
     a tocar queda sin hecho.
  2. Al encender, la aplicación se abre sola (RF5.24) y el chofer sigue en el paso 1.
- **1A. La reserva está repartida.**
  1. La entrega se refiere a los pasajeros que van en este servicio.
- **1B. La reserva no se presentó.**
  1. La tablet no ofrece la entrega. No le queda nada por registrar.
- **1C. La reserva no tiene registrados los pasajeros a bordo.**
  1. La tablet deja registrar la entrega. Los pasajeros a bordo siguen en lo que falta
     registrar.
- **1D. La parada no tiene una llegada registrada.**
  1. La tablet deja registrar la entrega. La llegada sigue en lo que falta registrar.
- **1E. Un pasajero de la reserva tiene su propio lugar de bajada (CU-03.03, 3D).**
  1. La tablet lo muestra en la parada de su lugar.
  2. La entrega de la reserva se registra una sola vez, en la última de sus paradas de
     bajada en el orden del itinerario.
- **2A. La reserva ya tiene la entrega registrada.**
  1. La tablet no ofrece registrar otra. Si está mal, el chofer la anula (CU-05.10) y la
     registra de nuevo.
- **3A. El chofer tocó la reserva equivocada.**
  1. Anula el hecho (CU-05.10) y registra el correcto.

**Relaciones.**

- Este caso extiende CU-05.03 (6) y CU-05.10 (3E).
- CU-05.10 extiende este caso (2A y 3A).

## CU-05.08. Registrar un cobro

| Campo | Contenido |
|---|---|
| Código | CU-05.08 |
| Nombre | Registrar un cobro |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF5.14, RF5.15 |
| Restricciones | R1, R3, R4, R6, R9, R10, R11, R13, R22 |

**Precondición.** El chofer tomó turno en la tablet. El servicio es suyo, está en la
tablet y no está cancelado.

**Postcondición.** Queda un hecho de cobro con lo recibido, su moneda y el medio de pago,
atribuido al chofer del turno, o un hecho de cobro no realizado con su motivo. Queda
guardado en la tablet con la hora de la tablet y sale de lo que falta registrar. Al
recibirlo, el servidor lo imputa a la reserva y calcula cuánto cubre en la moneda de la
reserva (CU-07.03). El monto de la reserva y quién cobra no cambian (R6).

**Escenario principal.**

1. En su servicio, la tablet muestra las reservas. En las que cobra el chofer, muestra el
   monto a cobrar con su moneda (RF5.3, R10).
2. El chofer elige una reserva y pide registrar un cobro.
3. El chofer carga lo recibido, mayor que cero, elige su moneda (ARS, CLP o USD) y elige
   el medio de pago de una lista configurable (CU-10.04, RNF12). Una devolución no se
   registra como cobro.
4. Con el vehículo detenido, el chofer confirma con un toque (R22).
5. La tablet guarda el cobro al momento, con un identificador único, la hora y el chofer
   del turno.
6. La tablet saca el cobro de lo que falta registrar. No muestra equivalencias ni
   cotizaciones.
7. El cobro sube con la sincronización (CU-05.13). El servidor calcula cuánto cubre en la
   moneda de la reserva, con la cotización vigente a la hora del cobro según la tablet
   (CU-07.03).

**Extensiones.**

- **\*A. Sin señal.**
  1. El cobro queda guardado en la tablet y sube cuando vuelve la señal (RF5.20).
  2. El servidor calcula la equivalencia al recibirlo, con la cotización vigente a la hora
     del cobro según la tablet. Si después la manager fija otra cotización del día, ese
     cobro no cambia. Se corrige con CU-07.06.
- **\*B. La tablet se apaga.**
  1. Antes del paso 5, no queda ningún cobro. Al encender, la aplicación se abre sola
     (RF5.24) y el chofer vuelve a cargarlo desde el paso 2.
  2. Después del paso 5, el cobro ya quedó guardado.
- **1A. Una reserva la cobra la oficina, es sin cargo o tiene monto cero en este
  servicio.**
  1. La tablet no muestra su monto (R13). Su cobro no figura en lo que falta registrar.
  2. Si el pasajero le paga igual, el chofer registra el cobro desde el paso 2, sin ver el
     monto de la reserva.
  3. El servidor lo imputa a la reserva.
  4. Si la reserva es sin cargo, el servidor calcula cuánto cubre como en cualquier
     cobro. La reserva sigue sin cargo y no cuenta el cobro en su estado de cobro
     (CU-07.03, 2A). La tablet no muestra esa diferencia.
- **1B. La reserva está repartida.**
  1. La tablet muestra solo lo que cobra el chofer en este servicio, en la moneda de la
     reserva.
- **1C. La reserva no se presentó.**
  1. La tablet no ofrece registrar un cobro ni un cobro no realizado. No le queda nada por
     registrar.
- **2A. El chofer no cobró.**
  1. El chofer pide registrar un cobro no realizado.
  2. Elige el motivo de una lista configurable (CU-10.04) y puede agregar un texto
     (RNF12).
  3. Confirma con un toque.
  4. La tablet guarda el hecho de cobro no realizado y lo saca de lo que falta registrar.
- **3A. Lo recibido es menos o más que el monto a cobrar.**
  1. La tablet registra lo recibido sin clasificarlo como parcial o excedente. Eso lo
     calcula el servidor (CU-07.01).
  2. El cobro sale de lo que falta registrar. El chofer puede registrar otro cobro de la
     misma reserva. Lo pendiente lo ve la oficina (CU-07.01).
- **3B. El pago llega en varias monedas o por varios medios de pago.**
  1. El chofer registra un cobro por cada moneda y medio de pago.
- **4A. Falta lo recibido, la moneda o el medio de pago, lo recibido no es mayor que
  cero, o falta el motivo de un cobro no realizado.**
  1. La tablet indica el dato y no guarda.
  2. Vuelve al paso 3, o al paso 2 de 2A.
- **5A. El cobro está mal registrado.**
  1. El chofer lo anula (CU-05.10) y registra el correcto.
  2. La manager puede corregir el cobro desde la oficina (CU-07.06).
- **7A. La manager corrige el cobro desde la oficina (CU-07.06).**
  1. La corrección baja a la tablet con la sincronización (CU-05.13), sin la cotización
     ni cuánto cubre.
  2. La tablet muestra el cobro con los datos corregidos. El cobro sigue fuera de lo que
     falta registrar.
  3. La corrección no pasa el cobro a otra reserva ni a otro chofer. Si el cobro es de
     otra reserva, la manager lo anula y lo registra de nuevo (CU-07.06, 3B). La
     anulación baja a la tablet y el cobro vuelve a lo que falta registrar (CU-05.10,
     3B).
- **7B. La moneda del cobro y la de la reserva forman un par sin ARS.**
  1. No hay cotización vigente de ese par (CU-07.04). El servidor guarda el cobro sin
     cuánto cubre y queda señalado (CU-07.03, 4A).
  2. La manager carga la cotización al corregirlo (CU-07.06). La tablet no muestra la
     marca.

**Datos en la tablet.** Todo monto lleva su moneda (R10). El monto a cobrar lo ve solo el
chofer asignado, y solo en las reservas que cobra el chofer. Lo recibido lo ve solo el
chofer asignado. Otro chofer no los ve, y al cerrarse el turno no quedan en pantalla
(R13). Las correcciones de los cobros del chofer bajan a la tablet. Las cotizaciones no
bajan. La tablet no muestra equivalencias ni cotizaciones. En la web, la manager y
Dirección ven el cobro con su moneda, cuánto cubre en la moneda de la reserva y la
cotización usada (CU-04.12).

**Relaciones.**

- Este caso extiende CU-05.03 (6) y CU-05.10 (3E).
- CU-05.10 extiende este caso (5A).
- CU-07.06 extiende este caso (\*A, 5A, 7A y 7B).

## CU-05.09. Registrar una incidencia

| Campo | Contenido |
|---|---|
| Código | CU-05.09 |
| Nombre | Registrar una incidencia |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF5.16 |
| Restricciones | R1, R3, R6, R9, R18, R22 |

**Precondición.** El chofer tomó turno en la tablet. El servicio es suyo, está en la
tablet y no está cancelado.

**Postcondición.** Queda un hecho de incidencia del servicio con su tipo y, si la tiene,
su descripción, registrado por el chofer, con la hora de la tablet, guardado en la
tablet. El estado del servicio se deriva de sus hechos. Las reservas y las asignaciones no
cambian (R6).

**Escenario principal.**

1. En su servicio, el chofer pide registrar una incidencia.
2. El chofer elige el tipo de incidencia de una lista configurable (CU-10.04) y puede
   agregar una descripción (RNF12).
3. Con el vehículo detenido, el chofer confirma con un toque (R22).
4. La tablet guarda la incidencia al momento, con un identificador único, la hora y el
   chofer del turno.
5. La incidencia sube con la sincronización (CU-05.13). La manager la ve en los hechos del
   servicio (CU-04.12). No genera aviso.

**Extensiones.**

- **\*A. Sin señal.**
  1. La incidencia queda guardada en la tablet y sube cuando vuelve la señal (RF5.20).
- **\*B. La tablet se apaga.**
  1. Antes del paso 4, no queda ninguna incidencia. Al encender, la aplicación se abre
     sola (RF5.24) y el chofer vuelve a cargarla desde el paso 1.
  2. Después del paso 4, la incidencia ya quedó guardada.
- **2A. Falta el tipo de incidencia.**
  1. La tablet lo indica y no guarda.
  2. Vuelve al paso 2.
- **5A. La incidencia necesita una respuesta urgente de la oficina.**
  1. El chofer llama a la oficina por teléfono (R18).
- **5B. La incidencia está mal registrada.**
  1. El chofer la anula (CU-05.10).

**Relaciones.**

- Este caso extiende CU-05.03 (6) y CU-05.10 (3E).
- CU-05.10 extiende este caso (5B).

## CU-05.10. Anular un hecho

| Campo | Contenido |
|---|---|
| Código | CU-05.10 |
| Nombre | Anular un hecho |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF5.17 |
| Restricciones | R1, R3, R6, R8, R9, R13, R22 |

**Precondición.** El chofer tomó turno en la tablet. El servicio es suyo y está en la
tablet.

**Postcondición.** Queda un hecho de anulación vinculado al original, registrado por el
chofer, con la hora de la tablet, guardado en la tablet. El original se conserva (R9). Lo
que falta registrar, las paradas visitadas y el estado del servicio se derivan sin el
hecho anulado. Las reservas y las asignaciones no cambian (R6).

**Escenario principal.**

1. El chofer abre los hechos de su servicio (CU-05.01 o CU-05.03).
2. La tablet muestra los hechos, cada uno con su tipo, la parada o la reserva a la que se
   refiere, la hora en que pasó y quién lo registró.
3. El chofer elige un hecho que registró él, o una llegada automática, y pide anularlo.
4. La tablet muestra el hecho y pide confirmar.
5. Con el vehículo detenido, el chofer confirma con un toque (R22).
6. La tablet guarda la anulación al momento, con un identificador único, la hora, el
   chofer del turno y el vínculo al hecho original.
7. La tablet muestra el hecho como anulado y actualiza las paradas visitadas y lo que
   falta registrar.
8. La anulación sube con la sincronización (CU-05.13).

**Extensiones.**

- **\*A. Sin señal.**
  1. La anulación queda guardada en la tablet y sube cuando vuelve la señal (RF5.20).
  2. Si el hecho original todavía no subió, suben los dos y el servidor conserva los dos
     (R9).
- **\*B. La tablet se apaga.**
  1. Antes del paso 6, el hecho sigue sin anular. Al encender, la aplicación se abre sola
     (RF5.24) y el chofer vuelve al paso 1.
  2. Después del paso 6, la anulación ya quedó guardada.
- **3A. El hecho es una llegada automática mal detectada (R8).**
  1. La parada vuelve a figurar sin visitar y su llegada vuelve a lo que falta registrar.
- **3B. El hecho es un cobro.**
  1. El cobro sale del estado de cobro de la reserva, que calcula el servidor, y vuelve a
     lo que falta registrar.
  2. La manager corrige un cobro desde la oficina (CU-07.06). La corrección de un cobro
     del chofer baja a la tablet, sin la cotización ni cuánto cubre (CU-05.08, 7A).
- **3C. El hecho lo registró la oficina u otro chofer.**
  1. La tablet no ofrece anularlo. Si está mal, lo anula la manager desde la web
     (CU-04.13).
- **3D. El hecho es una anulación.**
  1. La tablet no ofrece anularla. Una anulación no se anula. El chofer registra el hecho
     de nuevo (3E).
- **3E. El chofer quiere corregir el hecho.**
  1. Después de anularlo, registra el correcto con CU-05.05 a CU-05.09.
- **5A. El chofer desiste.**
  1. Nada cambia.
- **6A. La oficina anuló el mismo hecho.**
  1. Quedan las dos anulaciones (R9). El hecho queda anulado.

**Datos en la tablet.** La lista de hechos sigue las reglas de CU-05.01. El monto a cobrar
lo ve solo el chofer asignado, cuando cobra esa reserva. Lo recibido en un cobro lo ve
solo el chofer asignado (R13).

**Relaciones.**

- Este caso extiende CU-05.03 (6), CU-05.04 (3A y 3B), CU-05.05 (1A y 2A), CU-05.06 (2C y
  3A), CU-05.07 (2A y 3A), CU-05.08 (5A) y CU-05.09 (5B).
- CU-05.05 a CU-05.09 extienden este caso (3E).
- CU-07.06 extiende este caso (3B).

## CU-05.11. Abrir la navegación a la próxima parada

| Campo | Contenido |
|---|---|
| Código | CU-05.11 |
| Nombre | Abrir la navegación a la próxima parada |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF5.18 |
| Restricciones | R1, R3, R16, R22 |

**Precondición.** El chofer tomó turno en la tablet. El servicio es suyo y está en la
tablet.

**Postcondición.** La aplicación de mapas de la tablet queda abierta con la navegación
hacia la parada. En Transferer no cambia nada.

**Escenario principal.**

1. En su servicio (CU-05.03), la tablet muestra la próxima parada, la primera en orden sin
   llegada registrada.
2. Con el vehículo detenido, el chofer toca navegar (R22).
3. La tablet abre la aplicación de mapas con la ubicación del lugar de la parada como
   destino (R16).
4. El chofer vuelve a Transferer cuando quiere. El turno, las posiciones y la detección de
   llegadas siguen mientras tanto (CU-06.01, CU-05.04).

**Extensiones.**

- **\*A. Sin señal.**
  1. Transferer sigue mostrando su mapa con la zona guardada (CU-05.03).
- **\*B. La tablet se apaga.**
  1. El caso no registra nada. No se pierde nada.
  2. Al encender, se abre Transferer (RF5.24). El chofer vuelve a abrir la navegación si
     la necesita.
- **1A. No quedan paradas sin llegada.**
  1. La tablet no ofrece navegar a la próxima parada.
- **1B. El chofer quiere navegar a otra parada del servicio.**
  1. La elige y sigue en el paso 2 con esa parada, sin advertencias.
- **3A. La tablet no tiene una aplicación de mapas.**
  1. La tablet lo informa.

**Relaciones.**

- Este caso extiende CU-05.03 (6).

## CU-05.12. Llamar al contacto de una reserva

| Campo | Contenido |
|---|---|
| Código | CU-05.12 |
| Nombre | Llamar al contacto de una reserva |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF5.19 |
| Restricciones | R1, R2, R3, R13, R18, R22 |

**Precondición.** El chofer tomó turno en la tablet. El servicio está en la tablet.

**Postcondición.** La llamada al contacto queda iniciada fuera de Transferer. En
Transferer no cambia nada.

**Escenario principal.**

1. En el detalle de una reserva de su servicio, la tablet muestra el contacto con su
   nombre y su teléfono.
2. Con el vehículo detenido, el chofer toca llamar (R22).
3. La tablet inicia la llamada de voz al teléfono del contacto, con el altavoz (R2).
4. La llamada sigue fuera de Transferer. No se registra ningún hecho.

**Extensiones.**

- **\*A. Sin señal.**
  1. La llamada no sale.
  2. La tablet sigue mostrando el teléfono del contacto (RF5.20).
- **\*B. La tablet se apaga.**
  1. El caso no registra nada. No se pierde nada.
  2. Al encender, la aplicación se abre sola (RF5.24) y el chofer vuelve al paso 1.
- **1A. La reserva no tiene contacto.**
  1. La tablet lo informa y no ofrece llamar.
- **1B. La reserva es de un servicio ajeno.**
  1. El resumen no muestra el contacto (R13) y no ofrece llamar.

**Datos en la tablet.** El teléfono del contacto lo ve solo el chofer asignado. Se
borra de los días terminados (CU-05.14).

**Relaciones.**

- Este caso extiende CU-05.01 (8A), CU-05.03 (6) y CU-05.06 (1D).

## CU-05.13. Sincronizar la tablet

| Campo | Contenido |
|---|---|
| Código | CU-05.13 |
| Nombre | Sincronizar la tablet |
| Actor | Sistema (tablet) |
| Nivel | Completo |
| Requisitos | RF5.21, RF5.22, RF5.25 |
| Restricciones | R1, R2, R3, R5, R6, R7, R9, R13, R18, R20, R23, R25 |

**Precondición.** La tablet fue registrada con su credencial (CU-01.09) y está asociada a
un vehículo (CU-01.10).

**Postcondición.** El servidor tiene, sin duplicados, los hechos, las confirmaciones de
versión y las posiciones registrados en la tablet, cada uno con la hora en que pasó y la
hora de llegada (RNF3). La tablet tiene la última versión publicada del día en curso y, si
está publicado, del siguiente, la marca de revisión de cada servicio, los cambios de los
servicios iniciados o finalizados (CU-03.02, 5C), los hechos que registró la oficina,
las correcciones de los cobros del chofer, los parámetros y las listas que usa
(CU-10.04), los choferes activos con su PIN como resumen, los PIN restablecidos, los
choferes desactivados y el vehículo asociado a la tablet. El servidor sabe qué versión
recibió la tablet y cuándo (CU-04.11). La tablet muestra cuántos hechos faltan enviar y
la hora de esta sincronización (RF5.21).

**Escenario principal.**

1. La tablet tiene señal y llega al servidor por la red privada, con su credencial (R23,
   R25). Corre en segundo plano, con o sin chofer en turno.
2. La tablet envía los hechos, las confirmaciones de versión y las posiciones que el
   servidor todavía no confirmó, cada uno con su identificador único.
3. El servidor guarda cada uno con la hora de llegada, ignora los que ya tenía y confirma
   lo recibido (RNF2).
4. La tablet marca como enviado lo confirmado y actualiza cuántos hechos faltan enviar.
5. La tablet baja la última versión publicada del día en curso y, si está publicado, la
   del siguiente, con el detalle de todos los servicios (RF5.22). Baja también la marca de
   revisión de cada servicio, los cambios de los servicios iniciados o finalizados
   (CU-03.02, 5C), los hechos que registró la oficina y las correcciones de los cobros
   del chofer, y los parámetros y las listas que usa la tablet (CU-10.04). Baja también
   los choferes activos con su PIN como resumen, los PIN restablecidos, los choferes
   desactivados y el vehículo asociado a la tablet (CU-01.07, CU-01.10, CU-01.13).
6. La tablet informa al servidor la versión que recibió.
7. La tablet guarda la hora de la sincronización y la muestra con la cantidad de hechos
   que faltan enviar (RF5.21).
8. Mientras hay señal, la tablet repite la sincronización. Un hecho nuevo se envía
   apenas hay señal y llega al servidor en menos de un minuto (RNF2). Sin nada que
   enviar, la tablet repite cada 30 segundos con un chofer en turno, y con un intervalo
   más largo fuera del turno (valor de la instalación). Cada sincronización es un solo
   pedido: envía lo pendiente (paso 2) y recibe lo nuevo (paso 5).
9. Cuando el servidor confirma una copia nocturna posterior al envío, la tablet descarta
   los hechos y las posiciones enviados antes de esa copia (RF5.25).

**Extensiones.**

- **\*A. Sin señal, o el servidor no responde.**
  1. La tablet sigue trabajando con lo que tiene (RNF7). Lo registrado queda en la tablet.
  2. La tablet muestra cuántos hechos faltan enviar y la hora de la última sincronización
     (RF5.21). Vuelve a intentar cuando hay señal.
- **\*B. La tablet se apaga en medio de la sincronización.**
  1. Al encender, la aplicación se abre sola (RF5.24) y retoma la sincronización donde
     quedó (R3).
  2. Lo que el servidor no confirmó se vuelve a enviar. El servidor ignora lo que ya
     tenía.
  3. La tablet sigue con la versión anterior hasta tener completa la nueva.
- **1A. La credencial de la tablet está revocada.**
  1. El servidor la rechaza. La tablet sigue sin sincronizar.
  2. La tablet borra los nombres de referencia y los datos de pasajeros y contactos, y
     conserva los hechos sin enviar (CU-05.14).
  3. La manager ve que la tablet no sincroniza (CU-04.11).
- **1B. Un chofer toma turno en la tablet (CU-01.14).**
  1. La tablet baja también los hechos y las confirmaciones del día de los servicios de
     ese chofer, registrados en otras tablets.
  2. Sin señal, los baja en la próxima sincronización.
- **3A. Sube un cobro.**
  1. El servidor calcula cuánto cubre en la moneda de la reserva, con la cotización
     vigente a la hora del cobro según la tablet (CU-07.03). En un par sin ARS, el cobro
     queda señalado (CU-05.08, 7B).
- **3B. Un hecho se refiere a un servicio que el chofer perdió, que se canceló o que
  cambió después.**
  1. El servidor lo guarda y se lo muestra a la manager en los hechos del servicio
     (CU-04.12). Las reservas y las asignaciones no cambian (R6).
  2. Si el servicio cambió o pasó a otro chofer, en una versión posterior o con el
     servicio iniciado (CU-04.06, 2A), el hecho cuenta sobre el servicio actual, con su
     hora. El estado del servicio se deriva con él.
  3. Si el servicio se canceló, sigue cancelado. El hecho se guarda y se ve, sin cambiar
     su estado (CU-04.10, 4E).
  4. Si después otro chofer tomó turno en el vehículo (CU-01.14, 9B), el hecho cuenta con
     su hora. Si está mal registrado, la manager lo anula (CU-04.13, 3D).
- **3C. Un hecho repite uno que registró la oficina.**
  1. Quedan los dos (R9). El chofer anula el suyo (CU-05.10), o la manager anula uno de
     los dos desde la web (CU-04.13).
- **5A. Llega una versión que un chofer tiene que confirmar.**
  1. Es la primera de un día o cambia, suma o saca servicios de ese chofer.
  2. La tablet muestra la notificación al chofer del turno, si es él (CU-05.02).
- **5B. Llega o se va la marca de revisión de un servicio.**
  1. Baja sin publicación y sin cambiar el contenido del servicio (RF5.26).
  2. La hoja de ruta la muestra o la saca (CU-05.01). No genera notificación.
- **5C. Bajan hechos de la oficina.**
  1. La tablet los suma a los del servicio. Guarda la hora que indicó la manager y la
     hora del registro, y muestra la primera (RNF3). Cuentan en lo que falta registrar
     (CU-05.03).
  2. Una anulación de la oficina deja el hecho anulado en la tablet.
  3. La corrección de un cobro del chofer (CU-07.06) baja sin la cotización ni cuánto
     cubre. La tablet muestra el cobro con los datos corregidos (CU-05.08, 7A).
- **5D. El día siguiente no está publicado.**
  1. La tablet no baja nada de ese día. Lo baja en una sincronización posterior a su
     publicación.
- **5E. Cambió la fecha.**
  1. El día siguiente pasa a ser el día en curso (RF5.22).
  2. Hasta el cierre automático de los turnos de la madrugada siguiente, la tablet sigue
     mostrando el día anterior y deja registrar sus hechos. Con ese cierre, el día queda
     terminado (CU-05.14).
- **5F. Baja el cambio de un servicio iniciado o finalizado (CU-03.02, 5C).**
  1. Baja sin publicación y sin versión nueva. No cuenta en la recepción de versiones
     (CU-04.11). Bajan igual los cambios pendientes de un servicio que se inicia, salvo
     una cancelación pendiente (CU-04.10, 4E).
  2. La tablet guarda el servicio con los datos nuevos. Con el servicio iniciado, o si
     el cambio lo vuelve a iniciado, muestra la notificación de servicio modificado al
     chofer asignado. Con el servicio finalizado, no la muestra (CU-05.01, 3E).
  3. Si el servicio pasó a otro chofer, la tablet donde ese chofer tiene el turno abierto
     baja también los hechos del servicio registrados en otras tablets, como en 1B.
  4. Si el servicio es de un día terminado, no baja (CU-03.02, 5H; CU-05.14).
- **9A. El servidor se restauró desde una copia.**
  1. La tablet vuelve a enviar lo que conserva. El servidor ignora lo que ya tenía
     (RNF8).

**Datos en la tablet.** La tablet guarda el detalle de todos los servicios, con montos,
nombres de referencia y datos de pasajeros y contactos, y a cada chofer le muestra solo lo
que le corresponde (R13). Las cotizaciones no bajan. Con la credencial revocada, borra
los nombres de referencia y los datos de pasajeros y contactos (RF5.23). Las posiciones
existen solo durante el turno (R7). Lo grande, el mapa y las actualizaciones de Android,
no baja con este caso (R2).

**Relaciones.**

- Este caso incluye CU-07.03 (3A).
- CU-05.02 extiende este caso (5A).
- CU-05.01 extiende este caso (5F).
- CU-05.14 extiende este caso (1A).

## CU-05.14. Borrar los datos de los días terminados

| Campo | Contenido |
|---|---|
| Código | CU-05.14 |
| Nombre | Borrar los datos de los días terminados |
| Actor | Sistema (tablet) |
| Nivel | Completo |
| Requisitos | RF5.23 |
| Restricciones | R1, R3, R5, R13 |

**Precondición.** La tablet tiene un día terminado. El día termina con el cierre
automático de los turnos de la madrugada siguiente (CU-01.16). O la credencial de la
tablet fue revocada (CU-05.13).

**Postcondición.** La tablet no guarda nombres de referencia ni datos de pasajeros y
contactos de ese día. Conserva los hechos y las posiciones enviados hasta que el servidor
confirma una copia nocturna posterior (CU-05.13, RF5.25). El día terminado no se muestra.

**Escenario principal.**

1. Llega la hora del cierre automático de los turnos de la madrugada siguiente
   (CU-01.16). El día queda terminado y deja de mostrarse.
2. La tablet verifica que el servidor confirmó todos los hechos de ese día.
3. La tablet borra los nombres de referencia y los datos de pasajeros y contactos de ese
   día.
4. La tablet conserva los hechos y las posiciones de ese día hasta la copia nocturna
   confirmada (CU-05.13, paso 9).

**Extensiones.**

- **\*A. Sin señal.**
  1. Si quedan hechos sin enviar, la tablet no borra nada todavía (2A).
  2. Los datos no se muestran a ningún chofer. El día terminado no se muestra (R13).
- **\*B. La tablet se apaga.**
  1. Al encender, la aplicación se abre sola (RF5.24) y la tablet vuelve al paso 2 con
     cada día terminado que tiene guardado.
  2. Un borrado interrumpido sigue hasta completarse.
- **1A. La credencial de la tablet fue revocada.**
  1. La tablet borra los nombres de referencia y los datos de pasajeros y contactos de
     todos los días que tiene, sin esperar el envío de los hechos (RF5.23).
  2. Conserva los hechos sin enviar.
- **1B. La tablet tuvo varios turnos en el día.**
  1. El día no termina con el cierre de ninguno de esos turnos (CU-01.15, CU-01.14). Sigue
     en el paso 1.
- **1C. La tablet no tuvo turnos en el día.**
  1. El día termina igual, a la misma hora.
- **1D. Al cierre automático hay un turno abierto.**
  1. El cierre automático lo cierra (CU-01.16) y el día termina.
- **2A. Quedan hechos de ese día sin enviar.**
  1. La tablet espera. Vuelve al paso 2 después de cada sincronización (CU-05.13).
  2. La manager ve la última sincronización de la tablet (CU-04.11).
- **2B. La tablet tiene varios días terminados.**
  1. La tablet sigue los pasos 2 a 4 con cada uno.

**Datos en la tablet.** Los hechos y las posiciones que se conservan no llevan nombres de
referencia ni datos de pasajeros y contactos (R13, RNF11).

**Relaciones.**

- CU-01.16 incluye este caso (5).
- Este caso extiende CU-05.13 (1A).
