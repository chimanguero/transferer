# ADR 0019 - Canal de los avisos al administrador: correo y control de latidos

Estado: Reemplazado en parte por ADR 0024
Fecha: 2026-12-08

El ADR 0024 reemplaza el correo con msmtp. El control externo de latidos queda como único
canal de los avisos.

## Contexto

Cuando una tarea automática falla, el sistema avisa al administrador (RF10.7, CU-10.05).
R19 pide que no tenga tareas rutinarias, así que usa el sistema solo cuando pasa algo.
Hace falta un canal que le llegue sin que abra nada. Los secretos del canal viven donde
fija R23.

Un servidor caído no puede avisar de nada. Eso lo cubre un control desde afuera.

## Opciones consideradas

- **Correo saliente con msmtp, autenticado por el puerto 587.** Usa una cuenta de correo
  de la empresa. Es una pieza chica y no pide al administrador instalar ni abrir nada.
- **Web Push al administrador.** Descartada. El administrador no usa el sistema salvo
  cuando pasa algo. Recibir el aviso por correo no le pide instalar ni abrir nada.
- **Postfix propio, con dominio, SPF, DKIM y DMARC.** Descartada. Es más trabajo de
  mantener (R19) y aun así el correo puede caer en spam. Muchos proveedores bloquean el
  puerto 25.
- **Control externo de latidos con healthchecks.io.** Es código libre y se puede alojar
  en otro lado. Se suma al correo, no lo reemplaza: cubre el servidor caído.

## Decisión

Los avisos al administrador salen por correo, con un cliente msmtp en el servidor. El
cliente se autentica por el puerto 587 con una cuenta de correo de la empresa. La
contraseña es una contraseña de aplicación.

Además, un control externo de latidos recibe una señal del servidor cada pocos minutos. Si
la señal falta, el servicio avisa por correo al administrador. La señal la envía una
tarea del propio cron (ADR 0015). Si el contenedor de cron se detiene, la señal falta y
llega el aviso, igual que con el servidor caído.

Reglas operativas:

- **Secretos.** La contraseña de aplicación vive en el `.env` del servidor y en el gestor
  de contraseñas del administrador (R23). Nunca va en el repositorio (R24).
- **Contenido.** El aviso lleva la tarea, la hora de la falla y el error, sin secretos,
  montos ni datos de pasajeros y contactos (CU-10.01).
- **Quién avisa.** El servidor avisa las fallas de sus tareas y la vuelta del despliegue
  a la imagen anterior (ADR 0017). El control externo avisa cuando el servidor o el cron
  dejan de dar señales.
- **Sin efecto sobre la operación.** Un aviso no cambia reservas, asignaciones ni
  servicios (R6, R8).

## Consecuencias

- **Pendiente.** Configurar msmtp y la cuenta de correo en el servidor, y dar de alta el
  control de latidos. Cuando se haga, queda en la bitácora del repositorio de la
  instalación, sin secretos.
- **Tareas programadas.** El ADR 0015 manda el aviso de una tarea que falla o no corre a
  su hora por este canal. Una tarea que no corre porque el servidor está caído la avisa
  el control externo.
- **Documentos.** CU-10.01 y CU-10.05 citan este ADR como el canal de los avisos al
  administrador.
- **Dependencia externa.** Si el proveedor de correo o el control de latidos dejan de
  funcionar, el administrador no recibe los avisos.

## Se reabre si

- El proveedor de correo deja de aceptar la autenticación por el puerto 587 o cambia sus
  condiciones.
- Los avisos del administrador caen en spam o no llegan de forma confiable.
- El control de latidos deja de ser libre o se vuelve de pago.
