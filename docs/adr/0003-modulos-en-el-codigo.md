# ADR 0003 - Módulos en el código: una app de Django por módulo

Estado: aceptado
Fecha: 2026-12-08

## Contexto

El modelo de datos ordena los módulos de abajo hacia arriba. Una tabla solo apunta a
tablas de su módulo o de uno inferior (`docs/3-diseno/modelo-de-datos.md`, "Fronteras
entre módulos"). Lo mantiene una sola persona (R19), así que la regla tiene que
verificarse sola. Si no, se rompe sin que nadie lo note.

## Opciones consideradas

El modelo de datos ya fija las capas. La decisión las traslada al código, con una app de
Django por módulo y una herramienta que verifica los imports.

## Decisión

Cada módulo es una app de Django. Las capas del modelo de datos se verifican con
import-linter: una app no importa de una app de nivel superior.

| Nivel | App | Importa de |
|---|---|---|
| 1 | Configuración | |
| 2 | Catálogos | Configuración |
| 3 | Cuentas, roles y dispositivos | Catálogos |
| 4 | Reservas | Catálogos, cuentas |
| 5 | Despacho | Reservas, catálogos, cuentas |
| 6 | Ejecución del servicio | Despacho, reservas, cuentas, configuración |
| 7 | Cobros | Ejecución, reservas, cuentas, configuración |
| 7 | Seguimiento de la flota | Despacho, cuentas, catálogos |
| 7 | Flota y personal | Catálogos, cuentas |
| 8 | Avisos, registro de cambios y tareas | Cualquiera |
| 9 | Reportes y estadísticas | Todos |

Reportes y estadísticas no tiene tablas propias. Va en el nivel más alto, sobre todos los
módulos, y lee de todos.

Reglas operativas:

- **Un contrato por capa.** El contrato de import-linter replica la tabla. El módulo 10
  figura en dos filas del modelo de datos (configuración y transversales), y cada fila es
  una app.
- **Falla de la integración continua.** Un import que viola un contrato rompe las pruebas
  y no entra a la rama principal.

## Consecuencias

- **Esqueleto.** El paso 2.1 del plan crea las apps con sus capas y configura
  import-linter. El paso 2.2 lo corre en la integración continua.
- **Agente.** El guardián de fronteras (fase 2) revisa que los contratos sigan la tabla
  del modelo de datos.
- **Cambios en las capas.** Mover un módulo de nivel exige cambiar antes el modelo de
  datos.

## Se reabre si

- Una funcionalidad necesita que un módulo inferior dependa de uno superior y no se
  resuelve con datos que baje el superior.
