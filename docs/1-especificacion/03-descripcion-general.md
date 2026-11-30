# Descripción general

## Funciones del producto

El sistema se organiza en diez módulos funcionales.

**1. Cuentas, roles y dispositivos.**
Ingreso al sistema con verificación en dos pasos (llave de acceso con la huella o el PIN
del celular, o códigos de recuperación), recuperación de contraseña y roles con sus
permisos. Alta, baja y revocación de las tablets de los vehículos. Toma y cierre de turno
del chofer en la tablet con un PIN personal, que funciona también sin señal. Un turno que
nadie cerró se cierra solo a medianoche o cuando otro chofer toma turno en esa tablet. La
primera vez que cada chofer toma turno, la tablet le avisa que el vehículo registra su
ubicación durante el turno y guarda su conformidad con fecha y hora.

**2. Catálogos.**
Clientes (con datos fiscales), lugares (con ubicación en el mapa), proveedores, contactos,
vehículos (con su categoría y capacidad) y choferes. Son datos que se cargan una vez y se
buscan al armar la operación; la manager puede dar de alta uno nuevo en el momento si no
existe.

**3. Reservas.**
Alta y edición de reservas con su tipo de traslado, modalidad, sentido, cantidad de
pasajeros, monto, moneda y quién cobra (chofer, oficina o sin cargo). Reservas
recurrentes. Lista de pasajeros opcional, necesaria para el cruce a Chile. Cancelación.

**4. Despacho.**
Calendario de reservas y servicios por día, semana y mes, con la disponibilidad de
vehículos y choferes, y las horas y servicios acumulados de cada chofer en el período para
repartir el trabajo de forma pareja. Armado de servicios agrupando reservas, reparto de un
grupo grande en varios vehículos, orden de las paradas, asignación de vehículo y chofer o
tercerización a un proveedor. Publicación del día con versión numerada y seguimiento de
qué tablet recibió cada versión.

**5. Ejecución del servicio (aplicación del chofer).**
Hoja de ruta del día en la tablet, con los cambios de cada versión destacados. Registro de
los hechos del viaje con un toque: en el punto de encuentro, pasajeros a bordo, no se
presentó, entregados, cobro (parcial o total, con medio de pago), cobro no realizado e
incidencias. Acceso a la navegación y al teléfono del contacto. Funciona sin conexión.

**6. Seguimiento de la flota.**
Registro de la posición GPS del vehículo durante el turno. Mapa en vivo con la última
posición de cada vehículo y su antigüedad. Recorrido por vehículo y por servicio,
kilómetros recorridos y avisos a la manager.

**7. Cobros y cuentas corrientes.**
Estado de cobro de cada reserva, cobros registrados por el chofer o por la oficina, saldos
pendientes, cuenta corriente por cliente y por proveedor, y saldo neto cuando un proveedor
es también cliente. Montos siempre con su moneda original, y consolidados en pesos
argentinos a la cotización oficial para totales y estadísticas.

**8. Flota y personal.**
Kilómetros y horas de uso por vehículo. Horas trabajadas, kilómetros y vehículos usados por
chofer, como información y como base para repartir los traslados.

**9. Reportes y estadísticas.**
Exportación de la hoja de ruta a PDF y Excel. Estadísticas de la operación por período:
servicios y pasajeros por tipo de traslado y por cliente, ocupación de la flota,
tercerizaciones, cobros y saldos.

**10. Transversales y configuración.**
*Avisos:* cuando el sistema detecta algo que la manager debe atender (un servicio que no
salió a horario, un vehículo detenido demasiado tiempo, un vehículo llegando a una
parada), se lo muestra en la pantalla del despacho y como notificación push en su celular,
para que se entere aunque no esté frente a la computadora. Al dueño no le llegan
notificaciones; puede ver los avisos al entrar al sistema.
*Además:* registro de auditoría de quién cambió qué, cotizaciones diarias del Banco
Central, parámetros configurables sin tocar el código (por ejemplo, frecuencia del GPS o
tiempo de detención que dispara un aviso) y copias de seguridad.

## Expansiones futuras

Quedan fuera de la primera versión, pero el diseño no debe impedirlas:

- **Mantenimiento de vehículos:** vencimientos (VTV, seguro, habilitaciones) y service por
  kilometraje, a partir de los kilómetros que ya registra el módulo de seguimiento.
- **Liquidación de sueldos:** a partir de las horas y servicios por chofer que ya registra
  el módulo de flota y personal.
- **Facturación electrónica ante ARCA:** a partir de los datos fiscales de los clientes.
- **Hora estimada de llegada con cálculo de rutas.**
- **Acceso para proveedores** a los servicios que se les tercerizan.
- **Mensajería:** como mínimo, que la manager pueda enviar mensajes a uno o a todos los
  choferes y que estos los reciban en la tablet.

## Características de los usuarios

El sistema contempla cuatro roles con acceso y tres actores externos que aparecen en el
modelo pero no usan el sistema.

### Roles con acceso

**Manager.**
Arma y sostiene la operación. Toma los pedidos, carga las reservas, arma los servicios,
asigna vehículos y choferes, terceriza lo que no puede cubrir y publica el día. Es la
única autoridad sobre quién hace qué. También mantiene los catálogos. Usa el sistema
desde una computadora en la oficina, muchas horas por día y con interrupciones constantes
(teléfono, mensajes). Es el usuario de mayor frecuencia y el que hace las operaciones más
complejas, así que el diseño del despacho prioriza resolver cada tarea en pocos pasos y
que el estado del día se entienda de un vistazo.

**Chofer.**
Ejecuta los servicios y registra lo que pasa en el viaje. Nunca modifica reservas ni
asignaciones, solo registra hechos. Usa exclusivamente la tablet del vehículo, sin acceso
a la aplicación web. Solo ve montos de dinero cuando le toca cobrar a él; de las demás
reservas no ve nada de plata. Son seis.

**Dirección.**
El dueño de la empresa. Ve toda la operación (despacho, mapa de la flota, recorridos,
cobros, cuentas corrientes y estadísticas) pero no crea, asigna, publica ni modifica
nada. Esas acciones son solo de la manager. Usa la aplicación web desde la computadora o
el celular, con menor frecuencia y para seguimiento y control.

**Administrador.**
Perfil técnico, a cargo del desarrollador. Gestiona usuarios y roles, registra y revoca
tablets, configura los parámetros del sistema y atiende el mantenimiento. Tiene todos los
permisos de la manager.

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
