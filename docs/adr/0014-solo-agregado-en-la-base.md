# ADR 0014 - Solo agregado en la base de datos

Estado: aceptado
Fecha: 2026-12-08

## Contexto

Los hechos de los servicios y los cobros nunca se modifican ni se eliminan. Los errores
se corrigen con un registro nuevo y la base de datos lo garantiza (R9). Eso hace confiable
la auditoría de cobros. El modelo de datos extiende la regla a las versiones publicadas,
las recepciones y confirmaciones de versión, las conformidades con los términos de uso,
las posiciones, las cotizaciones y el registro de cambios, y las marca como solo agregado
en sus tablas por entidad.

Las posiciones de más de 12 meses solo se reducen (R7, ADR 0013).

## Opciones consideradas

R9 pide que lo garantice la base de datos. La decisión combina permisos por rol y un
trigger.

## Decisión

La base impide UPDATE y DELETE en hechos, cobros, versiones, recepciones y confirmaciones
de versión, conformidades con los términos, posiciones, cotizaciones y registro de
cambios. Los cobros y las cotizaciones existen con la expansión de finanzas.

La base lo impide con dos mecanismos a la vez.

- **Tres roles de la base.**
  - **Dueño.** Aplica las migraciones.
  - **Aplicación.** La usa Django. No tiene UPDATE ni DELETE sobre esas tablas.
  - **Reducción de recorridos.** Lo usa la tarea que reduce las posiciones de más de 12
    meses (ADR 0013).
- **Un trigger** que rechaza cambios y borrados en esas tablas.

Reglas operativas:

- **Excepción de las posiciones.** El trigger de la tabla de posiciones deja pasar el
  DELETE solo al rol de reducción. Las demás tablas no tienen excepción.
- **Las correcciones son filas nuevas** vinculadas a la original (R9).
- **Las migraciones** no corren con el rol de la aplicación.
- **El rol de la aplicación** no es dueño de las tablas ni puede cambiar sus permisos.

## Consecuencias

- **Pruebas.** Cada tabla de solo agregado tiene pruebas que intentan un UPDATE y un
  DELETE y esperan que la base los rechace.
- **Reducción.** La tarea de reducción (CU-06.05) corre con el rol de reducción. Las
  pruebas verifican que el DELETE de ese rol pasa en las posiciones y que el de
  cualquier otro rol, o en cualquier otra tabla, se rechaza.
- **Despliegue.** El `.env` guarda las credenciales de cada rol (R23). El paso 2.5 crea
  los roles.
- **Modelo de datos.** El criterio "Solo agregado" ya lo describe.

## Se reabre si

- Aparece una tabla de solo agregado que necesita borrarse por una obligación legal.
