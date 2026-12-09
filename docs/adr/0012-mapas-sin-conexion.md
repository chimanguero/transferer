# ADR 0012 - Mapas sin conexión: MapLibre y teselas vectoriales propias

Estado: aceptado
Fecha: 2026-12-08

## Contexto

La tablet muestra, con el servicio iniciado, un mapa de sus paradas y la posición del
vehículo, también sin señal (RF5.6, RF5.7). La zona de operación queda guardada en la
tablet. Gran parte de los recorridos pasa por zonas sin señal (R1).

La tablet usa solo datos móviles y voz. Lo grande, como el mapa de la zona, se actualiza
con Wi-Fi (R2). El mapa de la flota y los recorridos en la web también necesitan un mapa
(RF6.2).

## Opciones consideradas

- **Leaflet.** Dibuja teselas en imagen. Sin conexión hace falta guardar una imagen por
  tesela y por nivel de zoom, y el estilo no se puede ajustar en la tablet. Para teselas
  vectoriales necesita complementos de terceros.
- **MapLibre GL JS con teselas vectoriales propias en PMTiles.** Dibuja teselas
  vectoriales, un solo archivo por zona que se guarda en la tablet y se publica desde el
  servidor.

## Decisión

El mapa es MapLibre GL JS, en la tablet y en la web, con teselas vectoriales propias en
PMTiles.

Reglas operativas:

- **Origen.** Un extracto de OpenStreetMap de la zona, que se obtiene con
  `pmtiles extract` sobre el mapa base de Protomaps.
- **Estilo propio de alto contraste**, pensado para el sol de frente (R22). Fuentes e
  íconos locales, sin servicios externos.
- **Mismo archivo en la tablet y en la web.** El servidor publica el archivo y lo usa
  también para el mapa de la flota.
- **Actualización.** El mapa se regenera cada seis meses, de forma automática (ADR 0015).
  La tablet lo descarga solo con Wi-Fi (R2).
- **Atribución.** La atribución de OpenStreetMap queda visible (licencia ODbL).
- **Sin trazado de ruta.** Queda para la expansión de cálculo de rutas (R16).

## Consecuencias

- **Interfaz.** MapLibre se incluye en el repositorio (plan, paso 2.3).
- **Tablet sin mapa.** Muestra la lista de paradas sin mapa, con una advertencia
  (CU-05.03).
- **Prueba de campo.** El paso 3.3 prueba el mapa sin conexión.
- **Tamaño.** El archivo baja por Wi-Fi y no por datos móviles (RNF4).
- **Tarea programada.** La regeneración semestral figura entre las tareas del ADR 0015 y
  su falla da aviso al administrador (RF10.7).

## Se reabre si

- Protomaps deja de publicar el mapa base o cambia sus condiciones de uso.
- El tamaño del archivo de la zona no entra en las tablets.
