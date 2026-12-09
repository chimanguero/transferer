# ADR 0009 - PostGIS para posiciones, paradas y distancias

Estado: aceptado
Fecha: 2026-12-08

## Contexto

R20 fija PostgreSQL con PostGIS. El sistema guarda posiciones del vehículo durante el
turno (R7), lugares y paradas con su ubicación en el mapa, y calcula distancias: los
kilómetros de cada servicio (RF6.5) y los avisos de llegada y de detención (RF6.6, RF6.7).
La tablet detecta sola la llegada a una parada por la cercanía del vehículo (R8). Los
avisos se calculan con horarios y distancias simples (R16).

Seis vehículos con una posición cada 30 segundos durante 14 horas dan unos 10.000 puntos
por día y unos 3,7 millones por año.

## Opciones consideradas

R20 ya fija PostGIS. Este ADR registra para qué se usa y qué reglas siguen de ahí.

## Decisión

Las posiciones, los lugares y las paradas se guardan con tipos geográficos de PostGIS. Las
distancias, los recorridos y las consultas por cercanía se resuelven en la base.

Reglas operativas:

- **Sin particiones ni tablas especiales.** PostgreSQL con PostGIS maneja el volumen
  previsto sin ellas (R21).
- **La imagen de la aplicación incluye GDAL** y la de la base incluye PostGIS (plan,
  paso 2.1).
- **Sin cálculo de rutas.** PostGIS no reemplaza al motor de rutas que R16 deja fuera de
  la primera versión.

## Consecuencias

- **Integración continua.** Las pruebas corren contra PostGIS (plan, paso 2.2).
- **Copias.** Las posiciones entran en la copia de la base y en la retención del
  ADR 0013.
- **Reducción.** La reducción de recorridos de más de 12 meses se hace en la base
  (ADR 0013).

## Se reabre si

- El volumen de posiciones supera por mucho el previsto y las consultas dejan de
  responder en los tiempos de RNF5.
