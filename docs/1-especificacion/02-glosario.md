# Definiciones, siglas y abreviaturas

Estos términos tienen un significado exacto en la documentación y en el código, y no se
usan como sinónimos. Ante una duda de vocabulario, este archivo manda.

## Siglas

| Sigla | Significado |
|---|---|
| **ARCA** | Agencia de Recaudación y Control Aduanero (ex AFIP), organismo de facturación electrónica en Argentina |
| **ARS / CLP / USD** | Peso argentino, peso chileno, dólar estadounidense (ISO 4217) |
| **IVA** | Impuesto al valor agregado |
| **Pax** | Pasajeros (uso habitual en turismo) |
| **TC** | *Transfer coordinator*, coordinador que designa la empresa contratante |
| **VTV** | Verificación técnica vehicular |

## Términos del dominio

### Lo comercial

**Reserva.** El compromiso comercial con un solo cliente: quién es, cuántos pasajeros, de
dónde a dónde, cuándo, cuánto paga, en qué moneda y quién cobra. Es lo que entra al
sistema cuando alguien hace un pedido. Lleva un nombre de referencia obligatorio, que la
identifica ante el chofer y la oficina. Se describe con tres ejes independientes entre
sí:

- **Tipo de traslado:** transfer-in, transfer-out, embarque, desembarque, centro
  turístico o interurbano (ver abajo).
- **Modalidad:** *grupal* (contrató el vehículo entero) o *individual* (contrató un
  asiento en un vehículo que puede compartirse con otras reservas). Es un dato
  informativo.
- **Sentido:** ida, vuelta, o ida y vuelta. Sigue siendo una sola reserva en los tres
  casos.

**Parte.** La ida o la vuelta de una reserva. Una reserva de ida o de vuelta tiene una
parte, y una de ida y vuelta, dos. Cada parte tiene su fecha y hora, su vuelo, si lo
lleva, y su cancelación. En una de ida y vuelta, la vuelta va del destino al origen.

**Estado de la reserva.** Se deriva de los servicios que la cubren y de su cancelación.
Los estados y sus reglas se definen en los diagramas de estados.

**Reserva recurrente.** El molde de reservas que se repiten, con el mismo cliente, origen,
destino y horario, en un rango de fechas y días de la semana. Puede tener cualquier
sentido. Genera una reserva por día, que se edita por separado y conserva el vínculo con
el molde. No decide vehículo ni chofer.

**Pasajero.** El detalle de una persona que viaja dentro de una reserva: nombre, apellido,
nacionalidad, documento, teléfono y una observación. Puede tener su propio lugar de
subida o de bajada y su propio vuelo, si difieren de los de la reserva. La carga es
opcional.

**Cliente.** Quien contrata la reserva (agencia, hotel, empresa o particular). Puede tener
sus datos fiscales.

**Contacto.** El guía o TC que la empresa contratante designa para coordinar la búsqueda
de los pasajeros. Es externo, no usa el sistema y se guarda en un catálogo.

**Proveedor.** Empresa o chofer independiente al que se le terceriza un servicio cuando la
flota propia no alcanza. La relación puede ser simétrica. Un proveedor también puede
pedirle a la empresa que le cubra una reserva, y en ese caso actúa como cliente.

**Cobro (expansión de finanzas).** Un pago recibido por una reserva, no necesariamente
el total. Es de una sola reserva. Lo registra el chofer o la oficina, y se atribuye a
quien lo cobró: el chofer o la oficina. Lo que cobra un proveedor lo registra la manager
como cobro de la oficina. Una reserva puede cobrarse en varios cobros, con distintos
medios de pago y monedas. Cada
cobro guarda su moneda y su monto originales y cuánto cubre en la moneda de la reserva,
con una sola cotización, la del par de monedas del cobro y de la reserva. En un cobro del
chofer es la vigente a la hora del cobro. En uno de la oficina, la carga la manager. La
equivalencia la calcula el servidor, también si la reserva es sin cargo. Un cobro sin
cuánto cubre en la moneda actual de la reserva, por falta de cotización o porque la
reserva cambió de moneda, queda señalado y no suma en el estado de cobro hasta
corregirse. La reserva sin cargo muestra sus cobros y no los cuenta en su estado de
cobro. Cambiar el monto o la moneda de la reserva no cambia sus cobros. Un error se
corrige con un registro nuevo vinculado al original, y un cobro mal registrado se anula.
Una corrección no pasa un cobro a otra reserva ni a otro chofer.
Los estados del cobro se definen en los diagramas de estados.

**Estado de cobro (expansión de finanzas).** Lo que una reserva tiene cobrado frente a
su monto, en la moneda de la reserva: cobrada, pendiente, sin monto, sin cargo o
cancelada. Queda cobrada cuando la suma de lo que cubren sus cobros llega al monto o lo
pasa, y pendiente mientras no llega. Una reserva que cobra la oficina y no tiene monto
figura como "sin monto", nunca como cobrada ni como pendiente, y puede recibir cobros.
Una reserva sin cargo figura como "sin cargo". Una reserva cancelada figura como
"cancelada", conserva sus cobros y nunca figura como pendiente. Lo calcula el servidor.

**Cotización (expansión de finanzas).** El valor oficial de una moneda en otra, para un
par de monedas de la operación. El sistema guarda cada mañana la última que publicó el
BCRA de cada par con ARS, que queda vigente desde ese momento. Un par sin ARS no tiene
cotización vigente. La manager la carga en cada cobro de la oficina y al corregir un
cobro del chofer. En los pares con ARS, la manager puede fijar la del día. En cualquier
par, puede corregir la de un cobro.

**Agenda.** Un archivo que genera el sistema para que la manager lo comparta con los
choferes por fuera del sistema. La agenda del día tiene todos los servicios. La agenda de
un chofer tiene sus servicios. Las dos llevan todos los datos (R13).

### Lo operativo

**Servicio.** El movimiento físico de un vehículo, con su chofer (o un proveedor), una
ventana horaria y un itinerario de paradas. Agrupa una o varias reservas. Es lo que se
asigna, lo que se terceriza y lo que ve el chofer. El chofer asignado registra sus
hechos. Los demás choferes lo ven sin registrar nada.

**Servicio iniciado.** Un servicio en estado iniciado. Se inicia con su primer hecho,
incluida la llegada automática, y sigue iniciado hasta que queda finalizado. Si subieron
pasajeros se ve en el avance de su itinerario.

**Viaje vacío.** El recorrido de un vehículo desde la última detención antes de salir
hacia la primera parada de un servicio hasta esa parada.

**Regreso.** El recorrido de un vehículo desde la última parada de un servicio hasta la
primera detención después de salir de ella.

**Detención.** Un período en que las posiciones del vehículo no salen del radio de
movimiento. Corta el viaje vacío y el regreso cuando dura al menos el tiempo de la
llegada automática.

**Reparto de una reserva.** Cuando un grupo no entra en un solo vehículo, una misma
reserva se reparte entre varios servicios, indicando cuántos pasajeros van en cada uno,
opcionalmente cuáles y, si cobra el chofer, cuánto cobra el de cada servicio.

**Parada.** Un punto ordenado del itinerario de un servicio, donde suben o bajan pasajeros
de una o más reservas. Cada pasajero sube o baja en la parada del lugar de su reserva o,
si lo tiene, del suyo propio. Comparten una parada de subida solo los pasajeros que suben
en el mismo lugar y a la misma hora. Comparten una parada de bajada los que bajan en el
mismo lugar. Una subida y una bajada en el mismo lugar van en paradas distintas.

**Lugar.** Un punto conocido de la operación (aeropuerto, muelle, hotel, centro de esquí,
ciudad) con su país y su ubicación en el mapa. Se guarda en un catálogo. Una reserva con
origen o destino en un lugar de Chile cruza la frontera.

**Hecho del servicio (evento).** El registro de algo que pasó (llegó a una parada,
subieron los pasajeros, no se presentaron, entregó, hubo una incidencia, se anuló un
hecho anterior). Lo registra el chofer, la manager en su lugar o, en la
llegada a una parada, la tablet sola. Nunca se modifica ni se borra. Un error se corrige
registrando un hecho nuevo.

**Lo que falta registrar.** En un servicio, las llegadas a las paradas, los pasajeros a
bordo o las ausencias y las entregas de las reservas que todavía no tienen un hecho
vigente.

**Estado del servicio.** Borrador, planificado, publicado, iniciado, finalizado o
cancelado. No se escribe a mano. Se deriva de las acciones de la manager (armar, asignar,
tercerizar, publicar, revertir, cancelar) y de los hechos vigentes del servicio. Las
reglas se definen en los diagramas de estados.

**Servicio en conflicto.** Un servicio que usa un vehículo no disponible, supera la
capacidad porque bajó la del vehículo, queda sin reservas, tiene un reparto del monto
que dejó de corresponder, rompe RF4.10 por una reversión, o se inició con su
cancelación o la de una de sus reservas pendiente de publicar. Un cambio de la manager
en un servicio, en su asignación o en una de sus reservas que incumple RF4.10 no se
guarda. Un servicio que queda sin reservas se guarda y queda en conflicto, para que la
manager lo cancele o le sume otra. Bajar la capacidad de un vehículo con servicios que
la superan se guarda y los deja en conflicto, para reasignar. En un servicio en
conflicto se controla solo lo que el cambio cambia. Marcar un vehículo como no
disponible se guarda siempre y deja en conflicto sus servicios, para reasignar. Es una
marca que se suma al estado del servicio. El servicio conserva su vehículo, su chofer y
sus reservas, se destaca en el despacho y no se publica hasta que se resuelve.

**Servicio con cobros pendientes (expansión de finanzas).** Un servicio finalizado con
alguna reserva que cobra su chofer con estado de cobro pendiente. Es un indicador que se
deriva del estado de cobro de esas reservas y se va solo cuando ninguna queda pendiente.
Se ve en el calendario y en el detalle del servicio. El estado del servicio no cambia.

**Publicación.** El acto de la manager de cerrar el día. Genera una versión numerada de la
hoja de ruta que baja a las tablets. Después, los cambios se publican o se revierten por
servicio. Cada publicación genera una versión nueva que actualiza solo los servicios
afectados, y se le notifica al chofer de cada uno. La marca de servicio en revisión por la
oficina baja con la sincronización, sin publicación. Los cambios de un servicio iniciado
o finalizado no se publican. Bajan a la tablet con la sincronización. En un servicio
iniciado, se le notifica al chofer asignado. En uno finalizado, bajan sin notificación,
salvo que lo vuelvan a iniciado. Los cambios pendientes de un servicio que se inicia
bajan como los de un iniciado, salvo una cancelación pendiente. Los cambios de un día
terminado no se publican, no bajan a la tablet y no se le notifican al chofer.

**Cambio pendiente.** Un cambio de la manager en un servicio publicado o en sus reservas,
el armado de un servicio después de publicar el día, o el arreglo de un servicio que
quedó afuera de la publicación por un conflicto o por faltarle vehículo o chofer, que
todavía no se publicó ni se revirtió. Se publica o se revierte por servicio, con todos
los cambios del servicio. Los servicios que toca un mismo cambio de una reserva van
juntos. La cancelación de una reserva solo se publica. Un cambio de un servicio iniciado
o finalizado, o de un día terminado, no queda pendiente. Los cambios pendientes de un día
que termina quedan guardados como están, sin publicarse ni bajar a la tablet.

**Hoja de ruta.** Los servicios de toda la empresa para un día, en orden, con paradas,
pasajeros y contactos. Es lo que se publica y lo que se exporta. En la tablet, el chofer
ve el detalle de todos los servicios, con montos y datos de pasajeros y contactos. Ve el
día en curso y, una vez publicado, el siguiente.

**Jornada.** El día de trabajo de la operación. Termina a la hora estimada de fin del
último servicio no cancelado del día, más un margen configurable.

**Día en curso.** El día de la operación que está transcurriendo. Para el servidor va
hasta el cierre automático de los turnos de la madrugada siguiente. En la tablet, el día
siguiente pasa a ser el día en curso al cambiar la fecha, y el anterior se sigue
mostrando hasta ese cierre.

**Día terminado.** Un día de la operación después del cierre automático de los turnos de
la madrugada siguiente, para el servidor y para la tablet.

**Turno.** El período en que un chofer está a cargo de un vehículo, desde que se
identifica en la tablet hasta que cierra el turno, otro chofer toma turno en la misma
tablet (cierre por otro chofer) o el sistema lo cierra a la hora configurable (cierre
automático). Los hechos que registra y las posiciones GPS se atribuyen al chofer del
turno. Un turno con cierre automático cuenta hasta lo que ocurra más tarde entre el último
hecho y el último movimiento del vehículo.

**Horas trabajadas.** El tiempo de los turnos de un chofer en un período.

**Posición.** Un punto GPS del vehículo con su hora, registrado por la tablet con una
frecuencia configurable durante el turno. Las posiciones forman el *recorrido*.

**Aviso.** Una señal del sistema a la manager o al administrador, calculada a partir de
horarios, posiciones, hechos de la operación o fallas del sistema (no llegó a una parada a
horario, detenido fuera de una parada, un chofer tomó turno en otro vehículo o en uno con
servicios de otro chofer, un servicio publicado o iniciado al terminar la jornada, falló
una tarea automática). Nunca cambia reservas, asignaciones, servicios ni sus estados.

**Tarea automática.** Un proceso que el servidor corre solo: copias, vigilancia de los
servicios del día, reducción de recorridos, actualizaciones y renovación de certificados.

**Ocupación de la flota.** La parte del tiempo y de los asientos de cada vehículo usada en
servicios en un período.

**Horas de uso.** El tiempo de un servicio, desde el inicio de su viaje vacío hasta el fin
de su regreso, lo mismo que sus kilómetros. Las de un vehículo en un período son la suma
de las de sus servicios.

**Vehículo.** Un vehículo de la flota propia, con su patente, que no se repite, su
categoría, de una lista configurable, y su capacidad en pasajeros, sin contar al chofer.
Puede tener períodos no disponibles, cada uno entre dos fechas y horas.

**Vehículo habitual.** El vehículo que el sistema propone al asignar a un chofer. Es un
dato del chofer. La manager lo cambia.

**Odómetro.** El contador de kilómetros del vehículo. La manager registra sus lecturas,
que no cambian los kilómetros calculados de los servicios.

**Advertencia.** Un dato que falta o no cierra, que el sistema le señala a la manager
mientras carga o modifica algo. Nunca impide la acción.

**Señalado.** Un dato que no cierra, que figura con su advertencia y no cuenta en los
cálculos. La marca se deriva de los datos y se va cuando la manager lo corrige.

### Tipos de traslado

**Transfer-in.** Del aeropuerto al alojamiento. Lleva el número y la hora del vuelo.

**Transfer-out.** Del alojamiento al aeropuerto. Lleva el número y la hora del vuelo.

**Embarque.** Del alojamiento o del aeropuerto al muelle, para pasajeros que suben a un
crucero. Lleva el nombre y la hora del barco y, si sale del aeropuerto, el número y la
hora del vuelo.

**Desembarque.** Del muelle al alojamiento o al aeropuerto, para pasajeros que bajan de un
crucero. Lleva el nombre y la hora del barco y, si va al aeropuerto, el número y la hora
del vuelo.

**Centro turístico.** A un destino turístico recurrente de la zona de operación.

**Interurbano.** Viaje entre ciudades. Puede cruzar una frontera.

### Trampa de vocabulario

En el habla de la empresa, "servicio" a veces significa lo que acá se llama reserva. En
Transferer, **servicio es siempre el movimiento del vehículo**. La categoría de una
reserva se llama *tipo de traslado*, nunca "tipo de servicio". La empresa también puede
llamar "regular" a la modalidad individual.

## Términos técnicos

**Sincronización sin conexión.** La tablet trabaja siempre contra su almacenamiento local.
Cuando hay señal, baja la última versión publicada, la marca de servicio en revisión, los
cambios de los servicios iniciados o finalizados y los hechos que registró la oficina.
Baja también los parámetros y las listas que
usa la tablet, los choferes activos con su PIN como resumen, los PIN restablecidos, los
choferes desactivados y el vehículo asociado a la tablet. Al tomar turno, baja también
los hechos y las confirmaciones del día de los servicios del chofer, y lo mismo cuando un
servicio iniciado pasa a ese chofer. Sube los hechos, las posiciones y las confirmaciones
de versión registrados mientras no había conexión.

**Idempotencia.** Propiedad por la que reenviar el mismo dato no lo duplica. Cada hecho y
cada posición nace en la tablet con un identificador único (UUID), y el servidor ignora el
que ya recibió.

**Registro de solo agregado (*append-only*).** Tabla en la que solo se insertan filas, que
después no se modifican ni se borran. Lo garantiza la base de datos, además del código.

**Monolito modular.** Una sola aplicación desplegable, dividida en módulos con fronteras
internas estrictas y dependencias en una sola dirección, verificadas automáticamente.

**Vertical slice.** Una unidad de trabajo que atraviesa todas las capas (modelo, lógica,
interfaz y pruebas) y entrega una funcionalidad completa y usable.
