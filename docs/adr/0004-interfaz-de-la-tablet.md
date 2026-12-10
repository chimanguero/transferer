# ADR 0004 - Interfaz de la tablet: pantallas estáticas empaquetadas con Capacitor

Estado: aceptado
Fecha: 2026-12-08

## Contexto

La aplicación del chofer funciona completa sin conexión (R1) y guarda todo en la tablet
al momento de registrarlo (R3). Corre en tablets Android de la empresa, sin tienda de
aplicaciones (R2). Los datos de la tablet cambian sin conexión: hechos que registra el
chofer, cobros (con la expansión de finanzas), llegadas automáticas y cierres de
turno.

R19 pide interfaz generada en el servidor. Eso vale para la oficina, pero la tablet
necesita pantallas que lean datos locales.

## Opciones consideradas

- **HTML del servidor, guardado en caché con un service worker.** Un solo estilo de
  interfaz para todo el sistema. Descartada: es frágil con datos que cambian sin
  conexión.
- **Pantallas del chofer en HTML estático con Alpine, que leen los datos de la tablet,
  empaquetadas con Capacitor.** Leen siempre de la tablet, como pide R1. Obliga a tener
  una interfaz distinta de la del servidor.

## Decisión

Un solo proyecto Django. Las pantallas del chofer son HTML estático con Alpine, leen los
datos guardados en la tablet (ADR 0005) y se empaquetan con Capacitor. Todo lo demás lo
genera el servidor: despacho, administración y el resto de la webapp.

Reglas operativas:

- **Las pantallas del chofer viven en el mismo repositorio** y se publican junto con el
  proyecto.
- **La tablet no genera HTML con plantillas del servidor.** Pide y envía datos por la
  sincronización (ADR 0007).
- **Un toque por hecho y botones grandes** (R22). Esas reglas valen para estas pantallas.

## Consecuencias

- **R19.** Tiene que nombrar esta excepción a la interfaz generada en el servidor.
- **Plan general.** Tiene que nombrar la excepción en el paso 1.4 ("una sola webapp y su
  empaquetado con Capacitor"), en el 2.3 ("webapp instalable") y en el 3.2 y el 3.4
  (prototipo y distribución).
- **Distribución.** La construcción de la APK se arma en la integración continua (plan,
  paso 3.4). La actualización se rige por el ADR 0008.
- **Datos locales.** El esquema de la tablet y el del servidor se mantienen a la par
  (ADR 0005 y 0007).

## Se reabre si

- La prueba de campo (paso 3.3) muestra que el empaquetado con Capacitor no se sostiene
  en las tablets.
