# Casos de uso

Índice de los casos de uso de Transferer por módulo, con los requisitos que cubre cada
uno.

## Convenciones

- **Actor.** Los roles de `03-descripcion-general.md`: Manager, Chofer, Dirección y
  Administrador. Donde figura la manager, también actúa el administrador. "Sistema" es un
  caso que corre solo, sin una persona que lo inicie. "Sistema (tablet)" corre en la
  tablet, con o sin señal. "Sistema (servidor)" corre en el servidor.
- **Nivel.**
  - *Completo.* Lleva la ficha entera: actor, requisitos, restricciones, precondición,
    postcondición, escenario principal, extensiones y relaciones.
  - *Breve.* Lleva el actor, los requisitos, las restricciones, el objetivo en una línea y
    las reglas que aplican.
- **Secciones del nivel Completo.** Según el caso, también "Datos en la tablet" o
  "Datos visibles": qué se muestra, a quién y cuándo se borra.
- **Extensiones en cualquier paso.** En los casos que corren en la tablet, `*A` es sin
  señal (RF5.20) y `*B` es la tablet que se apaga (RF5.24).
- **Relaciones.** Si el caso X tiene en el paso N una extensión que lleva al caso Y, X
  escribe "Y extiende este caso (N)" e Y escribe "Este caso extiende X (N)". Si el caso X
  incluye al caso Y en el paso N, X escribe "Este caso incluye Y (N)" e Y escribe "X
  incluye este caso (N)". En un caso breve, N es el título de la regla.

## Módulo 1. Cuentas, roles y dispositivos

| Código | Nombre | Actor | Nivel | Requisitos |
|---|---|---|---|---|
| CU-01.01 | Ingresar a la aplicación web | Manager, Dirección | Breve | RF1.1 |
| CU-01.02 | Registrar el segundo paso (suspendido, ADR 0026) | Manager, Dirección | Breve | RF1.2 |
| CU-01.03 | Cambiar la contraseña propia | Manager, Dirección | Breve | RF1.3 |
| CU-01.04 | Restablecer la contraseña de un usuario | Manager | Breve | RF1.4 |
| CU-01.05 | Gestionar las sesiones abiertas | Manager, Dirección | Breve | RF1.5 |
| CU-01.06 | Gestionar usuarios | Administrador | Breve | RF1.6, RF1.8 |
| CU-01.07 | Gestionar choferes | Manager | Breve | RF1.7 |
| CU-01.08 | Restablecer el segundo paso de un usuario (suspendido, ADR 0026) | Administrador | Breve | RF1.9 |
| CU-01.09 | Gestionar tablets | Administrador | Breve | RF1.10 |
| CU-01.10 | Asociar una tablet a un vehículo | Manager | Breve | RF1.11 |
| CU-01.11 | Elegir el PIN | Chofer | Completo | RF1.12, RF1.13 |
| CU-01.12 | Cambiar el PIN | Chofer | Completo | RF1.12, RF1.16 |
| CU-01.13 | Restablecer el PIN de un chofer | Manager, Dirección | Breve | RF1.14 |
| CU-01.14 | Tomar turno | Chofer | Completo | RF1.15, RF1.16, RF1.18, RF1.19, RF1.20 |
| CU-01.15 | Cerrar el turno | Chofer | Completo | RF1.17, RF1.19 |
| CU-01.16 | Cerrar los turnos abiertos | Sistema (tablet) | Completo | RF1.18, RF1.19 |
| CU-01.17 | Avisar los servicios sin finalizar al terminar la jornada | Sistema (servidor) | Breve | RF1.21 |

## Módulo 2. Catálogos

| Código | Nombre | Actor | Nivel | Requisitos |
|---|---|---|---|---|
| CU-02.01 | Gestionar clientes | Manager | Breve | RF2.1, RF2.9 |
| CU-02.02 | Gestionar lugares | Manager | Breve | RF2.2, RF2.9 |
| CU-02.03 | Gestionar proveedores | Manager | Breve | RF2.3, RF2.9 |
| CU-02.04 | Gestionar contactos | Manager | Breve | RF2.5, RF2.9 |
| CU-02.05 | Gestionar vehículos | Manager | Breve | RF2.6, RF2.9, RF4.19 |
| CU-02.06 | Marcar un vehículo como no disponible | Manager | Breve | RF2.7, RF4.19 |
| CU-02.07 | Buscar en un catálogo | Manager, Dirección | Breve | RF2.8 |

## Módulo 3. Reservas

| Código | Nombre | Actor | Nivel | Requisitos |
|---|---|---|---|---|
| CU-03.01 | Crear una reserva | Manager | Completo | RF3.1, RF3.2, RF3.3, RF3.4, RF3.5, RF3.6, RF3.8, RF3.18 |
| CU-03.02 | Modificar una reserva | Manager | Completo | RF3.9, RF3.8, RF3.18, RF4.19 |
| CU-03.03 | Cargar la lista de pasajeros | Manager | Completo | RF3.7, RF3.17, RF3.8, RF4.19 |
| CU-03.04 | Cancelar una reserva | Manager | Completo | RF3.11, RF4.19 |
| CU-03.05 | Crear una reserva recurrente | Manager | Completo | RF3.12, RF3.8 |
| CU-03.06 | Modificar o cancelar una reserva recurrente | Manager | Completo | RF3.13, RF3.8, RF4.19 |
| CU-03.07 | Copiar una reserva | Manager | Completo | RF3.16 |
| CU-03.08 | Consultar las reservas | Manager, Dirección | Completo | RF3.14, RF3.15 |

## Módulo 4. Despacho

| Código | Nombre | Actor | Nivel | Requisitos |
|---|---|---|---|---|
| CU-04.01 | Consultar el calendario de reservas y servicios | Manager, Dirección | Completo | RF4.1, RF4.2, RF4.15, RF4.19 |
| CU-04.02 | Consultar la disponibilidad de vehículos y choferes | Manager, Dirección | Completo | RF4.3 |
| CU-04.03 | Armar un servicio | Manager | Completo | RF4.5, RF4.7, RF4.10, RF4.19 |
| CU-04.04 | Modificar un servicio | Manager | Completo | RF4.18, RF4.10, RF4.19 |
| CU-04.05 | Repartir una reserva entre servicios | Manager | Completo | RF4.6, RF4.10, RF4.19 |
| CU-04.06 | Asignar vehículo y chofer a un servicio | Manager | Completo | RF4.8, RF4.10, RF4.19 |
| CU-04.07 | Tercerizar un servicio | Manager | Completo | RF4.9, RF4.19 |
| CU-04.08 | Cancelar un servicio | Manager | Completo | RF4.14, RF4.19 |
| CU-04.09 | Publicar el día | Manager | Completo | RF4.11, RF4.19 |
| CU-04.10 | Publicar o revertir los cambios | Manager | Completo | RF4.12, RF4.19, RF5.26 |
| CU-04.11 | Consultar la recepción de cada versión | Manager, Dirección | Completo | RF4.13 |
| CU-04.12 | Consultar los hechos de un servicio | Manager, Dirección | Completo | RF4.16 |
| CU-04.13 | Registrar un hecho en lugar del chofer | Manager | Completo | RF4.17, RF5.17 |

## Módulo 5. Ejecución del servicio

| Código | Nombre | Actor | Nivel | Requisitos |
|---|---|---|---|---|
| CU-05.01 | Ver la hoja de ruta | Chofer | Completo | RF5.1, RF5.2, RF5.3, RF5.21, RF5.22, RF5.26 |
| CU-05.02 | Confirmar una versión | Chofer | Completo | RF5.4, RF5.5 |
| CU-05.03 | Ver el servicio iniciado | Chofer | Completo | RF5.6, RF5.7, RF5.10 |
| CU-05.04 | Detectar la llegada a una parada | Sistema (tablet) | Completo | RF5.8 |
| CU-05.05 | Registrar la llegada a una parada | Chofer | Completo | RF5.9 |
| CU-05.06 | Registrar la búsqueda de los pasajeros | Chofer | Completo | RF5.11, RF5.12 |
| CU-05.07 | Registrar la entrega de los pasajeros | Chofer | Completo | RF5.13 |
| CU-05.08 | Registrar un cobro (expansión de finanzas) | Chofer | Completo | RF5.14, RF5.15 |
| CU-05.09 | Registrar una incidencia | Chofer | Completo | RF5.16 |
| CU-05.10 | Anular un hecho | Chofer | Completo | RF5.17 |
| CU-05.11 | Abrir la navegación a la próxima parada | Chofer | Completo | RF5.18 |
| CU-05.12 | Llamar al contacto de una reserva | Chofer | Completo | RF5.19 |
| CU-05.13 | Sincronizar la tablet | Sistema (tablet) | Completo | RF5.21, RF5.22, RF5.25 |
| CU-05.14 | Borrar los datos de los días terminados | Sistema (tablet) | Completo | RF5.23 |

## Módulo 6. Seguimiento de la flota

| Código | Nombre | Actor | Nivel | Requisitos |
|---|---|---|---|---|
| CU-06.01 | Registrar la posición del vehículo | Sistema (tablet) | Breve | RF6.1 |
| CU-06.02 | Ver el mapa de la flota | Manager, Dirección | Breve | RF6.2 |
| CU-06.03 | Consultar un recorrido | Manager, Dirección | Breve | RF6.3, RF6.4 |
| CU-06.04 | Vigilar los servicios del día | Sistema (servidor) | Completo | RF6.6, RF6.7, RF10.7 |
| CU-06.05 | Reducir los recorridos antiguos | Sistema (servidor) | Breve | RF6.8, RF10.7 |

## Módulo 7. Cobros

Queda para la expansión de finanzas y no entra en la primera versión. Lo mismo CU-05.08.
Los casos se conservan en `07-cobros.md` y `05-ejecucion.md`.

| Código | Nombre | Actor | Nivel | Requisitos |
|---|---|---|---|---|
| CU-07.01 | Consultar el estado de cobro de las reservas | Manager, Dirección | Breve | RF7.1, RF7.8 |
| CU-07.02 | Registrar un cobro desde la oficina | Manager | Completo | RF7.2 |
| CU-07.03 | Calcular la equivalencia de un cobro | Sistema (servidor) | Completo | RF7.3 |
| CU-07.04 | Obtener la cotización del día | Sistema (servidor) | Completo | RF7.4, RF7.5, RF10.7 |
| CU-07.05 | Fijar la cotización del día | Manager | Completo | RF7.6 |
| CU-07.06 | Corregir un cobro | Manager | Completo | RF7.7 |
| CU-07.07 | Consultar los cobros de un período | Manager, Dirección | Breve | RF7.9 |

## Módulo 8. Flota y personal

| Código | Nombre | Actor | Nivel | Requisitos |
|---|---|---|---|---|
| CU-08.01 | Consultar el trabajo de los choferes | Manager, Dirección | Breve | RF8.2 |
| CU-08.02 | Consultar el uso de los vehículos | Manager, Dirección | Breve | RF8.3 |
| CU-08.03 | Registrar el odómetro de un vehículo | Manager | Breve | RF8.4 |

## Módulo 9. Reportes y estadísticas

| Código | Nombre | Actor | Nivel | Requisitos |
|---|---|---|---|---|
| CU-09.01 | Exportar la hoja de ruta | Manager, Dirección | Breve | RF9.1 |
| CU-09.02 | Exportar la agenda del día | Manager | Breve | RF9.2 |
| CU-09.03 | Exportar la agenda de un chofer | Manager | Breve | RF9.3 |
| CU-09.04 | Exportar los servicios tercerizados a un proveedor | Manager | Breve | RF9.4 |
| CU-09.05 | Exportar la lista de pasajeros para la frontera | Manager | Breve | RF9.5 |
| CU-09.06 | Consultar las estadísticas de un período | Manager, Dirección | Breve | RF9.6, RF9.7, RF9.8 |
| CU-09.07 | Exportar un listado o una estadística | Manager, Dirección | Breve | RF9.10 |

## Módulo 10. Transversales y configuración

| Código | Nombre | Actor | Nivel | Requisitos |
|---|---|---|---|---|
| CU-10.01 | Dar un aviso | Sistema (servidor) | Breve | RF10.2, RF10.7 |
| CU-10.02 | Ver los avisos | Manager, Dirección | Breve | RF10.1, RF10.2 |
| CU-10.03 | Ver el registro de cambios | Manager, Dirección | Breve | RF10.4 |
| CU-10.04 | Configurar los parámetros | Administrador | Breve | RF10.5 |
| CU-10.05 | Ejecutar las tareas automáticas | Sistema (servidor) | Breve | RF10.6, RF10.7 |

## Notas

- **Casos que necesitan llegar al servidor.** CU-01.11 y CU-01.12 son los únicos casos del
  chofer que necesitan señal de datos (R1). El PIN restablecido (CU-01.13) también se
  elige con señal (CU-01.11). CU-05.12 necesita señal de teléfono.
- **Cambios sobre lo publicado.** Todo caso que cambia una reserva o un servicio ya
  publicado se relaciona con CU-04.10, salvo con el servicio iniciado o finalizado (nota
  siguiente) y con el servicio de un día terminado (nota "Días terminados").
- **Servicios iniciados o finalizados.** La manager cambia cualquier dato de un servicio
  iniciado o finalizado y de sus reservas: horario, paradas, reservas, pasajeros, monto,
  moneda, sin cargo, asignación, tercerización y cancelación. El cambio no queda
  pendiente ni se publica. Baja enseguida a la tablet. En un servicio iniciado, la tablet
  le muestra al chofer asignado que el servicio fue modificado (CU-03.02, 5C; CU-05.01,
  3E). En un servicio finalizado, baja sin notificación, salvo que el cambio lo vuelva a
  iniciado (CU-04.04, 2A). Los cambios pendientes de un servicio que se inicia bajan como
  los de un iniciado, salvo una cancelación pendiente, que lo deja en conflicto (CU-04.10,
  4E). Los hechos ya registrados se conservan y cuentan con su hora. La manager puede
  avisarle al chofer por teléfono (R18). Si el servicio es de un día terminado, sigue la
  nota siguiente.
- **Días terminados.** Un cambio de la manager en un servicio o una reserva de un día
  terminado se guarda directo, en cualquier estado del servicio. No queda pendiente, no se
  publica, no baja a la tablet y no se le notifica al chofer (CU-03.02, 5H; CU-04.08,
  2C). Los hechos ya registrados se conservan y cuentan con su hora. Los hechos que
  registra la oficina (CU-04.13) de un día terminado tampoco bajan a la tablet. Las
  extensiones y las postcondiciones que hablan de un servicio publicado, de cambios
  pendientes, de la marca de revisión o de lo que baja enseguida a la tablet valen para
  un día que no terminó. En un día terminado vale CU-03.02, 5H, en cualquier caso. Los
  cambios que seguían pendientes cuando el día terminó quedan guardados como están, sin
  publicarse ni bajar (CU-04.10, \*A).
- **Servicio que no puede seguir en su vehículo.** La asignación no cambia sola. Si el
  chofer asignado sigue en otro vehículo, toma turno en la tablet de ese vehículo
  (CU-01.14) y registra los hechos que faltan. La manager cambia el vehículo, el chofer o
  los dos (CU-04.06, 2A), o registra los hechos en lugar del chofer (CU-04.13). Los
  kilómetros y las horas de uso del servicio salen del vehículo asignado, sin tramos
  (CU-06.03). Lo que pasó queda como incidencia (CU-05.09, CU-04.13).
- **Otro chofer en un vehículo con un servicio iniciado.** La asignación no cambia sola.
  Sale el aviso de RF1.20 (CU-01.14) y la manager le cambia el chofer al servicio
  (CU-04.06, 2A) o registra los hechos que faltan con CU-04.13. Los hechos que registre
  esa tablet cuentan con su hora.
- **Servicios en conflicto.** Un cambio de la manager en un servicio, en su asignación o
  en una de sus reservas que incumple RF4.10 no se guarda, incluida una reserva que
  quedaría bajando antes de subir. El mensaje dice qué choca y, en un cambio de reserva,
  qué servicio choca. La manager primero mueve la reserva. Un cambio de molde que haría
  chocar algún servicio no guarda ningún cambio (CU-03.06, 7C). Bajar los pasajeros de una
  reserva por debajo de lo repartido no se guarda (CU-03.02, 6B). En un servicio en
  conflicto se controla solo lo que el cambio cambia. Los datos inválidos tampoco se
  guardan. Marcar un vehículo como no disponible (CU-02.06) se
  guarda siempre y deja sus servicios en conflicto, para reasignar (RF4.19). También
  quedan en conflicto, sin impedir el cambio, los servicios de CU-02.05 (capacidad que
  baja), CU-03.02, CU-03.04, CU-03.06, CU-04.04, CU-04.05 y CU-04.10 (3F y
  4E) en los casos que fija RF4.19. La manager los resuelve con CU-04.04, CU-04.05,
  CU-04.06, CU-04.07 o CU-04.08.
- **Avisos.** CU-01.14, CU-01.17, CU-06.04, CU-06.05 y CU-10.05 dan sus avisos con
  CU-10.01.
- **Tareas automáticas.** Corren en el servidor. CU-10.05 cubre la copia nocturna, las
  actualizaciones y la renovación de certificados. CU-06.04 y CU-06.05 tienen caso
  propio. La falla de cualquiera, incluida la detención de la vigilancia de
  CU-06.04, da un aviso al administrador (RF10.7). El aviso de fin de jornada (CU-01.17)
  corre dentro de esa vigilancia.
- **Vehículo habitual.** Cada chofer tiene un vehículo habitual, que es un dato del chofer
  (CU-01.07). CU-04.06 lo propone al asignar el chofer, y la manager lo cambia.
- **Parámetros.** Los parámetros que citan los casos, incluidas las listas de los hechos
  con datos, se reúnen en CU-10.04.

## Requisitos sin caso de uso propio

- **RF5.20.** Se cubre con la extensión `*A` en cada caso completo que corre en la tablet,
  y con sus reglas en los breves.
- **RF5.24.** Se cubre con la extensión `*B` en cada caso completo que corre en la tablet,
  y con sus reglas en los breves.
- **RF6.5.** Cálculo del sistema de los kilómetros y las horas de uso. Sus reglas están
  en CU-06.03. Lo usan CU-06.03, CU-08.01, CU-08.02 y CU-09.06.
- **RF8.1.** Cálculo del sistema a partir de los turnos. Sus reglas están en CU-08.01. Lo
  usan CU-06.05 y CU-08.01.
- **RF10.3.** Se cumple en cada caso que cambia reservas, servicios, catálogos, usuarios,
  tablets, parámetros o lecturas del odómetro.

Los requisitos no funcionales no se cubren con casos de uso.
