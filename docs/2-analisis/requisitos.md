# Requisitos

Requisitos funcionales por módulo y requisitos no funcionales de Transferer.

Estado: validado con la manager el 2026-12-09 y con el dueño el 2026-12-10.
Módulos 1 a 10 y requisitos no funcionales.

## Convenciones

- **Código.** `RF<módulo>.<número>` para los funcionales y `RNF<número>` para los no
  funcionales. Un código no se reutiliza. Si un requisito se descarta, queda en la tabla
  marcado como descartado, con su motivo.
- **Usuarios.** Los roles de `03-descripcion-general.md`: Manager, Chofer, Dirección y
  Administrador. "Sistema" indica algo que el sistema hace solo. El administrador tiene
  todos los permisos de la manager, así que no se lo repite donde ya figura la manager.
- **Prioridad.**
  - *Alta.* Sin esto, la entrega del módulo no sirve.
  - *Media.* Entra en la entrega si hay margen. Se recorta después de las de prioridad
    baja.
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
| RF1.13 | Aceptar, al elegir el PIN por primera vez, los términos de uso y el registro de la ubicación del vehículo durante el turno. La conformidad se guarda con fecha, hora y la versión de los términos. | Chofer | Alta | R7 |
| RF1.14 | Restablecer el PIN de un chofer. | Manager, Dirección | Alta | |
| RF1.15 | Tomar turno en la tablet con el chofer y su PIN. | Chofer | Alta | R1 |
| RF1.16 | Después de varios PIN incorrectos seguidos, esperar cada vez más antes del próximo intento, hasta un máximo de 2 minutos. | Sistema | Media | R23 |
| RF1.17 | Cerrar el turno desde la tablet. | Chofer | Alta | |
| RF1.18 | Cerrar un turno abierto a una hora configurable (cierre automático), o cuando otro chofer toma turno en la misma tablet (cierre por otro chofer). | Sistema | Alta | |
| RF1.19 | Volver a la pantalla de ingreso por PIN al cerrarse el turno. | Sistema | Alta | |
| RF1.20 | Dar un aviso a la manager cuando un chofer toma turno en un vehículo distinto del de sus servicios del día, o en un vehículo que tiene servicios del día asignados a otro chofer. | Sistema | Media | R6 |
| RF1.21 | Dar un aviso a la manager si al terminar la jornada queda algún servicio publicado o iniciado. | Sistema | Media | |

## Módulo 2. Catálogos

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF2.1 | Dar de alta, modificar y desactivar clientes. | Manager | Alta | R15 |
| RF2.2 | Dar de alta, modificar y desactivar lugares. | Manager | Alta | |
| RF2.3 | Dar de alta, modificar y desactivar proveedores. | Manager | Alta | |
| RF2.4 | *Descartado.* El vínculo entre un proveedor y el cliente de la misma empresa pasa a la expansión de finanzas. | | | |
| RF2.5 | Dar de alta, modificar y desactivar contactos. | Manager | Media | |
| RF2.6 | Dar de alta, modificar y desactivar vehículos. | Manager | Alta | |
| RF2.7 | Marcar un vehículo como no disponible entre dos fechas y horas. | Manager | Media | |
| RF2.8 | Buscar en cada catálogo. | Manager, Dirección | Alta | |
| RF2.9 | Conservar los registros desactivados. Un registro usado en reservas o servicios no se borra. | Sistema | Alta | |

## Módulo 3. Reservas

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF3.1 | Crear una reserva. | Manager | Alta | |
| RF3.2 | Registrar quién cobra la reserva, su moneda y, si lo lleva, su monto. | Manager | Alta | R10 |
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
| RF3.17 | Importar la lista de pasajeros de una reserva desde una planilla. | Manager | Media | R4 |
| RF3.18 | Advertir cuando una reserva que cobra la oficina no tiene monto. | Sistema | Media | |

## Módulo 4. Despacho

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF4.1 | Ver las reservas y los servicios por día, semana y mes. | Manager, Dirección | Alta | |
| RF4.2 | Ver las reservas de un día que no están cubiertas, o están cubiertas en parte, por servicios. | Manager, Dirección | Alta |  |
| RF4.3 | Ver qué vehículos y choferes están libres en un horario. | Manager, Dirección | Alta | |
| RF4.4 | *Descartado.* Lo cubre RF8.2. | | | |
| RF4.5 | Armar un servicio con una o varias reservas, con su hora estimada de inicio y de fin. | Manager | Alta | |
| RF4.6 | Repartir una reserva entre varios servicios, con la cantidad de pasajeros de cada uno, opcionalmente cuáles y, si cobra el chofer, cuánto cobra en cada servicio. | Manager | Alta |  |
| RF4.7 | Ordenar las paradas de un servicio. | Manager | Alta | |
| RF4.8 | Asignar un vehículo y un chofer a un servicio, proponiendo el vehículo habitual del chofer, y cambiarlos. | Manager | Alta | R6 |
| RF4.9 | Tercerizar un servicio a un proveedor. | Manager | Alta | |
| RF4.10 | No guardar un cambio de la manager en un servicio, en su asignación o en una de sus reservas si deja al servicio por encima de la capacidad del vehículo entre algún par de paradas, superpuesto con otro del mismo vehículo o chofer, con un vehículo no disponible, con una reserva cuya fecha y hora cae fuera del horario estimado del servicio o con una reserva bajando antes de subir. No guardar una cantidad de pasajeros de una reserva menor que la repartida entre servicios. El mensaje dice qué choca y, en un cambio de reserva, qué servicio choca. En un cambio de molde de reserva recurrente que haría chocar algún servicio no se guarda ningún cambio. En un servicio en conflicto se controla solo lo que el cambio cambia. Marcar un vehículo como no disponible se guarda siempre (RF4.19). | Sistema | Alta |  |
| RF4.11 | Publicar el día. | Manager | Alta | |
| RF4.12 | Ver los cambios de reservas y servicios hechos después de publicar, y publicarlos o revertirlos, salvo los de un servicio iniciado o finalizado, que no se publican. Bajan a la tablet sin publicación. También bajan los pendientes de un servicio que se inicia, salvo una cancelación pendiente. Los cambios de un día terminado se guardan directo, sin publicar y sin bajar a la tablet. | Manager | Alta | |
| RF4.13 | Ver qué versión de la hoja de ruta recibió cada tablet y si el chofer confirmó que la vio. | Manager, Dirección | Alta | R1, R18 |
| RF4.14 | Cancelar un servicio. | Manager | Alta | |
| RF4.15 | Ver el estado de cada servicio. | Manager, Dirección | Alta | |
| RF4.16 | Ver los hechos registrados en cada servicio, con quién los registró y cuándo. | Manager, Dirección | Alta | R9 |
| RF4.17 | Registrar un hecho de un servicio en lugar del chofer. | Manager | Alta | R8 |
| RF4.18 | Modificar el horario, las reservas y las paradas de un servicio. | Manager | Alta | |
| RF4.19 | Marcar en conflicto los servicios que usan un vehículo marcado como no disponible, que superan la capacidad de su vehículo por un cambio de este, que quedan sin reservas o cuyo reparto del monto deja de corresponder con la reserva, por un cambio de la manager que RF4.10 no impide o por la reversión de un cambio, y los que se inician con su cancelación o la de una de sus reservas pendiente de publicar. Un servicio en conflicto conserva su vehículo, su chofer y sus reservas, se destaca en el despacho y no se puede publicar hasta que se resuelva. Ningún conflicto de un servicio iniciado bloquea la publicación de su cancelación pendiente ni la de una de sus reservas. | Sistema | Alta |  |
| RF4.20 | *Descartado.* El cambio de vehículo o de chofer de un servicio iniciado lo cubre RF4.8, sin tramos por vehículo (CU-04.06, 2A). | | | |
| RF4.21 | *Descartado.* Lo cubre RF4.19. | | | |

## Módulo 5. Ejecución del servicio

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF5.1 | Ver la hoja de ruta del día, con el detalle de todos los servicios. | Chofer | Alta | R13 |
| RF5.2 | Ver la hoja de ruta del día siguiente, una vez publicada. | Chofer | Alta | |
| RF5.3 | Ver el monto de una reserva con su moneda. | Chofer | Alta | R10, R13 |
| RF5.4 | Recibir una notificación en la tablet cuando llega la primera versión del día, una versión que cambia los servicios propios o un cambio de un servicio propio iniciado o que lo vuelve a iniciado, con los cambios destacados. | Chofer | Alta | R18 |
| RF5.5 | Confirmar que se vio la última versión y sus cambios. La confirmación cubre las versiones anteriores. | Chofer | Alta | R18 |
| RF5.6 | Mostrar, durante un servicio iniciado, el servicio y un mapa con sus paradas y la posición del vehículo. Las paradas visitadas quedan marcadas. | Sistema | Alta | |
| RF5.7 | Usar el mapa sin conexión, con la zona de operación guardada en la tablet. | Sistema | Alta | R1 |
| RF5.8 | Detectar la llegada a una parada y registrarla como un hecho automático. | Sistema | Alta | R8 |
| RF5.9 | Registrar a mano la llegada a una parada que no se detectó. | Chofer | Alta | R1, R8 |
| RF5.10 | Ver, en cada servicio, lo que falta registrar para completarlo. | Chofer | Alta | |
| RF5.11 | Registrar los pasajeros a bordo de cada reserva. | Chofer | Alta | R8 |
| RF5.12 | Registrar que una reserva no se presentó. | Chofer | Alta | R8 |
| RF5.13 | Registrar la entrega de los pasajeros de cada reserva. | Chofer | Alta | R8 |
| RF5.14 | *Fuera de la primera versión.* El registro de cobros pasa a la expansión de finanzas (ver el final del documento). | | | |
| RF5.15 | *Fuera de la primera versión.* El registro de cobros no realizados pasa a la expansión de finanzas (ver el final del documento). | | | |
| RF5.16 | Registrar una incidencia. | Chofer | Media | |
| RF5.17 | Anular un hecho mal registrado con un hecho nuevo. | Chofer, Manager | Alta | R9 |
| RF5.18 | Abrir la navegación hacia la próxima parada en la aplicación de mapas. | Chofer | Media | R16 |
| RF5.19 | Ver el teléfono del contacto de la reserva y llamarlo. | Chofer | Media | |
| RF5.20 | Ver la hoja de ruta y registrar hechos sin conexión. | Sistema | Alta | R1, R3 |
| RF5.21 | Mostrar cuántos hechos faltan enviar y cuándo fue la última sincronización. | Sistema | Alta | R1 |
| RF5.22 | Guardar en la tablet los servicios del día en curso y, una vez publicado, del siguiente, y mostrárselos al chofer. | Sistema | Alta | R13 |
| RF5.23 | Borrar de la tablet los nombres de referencia y los datos de pasajeros y contactos de los días terminados, una vez enviados sus hechos, y todos al revocarse su credencial. | Sistema | Alta | R13 |
| RF5.24 | Abrir la aplicación sola al encender la tablet. | Sistema | Alta | R3 |
| RF5.25 | Conservar en la tablet los hechos y posiciones enviados hasta que el servidor confirma una copia nocturna posterior. | Sistema | Alta | R1, R20 |
| RF5.26 | Mostrar al chofer, sin el detalle, que un servicio está en revisión por la oficina: un servicio publicado, desde que entra en conflicto hasta que se publica el arreglo, la reversión saca el conflicto o se inicia, y un servicio iniciado con su cancelación o la de una de sus reservas pendiente, hasta que se publica o se revierte. Los servicios iniciados o finalizados no la llevan por otros conflictos. | Sistema | Alta | R6, R18 |

## Módulo 6. Seguimiento de la flota

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF6.1 | Registrar la posición del vehículo durante el turno, con una frecuencia configurable. | Sistema | Alta | R7, R17 |
| RF6.2 | Ver en un mapa la última posición de cada vehículo en turno, con su antigüedad, el chofer y el servicio iniciado. | Manager, Dirección | Alta | |
| RF6.3 | Ver el recorrido de un vehículo en un período. | Manager, Dirección | Alta | |
| RF6.4 | Ver el recorrido de un servicio. | Manager, Dirección | Alta | |
| RF6.5 | Calcular los kilómetros de cada servicio, con el viaje vacío desde la última detención antes de salir hacia su primera parada y el regreso hasta la primera detención después de la última, y los de cada vehículo y cada chofer como la suma de los de sus servicios. Calcular las horas de uso de cada servicio, con el mismo recorrido que sus kilómetros, y las de cada vehículo como la suma de las de sus servicios. Los movimientos fuera de los servicios no suman. | Sistema | Alta | R7 |
| RF6.6 | Dar un aviso a la manager cuando un vehículo no llegó a una parada a horario. | Sistema | Alta | R8, R16 |
| RF6.7 | Dar un aviso a la manager cuando un vehículo con un servicio iniciado está detenido fuera de una parada más de un tiempo configurable. | Sistema | Media | R8, R16 |
| RF6.8 | Reducir el recorrido guardado de más de 12 meses a lo que fija R7. | Sistema | Alta | R7 |
| RF6.9 | *Descartado.* La detención de la vigilancia de los servicios del día avisa al administrador, como la falla de cualquier tarea automática (RF10.7). | | | |

## Módulo 7. Cobros

Fuera de la primera versión. Sus requisitos (RF7.1 a RF7.9) están al final del
documento, en "Fuera de la primera versión".

## Módulo 8. Flota y personal

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF8.1 | Calcular las horas trabajadas de cada chofer a partir de sus turnos. | Sistema | Alta |  |
| RF8.2 | Ver las horas trabajadas, los kilómetros, los servicios y los vehículos usados por cada chofer en un período. | Manager, Dirección | Alta | |
| RF8.3 | Ver los kilómetros y las horas de uso de cada vehículo en un período. | Manager, Dirección | Alta | |
| RF8.4 | Registrar los kilómetros del odómetro de un vehículo. | Manager | Baja |  |

## Módulo 9. Reportes y estadísticas

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF9.1 | Exportar la hoja de ruta de un día a PDF y Excel, con su número de versión. | Manager, Dirección | Alta | R12 |
| RF9.2 | Exportar la agenda de un día de toda la empresa para compartir con los choferes. | Manager | Alta | R12, R13 |
| RF9.3 | Exportar la agenda de un chofer para un día. | Manager | Alta | R12, R13 |
| RF9.4 | Exportar los datos de los servicios tercerizados a un proveedor, sin el valor de las reservas. | Manager | Alta | R14 |
| RF9.5 | Exportar la lista de pasajeros de un servicio con alguna reserva que cruza a Chile, para la frontera. | Manager | Media | R4 |
| RF9.6 | Ver las reservas y los pasajeros de un período, por tipo de traslado y por cliente. | Manager, Dirección | Alta |  |
| RF9.7 | Ver la ocupación de la flota en un período. | Manager, Dirección | Media | |
| RF9.8 | Ver los servicios tercerizados de un período, por proveedor. | Manager, Dirección | Media | |
| RF9.9 | *Fuera de la primera versión.* Pasa a la expansión de finanzas (ver el final del documento). | | | |
| RF9.10 | Exportar a PDF y Excel cualquier listado o estadística. | Manager, Dirección | Media |  |

## Módulo 10. Transversales y configuración

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF10.1 | Mostrar los avisos para la manager en el despacho a medida que se generan. | Manager, Dirección | Alta |  |
| RF10.2 | Enviar cada aviso para la manager como notificación a su celular, sin montos, datos de pasajeros, contactos ni posición. | Sistema | Alta |  |
| RF10.3 | Registrar quién cambió qué y cuándo en reservas, servicios, catálogos, usuarios, tablets, parámetros y lecturas del odómetro. | Sistema | Alta |  |
| RF10.4 | Ver el registro de cambios. | Manager, Dirección | Media | |
| RF10.5 | Configurar los parámetros del sistema sin tocar el código. | Administrador | Alta | |
| RF10.6 | Hacer cada noche una copia de la base de datos fuera del servidor. | Sistema | Alta | R20 |
| RF10.7 | Avisar al administrador cuando falla una tarea automática. | Sistema | Alta | R19, R20 |

## Requisitos no funcionales

| Código | Requisito | Origen |
|---|---|---|
| RNF1 | **Sin conexión.** La tablet trabaja un día completo sin señal. Lo registrado se guarda al momento y sobrevive a un apagado sin aviso. | R1, R3 |
| RNF2 | **Sincronización.** Con señal, un hecho llega al servidor en menos de un minuto. Reenviar un hecho o una posición no los duplica. | R1 |
| RNF3 | **Doble hora.** Cada hecho y cada posición guardan la hora en que pasó y la hora de llegada al servidor. En la tablet, la hora en que pasó es la de la tablet. En un hecho que registra la manager, es la que ella indica. Los reportes usan la primera. La tablet muestra la primera. La vista de hechos de la web muestra las dos. | R1 |
| RNF4 | **Consumo de datos.** La tablet consume lo mínimo posible y menos de 1 GB por mes en la operación normal. Envía solo lo nuevo, y lo grande (el mapa y las actualizaciones de Android) baja por Wi-Fi. | R2 |
| RNF5 | **Respuesta.** Las pantallas del despacho responden en menos de un segundo con un día de 60 reservas. La tablet abre la hoja de ruta en menos de dos segundos. | R21 |
| RNF6 | **Escala.** El sistema funciona sin cambios con el doble de vehículos, choferes y reservas por día. | R21 |
| RNF7 | **Disponibilidad.** Una caída del servidor no detiene a las tablets, que siguen trabajando sin conexión. | R1 |
| RNF8 | **Copias.** La copia es nocturna. Ante una pérdida del servidor se pierde como máximo lo cargado ese día en la oficina. Lo de las tablets se vuelve a enviar. La restauración se prueba antes de la puesta en marcha y después de cada cambio en las copias. | R20 |
| RNF9 | **Ingreso.** Después de varios intentos fallidos, el ingreso de ese usuario a la web se bloquea unos minutos. Las direcciones atacantes también se bloquean por un tiempo. Ningún bloqueo es permanente. | R23 |
| RNF10 | **Seguridad.** Las actualizaciones de seguridad se aplican dentro de la semana, de forma automática donde se pueda. | R19, R23, R25 |
| RNF11 | **Privacidad.** Los datos personales se tratan según la Ley 25.326. Se guarda lo mínimo y se conserva lo que fijan R7 y R13. | R7, R13 |
| RNF12 | **Tablet.** Los controles se usan con guantes y se leen al sol a un brazo de distancia. Un hecho simple se registra con un toque. Un hecho con datos se carga eligiendo de listas configurables, con texto libre optativo, y se confirma con un toque. | R22 |
| RNF13 | **Despacho.** Las tareas frecuentes de la manager se resuelven en pocos pasos, y el estado del día se entiende de un vistazo. | |
| RNF14 | **Actualizaciones de la tablet.** La aplicación se actualiza sola por datos, sin intervención del chofer y sin perder lo que falta enviar. | R2, R3 |
| RNF15 | **Plataformas.** La aplicación web funciona en las versiones actuales de Chrome, Edge, Firefox y Safari (macOS, y iOS 16.4 o posterior), en computadora y celular. La de la tablet, en las tablets Android de R2. | R2 |
| RNF16 | **Idioma y hora.** La interfaz está en español rioplatense, con el vocabulario de la operación. Los horarios se muestran en la zona de la operación. | R5 |
| RNF17 | **Sin tareas rutinarias.** El administrador solo interviene ante una falla, una mejora o un pedido de asistencia. | R19 |
| RNF18 | **Mantenimiento.** Las reglas del negocio tienen pruebas automáticas, que deben pasar antes de cada cambio en la rama principal. La configuración del servidor se versiona sin secretos. | R19, R26 |
| RNF19 | **Código y datos.** El código se publica con licencia AGPL-3.0. El repositorio nunca contiene datos reales ni secretos. | R24 |

## Fuera de la primera versión

Requisitos de la expansión de finanzas. No entran en la primera versión. Conservan su
código.

| Código | Requisito | Usuarios | Prioridad | Origen |
|---|---|---|---|---|
| RF4.15 (parte) | Ver si un servicio tiene cobros pendientes. | Manager, Dirección | Alta | |
| RF5.14 | Registrar un cobro, total o parcial, con lo recibido, su moneda y el medio de pago. | Chofer | Alta | R10, R11 |
| RF5.15 | Registrar que un cobro no se realizó, con su motivo. | Chofer | Alta | |
| RF7.1 | Ver el estado de cobro de cada reserva (cobrada, pendiente, sin monto, sin cargo o cancelada) y lo que falta cobrar, en la moneda de la reserva. | Manager, Dirección | Alta | R10 |
| RF7.2 | Registrar desde la oficina un cobro de la oficina, total o parcial, con lo recibido, su moneda, el medio de pago y, si la moneda es otra que la de la reserva, la cotización. | Manager | Alta | R10, R11 |
| RF7.3 | Calcular cuánto cubre un cobro en la moneda de la reserva, con una sola cotización, la del par de monedas del cobro y de la reserva: la vigente a la hora del cobro en un cobro del chofer y la que cargó la manager en uno de la oficina. | Sistema | Alta | R10 |
| RF7.4 | Guardar cada mañana la cotización oficial del BCRA de cada par de monedas de la operación con ARS. | Sistema | Alta | |
| RF7.5 | Si no se pudo obtener la cotización del día, seguir con la última guardada y dar un aviso a la manager. | Sistema | Media | |
| RF7.6 | Fijar la cotización del día de cada par de monedas con ARS. | Manager | Alta |  |
| RF7.7 | Corregir cualquier dato que registró una persona en un cobro con un registro nuevo vinculado al original, y anular un cobro mal registrado. | Manager | Alta | R9 |
| RF7.8 | Ver las reservas con cobro pendiente y los cobros no realizados, con su motivo. | Manager, Dirección | Alta | |
| RF7.9 | Ver los cobros de un período, por quién cobró, moneda y medio de pago. | Manager, Dirección | Alta | R10 |
| RF9.9 | Ver los cobros registrados y pendientes de un período, por moneda. | Manager, Dirección | Alta | R10 |
