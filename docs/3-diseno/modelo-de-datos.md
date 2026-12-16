# Modelo de datos

Las entidades de Transferer, sus datos y cómo se relacionan, por módulo. Cada módulo tiene
un diagrama entidad-relación en Mermaid, con los atributos principales y las relaciones,
y una tabla con las reglas que guarda la base y las notas de cada entidad. Los tipos
exactos y los índices se fijan al programar cada entrega.

## Criterios

- **Expansión de finanzas.** Cobro y Cotizacion no entran en la primera versión. La
  reserva conserva su monto, su moneda y quién cobra. Los criterios, las relaciones y las
  reglas que nombran cobros o cotizaciones valen con la expansión.
- **Estados derivados.** Ninguna entidad guarda el estado de una reserva, de un servicio,
  de su avance ni de su cobro, ni las marcas de conflicto o de cambios pendientes. Se
  calculan del plan y de los hechos vigentes (`estados.md`). Hay dos excepciones. Desde
  cuándo un servicio está en revisión, porque la marca sigue después de resolverse el
  conflicto, y el recorrido incompleto, que se conserva con la medición del servicio.
- **Solo agregado.** Los hechos y los cobros solo suman filas (R9). Un error se corrige
  con una fila nueva vinculada a la original. Las versiones publicadas, las
  recepciones y confirmaciones de versión, las conformidades con los términos, las
  posiciones, las cotizaciones y el registro de cambios (CU-10.03) también solo suman
  filas. En todas esas tablas la base impide modificar y borrar filas. Las posiciones de
  más de 12 meses solo se reducen (R7), con un rol de la base propio.
- **Nacen donde pasan.** Los turnos, los hechos, los cobros, las confirmaciones y las
  posiciones llevan un identificador único (UUID) creado donde nace el dato, en la tablet
  o en la web. El servidor ignora el que ya recibió (RNF2).
- **Doble hora.** Los hechos, los cobros, las confirmaciones, las posiciones y los turnos
  guardan la hora en que pasó y la hora de llegada al servidor (RNF3).
- **Versiones como foto.** Cada versión publicada guarda la hoja de ruta completa del día
  en JSON, la misma que baja a las tablets, con los servicios publicados, cada uno como se
  publicó por última vez. Contra la última se calculan los cambios pendientes y se revierten. La
  comparación entre versiones, que define la notificación, la confirmación y los cambios
  pendientes, cuenta solo los servicios publicados de un día que no terminó. El servidor
  entrega a cada tablet el detalle de todos los servicios (R13).
- **Montos con moneda.** Todo monto va con su moneda: ARS, CLP o USD (R10).
- **Desactivar.** Un registro de un catálogo o un usuario que se usa se desactiva y no se
  borra (RF2.9). Uno que nadie usa se puede borrar (CU-02). Los elementos de las listas
  configurables nunca se borran (CU-10.04).
- **Claves foráneas.** Toda clave foránea impide borrar la fila a la que apunta (PROTECT).
  Lo que la manager saca de un servicio se borra de forma explícita. Una parada que sale
  del itinerario queda retirada, porque los hechos la siguen referenciando.
- **Registro de cambios.** Las altas y los cambios de reservas, servicios, catálogos,
  usuarios, tablets, parámetros y lecturas del odómetro quedan en el registro de cambios,
  con quién y cuándo (RF10.3).
- **Escala.** Seis vehículos con una posición cada 30 segundos durante 14 horas dan unos
  10.000 puntos por día y unos 3,7 millones por año. PostgreSQL con PostGIS los maneja
  sin particiones ni tablas especiales.

## Fronteras entre módulos

Los módulos se ordenan de abajo hacia arriba. Una tabla solo apunta a tablas de su módulo
o de uno inferior.

| Nivel | Módulo | Apunta a |
|---|---|---|
| 1 | Configuración (parámetros y listas del módulo 10) | |
| 2 | Catálogos | Configuración |
| 3 | Cuentas, roles y dispositivos | Catálogos |
| 4 | Reservas | Catálogos, cuentas |
| 5 | Despacho | Reservas, catálogos, cuentas |
| 6 | Ejecución del servicio | Despacho, reservas, cuentas, configuración |
| 7 | Cobros (expansión de finanzas) | Ejecución, reservas, cuentas, configuración |
| 7 | Seguimiento de la flota | Despacho, cuentas, catálogos |
| 7 | Flota y personal | Catálogos, cuentas |
| 8 | Avisos, registro de cambios y tareas (módulo 10) | Cualquiera |

Reportes y estadísticas no tiene tablas propias. Va sobre todos los niveles y lee de
todos.

## Vista general

```mermaid
erDiagram
    Cliente ||--o{ Reserva : contrata
    Cliente |o--o{ Contacto : designa
    Contacto |o--o{ Reserva : coordina
    Lugar ||--o{ Reserva : "origen y destino"
    ReservaRecurrente |o--o{ Reserva : genera
    Reserva ||--|{ ParteReserva : "ida, vuelta"
    Reserva ||--o{ Pasajero : lleva
    Pasajero ||--o{ PasajeroEnParte : "lugar y vuelo propios"
    ParteReserva ||--o{ PasajeroEnParte : en
    ParteReserva ||--o{ ReservaEnServicio : "se reparte en"
    Servicio ||--o{ ReservaEnServicio : cubre
    Servicio ||--o{ Parada : itinerario
    Lugar ||--o{ Parada : en
    Vehiculo |o--o{ Servicio : "asignado a"
    Chofer |o--o{ Servicio : "asignado a"
    Proveedor |o--o{ Servicio : "tercerizado a"
    Servicio ||--o{ Hecho : registra
    Turno |o--o{ Hecho : "en el turno"
    Hecho |o--o{ Hecho : anula
    Reserva ||--o{ Cobro : recibe
    Hecho |o--o| Cobro : "cobro del chofer"
    Chofer ||--o{ Turno : toma
    Tablet ||--o{ Turno : en
    Vehiculo |o--o{ Tablet : "asociada a"
    Turno ||--o{ Posicion : registra
    Version ||--o{ ConfirmacionVersion : "confirmada en"
```

## Módulo 1. Cuentas, roles y dispositivos

```mermaid
erDiagram
    Usuario ||--o| Chofer : "si es chofer"
    Usuario ||--o{ LlaveAcceso : registra
    Usuario ||--o{ CodigoRecuperacion : obtiene
    Usuario ||--o{ Sesion : abre
    Chofer ||--o{ ConformidadTerminos : acepta
    Chofer ||--o{ Turno : toma
    Tablet ||--o{ Turno : en
    Vehiculo |o--o{ Tablet : "asociada a"
    Vehiculo ||--o{ Turno : "a cargo"
    Vehiculo |o--o{ Chofer : "habitual de"

    Usuario {
        uuid id PK
        texto nombre
        texto apellido
        texto usuario "único, nulo en un chofer"
        texto rol "manager, dirección, administrador o chofer"
        texto contrasena "resumen, inutilizable en un chofer"
        bool contrasena_provisional
        bool activo
    }
    LlaveAcceso {
        uuid id PK
        uuid usuario_id FK
        texto clave_publica
        fechahora alta
    }
    CodigoRecuperacion {
        uuid id PK
        uuid usuario_id FK
        texto codigo "resumen"
        fechahora usado
    }
    Sesion {
        uuid id PK
        uuid usuario_id FK
        texto equipo
        texto navegador
        fechahora inicio
        fechahora ultimo_uso
        fechahora cierre
    }
    Chofer {
        uuid usuario_id PK, FK
        texto telefono
        uuid vehiculo_habitual_id FK
        texto pin "resumen, nulo hasta elegirlo"
        fechahora pin_restablecido
    }
    ConformidadTerminos {
        uuid id PK
        uuid chofer_id FK
        texto version_terminos
        fechahora momento
    }
    Tablet {
        uuid id PK
        texto nombre
        texto credencial "resumen"
        uuid vehiculo_id FK
        fechahora ultima_sincronizacion
        fechahora revocada
    }
    Turno {
        uuid id PK "nace en la tablet"
        uuid chofer_id FK
        uuid tablet_id FK
        uuid vehiculo_id FK
        fechahora inicio
        fechahora cierre
        texto tipo_cierre "chofer, automático u otro chofer"
        fechahora fin_computado "en el cierre automático"
        fechahora llegada
    }
```

| Entidad | Reglas en la base | Notas |
|---|---|---|
| **Usuario** | `usuario` único entre los no nulos. CHECK: `rol` en la lista. CHECK: `usuario` nulo solo con rol chofer. | Un rol por usuario (RF1.8). El administrador tiene además los permisos de la manager. |
| **Chofer** | PK y FK a un usuario con rol chofer. | El PIN se elige en la tablet y sube al servidor (RF1.12). |
| **LlaveAcceso, CodigoRecuperacion, Sesion** | FK a Usuario. | El segundo paso y las sesiones de la web (RF1.2, RF1.5). |
| **ConformidadTerminos** | Solo agregado. | La aceptación de los términos con su versión (RF1.13). |
| **Tablet** | `credencial` única. | Revocada, deja de sincronizar (RF1.10). |
| **Turno** | CHECK: `cierre` posterior a `inicio`. CHECK: `tipo_cierre` en la lista. | Guarda el vehículo asociado a la tablet al tomar turno. El cierre automático cuenta hasta lo más tarde entre el último hecho y el último movimiento. Ese fin se calcula antes de reducir las posiciones y se conserva (CU-06.05). Sin señal, el turno nuevo puede llegar antes que el cierre del anterior. El servidor cierra el anterior al recibir el nuevo. |

## Módulo 2. Catálogos

```mermaid
erDiagram
    Cliente |o--o{ Contacto : designa
    Vehiculo ||--o{ PeriodoNoDisponible : tiene
    ElementoLista ||--o{ Vehiculo : categoria
    ElementoLista ||--o{ Lugar : tipo

    Cliente {
        uuid id PK
        texto nombre
        texto tipo "agencia, hotel, empresa o particular"
        texto telefono "optativo"
        texto email "optativo"
        texto documento "optativo"
        texto condicion_iva "optativo"
        bool activo
    }
    Contacto {
        uuid id PK
        uuid cliente_id FK "optativo"
        texto nombre
        texto telefono
        bool activo
    }
    Proveedor {
        uuid id PK
        texto nombre
        texto telefono "optativo"
        texto email "optativo"
        bool activo
    }
    Lugar {
        uuid id PK
        texto nombre
        uuid tipo_id FK
        texto pais "AR o CL"
        punto ubicacion
        bool activo
    }
    Vehiculo {
        uuid id PK
        texto patente "única"
        uuid categoria_id FK
        entero capacidad "sin el chofer"
        bool activo
    }
    PeriodoNoDisponible {
        uuid id PK
        uuid vehiculo_id FK
        fechahora desde
        fechahora hasta
        texto motivo "optativo"
    }
```

| Entidad | Reglas en la base | Notas |
|---|---|---|
| **Cliente** | CHECK: `tipo` en la lista. | Los datos fiscales son optativos. |
| **Contacto** | FK optativa a Cliente (CU-02.04). | |
| **Lugar** | CHECK: `pais` en AR o CL. FK a ElementoLista. | El tipo es un elemento de la lista de tipos de lugar. Lo controla la aplicación. Un lugar de Chile hace que la reserva cruce la frontera (R4). |
| **Vehiculo** | `patente` única. CHECK: `capacidad` mayor que cero. FK a ElementoLista. | La categoría es un elemento de la lista de categorías de vehículo. Lo controla la aplicación. |
| **PeriodoNoDisponible** | CHECK: `hasta` posterior a `desde`. | Un vehículo puede tener varios (RF2.7, CU-02.06). |

## Módulo 3. Reservas

```mermaid
erDiagram
    Cliente ||--o{ Reserva : contrata
    Contacto |o--o{ Reserva : coordina
    Lugar ||--o{ Reserva : "origen y destino"
    ReservaRecurrente |o--o{ Reserva : genera
    Cliente ||--o{ ReservaRecurrente : contrata
    Reserva ||--|{ ParteReserva : "ida, vuelta"
    Reserva ||--o{ Pasajero : lleva
    Pasajero ||--o{ PasajeroEnParte : "lugar y vuelo propios"
    ParteReserva ||--o{ PasajeroEnParte : en
    Lugar |o--o{ PasajeroEnParte : "lugar propio"
    Usuario |o--o{ ParteReserva : cancela

    Reserva {
        uuid id PK
        uuid cliente_id FK
        texto nombre_referencia
        texto tipo_traslado
        texto modalidad "grupal o individual"
        texto sentido "ida, vuelta o ida y vuelta"
        uuid origen_id FK
        uuid destino_id FK
        entero cantidad_pasajeros
        texto barco "embarque y desembarque"
        hora hora_barco
        texto quien_cobra "chofer, oficina o sin cargo"
        moneda moneda "ARS por defecto"
        monto monto "opcional"
        uuid contacto_id FK
        texto observaciones
        uuid recurrente_id FK
    }
    ParteReserva {
        uuid id PK
        uuid reserva_id FK
        texto parte "ida o vuelta"
        fechahora fecha_hora
        texto vuelo
        hora hora_vuelo
        fechahora cancelada
        uuid cancelada_por FK
        texto motivo_cancelacion
    }
    Pasajero {
        uuid id PK
        uuid reserva_id FK
        entero orden
        texto nombre
        texto apellido
        texto nacionalidad
        texto documento
        texto telefono
        texto observacion
    }
    PasajeroEnParte {
        uuid pasajero_id FK
        uuid parte_reserva_id FK
        uuid lugar_propio_id FK
        texto lugar_es "subida o bajada"
        texto vuelo
        hora hora_vuelo
    }
    ReservaRecurrente {
        uuid id PK
        uuid cliente_id FK
        json datos "los de una reserva, sin fecha"
        fecha desde
        fecha hasta
        texto dias_semana
        fecha cancelado_desde
    }
```

| Entidad | Reglas en la base | Notas |
|---|---|---|
| **Reserva** | CHECK: `tipo_traslado`, `modalidad`, `sentido`, `quien_cobra` y `moneda` en sus listas. CHECK: `cantidad_pasajeros` mayor que cero. CHECK: sin `monto` si es sin cargo y con `monto` si cobra el chofer. CHECK: `monto` mayor o igual que cero. | El nombre de referencia es obligatorio. |
| **ParteReserva** | Única por reserva y `parte`. CHECK: `parte` en ida o vuelta. CHECK: `motivo_cancelacion` y `cancelada_por` presentes si está cancelada. | Una reserva de ida o de vuelta tiene una parte, y una de ida y vuelta, dos. Cada parte tiene su fecha y hora, su vuelo y su cancelación (CU-03.04, 2A). La reserva queda cancelada cuando lo están todas sus partes. La vuelta posterior a la ida se valida en la aplicación. |
| **Pasajero** | FK a Reserva. | Todos sus datos son opcionales (RF3.7). |
| **PasajeroEnParte** | Única por pasajero y parte. CHECK: `lugar_es` en subida o bajada si hay lugar propio. | El lugar y el vuelo propios de un pasajero en cada parte, si difieren de los de la reserva (CU-03.03, 3D). Un lugar propio por parte. |
| **ReservaRecurrente** | CHECK: `hasta` posterior o igual a `desde`. Los datos del molde se validan en la aplicación al generar cada reserva, con las reglas de la reserva. | Es la única excepción a las FK y a los CHECK de los montos: los datos se guardan en JSON. Cada reserva generada se edita por separado y conserva el vínculo con el molde (RF3.12, RF3.13). `cancelado_desde` es el día desde el que el molde no genera más reservas (CU-03.06, 5A). |

## Módulo 4. Despacho

```mermaid
erDiagram
    Servicio ||--o{ Parada : itinerario
    Lugar ||--o{ Parada : en
    Servicio ||--o{ ReservaEnServicio : cubre
    ParteReserva ||--o{ ReservaEnServicio : "se reparte en"
    ReservaEnServicio ||--o{ PasajeroEnServicio : "cuáles"
    Pasajero ||--o{ PasajeroEnServicio : viaja
    Parada ||--o{ ReservaEnServicio : "sube o baja"
    Parada |o--o{ PasajeroEnServicio : "parada propia"
    Vehiculo |o--o{ Servicio : "asignado a"
    Chofer |o--o{ Servicio : "asignado a"
    Proveedor |o--o{ Servicio : "tercerizado a"
    Usuario |o--o{ Servicio : cancela
    Usuario ||--o{ Version : publica
    Version ||--o{ RecepcionVersion : "baja a"
    Tablet ||--o{ RecepcionVersion : recibe
    Version ||--o{ ConfirmacionVersion : "confirmada en"
    Chofer ||--o{ ConfirmacionVersion : confirma
    Tablet ||--o{ ConfirmacionVersion : "desde"

    Servicio {
        uuid id PK
        fecha dia
        fechahora inicio_estimado
        fechahora fin_estimado
        uuid vehiculo_id FK
        uuid chofer_id FK
        uuid proveedor_id FK "si está tercerizado"
        fechahora en_revision_desde
        fechahora cancelado
        uuid cancelado_por FK
        texto motivo_cancelacion "optativo"
    }
    Parada {
        uuid id PK
        uuid servicio_id FK
        entero orden
        uuid lugar_id FK
        fechahora retirada "nula mientras está en el itinerario"
    }
    ReservaEnServicio {
        uuid id PK
        uuid servicio_id FK
        uuid parte_reserva_id FK
        entero cantidad_pasajeros
        monto monto_a_cobrar "si cobra el chofer"
        moneda moneda_a_cobrar
        uuid parada_subida_id FK
        uuid parada_bajada_id FK
    }
    PasajeroEnServicio {
        uuid reserva_en_servicio_id FK
        uuid pasajero_id FK
        uuid parada_propia_id FK
    }
    Version {
        uuid id PK
        fecha dia
        entero numero
        json hoja_de_ruta "foto completa del día"
        fechahora publicada
        uuid publicada_por FK
    }
    RecepcionVersion {
        uuid version_id FK
        uuid tablet_id FK
        fechahora recibida
    }
    ConfirmacionVersion {
        uuid id PK "nace en la tablet"
        uuid version_id FK
        uuid chofer_id FK
        uuid tablet_id FK
        fechahora momento
        fechahora llegada
    }
```

| Entidad | Reglas en la base | Notas |
|---|---|---|
| **Servicio** | CHECK: `fin_estimado` posterior a `inicio_estimado`. CHECK: con proveedor, sin vehículo ni chofer. CHECK: `cancelado_por` presente si está cancelado. | Tiene vehículo y chofer, o proveedor. Sin ninguno de los dos está en borrador. `dia` es la fecha local de `inicio_estimado` y se calcula al guardar. Los choques con otros servicios (superposición, capacidad) se calculan en la aplicación y un cambio de la manager que los produce no se guarda (RF4.10). `en_revision_desde` se fija cuando un servicio publicado de un día que no terminó entra en conflicto. Se borra cuando el servicio queda sin conflicto y sin cambios pendientes, o cuando se inicia (RF5.26). La revisión por una cancelación pendiente en un servicio iniciado se deriva. |
| **Parada** | Única por servicio y `orden` entre las no retiradas. | Su hora se deriva. La de una subida es la de sus reservas, y la de la última parada, el fin estimado del servicio (CU-06.04). Una parada que sale del itinerario queda retirada y conserva sus hechos. |
| **ReservaEnServicio** | Única por servicio y parte. CHECK: `cantidad_pasajeros` mayor que cero. CHECK: `monto_a_cobrar` con `moneda_a_cobrar`. | Lo que lleva un servicio de una parte de la reserva. Una reserva repartida tiene una por servicio, con su cantidad de pasajeros y, si cobra el chofer, lo que cobra en ese servicio (RF4.6). En una ida y vuelta sin repartir, el monto entero va con la ida y la vuelta va sin monto (CU-04.03, 3A). En un servicio tercerizado, lo que cobraba el chofer lo cobra la oficina (CU-04.07, 3B). Quién cobra esa parte se deriva. Si la reserva cambia de moneda, el reparto deja de corresponder (RF4.19). |
| **PasajeroEnServicio** | Única por reserva en servicio y pasajero. | Qué pasajeros van en cada servicio, cuando el reparto lo indica, y la parada de los que tienen lugar propio. |
| **Version** | Solo agregado. Única por `dia` y `numero`. | La hoja de ruta publicada de un día, numerada (RF4.11). Guarda la foto de cada servicio publicado, como se publicó por última vez. Los cambios pendientes salen de compararla con los datos actuales. Los servicios que cambió una versión salen de compararla con la anterior (CU-04.11). |
| **RecepcionVersion, ConfirmacionVersion** | Solo agregado. Única por versión y tablet en la recepción. | Qué versión recibió cada tablet y si el chofer confirmó que la vio (RF4.13, RF5.5). |

## Módulo 5. Ejecución del servicio

```mermaid
erDiagram
    Servicio ||--o{ Hecho : registra
    Turno |o--o{ Hecho : "en el turno"
    Usuario |o--o{ Hecho : "registrado por la manager"
    Parada |o--o{ Hecho : "llegada"
    ParteReserva |o--o{ Hecho : "a bordo, entrega"
    Hecho |o--o{ Hecho : anula
    ElementoLista |o--o{ Hecho : "motivo o tipo"

    Hecho {
        uuid id PK "nace en la tablet o en la web"
        uuid servicio_id FK
        texto tipo "llegada, a bordo, no se presentó, entrega, incidencia o anulación"
        texto origen "automático, chofer o manager"
        uuid turno_id FK
        uuid registrado_por FK "la manager"
        uuid parada_id FK
        uuid parte_reserva_id FK
        entero cantidad_pasajeros
        uuid elemento_lista_id FK "motivo o tipo de incidencia"
        texto texto "optativo"
        uuid anula_id FK
        punto posicion "solo en la llegada automática"
        fechahora momento
        fechahora llegada
    }
```

| Entidad | Reglas en la base | Notas |
|---|---|---|
| **Hecho** | Solo agregado, garantizado por la base (sin UPDATE ni DELETE). CHECK: `tipo` y `origen` en sus listas. CHECK: con turno si el origen es automático o chofer, y con `registrado_por` si es la manager. CHECK: `parada_id` en la llegada, `parte_reserva_id` en los hechos de una reserva y `anula_id` en la anulación. | Nunca se modifica ni se borra (R9). Una anulación apunta al anulado. Un hecho puede tener más de una anulación. El chofer de un hecho de la tablet es el de su turno. El hecho apunta a la parte de la reserva y a la parada, que se conservan aunque la reserva salga del servicio. Con la expansión de finanzas suma los tipos cobro y cobro no realizado. El hecho de cobro crea un cobro (módulo 7), que se anula solo con el hecho de anulación (CU-07.06, 1A). |

## Módulo 6. Seguimiento de la flota

```mermaid
erDiagram
    Turno ||--o{ Posicion : registra
    Vehiculo ||--o{ Posicion : "de"
    Servicio ||--o| MedicionServicio : "kilómetros y horas"

    Posicion {
        uuid id PK "nace en la tablet"
        uuid turno_id FK
        uuid vehiculo_id FK
        punto punto
        decimal precision
        fechahora momento
        fechahora llegada
    }
    MedicionServicio {
        uuid servicio_id PK, FK
        decimal kilometros
        decimal horas_uso
        bool recorrido_incompleto
        fechahora calculada
    }
```

| Entidad | Reglas en la base | Notas |
|---|---|---|
| **Posicion** | Solo agregado, salvo la reducción de R7. | Se registra durante el turno (RF6.1). Las de más de 12 meses se reducen a lo que fija R7 (RF6.8). |
| **MedicionServicio** | CHECK: `kilometros` y `horas_uso` mayores o iguales que cero. | Un cálculo guardado, con la marca de recorrido incompleto, que se rehace cuando llegan posiciones o cambia el servicio (RF6.5). Se calcula antes de reducir las posiciones y la reducción no lo rehace (CU-06.05). Los totales por vehículo y por chofer suman los de sus servicios. |

## Módulo 7. Cobros

Queda para la expansión de finanzas y no entra en la primera versión. Cobro y Cotizacion
se conservan como diseño de esa expansión.

```mermaid
erDiagram
    Reserva ||--o{ Cobro : recibe
    Hecho |o--o| Cobro : "cobro del chofer"
    Chofer |o--o{ Cobro : cobra
    Cobro |o--o{ Cobro : "corrige o anula"
    ElementoLista |o--o{ Cobro : "medio de pago"
    Usuario |o--o{ Cobro : registra
    Usuario |o--o{ Cotizacion : carga

    Cobro {
        uuid id PK "nace en la tablet o en la web"
        uuid reserva_id FK
        uuid hecho_id FK "si lo registró el chofer"
        texto quien_cobro "chofer u oficina"
        uuid chofer_id FK
        moneda moneda
        monto monto
        uuid medio_pago_id FK
        decimal cotizacion "si la moneda es otra"
        moneda moneda_cubierta
        monto monto_cubierto "nulo sin cotización"
        uuid corrige_id FK
        bool anulacion
        uuid registrado_por FK
        fechahora momento
        fechahora llegada
    }
    Cotizacion {
        uuid id PK
        moneda moneda
        moneda moneda_base "ARS"
        decimal valor
        fecha fecha_publicacion
        fechahora vigente_desde
        texto fuente "BCRA o manager"
        uuid cargada_por FK "nulo en la carga automática"
    }
```

| Entidad | Reglas en la base | Notas |
|---|---|---|
| **Cobro** | Solo agregado, garantizado por la base. `hecho_id` único entre los no nulos. CHECK: con `chofer_id` si cobró el chofer. CHECK: una anulación lleva `corrige_id`. CHECK: una corrección o una anulación no lleva `hecho_id`. CHECK: `registrado_por` nulo solo si viene de la tablet. CHECK: `monto` mayor que cero, salvo en una anulación. CHECK: `monto_cubierto` con `moneda_cubierta`. | Una corrección es un cobro nuevo que apunta al original y lo reemplaza. La anulación de un cobro de la oficina también apunta al original (RF7.7). Una corrección no cambia la reserva ni el chofer. Un cobro sin cuánto cubre, o con lo que cubre en una moneda distinta de la actual de la reserva, queda señalado. Se deriva. |
| **Cotizacion** | Solo agregado. CHECK: `valor` mayor que cero. CHECK: `moneda_base` ARS y distinta de `moneda`. | La vigente de un par es la última con `vigente_desde` anterior al momento. La cotización de un par sin ARS va solo en el cobro. |

## Módulo 8. Flota y personal

```mermaid
erDiagram
    Vehiculo ||--o{ LecturaOdometro : tiene
    Usuario ||--o{ LecturaOdometro : registra

    LecturaOdometro {
        uuid id PK
        uuid vehiculo_id FK
        fechahora momento
        entero kilometros
        uuid registrada_por FK
    }
```

| Entidad | Reglas en la base | Notas |
|---|---|---|
| **LecturaOdometro** | CHECK: `kilometros` mayor o igual que cero. | No cambia los kilómetros calculados de los servicios. |

Las horas trabajadas salen de los turnos, con el fin conservado del cierre automático
(RF8.1). Los kilómetros y las horas de uso, de las mediciones de los servicios. Los días
en que un vehículo estuvo activo, para la ocupación, salen del registro de cambios.

## Módulo 9. Reportes y estadísticas

Sin entidades propias. Los reportes y las exportaciones leen las de los otros módulos.

## Módulo 10. Transversales y configuración

```mermaid
erDiagram
    Usuario |o--o{ RegistroCambio : hace
    Servicio |o--o{ Aviso : "sobre"
    Parada |o--o{ Aviso : "sobre"
    Vehiculo |o--o{ Aviso : "sobre"
    Chofer |o--o{ Aviso : "sobre"
    Usuario ||--o{ SuscripcionNotificaciones : "en cada celular"

    SuscripcionNotificaciones {
        uuid id PK
        uuid usuario_id FK
        texto sesion "la sesión que la activó"
        texto endpoint
        texto p256dh
        texto auth
        fechahora creada
    }
    Aviso {
        uuid id PK
        texto tipo
        texto destinatario "manager o administrador"
        uuid servicio_id FK
        uuid vehiculo_id FK
        uuid chofer_id FK
        uuid parada_id FK
        punto posicion
        fechahora detenido_desde
        texto tarea
        texto error
        texto detalle
        fechahora generado
    }
    RegistroCambio {
        uuid id PK
        uuid usuario_id FK "nulo si lo hizo el sistema"
        texto entidad
        texto entidad_id
        texto accion "alta, cambio o borrado"
        json antes
        json despues
        fechahora momento
    }
    Parametro {
        texto clave PK
        texto valor
        texto unidad
    }
    ElementoLista {
        uuid id PK
        texto lista "tipo de incidencia, categoría de vehículo, tipo de lugar o, con la expansión de finanzas, medio de pago o motivo de cobro no realizado"
        texto nombre
        entero orden
        bool activo
    }
    EjecucionTarea {
        uuid id PK
        texto tarea
        fechahora inicio
        fechahora fin
        texto resultado "correcta o falla"
        texto error
    }
```

| Entidad | Reglas en la base | Notas |
|---|---|---|
| **Aviso** | CHECK: `destinatario` y `tipo` en la lista. | Nunca cambia reservas, asignaciones ni servicios. La parada evita repetir el aviso de llegada (CU-06.04). |
| **SuscripcionNotificaciones** | `endpoint` único. | La suscripción a Web Push de un celular, atada a la sesión que la activó (ADR 0011). Se borra al cerrar esa sesión, cuando la sesión vence o se cierra desde otro lado, cuando el usuario se desactiva o cuando el navegador la da de baja. |
| **RegistroCambio** | Solo agregado. CHECK: `accion` en la lista. | La entidad se guarda por nombre, sin clave foránea, para registrar cualquier tabla. `antes` y `despues` guardan los datos como se muestran, el nombre del registro y las claves de sus relaciones, para el historial. Los secretos figuran sin valor (R23). |
| **Parametro** | CHECK por parámetro: valores mayores que cero (CU-10.04). CHECK: `clave` en la lista de parámetros. | Una fila por parámetro desde la instalación, con su unidad fija. La hora del cierre va como HH:MM; los demás, enteros. |
| **ElementoLista** | Único por `lista` y `nombre`. | Las listas configurables de CU-10.04. Un elemento se desactiva y nunca se borra. |
| **EjecucionTarea** | CHECK: `resultado` en la lista. | Cada corrida de una tarea automática. La última copia nocturna correcta es la que se le confirma a la tablet (CU-05.13). Una tarea que no corrió a su hora cuenta como falla (CU-10.05). |
