# Definiciones, siglas y abreviaturas

Estos términos tienen un significado exacto en la documentación y en el código, y no se
usan como sinónimos. Ante una duda de vocabulario, este archivo manda.

## Siglas

| Sigla | Significado |
|---|---|
| **ARCA** | Agencia de Recaudación y Control Aduanero (ex AFIP), organismo de facturación electrónica en Argentina |
| **ARS / CLP / USD** | Peso argentino, peso chileno, dólar estadounidense (ISO 4217) |
| **ETA** | Hora estimada de llegada (*estimated time of arrival*) |
| **IVA** | Impuesto al valor agregado |
| **Pax** | Pasajeros (uso habitual en turismo) |
| **TC** | *Transfer coordinator*, coordinador que designa la empresa contratante |
| **VTV** | Verificación técnica vehicular |

## Términos del dominio

### Lo comercial

**Reserva.** El compromiso comercial con un solo cliente: quién es, cuántos pasajeros, de
dónde a dónde, cuándo, cuánto paga, en qué moneda y quién cobra. Es lo que entra al sistema
cuando alguien hace un pedido. Se describe con tres ejes independientes entre sí:

- **Tipo de traslado:** transfer-in, transfer-out, embarque, desembarque, centro
  turístico o interurbano (ver abajo).
- **Modalidad:** *grupal* (contrató el vehículo entero, típico de agencia con grupo
  cerrado) o *individual* (contrató un asiento en un vehículo que puede compartirse con
  otras reservas).
- **Sentido:** ida, vuelta, o ida y vuelta. Sigue siendo una sola reserva en los tres
  casos.

**Reserva recurrente.** El molde de reservas que se repiten, con el mismo cliente, origen y
destino todos los días de un rango (por ejemplo, un esquiador que va al centro de esquí
los diez días de su estadía). Genera una reserva independiente por día. No decide vehículo
ni chofer.

**Pasajero.** El detalle de una persona que viaja dentro de una reserva: nombre, apellido,
nacionalidad, documento y teléfono. La carga es opcional y casi nunca completa; hace falta
para el cruce a Chile o ante un reclamo.

**Cliente.** Quien contrata la reserva (agencia, hotel, empresa o particular). Guarda sus
datos fiscales.

**Contacto.** El guía o TC que la empresa contratante designa para coordinar la búsqueda
de los pasajeros. Es externo, no usa el sistema, y se guarda en un catálogo porque se
repite entre reservas.

**Proveedor.** Empresa o chofer independiente al que se le terceriza un servicio cuando la
flota propia no alcanza. La relación puede ser simétrica. Un proveedor también puede
pedirle a la empresa que le cubra un servicio, y en ese caso actúa como cliente. El
sistema vincula las dos cuentas para calcular un saldo neto.

**Cobro.** Un pago recibido por una reserva, no necesariamente el total. Una reserva puede
cobrarse en varios cobros, con distintos medios de pago, hasta llegar al monto.

**Cotización.** El valor oficial de una moneda extranjera en pesos argentinos para una
fecha. Se usa para consolidar montos en pesos; el monto original nunca se reemplaza.

**Cuenta corriente.** El saldo con un cliente o un proveedor en un período, que surge de
comparar lo facturado o tercerizado con lo cobrado o pagado. Se calcula a partir de las
reservas, los servicios y los cobros, y nunca se carga a mano.

### Lo operativo

**Servicio.** El movimiento físico de un vehículo, con su chofer (o un proveedor), una
ventana horaria y un recorrido. Agrupa una o varias reservas. Es lo que se asigna, lo que
se terceriza y lo que ve el chofer.

**Reparto de una reserva.** Cuando un grupo no entra en un solo vehículo, una misma
reserva se reparte entre varios servicios, indicando cuántos pasajeros van en cada uno.

**Parada.** Un punto ordenado del recorrido de un servicio, donde suben o bajan pasajeros
de una o más reservas.

**Lugar.** Un punto conocido de la operación (aeropuerto, muelle, hotel, centro de esquí,
ciudad) con su ubicación en el mapa. Se guarda en un catálogo para no tipearlo cada vez.

**Hecho del servicio (evento).** El registro de algo que pasó (llegó al punto de
encuentro, subieron los pasajeros, no se presentaron, entregó, cobró, se canceló, hubo una
incidencia). Nunca se modifica ni se borra. Un error se corrige registrando un hecho
nuevo. El estado del servicio se calcula a partir de estos hechos.

**Estado del servicio.** Borrador, planificado, publicado, en espera, en curso, finalizado,
cobrado o cancelado. No se escribe a mano, se deriva de los hechos registrados.

**Publicación.** El acto de la manager de cerrar el día. Genera una versión numerada de la
hoja de ruta que baja a las tablets. Cada cambio posterior requiere una nueva publicación.

**Hoja de ruta.** Lo que ve un chofer para un día: sus servicios, en orden, con paradas,
pasajeros, contactos y, solo cuando debe cobrar él, el monto a cobrar.

**Turno.** El período en que un chofer está a cargo de un vehículo, desde que se
identifica en la tablet hasta que la libera. Los hechos que registra y las posiciones GPS
se atribuyen al chofer del turno.

**Posición.** Un punto GPS del vehículo con su hora, registrado por la tablet cada unos 30
segundos durante el turno. Las posiciones forman el *recorrido*.

**Aviso.** Una sugerencia del sistema a la manager calculada a partir de horarios y
posiciones (no salió a horario, detenido demasiado tiempo, llegando a la parada). Nunca
cambia el estado de un servicio.

### Tipos de traslado

**Transfer-in.** Del aeropuerto al alojamiento. Lleva número de vuelo.

**Transfer-out.** Del alojamiento al aeropuerto.

**Embarque.** Del alojamiento al muelle, para pasajeros que suben a un crucero.

**Desembarque.** Del muelle al alojamiento, para pasajeros que bajan de un crucero.

**Centro turístico.** A un destino turístico recurrente (centro de esquí, Parque Nacional,
muelle turístico). Es el caso típico de servicio compartido, con varias reservas
individuales en el mismo vehículo.

**Interurbano.** Viaje entre ciudades, hacia Tolhuin, Río Grande o Punta Arenas (Chile,
con cruce de frontera).

### Trampa de vocabulario

En el habla de la empresa, "servicio" a veces significa lo que acá se llama reserva
("me pidieron tres servicios para mañana"). En Transferer, **servicio es siempre el
movimiento del vehículo**. Por eso la categoría de una reserva se llama *tipo de traslado*
y nunca "tipo de servicio".

## Términos técnicos

**Sincronización sin conexión.** La tablet trabaja siempre contra su almacenamiento local.
Cuando hay señal, baja la última versión publicada y sube los hechos y posiciones
registrados mientras no había conexión.

**Idempotencia.** Propiedad por la que reenviar el mismo dato no lo duplica. Cada hecho y
cada posición nace en la tablet con un identificador único (UUID), y el servidor ignora el
que ya recibió.

**Registro de solo agregado (*append-only*).** Tabla en la que solo se insertan filas, que
después no se modifican ni se borran. Lo garantiza la base de datos, además del código.

**Monolito modular.** Una sola aplicación desplegable, dividida en módulos con fronteras
internas estrictas y dependencias en una sola dirección, verificadas automáticamente.

**Vertical slice.** Una unidad de trabajo que atraviesa todas las capas (modelo, lógica,
interfaz y pruebas) y entrega una funcionalidad completa y usable.
