# ADR 0021 - Ingreso, segundo paso y sesiones con django-allauth

Estado: Reemplazado en parte por ADR 0026
Fecha: 2026-12-11

El ADR 0026 saca el segundo paso: el ingreso es con usuario y contraseña. El resto de este
ADR sigue.

## Contexto

La manager y Dirección entran a la aplicación web por internet, con dos pasos (R23, R25).
El administrador entra solo por la red privada (R26). Los casos de uso del módulo 1 fijan
qué tiene que hacer el ingreso:

- **Primer paso.** Usuario y contraseña, sin indicar cuál de los dos falló (CU-01.01).
- **Segundo paso.** Una llave de acceso, con la huella o el PIN del equipo, más códigos de
  recuperación de un solo uso que se pueden regenerar. Siempre queda al menos una llave
  (CU-01.02).
- **Sesiones.** Cada usuario ve y cierra las propias (CU-01.05).
- **Segundo paso perdido.** Lo restablece el administrador (CU-01.08).
- **Intentos fallidos.** Bloqueo temporal, nunca permanente (RNF9).

Es la parte del sistema más expuesta a internet, y la mantiene una sola persona (R19).

## Opciones consideradas

- **django-allauth.** Tiene módulos para las cuentas (account), el segundo paso (mfa, con
  WebAuthn y códigos de recuperación), las sesiones (usersessions) y los límites de
  intentos. Es muy usado y mantenido, y reduce el código de seguridad propio.
- **Código propio sobre la librería webauthn (py_webauthn 3.0.1).** Da más control. Cada
  pieza hay que programarla y probarla: desafíos, contadores, códigos, sesiones y
  bloqueos. Un error ahí es un agujero.
- **django-otp con TOTP.** Descartada. CU-01.02 pide una llave de acceso, y TOTP usa
  códigos de una aplicación.

## Decisión

El ingreso a la aplicación web, el segundo paso y las sesiones se hacen con
django-allauth, en la versión 65.23.1, fijada en las dependencias. No se escribe código
propio sobre la librería webauthn.

Reglas operativas:

- **Desactivado lo que no se usa.** El registro libre, el correo como medio de ingreso o
  de recuperación, las cuentas de redes sociales y TOTP. Los usuarios los da de alta el
  administrador (CU-01.06) y los choferes no tienen acceso a la web.
- **Pantallas propias.** Reemplazan las plantillas de allauth y siguen el mundo visual de
  `DESIGN.md`.
- **Roles fijos.** Los permisos salen del campo rol del usuario, con un backend de
  autenticación propio. No se usan grupos editables, porque los roles y sus permisos son
  fijos (CU-01.06).
- **Administrador.** Ingresa solo desde la red privada. Lo controla la aplicación, además
  de Caddy (R25, R26).
- **Intentos fallidos.** allauth limita los intentos por usuario y por dirección, con la
  dirección real que pasa Caddy (RNF9).
- **Llaves de acceso.** Exigen HTTPS y un nombre de dominio. En desarrollo se usa
  `localhost`.

## Consecuencias

- **Dependencias.** Suma django-allauth, que Dependabot actualiza (ADR 0017).
- **Versiones menores.** El administrador lee las notas de cada versión de allauth antes
  de aceptarla. allauth se suma a la excepción de la integración automática, como Django.
- **Plan.** El trabajo se divide en dos tajadas: la 2a (usuarios, roles y contraseñas) y
  la 2b (segundo paso, sesiones y bloqueo).

## Se reabre si

- allauth deja de mantenerse.
- Su soporte de llaves de acceso no cubre un navegador de RNF15.
