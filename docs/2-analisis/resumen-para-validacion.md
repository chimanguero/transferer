# Resumen para validación

Este documento resume qué hace Transferer, módulo por módulo, para que el dueño de la
empresa y la manager confirmen que coincide con cómo trabajan. Reúne también las
decisiones que los afectan y que conviene confirmar antes de programar.

## Cómo usarlo

- **Leé cada sección.** Cada una describe un módulo en el lenguaje de la operación.
- **Marcá lo que no coincide** con cómo trabajan hoy o con cómo quieren trabajar, y anotá
  al margen cómo es en realidad.
- **Respondé "Para confirmar".** Cada pregunta se contesta con sí o no. Si la respuesta es
  no, alcanza con una línea que diga cómo es.
- **Casos raros.** Lo que pasa menos de una vez por mes no lleva una función propia. El
  sistema registra lo que pasó, se lo muestra a la manager y ella lo corrige a mano.
  Varias preguntas buscan confirmar que esos casos son de verdad raros.

## Palabras con un sentido fijo

En la empresa se dice "servicio" al pedido de un cliente. En el sistema, ese pedido se
llama **reserva**: el cliente, cuántos pasajeros, de dónde a dónde, cuándo, cuánto paga y
quién cobra. **Servicio** es siempre el viaje del vehículo, con su chofer, su horario y
sus paradas. Un servicio puede llevar varias reservas, y una reserva grande puede ir
repartida en varios servicios.

Otras palabras que aparecen en el documento:

- **Parada.** Un punto del recorrido de un servicio donde suben o bajan pasajeros.
- **Hecho.** Algo que pasó en el viaje: llegó a la parada, subieron, no se presentaron,
  entregó, cobró, no cobró o hubo una incidencia. Lo registra el chofer en la tablet, la
  manager en su lugar o, en la llegada a la parada, la tablet sola.
- **Hoja de ruta.** Los servicios de un día de toda la empresa. La manager la publica y
  baja a las tablets.
- **Turno.** El tiempo en que un chofer está a cargo de un vehículo, desde que pone su PIN
  en la tablet hasta que lo cierra.
- **Aviso.** Una señal del sistema a la manager por algo que tiene que atender.
- **Advertencia.** Un dato que falta o no cierra. El sistema lo señala y deja seguir.
- **El dueño.** En el sistema tiene el rol Dirección. Ve todo y no cambia nada, salvo
  restablecer el PIN de un chofer.

## 1. Cuentas, roles y dispositivos

### Qué hace el sistema

- **Ingreso a la web.** La manager y el dueño entran desde cualquier computadora o
  celular, con usuario, contraseña y un segundo paso: la huella o el PIN del celular, o un
  código de recuperación.
- **Qué hace cada uno.** La manager arma y cambia todo. El dueño ve toda la operación y no
  cambia nada, salvo restablecer el PIN de un chofer. Si además maneja, tiene un acceso
  de chofer con su PIN, aparte de su usuario de la web.
- **Choferes.** No tienen contraseña ni entran a la web. La manager los da de alta. Usan
  solo la tablet del vehículo, con un PIN de 4 dígitos.
- **PIN.** Cada chofer lo elige la primera vez que toma turno y, en ese momento, acepta
  los términos de uso y que se registre la ubicación del vehículo durante el turno.
  Elegir o cambiar el PIN necesita señal. Nadie más lo ve. Si lo olvida, la manager o el
  dueño lo restablecen y el chofer elige uno nuevo.
- **PIN incorrecto.** La tablet espera cada vez más entre intentos, hasta 2 minutos.
  Nunca bloquea al chofer.
- **Turno.** El chofer pone su PIN al subir al vehículo y cierra el turno al dejarlo.
  Funciona sin señal. Si nadie lo cierra, se cierra solo a una hora fija de la madrugada o
  cuando otro chofer toma turno en esa tablet. Si la tablet se apaga, el turno sigue
  abierto y al encender no pide el PIN.
- **Tablet y vehículo.** Cada tablet está asociada a un vehículo. Si se cambia por la de
  repuesto, la manager cambia la asociación.
- **Avisos del turno.** La manager recibe un aviso si un chofer toma turno en un vehículo
  distinto del de sus servicios del día, o en uno con servicios de otro chofer. La
  asignación no cambia sola.

### Para confirmar

1. ¿Cada chofer puede elegir su PIN en la tablet la primera vez, con señal, sin que la
   manager lo conozca?
2. ¿Está bien que el turno que nadie cerró se cierre solo de madrugada, porque no hay
   servicios nocturnos?
3. Si alguien mueve un vehículo con el turno de otro chofer abierto, las horas y el
   recorrido se le cargan al chofer del turno. ¿Pasa menos de una vez por mes?
4. Si un chofer cambia de vehículo en el día, toma turno en la tablet del otro vehículo y
   sigue ahí con sus servicios, con un aviso a la manager. ¿Sirve así?

## 2. Catálogos

### Qué hace el sistema

- **Qué guarda.** Clientes (agencia, hotel, empresa o particular, con datos fiscales
  optativos), lugares, proveedores, contactos (los guías y TC que designa el cliente) y
  vehículos.
- **Lugares.** Cada uno con su país y su ubicación marcada en el mapa. La tablet usa esa
  ubicación para detectar la llegada a la parada y para abrir la navegación. Una reserva
  con origen o destino en Chile cruza la frontera.
- **Vehículos.** Patente, categoría y capacidad en pasajeros, sin contar al chofer.
- **Vehículo no disponible.** La manager lo marca entre dos fechas y horas. Los servicios
  que lo usan en ese período quedan en conflicto hasta que les cambia el vehículo o el
  horario, o los terceriza.
- **Alta en el momento.** Si un cliente, un lugar o un contacto no existe, la manager lo
  da de alta sin salir de la reserva.
- **Sin borrado.** Un registro que ya se usó no se borra. Se desactiva y deja de
  ofrecerse, y lo que ya lo usa lo conserva. Un nombre repetido da una advertencia y deja
  guardar.
- **Cambios.** Cambiar un lugar o un vehículo cambia las reservas y los servicios que lo
  usan.
- **El dueño** busca y consulta. No cambia nada.

### Para confirmar

1. ¿La manager puede marcar en el mapa la ubicación de cada lugar (hotel, muelle,
   aeropuerto) al darlo de alta?
2. Un proveedor que también es cliente se carga en los dos catálogos, sin vínculo entre
   los dos, hasta la futura expansión de finanzas. ¿Sirve así por ahora?
3. ¿Los vencimientos de VTV, seguro y licencia de conducir pueden quedar para una versión
   futura?
4. ¿Está bien que la capacidad del vehículo cuente solo a los pasajeros, sin el chofer?

## 3. Reservas

### Qué hace el sistema

- **Qué lleva.** Cliente, nombre de referencia, tipo de traslado, modalidad, sentido,
  origen, destino, fecha, hora, cantidad de pasajeros, quién cobra, moneda, monto,
  contacto y observaciones. El nombre de referencia es obligatorio e identifica la
  reserva ante el chofer.
- **Modalidad.** Grupal, cuando el cliente contrató el vehículo entero, o individual (lo
  que en la empresa llaman "regular"), cuando contrató asientos en un vehículo compartido.
- **Sentido.** Ida, vuelta o ida y vuelta. Siempre es una sola reserva.
- **Hora.** La hora de la reserva es la que asigna la manager. La del vuelo o la del barco
  es un dato aparte.
- **Vuelo y barco.** Vuelo en transfer-in y transfer-out. Barco en embarque y desembarque,
  y también vuelo si sale del aeropuerto o va al aeropuerto. En una ida y vuelta, el vuelo
  en la ida y en la vuelta.
- **Quién cobra.** El chofer, la oficina o sin cargo. Moneda ARS, CLP o USD, ARS si no se
  elige. Si cobra el chofer, el monto es obligatorio. Si cobra la oficina, puede quedar
  sin monto, con una advertencia.
- **Lista de pasajeros.** Optativa. Nombre, apellido, nacionalidad, documento, teléfono y
  una observación, donde van como texto las marcas que ponen los proveedores. Se puede
  importar de una planilla. Para cruzar a Chile tiene que estar completa. Si no, hay una
  advertencia que no impide publicar.
- **Lugar o vuelo propio.** Si un pasajero sube o baja en otro lugar, o viaja en otro
  vuelo que la reserva, se le carga el suyo.
- **Reservas recurrentes.** Un molde con un rango de fechas y días de la semana genera una
  reserva por día, que se edita por separado. Un cambio del molde rige desde una fecha que
  no puede ser pasada y pisa solo los datos que cambian.
- **Copiar.** Copia todo, con la lista de pasajeros, salvo la fecha y los cobros.
- **Cancelar.** Con motivo obligatorio. Se puede cancelar solo la ida o solo la vuelta.
  Una reserva cancelada no se reactiva. Si fue un error, se copia. Conserva sus cobros.
- **Cambios en cualquier momento.** La manager cambia cualquier dato, también con el viaje
  en marcha o finalizado. Cómo llega el cambio al chofer está en el despacho.

### Para confirmar

1. Un pasajero tiene como mucho un lugar propio en la ida y en la vuelta, de subida o de
   bajada. Si tiene los dos distintos de los de la reserva, se carga como otra reserva.
   ¿Pasa menos de una vez por mes?
2. ¿La hora de la reserva la fija la manager, aparte de la hora del vuelo o del barco?
3. ¿El monto puede quedar vacío cuando cobra la oficina y es obligatorio cuando cobra el
   chofer?
4. ¿Está bien que la lista incompleta para Chile sea solo una advertencia, sin impedir
   publicar?
5. ¿La vuelta de una reserva recurrente es siempre el mismo día? Una vuelta en otro día se
   carga como reserva aparte.
6. ¿Está bien que una reserva cancelada no se reactive y que se copie si fue un error?
7. Al cambiar el molde, ¿está bien que pise los datos que cambian también en las reservas
   que se habían modificado a mano?

## 4. Despacho

### Qué hace el sistema

- **Calendario.** Reservas y servicios por día, semana o mes. Aparte, las reservas sin
  cubrir o con pasajeros sin ubicar. Para cada horario, los vehículos y choferes libres,
  y las horas acumuladas de cada chofer para repartir el trabajo.
- **Armar un servicio.** La manager elige una o varias reservas del día y el sistema arma
  las paradas. Comparten parada de subida solo los pasajeros que suben en el mismo lugar a
  la misma hora. La manager ordena las paradas y carga la hora de inicio y de fin. Cada
  sentido de una ida y vuelta va en su propio servicio.
- **Repartir una reserva.** Si un grupo no entra en un vehículo, la manager lo reparte
  entre varios servicios, con cuántos pasajeros van en cada uno, opcionalmente cuáles y,
  si cobra el chofer, cuánto cobra cada uno.
- **Asignar o tercerizar.** La manager elige el chofer y el sistema propone su vehículo
  habitual. O le pasa el servicio a un proveedor.
- **Servicio en conflicto.** Si un cambio supera la capacidad del vehículo en algún tramo,
  superpone servicios del mismo vehículo o chofer, usa un vehículo no disponible, junta
  una reserva grupal con otras o deja una reserva afuera, el sistema guarda igual, lo
  advierte y destaca el servicio. Ese servicio no se publica hasta resolverse.
- **Publicar el día.** La manager revisa un resumen con los servicios que salen, los que
  quedan afuera y las advertencias, y publica. Queda la versión 1 de la hoja de ruta.
- **Cambios después de publicar.** Quedan pendientes. La manager publica o revierte cada
  servicio con todos sus cambios. Cada publicación es una versión nueva que baja a todas
  las tablets. La notificación les llega a los choferes de los servicios que cambian y al
  chofer que deja un servicio, y cada uno confirma que la vio. La cancelación de una
  reserva no se revierte. Cuando un servicio publicado entra en conflicto, el chofer lo ve
  "en revisión por la oficina", sin el detalle, hasta que se publica el arreglo, aunque el
  conflicto se resuelva antes.
- **Viaje en marcha o finalizado.** La manager cambia cualquier cosa, también el chofer,
  el vehículo o la cancelación. El cambio baja enseguida a la tablet, sin publicar. Con el
  viaje en marcha, el chofer ve que el servicio fue modificado. Con el viaje finalizado,
  baja sin avisarle.
- **Cancelar un servicio.** Con motivo optativo. Sus reservas siguen vigentes, sin cubrir.
- **Seguimiento.** Qué versión recibió cada tablet y hasta cuál confirmó cada chofer.
- **Hechos desde la oficina.** La manager ve los hechos de cada servicio. Si falla la
  tablet o el servicio está tercerizado, los registra ella, con la hora en que pasaron.

### Para confirmar

1. ¿Los días se publican la noche anterior y después solo se publican los cambios?
2. ¿Está bien que un cambio que choca se guarde con una advertencia y deje el servicio sin
   publicar hasta resolverlo, en lugar de impedirse?
3. ¿Una reserva grupal nunca comparte el vehículo con otras reservas?
4. Los cambios en un día ya terminado se guardan directo, sin publicar ni mandarlos a la
   tablet. ¿Sirve así?
5. ¿Está bien cancelar un servicio o una reserva con el viaje en marcha o finalizado
   directamente, sin pasar por publicar?
6. Si otro chofer sigue un viaje ya iniciado, el sistema avisa y la manager le cambia el
   chofer al servicio o registra los hechos que faltan. No hay viajes con dos choferes
   que se turnan. ¿Pasa menos de una vez por mes?
7. Si la manager cancela un servicio publicado y el viaje empieza antes de publicar la
   cancelación, el servicio queda en conflicto hasta que ella la publica o la revierte.
   ¿Pasa menos de una vez por mes?
8. Si la manager y la tablet registran el mismo hecho, quedan los dos y la manager anula
   uno a mano. ¿Pasa menos de una vez por mes?
9. ¿Está bien que un servicio tercerizado publicado y sin hechos quede finalizado solo al
   final de la jornada?
10. Si un día termina sin publicarse, sus servicios quedan como están y la manager los
    corrige. ¿Pasa menos de una vez por mes?

## 5. Ejecución del servicio (tablet del chofer)

### Qué hace el sistema

- **La tablet.** Fija en el tablero, con botones grandes para usar con guantes y al sol.
  Cada hecho se marca con un toque, con el vehículo detenido. La tablet no bloquea nada
  por el movimiento.
- **Hoja de ruta.** El chofer ve los servicios de toda la empresa del día y, una vez
  publicado, del siguiente. De los suyos ve el detalle: paradas, nombre de referencia,
  pasajeros con nombre, teléfono, observación y lugar y vuelo propios, y el contacto con
  su teléfono. El documento, solo en las reservas que cruzan a Chile. De los demás ve un
  resumen con horario, lugares, vehículo, chofer, cantidad de pasajeros y modalidad. Ve un
  monto solo cuando le toca cobrar a él.
- **Versiones.** Cuando llega una versión que cambia sus servicios, la tablet le muestra
  los cambios destacados y él confirma con un toque que los vio.
- **Viaje en marcha.** Media pantalla con el servicio y lo que falta registrar, y media
  con un mapa de las paradas y la posición del vehículo. El mapa funciona sin señal.
- **Llegada automática.** Cuando el vehículo queda detenido cerca de una parada un tiempo,
  la tablet registra la llegada sola. Si no la detectó, el chofer la marca. Si está mal,
  la anula.
- **Hechos.** A bordo (o cuántos subieron, si son menos), no se presentó, entregados,
  cobro con lo recibido, la moneda y el medio de pago, no cobró con un motivo de una
  lista, e incidencia con un tipo de una lista y un texto optativo. Un error se corrige
  anulando el hecho y registrándolo de nuevo. Nada se borra.
- **Orden de las paradas.** El chofer puede recorrerlas en otro orden, sin advertencias.
- **Navegación y llamadas.** Un toque abre la aplicación de mapas hacia la parada. Otro
  llama al contacto de la reserva, con altavoz.
- **Sin señal y apagones.** Todo funciona sin señal, salvo elegir o cambiar el PIN, y lo
  registrado sube cuando vuelve. Si la tablet se apaga, no se pierde nada y al encender se
  abre sola.
- **Autoridad.** El chofer registra lo que pasa. Nunca cambia reservas, asignaciones ni
  estados. Si algo sale distinto de lo planeado, la manager lo ve y decide.
- **Privacidad.** Al cerrar el turno no queda nada del chofer en pantalla. Terminado el
  día, la tablet borra los nombres de referencia y los datos de pasajeros y contactos.

### Para confirmar

1. ¿Está bien que cada chofer vea el resumen de los servicios de toda la empresa, sin
   montos ni datos de pasajeros?
2. ¿El documento de los pasajeros hace falta en la tablet solo en las reservas que cruzan
   a Chile?
3. ¿Está bien que la tablet registre sola la llegada a la parada y que el chofer la anule
   si está mal?
4. Si suben menos pasajeros, el chofer registra cuántos subieron y la reserva no cambia.
   ¿Sirve así?
5. ¿El aviso de "servicio modificado" que llega con el viaje en marcha se cierra con un
   toque, sin confirmar?
6. Si un pasajero paga una reserva que no cobra el chofer, ¿el chofer puede registrar el
   cobro aunque no vea el monto?
7. Si la tablet falla en la ruta, ¿alcanza con la agenda del chofer y con que la manager
   cargue los hechos?

## 6. Seguimiento de la flota

### Qué hace el sistema

- **Solo durante el turno.** La tablet registra la posición del vehículo mientras hay un
  chofer en turno. Fuera del turno no registra nada, y un vehículo estacionado no aparece
  en el mapa.
- **Mapa de la flota.** La última posición de cada vehículo en turno, con su antigüedad,
  el chofer y el servicio en marcha. Sin montos ni datos de pasajeros.
- **Recorridos y kilómetros.** El recorrido de un vehículo en un período o el de un
  servicio. Los kilómetros de un servicio incluyen el viaje vacío hasta la primera parada
  y el regreso después de la última. Los movimientos fuera de los servicios no suman.
- **Avisos.** A la manager, cuando un vehículo no llegó a una parada a horario, con un
  margen, y cuando está detenido fuera de una parada más de un tiempo. Llegan al despacho
  y como notificación a su celular, sin la posición. El dueño los ve al entrar al sistema,
  sin notificación. Los servicios tercerizados no se vigilan.
- **Tablet apagada.** Ese período queda sin posiciones ni kilómetros, y el servicio figura
  con el recorrido incompleto. Las horas de uso cuentan ese tiempo.
- **Conservación.** El recorrido completo se guarda 12 meses. Después se reduce a unos
  pocos puntos, con los kilómetros y las horas ya calculados.

### Para confirmar

1. ¿Alcanzan estos dos avisos, no llegó a horario y detenido fuera de una parada?
2. ¿Solo la manager recibe las notificaciones en el celular?
3. ¿Los kilómetros de un servicio incluyen el viaje vacío y el regreso?
4. Si un servicio en marcha cambia de vehículo por una rotura, los kilómetros y las horas
   de todo el servicio salen del vehículo asignado al final, sin dividirlo por tramos.
   ¿Pasa menos de una vez por mes?
5. ¿Está bien que el período con la tablet apagada no sume kilómetros?
6. ¿Alcanza con guardar el recorrido completo 12 meses?

## 7. Cobros

### Qué hace el sistema

- **Registro de cobros.** El sistema no procesa tarjetas ni pagos. Registra lo que cobró
  el chofer o la oficina, por qué medio y en qué moneda.
- **Estado de cobro de cada reserva.** Cobrada, pendiente, sin monto, sin cargo o
  cancelada. Suman los cobros del chofer y los de la oficina. Queda cobrada cuando llega
  al monto o lo pasa, por ejemplo por un redondeo en efectivo.
- **Varios cobros.** Una reserva se puede cobrar en partes, con distintos medios y
  monedas. Se registra un cobro por cada moneda y medio de pago.
- **Otra moneda.** Cada cobro guarda lo recibido en su moneda y cuánto cubre en la moneda
  de la reserva, con una cotización. El sistema guarda cada mañana la del Banco Central de
  cada moneda con el peso. En un cobro del chofer usa la vigente a la hora del cobro. En
  uno de la oficina, la manager carga la cotización y el sistema le propone la vigente.
  La manager puede fijar la del día. Si el Banco Central falla, se sigue con la última y
  la manager recibe un aviso. El chofer nunca ve cotizaciones.
- **Correcciones.** Un cobro no se borra. Se corrige con un registro nuevo vinculado o se
  anula.
- **Pendientes.** Las reservas con cobro pendiente y los "no cobró" del chofer, con su
  motivo. Un servicio finalizado con reservas pendientes que cobra su chofer se ve marcado
  en el calendario.
- **Pago en la oficina de algo que cobra el chofer.** La manager lo registra y le avisa al
  chofer por teléfono.
- **Totales por moneda.** No se suman monedas distintas. Pasar todo a pesos queda para la
  expansión de finanzas.

### Para confirmar

1. ¿Está bien que la reserva quede cobrada al llegar al monto o pasarlo?
2. Lo que cobra un proveedor en un servicio tercerizado lo registra la manager como cobro
   de la oficina, y la cuenta con el proveedor queda para finanzas. ¿Pasa menos de una vez
   por mes?
3. Un cobro en CLP de una reserva en USD, o al revés, no tiene cotización automática. La
   manager la carga, y el cobro del chofer queda marcado hasta que ella lo corrige. ¿Pasa
   menos de una vez por mes?
4. Si la manager cambia la moneda de una reserva que ya tiene cobros, esos cobros quedan
   marcados hasta que los corrige uno por uno. ¿Pasa menos de una vez por mes?
5. ¿Las devoluciones de dinero pueden quedar fuera del sistema hasta la expansión de
   finanzas?
6. ¿Alcanza con el listado de cobros por quién cobró, moneda y medio de pago para la
   rendición de cada chofer?

## 8. Flota y personal

### Qué hace el sistema

- **Horas trabajadas.** Salen de los turnos, desde que el chofer pone el PIN hasta que
  cierra. Un turno que se cerró solo cuenta hasta lo que pase más tarde entre el último
  hecho y el último movimiento del vehículo. Un turno que cruza la medianoche cuenta en el
  día en que empezó. El tiempo con la tablet apagada cuenta dentro del turno.
- **Trabajo de cada chofer.** Horas, kilómetros, servicios y vehículos usados en un
  período. Sirve para repartir el trabajo y como base de una futura liquidación de
  sueldos.
- **Uso de cada vehículo.** Kilómetros y horas de uso de sus servicios en un período.
- **Odómetro.** La manager carga las lecturas. No cambian los kilómetros calculados. Más
  adelante servirán para el mantenimiento por kilometraje.
- **El dueño** consulta todo. Estas consultas no muestran montos ni datos de pasajeros.

### Para confirmar

1. ¿Las horas trabajadas pueden salir del turno, desde que el chofer pone el PIN hasta que
   lo cierra?
2. Si el chofer se olvida de cerrar, ¿está bien que el turno cuente hasta lo que pase más
   tarde entre su último hecho y el último movimiento del vehículo?
3. ¿El odómetro lo carga la manager y no el chofer?
4. ¿Las horas de uso de un vehículo pueden ir del inicio del viaje vacío al fin del
   regreso de cada servicio?

## 9. Reportes y estadísticas

### Qué hace el sistema

- **Hoja de ruta exportada.** En PDF y Excel, como la planilla de hoy: fecha, versión y
  quién publicó; por servicio, hora, chofer y vehículo; por reserva, tipo de traslado,
  cliente o barco, nombres de pasajeros, cantidad, lugar, vuelo y observaciones. Sin
  montos, teléfonos ni documentos. Marca los servicios agregados o cambiados desde la
  primera versión y los cancelados.
- **Agenda del día.** El resumen de todos los servicios, para compartir con los choferes.
  Sin montos, nombres de referencia ni datos de pasajeros. En Excel, una sola hoja
  compacta, lista para pegar como imagen en un mensaje.
- **Agenda de un chofer.** El detalle de sus servicios, con los montos que cobra, los
  nombres de los pasajeros con su lugar y su vuelo, y el teléfono del contacto. Sin
  documentos ni teléfonos de pasajeros. Lleva una línea que pide borrarla al terminar el
  día.
- **Para un proveedor.** Sus servicios tercerizados, sin el valor de las reservas.
- **Lista para la frontera.** Nombre, apellido, nacionalidad y documento de los pasajeros
  que cruzan, con la patente del vehículo y el nombre del chofer.
- **Estadísticas.** Reservas y pasajeros por tipo de traslado y por cliente, ocupación de
  la flota por tiempo y por asientos, tercerizados por proveedor, y cobros registrados y
  pendientes por moneda. Todo listado se exporta.
- **Envío.** El sistema genera el archivo y no envía nada. La manager lo comparte por
  WhatsApp o como prefiera.

### Para confirmar

1. Hoy la foto que se manda al grupo lleva nombres, hoteles y vuelos de todos. La agenda
   del día va sin datos de pasajeros, y cada chofer recibe la suya con el detalle. ¿Sirve
   así?
2. ¿La hoja de ruta exportada tiene todo lo que hoy se usa de la planilla?
3. ¿Alcanza con marcar los servicios agregados o cambiados y los cancelados, como los
   colores de la planilla de hoy?
4. ¿Para la frontera alcanza con la patente y el nombre del chofer?
5. ¿Los viajes en marcha o finalizados que la manager cambió pueden salir en las
   exportaciones con sus datos actuales, marcados como cambiados?
6. ¿Sirve medir la ocupación por tiempo contra una cantidad fija de horas de operación
   por día?

## 10. Transversales y configuración

### Qué hace el sistema

- **Avisos.** En el despacho, a medida que se generan, y como notificación en el celular
  de la manager. En un iPhone, la notificación llega con la aplicación web instalada en la
  pantalla de inicio. Los avisos no se marcan como atendidos.
- **Registro de cambios.** Quién cambió qué y cuándo, con el valor anterior y el nuevo. Lo
  ven la manager y el dueño.
- **Parámetros.** Los valores que ajustan el sistema, como la frecuencia del GPS, los
  tiempos de la llegada automática, los márgenes de los avisos y la hora del cierre de los
  turnos, y las listas de medios de pago, motivos de no cobro y tipos de incidencia. Los
  cambia el administrador, a pedido.
- **Copias.** Una copia cifrada de la base cada noche, en el Drive de la empresa. Si se
  perdiera el servidor, se pierde como máximo lo cargado ese día en la oficina. Lo de las
  tablets se vuelve a enviar solo.
- **Tareas automáticas.** Copias, actualizaciones, certificados, cotizaciones y reducción
  de los recorridos corren solas. Si una falla, el administrador recibe un aviso.

### Para confirmar

1. ¿Alcanza con ver los avisos, sin marcarlos como atendidos?
2. Si se perdiera el servidor, ¿es aceptable volver a cargar a mano lo que la oficina
   cargó ese día?
3. ¿Está bien que los parámetros y las listas los cambie el administrador, a pedido de la
   manager?
4. ¿La manager puede pasar la lista inicial de medios de pago, motivos de no cobro y tipos
   de incidencia?
