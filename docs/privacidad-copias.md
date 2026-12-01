# Política de privacidad de "Transferer copias"

"Transferer copias" es la aplicación de Google que usa el servidor de Transferer para
guardar sus copias de seguridad en el Google Drive de la empresa que lo usa. No la usa
ningún otro sistema.

## Qué datos ve

Solo los archivos y carpetas que crea ella misma. Usa el permiso `drive.file` de Google
Drive, que no da acceso al resto del Drive. De la cuenta solo ve el espacio disponible.

## Qué guarda

Copias de seguridad del sistema, hechas con restic. Se cifran en el servidor antes de
subirse, así que en el Drive no hay nada legible sin la contraseña de las copias.

## Con quién se comparte

Con nadie. Los archivos quedan en el Drive de la empresa y solo los lee el servidor de
Transferer, o el que lo reemplace, para restaurar una copia. No se usan para publicidad, ni para entrenar modelos, ni para
ningún fin distinto de la copia de seguridad.

El uso de la información recibida de las APIs de Google se ajusta a la
[Política de datos del usuario de los servicios de API de Google](https://developers.google.com/terms/api-services-user-data-policy),
incluidos los requisitos de uso limitado.

## Cómo quitar el acceso

Desde la cuenta de Google de la empresa, en Seguridad, Conexiones con terceros. Al quitar
el acceso, el servidor deja de poder hacer copias. Las que ya están en el Drive quedan
ahí hasta que alguien las borre.

## Contacto

Por un [issue en el repositorio](https://github.com/chimanguero/transferer/issues).
