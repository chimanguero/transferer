# ADR 0007 - Sincronización sin conexión por HTTP, idempotente

Estado: aceptado
Fecha: 2026-12-08

## Contexto

La tablet trabaja un día completo sin señal (RNF1). Con señal, un hecho llega al servidor
en menos de un minuto y reenviar un hecho o una posición no los duplica (RNF2). La tablet
consume lo mínimo posible de datos móviles (RNF4). Una caída del servidor no la detiene
(RNF7).

Ante la pérdida del servidor se pierde como máximo lo cargado ese día en la oficina. Lo de
las tablets se vuelve a enviar (RNF8, RF5.25).

## Opciones consideradas

- **HTTP, con la tablet como iniciadora.** Envía lo pendiente y consulta lo nuevo.
  Es lo que ya usa el resto del sistema.
- **WebSocket.** Descartada. Suma una pieza que R19 no justifica con la escala de R21.

## Decisión

La sincronización es por HTTP, iniciada por la tablet.

- **Envío.** La tablet envía lo pendiente apenas hay señal. Cada hecho, cobro (con la
  expansión de finanzas), confirmación, posición y turno lleva un UUID creado en la
  tablet. El servidor ignora el que ya recibió.
- **Consulta.** Con un chofer en turno, la tablet consulta cada 30 segundos si hay
  versiones nuevas. Fuera del turno, con un intervalo más largo, del orden de 5 a 10
  minutos, para consumir menos datos móviles (RNF4).
- **Un solo pedido.** Cada sincronización es un solo pedido: la tablet envía lo pendiente
  y recibe lo nuevo en la misma ida y vuelta.
- **Sin WebSocket.**
- **Conservación.** La tablet conserva los hechos y las posiciones ya enviados hasta que
  el servidor le confirma una copia nocturna posterior. Si se restaura el servidor, la
  tablet los reenvía y la idempotencia evita duplicados. Esto no incluye datos de
  pasajeros (RF5.23).
- **Doble hora.** Cada dato guarda la hora en que pasó, la de la tablet, y la de llegada
  al servidor (RNF3).

## Consecuencias

- **Servidor.** Los puntos de entrada de la sincronización son idempotentes por UUID.
- **Tablet.** Guarda más datos que los pendientes. El almacenamiento local es el del
  ADR 0005.
- **Copias.** El servidor confirma a las tablets cada copia nocturna que termina bien
  (CU-10.05). El ADR 0013 fija la retención de las copias.
- **Tablets en la VPN.** La sincronización viaja por la red privada (ADR 0010).
- **Intervalo fuera del turno.** Es un valor de la instalación, en su repositorio
  (`docs/instalacion.md`). La manager no lo configura.

## Se reabre si

- La demora de hasta 30 segundos en bajar un cambio resulta inaceptable en la operación.
- La demora fuera del turno resulta inaceptable.
- El consumo de datos supera RNF4.
