# ADR 0008 - Actualización de la app de la tablet sin tienda

Estado: aceptado
Fecha: 2026-12-08

## Contexto

La instalación en las tablets no pasa por tiendas: la hace el administrador (R2). Lo
chico y crítico se actualiza por datos y lo grande, con Wi-Fi (R2). La aplicación se
actualiza sola por datos, sin intervención del chofer y sin perder lo que falta enviar
(RNF14, R3).

Las pantallas del chofer están empaquetadas con Capacitor (ADR 0004). Una parte es web y
otra, nativa.

## Opciones consideradas

R2 ya fija que la instalación no pasa por tiendas. La decisión divide la actualización
según qué parte cambia. Para la parte nativa, la herramienta es Obtainium, que lee las
versiones publicadas en GitHub.

## Decisión

- **Parte web.** Baja del servidor por datos, sin intervención del chofer.
- **Parte nativa (APK).** Cada tablet tiene Obtainium, que lee las versiones publicadas
  en GitHub. Cuando cambia la parte nativa, el administrador confirma la instalación con
  un toque.
- **Lo que falta enviar** no se pierde en ninguna actualización (RNF14). Los datos
  pendientes están en la base de la tablet (ADR 0005).

## Consecuencias

- **Plan.** El paso 3.4 prepara la APK en la integración continua, la clave de firma
  resguardada y las actualizaciones. Las versiones se publican en GitHub, donde las lee
  Obtainium.
- **Administrador.** Confirmar la instalación de una APK nueva es una tarea suya, pero
  solo cuando cambia la parte nativa. No es una tarea rutinaria (RNF17).
- **Mapa y Android.** Las actualizaciones de Android y el mapa de la zona bajan por
  Wi-Fi (R2, ADR 0012).

## Se reabre si

- El cambio de la parte nativa es tan frecuente que la instalación manual pasa a ser una
  tarea rutinaria.
