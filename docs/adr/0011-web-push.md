# ADR 0011 - Web Push para las notificaciones a la manager

Estado: aceptado
Fecha: 2026-12-08

## Contexto

Los avisos para la manager se muestran en el despacho y también como notificación en su
celular, para que se entere fuera de la computadora (RF10.1, RF10.2, CU-10.01). La
notificación no lleva montos, datos de pasajeros, contactos ni posición.

La webapp de manager y dueño es una webapp instalable que funciona en Chrome, Edge,
Firefox y Safari (macOS, y iOS 16.4 o posterior). Los equipos pueden cambiar y otras
empresas pueden usar Apple (RNF15).

## Opciones consideradas

Web Push es el estándar de las notificaciones de una webapp instalable. Funciona en los
navegadores de la plataforma (RNF15) y no pide aplicaciones extra ni tiene costo.

## Decisión

Las notificaciones son Web Push, desde la webapp.

Reglas operativas:

- **Activación.** Cada usuario las activa desde la webapp en cada celular donde quiere
  recibirlas, y las desactiva igual.
- **Atadas a la sesión.** Cerrar esa sesión o desactivar al usuario las corta
  (CU-10.02).
- **iPhone.** Las notificaciones llegan solo con la webapp instalada en la pantalla de
  inicio. Se explica en la capacitación (plan, paso 5.3).
- **Contenido.** Dice qué pasó, con el vehículo, el chofer, el servicio, la parada y la
  hora que correspondan, sin los datos que excluye RF10.2.
- **Sin efecto sobre la operación.** Un aviso no cambia reservas, asignaciones ni
  servicios (R6, R8).
- **Si no llega.** El aviso queda igual en el despacho.
- **Al tocarla.** Abre el aviso en la webapp.

## Consecuencias

- **Service worker.** La webapp lo registra para recibir las notificaciones (plan,
  paso 2.3).
- **Suscripciones.** Se guardan por sesión (modelo de datos, entidad Sesión).
- **Quién recibe.** CU-10.01 fija que reciben la notificación los usuarios con rol
  Manager. Dirección ve los avisos en el despacho y no recibe notificaciones. Si se
  decide que el dueño también las reciba, cambia CU-10.01 y este ADR sigue valiendo.
- **Capacitación.** El paso 5.3 explica la instalación en la pantalla de inicio de los
  iPhone.

## Se reabre si

- Las notificaciones de Web Push no llegan de forma confiable en los celulares de la
  manager.
