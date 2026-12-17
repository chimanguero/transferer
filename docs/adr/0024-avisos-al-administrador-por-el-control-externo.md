# ADR 0024 - Avisos al administrador por el control externo de latidos

Estado: aceptado
Fecha: 2026-12-18
Reemplaza: ADR 0019, en el canal de los avisos

## Contexto

Cuando una tarea automática falla, el sistema avisa al administrador (RF10.7, CU-10.05).
R19 pide que no tenga tareas rutinarias. El ADR 0019 eligió el correo saliente con msmtp
y una cuenta de correo de la empresa, más un control externo de latidos en
healthchecks.io para el servidor caído.

Al preparar el servidor, configurar el correo saliente resultó trabajoso. La cuenta de
Google de la instalación no ofrece contraseñas de aplicación sin cambiar su
configuración. Además, los avisos quedarían dependiendo de Google. Para una empresa de
seis personas (R21), el canal tiene que ser sencillo, sin instalar aplicaciones ni
configurar cuentas de correo en el servidor.

## Opciones consideradas

- **El control externo de latidos como único canal.** Ya estaba elegido en el ADR 0019.
  Avisa por correo con su propio sistema. No pide cuentas ni secretos de correo en el
  servidor. Cada señal puede llevar un texto corto, que el control incluye en el correo
  del aviso.
- **Correo por Gmail con contraseña de aplicación.** Descartada. Pide cambiar la
  configuración de la cuenta y deja los avisos dependiendo de Google.
- **Otro proveedor de correo pago, como Posteo o mailbox.org.** Descartada. Es una
  cuenta más que mantener.
- **Correo directo desde el servidor.** Descartada, como en el ADR 0019. Pide SPF, DKIM y
  DMARC, muchos proveedores bloquean el puerto 25 y el correo puede caer en spam.
- **Notificaciones con ntfy.** Descartada. Es una aplicación más para instalar.

## Decisión

El control externo de latidos (healthchecks.io) es el único canal de los avisos al
administrador. Avisa por correo, con su propio sistema, a la casilla del administrador.

Reglas operativas:

- **Señal de vida del cron.** El contenedor de cron manda su señal cada pocos minutos
  (ADR 0023). Si la señal falta, el control avisa. Cubre el servidor y el cron caídos,
  como en el ADR 0019.
- **Copia nocturna.** Al terminar, la unidad de systemd de la copia le manda al control
  su código de salida y las últimas líneas de su registro. Si la copia falla, el control
  avisa con ese texto. Si no corre en su horario más un margen, avisa también.
- **Configuración de la instalación.** Los controles, su horario y su margen se
  configuran en el servidor de la instalación. No hay cambio de código.
- **Sin correo en el servidor.** No se configura msmtp ni ninguna cuenta de correo.
- **Correo saliente en el producto.** El código del correo saliente (`MsmtpBackend`,
  `AVISOS_ADMINISTRADOR`) queda. Sin destinatarios, el aviso queda registrado en la
  aplicación y no se manda. Otra instalación puede configurarlo.
- **Vigilancia de la copia en Django.** `vigilar_la_copia` (ADR 0023) sigue y registra el
  aviso en la aplicación. El aviso que le llega al administrador es el del control
  externo.
- **Contenido.** El control externo recibe el código de salida y el texto de la señal.
  Los avisos no llevan secretos ni datos de pasajeros y contactos (CU-10.01).
- **Sin efecto sobre la operación.** Un aviso no cambia reservas, asignaciones ni
  servicios (R6, R8).

## Consecuencias

- **Servidor.** Dar de alta los dos controles y hacer que la unidad de la copia mande su
  código de salida. Cada cambio va a la bitácora de la instalación, sin secretos.
- **Dependencia externa.** Los avisos dependen de un solo servicio externo.
  healthchecks.io es código libre y se puede alojar en otro lado.
- **Otras tareas del cron.** Mientras el código está congelado, sus fallas quedan
  registradas en la aplicación y no le llegan al administrador. Al descongelarlo, la
  señal de vida pasa a informar la falla cuando hay un aviso pendiente, con su texto. Un
  solo control cubre así todas las tareas del cron.
- **Vuelta atrás del despliegue (ADR 0017).** Mientras el despliegue es manual, el
  administrador la ve en el momento. Con el despliegue automático, avisa por la señal de
  vida, como las otras tareas.
- **ADR 0019.** Queda reemplazado en el canal de los avisos. Su control externo de latidos
  sigue, ahora como único canal.
- **Documentos.** CU-10.01 y CU-10.05 citan este ADR como canal de los avisos al
  administrador. Los ADR 0015, 0017 y 0023 siguen citando el 0019, que remite a este.

## Se reabre si

- healthchecks.io deja de ser gratuito o confiable.
- Aparecen avisos que no entran en el texto corto de una señal.
