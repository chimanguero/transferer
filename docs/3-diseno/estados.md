# Diagramas de estados

Cómo avanza cada cosa que se trabaja en Transferer: la reserva, el servicio, el avance de
un servicio en su itinerario, el cobro (expansión de finanzas), el turno y la publicación
del día. Cada sección tiene un diagrama y una tabla con las situaciones de cada estado,
lo que hace el sistema y el estado que resulta.

Ningún estado se escribe a mano. El estado es una función del plan, que arman las
acciones de la manager, y de los hechos vigentes (R6, R8). Anular un hecho lo recalcula
con los hechos que quedan vigentes. Los diagramas muestran el avance, sin las vueltas que
deja una anulación. El chofer registra hechos y nunca cambia a mano el estado de un
servicio (R6). Los diagramas están en Mermaid.

## Estados y marcas

Una cosa está en un solo estado a la vez. Una marca se suma al estado y se va sola cuando
deja de corresponder.

| Marca | De qué | Cuándo |
|---|---|---|
| **En conflicto** | Servicio | Usa un vehículo que la manager marcó como no disponible, supera la capacidad porque bajó la del vehículo, queda sin reservas o tiene un reparto del monto que dejó de corresponder (RF4.19), o rompe RF4.10 por una reversión. Un cambio de la manager que rompe RF4.10 no se guarda. El servicio no se publica hasta resolverse. También el servicio que se inició con su cancelación o la de una de sus reservas pendiente, hasta que la manager publica o revierte la cancelación (CU-04.10, 4E). Ningún conflicto de un servicio iniciado bloquea la publicación de su cancelación pendiente ni la de una de sus reservas (CU-04.10, 4A). |
| **Cambios pendientes** | Servicio | Cambió después de publicado, se armó después de publicado el día o quedó afuera de la publicación y después se completó o se resolvió (CU-04.09, 2C y 2D), antes de que su día terminara. Se publican o se revierten (CU-04.10). Cuando el día termina, los cambios pendientes, incluida una cancelación pendiente, quedan guardados como están. Con la cancelación pendiente, el servicio queda cancelado. Dejan de figurar como pendientes, no se publican ni bajan, y la marca se va (CU-04.10, \*A). |
| **En revisión** | Servicio, en la tablet | Entró en conflicto después de publicado. Sigue hasta que se publica el arreglo, la reversión saca el conflicto o el servicio se inicia. También el servicio que se inició con su cancelación o la de una de sus reservas pendiente, hasta que la manager publica o revierte la cancelación (CU-04.10, 4E). Un servicio iniciado o finalizado no la lleva por otros conflictos. El chofer ve la marca, sin el detalle (RF5.26). |
| **Recorrido incompleto** | Servicio | La tablet se apagó durante el servicio (CU-06.03, CU-08.02). |
| **Con cobros pendientes** (expansión de finanzas) | Servicio | Está finalizado y alguna de las reservas que cobra su chofer tiene el estado de cobro pendiente. Se ve en el calendario y en el detalle del servicio (CU-04.01, con la expansión de finanzas). |
| **Señalado** (expansión de finanzas) | Cobro | No tiene cuánto cubre en la moneda actual de la reserva, por falta de cotización o porque la reserva cambió de moneda, y no suma en el estado de cobro. Se va cuando la manager lo corrige (CU-07.06, 2C). |

## Servicio

```mermaid
stateDiagram-v2
    state "Borrador" as Borrador
    state "Planificado" as Planificado
    state "Publicado" as Publicado
    state "Iniciado" as Iniciado
    state "Finalizado" as Finalizado
    state "Cancelado" as Cancelado

    [*] --> Borrador: armar (CU-04.03)
    Borrador --> Planificado: asignar vehículo y chofer, o tercerizar
    Planificado --> Borrador: asignar solo vehículo o solo chofer a un tercerizado (CU-04.06, 3B y 3C)
    Planificado --> Publicado: publicar el día o el cambio
    Publicado --> Iniciado: primer hecho, incluida la llegada automática
    Publicado --> Finalizado: los primeros hechos dejan cada reserva con entrega o ausencia
    Publicado --> Finalizado: tercerizado sin hechos al terminar la jornada (CU-01.17)
    Iniciado --> Finalizado: cada reserva con entrega o ausencia
    Borrador --> Cancelado: cancelar (CU-04.08)
    Planificado --> Cancelado: cancelar
    Publicado --> Cancelado: publicar la cancelación (CU-04.08, 5A) o cancelar en un día terminado (CU-04.08, 2C)
    Iniciado --> Cancelado: cancelar (CU-04.08, 2A) o publicar la cancelación pendiente (CU-04.10, 4E)
    Finalizado --> Cancelado: cancelar (CU-04.08, 2A) o publicar la cancelación pendiente
    Finalizado --> Iniciado: la manager suma una reserva o pasajeros sin entrega (CU-04.04, 2A; CU-03.02, 5C; CU-04.05, 3B)
    Iniciado --> Finalizado: la manager saca o cancela las reservas sin entrega ni ausencia (CU-04.04, 2A y 3B; CU-03.04, 2B)
    Cancelado --> [*]
    Finalizado --> [*]
```

**Borrador.** Armado con una o varias reservas, sus paradas y su horario. Le falta el
vehículo, el chofer o los dos, y no está tercerizado.

**Planificado.** Tiene vehículo y chofer, o está tercerizado. Todavía no se publicó.

**Publicado.** Está en la última versión de la hoja de ruta y baja a las tablets. No tiene
hechos vigentes. Si la manager lo cancela, sigue publicado, con la cancelación pendiente,
hasta que la publica o la revierte.

**Iniciado.** Tiene al menos un hecho vigente (una llegada, automática o a mano, o
cualquier otro) y a alguna reserva le falta la entrega o la ausencia. Si subieron
pasajeros se ve en el avance del itinerario.

**Finalizado.** Cada reserva del servicio tiene su entrega o su ausencia registrada. Un
servicio tercerizado publicado sin hechos queda finalizado al terminar la jornada
(CU-01.17). Con la expansión de finanzas, si alguna de las reservas que cobra su chofer
queda con el cobro pendiente, lleva la marca de servicio con cobros pendientes.

**Cancelado.** La manager lo canceló antes de publicarlo, después de iniciado o
finalizado o en un día terminado, o se publicó su cancelación. Es final.

Los cambios de la manager en un servicio iniciado o finalizado no se publican. Bajan a la
tablet enseguida (CU-03.02, 5C). En un servicio finalizado, bajan sin notificación al
chofer, salvo que el cambio lo vuelva a iniciado. Salvo la cancelación, el estado sigue
derivándose de sus reservas y de sus hechos vigentes.

Un cambio de la manager en un servicio de un día terminado, o en una de sus reservas, se
guarda directo, en cualquier estado del servicio. No queda pendiente, no se publica, no
baja a la tablet y no se le notifica al chofer (CU-03.02, 5H; CU-04.08, 2C). Las filas
de la tabla que hablan de un servicio publicado, de cambios pendientes, de la marca de
revisión o de lo que baja enseguida a la tablet valen para un día que no terminó. En un
día terminado valen las dos filas de "de un día terminado".

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| Borrador o planificado | Un cambio de la manager en el servicio, en su asignación o en una de sus reservas rompe RF4.10, incluida una reserva que quedaría bajando antes de subir | El cambio no se guarda. El mensaje dice qué choca y, en un cambio de reserva, qué servicio (CU-03.02, 6A; CU-03.06, 7C; CU-04.04 a CU-04.06). En un cambio de molde no se guarda ninguno de los cambios (CU-03.06, 7C). En un servicio en conflicto se controla solo lo que el cambio cambia | Sin cambio |
| Borrador o planificado | Un cambio lo deja sin reservas o con el reparto del monto sin corresponder, o baja la capacidad de su vehículo | El cambio se guarda. El servicio conserva lo que tiene y se destaca en el despacho (CU-02.05, CU-03.02, CU-03.03, CU-03.04, CU-03.06) | El mismo, en conflicto |
| Borrador o planificado | El vehículo pasa a no disponible | El período se guarda siempre (CU-02.06). El servicio conserva el vehículo y queda marcado para reasignar | El mismo, en conflicto |
| Planificado | En conflicto al publicar | Queda afuera de la versión y figura en el resumen | Planificado, en conflicto |
| Planificado | Se arma después de publicado el día | El armado queda como cambio pendiente | Planificado, cambios pendientes |
| Planificado | Está tercerizado y la manager le asigna solo el vehículo o solo el chofer | La asignación reemplaza al proveedor (CU-04.06, 3B y 3C) | Borrador |
| Publicado | La manager cambia el servicio o una de sus reservas | El chofer sigue con la versión anterior | Publicado, cambios pendientes |
| Publicado | Un cambio lo deja en conflicto | La tablet muestra la marca, sin el detalle. Sigue hasta que se publica el arreglo o la reversión saca el conflicto (RF5.26) | Publicado, en conflicto, en revisión |
| Publicado, en revisión | La manager resuelve el conflicto | La marca de conflicto se va. El arreglo queda pendiente de publicar y la marca de revisión sigue hasta que se publica (CU-04.04, 6A) | Publicado, cambios pendientes, en revisión |
| Publicado | La manager revierte los cambios | Vuelve a la última versión publicada, sin versión nueva | Publicado |
| Publicado | La reversión rompe RF4.10 | Se aplica igual, con una advertencia de qué choca. No se publica hasta resolverse (CU-04.10, 3F) | Publicado, en conflicto, en revisión |
| Publicado | La reversión deja una reserva cubierta dos veces | No se aplica. El sistema indica la reserva y el servicio con que choca (CU-04.10, 3F) | Sin cambio |
| Publicado | Pasa la hora de la parada sin llegada | Aviso a la manager (RF6.6) | Publicado |
| Publicado | La tablet no recibió la versión | La manager lo ve en la recepción (CU-04.11) | Publicado |
| Publicado | Está tercerizado | La manager registra los hechos en lugar del chofer (CU-04.13) | Publicado, hasta el primer hecho |
| Publicado | La manager cancela el servicio | La cancelación queda pendiente de publicar. El chofer sigue con la versión anterior (CU-04.08, 5A) | Publicado, cambios pendientes |
| Publicado, con la cancelación pendiente | La manager publica la cancelación | La versión nueva lleva la cancelación (CU-04.10, 6B) | Cancelado |
| Publicado, con la cancelación pendiente | La manager revierte la cancelación | Vuelve a la última versión publicada, con sus reservas, su vehículo y su chofer | Publicado |
| Publicado, con la cancelación pendiente | La manager intenta otro cambio del servicio | El sistema no lo permite. La cancelación solo se publica o se revierte (CU-04.08, 5A) | Sin cambio |
| Publicado, con la cancelación pendiente | Se inicia antes de publicarse la cancelación | El servicio queda en conflicto, con la cancelación pendiente, y no admite otros cambios hasta que la manager la publica o la revierte. Revertirla deshace solo la cancelación (CU-04.10, 4E) | Iniciado, en conflicto, en revisión |
| Publicado | Termina la jornada sin que se inicie | Aviso a la manager (RF1.21) | Publicado |
| Publicado | Está tercerizado, no tiene hechos y termina la jornada | Queda finalizado, sin aviso (CU-01.17) | Finalizado |
| Iniciado | La manager cambia el servicio, una de sus reservas, sus pasajeros o su asignación, o lo terceriza | Se guarda sin publicación y baja enseguida a la tablet, que le muestra al chofer asignado que el servicio fue modificado (CU-03.02, 5C; CU-05.01, 3E). Los hechos se conservan y cuentan con su hora | El que se derive de sus reservas y sus hechos vigentes |
| Finalizado | La manager cambia el servicio, una de sus reservas, sus pasajeros o su asignación, o lo terceriza | Se guarda sin publicación y baja enseguida a la tablet, sin notificación al chofer (CU-03.02, 5C). Los hechos se conservan y cuentan con su hora | El que se derive de sus reservas y sus hechos vigentes |
| Finalizado | La manager suma una reserva o pasajeros sin entrega | El cambio baja enseguida a la tablet, con la notificación de servicio modificado, como en un iniciado (CU-03.02, 5C; CU-04.04, 2A; CU-04.05, 3B; CU-05.01, 3E) | Iniciado |
| Iniciado | La manager saca o cancela las reservas sin entrega ni ausencia | El cambio baja enseguida, con la notificación de servicio modificado (CU-04.04, 2A y 3B; CU-03.04, 2B) | Finalizado |
| Iniciado o finalizado | Un cambio de la manager rompe RF4.10 | El cambio no se guarda, como en un servicio sin iniciar | Sin cambio |
| Iniciado o finalizado | El cambio deja el servicio sin reservas o con el reparto del monto sin corresponder | El cambio baja igual. El servicio se destaca en el despacho hasta que la manager lo resuelve. No lleva la marca de revisión | El mismo, en conflicto |
| Iniciado o finalizado | La manager cambia el monto, la moneda o el sin cargo de una de sus reservas | Como cualquier cambio | Sin cambio |
| Iniciado o finalizado | La manager cambia el vehículo o el chofer | El servicio pasa a la tablet del chofer asignado, con los hechos ya registrados. Los kilómetros y las horas de uso de todo el servicio salen del vehículo asignado, sin tramos (CU-04.06, 2A; CU-06.03) | Sin cambio |
| Iniciado o finalizado | La manager cancela el servicio | Queda cancelado enseguida, sin cancelación pendiente, con sus hechos. Baja a la tablet sin publicación, sin notificación en un finalizado (CU-04.08, 2A) | Cancelado |
| Iniciado | Tenía cambios pendientes | Dejan de estar pendientes y bajan enseguida a la tablet, sin publicación, con la notificación de servicio modificado, como cualquier cambio posterior al inicio. Una cancelación pendiente, suya o de una de sus reservas, no baja y deja el servicio en conflicto y en revisión hasta que la manager la publica o, si es la del servicio, la revierte. Hasta entonces, el servicio no admite otros cambios. Revertir la cancelación del servicio deshace solo la cancelación. Los otros cambios ya bajaron y se conservan (CU-03.04, 5B; CU-04.08, 5A; CU-04.10, 4E) | Sin cambio. Con una cancelación pendiente, en conflicto y en revisión |
| Iniciado | Otro chofer toma turno en el vehículo | Aviso a la manager (RF1.20). El servicio sigue siendo del chofer asignado y es ajeno para el chofer del turno. La asignación no cambia sola. La manager le cambia el chofer (CU-04.06, 2A) o registra los hechos que faltan (CU-01.14, 5B; CU-04.13). Los hechos que registró la tablet cuentan con su hora (CU-05.13, 3B) | Sin cambio |
| Iniciado | El chofer asignado sigue en otro vehículo | Toma turno en la tablet de ese vehículo (CU-01.14). Aviso a la manager (RF1.20). La asignación no cambia sola. La manager puede cambiar el vehículo (CU-04.06, 2A) | Sin cambio |
| Iniciado | El vehículo queda detenido fuera de una parada | Aviso a la manager | Sin cambio |
| Iniciado | La tablet no tiene señal | Los hechos se guardan en la tablet y suben con la señal | Sin cambio en el servidor hasta que llegan |
| Iniciado | La tablet se apaga | No se pierde nada. Las horas de uso cuentan el tiempo apagado. El período sin posiciones no suma kilómetros (CU-06.03) | Sin cambio, recorrido incompleto |
| Iniciado | Termina la jornada | Aviso a la manager (RF1.21) | Sin cambio |
| Publicado o iniciado | Llega un hecho registrado sin señal después de un cambio del servicio | El servidor lo guarda y la manager lo ve en los hechos del servicio (CU-04.12). Cuenta sobre el servicio actual, con su hora. Las reservas y las asignaciones no cambian (R6, CU-05.13, 3B) | El que se derive de los hechos vigentes |
| Cancelado | Tiene hechos, o llega uno registrado sin señal antes de que bajara la cancelación | El servidor los guarda y la manager los ve en los hechos del servicio, sin cambiar el estado (CU-04.10, 4E; CU-05.13, 3B) | Cancelado |
| Finalizado | Con la expansión de finanzas, falta cobrar alguna reserva que cobra su chofer | La reserva figura pendiente en cobros (CU-07.01) | Finalizado, con cobros pendientes |
| Finalizado | Con la expansión de finanzas, falta cobrar una reserva que cobra la oficina | La reserva figura pendiente en cobros (CU-07.01). No cuenta para la marca | Finalizado |
| Finalizado | Con la expansión de finanzas, el chofer registra que no cobró | La reserva sigue pendiente, con el motivo | Finalizado, con cobros pendientes |
| Finalizado, con cobros pendientes | Con la expansión de finanzas, ninguna de sus reservas queda pendiente | La marca se va | Finalizado |
| Cualquiera menos cancelado, de un día terminado | La manager cambia el servicio, una de sus reservas, sus pasajeros o su asignación, o lo terceriza | Se guarda directo. No queda pendiente, no se publica, no baja a la tablet y no se le notifica al chofer. Los hechos se conservan y cuentan con su hora (CU-03.02, 5H) | El que se derive de sus reservas y sus hechos vigentes |
| Cualquiera menos cancelado, de un día terminado | La manager cancela el servicio | Queda cancelado enseguida, sin cancelación pendiente, con sus hechos si los tiene. No baja a la tablet (CU-04.08, 2C) | Cancelado |
| Cancelado | Sus reservas | Salen del servicio y figuran no cubiertas o cubiertas en parte | Cancelado |
| Cancelado | Tenía cobros (expansión de finanzas) | Los cobros se conservan (R9) | Cancelado |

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
    Cubierta --> Finalizada: sus servicios quedan finalizados con sus primeros hechos
    Iniciada --> Finalizada: todas sus partes no canceladas y pasajeros cubiertos por servicios finalizados
    Iniciada --> NoCubierta: se cancela su servicio iniciado (CU-04.08, 2A; CU-04.10, 4E)
    Iniciada --> EnParte: se cancela su servicio iniciado
    Finalizada --> NoCubierta: se cancela su servicio finalizado (CU-04.08, 2A; CU-04.10, 4E)
    Finalizada --> EnParte: se cancela su servicio finalizado
    Finalizada --> Iniciada: uno de sus servicios vuelve a iniciado (CU-04.04, 2A; CU-03.02, 5C)
    NoCubierta --> Cancelada: cancelar (CU-03.04)
    EnParte --> Cancelada: cancelar
    Cubierta --> Cancelada: cancelar
    Iniciada --> Cancelada: cancelar (CU-03.04, 2B)
    Finalizada --> Cancelada: cancelar (CU-03.04, 2B)
    Finalizada --> [*]
    Cancelada --> [*]
```

**No cubierta.** Ningún servicio lleva a sus pasajeros.

**Cubierta en parte.** Los servicios llevan a algunos de sus pasajeros (RF4.2).

**Cubierta.** Los servicios llevan a todos sus pasajeros.

**Iniciada.** Se inició alguno de los servicios que la cubren.

**Finalizada.** Todas sus partes no canceladas y todos sus pasajeros están cubiertos por
servicios finalizados.

**Cancelada.** La manager la canceló. No se reactiva. Para repetirla, se copia.

Con la expansión de finanzas, el estado de cobro es otro eje y tiene su propio diagrama,
en la sección "Cobro".

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| No cubierta | Cruza a Chile sin la lista de pasajeros completa | Advertencia que no impide publicar (RF3.8) | Sin cambio |
| No cubierta | La cobra la oficina y no tiene monto | Advertencia (RF3.18) | Sin cambio |
| Cubierta en parte | La manager la reparte entre varios servicios | Cada servicio lleva su porción del reparto de los pasajeros y, si cobra el chofer, del monto | Cubierta cuando se ubican todos |
| Cubierta | Cambia la hora, el origen o el destino | Pasa a la parada que corresponde o a una propia. Sus servicios publicados quedan con cambios pendientes, salvo los de un día terminado (CU-03.02, 5H) | Cubierta |
| Cubierta | Un cambio haría romper RF4.10 a un servicio | El cambio no se guarda. El mensaje dice qué servicio choca. La manager primero mueve la reserva (CU-03.02, 6A) | Cubierta |
| Cubierta en parte o cubierta | La manager baja su cantidad de pasajeros por debajo de lo repartido entre servicios | El cambio no se guarda. La manager primero ajusta el reparto (CU-03.02, 6B) | Sin cambio |
| Cubierta | Se cancela uno de sus servicios | Sale de ese servicio | Cubierta en parte o no cubierta |
| Cubierta | Es de ida y vuelta y se cancela una parte | La otra parte sigue vigente | Según lo que cubre la parte que queda |
| Iniciada o finalizada | La manager la cambia | Se guarda. En sus servicios iniciados o finalizados, el cambio baja enseguida a la tablet, sin publicación. En los demás, queda pendiente de publicar (CU-03.02, 5C y 7A). En los de un día terminado, se guarda directo y no baja (CU-03.02, 5H) | El que se derive de sus servicios |
| Iniciada o finalizada | La manager la cancela | Sale de sus servicios, que conservan sus hechos. En los iniciados o finalizados, la cancelación baja enseguida a la tablet (CU-03.04, 2B) | Cancelada |
| Iniciada o finalizada | La manager cambia el monto, la moneda o el sin cargo | Como cualquier cambio (CU-03.02, 5C) | Sin cambio |
| Iniciada | Los pasajeros no se presentaron | El chofer registra la ausencia | Finalizada cuando terminan sus servicios |
| Iniciada | Sus servicios terminan y le quedan pasajeros o una parte sin cubrir | No queda finalizada | Iniciada |
| Finalizada | Uno de sus servicios vuelve a iniciado, porque la manager le suma una reserva o pasajeros sin entrega | El cambio baja a la tablet con la notificación de servicio modificado (CU-04.04, 2A; CU-03.02, 5C) | Iniciada |
| Finalizada | Con la expansión de finanzas, tiene cobro pendiente | Figura pendiente en cobros. Sus servicios llevan la marca de cobros pendientes | Finalizada |
| Cancelada | Con la expansión de finanzas, tenía cobros | Se conservan (R9). Nunca figura como pendiente | Cancelada |
| Cancelada | Con la expansión de finanzas, recibe cobros de la oficina | Se registran. Ningún servicio la cubre (CU-07.02, 1A) | Cancelada |
| Cancelada | Venía de un molde | Se cancela solo esa reserva. Los otros días siguen | Cancelada |

## Avance en el itinerario

Lo que registra el chofer en cada parada y en cada reserva de un servicio. De esto se
deriva el estado del servicio. En un servicio iniciado, muestra si subieron pasajeros.

### Parada

```mermaid
stateDiagram-v2
    direction LR
    state "Sin visitar" as SinVisitar
    state "Visitada" as Visitada
    [*] --> SinVisitar
    SinVisitar --> Visitada: llegada automática o a mano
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
```

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| Sin visitar | El vehículo se detiene cerca de la parada el tiempo configurado | La tablet registra la llegada sola, como hecho automático (R8) | Visitada |
| Sin visitar | La llegada no se detectó | El chofer la registra a mano | Visitada |
| Sin visitar | El chofer cambia el orden de las paradas | Las llegadas se registran en cualquier orden, sin advertencias | Visitada |
| Sin visitar | Después de la llegada a otra parada del mismo lugar, el vehículo sigue detenido en su radio | La tablet registra la llegada como en cualquier parada, con la hora en que la detecta (CU-05.04, 2G) | Visitada |
| Visitada | La oficina y la tablet registran la misma llegada | Quedan las dos (R9). El chofer anula la automática o la manager anula una de las dos desde la web (CU-05.04, 3B) | Visitada |
| Por subir | La reserva está repartida | Se registra lo que lleva este servicio de la reserva | A bordo |
| Por subir | La reserva sube o baja en varias paradas, por pasajeros con lugar propio | Los pasajeros a bordo o la ausencia se registran en su primera parada de subida, y la entrega en su última parada de bajada (CU-05.06, 1D; CU-05.07, 1E) | A bordo, no se presentó o entregada |
| Cualquiera | La oficina y la tablet registran el mismo hecho | Quedan los dos (R9). La manager anula el que sobra (CU-04.13, 6B) | El que se derive de los hechos vigentes |
| Entregada o no se presentó | Cada reserva está entregada o no se presentó | El servicio queda finalizado | Sin cambio |

## Cobro

Queda para la expansión de finanzas y no entra en la primera versión. Esta sección y la
del estado de cobro de la reserva se conservan como diseño de esa expansión.

```mermaid
stateDiagram-v2
    state "En la tablet" as EnTablet
    state "Registrado" as Registrado
    state "Corregido" as Corregido
    state "Anulado" as Anulado

    [*] --> EnTablet: el chofer registra lo recibido (CU-05.08)
    [*] --> Registrado: la manager lo registra en lugar del chofer (CU-04.13, 3A)
    [*] --> Registrado: la oficina registra un cobro de la oficina (CU-07.02)
    EnTablet --> Registrado: llega al servidor (CU-05.13)
    EnTablet --> Anulado: el chofer lo anula antes de enviarlo (CU-05.10)
    Registrado --> Corregido: la manager lo corrige (CU-07.06)
    Corregido --> Corregido: la manager lo vuelve a corregir (CU-07.06, 2A)
    Registrado --> Anulado: se anula por mal registrado (CU-05.10, CU-07.06)
    Corregido --> Anulado: se anula por mal registrado (CU-05.10, CU-07.06)
    Anulado --> [*]

    note right of Registrado
        Puede llevar la marca Señalado
    end note
    note right of Corregido
        Puede llevar la marca Señalado
    end note
```

**En la tablet.** El chofer registró lo recibido, en su moneda, con el medio de pago.
Todavía no llegó al servidor y no tiene cuánto cubre.

**Registrado.** Está en el servidor, atribuido a quien lo cobró: el chofer o la oficina.
El servidor calcula cuánto cubre en la moneda de la reserva (CU-07.03) y el cobro suma al
estado de cobro, salvo en una reserva sin cargo o si está señalado.

**Corregido.** Tiene una o más correcciones vinculadas y cuenta con los valores de la
última. El original no cambia (R9).

**Anulado.** Tiene una anulación vinculada y no suma. Una anulación no se anula.

La marca Señalado se suma a un cobro registrado o corregido (sección "Estados y marcas").

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| En la tablet | Sin señal | Se guarda y sube con la señal (CU-05.13) | En la tablet |
| En la tablet | La tablet se apaga | No se pierde (R3). Sube con la próxima sincronización | En la tablet |
| En la tablet | Llega al servidor en otra moneda que la de la reserva | El servidor usa la cotización del par vigente a la hora del cobro (CU-07.03) | Registrado |
| En la tablet | Llega sin una cotización del par guardada antes de la hora del cobro, incluido un par sin ARS | Queda sin cuánto cubre (CU-07.03, 4A) | Registrado, señalado |
| En la tablet | Llega con la reserva sin cargo | Cuánto cubre se calcula como en cualquier cobro. No cuenta en el estado de cobro de la reserva (CU-07.03, 2A) | Registrado |
| En la tablet | El chofer lo anula por mal registrado (CU-05.10) | Suben el cobro y la anulación. El servidor conserva los dos (R9) | Anulado |
| Inicio | La manager registra un cobro del chofer en su lugar | Atribuido al chofer asignado, con la manager como quien lo registró. Usa la cotización vigente a la hora que ella indicó (CU-04.13, 3A; CU-07.03, 1B) | Registrado |
| Inicio | La oficina registra lo que cobró un proveedor | Atribuido a la oficina, con la cotización que carga la manager (CU-07.02, 3A) | Registrado |
| Inicio | La reserva es sin cargo | Cuánto cubre se calcula como en cualquier cobro. No cuenta en el estado de cobro de la reserva (CU-07.03, 2A) | Registrado |
| Inicio | La reserva no tiene monto | Cuánto cubre se calcula al registrarlo. La reserva sigue sin monto (CU-07.03, 2B) | Registrado |
| Inicio | La reserva está cancelada | La oficina registra el cobro. Ningún servicio la cubre (CU-07.02, 1A) | Registrado |
| Registrado | Cambia el monto de la reserva | El cobro no cambia. Se recalcula el estado de cobro | Registrado |
| Registrado o corregido | Cambia la moneda de la reserva | El cobro no cambia (R9). No tiene cuánto cubre en la moneda nueva y no suma en el estado de cobro (CU-03.02, 5D) | El mismo, señalado |
| Registrado o corregido | La reserva pasa a ser sin cargo | El cobro no cambia (R9). La reserva lo muestra y no lo cuenta en su estado de cobro (CU-03.02, 5G) | El mismo |
| Registrado o corregido | La reserva deja de ser sin cargo | El cobro no cambia (R9). Si tiene cuánto cubre en la moneda de la reserva, cuenta en el estado de cobro (CU-03.02, 5F) | El mismo |
| Registrado o corregido, señalado | La manager carga la cotización (CU-07.06, 2C) | Corrección vinculada, con cuánto cubre | Corregido |
| Registrado o corregido | La manager corrige un cobro del chofer | La corrección baja a la tablet, sin cotización ni cuánto cubre (CU-07.06, 6A) | Corregido |
| Registrado o corregido | Es de otra reserva, de otro servicio o lo cobró otro | La corrección no lo mueve. La manager lo anula y lo registra de nuevo (CU-07.06, 3B) | Anulado |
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
    Cobrada --> Pendiente: sube el monto, se corrige o se anula un cobro, o un cobro queda señalado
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

**Sin cargo.** La reserva no lleva monto. Muestra sus cobros y no los cuenta.

**Cancelada.** La reserva está cancelada. Conserva sus cobros (R9) y nunca figura como
pendiente. Es final.

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| Sin monto | Recibe cobros | Los suma, sin compararlos | Sin monto |
| Pendiente | Lo que cubren sus cobros llega al monto o lo pasa | Queda cobrada | Cobrada |
| Pendiente | La reserva se cancela | Conserva sus cobros y nunca figura como pendiente | Cancelada |
| Pendiente o cobrada | Pasa a ser sin cargo y tiene cobros | Muestra sus cobros y no los cuenta (CU-03.02, 5G) | Sin cargo |
| Sin cargo | Recibe un cobro | Lo muestra y no lo cuenta | Sin cargo |
| Sin cargo | Deja de ser sin cargo y tenía cobros | Cuentan los que tienen cuánto cubre en la moneda de la reserva. Los demás quedan señalados (CU-03.02, 5F) | Pendiente, cobrada o sin monto |
| Cancelada | Recibe cobros de la oficina | Se registran y se muestran (CU-07.02, 1A) | Cancelada |

## Turno

```mermaid
stateDiagram-v2
    state "Abierto" as Abierto
    state "Cerrado por el chofer" as PorChofer
    state "Cerrado automáticamente" as HoraFija
    state "Cerrado por otro chofer" as OtroChofer

    [*] --> Abierto: el chofer pone su PIN (CU-01.14) o termina de elegir el PIN (CU-01.11)
    Abierto --> PorChofer: el chofer cierra (CU-01.15)
    Abierto --> HoraFija: llega la hora configurable (CU-01.16)
    Abierto --> OtroChofer: otro chofer toma turno en la tablet (CU-01.14, 5A)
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
| Abierto | La tablet está apagada a la hora del cierre automático | Al encender, se cierra con la hora del cierre automático (CU-01.16, \*B) | Cerrado automáticamente |
| Abierto | Se cambia la asociación de la tablet | El turno conserva su vehículo (CU-01.10) | Abierto |
| Abierto | El chofer tomó turno en otro vehículo que el de sus servicios | Aviso a la manager | Abierto |
| Abierto | El vehículo tiene servicios de otro chofer | Aviso a la manager | Abierto |
| Abierto | Otro chofer toma turno en esta tablet con el turno abierto de un chofer con un servicio iniciado | Aviso a la manager. El turno se cierra. El servicio sigue siendo del chofer asignado. La asignación no cambia sola. La manager le cambia el chofer al servicio (CU-04.06, 2A) o registra los hechos que faltan (CU-01.14, 5B) | Cerrado por otro chofer |
| Abierto | El chofer tiene otro turno abierto en otra tablet | Cada turno cuenta entero. Para la vigilancia de sus servicios vale el más reciente (CU-06.04) | Abierto |
| Abierto | Pasa la medianoche | El turno cuenta entero en el día en que empezó | Abierto |
| Cerrado automáticamente | No tuvo hechos ni movimiento | Cuenta cero horas | Cerrado automáticamente |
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
    Publicado --> Pendientes: cambia un servicio publicado, se arma uno nuevo o se completa o resuelve uno que quedó afuera
    Pendientes --> Publicado: publicar los cambios, versión nueva
    Pendientes --> Publicado: revertir los cambios, sin versión
    Pendientes --> Publicado: se inician los servicios con cambios pendientes, sin cancelación pendiente (CU-04.10, 4E)
    Publicado --> Terminado: cierre de los turnos de la madrugada siguiente
    Pendientes --> Terminado: cierre de los turnos de la madrugada siguiente, los cambios pendientes quedan guardados sin publicar (CU-04.10, *A)
    Terminado --> [*]
```

| Estado | Situación | Qué pasa | Resultado |
|---|---|---|---|
| Sin publicar | El día no tiene servicios | No se publica. El calendario lo muestra vacío (CU-04.09, 1B) | Sin publicar |
| Sin publicar | Hay servicios en conflicto o sin vehículo y chofer | Quedan afuera de la versión y figuran en el resumen | Publicado, con esos servicios afuera |
| Sin publicar | Ningún servicio se puede publicar | No se publica. El resumen lista cada servicio bloqueado con su motivo (CU-04.09, 2E) | Sin publicar |
| Sin publicar | Hay advertencias en las reservas | Figuran en el resumen y no impiden publicar | Publicado |
| Con cambios pendientes | Un cambio de una reserva toca varios servicios | Se publican o se revierten juntos | Publicado |
| Con cambios pendientes | Un servicio se inició | Sus cambios dejan de estar pendientes y bajan enseguida a la tablet, sin versión nueva, con la notificación de servicio modificado. Una cancelación pendiente, suya o de una de sus reservas, sigue pendiente y deja el servicio en conflicto hasta que la manager la publica o, si es la del servicio, la revierte (CU-04.10, 4E) | Con cambios pendientes si quedan otros. Si no, publicado |
| Publicado o con cambios pendientes | La manager cambia un servicio iniciado o finalizado | El cambio no queda pendiente. Baja enseguida a la tablet, sin versión nueva (CU-03.02, 5C). En un finalizado, sin notificación, salvo que lo vuelva a iniciado | Sin cambio |
| Con cambios pendientes | Se cancela una reserva | La cancelación no se revierte. Queda pendiente de publicar | Con cambios pendientes |
| Con cambios pendientes | Termina el día | Los cambios pendientes, incluida una cancelación pendiente, quedan guardados como están. Con la cancelación pendiente, el servicio queda cancelado. Dejan de figurar como pendientes y no se publican ni bajan a la tablet (CU-04.08, 5A; CU-04.10, \*A) | Terminado |
| Sin publicar | Termina el día | Sus servicios quedan como están, sin publicar. La manager los corrige como en cualquier día terminado (CU-04.09, \*A) | Terminado |
| Terminado | La tablet tiene nombres de referencia y datos de pasajeros del día | Los borra una vez enviados sus hechos (RF5.23) | Terminado |
| Terminado | La manager cambia un servicio del día o una de sus reservas | Se guarda directo, en cualquier estado del servicio. No queda pendiente, no se publica, no baja a la tablet y no se le notifica al chofer (CU-03.02, 5H; CU-04.08, 2C) | Terminado |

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
| Publicada | La credencial de la tablet está revocada | El servidor la rechaza. La tablet borra los nombres de referencia y los datos de pasajeros y contactos y conserva los hechos sin enviar. La manager ve que no sincroniza (CU-05.13, 1A) | Publicada |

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
