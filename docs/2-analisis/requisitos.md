# Requisitos

Requisitos funcionales por módulo y requisitos no funcionales de Transferer.

Estado: borrador. Módulos 1 a 6.

## Convenciones

- **Código.** `RF<módulo>.<número>` para los funcionales y `RNF<número>` para los no
  funcionales. Un código no se reutiliza. Si un requisito se descarta, queda en la tabla
  marcado como descartado, con su motivo.
- **Usuarios.** Los roles de `03-descripcion-general.md`: Manager, Chofer, Dirección y
  Administrador. "Sistema" indica algo que el sistema hace solo. El administrador tiene
  todos los permisos de la manager, así que no se lo repite donde ya figura la manager.
- **Prioridad.**
  - *Alta.* Sin esto, la entrega del módulo no sirve.
  - *Media.* Entra en la entrega si hay margen. Se recorta después de las de prioridad baja.
  - *Baja.* Mejora deseable. Es lo primero que se recorta.
- **Origen.** La restricción de la que sale el requisito, cuando hay una.

## Módulo 1. Cuentas, roles y dispositivos

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF1.1 | Ingresar a la aplicación web con usuario y contraseña, y confirmar la identidad con un segundo paso. | Manager, Dirección | Alta | R23 |
| RF1.2 | Registrar una llave de acceso como segundo paso, y obtener códigos de recuperación. | Manager, Dirección | Alta | R23 |
| RF1.3 | Cambiar la contraseña propia. | Manager, Dirección | Alta | |
| RF1.4 | Restablecer la contraseña de un usuario. La del administrador solo la restablece él. | Manager | Alta | |
| RF1.5 | Cerrar la sesión, y ver y cerrar las otras sesiones abiertas del mismo usuario. | Manager, Dirección | Baja | |
| RF1.6 | Dar de alta, modificar y desactivar usuarios con rol Manager, Dirección o Administrador. | Administrador | Alta | |
| RF1.7 | Dar de alta, modificar y desactivar choferes, que son usuarios con rol Chofer. | Manager | Alta | |
| RF1.8 | Asignar a cada usuario un rol, que define qué puede ver y hacer. | Administrador | Alta | R6 |
| RF1.9 | Restablecer el segundo paso de un usuario. | Administrador | Alta | |
| RF1.10 | Registrar una tablet con una credencial propia, y revocarla. | Administrador | Alta | R23, R25 |
| RF1.11 | Asociar cada tablet a un vehículo, y cambiar la asociación. | Manager | Alta | |
| RF1.12 | Elegir el PIN propio la primera vez que se toma turno, y cambiarlo después. El chofer puede tomar turno cuando su PIN llega al servidor. | Chofer | Alta | R1 |
| RF1.13 | Aceptar, al elegir el PIN por primera vez, los términos de uso y el registro de la ubicación del vehículo durante el turno. La conformidad se guarda con fecha y hora. | Chofer | Alta | R7 |
| RF1.14 | Restablecer el PIN de un chofer. | Manager, Dirección | Alta | |
| RF1.15 | Tomar turno en la tablet con el chofer y su PIN. | Chofer | Alta | R1 |
| RF1.16 | Después de varios PIN incorrectos seguidos, esperar cada vez más antes del próximo intento, hasta un máximo de 2 minutos. | Sistema | Media | R23 |
| RF1.17 | Cerrar el turno desde la tablet. | Chofer | Alta | |
| RF1.18 | Cerrar automáticamente un turno abierto a una hora configurable, o cuando otro chofer toma turno en la misma tablet. | Sistema | Alta | |
| RF1.19 | Borrar de la pantalla la información del chofer anterior al cerrarse el turno. | Sistema | Alta | R13 |
| RF1.20 | Dar un aviso a la manager cuando un chofer toma turno en un vehículo distinto del de sus servicios del día. | Sistema | Media | R6 |
| RF1.21 | Dar un aviso a la manager si al terminar la jornada queda algún servicio en curso. | Sistema | Media | |

## Módulo 2. Catálogos

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF2.1 | Dar de alta, modificar y desactivar clientes. | Manager | Alta | R15 |
| RF2.2 | Dar de alta, modificar y desactivar lugares. | Manager | Alta | |
| RF2.3 | Dar de alta, modificar y desactivar proveedores. | Manager | Alta | |
| RF2.4 | Vincular un proveedor con el cliente que corresponde a la misma empresa. | Manager | Media | |
| RF2.5 | Dar de alta, modificar y desactivar contactos. | Manager | Media | |
| RF2.6 | Dar de alta, modificar y desactivar vehículos. | Manager | Alta | |
| RF2.7 | Marcar un vehículo como no disponible entre dos fechas. | Manager | Media | |
| RF2.8 | Buscar en cada catálogo. | Manager, Dirección | Alta | |
| RF2.9 | Conservar los registros desactivados. Un registro usado en reservas o servicios no se borra. | Sistema | Alta | |

## Módulo 3. Reservas

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF3.1 | Crear una reserva. | Manager | Alta | |
| RF3.2 | Registrar el monto de la reserva, con su moneda, y quién cobra. | Manager | Alta | R10 |
| RF3.3 | Registrar los datos propios de cada tipo de traslado. | Manager | Alta | |
| RF3.4 | Registrar la ida y la vuelta de una reserva de sentido "ida y vuelta", cada una con su fecha y hora. | Manager | Alta | |
| RF3.5 | Asociar a la reserva el contacto que coordina la búsqueda. | Manager | Media | |
| RF3.6 | Cargar observaciones en la reserva. | Manager | Media | |
| RF3.7 | Cargar la lista de pasajeros de la reserva. | Manager | Alta | R4 |
| RF3.8 | Advertir cuando una reserva que cruza a Chile no tiene la lista de pasajeros completa. | Sistema | Media | R4 |
| RF3.9 | Modificar una reserva. | Manager | Alta | |
| RF3.10 | *Descartado.* Pasa a RF4.12, que reúne los cambios de reservas y de servicios. | | | |
| RF3.11 | Cancelar una reserva con su motivo. | Manager | Alta | |
| RF3.12 | Crear una reserva recurrente, que genera una reserva por día en un rango de fechas y días de la semana. | Manager | Media | |
| RF3.13 | Modificar o cancelar una reserva recurrente desde una fecha en adelante. | Manager | Media | |
| RF3.14 | Buscar y filtrar reservas. | Manager, Dirección | Alta | |
| RF3.15 | Ver el estado de cada reserva. | Manager, Dirección | Alta | |
| RF3.16 | Copiar una reserva como base de una nueva. | Manager | Baja | |

## Módulo 4. Despacho

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF4.1 | Ver las reservas y los servicios por día, semana y mes. | Manager, Dirección | Alta | |
| RF4.2 | Ver las reservas de un día que no están cubiertas, o están cubiertas en parte, por servicios. | Manager, Dirección | Alta |  |
| RF4.3 | Ver qué vehículos y choferes están libres en un horario. | Manager, Dirección | Alta | |
| RF4.4 | Ver las horas trabajadas y los servicios hechos por cada chofer en un período. | Manager, Dirección | Media | |
| RF4.5 | Armar un servicio con una o varias reservas, con su hora estimada de inicio y de fin. | Manager | Alta | |
| RF4.6 | Repartir una reserva entre varios servicios, con la cantidad de pasajeros de cada uno. | Manager | Alta | |
| RF4.7 | Ordenar las paradas de un servicio. | Manager | Alta | |
| RF4.8 | Asignar un vehículo y un chofer a un servicio, y cambiarlos. | Manager | Alta | R6 |
| RF4.9 | Tercerizar un servicio a un proveedor. | Manager | Alta | |
| RF4.10 | Impedir que un servicio supere la capacidad del vehículo, se superponga con otro del mismo vehículo o chofer, o use un vehículo no disponible. | Sistema | Alta | |
| RF4.11 | Publicar el día. | Manager | Alta | |
| RF4.12 | Ver los cambios de reservas y servicios hechos después de publicar, y publicarlos o revertirlos. | Manager | Alta | |
| RF4.13 | Ver qué versión de la hoja de ruta recibió cada tablet y si el chofer confirmó que la vio. | Manager, Dirección | Alta | R18 |
| RF4.14 | Cancelar un servicio. | Manager | Alta | |
| RF4.15 | Ver el estado de cada servicio. | Manager, Dirección | Alta | |
| RF4.16 | Ver los hechos registrados en cada servicio, con quién los registró y cuándo. | Manager, Dirección | Alta | R9 |
| RF4.17 | Registrar un hecho de un servicio en lugar del chofer. | Manager | Alta | R8 |

## Módulo 5. Ejecución del servicio

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF5.1 | Ver la hoja de ruta del día, con el detalle de los servicios propios y un resumen de los ajenos. | Chofer | Alta | R13 |
| RF5.2 | Ver la hoja de ruta del día siguiente, una vez publicada. | Chofer | Alta | |
| RF5.3 | Ver el monto de una reserva solo cuando la cobra el chofer. | Sistema | Alta | R13 |
| RF5.4 | Recibir una notificación en la tablet cuando llega una versión que cambia los servicios propios, con los cambios destacados. | Chofer | Alta | R18 |
| RF5.5 | Confirmar que se vieron los cambios de una versión. | Chofer | Alta | R18 |
| RF5.6 | Mostrar, durante un servicio en curso, el servicio y un mapa con sus paradas y la posición del vehículo. Las paradas visitadas quedan marcadas. | Sistema | Alta | |
| RF5.7 | Usar el mapa sin conexión, con la zona de operación guardada en la tablet. | Sistema | Alta | R1 |
| RF5.8 | Detectar la llegada a una parada y registrarla como un hecho automático. | Sistema | Alta | R8 |
| RF5.9 | Registrar a mano la llegada a una parada que no se detectó. | Chofer | Alta | R1, R8 |
| RF5.10 | Ver, en cada servicio, lo que falta registrar para completarlo. | Chofer | Alta | |
| RF5.11 | Registrar los pasajeros a bordo de cada reserva. | Chofer | Alta | R8 |
| RF5.12 | Registrar que una reserva no se presentó. | Chofer | Alta | R8 |
| RF5.13 | Registrar la entrega de los pasajeros de cada reserva. | Chofer | Alta | R8 |
| RF5.14 | Registrar un cobro, total o parcial, con lo recibido, su moneda y el medio de pago. | Chofer | Alta | R10, R11 |
| RF5.15 | Registrar que un cobro no se realizó, con su motivo. | Chofer | Alta | |
| RF5.16 | Registrar una incidencia. | Chofer | Media | |
| RF5.17 | Anular un hecho mal registrado con un hecho nuevo. | Chofer, Manager | Alta | R9 |
| RF5.18 | Abrir la navegación hacia la próxima parada en la aplicación de mapas. | Chofer | Media | R16 |
| RF5.19 | Ver el teléfono del contacto de la reserva y llamarlo. | Chofer | Media | |
| RF5.20 | Ver la hoja de ruta y registrar hechos sin conexión. | Sistema | Alta | R1, R3 |
| RF5.21 | Mostrar cuántos hechos faltan enviar y cuándo fue la última sincronización. | Sistema | Alta | R1 |
| RF5.22 | Guardar en la tablet los servicios del día en curso y, una vez publicado, del siguiente, y mostrar al chofer solo lo que puede ver. | Sistema | Alta | R13 |
| RF5.23 | Borrar de la tablet los datos de pasajeros y contactos de los días terminados, una vez enviados sus hechos. | Sistema | Alta | R13 |
| RF5.24 | Abrir la aplicación sola al encender la tablet. | Sistema | Alta | R3 |

## Módulo 6. Seguimiento de la flota

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF6.1 | Registrar la posición del vehículo durante el turno, con una frecuencia configurable. | Sistema | Alta | R7, R17 |
| RF6.2 | Ver en un mapa la última posición de cada vehículo en turno, con su antigüedad, el chofer y el servicio en curso. | Manager, Dirección | Alta | |
| RF6.3 | Ver el recorrido de un vehículo en un período. | Manager, Dirección | Alta | |
| RF6.4 | Ver el recorrido de un servicio. | Manager, Dirección | Alta | |
| RF6.5 | Calcular los kilómetros recorridos por vehículo, por turno y por servicio. | Sistema | Alta | |
| RF6.6 | Dar un aviso a la manager cuando un vehículo no llegó a una parada a horario. | Sistema | Alta | R8, R16 |
| RF6.7 | Dar un aviso a la manager cuando un vehículo en servicio está detenido fuera de una parada más de un tiempo configurable. | Sistema | Media | R8, R16 |
| RF6.8 | Reducir el recorrido guardado de más de 12 meses a lo que fija R7. | Sistema | Alta | R7 |
