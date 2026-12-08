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
  asiento en un vehículo que puede compartirse con otras reservas).
- **Sentido:** ida, vuelta, o ida y vuelta. Sigue siendo una sola reserva en los tres
  casos.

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
pedirle a la empresa que le cubra una reserva, y en ese caso actúa como cliente. El
sistema vincula el proveedor con el cliente que corresponde a la misma empresa.

**Cobro.** Un pago recibido por una reserva, no necesariamente el total. Es de una sola
reserva. Lo registra el chofer o la oficina, y se atribuye a quien lo cobró: el chofer, la
oficina o un proveedor. Una reserva puede cobrarse en varios cobros, con distintos medios
de pago y monedas. Cada cobro guarda su moneda y su monto originales y cuánto cubre en la
moneda de la reserva, con una sola cotización, la del par de monedas del cobro y de la
reserva. En un cobro del chofer es la vigente a la hora del cobro. En uno de la oficina o
de un proveedor, la carga la manager. La equivalencia la calcula el servidor, también si
la reserva es sin cargo. Un cobro sin cuánto cubre en la moneda actual de la reserva, por
falta de cotización o porque la reserva cambió de moneda, queda señalado y no suma hasta
corregirse. La reserva sin cargo muestra sus cobros y no los cuenta en su estado de
cobro. Cambiar el monto o la moneda de la reserva no cambia sus cobros. Un error se
corrige con un registro nuevo vinculado al original, y un cobro mal registrado se anula.
Los estados del cobro se definen en los diagramas de estados.

**Estado de cobro.** Lo que una reserva tiene cobrado frente a su monto, en la moneda de
la reserva: cobrada, pendiente, sin monto, sin cargo o cancelada. Queda cobrada cuando la
suma de lo que cubren sus cobros llega al monto o lo pasa, y pendiente mientras no llega.
Una reserva que cobra la oficina y no tiene monto figura como "sin monto", nunca como
cobrada ni como pendiente, y puede recibir cobros. Una reserva sin cargo figura como "sin
cargo". Una reserva cancelada figura como "cancelada", conserva sus cobros y nunca figura
como pendiente. Lo calcula el servidor.

**Cotización.** El valor oficial de una moneda en otra, para un par de monedas de la
operación. El sistema guarda cada mañana la última que publicó el BCRA de cada par, que
queda vigente desde ese momento. La manager puede fijar la del día, desactivar la carga
automática o corregir la de un cobro.

**Agenda.** Un archivo que genera el sistema para que la manager lo comparta con los
choferes por fuera del sistema. La agenda del día tiene el resumen de todos los servicios.
La agenda de un chofer tiene el detalle de sus servicios. Lo que lleva cada una lo fija
R13.

### Lo operativo

**Servicio.** El movimiento físico de un vehículo, con su chofer (o un proveedor), una
ventana horaria y un itinerario de paradas. Agrupa una o varias reservas. Es lo que se
asigna, lo que se terceriza y lo que ve el chofer.

**Chofer del servicio.** El chofer a cargo de un servicio en cada momento. Es el chofer
asignado hasta que otro chofer toma turno en la tablet con el servicio iniciado. Desde
ese momento es el chofer de ese turno, y el asignado sigue figurando en el despacho. Un
servicio es propio del chofer del servicio y ajeno para los demás choferes.

**Servicio iniciado.** Un servicio en estado iniciado. Se inicia con su primer hecho,
incluida la llegada automática, y sigue iniciado hasta que queda finalizado. Si subieron
pasajeros se ve en el avance de su itinerario.

**Cambio de chofer en curso.** Otro chofer toma turno en la tablet donde el chofer del
servicio tiene el turno abierto, con el servicio iniciado, y sigue con él en el mismo
vehículo. La asignación no cambia. El chofer nuevo pasa a ser el chofer del servicio. El
anterior lo ve como ajeno y deja de registrar sus hechos.

**Tramo de servicio.** La parte de un servicio que hace un mismo chofer del servicio,
desde el inicio de su viaje vacío, o desde un cambio de chofer en curso, hasta el fin de
su regreso, o hasta el cambio. Un servicio tiene un tramo, o varios si tuvo un cambio de
chofer en curso.

**Viaje vacío.** El recorrido de un vehículo desde la última detención antes de salir
hacia la primera parada de un servicio hasta esa parada.

**Regreso.** El recorrido de un vehículo desde la última parada de un servicio hasta la
primera detención después de salir de ella.

**Detención.** Un período en que las posiciones del vehículo no salen del radio de
movimiento. Corta el viaje vacío y el regreso cuando dura al menos el tiempo de la
llegada automática.

**Reparto de una reserva.** Cuando un grupo no entra en un solo vehículo, una misma
reserva se reparte entre varios servicios, indicando cuántos pasajeros van en cada uno,
opcionalmente cuáles y, si cobra el chofer, cuánto cobra el de cada servicio. Una reserva
grupal no comparte servicio con otras.

**Parada.** Un punto ordenado del itinerario de un servicio, donde suben o bajan pasajeros
de una o más reservas. Cada pasajero sube o baja en la parada del lugar de su reserva o,
si lo tiene, del suyo propio. Comparten una parada de subida solo los pasajeros que suben
en el mismo lugar y a la misma hora. Comparten una parada de bajada los que bajan en el
mismo lugar. Una subida y una bajada en el mismo lugar van en paradas distintas.

**Lugar.** Un punto conocido de la operación (aeropuerto, muelle, hotel, centro de esquí,
ciudad) con su país y su ubicación en el mapa. Se guarda en un catálogo. Una reserva con
origen o destino en un lugar de Chile cruza la frontera.

**Hecho del servicio (evento).** El registro de algo que pasó (llegó a una parada,
subieron los pasajeros, no se presentaron, entregó, cobró, no cobró, hubo una incidencia,
se anuló un hecho anterior). Lo registra el chofer, la manager en su lugar o, en la
llegada a una parada, la tablet sola. Nunca se modifica ni se borra. Un error se corrige
registrando un hecho nuevo.

**Lo que falta registrar.** En un servicio, las llegadas a las paradas, los pasajeros a
bordo o las ausencias, las entregas y los cobros o cobros no realizados de las reservas
que cobra el chofer que todavía no tienen un hecho vigente.

**Estado del servicio.** Borrador, planificado, publicado, iniciado, finalizado o
cancelado. No se escribe a mano. Se deriva de las acciones de la manager (armar, asignar,
tercerizar, publicar, revertir, cancelar) y de los hechos vigentes del servicio. Las
reglas se definen en los diagramas de estados.

**Servicio con cobros pendientes.** Un servicio finalizado con alguna reserva con estado
de cobro pendiente. Es un indicador que se deriva del estado de cobro de sus reservas y se
va solo cuando ninguna queda pendiente. Se ve en el calendario y en el detalle del
servicio. El estado del servicio no cambia.

**Publicación.** El acto de la manager de cerrar el día. Genera una versión numerada de la
hoja de ruta que baja a las tablets. Después, los cambios se publican o se revierten por
servicio. Cada publicación genera una versión nueva que actualiza solo los servicios
afectados, y se le notifica al chofer de cada uno. La marca de servicio en revisión por la
oficina baja con la sincronización, sin publicación.

**Hoja de ruta.** Los servicios de toda la empresa para un día, en orden, con paradas,
pasajeros y contactos. Es lo que se publica y lo que se exporta. En la tablet, el chofer
ve el detalle de los servicios propios y, solo cuando debe cobrar él, el monto a cobrar.
De los ajenos ve un resumen con horario, lugares, vehículo, chofer del servicio, cantidad
de pasajeros y modalidad. Ve el día en curso y, una vez publicado, el siguiente.

**Jornada.** El día de trabajo de la operación. Termina a la hora estimada de fin del
último servicio no cancelado del día, más un margen configurable.

**Día en curso.** El día de la operación que está transcurriendo. Para el servidor va
hasta el cierre automático de los turnos de la madrugada siguiente. En la tablet, el día
siguiente pasa a ser el día en curso al cambiar la fecha, y el anterior se sigue
mostrando hasta ese cierre.

**Día terminado.** En la tablet, el día queda terminado con el cierre automático de los
turnos de la madrugada siguiente.

**Turno.** El período en que un chofer está a cargo de un vehículo, desde que se
identifica en la tablet hasta que cierra el turno, otro chofer toma turno en la misma
tablet (cierre por otro chofer) o el sistema lo cierra a la hora configurable (cierre
automático). Los hechos que registra y las posiciones GPS se atribuyen al chofer del
turno. Un turno con cierre automático cuenta hasta lo que ocurra más tarde entre el último
hecho y el último movimiento del vehículo.

**Horas trabajadas.** El tiempo de los turnos de un chofer en un período. El tiempo en que
dos turnos del mismo chofer se superponen cuenta una vez.

**Posición.** Un punto GPS del vehículo con su hora, registrado por la tablet con una
frecuencia configurable durante el turno. Las posiciones forman el *recorrido*.

**Aviso.** Una señal del sistema a la manager o al administrador, calculada a partir de
horarios, posiciones, hechos de la operación o fallas del sistema (no llegó a una parada a
horario, detenido fuera de una parada, un chofer tomó turno en otro vehículo o en uno con
servicios de otro chofer, un servicio publicado o iniciado al terminar la jornada, no se
pudo obtener la cotización, falló una tarea automática, se detuvo o volvió a correr la
vigilancia de los servicios del día). Nunca cambia reservas, asignaciones, servicios ni
sus estados.

**Tarea automática.** Un proceso que el servidor corre solo: copias, cotizaciones,
vigilancia de los servicios del día, reducción de recorridos, actualizaciones y
renovación de certificados.

**Ocupación de la flota.** La parte del tiempo y de los asientos de cada vehículo usada en
servicios en un período.

**Horas de uso.** El tiempo de un servicio, desde el inicio de su viaje vacío hasta el fin
de su regreso, lo mismo que sus kilómetros. Las de un vehículo en un período son la suma
de las de los tramos de servicio que recorrió.

**Vehículo.** Un vehículo de la flota propia, con su patente, que no se repite, su
categoría, de una lista configurable, y su capacidad en pasajeros, sin contar al chofer.
Puede estar marcado como no disponible entre dos fechas.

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

**Centro turístico.** A un destino turístico recurrente (centro de esquí, Parque Nacional,
muelle turístico).

**Interurbano.** Viaje entre ciudades, hacia Tolhuin, Río Grande o Punta Arenas (Chile,
con cruce de frontera).

### Trampa de vocabulario

En el habla de la empresa, "servicio" a veces significa lo que acá se llama reserva. En
Transferer, **servicio es siempre el movimiento del vehículo**. La categoría de una
reserva se llama *tipo de traslado*, nunca "tipo de servicio". La empresa también puede
llamar "regular" a la modalidad individual.

## Términos técnicos

**Sincronización sin conexión.** La tablet trabaja siempre contra su almacenamiento local.
Cuando hay señal, baja la última versión publicada, la marca de servicio en revisión, los
hechos que registró la oficina, las correcciones de los cobros del chofer, los cambios de
chofer en curso y el monto, la moneda o el sin cargo cambiados con el servicio iniciado,
cuando el servicio queda finalizado. Baja también los parámetros y las listas que usa la
tablet, los choferes activos con su PIN como resumen, los PIN restablecidos, los choferes
desactivados y el vehículo asociado a la tablet. Al tomar turno, baja también los hechos
y las confirmaciones del día de los servicios del chofer. Sube los hechos, las posiciones
y las confirmaciones de versión registrados mientras no había conexión.

**Idempotencia.** Propiedad por la que reenviar el mismo dato no lo duplica. Cada hecho y
cada posición nace en la tablet con un identificador único (UUID), y el servidor ignora el
que ya recibió.

**Registro de solo agregado (*append-only*).** Tabla en la que solo se insertan filas, que
después no se modifican ni se borran. Lo garantiza la base de datos, además del código.

**Monolito modular.** Una sola aplicación desplegable, dividida en módulos con fronteras
internas estrictas y dependencias en una sola dirección, verificadas automáticamente.

**Vertical slice.** Una unidad de trabajo que atraviesa todas las capas (modelo, lógica,
interfaz y pruebas) y entrega una funcionalidad completa y usable.
