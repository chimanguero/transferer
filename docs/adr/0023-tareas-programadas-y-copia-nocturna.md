# ADR 0023 - Tareas programadas y copia nocturna

Estado: aceptado
Fecha: 2026-12-16
Reemplaza: ADR 0015

El canal de los avisos al administrador es el del ADR 0024, que reemplaza al 0019 en esa
parte.

## Contexto

Varias tareas corren solas en el servidor, sin tareas rutinarias del administrador (R19,
RNF17): la vigilancia de los servicios del día, la reducción de los recorridos y la
regeneración del mapa (CU-06.04, CU-06.05, ADR 0012). La carga de las cotizaciones se
suma con la expansión de finanzas (CU-07.04). Si una falla, o no corre a su hora, el
sistema avisa al administrador (RF10.7, CU-10.05). El canal del aviso es el del ADR 0019.

El ADR 0015 resolvió esas tareas con un contenedor de cron clásico que corre comandos de
Django. Ese planteo deja dos cosas abiertas:

- **El cron clásico.** Suma un programa más a la imagen, o una dependencia binaria, para
  algo que Django puede hacer solo.
- **La copia nocturna.** Es una copia diaria de la base fuera del servidor (R20), cifrada,
  con la retención del ADR 0013. restic y su acceso al Drive (ADR 0001) viven en el host.
  Sus credenciales son secretos (R23) que la aplicación no necesita.

La escala es chica (R21) y un solo servidor aloja todo (R20).

## Opciones consideradas

Para el contenedor de cron:

- **Un proceso de Django en bucle.** Sin dependencias nuevas. La imagen es la misma que la
  de la web, con otro comando.
- **supercronic con un crontab.** Descartada. Es una dependencia binaria más que
  mantener.

Para la copia nocturna:

- **En el host, con un timer de systemd.** restic y su acceso al Drive quedan donde ya
  están, y sus credenciales no entran a ningún contenedor.
- **restic y rclone dentro del contenedor de cron.** Descartada. Las credenciales de la
  copia quedarían al alcance de la aplicación y la imagen crece.

## Decisión

El contenedor de cron corre `manage.py cron`, un proceso de Django en bucle. La copia
nocturna corre en el host, como root, con un timer de systemd, y registra su resultado en
el sistema.

Reglas operativas:

- **Tareas programadas.** Cada minuto, el proceso ejecuta las tareas que tocan. Las
  tareas y su intervalo están en la tabla `PROGRAMADAS` de
  `transferer/transversales/tareas.py`.
- **Señal de vida.** Cada `LATIDO_MINUTOS`, el mismo proceso manda la señal al control
  de latidos (ADR 0019), en `LATIDO_URL`. La dirección es solo https. El token vive en un
  `cron.env` aparte del servidor (R23). Si el proceso se detiene, la señal falta y el
  control externo avisa.
- **Copia nocturna.** Vive en `infra/tareas/` del producto: `copia-nocturna.sh`,
  `transferer-copia.service` y `transferer-copia.timer`. Vuelca la base con `pg_dump`
  desde el contenedor de la base y verifica el volcado con `pg_restore -l` antes de
  subirlo. Lo sube con restic, que cifra antes de que salga del servidor (R20), y aplica
  la retención 7/4/3 del ADR 0013.
- **Hora de la copia.** La hora del timer es de cada instalación.
- **Puente con el sistema.** La copia registra su resultado con
  `manage.py registrar_tarea` en `EjecucionTarea`. Una falla da el aviso al
  administrador (ADR 0019).
- **Copia que no corrió.** Una tarea del cron revisa cada hora que haya una copia
  correcta en las últimas 26 horas. Si no hubo ninguna copia, cuenta desde que el cron
  empezó a vigilar. Avisa una vez por lapso.

Se mantiene del ADR 0015:

- **Registro de cada ejecución.** Cada corrida queda en `EjecucionTarea`, con la tarea, la
  hora y el resultado.
- **Falla.** Una tarea que da error o que no corrió a su hora cuenta como falla y da un
  aviso al administrador (CU-10.05, ADR 0019).
- **Horarios en la hora de la operación** (R5), con los valores de los parámetros
  (CU-10.04).
- **Configuración versionada.** El contenedor, el proceso y los archivos de la copia están
  en el repositorio del producto (RNF18). Su lugar en el Compose de producción y la hora
  del timer están en el de la instalación, sin secretos (R26, ADR 0020).
- **Sin cola de tareas ni Redis.**

## Consecuencias

- **Docker Compose.** El servicio de cron usa la imagen de la web con el comando
  `manage.py cron` y lee el `cron.env` aparte.
- **Código.** Suma el comando `cron`, la tabla `PROGRAMADAS`, el comando
  `registrar_tarea` y la tarea que vigila la copia. `EjecucionTarea` sigue en el módulo de
  transversales (ADR 0003).
- **Servidor.** El host instala el servicio y el timer de la copia, y guarda el
  `cron.env` con permisos de root. Cada cambio va a la bitácora de la instalación.
- **Parámetros de la instalación.** `LATIDO_URL`, `LATIDO_MINUTOS` y la hora de la copia.
- **Servidor caído.** Una tarea que no corre porque el servidor está apagado queda sin
  ejecutar y el servidor no puede avisar. Ese caso lo cubre el control externo de latidos
  del ADR 0019.

## Se reabre si

- Una tarea necesita más de lo que una pasada por minuto puede dar, por ejemplo ejecución
  en paralelo o reintentos con espera.
- restic o el acceso al Drive dejan de vivir en el host.
