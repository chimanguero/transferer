# ADR 0020 - Repositorio privado de cada instalación

Estado: aceptado
Fecha: 2026-12-10

El despliegue es manual desde el ADR 0025: no hay ventana ni cambios que lleguen solos al
servidor. Lo demás de este ADR sigue.

## Contexto

El repositorio del producto es público (R24) y genérico. Hasta ahora guardaba también lo
de la primera instalación: la configuración y la bitácora del servidor (`infra/servidor/`)
y los valores de la instalación (`docs/primera-instalacion.md`). R26 pide versionar la
configuración del servidor, sin secretos, para poder reconstruirlo desde cero. R23 deja
los secretos fuera de todo repositorio.

El servidor solo acepta SSH por la VPN (ADR 0010), así que la integración continua de
GitHub no puede entrar al servidor a desplegar.

## Opciones consideradas

- **Todo en el repositorio público.** Mezcla producto e instalación. Los valores reales de
  cada empresa quedan públicos.
- **Fork del producto por instalación.** En GitHub, el fork de un repositorio público es
  público. Además, mantener dos copias del código obliga a una sola persona (R19) a pasar
  cada cambio de un lado al otro.
- **Servidor Git propio (Gitea en una Raspberry).** Suma una máquina más para mantener,
  con copias, luz y conexión propias. Y guarda justo lo que hace falta cuando algo se
  rompe (la bitácora y el procedimiento si se pierde la VPN).
- **Repositorio privado de la instalación en GitHub, sin copia del código.** Elegida.

## Decisión

El producto queda en un repositorio público y cada instalación tiene uno privado propio.

Reglas operativas:

- **Producto.** `transferer` es público y genérico. No guarda valores de ninguna
  instalación. Su `docs/instalacion.md` lista los parámetros de cada instalación, sin
  valores.
- **Repositorio de la instalación.** Privado, uno por instalación. Contiene:
  - la configuración y la bitácora del servidor (`infra/servidor/`);
  - los valores de la instalación (`docs/instalacion.md`), con la lista de parámetros que
    define el producto;
  - el Compose de producción y el Caddyfile con su dominio (plan, paso 2.5);
  - el `.env.example` de producción, sin secretos;
  - la configuración de las tablets (servidor y VPN);
  - los scripts de carga de los datos reales (plan, paso 5.2).
- **Secretos.** Siguen fuera de los dos repositorios, en el `.env` del servidor y en
  KeePassXC (R23).
- **Sin código del producto.** El repositorio de la instalación no contiene código. Lo
  que es de una instalación se lee de la configuración. La zona horaria (R5) ya es una
  variable de entorno.
- **Lógica de una sola instalación.** No se agrega en su repositorio. Va al producto,
  configurable.
- **Despliegue.** El servidor baja la versión del producto y nadie entra desde afuera. El
  repositorio de la instalación fija el canal que sigue: la última versión de la rama
  principal con las pruebas en verde. Así, un cambio de Dependabot integrado llega solo,
  como pide el ADR 0017. Fijar una versión puntual queda para una urgencia. El detalle
  del mecanismo se arma en el paso 2.5 del plan y sigue las reglas del ADR 0017
  (ventana, chequeo de salud, vuelta atrás y migraciones revisadas).

## Consecuencias

- **Repositorio público.** `infra/servidor/` y `docs/primera-instalacion.md` salieron. Su
  historial anterior queda, ya revisado sin secretos ni datos reales.
- **Producto.** `docs/instalacion.md` lista los parámetros de cada instalación, sin
  valores.
- **Otros documentos.** Los ADR 0001, 0007, 0010, 0013, 0015, 0017 y 0019, la
  metodología y el plan remiten a la bitácora o a los valores del repositorio de la
  instalación. El ADR 0017 sigue vigente. Solo cambia dónde se anota la ventana de
  despliegue.
- **ADR 0002.** La zona horaria pasa de un valor fijo a la configuración de cada
  instalación.
- **Restricciones.** R23 habla de los repositorios, R24 del repositorio del sistema y R26
  del repositorio privado de la instalación.
- **Licencia.** Con solo configuración en el repositorio privado, la AGPL no suma
  obligaciones. Una modificación del código para una instalación tendría que ofrecerse a
  quienes usan el sistema. Por eso la lógica va al producto.
- **GitHub gratuito.** El repositorio privado tiene 2.000 minutos de Actions por mes y no
  tiene protección de ramas. Alcanza, porque la integración continua corre en el
  producto.
- **Especificación.** La introducción, R5 y las demás partes con datos de la primera
  instalación se generalizan en el paso 6.4 del plan, como ya estaba previsto.

## Se reabre si

- Una instalación necesita algo que no se puede resolver con configuración.
- GitHub cambia las condiciones de los repositorios privados gratuitos.
