# ADR 0002 - Stack tecnológico

Estado: aceptado
Fecha: 2026-12-08

## Contexto

El sistema lo desarrolla, despliega y mantiene una sola persona (R19). R19 pide pocas
tecnologías, interfaz generada en el servidor, un solo servidor y nada que requiera un
equipo de operaciones. R20 fija la infraestructura: un servidor virtual propio con Docker
Compose, PostgreSQL con PostGIS, la aplicación Django y Caddy con HTTPS automático.

La escala es chica (R21): 6 vehículos, 6 choferes, una manager y hasta 60 reservas por
día, con margen para el doble.

## Opciones consideradas

R19 y R20 ya fijan el stack: pocas tecnologías, interfaz generada en el servidor, un
solo servidor, Docker Compose, PostgreSQL con PostGIS, Django y Caddy. Este ADR lo
completa con la interfaz, el servidor de aplicación y el despliegue (plan, pasos 2.1, 2.3
y 2.5).

## Decisión

El stack es el siguiente.

- **Aplicación.** Django, con configuración `base`, `dev` y `prod` y la zona horaria
  de la instalación por configuración (R5, ADR 0020).
- **Base de datos.** PostgreSQL con PostGIS (ADR 0009).
- **Interfaz.** Plantillas de Django con HTMX y Alpine. Tailwind sin Node. HTMX, Alpine y
  MapLibre se incluyen en el repositorio.
- **Servidor de aplicación.** Gunicorn.
- **Entrada.** Caddy, con HTTPS automático y certificado por desafío DNS.
- **Despliegue.** Docker Compose en un solo servidor, con GDAL en la imagen de la
  aplicación.

La interfaz de la tablet tiene una excepción a la interfaz generada en el servidor
(ADR 0004).

## Consecuencias

- **Documentos.** R19 y R20 ya remiten a `docs/adr/`. R19 tiene que nombrar la excepción
  de la tablet (ADR 0004).
- **Plan.** Los pasos 2.1, 2.3 y 2.5 del plan general aplican este stack.
- **Mantenimiento.** Las versiones se actualizan según el ADR 0017.

## Se reabre si

- La escala de R21 se supera por mucho y un solo servidor no alcanza.
- El proyecto pasa a más de una persona que lo mantenga y el stack deja de ser el mínimo.
