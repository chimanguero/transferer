# ADR 0016 - Actualización del despacho y del mapa de la manager

Estado: aceptado
Fecha: 2026-12-08

## Contexto

La manager trabaja frente a una pantalla grande, con cambios que llegan en cualquier
momento y que deben reflejarse rápido en la hoja de ruta (RNF13). Los avisos aparecen en
el despacho a medida que se generan (RF10.1). El mapa de la flota muestra la última
posición de cada vehículo con su antigüedad (RF6.2).

La escala es de 6 vehículos, una manager y hasta 60 reservas por día (R21). Las pantallas
del despacho responden en menos de un segundo (RNF5).

## Opciones consideradas

- **HTMX que consulta cada 15 segundos.** Usa lo que el stack ya tiene.
- **WebSocket con Channels.** Descartada: suma piezas que R19 no justifica con la escala
  de R21.

## Decisión

Las pantallas del despacho y el mapa de la flota se actualizan con HTMX, que consulta al
servidor cada 15 segundos. No hay WebSocket ni Channels.

Reglas operativas:

- **Se actualiza solo lo que cambió.** Cada consulta trae un fragmento de la pantalla.
- **Los avisos nuevos** aparecen en la siguiente consulta (RF10.1). La notificación al
  celular no espera: sale por Web Push (ADR 0011).

## Consecuencias

- **Demora hacia el despacho.** Un cambio hecho por otra persona o por una tablet aparece
  en el despacho con hasta 15 segundos de demora.
- **Demora hacia la tablet.** Un cambio de la manager baja a la tablet en la próxima
  consulta de versiones, cada 30 segundos con un chofer en turno (ADR 0007). Las dos
  demoras son independientes y no se suman.
- **Carga.** Cada pantalla abierta consulta cada 15 segundos. Son pocas pantallas, la de
  la manager y la del dueño, y la carga para el servidor es menor.
- **Sin cambios de infraestructura.** No se agrega un servidor de canales a Docker
  Compose (ADR 0002).

## Se reabre si

- La manager necesita ver los cambios en menos de 15 segundos.
- El número de usuarios simultáneos del despacho crece lo suficiente para que las
  consultas pesen.
