# Módulo 2. Catálogos

Casos de uso de los clientes, los lugares, los proveedores, los contactos y los vehículos,
de la indisponibilidad de un vehículo y de la búsqueda en los catálogos. Las convenciones
están en `README.md`.

Los siete casos corren en la aplicación web. Ningún caso de este módulo corre en la
tablet. No llevan extensiones sin señal (R1) ni de tablet apagada (R3). Donde figura la
manager, también actúa el administrador. Dirección solo consulta (CU-02.07).

Reglas comunes a CU-02.01 a CU-02.05:

- **Alta, modificación y desactivación.** La manager da de alta un registro, cambia sus
  datos, lo desactiva y lo vuelve a activar.
- **Registro desactivado.** Se conserva (RF2.9). No se ofrece al elegir un registro en
  una reserva, un molde o un servicio nuevos, ni al cambiarlo. Las reservas, los moldes,
  los servicios, los cobros y los demás registros que ya lo usan lo conservan, y lo
  muestran marcado como desactivado.
- **Borrado.** Un registro que no figura en ningún otro registro del sistema se puede
  borrar. Uno que figura en alguno no se borra. Se desactiva (RF2.9). Lo que la manager
  borra queda en el registro de cambios con los valores que tenía (CU-10.03).
- **Nombre repetido.** Si ya existe un registro del mismo catálogo con el mismo nombre,
  el sistema muestra una advertencia y deja guardar.
- **Datos que faltan.** Si falta un dato obligatorio o un dato no es válido, el sistema
  indica el dato y no guarda.
- **Alta sin salir.** Desde una reserva, un molde o un servicio, la manager da de alta el
  registro que falta sin salir de lo que está cargando, con los mismos datos y reglas, y
  queda elegido.
- **Cambio de un registro en uso.** Vale para las reservas, los moldes y los servicios
  que lo usan. Llega a la tablet con la próxima versión publicada.
- **Registro de cambios.** Guarda quién cambió qué y cuándo, con el valor anterior y el
  nuevo (RF10.3, CU-10.03).
- **Datos de la empresa.** Los catálogos llevan datos reales de la empresa, algunos
  personales (RNF11). Nunca van al repositorio. Las pruebas y las demostraciones usan
  datos inventados (R24).
- **En la tablet.** Los catálogos no bajan a la tablet. Solo baja lo que lleva la hoja de
  ruta publicada, según R13. Cada caso indica qué.

## CU-02.01. Gestionar clientes

| Campo | Contenido |
|---|---|
| Código | CU-02.01 |
| Nombre | Gestionar clientes |
| Actor | Manager |
| Nivel | Breve |
| Requisitos | RF2.1, RF2.9 |
| Restricciones | R6, R13, R14, R15, R24 |

**Objetivo.** Dar de alta, modificar y desactivar los clientes que contratan las
reservas.

**Reglas.**

- **Datos.** El nombre y el tipo son obligatorios. El tipo es de una lista fija:
  agencia, hotel, empresa o particular. El teléfono y el correo, optativos.
- **Datos fiscales (R15).** El documento y la condición frente al IVA, optativos.
- **Sin acceso.** El cliente no tiene usuario en el sistema (R14).
- **Cliente desactivado.** Sus reservas y sus moldes lo conservan. Las reservas que
  genera un molde con el cliente desactivado lo llevan igual.
- **Desde dónde.** Desde el catálogo (CU-02.07), o sin salir de la reserva o del molde
  (CU-03.01, 3A; CU-03.02, 3A; CU-03.05, 3B; CU-03.06, 5C).
- **Datos visibles.** La manager y Dirección, en la web. El cliente no baja a la tablet
  (R13).

## CU-02.02. Gestionar lugares

| Campo | Contenido |
|---|---|
| Código | CU-02.02 |
| Nombre | Gestionar lugares |
| Actor | Manager |
| Nivel | Breve |
| Requisitos | RF2.2, RF2.9 |
| Restricciones | R4, R8, R13, R16, R24 |

**Objetivo.** Dar de alta, modificar y desactivar los puntos conocidos de la operación.

**Reglas.**

- **Datos.** El nombre, el tipo, el país y la ubicación en el mapa. Todos son
  obligatorios.
- **Tipo.** Se elige de la lista de tipos de lugar (CU-10.04), como aeropuerto, muelle,
  hotel, centro de esquí o ciudad. Es informativo. El sistema no lo compara con el tipo
  de traslado de las reservas.
- **Ubicación.** La manager la marca en el mapa. Es la que usan la llegada automática
  (CU-05.04, R8), la navegación de la tablet (CU-05.11, R16) y el mapa del servicio
  iniciado (CU-05.03).
- **País y cruce de frontera.** Una reserva con origen o destino en un lugar de Chile
  cruza la frontera (R4). Un cambio de país cambia el cruce de las reservas que usan el
  lugar y su advertencia de lista incompleta (RF3.8).
- **Uso.** El origen y el destino de una reserva o de un molde, y el lugar propio de
  subida o de bajada de un pasajero (CU-03.03, 3D). Las paradas de un servicio salen de
  esos lugares (CU-04.03).
- **Lugar desactivado.** Las reservas, los moldes, los pasajeros y las paradas que lo
  usan lo conservan.
- **Desde dónde.** Desde el catálogo (CU-02.07), o sin salir de la reserva, del molde o de
  la lista de pasajeros (CU-03.01, 5B; CU-03.02, 3A; CU-03.03, 3D; CU-03.05, 3B;
  CU-03.06, 5C).
- **Datos en la tablet.** El nombre y la ubicación de los lugares de las paradas bajan con
  la hoja de ruta publicada. El chofer los ve en el detalle de sus servicios y los
  lugares en el resumen de los ajenos (CU-05.01). Los lugares del catálogo no se borran de
  los días terminados. El lugar propio de cada pasajero se borra con sus datos (CU-05.14).

## CU-02.03. Gestionar proveedores

| Campo | Contenido |
|---|---|
| Código | CU-02.03 |
| Nombre | Gestionar proveedores |
| Actor | Manager |
| Nivel | Breve |
| Requisitos | RF2.3, RF2.9 |
| Restricciones | R13, R14, R24 |

**Objetivo.** Dar de alta, modificar y desactivar las empresas y los choferes
independientes a los que se tercerizan servicios.

**Reglas.**

- **Datos.** El nombre es obligatorio. El teléfono y el correo, optativos.
- **Sin acceso.** El proveedor no tiene usuario en el sistema. Recibe los datos de sus
  servicios exportados (CU-09.04, R14).
- **Proveedor que también es cliente.** Se carga en los dos catálogos, sin vínculo entre
  los dos registros. El vínculo y el saldo quedan para la expansión de finanzas.
- **Proveedor desactivado.** Sus servicios tercerizados lo conservan. No se ofrece al
  tercerizar (CU-04.07).
- **Desde dónde.** Desde el catálogo (CU-02.07), o sin salir del servicio (CU-04.07, 2A).
- **Datos en la tablet.** El nombre del proveedor baja con la hoja de ruta publicada. El
  chofer lo ve en el resumen de los servicios ajenos tercerizados, en lugar del vehículo y
  el chofer (CU-05.01, 5A). Sus datos de contacto no bajan a la tablet (R13).

## CU-02.04. Gestionar contactos

| Campo | Contenido |
|---|---|
| Código | CU-02.04 |
| Nombre | Gestionar contactos |
| Actor | Manager |
| Nivel | Breve |
| Requisitos | RF2.5, RF2.9 |
| Restricciones | R13, R14, R24 |

**Objetivo.** Dar de alta, modificar y desactivar los guías y TC que designan las
empresas contratantes para coordinar la búsqueda de los pasajeros.

**Reglas.**

- **Datos.** El nombre y el teléfono son obligatorios. El cliente que lo designa,
  optativo.
- **Sin acceso.** El contacto no tiene usuario en el sistema (R14).
- **Uso.** El contacto de una reserva o de un molde (CU-03.01, paso 7). Al elegirlo, el
  sistema ofrece primero los contactos del cliente de la reserva.
- **Contacto desactivado.** Las reservas y los moldes que lo usan lo conservan.
- **Datos personales.** El nombre y el teléfono del contacto son datos personales
  (RNF11).
- **Desde dónde.** Desde el catálogo (CU-02.07), o sin salir de la reserva o del molde
  (CU-03.01, 7A; CU-03.02, 3A; CU-03.05, 3B; CU-03.06, 5C).
- **Datos en la tablet.** El nombre y el teléfono del contacto bajan con la hoja de ruta
  publicada. Los ve solo el chofer asignado, en el detalle de la reserva, y los usa
  para llamar (CU-05.12). El resumen de los servicios ajenos no los muestra. La tablet los
  borra de los días terminados, una vez enviados sus hechos (CU-05.14, RF5.23, R13).

## CU-02.05. Gestionar vehículos

| Campo | Contenido |
|---|---|
| Código | CU-02.05 |
| Nombre | Gestionar vehículos |
| Actor | Manager |
| Nivel | Breve |
| Requisitos | RF2.6, RF2.9, RF4.19 |
| Restricciones | R6, R13, R24 |

**Objetivo.** Dar de alta, modificar y desactivar los vehículos de la flota propia.

**Reglas.**

- **Datos.** La patente, la categoría y la capacidad. Todos son obligatorios.
- **Patente.** No se repite entre los vehículos, activos o desactivados. Si se repite, el
  sistema indica el dato y no guarda.
- **Categoría.** Se elige de la lista de categorías de vehículo (CU-10.04).
- **Capacidad.** La cantidad de pasajeros que lleva, sin contar al chofer. Es un número
  entero mayor que cero. La usa el control de capacidad entre cada par de paradas
  (RF4.10).
- **Capacidad que baja (RF4.19).** Si la capacidad nueva es menor que la cantidad máxima
  de pasajeros a bordo entre dos paradas de un servicio del vehículo que no se inició ni
  está cancelado, al guardar el sistema advierte y lista esos servicios. Guarda la
  capacidad y marca esos servicios en conflicto. No se publican hasta que la manager los
  resuelve (CU-04.04, CU-04.05, CU-04.06, CU-04.07). Un servicio publicado muestra la
  marca de servicio en revisión por la oficina (RF5.26).
- **Vehículo desactivado.** No se ofrece al asignar un servicio (CU-04.02, CU-04.06), ni
  al asociar una tablet (CU-01.10), ni se propone como vehículo habitual de un chofer
  (CU-04.06). Sus servicios, sus turnos, sus recorridos y sus lecturas del odómetro se
  conservan (CU-08.02, CU-08.03).
- **Desactivar con servicios pendientes.** Si el vehículo tiene servicios asignados que no
  están finalizados ni cancelados, el sistema no lo desactiva y lista esos servicios. La
  manager los reasigna o los terceriza antes (CU-04.06, CU-04.07). Para una ausencia
  temporal, lo marca como no disponible (CU-02.06).
- **Tablet del vehículo desactivado.** Queda sin vehículo y no permite tomar turno hasta
  que la manager la asocia a otro (CU-01.10).
- **Vehículo habitual.** Es un dato del chofer (CU-01.07). Este caso no lo cambia.
- **Desde dónde.** Desde el catálogo (CU-02.07). Desde el vehículo, la manager lo marca
  como no disponible (CU-02.06) y registra el odómetro (CU-08.03).
- **Datos en la tablet.** La patente y la categoría bajan con la hoja de ruta publicada.
  Cualquier chofer las ve en el detalle de sus servicios y en el resumen de los ajenos
  (CU-05.01). No son datos de pasajeros y no se borran de los días terminados.

## CU-02.06. Marcar un vehículo como no disponible

| Campo | Contenido |
|---|---|
| Código | CU-02.06 |
| Nombre | Marcar un vehículo como no disponible |
| Actor | Manager |
| Nivel | Breve |
| Requisitos | RF2.7, RF4.19 |
| Restricciones | R5, R6, R9, R13, R18 |

**Objetivo.** Marcar un vehículo como no disponible entre dos fechas, y que el sistema
marque en conflicto los servicios que lo usan en ese período.

**Reglas.**

- **Período.** Desde una fecha y hora hasta otra, en la hora de la operación (R5). El fin
  es posterior al inicio. Si no, el sistema indica el dato y no guarda.
- **Motivo.** Texto libre, optativo.
- **Varios períodos.** Un vehículo puede tener varios períodos de indisponibilidad.
- **Efecto.** Mientras dura el período, el vehículo no figura libre (CU-04.02). Asignarlo
  a un servicio cuyo horario se superpone con el período deja el servicio en conflicto
  (RF4.10, CU-04.06, 5A).
- **Servicios en conflicto (RF4.19).** Al guardar el período, el sistema advierte y lista
  los servicios del vehículo que no se iniciaron ni están cancelados y cuyo horario se
  superpone con el período. Guarda el período y esos servicios quedan en conflicto, con
  el motivo y el período. Conservan su vehículo, su chofer y sus reservas, se destacan en
  el despacho y no se pueden publicar hasta que la manager los resuelva. Los resuelve
  cambiando su horario (CU-04.04) o su vehículo (CU-04.06), tercerizándolos (CU-04.07) o
  cancelándolos (CU-04.08).
- **Servicio publicado.** El chofer sigue viendo la última versión publicada, con la
  marca de servicio en revisión por la oficina (RF5.26). El arreglo se publica con
  CU-04.10.
- **Servicio iniciado.** No queda en conflicto. Si hace falta, la manager le cambia el
  vehículo (CU-04.06, 2A; `README.md`, "Servicio que no puede seguir en su vehículo").
- **Cambio o borrado del período.** La manager cambia las fechas y horas o borra el
  período. Los servicios que se superponen con el período nuevo quedan en conflicto. Los
  que estaban en conflicto solo por este período dejan de estarlo. Si uno estaba publicado
  y no tiene cambios pendientes, la marca de revisión se va con la sincronización.
- **Registro de cambios.** Guarda quién marcó, cambió o borró el período y cuándo
  (RF10.3).
- **Ocupación.** Los períodos de indisponibilidad cuentan en la ocupación de la flota. Un
  día que toca un período, entero o en parte, cuenta entero como no disponible
  (CU-09.06).
- **Sin avisos.** El caso no da avisos. Al chofer no se le comunica nada fuera de la
  publicación (R18).
- **Desde dónde.** Desde el vehículo (CU-02.05).
- **Datos visibles.** La manager y Dirección, en la web. El período y su motivo no bajan
  a la tablet (R13).

## CU-02.07. Buscar en un catálogo

| Campo | Contenido |
|---|---|
| Código | CU-02.07 |
| Nombre | Buscar en un catálogo |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF2.8 |
| Restricciones | R13, R24 |

**Objetivo.** Encontrar un registro de los clientes, los lugares, los proveedores, los
contactos o los vehículos.

**Reglas.**

- **Búsqueda.** El usuario elige el catálogo y escribe parte de un dato. Busca en el
  nombre, y además en la patente de los vehículos, en el país de los lugares, en el
  documento de los clientes y en el teléfono de los contactos y de los proveedores.
- **Filtros.** El tipo en los clientes y los lugares, la categoría en los vehículos y el
  cliente en los contactos.
- **Activos y desactivados.** Muestra los activos. El usuario pide ver también los
  desactivados, que figuran marcados.
- **Resultado.** Cada registro con sus datos. Desde un registro, el usuario abre su
  historial de cambios (CU-10.03). Desde un vehículo, sus períodos de indisponibilidad
  (CU-02.06), su uso (CU-08.02) y sus lecturas del odómetro (CU-08.03).
- **Al elegir un registro.** En una reserva, un molde o un servicio, la búsqueda ofrece
  solo los activos (CU-02.01 a CU-02.05).
- **Dirección.** Busca y consulta. No da de alta, no cambia ni desactiva nada.
- **Exportación.** El listado se exporta con CU-09.07.
- **Datos visibles.** La manager y Dirección, en la web, incluidos los datos fiscales de
  los clientes y los teléfonos de los contactos. La búsqueda no baja a la tablet (R13).
