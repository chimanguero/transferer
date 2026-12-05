# Diagramas de estados

Cómo avanza cada cosa que se trabaja en Transferer: la reserva, el servicio, el avance de
un servicio en su itinerario, el cobro, el turno y la publicación del día. Cada sección
tiene un diagrama y una tabla con las situaciones de cada estado, lo que hace el sistema y
el estado que resulta.

Ningún estado se escribe a mano. Se derivan de las acciones de la manager y de los hechos
del servicio (R6, R8). El chofer registra hechos y nunca cambia a mano el estado de un
servicio (R6). Un servicio iniciado es un servicio en espera o en curso. Los diagramas
están en Mermaid.

## Estados y marcas

Una cosa está en un solo estado a la vez. Una marca se suma al estado y se va sola cuando
deja de corresponder.

| Marca | De qué | Cuándo |
|---|---|---|
| **En conflicto** | Servicio | Deja de cumplir RF4.10 o alguna regla de RF4.19. No se publica hasta resolverse. |
| **Cambios pendientes** | Servicio | Cambió después de publicado. Se publican o se revierten (CU-04.10). |
| **En revisión** | Servicio, en la tablet | Entró en conflicto después de publicado. Sigue hasta que se publica el arreglo o la reversión saca el conflicto. El chofer ve la marca y la última versión publicada (RF5.26). |
| **Recorrido incompleto** | Servicio | La tablet se apagó durante el servicio (CU-06.03, CU-08.02). |
| **Señalado** | Cobro | No tiene cuánto cubre y no suma. Se va cuando la manager lo corrige (CU-07.06, 2C). |
| **Destacado** | Cobro | Es de una reserva sin cargo, o de una que pasó a serlo. Se va si una corrección lo pasa a otra reserva o si la reserva deja de ser sin cargo (CU-07.06, 2D). |

## Servicio

```mermaid
stateDiagram-v2
    state "Borrador" as Borrador
    state "Planificado" as Planificado
    state "Publicado" as Publicado
    state "En espera" as EnEspera
    state "En curso" as EnCurso
    state "Finalizado" as Finalizado
    state "Cobrado" as Cobrado
    state "Cancelado" as Cancelado

    [*] --> Borrador: armar (CU-04.03)
    Borrador --> Planificado: asignar vehículo y chofer, o tercerizar
    Planificado --> Borrador: asignar solo vehículo o solo chofer a un tercerizado (CU-04.06, 3B y 3C)
    Planificado --> Publicado: publicar el día o el cambio
    Publicado --> EnEspera: primer hecho, incluida la llegada automática
    Publicado --> EnCurso: primer hecho con pasajeros a bordo
    EnEspera --> EnCurso: pasajeros a bordo
    EnEspera --> Finalizado: cada reserva con entrega o ausencia (CU-05.07, 1C)
    EnCurso --> Finalizado: entrega o ausencia de la última reserva
    EnCurso --> EnEspera: se anula el único registro de pasajeros a bordo
    Finalizado --> Cobrado: cobrada la última reserva con monto
    Cobrado --> Finalizado: una reserva queda pendiente
    Cobrado --> EnCurso: se anula una entrega y subió algún pasajero
    Finalizado --> EnCurso: se anula una entrega y subió algún pasajero
    Finalizado --> EnEspera: se anula una entrega y no subió ningún pasajero
    Cobrado --> EnEspera: se anula una entrega y no subió ningún pasajero
    Finalizado --> EnCurso: se anula una ausencia y subió algún pasajero
    Finalizado --> EnEspera: se anula una ausencia y no subió ningún pasajero
    Cobrado --> EnCurso: se anula una ausencia y subió algún pasajero
    Cobrado --> EnEspera: se anula una ausencia y no subió ningún pasajero
    EnEspera --> Publicado: se anula el único hecho
    EnCurso --> Publicado: se anula el único hecho
    Finalizado --> Publicado: se anula el único hecho
    Cobrado --> Publicado: se anula el único hecho
    Borrador --> Cancelado: cancelar (CU-04.08)
    Planificado --> Cancelado: cancelar
    Publicado --> Cancelado: publicar la cancelación (CU-04.08, 5A)
    Cancelado --> [*]
    Cobrado --> [*]
```

**Borrador.** Armado con una o varias reservas, sus paradas y su horario. Le falta el
vehículo, el chofer o los dos, y no está tercerizado.

**Planificado.** Tiene vehículo y chofer, o está tercerizado. Todavía no se publicó.

**Publicado.** Está en la última versión de la hoja de ruta y baja a las tablets. No se
inició. Si la manager lo cancela, sigue publicado, con la cancelación pendiente, hasta
que la publica o la revierte.

**En espera.** Se inició con su primer hecho (una llegada, automática o a mano, o
cualquier otro) y todavía no subió ningún pasajero.

**En curso.** Subió algún pasajero y falta la entrega o la ausencia de alguna reserva.

**Finalizado.** Cada reserva del servicio tiene su entrega o su ausencia registrada.

**Cobrado.** Finalizado, y todas sus reservas con monto están cobradas. Las reservas sin
cargo y sin monto no cuentan. Un servicio finalizado sin reservas con monto queda
finalizado.

**Cancelado.** La manager lo canceló antes de publicarlo, o se publicó su cancelación
antes de que el servidor supiera que se inició. Es final.

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| Borrador | Un cambio en una reserva rompe RF4.10 o lo deja sin reservas | El servicio conserva lo que tiene y se destaca en el despacho | Borrador, en conflicto |
| Borrador | Se cancelan todas sus reservas | Queda sin reservas | Borrador, en conflicto |
| Planificado | El vehículo pasa a no disponible | El servicio conserva el vehículo | Planificado, en conflicto |
| Planificado | En conflicto al publicar | Queda afuera de la versión y figura en el resumen | Planificado, en conflicto |
| Planificado | Se arma después de publicado el día | El armado queda como cambio pendiente | Planificado, cambios pendientes |
| Planificado | Está tercerizado y la manager le asigna solo el vehículo o solo el chofer | La asignación reemplaza al proveedor (CU-04.06, 3B y 3C) | Borrador |
| Publicado | La manager cambia el servicio o una de sus reservas | El chofer sigue con la versión anterior | Publicado, cambios pendientes |
| Publicado | Un cambio lo deja en conflicto | La tablet muestra la marca, sin el detalle. Sigue hasta que se publica el arreglo o la reversión saca el conflicto (RF5.26) | Publicado, en conflicto, en revisión |
| Publicado, en revisión | La manager resuelve el conflicto | La marca de conflicto se va. El arreglo queda pendiente de publicar y la marca de revisión sigue hasta que se publica (CU-04.04, 6A) | Publicado, cambios pendientes, en revisión |
| Publicado | La manager revierte los cambios | Vuelve a la última versión publicada, sin versión nueva | Publicado |
| Publicado | Pasa la hora de la parada sin llegada | Aviso a la manager (RF6.6) | Publicado |
| Publicado | La tablet no recibió la versión | La manager lo ve en la recepción (CU-04.11) | Publicado |
| Publicado | Está tercerizado | La manager registra los hechos en lugar del chofer (CU-04.13) | Publicado, hasta el primer hecho |
| Publicado | La manager cancela el servicio | La cancelación queda pendiente de publicar. El chofer sigue con la versión anterior (CU-04.08, 5A) | Publicado, cambios pendientes |
| Publicado, con la cancelación pendiente | La manager publica la cancelación | La versión nueva lleva la cancelación (CU-04.10, 6B) | Cancelado |
| Publicado, con la cancelación pendiente | La manager revierte la cancelación | Vuelve a la última versión publicada, con sus reservas, su vehículo y su chofer | Publicado |
| Publicado, con la cancelación pendiente | La manager intenta otro cambio del servicio | El sistema no lo permite. La cancelación solo se publica o se revierte (CU-04.08, 5A) | Sin cambio |
| Publicado, con la cancelación pendiente | Se inicia antes de publicarse la cancelación | La cancelación se revierte sola. Si no se puede revertir (CU-04.10, 3F), el servicio queda en conflicto y la manager recibe un aviso (CU-04.10, 4E). No se reintenta sola. La manager libera lo que choca en el otro servicio y vuelve a revertir | En espera o en curso. Si no se pudo revertir, en conflicto y con la cancelación pendiente |
| Publicado | Termina la jornada sin que se inicie, incluido un tercerizado sin hechos | Aviso a la manager (RF1.21) | Publicado |
| En espera o en curso | La manager intenta cambiar reservas, paradas, horario o asignación | El sistema no lo permite, salvo el cambio de vehículo en curso (CU-04.06, 2B) | Sin cambio |
| En espera, en curso, finalizado o cobrado | La manager cambia el monto, la moneda o el sin cargo de una de sus reservas | Se guarda sin publicación (CU-03.02, 5C). En espera o en curso, baja a la tablet cuando el servicio queda finalizado. El estado de cobro se recalcula | Sin cambio en espera o en curso. Finalizado o cobrado, según el estado de cobro |
| En espera o en curso | El cambio de una de sus reservas cambia el reparto del monto o lo que cobra el proveedor | El servicio no cambia. Queda en conflicto para que lo resuelva la oficina (CU-03.02, 5C) | Sin cambio, en conflicto |
| En espera o en curso | Se anula su único hecho | Vuelve a publicado. La manager puede volver a cambiarlo | Publicado |
| En espera o en curso | Tenía cambios pendientes | Ya no se publican. La manager puede revertirlos | Sin cambio |
| En espera o en curso | Otro chofer toma turno en la tablet donde el chofer del servicio tiene el turno abierto (cambio de chofer en curso) | Aviso a la manager. El servicio pasa a ser del chofer nuevo. El cambio baja a todas las tablets. La asignación no cambia | Sin cambio |
| En espera, en curso, finalizado o cobrado | Llega un hecho que el chofer anterior registró sin saber del cambio de chofer o de vehículo en curso | El servidor lo guarda y la manager lo ve en los hechos del servicio. Si su hora es anterior al cambio, cuenta. Si es posterior, se guarda y se ve sin cambiar el estado. El corte por la hora del cambio vale solo para los hechos que llegan al servidor después de registrado el cambio. Los ya recibidos siguen contando (R9; CU-05.03, 1D; CU-05.13, 3B) | El que se derive de los hechos que cuentan |
| En espera o en curso | El servicio sigue en otro vehículo (cambio de vehículo en curso) | La manager reasigna vehículo y chofer. Los hechos quedan. Se publica en el momento | Sin cambio |
| En espera o en curso | El vehículo queda detenido fuera de una parada | Aviso a la manager | Sin cambio |
| En espera o en curso | La tablet no tiene señal | Los hechos se guardan en la tablet y suben con la señal | Sin cambio en el servidor hasta que llegan |
| En espera o en curso | La tablet se apaga | No se pierde nada. Las horas de uso cuentan el tiempo apagado. Los kilómetros del período sin posiciones, en línea recta (CU-06.03) | Sin cambio, recorrido incompleto |
| En espera o en curso | Termina la jornada | Aviso a la manager (RF1.21) | Sin cambio |
| En espera o en curso | Un hecho está mal | El chofer o la manager lo anulan con un hecho nuevo (R9) | El que se derive de los hechos que quedan |
| Publicado o iniciado | Llega un hecho registrado sin señal después de un cambio publicado del servicio, incluido el paso a otro chofer o a otro vehículo | El servidor lo guarda y la manager lo ve en los hechos del servicio (CU-04.12). Cuenta sobre la versión nueva. En un cambio de chofer o de vehículo en curso, el hecho del chofer anterior con hora posterior al cambio se guarda y se ve sin cambiar el estado. El corte vale solo para los hechos que llegan al servidor después de registrado el cambio (R9). Las reservas y las asignaciones no cambian (R6, CU-05.13, 3B) | El que se derive de los hechos |
| Cancelado | Llega un hecho registrado sin señal antes de que bajara la cancelación | El servidor lo guarda y la manager lo ve en los hechos del servicio, sin cambiar el estado (CU-04.10, 4E; CU-05.13, 3B) | Cancelado |
| Finalizado | Falta cobrar alguna reserva | La reserva figura pendiente en cobros (CU-07.01) | Finalizado |
| Finalizado | El chofer registra que no cobró | La reserva sigue pendiente, con el motivo | Finalizado |
| Cobrado | Se corrige, se anula o se señala un cobro, o cambia el monto de una reserva, y una reserva queda pendiente | El estado de cobro se recalcula | Finalizado |
| Cancelado | Sus reservas | Salen del servicio y figuran no cubiertas o cubiertas en parte | Cancelado |
| Cancelado | Tenía cobros | Los cobros se conservan (R9) | Cancelado |

## Reserva

```mermaid
stateDiagram-v2
    state "No cubierta" as NoCubierta
    state "Cubierta en parte" as EnParte
    state "Cubierta" as Cubierta
    state "Iniciada" as Iniciada
    state "Finalizada" as Finalizada
    state "Cancelada" as Cancelada

    [*] --> NoCubierta: crear, copiar o generar del molde
    NoCubierta --> EnParte: un servicio cubre parte de los pasajeros
    NoCubierta --> Cubierta: los servicios cubren todos los pasajeros
    EnParte --> Cubierta: se ubican los pasajeros que faltan
    Cubierta --> EnParte: aumenta la cantidad de pasajeros o sale de un servicio
    EnParte --> NoCubierta: sale de todos sus servicios
    Cubierta --> NoCubierta: sale de todos sus servicios
    Cubierta --> Iniciada: se inicia uno de sus servicios
    EnParte --> Iniciada: se inicia uno de sus servicios
    Iniciada --> Cubierta: se anula el único hecho
    Iniciada --> EnParte: se anula el único hecho
    Iniciada --> Finalizada: todas sus partes y pasajeros cubiertos por servicios finalizados o cobrados
    Finalizada --> Iniciada: se anula una entrega
    Finalizada --> Iniciada: se anula una ausencia
    Finalizada --> Cubierta: se anula el único hecho
    Finalizada --> EnParte: se anula el único hecho
    NoCubierta --> Cancelada: cancelar (CU-03.04)
    EnParte --> Cancelada: cancelar
    Cubierta --> Cancelada: cancelar
    Finalizada --> [*]
    Cancelada --> [*]
```

**No cubierta.** Ningún servicio lleva a sus pasajeros.

**Cubierta en parte.** Los servicios llevan a algunos de sus pasajeros (RF4.2).

**Cubierta.** Los servicios llevan a todos sus pasajeros.

**Iniciada.** Se inició alguno de los servicios que la cubren.

**Finalizada.** Todas sus partes y todos sus pasajeros están cubiertos por servicios
finalizados o cobrados.

**Cancelada.** La manager la canceló. No se reactiva. Para repetirla, se copia.

El estado de cobro es otro eje y tiene su propio diagrama, en la sección "Cobro".

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| No cubierta | Cruza a Chile sin la lista de pasajeros completa | Advertencia que no impide publicar (RF3.8) | Sin cambio |
| No cubierta | La cobra la oficina y no tiene monto | Advertencia (RF3.18) | Sin cambio |
| Cubierta en parte | La manager la reparte entre varios servicios | Cada servicio lleva su parte de los pasajeros y, si cobra el chofer, su parte del monto | Cubierta cuando se ubican todos |
| Cubierta | Cambia la hora, el origen o el destino | Pasa a la parada que corresponde o a una propia. Sus servicios publicados quedan con cambios pendientes | Cubierta |
| Cubierta | Un cambio rompe las reglas de un servicio | El servicio queda en conflicto. La reserva sigue en él | Cubierta |
| Cubierta | Se cancela uno de sus servicios | Sale de ese servicio | Cubierta en parte o no cubierta |
| Cubierta | Es de ida y vuelta y se cancela una parte | La otra parte sigue vigente | Según lo que cubre la parte que queda |
| Iniciada | La manager intenta cambiarla o cancelarla | El sistema no lo permite en lo que toca al itinerario de un servicio iniciado o a lo que ve la tablet. La vuelta se puede cambiar o cancelar mientras su servicio no se inició (CU-03.02, 5C) | Sin cambio |
| Iniciada o finalizada | La manager cambia el monto, la moneda o el sin cargo | Se guarda sin publicación. Con el servicio iniciado, baja a la tablet cuando el servicio queda finalizado, y el reparto del monto o lo que cobra el proveedor queda en conflicto. El estado de cobro se recalcula (CU-03.02, 5C) | Sin cambio |
| Iniciada | Los pasajeros no se presentaron | El chofer registra la ausencia | Finalizada cuando terminan sus servicios |
| Iniciada | Sus servicios terminan y le quedan pasajeros o una parte sin cubrir | No queda finalizada | Iniciada |
| Finalizada | Tiene cobro pendiente | Figura pendiente en cobros | Finalizada |
| Cancelada | Tenía cobros | Se conservan (R9). Nunca figura como pendiente | Cancelada |
| Cancelada | Recibe cobros de la oficina | Se registran. Ningún servicio la cubre (CU-07.02, 1A) | Cancelada |
| Cancelada | Venía de un molde | Se cancela solo esa reserva. Los otros días siguen | Cancelada |

## Avance en el itinerario

Lo que registra el chofer en cada parada y en cada reserva de un servicio. De esto se
deriva el estado del servicio.

### Parada

```mermaid
stateDiagram-v2
    direction LR
    state "Sin visitar" as SinVisitar
    state "Visitada" as Visitada
    [*] --> SinVisitar
    SinVisitar --> Visitada: llegada automática o a mano
    Visitada --> SinVisitar: se anula la llegada
```

### Reserva en el servicio

```mermaid
stateDiagram-v2
    direction LR
    state "Por subir" as PorSubir
    state "A bordo" as ABordo
    state "Entregada" as Entregada
    state "No se presentó" as Ausente
    [*] --> PorSubir
    PorSubir --> ABordo: pasajeros a bordo
    PorSubir --> Ausente: no se presentó
    PorSubir --> Entregada: entrega sin pasajeros a bordo registrados (CU-05.07, 1C)
    ABordo --> Entregada: entrega
    ABordo --> PorSubir: se anula el registro
    Entregada --> ABordo: se anula la entrega
    Entregada --> PorSubir: se anula una entrega sin pasajeros a bordo registrados
    Ausente --> PorSubir: se anula la ausencia
```

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| Sin visitar | El vehículo se detiene cerca de la parada el tiempo configurado | La tablet registra la llegada sola, como hecho automático (R8) | Visitada |
| Sin visitar | La llegada no se detectó | El chofer la registra a mano | Visitada |
| Sin visitar | El chofer cambia el orden de las paradas | Las llegadas se registran en cualquier orden, sin advertencias | Visitada |
| Sin visitar | Después de la llegada a otra parada del mismo lugar, el vehículo sigue detenido en su radio | Sin regla especial. La tablet registra la llegada como en cualquier parada, con la hora en que la detecta (CU-05.04, 2G) | Visitada |
| Visitada | La llegada se detectó mal | El chofer o la manager la anulan con un hecho nuevo | Sin visitar |
| Visitada | La oficina y la tablet registran la misma llegada | Quedan las dos (R9). El chofer anula la automática o la manager anula una de las dos desde la web (CU-05.04, 3B) | Visitada |
| Por subir | La reserva está repartida | Se registra la parte de este servicio | A bordo |
| A bordo | La cobra el chofer | Registra el cobro o que no cobró, con el motivo. Sale de lo que falta registrar | A bordo |
| Cualquiera | La oficina y la tablet registran el mismo hecho | Quedan los dos (R9). La manager anula el que sobra (CU-04.13, 6B) | El que se derive de los hechos que quedan |
| Entregada o no se presentó | Cada reserva está entregada o no se presentó | El servicio queda finalizado | Sin cambio |

## Cobro

```mermaid
stateDiagram-v2
    state "En la tablet" as EnTablet
    state "Registrado" as Registrado
    state "Corregido" as Corregido
    state "Anulado" as Anulado

    [*] --> EnTablet: el chofer registra lo recibido (CU-05.08)
    [*] --> Registrado: la manager lo registra en lugar del chofer (CU-04.13, 3A)
    [*] --> Registrado: la oficina registra un cobro de la oficina o de un proveedor (CU-07.02)
    EnTablet --> Registrado: llega al servidor (CU-05.13)
    EnTablet --> Anulado: el chofer lo anula antes de enviarlo (CU-05.10)
    Registrado --> Corregido: la manager lo corrige (CU-07.06)
    Corregido --> Corregido: la manager lo vuelve a corregir (CU-07.06, 2A)
    Registrado --> Anulado: se anula por mal registrado (CU-05.10, CU-07.06)
    Corregido --> Anulado: se anula por mal registrado (CU-05.10, CU-07.06)
    Anulado --> [*]

    note right of Registrado
        Puede llevar la marca Señalado o Destacado
    end note
    note right of Corregido
        Puede llevar la marca Señalado o Destacado
    end note
```

**En la tablet.** El chofer registró lo recibido, en su moneda, con el medio de pago.
Todavía no llegó al servidor y no tiene cuánto cubre.

**Registrado.** Está en el servidor, atribuido a quien lo cobró: el chofer, la oficina o
un proveedor. El servidor calcula cuánto cubre en la moneda de la reserva (CU-07.03) y el
cobro suma al estado de cobro.

**Corregido.** Tiene una o más correcciones vinculadas y cuenta con los valores de la
última. El original no cambia (R9).

**Anulado.** Tiene una anulación vinculada y no suma. Una anulación no se anula.

Las marcas Señalado y Destacado se suman a un cobro registrado o corregido (sección
"Estados y marcas").

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| En la tablet | Sin señal | Se guarda y sube con la señal (CU-05.13) | En la tablet |
| En la tablet | La tablet se apaga | No se pierde (R3). Sube con la próxima sincronización | En la tablet |
| En la tablet | Llega al servidor en otra moneda que la de la reserva | El servidor usa la cotización del par vigente a la hora del cobro (CU-07.03) | Registrado |
| En la tablet | Llega sin una cotización del par guardada antes de la hora del cobro | Queda sin cuánto cubre (CU-07.03, 4A) | Registrado, señalado |
| En la tablet | Llega con la reserva sin cargo | Sin cuánto cubre ni cotización (CU-07.03, 2A) | Registrado, destacado |
| En la tablet | El chofer lo anula por mal registrado (CU-05.10) | Suben el cobro y la anulación. El servidor conserva los dos (R9) | Anulado |
| Inicio | La manager registra un cobro del chofer en su lugar | Atribuido al chofer de un tramo del servicio, con la manager como quien lo registró. Usa la cotización vigente a la hora que ella indicó (CU-04.13, 3A; CU-07.03, 1B) | Registrado |
| Inicio | La oficina registra un cobro de un proveedor | Atribuido al proveedor y vinculado a su servicio, con la cotización que carga la manager (CU-07.02, 3A) | Registrado |
| Inicio | La reserva es sin cargo | Sin cuánto cubre ni cotización (CU-07.03, 2A) | Registrado, destacado |
| Inicio | La reserva no tiene monto | Cuánto cubre se calcula al registrarlo. La reserva sigue sin monto (CU-07.03, 2B) | Registrado |
| Inicio | La reserva está cancelada | La oficina registra el cobro. Ningún servicio la cubre (CU-07.02, 1A) | Registrado |
| Registrado | Cambia el monto de la reserva | El cobro no cambia. Se recalcula el estado de cobro | Registrado |
| Registrado o corregido | Cambia la moneda de la reserva | El cobro no cambia (R9). No suma (CU-03.02, 5D) | El mismo, señalado |
| Registrado o corregido | La reserva pasa a ser sin cargo | El cobro no cambia (R9, CU-03.02, 5G) | El mismo, destacado |
| Registrado o corregido, destacado | La reserva deja de ser sin cargo y el cobro se registró con la reserva sin cargo | Pierde la marca. Sigue sin cuánto cubre y no suma hasta que la manager lo corrige (CU-03.02, 5F) | El mismo, señalado |
| Registrado o corregido, destacado | La reserva deja de ser sin cargo y el cobro se registró antes de que pasara a serlo | Pierde la marca. Conserva su cuánto cubre y vuelve a contar en el estado de cobro (CU-03.02, 5F) | El mismo, sin marca |
| Registrado, destacado | La manager lo corrige y el cobro se registró antes de que la reserva pasara a sin cargo | La corrección conserva el cuánto cubre, calculado con sus valores (CU-07.03, 1D) | Corregido, destacado |
| Registrado, destacado | Corresponde a otra reserva | La manager lo corrige y lo pasa a esa reserva (CU-07.06, 2D) | Corregido, sin la marca si la otra reserva tiene cargo |
| Registrado, destacado | Está mal registrado | La manager lo anula (CU-07.06, 2D) | Anulado |
| Registrado o corregido, señalado | La manager carga la cotización (CU-07.06, 2C) | Corrección vinculada, con cuánto cubre | Corregido |
| Registrado o corregido | La manager corrige un cobro del chofer | La corrección baja a la tablet, sin cotización ni cuánto cubre (CU-07.06, 6A) | Corregido |
| Registrado | Una corrección lo pasa a otro servicio o chofer | La corrección queda en la oficina y no baja a esa tablet | Corregido |
| Corregido | La manager lo vuelve a corregir | La corrección nueva se vincula al original. El cobro cuenta con la última (CU-07.06, 2A) | Corregido |
| Registrado o corregido | Está mal registrado | El chofer lo anula (CU-05.10) o la manager lo anula (CU-04.13, 3D; CU-07.06, 1A) | Anulado |
| Anulado | La anulación fue un error | El cobro se registra de nuevo (CU-07.06, 1A) | Anulado |

### Estado de cobro de la reserva

```mermaid
stateDiagram-v2
    state "Sin monto" as SinMonto
    state "Pendiente" as Pendiente
    state "Cobrada" as Cobrada
    state "Sin cargo" as SinCargo
    state "Cancelada" as Cancelada

    [*] --> Pendiente: tiene monto
    [*] --> SinMonto: la cobra la oficina y no tiene monto
    [*] --> SinCargo: sin cargo
    SinMonto --> Pendiente: se carga el monto
    SinMonto --> Cobrada: se carga un monto que sus cobros ya cubren
    Pendiente --> SinMonto: queda sin monto
    Pendiente --> Cobrada: lo que cubren sus cobros llega al monto, o baja el monto
    Cobrada --> Pendiente: sube el monto, o se corrige, se anula o se señala un cobro
    Cobrada --> SinMonto: queda sin monto
    Pendiente --> SinCargo: pasa a ser sin cargo
    Cobrada --> SinCargo: pasa a ser sin cargo
    SinMonto --> SinCargo: pasa a ser sin cargo
    SinCargo --> Pendiente: deja de ser sin cargo
    SinCargo --> Cobrada: deja de ser sin cargo y sus cobros que suman llegan al monto
    SinCargo --> SinMonto: deja de ser sin cargo y no tiene monto
    SinMonto --> Cancelada: se cancela la reserva (CU-03.04)
    Pendiente --> Cancelada: se cancela la reserva
    Cobrada --> Cancelada: se cancela la reserva
    SinCargo --> Cancelada: se cancela la reserva
    Cancelada --> [*]
```

**Cancelada.** La reserva está cancelada. Conserva sus cobros (R9) y nunca figura como
pendiente. Es final.

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| Sin monto | Recibe cobros | Los suma, sin compararlos | Sin monto |
| Pendiente | Lo cobrado pasa el monto | Queda cobrada | Cobrada |
| Pendiente | La reserva se cancela | Conserva sus cobros y nunca figura como pendiente | Cancelada |
| Pendiente o cobrada | Pasa a ser sin cargo y tiene cobros | Sus cobros quedan destacados (CU-03.02, 5G) | Sin cargo |
| Sin cargo | Recibe un cobro | El cobro queda destacado | Sin cargo |
| Sin cargo | Deja de ser sin cargo y tenía cobros | Los registrados con la reserva sin cargo quedan señalados. Los registrados antes, con cuánto cubre, vuelven a contar en el estado de cobro (CU-03.02, 5F) | Pendiente o cobrada |
| Cancelada | Recibe cobros de la oficina | Se registran y se muestran (CU-07.02, 1A) | Cancelada |

## Turno

```mermaid
stateDiagram-v2
    state "Abierto" as Abierto
    state "Cerrado por el chofer" as PorChofer
    state "Cerrado automáticamente" as HoraFija
    state "Cerrado por otro chofer" as OtroChofer

    [*] --> Abierto: el chofer pone su PIN (CU-01.14)
    Abierto --> PorChofer: el chofer cierra (CU-01.15)
    Abierto --> HoraFija: llega la hora configurable (CU-01.16)
    Abierto --> OtroChofer: otro chofer toma turno en la tablet
    PorChofer --> [*]
    HoraFija --> [*]
    OtroChofer --> [*]
```

**Abierto.** Un chofer está a cargo del vehículo. Los hechos y las posiciones se le
atribuyen.

**Cerrado por el chofer.** Cuenta hasta el cierre.

**Cerrado automáticamente.** Se cerró a la hora configurable (cierre automático). Cuenta
hasta lo que ocurra más tarde entre el último hecho y el último movimiento del vehículo.

**Cerrado por otro chofer.** Otro chofer tomó turno en la tablet (cierre por otro chofer).
Cuenta hasta ese momento.

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| Abierto | Sin señal | El turno funciona igual y sube con la señal | Abierto |
| Abierto | La tablet se apaga | El tiempo apagado cuenta en el turno | Abierto |
| Abierto | El chofer tomó turno en otro vehículo que el de sus servicios | Aviso a la manager | Abierto |
| Abierto | El vehículo tiene servicios de otro chofer | Aviso a la manager | Abierto |
| Abierto | Otro chofer toma turno en esta tablet con el turno abierto de un chofer con un servicio iniciado | Aviso a la manager. El turno se cierra y el servicio pasa al chofer nuevo (cambio de chofer en curso). El cambio baja a todas las tablets. La asignación no cambia | Cerrado por otro chofer |
| Abierto | El chofer tiene otro turno abierto en otra tablet | El tiempo superpuesto cuenta una vez | Abierto |
| Abierto | Pasa la medianoche | El turno cuenta entero en el día en que empezó | Abierto |
| Cerrado automáticamente | No tuvo hechos ni movimiento | Cuenta cero horas y queda marcado para revisión | Cerrado automáticamente |
| Cerrado automáticamente | El cierre todavía no llegó al servidor | El servidor usa la hora del cierre automático, sin esperar a la tablet (CU-06.02, CU-06.04) | Cerrado automáticamente |
| Cerrado por el chofer o por otro chofer | El cierre todavía no llegó al servidor | Cuenta hasta lo último que se recibió | Abierto en el servidor |

## Publicación del día

```mermaid
stateDiagram-v2
    state "Sin publicar" as SinPublicar
    state "Publicado" as Publicado
    state "Con cambios pendientes" as Pendientes
    state "Terminado" as Terminado

    [*] --> SinPublicar
    SinPublicar --> Publicado: publicar el día (CU-04.09), versión 1
    SinPublicar --> Terminado: cierre de los turnos de la madrugada siguiente (CU-05.14, 1C)
    Publicado --> Pendientes: cambia un servicio publicado o se arma uno nuevo
    Publicado --> Publicado: cambio de vehículo en curso, versión nueva (CU-04.06, 2B)
    Pendientes --> Pendientes: cambio de vehículo en curso, versión nueva solo para ese servicio
    Pendientes --> Publicado: publicar los cambios, versión nueva
    Pendientes --> Publicado: revertir los cambios, sin versión
    Publicado --> Terminado: cierre de los turnos de la madrugada siguiente
    Pendientes --> Terminado: cierre de los turnos de la madrugada siguiente
    Terminado --> [*]
```

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| Sin publicar | El día no tiene servicios | No se publica. El calendario lo muestra vacío (CU-04.09, 1B) | Sin publicar |
| Sin publicar | Hay servicios en conflicto o sin vehículo y chofer | Quedan afuera de la versión y figuran en el resumen | Publicado, con esos servicios afuera |
| Sin publicar | Ningún servicio se puede publicar | No se publica. El resumen lista cada servicio bloqueado con su motivo (CU-04.09, 2E) | Sin publicar |
| Sin publicar | Hay advertencias en las reservas | Figuran en el resumen y no impiden publicar | Publicado |
| Publicado | Un servicio iniciado sigue en otro vehículo | El cambio se publica en el momento, en una versión nueva, sin pasar por pendiente. Los otros cambios pendientes del servicio siguen afuera (CU-04.06, 2B) | Publicado |
| Con cambios pendientes | Un servicio iniciado sigue en otro vehículo | El cambio se publica en el momento, en una versión nueva solo para ese servicio. Los demás cambios siguen pendientes (CU-04.06, 2B) | Con cambios pendientes |
| Con cambios pendientes | Un cambio de una reserva toca varios servicios | Se publican o se revierten juntos | Publicado |
| Con cambios pendientes | Un servicio se inició | Sus cambios ya no se publican. Se pueden revertir. Una cancelación pendiente se revierte sola (CU-04.10, 4E) | Con cambios pendientes hasta revertir |
| Con cambios pendientes | Se cancela una reserva | La cancelación no se revierte. Queda pendiente de publicar | Con cambios pendientes |
| Terminado | La tablet tiene datos de pasajeros del día | Los borra una vez enviados sus hechos (RF5.23) | Terminado |

### Recepción en cada tablet

```mermaid
stateDiagram-v2
    state "Publicada" as Publicada
    state "Recibida" as Recibida

    [*] --> Publicada
    Publicada --> Recibida: la tablet sincroniza
    Recibida --> [*]
```

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| Publicada | La tablet no tiene señal | La manager ve que no la recibió (CU-04.11) | Publicada |
| Publicada | El día es posterior al siguiente | La versión queda en el servidor y baja cuando el día pasa a ser el siguiente (CU-04.09, 4B) | Publicada |
| Publicada | La credencial de la tablet está revocada | El servidor la rechaza. La tablet borra los datos de pasajeros y contactos y conserva los hechos sin enviar. La manager ve que no sincroniza (CU-05.13, 1A) | Publicada |

### Confirmación de cada chofer

Cada chofer confirma la versión que cambia, suma o saca servicios suyos, o la primera del
día en que tiene servicios. Una versión que no cambia sus servicios no se confirma
(CU-04.11, 3B).

```mermaid
stateDiagram-v2
    state "Sin confirmar" as SinConfirmar
    state "Confirmada" as Confirmada

    [*] --> SinConfirmar: la tablet la recibe
    SinConfirmar --> Confirmada: el chofer confirma esta versión o una posterior del mismo día (CU-05.02)
    Confirmada --> [*]
```

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| Sin confirmar | El chofer no está en turno | La notificación espera a que tome turno (CU-05.02, 1A) | Sin confirmar |
| Sin confirmar | Llega otra versión que cambia sus servicios | La tablet muestra solo la notificación de la última. Al confirmarla, quedan cubiertas las anteriores (CU-05.02, 1C; RF5.5) | Confirmada, con la última |
