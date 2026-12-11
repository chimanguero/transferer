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

Queda por resolver cómo reacciona un módulo superior a un cambio hecho en uno inferior.

- **Orquestar desde el módulo superior.** El superior llama al inferior y después actúa.
  La dependencia queda a la vista y import-linter la verifica.
- **Señales de Django.** Descartadas para esto. Esconden la dependencia: el inferior
  dispara algo que el superior escucha, y import-linter no la ve.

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
| 7 | Cobros (expansión de finanzas) | Ejecución, reservas, cuentas, configuración |
| 7 | Seguimiento de la flota | Despacho, cuentas, catálogos |
| 7 | Flota y personal | Catálogos, cuentas |
| 8 | Avisos, registro de cambios y tareas | Cualquiera |
| 9 | Reportes y estadísticas | Todos |

Reportes y estadísticas no tiene tablas propias. Va en el nivel más alto, sobre todos los
módulos, y lee de todos.

Reglas operativas:

- **Un solo contrato de capas.** El contrato de import-linter replica los niveles de la
  tabla. Una app puede importar de cualquier nivel inferior. La columna "Importa de"
  describe lo que cada módulo necesita hoy, no una prohibición. El módulo 10 figura en
  dos filas del modelo de datos (configuración y transversales), y cada fila es una app.
- **Falla de la integración continua.** Un import que viola un contrato rompe las pruebas
  y no entra a la rama principal.
- **Reacciones entre módulos.** Cuando un cambio en un módulo inferior tiene que
  provocar algo en uno superior, la operación la orquesta el módulo superior: llama al
  inferior y después actúa. Una reserva modificada que deja un servicio en conflicto o
  en revisión es un caso. Despacho expone la operación, llama a reservas y revisa sus
  servicios. Un vehículo marcado no disponible que afecta servicios es otro.
- **Estados derivados hacia abajo.** Los estados de la reserva son derivados (criterios
  de `docs/3-diseno/modelo-de-datos.md`). Los calcula el módulo que tiene los datos, que
  lee hacia abajo. Reservas sabe solo si una reserva está cancelada. Despacho calcula el
  estado completo con una función que recibe la reserva.
- **Señales de Django.** No se usan para reaccionar entre módulos. Quedan solo para el
  registro de cambios (CU-10.03).
- **Cambios que ve el registro.** En los modelos con registro de cambios (RF10.3) no se
  usan `QuerySet.update()`, `bulk_update()` ni `bulk_create()`, que no disparan señales.
  Cada cambio se guarda con `save()`, objeto por objeto.

## Consecuencias

- **Esqueleto.** El paso 2.1 del plan crea las apps con sus capas y configura
  import-linter. El paso 2.2 lo corre en la integración continua.
- **Agente.** El guardián de fronteras (fase 2) revisa que el contrato siga los niveles
  de la tabla del modelo de datos.
- **Cambios en las capas.** Mover un módulo de nivel exige cambiar antes el modelo de
  datos.

## Se reabre si

- Una funcionalidad necesita que un módulo inferior dependa de uno superior y no se
  resuelve con datos que baje el superior.
