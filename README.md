# Transferer

Sistema de gestión operativa para empresas chicas de traslados de pasajeros: despacho para
la oficina, aplicación para el chofer que funciona sin conexión y
seguimiento GPS de la flota en tiempo real.

Nació para una empresa de traslados turísticos de Ushuaia (Tierra del Fuego, Argentina)
que opera hacia Tolhuin, Río Grande y Punta Arenas (Chile), donde gran parte de las rutas
no tiene señal de celular.

> **Estado:** en análisis. La especificación y los requisitos están escritos. Los casos de
> uso de los 10 módulos y los diagramas de estados están en borrador. El resto del diseño
> y el código vienen después. El avance se registra en [`docs/`](docs/).

## Qué resuelve

- **Planificar:** calendario de reservas y servicios con la disponibilidad real de
  vehículos y choferes.
- **Comunicar:** cada publicación del día genera una versión numerada de la hoja de ruta
  que llega a la tablet de cada vehículo.
- **Registrar lo que pasa en la calle:** el chofer marca los hechos del viaje con un
  toque, aunque no haya señal; se sincroniza solo cuando vuelve la conexión.
- **Seguir a la flota:** mapa en vivo, recorridos, kilómetros y avisos a la manager.
- **Ordenar la plata:** cobros en ARS, CLP y USD, lo pendiente de cada reserva y
  estadísticas.

El detalle de cada función está en la
[introducción de la especificación](docs/1-especificacion/01-introduccion.md).

## Stack

Django + PostgreSQL/PostGIS, interfaz generada en el servidor con HTMX y Alpine.js, una
sola aplicación web que en las tablets se empaqueta con Capacitor. Un VPS con Docker
Compose, Caddy y una red privada WireGuard. Todo software libre.

## Documentación

| Carpeta | Contenido |
|---|---|
| [`docs/1-especificacion/`](docs/1-especificacion/) | Problema, alcance, usuarios, glosario y restricciones |
| [`docs/2-analisis/`](docs/2-analisis/) | Requisitos y casos de uso |
| [`docs/3-diseno/`](docs/3-diseno/) | Modelo de datos, estados y arquitectura |
| [`docs/4-planificacion/`](docs/4-planificacion/) | Plan de trabajo y entregas |
| [`docs/adr/`](docs/adr/) | Decisiones de arquitectura |
| [`docs/metodologia.md`](docs/metodologia.md) | Cómo se trabaja: entregas, verificación y definición de terminado |
| [`docs/primera-instalacion.md`](docs/primera-instalacion.md) | Valores configurables de la primera instalación |
| [`docs/privacidad-copias.md`](docs/privacidad-copias.md) | Política de privacidad de la app de Google que guarda las copias |
| [`infra/`](infra/) | Configuración y bitácora del servidor, sin secretos |

## English summary

Transferer is an operations system for small passenger-transfer companies: a dispatch
calendar for the office, an offline-first driver app on a tablet in each vehicle, and
live GPS fleet tracking. Built with Django, PostGIS, HTMX and Capacitor, self-hosted on a
single VPS behind WireGuard. Documentation is in Spanish, the language of the domain.

## Licencia

[GNU AGPL-3.0](LICENSE). Los datos de las empresas que usan el sistema nunca forman parte
de este repositorio. Las demostraciones usan datos inventados.
