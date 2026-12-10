# ADR 0001 - Cliente OAuth propio de Google para las copias en Drive

Estado: aceptado
Fecha: 2026-11-30

## Contexto

Las copias de seguridad del servidor usan restic sobre rclone. El remoto de rclone se
llama `<remoto>` y guarda el repositorio en la carpeta `transferer-copias` del
Google Drive de la empresa. R20 pide una copia diaria fuera del servidor, con prueba de
restauración.

En el paso 0.8 rclone quedó configurado con el identificador de Google compartido que trae
rclone, sin un client_id propio. rclone lo retira durante 2026 porque Google va a cobrar
las consultas hechas con él. Desde la versión 1.75.0, rclone pide a quienes usan Drive que
creen su propio cliente. Todavía no hay una fecha confirmada de corte. El servidor usa la
1.60.1 de Debian. El cambio no depende de la versión.

Pesan dos restricciones más:

- **R20.** La copia tiene que poder restaurarse. Eso incluye restaurarla en otro servidor
  si el actual desaparece.
- **R24.** El repo es público. Ningún secreto va en sus archivos.

Con el permiso `drive.file`, cada cliente OAuth ve solo los archivos que creó él. Cambiar
de cliente deja invisible el repositorio anterior. En este momento el repositorio tenía
solo el ensayo de restauración, sin datos reales.

## Opciones consideradas

- **Seguir con el cliente compartido de rclone.** No pide ningún cambio. En contra, deja
  de funcionar en algún momento de 2026 y las copias se cortarían sin aviso.
- **Cliente propio con el permiso `drive` completo.** Permite seguir viendo el repositorio
  creado con el cliente compartido, sin rehacerlo. En contra, el token que vive en el
  servidor tendría acceso a todo el Drive de la empresa.
- **Cliente propio con el permiso `drive.file`.** El token solo alcanza lo que crea el
  propio cliente. Es un permiso no sensible, así que la app se publica sin verificación de
  Google. En contra, obliga a rehacer el repositorio.
- **Cuenta de servicio.** Evita el consentimiento de una persona. En contra, una cuenta de
  servicio no tiene cuota propia en un Drive personal y necesitaría una unidad compartida
  de Google Workspace.
- **App en modo "Testing".** Evita publicar la app. En contra, en ese modo el token vence
  a los 7 días y la copia nocturna dejaría de andar.
- **Copiar el repositorio viejo al cliente nuevo con dos remotos.** Es posible mientras el
  cliente compartido siga funcionando y conserva el ensayo existente. Se prefirió empezar
  limpio, porque el repositorio no tenía nada que valiera la pena conservar.

## Decisión

Las copias usan un cliente OAuth propio de Google, creado en un proyecto de Google Cloud
de la cuenta de la empresa, con un solo permiso, `drive.file`. La app es externa y está
publicada en producción, sin verificación, porque `drive.file` es un permiso no sensible.

Reglas operativas:

- **Repositorio nuevo.** El repositorio se rehízo desde cero con el cliente nuevo
  (repositorio `ac2b4737`), con un ensayo de restauración correcto. Al cliente compartido
  de rclone se le quitó el acceso a la cuenta.
- **Secretos fuera del repo.** El client_id y el secreto del cliente viven en KeePassXC,
  entrada "Copias restic", y en el sobre cerrado del comitente. En el repo no figuran ni
  el client_id ni el secreto.
- **Carpeta exclusiva.** En `transferer-copias` no va nada más que el repositorio de
  restic. Un archivo agregado a mano desde la interfaz de Drive impidió borrar la carpeta
  con rclone (error `appNotAuthorizedToChild`), porque el cliente no puede tocar lo que no
  creó.
- **Política de privacidad.** La pantalla de consentimiento de Google pide una. Está en
  `docs/privacidad-copias.md`.

## Consecuencias

- **Vigencia del token.** El token no vence por tiempo. Google lo invalida si se revoca,
  si pasan 6 meses sin uso o si se borra el cliente. La copia nocturna del paso 2.5 lo
  mantiene en uso. Hasta entonces, un uso cada menos de 6 meses alcanza.
- **Restauración en otro servidor.** Hacen falta el client_id y el secreto (KeePassXC o el
  sobre cerrado) y volver a autorizar con la cuenta de la empresa. Sin ese mismo cliente
  el repositorio queda invisible, así que el cliente de Google Cloud no se borra.
- **Documentos.** La política de privacidad queda en `docs/privacidad-copias.md` y en la
  Fase 2 puede pasar a la webapp. El detalle operativo está en la bitácora del repositorio
  de la instalación (ADR 0020), entrada "2026-11-30 - Fase 0, paso 0.8: cliente propio de
  Google".
- **Sobre cerrado.** Se reimprimió con el client_id y el secreto. La copia nocturna se
  activa en el paso 2.5.

## Se reabre si

- Google cambia la clasificación de `drive.file`, exige verificación para este uso o
  empieza a vencer los tokens de apps publicadas.
- La empresa pasa a Google Workspace, lo que habilita la cuenta de servicio con una unidad
  compartida.
- Las copias se mudan fuera de Google Drive.
