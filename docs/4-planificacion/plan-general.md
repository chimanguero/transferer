# Plan de trabajo general

El plan lleva a Transferer de cero a producción en siete fases, con la misma lógica que
Huella Urbana. Primero van los cimientos, después la documentación como fuente de verdad,
después la base técnica y recién entonces los casos de uso, en entregas. Suma dos cosas
que Huella no tenía, la infraestructura con red privada y una prueba temprana de la
tablet.

La guía detallada de cada paso se escribe al llegar a cada fase.

## Fase 0 - Cimientos: cuentas, repo e infraestructura

- **0.1 Cuentas y llaves personales.** Verificación en dos pasos en GitHub; KeePassXC; dos
  claves SSH (principal y de respaldo, guardada aparte).
- **0.2 Crear el repo `transferer`.** Público, licencia AGPL-3.0, README, `.gitignore`,
  estructura de `docs/` y la rama `main` protegida.
- **0.3 Escribir y volcar la documentación.** La especificación; `metodologia.md`
  (adaptada de Huella a una persona, con la prueba en tablet real como parte de
  "terminado"); las guías de revisión adaptadas a Transferer.
- **0.4 Contratar el VPS.** Consola web de emergencia, 2 GB de RAM como mínimo, snapshots,
  IPv4, centro de datos cercano; Debian.
- **0.5 Dominio y DNS.** Dominio propio en Cloudflare, sin proxy.
- **0.6 Endurecer el servidor.** Usuario propio, SSH solo con claves, parches automáticos,
  firewall con reversión automática, consola de emergencia probada; `infra/` en el
  repositorio de la instalación.
- **0.7 Red privada.** WireGuard nativo; SSH solo dentro de la VPN; desde internet, solo
  el túnel y el HTTPS de la webapp.
- **0.8 Preparar las copias.** restic y rclone hacia el Drive de la empresa, con ensayo de
  restauración. El acceso al Drive usa un cliente de Google propio (ADR 0001). El respaldo
  real de la base va en 2.5.

## Fase 1 - Análisis y diseño: la fuente de verdad

- **1.1 Requisitos.** Funcionales por módulo y no funcionales, en el formato de Huella.
- **1.2 Casos de uso.** Tablas por módulo, diagramas de actores y de casos de uso
  (Mermaid).
- **1.3 Modelo de datos y estados.** Diagrama entidad-relación por módulo y diagramas de
  estados de servicio, reserva, avance en el itinerario, cobro, turno y publicación del
  día (Mermaid).
- **1.4 ADRs técnicos.** Stack; módulos en el código; una sola webapp, con la excepción
  de las pantallas del chofer, que van empaquetadas con Capacitor en las tablets; datos
  en la tablet; posición en segundo plano; sincronización sin conexión; actualización de
  la app de la tablet; PostGIS; acceso en dos niveles; Web Push; mapas sin conexión
  (MapLibre y teselas propias); retención y reducción de recorridos; solo agregado en la
  base; tareas programadas; actualización del despacho; actualizaciones automáticas;
  cotizaciones del BCRA; canal de los avisos al administrador.
- **1.5 Validación.** Casos de uso revisados con el comitente y la manager.
- **1.6 Planificación.** Estimación en puntos (1 punto = 3 h), entregas con margen y orden
  de recorte, cronograma tentativo
  ([planificacion.md](planificacion.md)).

## Fase 2 - Base técnica común

- **2.1 Esqueleto del proyecto.** Django con configuración `base`/`dev`/`prod`, zona
  horaria por configuración (R5, ADR 0020), apps con sus capas e `import-linter`, Docker
  Compose con PostGIS y GDAL en la imagen.
- **2.2 Calidad automática.** ruff, djLint, pre-commit, pytest e integración continua en
  GitHub Actions con PostGIS y cobertura. La rama `main` pasa a exigir las pruebas en
  verde; desde ahí, cada cambio entra por una rama y un pull request. Dependabot semanal
  (ADR 0017 y 0025).
- **2.3 Base de la interfaz.** Plantillas, Tailwind sin Node, HTMX, Alpine y MapLibre
  incluidos en el repo; webapp instalable (manifiesto y service worker). Las pantallas del
  chofer son la excepción: HTML estático con Alpine que lee los datos de la tablet,
  empaquetado con Capacitor (ADR 0004).
- **2.4 Datos de demostración.** Un comando reproducible con datos inventados.
- **2.5 Despliegue.** Caddy con certificado por desafío DNS y Gunicorn; webapp en
  internet, panel de administración y base solo en la VPN; secretos con
  `.env.example`; respaldo real de la base y primera prueba de restauración. Los tres
  roles de la base (ADR 0014), el contenedor de tareas programadas (ADR 0023) y el
  control externo de latidos como único canal de los avisos (ADR 0024). El despliegue es
  manual (ADR 0025).
  La webapp queda solo dentro de la VPN hasta que el segundo paso (CU-01.02) esté
  integrado. Recién entonces se abre el dominio público (R25).

## Fase 3 - Prueba de riesgo: tablet y GPS

Arranca al terminar la Fase 0 y corre en paralelo con la Entrega 1, desde la parte 1a.
Termina antes de la Entrega 2.

- **3.1 Comprar una tablet** con chip, soporte y cargador de 12 V; VPN siempre activa.
- **3.2 Prototipo mínimo.** GPS cada 30 s, guardado local y subida al servidor; probado
  como webapp instalada y empaquetado con Capacitor (ADR 0004).
- **3.3 Prueba de campo.** Un turno completo a Tolhuin para medir huecos y precisión del
  GPS con la pantalla apagada, la detección de llegadas a las paradas, el mapa sin
  conexión, apagados y reinicios, lectura al sol y frío, y llamadas de voz con altavoz
  desde la tablet, con el chip de la operadora que se va a usar, en ruta.
- **3.4 Decidir, preparar la distribución y comprar.** Confirmar los ADRs. La aplicación
  va empaquetada (ADR 0004): APK en la integración continua, clave de firma resguardada y
  actualizaciones (parte web desde el servidor; APK con Obtainium en cada tablet, que lee
  las versiones publicadas en GitHub, y el administrador confirma con un toque, ADR 0008).
  Comprar las que falten.

## Fase 4 - Desarrollo por entregas (vertical slices)

Cada caso de uso atraviesa modelo, lógica, interfaz y pruebas. Al cerrar cada entrega se
contrasta con la documentación y se registra en `docs/4-planificacion/iteraciones.md`.

- **4.1 Entrega 1 - Oficina.** En dos partes. La 1a, el camino principal de la gestión
  diaria: ingreso con verificación en dos pasos, usuarios y choferes, catálogos,
  reservas, calendario, armado, asignación y publicación de servicios, y exportación de
  la hoja de ruta y las agendas. La 1b, las extensiones de la 1a y el resto: seguridad
  básica, auditoría y parámetros, avisos y Web Push, reservas recurrentes, reparto y
  tercerización y cancelaciones.
- **4.2 Entrega 2 - Seguimiento.** App del chofer mínima: tablets, PIN, turno con
  conformidad de rastreo, posición y sincronización sin conexión. Mapa en vivo y
  recorrido de cada vehículo.
- **4.3 Entrega 3 - App del chofer.** Bajada de las versiones publicadas y su
  recepción; hoja de ruta, detección de llegadas, hechos; mapa del servicio iniciado en
  la tablet y kilómetros de cada servicio; vigilancia de los servicios del día.
- **4.4 Entrega 4 - Control.** Horas y kilómetros por chofer; estadísticas y vistas de
  control para Dirección; reducción nocturna de recorridos de más de 12 meses.

## Fase 5 - Puesta en marcha

- **5.1 Instalar las tablets** en los 6 vehículos, más la de repuesto.
- **5.2 Cargar los datos reales.**
- **5.3 Capacitar y dar de alta los equipos.** Webapp y llave de acceso de manager y
  dueño; notificaciones en el celular de la manager (en iPhone, con la webapp instalada
  en la pantalla de inicio); capacitación y explicación del GPS a los choferes; pedir a
  los choferes que borren la agenda del celular después de usarla; procedimiento para un
  cambio de teléfono.
- **5.4 Marcha en paralelo** con la planilla.
- **5.5 Salida a producción**, con una nueva prueba de restauración antes.

## Fase 6 - Operación y portfolio

- **6.1 Monitoreo.** Uptime Kuma, disco y verificación de las copias.
- **6.2 Mantenimiento.** Actualizaciones, soporte e incidencias.
- **6.3 Portfolio.** Demo pública con datos inventados, separada del servidor de la
  primera instalación; README con capturas.
- **6.4 Especificación genérica.** Reescribir la especificación sin los datos de la
  primera instalación.

## Observaciones

- La Fase 3 necesita la Fase 0 terminada (servidor, dominio y VPN).
- La Entrega 1 no necesita tablets.
- Las copias se preparan en 0.8, se activan en 2.5 y se vuelven a probar antes de 5.5.
- Las fases 0 y 3 tienen costos (VPS, dominio, tablets y chips).

## Fuera de este plan

Las expansiones futuras definidas en
[03-descripcion-general.md](../1-especificacion/03-descripcion-general.md#expansiones-futuras).
