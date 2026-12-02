# Requisitos

Requisitos funcionales por módulo y requisitos no funcionales de Transferer.

Estado: borrador. Módulos 1 a 3.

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
| RF3.10 | Ver el cambio de una reserva ya publicada, y publicarlo o revertirlo a la versión publicada. Publicar un cambio lo notifica al chofer de cada servicio afectado. | Manager | Alta | |
| RF3.11 | Cancelar una reserva con su motivo. | Manager | Alta | |
| RF3.12 | Crear una reserva recurrente, que genera una reserva por día en un rango de fechas y días de la semana. | Manager | Media | |
| RF3.13 | Modificar o cancelar una reserva recurrente desde una fecha en adelante. | Manager | Media | |
| RF3.14 | Buscar y filtrar reservas. | Manager, Dirección | Alta | |
| RF3.15 | Ver el estado de cada reserva. | Manager, Dirección | Alta | |
| RF3.16 | Copiar una reserva como base de una nueva. | Manager | Baja | |
