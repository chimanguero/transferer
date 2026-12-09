# ADR 0006 - Posición en segundo plano: plugin libre con servicio en primer plano

Estado: aceptado
Fecha: 2026-12-08

## Contexto

La tablet registra la posición del vehículo mientras hay un chofer en turno (R7). Tiene
que seguir haciéndolo con la pantalla apagada o la aplicación en segundo plano. De esa
posición sale la llegada automática a cada parada (R8). Todo el software involucrado en
el sistema es libre (R25) y el código se publica con licencia AGPL-3.0 (R24).

## Opciones consideradas

- **Plugin libre de Capacitor con un servicio en primer plano de Android.** Sin costo de
  licencia y compatible con el código libre del proyecto.
- **Transistorsoft.** Es más pulido. Tiene licencia paga para Android.

## Decisión

La posición en segundo plano la registra un plugin libre de Capacitor, con un servicio en
primer plano de Android. La decisión se confirma en la prueba de campo (paso 3.3 del
plan), y las tablets restantes se compran después, en el paso 3.4.

Reglas operativas:

- **Solo durante el turno.** Fuera del turno no se registra nada (R7).

## Consecuencias

- **Pruebas.** El paso 3.2 prueba el prototipo como webapp instalada y empaquetado con
  Capacitor. El 3.3 mide huecos y precisión del GPS con la pantalla apagada.
- **Datos.** Las posiciones se guardan en la tablet (ADR 0005) y se envían por la
  sincronización (ADR 0007).

## Se reabre si

- La prueba de campo muestra huecos o una precisión que el plugin libre no resuelve.
- El plugin deja de mantenerse.
