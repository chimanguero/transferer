# ADR 0015 - Tareas programadas con cron y comandos de Django

Estado: Reemplazado por ADR 0023
Fecha: 2026-12-08

## Contexto

Varias tareas corren solas en el servidor, sin tareas rutinarias del administrador (R19,
RNF17): la vigilancia de los servicios del día, la reducción de los recorridos y la
regeneración del mapa (CU-06.04, CU-06.05, ADR 0012). La carga de las cotizaciones se
suma con la expansión de finanzas (CU-07.04). Si una falla, o no corre a su hora, el
sistema avisa al administrador (RF10.7, CU-10.05). El canal del aviso es el del ADR 0019.

La escala es chica (R21) y un solo servidor aloja todo (R20).

## Opciones consideradas

- **Cron con comandos de Django.** Sin piezas nuevas.
- **Cola de tareas con un intermediario, como Redis.** Descartada: suma una pieza que
  R19 no justifica con la escala de R21.

## Decisión

Un contenedor con cron corre comandos de Django cada minuto. No hay cola de tareas ni
Redis.

Reglas operativas:

- **Registro de cada ejecución.** Cada corrida queda en `EjecucionTarea`, con la tarea, la
  hora y el resultado.
- **Falla.** Una tarea que da error o que no corrió a su hora cuenta como falla y da un
  aviso al administrador (CU-10.05, ADR 0019).
- **Horarios en la hora de la operación** (R5), con los valores de los parámetros
  (CU-10.04).
- **Señal de vida.** Una tarea del propio cron envía la señal al control de latidos
  (ADR 0019). Si el contenedor de cron se detiene, la señal falta y llega el aviso.
- **Configuración versionada.** El contenedor y su cron están en el repositorio del
  producto (RNF18). Su lugar en el Compose de producción está en el de la instalación,
  sin secretos (R26, ADR 0020).

## Consecuencias

- **Docker Compose.** Agrega un servicio de cron a los de la aplicación y la base
  (ADR 0002).
- **Tareas sin caso propio.** La copia nocturna y las actualizaciones tienen su
  mecanismo (ADR 0013 y 0017) y las vigila CU-10.05.
- **Modelo de datos.** `EjecucionTarea` entra al módulo de transversales (ADR 0003).
- **Servidor caído.** Una tarea que no corre porque el servidor está apagado queda sin
  ejecutar a su hora y el servidor no puede avisar. Ese caso lo cubre el control externo
  de latidos del ADR 0019. Si el que se detiene es el contenedor de cron, falta la señal
  de vida y el control externo avisa igual.

## Se reabre si

- Una tarea necesita más de lo que un comando cada minuto puede dar, por ejemplo
  ejecución en paralelo o reintentos con espera.
