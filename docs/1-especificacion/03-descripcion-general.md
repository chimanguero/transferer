# Descripción general

## Funciones del producto

El sistema se organiza en diez módulos funcionales.

**1. Cuentas, roles y dispositivos.**
Ingreso al sistema con verificación en dos pasos (llave de acceso con la huella o el PIN
del celular, o códigos de recuperación), cambio y restablecimiento de contraseñas, y roles
con sus permisos. Alta y revocación de las tablets, y asociación de cada tablet a un
vehículo. Toma y cierre de turno del chofer en la tablet con un PIN personal, que funciona
también sin señal. Cada chofer elige su PIN la primera vez y, al elegirlo, acepta los
términos de uso y el registro de la ubicación del vehículo durante el turno. Un turno que
nadie cerró se cierra solo a una hora configurable o cuando otro chofer toma turno en esa
tablet.

**2. Catálogos.** Clientes (con datos fiscales), lugares (con su país y su ubicación en el
mapa), proveedores, contactos y vehículos (con su categoría y capacidad), con los
períodos no disponibles de un vehículo.
Son datos que se cargan una vez y se buscan al armar la operación; la manager puede dar de
alta uno nuevo en el momento si no existe.

**3. Reservas.**
Alta, edición y copia de reservas con su nombre de referencia, tipo de traslado,
modalidad, sentido, cantidad de pasajeros, monto, moneda, quién cobra (chofer, oficina o
sin cargo) y observaciones. Reservas recurrentes. Lista de pasajeros opcional, que puede
hacer falta para el cruce a Chile. Cancelación.

**4. Despacho.** Calendario de reservas y servicios por día, semana y mes, con la
disponibilidad de vehículos y choferes, y las horas y servicios acumulados de cada chofer
en el período para repartir el trabajo de forma pareja. Armado y modificación de servicios
agrupando reservas, reparto de un grupo grande en varios vehículos, orden de las paradas
y asignación de vehículo y chofer o tercerización a un proveedor. Un cambio que supera la
capacidad de un vehículo, superpone servicios del mismo vehículo o chofer, usa un vehículo
no disponible o junta una reserva grupal con otras se guarda, con una advertencia, y deja
el servicio en conflicto. Lo mismo un cambio en una reserva que deja un servicio sin
reservas. Un servicio en conflicto conserva lo asignado, se destaca en el
despacho y no se publica hasta que se resuelva. Publicación del día con versión numerada,
publicación o reversión de cada cambio posterior y seguimiento de qué tablet recibió cada
versión y si el chofer la confirmó. La manager puede cambiar un servicio también después
de iniciado, y el cambio baja enseguida a la tablet, sin publicación. Registro de hechos
en lugar del chofer cuando hace falta.

**5. Ejecución del servicio (aplicación del chofer).** Hoja de ruta del día en la tablet,
con los servicios de toda la empresa, los cambios de cada versión destacados, la
confirmación de que el chofer los vio y la marca de servicio en revisión por la oficina.
Vista del servicio iniciado con un mapa de sus paradas y la posición del vehículo,
también sin señal. Detección automática de la llegada a cada parada por GPS. Lo que falta
registrar en cada servicio. Registro de los hechos del viaje con un toque: pasajeros a
bordo, no se presentó, entregados, cobro (parcial o total, con medio de pago), cobro no
realizado e incidencias. Los datos del cobro, del cobro no realizado y de la incidencia
se eligen de listas y se confirman con un toque (RNF12). Acceso a la navegación y al
teléfono del contacto. Funciona sin conexión.

**6. Seguimiento de la flota.**
Registro de la posición GPS del vehículo durante el turno. Mapa en vivo con la última
posición de cada vehículo y su antigüedad. Recorrido por vehículo y por servicio,
kilómetros de los servicios y avisos a la manager.

**7. Cobros.**
Estado de cobro de cada reserva, cobros registrados por el chofer o por la oficina y lo
pendiente de cada reserva. Montos siempre con su moneda original. Un cobro en otra moneda
guarda cuánto cubre en la moneda de la reserva, según una cotización. El cobro del chofer
usa la vigente a la hora del cobro. El de la oficina, la que carga la manager. Lo que
cobra un proveedor lo registra la manager como cobro de la oficina. La manager puede
corregir un cobro. Cotizaciones diarias del Banco Central de los pares con ARS, que la
manager puede sobrescribir para el día. Si no se pueden obtener, se sigue con la última y
la manager recibe un aviso.

**8. Flota y personal.**
Kilómetros y horas de uso por vehículo, con registro del odómetro. Horas trabajadas,
calculadas a partir de los turnos, kilómetros y vehículos usados por chofer, como
información y como base para repartir los traslados.

**9. Reportes y estadísticas.** Exportación de la hoja de ruta a PDF y Excel. Agendas para
compartir con los choferes: la del día de toda la empresa y la de cada chofer. Exportación
de los servicios tercerizados para los proveedores y de la lista de pasajeros para la
frontera. Estadísticas de la operación por período: reservas y pasajeros por tipo de
traslado y por cliente, ocupación de la flota, tercerizaciones, cobros registrados y
pendientes.

**10. Transversales y configuración.**
*Avisos:* cuando el sistema detecta algo que la manager debe atender (un vehículo que no
llegó a una parada a horario, un vehículo detenido demasiado tiempo, un chofer que tomó
turno en otro vehículo o en uno con servicios de otro chofer, un servicio publicado o
iniciado al terminar la jornada, una cotización que no se pudo obtener), se lo muestra en
la pantalla del despacho y como notificación
push en su celular, para que se entere fuera de la computadora. Al dueño no le llegan
notificaciones; puede ver los avisos al entrar al sistema. El administrador recibe un
aviso cuando falla una tarea automática.
*Además:* registro de cambios con quién cambió qué, parámetros configurables sin tocar el
código (por ejemplo, frecuencia del GPS o tiempo de detención que dispara un aviso) y
copias de seguridad.

## Expansiones futuras

Quedan fuera de la primera versión, pero el diseño no debe impedirlas:

- **Mantenimiento de vehículos:** vencimientos (VTV, seguro, habilitaciones) y service por
  kilometraje, a partir del odómetro de cada vehículo (RF8.4).
- **Finanzas:** cuentas corrientes por cliente y por proveedor, vínculo entre un
  proveedor y el cliente de la misma empresa con su saldo neto, consolidación en pesos
  con la cotización oficial del BCRA, facturación electrónica ante ARCA a partir de los
  datos fiscales de los clientes, y liquidación de sueldos a partir de las horas y
  servicios por chofer.
- **Personal:** vencimiento de la licencia de conducir de cada chofer.
- **Cálculo de rutas:** hora estimada de llegada y trazado de la ruta en el mapa de la
  tablet.
- **Acceso para proveedores** a los servicios que se les tercerizan.
- **Mensajería:** como mínimo, que la manager pueda enviar mensajes a uno o a todos los
  choferes y que estos los reciban en la tablet.

## Características de los usuarios

El sistema contempla cuatro roles con acceso y tres actores externos que aparecen en el
modelo pero no usan el sistema.

### Roles con acceso

**Manager.** Arma y sostiene la operación. Toma los pedidos, carga las reservas, arma los
servicios, asigna vehículos y choferes, terceriza lo que no puede cubrir y publica el día.
Es la única autoridad sobre quién hace qué. También mantiene los catálogos, da de alta a
los choferes y restablece contraseñas y PIN. Usa el sistema desde una computadora en la
oficina, muchas horas por día y con interrupciones constantes (teléfono, mensajes). Es el
usuario de mayor frecuencia y el que hace las operaciones más complejas, así que el diseño
del despacho prioriza resolver cada tarea en pocos pasos y que el estado del día se
entienda de un vistazo.

**Chofer.**
Ejecuta los servicios y registra lo que pasa en el viaje. Nunca modifica reservas ni
asignaciones, solo registra hechos. Es un usuario sin contraseña que se identifica con su
PIN y usa exclusivamente la tablet del vehículo, sin acceso a la aplicación web. Ve los
servicios de toda la empresa del día y, una vez publicado, los del día siguiente. De los
servicios que tiene asignados ve el detalle y de los demás, un resumen.
Solo ve montos de dinero cuando le toca cobrar a él. Son seis.

**Dirección.** El dueño de la empresa. Ve toda la operación (despacho, mapa de la flota,
recorridos, cobros y estadísticas) pero no crea, asigna, publica ni modifica nada. Esas
acciones son solo de la manager. Como ella, restablece el PIN de un chofer. Usa la
aplicación web desde la computadora o el celular, con menor frecuencia y para seguimiento
y control. Si además maneja, tiene también un acceso de chofer, con su PIN, separado de
su usuario de la web.

**Administrador.**
Perfil técnico, a cargo del desarrollador. Gestiona usuarios y roles, registra y revoca
tablets, configura los parámetros del sistema y atiende el mantenimiento. No tiene tareas
rutinarias: repara, mejora, diagnostica y asiste. Tiene todos los permisos de la manager.

### Actores externos (sin acceso al sistema)

**Cliente.** Agencia, hotel, empresa o particular que contrata la reserva. Se comunica por
los canales habituales; la manager carga su pedido.

**Proveedor.** Empresa o chofer independiente que ejecuta un servicio tercerizado. Recibe
la información del servicio por fuera del sistema (por ejemplo, la planilla exportada).

**Guía / TC.** Coordinador designado por la empresa contratante. El chofer lo contacta
para coordinar la búsqueda de los pasajeros.

### Nivel de conocimiento técnico

No se asume conocimiento técnico. La manager maneja con soltura planillas de cálculo y
mensajería; los choferes usan el celular para lo cotidiano. Ninguna función puede exigir
más que eso. La interfaz usa el lenguaje de la operación (pax, transfer-in, muelle, TC) y
evita los términos técnicos.

### Contexto de uso

**En la oficina**, la manager trabaja frente a una pantalla grande, con cambios que llegan
en cualquier momento del día y deben reflejarse rápido en la hoja de ruta.

**En el vehículo**, la tablet está fija en el tablero, siempre encendida y enchufada. El
chofer la usa con el vehículo detenido, a veces con guantes, con frío, con sol de frente y
frecuentemente sin señal (Ruta 3, Paso Garibaldi, camino a Río Grande y a la frontera).
Esto condiciona el diseño. Los botones son grandes, cada hecho se marca con un toque, la
letra se lee a distancia y ninguna función requiere mirar o tocar la pantalla con el
vehículo en movimiento.

### Contacto durante el desarrollo

El desarrollador tiene contacto directo con el comitente y con la manager, lo que permite
validar los requerimientos y los casos de uso contra la práctica real antes de programar,
y ajustar el alcance en función de sus observaciones.
