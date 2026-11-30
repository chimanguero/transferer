# 1. Especificación

Qué es Transferer, para qué sirve, quién lo usa y dentro de qué límites. Es la primera
parte de la fuente de verdad del proyecto. Los casos de uso (`docs/2-analisis/`) y el
diseño (`docs/3-diseno/`) se derivan de acá, y el código se contrasta contra todo eso.

| Archivo | Contenido |
|---|---|
| [01-introduccion.md](01-introduccion.md) | Introducción, nombre, problema, para qué sirve, a quién está dirigido, plataforma e integraciones |
| [02-glosario.md](02-glosario.md) | Siglas, términos del dominio y términos técnicos |
| [03-descripcion-general.md](03-descripcion-general.md) | Funciones del producto por módulo y características de los usuarios |
| [04-restricciones.md](04-restricciones.md) | Restricciones y límites del alcance, con su justificación |

Los requisitos funcionales por módulo y los no funcionales van en
`docs/2-analisis/requisitos.md`, que se escribe una vez validado lo anterior.

## Validación con el comitente

### Resueltas (2026-11-29)

Cada respuesta ya está volcada en el documento que corresponde.

| # | Pregunta | Respuesta | Dónde impacta |
|---|---|---|---|
| 1 | ¿Alguien además de la manager necesita ver la operación? | Sí. El dueño ve todo (estadísticas, mapa, flota, despacho), pero no edita. Crear, asignar y publicar es solo de la manager. | Rol *Dirección* (03) |
| 2 | ¿Cómo se identifica el chofer en la tablet? | Con un PIN por chofer. | Módulo 1 (03) |
| 3 | ¿Cuánto se guardan las posiciones GPS? | Recorrido completo 12 meses; los kilómetros calculados, siempre. | R7 (04) |
| 4 | ¿Cómo le llegan los avisos a la manager? | En pantalla y como notificación al celular. | Módulo 10 (03), integraciones (01) |
| 5 | ¿Entra el mantenimiento de vehículos? | No, queda como expansión futura. | Expansiones futuras (03) |
| 6 | ¿Para qué se usan las horas trabajadas? | Como información y para repartir los traslados entre choferes. La liquidación de sueldos queda como expansión futura. | Módulos 4 y 8, expansiones futuras (03) |
| 7 | ¿Se consolidan las monedas? | Sí, todo en pesos argentinos a la cotización oficial del BCRA. | R10 (04), módulo 7 (03) |
| 8 | ¿Cómo se informa a los choferes del rastreo? | El comitente se lo dice personalmente al enseñarles el sistema. Además, la tablet muestra un aviso la primera vez que cada chofer toma turno y guarda su conformidad. | R7 (04), módulo 1 (03) |
| 9 | ¿De dónde sale la cotización? | Toda cotización sale del Banco Central (BCRA), que publica todas las monedas y tiene una API pública. El Banco Nación no cotiza el peso chileno. | R10 (04), integraciones (01) |
| 10 | ¿Qué pasa con un turno que nadie cerró? | Se cierra solo a medianoche, o cuando otro chofer toma turno en la misma tablet. | Módulo 1 (03) |
| 11 | ¿Cómo llegan las notificaciones al celular? | Como notificaciones push, solo a la manager. Al dueño no le llegan. | Módulo 10 (03), integraciones (01) |
| 12 | ¿Cómo se actualizan las tablets? | Solo tienen datos móviles. Lo chico y crítico (app, WebView, Chrome, parches) va por datos; las actualizaciones grandes de Android, a mano cada tanto con Wi-Fi. | R2 (04) |
| 13 | ¿Cómo se protege el acceso al sistema? | En dos niveles. La aplicación web para manager y dueño va en internet con verificación en dos pasos; tablets, administración, base y SSH quedan dentro de una red privada propia (WireGuard). | R23 y R25 (04) |
| 14 | ¿Cómo llegan las notificaciones push? | Con Web Push a la aplicación web instalada en el celular de la manager, sin app extra, sin costo y cifrado de punta a punta. | Integraciones (01) |
| 15 | ¿Qué pasa con el acceso SSH? | Nunca se puede perder ni comprometer. SSH solo por la red privada con claves, la consola del proveedor como emergencia y reglas para tocar la red. | R26 (04) |
| 16 | ¿Qué se guarda del recorrido después de 12 meses? | La posición inicial y final de cada turno y de cada servicio, más una cada 5 minutos. | R7 (04) |
| 17 | ¿Cómo se entrega la app a las tablets? | Una sola aplicación web; en las tablets, empaquetada con Capacitor (GPS en segundo plano, arranque automático). La parte web se actualiza sola; el envoltorio, con Obtainium. | Plataforma (01) |
| 18 | ¿Con qué licencia se publica el código? | AGPL-3.0. | - |

### Pendientes

Ninguno por ahora. Las preguntas nuevas se agregan acá con el mismo formato.
