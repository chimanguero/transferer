# Decisiones técnicas (ADR)

Cada decisión técnica del proyecto queda registrada en un ADR. Los archivos se numeran con
cuatro dígitos, en orden, desde 0001. Un ADR no se borra. Si una decisión nueva lo
contradice, se escribe otro que lo reemplaza y el viejo pasa a estado "Reemplazado por ADR
NNNN".

| Número | Título | Estado | Fecha |
|---|---|---|---|
| [0001](0001-cliente-oauth-propio-para-copias.md) | Cliente OAuth propio de Google para las copias en Drive | aceptado | 2026-11-30 |
| [0002](0002-stack-tecnologico.md) | Stack tecnológico | aceptado | 2026-12-08 |
| [0003](0003-modulos-en-el-codigo.md) | Módulos en el código: una app de Django por módulo | aceptado | 2026-12-08 |
| [0004](0004-interfaz-de-la-tablet.md) | Interfaz de la tablet: pantallas estáticas empaquetadas con Capacitor | aceptado | 2026-12-08 |
| [0005](0005-datos-en-la-tablet.md) | Datos en la tablet: SQLite con un plugin de Capacitor | aceptado | 2026-12-08 |
| [0006](0006-posicion-en-segundo-plano.md) | Posición en segundo plano: plugin libre con servicio en primer plano | aceptado | 2026-12-08 |
| [0007](0007-sincronizacion-sin-conexion.md) | Sincronización sin conexión por HTTP, idempotente | aceptado | 2026-12-08 |
| [0008](0008-actualizacion-de-la-app-de-la-tablet.md) | Actualización de la app de la tablet sin tienda | aceptado | 2026-12-08 |
| [0009](0009-postgis.md) | PostGIS para posiciones, paradas y distancias | aceptado | 2026-12-08 |
| [0010](0010-acceso-en-dos-niveles.md) | Acceso en dos niveles con WireGuard nativo | aceptado | 2026-12-08 |
| [0011](0011-web-push.md) | Web Push para las notificaciones a la manager | aceptado | 2026-12-08 |
| [0012](0012-mapas-sin-conexion.md) | Mapas sin conexión: MapLibre y teselas vectoriales propias | aceptado | 2026-12-08 |
| [0013](0013-retencion-de-recorridos-y-copias.md) | Retención de recorridos y de copias | aceptado | 2026-12-08 |
| [0014](0014-solo-agregado-en-la-base.md) | Solo agregado en la base de datos | aceptado | 2026-12-08 |
| [0015](0015-tareas-programadas.md) | Tareas programadas con cron y comandos de Django | Reemplazado por ADR 0023 | 2026-12-08 |
| [0016](0016-actualizacion-del-despacho.md) | Actualización del despacho y del mapa de la manager | aceptado | 2026-12-08 |
| [0017](0017-actualizaciones-automaticas.md) | Actualizaciones automáticas: sistema operativo, imágenes y dependencias | Reemplazado en parte por ADR 0025 | 2026-12-08 |
| [0018](0018-cotizaciones-del-bcra.md) | Cotizaciones del BCRA: API de Estadísticas Cambiarias | aceptado, para la expansión de finanzas | 2026-12-08 |
| [0019](0019-canal-de-los-avisos-al-administrador.md) | Canal de los avisos al administrador: correo y control de latidos | Reemplazado en parte por ADR 0024 | 2026-12-08 |
| [0020](0020-repositorio-de-cada-instalacion.md) | Repositorio privado de cada instalación | aceptado | 2026-12-10 |
| [0021](0021-ingreso-con-django-allauth.md) | Ingreso, segundo paso y sesiones con django-allauth | Reemplazado en parte por ADR 0026 | 2026-12-11 |
| [0022](0022-exportacion-pdf-y-excel.md) | Exportación a PDF con WeasyPrint y a Excel con openpyxl | aceptado | 2026-12-16 |
| [0023](0023-tareas-programadas-y-copia-nocturna.md) | Tareas programadas y copia nocturna | aceptado | 2026-12-16 |
| [0024](0024-avisos-al-administrador-por-el-control-externo.md) | Avisos al administrador por el control externo de latidos | aceptado | 2026-12-17 |
| [0025](0025-despliegue-manual.md) | Despliegue manual de las actualizaciones | aceptado | 2026-12-17 |
| [0026](0026-ingreso-sin-segundo-paso.md) | Ingreso con usuario y contraseña, sin segundo paso | aceptado | 2026-12-18 |
