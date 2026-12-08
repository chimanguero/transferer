# Módulo 1. Cuentas, roles y dispositivos

Casos de uso del ingreso a la aplicación web, las contraseñas, el segundo paso y las
sesiones, los usuarios y los choferes, las tablets y su vehículo, el PIN y los turnos del
chofer, y el aviso de fin de jornada. Las convenciones están en `README.md`, incluidas las
extensiones `*A` y `*B`.

CU-01.01 a CU-01.05, CU-01.07, CU-01.10 y CU-01.13 corren en la aplicación web. CU-01.06,
CU-01.08 y CU-01.09 corren en el panel de administración. CU-01.11, CU-01.12 y CU-01.14 a
CU-01.16 corren en la tablet. CU-01.17 corre en el servidor. Donde figura la manager,
también actúa el administrador.

La manager y Dirección entran a la aplicación web por internet, con dos pasos (R23, R25).
El administrador entra con dos pasos solo por la red privada, a la aplicación web y al
panel de administración (R25, R26). Los choferes no tienen contraseña ni acceso a la web.
Usan la tablet con su PIN.

Cada usuario tiene un solo rol, que define qué ve y qué hace (RF1.8). Los permisos de cada
rol son los de `docs/1-especificacion/03-descripcion-general.md`. Ningún caso de este
módulo cambia reservas, asignaciones ni el estado de un servicio (R6).

Las contraseñas, los PIN, los códigos de recuperación y las credenciales de las tablets se
guardan solo como resumen (hash) o cifrados. Ninguno se vuelve a mostrar después de
crearse. El registro de cambios los muestra sin sus valores (R23, CU-10.03).

## CU-01.01. Ingresar a la aplicación web

| Campo | Contenido |
|---|---|
| Código | CU-01.01 |
| Nombre | Ingresar a la aplicación web |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF1.1 |
| Restricciones | R5, R23, R25, R26 |

**Objetivo.** Entrar a la aplicación web con usuario y contraseña, y confirmar la
identidad con un segundo paso.

**Reglas.**

- **Acceso.** La manager y Dirección, por internet, desde cualquier equipo, con el
  dominio propio y HTTPS (R25).
- **Administrador.** Ingresa igual, con dos pasos, solo desde la red privada. Desde
  internet, el sistema rechaza su ingreso (R25, R26).
- **Choferes.** No tienen contraseña ni acceso a la web.
- **Primer paso.** Usuario y contraseña. Si alguno no es correcto, el sistema no indica
  cuál.
- **Segundo paso.** Obligatorio para todos los roles de la web. Una llave de acceso, con
  la huella o el PIN del equipo, o un código de recuperación (R23). Un código de
  recuperación sirve una sola vez.
- **Sin segundo paso registrado.** En el primer ingreso, o después de que el
  administrador lo restablece (CU-01.08), el sistema pide registrarlo antes de entrar
  (CU-01.02).
- **Contraseña provisional.** Después del alta (CU-01.06, CU-01.07) o de un
  restablecimiento (CU-01.04), el sistema pide cambiarla antes de entrar (CU-01.03).
- **Intentos fallidos.** Después de varios intentos fallidos, el ingreso de ese usuario
  se bloquea unos minutos. Las direcciones atacantes también se bloquean por un tiempo.
  Ningún bloqueo es permanente (RNF9).
- **Usuario desactivado.** No ingresa (CU-01.06).
- **Sesión.** Queda abierta en ese equipo hasta que el usuario la cierra, se cierra con
  CU-01.04, CU-01.05, CU-01.06 o CU-01.08, o vence. El plazo de vencimiento es largo y
  lo fija el diseño.
- **Qué ve.** Lo que permite su rol (RF1.8). Las horas, en la hora de la operación (R5).
- **Desde una notificación.** Sin una sesión abierta, tocar una notificación pide este
  ingreso (CU-10.02).

## CU-01.02. Registrar el segundo paso

| Campo | Contenido |
|---|---|
| Código | CU-01.02 |
| Nombre | Registrar el segundo paso |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF1.2 |
| Restricciones | R23, R25 |

**Objetivo.** Registrar una llave de acceso como segundo paso y obtener los códigos de
recuperación.

**Reglas.**

- **Llave de acceso.** Se registra en el celular o la computadora del usuario, con la
  huella o el PIN del equipo (R23).
- **Códigos de recuperación.** Al registrar la primera llave, el sistema muestra un
  juego de códigos una sola vez. El usuario los guarda fuera del sistema. Cada código
  sirve una sola vez.
- **Códigos nuevos.** El usuario pide un juego nuevo cuando quiere. Los anteriores dejan
  de valer.
- **Otras llaves.** El usuario registra otra llave en otro equipo y quita una que ya no
  usa. Siempre le queda al menos una.
- **Confirmación.** Con una sesión abierta, registrar o quitar una llave y pedir códigos
  nuevos piden antes el segundo paso.
- **Segundo paso perdido.** Sin ninguna llave ni código, el administrador lo restablece
  (CU-01.08).
- **Administrador.** Registra el suyo igual, solo desde la red privada (R25).
- **Registro de cambios.** Guarda quién registró o quitó una llave y quién pidió códigos
  nuevos, y cuándo, sin sus valores (RF10.3, CU-10.03).

## CU-01.03. Cambiar la contraseña propia

| Campo | Contenido |
|---|---|
| Código | CU-01.03 |
| Nombre | Cambiar la contraseña propia |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF1.3 |
| Restricciones | R23, R25 |

**Objetivo.** Cambiar la contraseña con la que el usuario ingresa.

**Reglas.**

- **Datos.** La contraseña actual y la nueva, dos veces. La nueva cumple las reglas que
  fija el diseño (R23). Si no, el sistema indica el dato y no guarda.
- **Contraseña provisional.** Si el usuario entra con una provisional, el ingreso le pide
  este cambio antes de entrar (CU-01.01).
- **Otras sesiones.** Al cambiar la contraseña, se cierran las otras sesiones del
  usuario, con sus notificaciones (CU-01.05).
- **Contraseña olvidada.** La restablece la manager o el administrador (CU-01.04).
- **Registro de cambios.** Guarda quién cambió su contraseña y cuándo, sin el valor
  (RF10.3, CU-10.03).

## CU-01.04. Restablecer la contraseña de un usuario

| Campo | Contenido |
|---|---|
| Código | CU-01.04 |
| Nombre | Restablecer la contraseña de un usuario |
| Actor | Manager |
| Nivel | Breve |
| Requisitos | RF1.4 |
| Restricciones | R23, R25, R26 |

**Objetivo.** Darle a un usuario que olvidó su contraseña una provisional para volver a
ingresar.

**Reglas.**

- **Quién.** La manager y el administrador. Dirección no restablece contraseñas.
- **De quién.** De cualquier usuario con rol Manager o Dirección. La de un administrador
  solo la restablece el administrador (RF1.4).
- **Choferes.** No tienen contraseña. Su PIN se restablece con CU-01.13.
- **Contraseña provisional.** El sistema la genera y la muestra una sola vez a quien
  restablece. Se la pasa al usuario por fuera del sistema. El usuario la cambia en su
  próximo ingreso (CU-01.01, CU-01.03).
- **Sesiones.** Se cierran las sesiones abiertas del usuario, con sus notificaciones
  (CU-01.05).
- **Segundo paso.** No cambia. Si el usuario también lo perdió, lo restablece el
  administrador (CU-01.08).
- **Administrador sin acceso.** Restablece su propia contraseña desde el acceso al
  servidor (R26), fuera de la aplicación.
- **Registro de cambios.** Guarda quién restableció la contraseña de quién y cuándo, sin
  el valor (RF10.3, CU-10.03).

## CU-01.05. Gestionar las sesiones abiertas

| Campo | Contenido |
|---|---|
| Código | CU-01.05 |
| Nombre | Gestionar las sesiones abiertas |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF1.5 |
| Restricciones | R5, R23, R25 |

**Objetivo.** Cerrar la sesión, y ver y cerrar las otras sesiones abiertas del mismo
usuario.

**Reglas.**

- **Cerrar la sesión.** El usuario cierra la sesión del equipo que usa.
- **Otras sesiones.** El sistema muestra las sesiones abiertas del usuario, cada una con
  el equipo y el navegador, cuándo se abrió y su último uso, en la hora de la operación
  (R5). El usuario cierra una o todas las otras.
- **Solo las propias.** Cada usuario ve y cierra solo sus sesiones.
- **Notificaciones.** Las notificaciones al celular van atadas a la sesión del celular
  donde se activaron (CU-10.02). Cerrar esa sesión, por cualquier caso, corta sus
  notificaciones.
- **Después del cierre.** Ese equipo pide de nuevo el ingreso en dos pasos (CU-01.01).

## CU-01.06. Gestionar usuarios

| Campo | Contenido |
|---|---|
| Código | CU-01.06 |
| Nombre | Gestionar usuarios |
| Actor | Administrador |
| Nivel | Breve |
| Requisitos | RF1.6, RF1.8 |
| Restricciones | R6, R23, R25, R26 |

**Objetivo.** Dar de alta, modificar y desactivar usuarios con rol Manager, Dirección o
Administrador, y asignarles su rol.

**Reglas.**

- **Quién y dónde.** El administrador, en el panel de administración, solo por la red
  privada (R25).
- **Datos.** Nombre, nombre de usuario y rol. El nombre de usuario no se repite. Si falta
  un dato o se repite, el sistema indica el dato y no guarda.
- **Rol.** Uno solo por usuario: Manager, Dirección o Administrador (RF1.8). Los roles y
  sus permisos son fijos y no se configuran.
- **Choferes.** Se gestionan con CU-01.07. Un usuario de la web no pasa a chofer, ni un
  chofer a usuario de la web. Una persona puede tener un usuario de la web y además ser
  chofer, con dos accesos separados: la contraseña en la web y el PIN en la tablet.
- **Alta.** El sistema genera una contraseña provisional y la muestra una sola vez al
  administrador, que se la pasa al usuario por fuera del sistema. En el primer ingreso,
  el usuario la cambia y registra el segundo paso (CU-01.01).
- **Cambio de rol.** Rige desde el próximo pedido del usuario. Las notificaciones siguen
  el rol (CU-10.01).
- **Desactivar.** El usuario no ingresa más. Se cierran sus sesiones, con sus
  notificaciones (CU-01.05). Lo que registró conserva su nombre.
- **Volver a activar.** El usuario ingresa con la contraseña y el segundo paso que tenía.
- **Sin borrado.** Un usuario no se borra. Se desactiva.
- **Acceso de administración.** El administrador no se desactiva a sí mismo, ni deja el
  sistema sin un administrador activo (R26).
- **Registro de cambios.** Guarda quién cambió qué usuario, qué y cuándo (RF10.3,
  CU-10.03).

## CU-01.07. Gestionar choferes

| Campo | Contenido |
|---|---|
| Código | CU-01.07 |
| Nombre | Gestionar choferes |
| Actor | Manager |
| Nivel | Breve |
| Requisitos | RF1.7 |
| Restricciones | R6, R7, R13, R23 |

**Objetivo.** Dar de alta, modificar y desactivar choferes.

**Reglas.**

- **Quién.** La manager y el administrador. Dirección solo consulta.
- **Chofer.** Un usuario con rol Chofer, sin contraseña ni acceso a la web (RF1.7). Usa
  la tablet con su PIN.
- **Datos.** Nombre, apellido, teléfono y vehículo habitual. El vehículo habitual es
  optativo. Si falta otro dato, el sistema indica el dato y no guarda.
- **Vehículo habitual.** Un vehículo activo del catálogo (CU-02.05). CU-04.06 lo propone
  al asignar el chofer a un servicio, y la manager lo cambia. Si no está libre o el
  chofer no tiene, no propone ninguno (CU-04.06, 3D). Cambiar el vehículo habitual no
  cambia las asignaciones hechas (R6).
- **Alta.** El chofer queda sin PIN. Lo elige la primera vez que toma turno, con señal
  (CU-01.11). Figura en la lista de choferes de cada tablet desde su próxima
  sincronización (CU-05.13).
- **PIN.** Ni la manager ni Dirección lo ven ni lo cargan. Se restablece con CU-01.13.
- **Detalle.** Muestra si el chofer ya eligió su PIN y su conformidad con los términos de
  uso y el registro de la ubicación del vehículo durante el turno, con la fecha, la hora
  y la versión de los términos que aceptó (RF1.13, R7).
- **Términos nuevos.** Si cambian los términos de uso, los choferes que ya dieron su
  conformidad no la dan de nuevo. Cada uno conserva la versión que aceptó.
- **Desactivar.** El chofer no figura en la lista de las tablets desde su próxima
  sincronización, no toma turno y no se asigna (CU-04.02). Un turno abierto sigue hasta
  que se cierra (CU-01.15, CU-01.16). Conserva sus turnos, hechos y cobros, y figura en
  las consultas del período en que tuvo actividad (CU-08.01).
- **Chofer con servicios.** El sistema no desactiva a un chofer asignado a servicios que
  no están finalizados ni cancelados. Lista esos servicios para que la manager los
  reasigne (CU-04.06).
- **Volver a activar.** El chofer toma turno con el PIN que tenía.
- **Sin borrado.** Un chofer no se borra. Se desactiva.
- **En la tablet.** Bajan el nombre de cada chofer activo y su PIN como resumen. El
  teléfono no baja. Los demás choferes ven su nombre en el resumen de los servicios
  ajenos (R13).
- **Registro de cambios.** Guarda quién cambió qué chofer, qué y cuándo (RF10.3,
  CU-10.03).

## CU-01.08. Restablecer el segundo paso de un usuario

| Campo | Contenido |
|---|---|
| Código | CU-01.08 |
| Nombre | Restablecer el segundo paso de un usuario |
| Actor | Administrador |
| Nivel | Breve |
| Requisitos | RF1.9 |
| Restricciones | R23, R25, R26 |

**Objetivo.** Dejar sin segundo paso a un usuario que perdió sus llaves y sus códigos de
recuperación, para que registre uno nuevo.

**Reglas.**

- **Quién y dónde.** El administrador, en el panel de administración, solo por la red
  privada (R25).
- **Identidad.** El administrador confirma con el usuario, por fuera del sistema, que el
  pedido es suyo.
- **Qué hace.** Quita las llaves de acceso y los códigos de recuperación del usuario. Se
  cierran sus sesiones, con sus notificaciones (CU-01.05).
- **Después.** En su próximo ingreso, el usuario registra un segundo paso nuevo
  (CU-01.01, CU-01.02). La contraseña no cambia.
- **Administrador.** Restablece el suyo desde el acceso al servidor (R26), fuera de la
  aplicación.
- **Registro de cambios.** Guarda quién restableció el segundo paso de quién y cuándo
  (RF10.3, CU-10.03).

## CU-01.09. Gestionar tablets

| Campo | Contenido |
|---|---|
| Código | CU-01.09 |
| Nombre | Gestionar tablets |
| Actor | Administrador |
| Nivel | Breve |
| Requisitos | RF1.10 |
| Restricciones | R2, R13, R23, R25 |

**Objetivo.** Registrar una tablet con una credencial propia, y revocarla.

**Reglas.**

- **Quién y dónde.** El administrador, en el panel de administración, solo por la red
  privada (R25).
- **Registrar.** El administrador carga un nombre para la tablet, que no se repite. El
  sistema genera su credencial y la muestra una sola vez, para instalarla en la tablet
  (R23).
- **Instalación.** La aplicación se instala sin tiendas, a cargo del administrador (R2).
  La clave de la red privada de la tablet se da de alta en el servidor, fuera de este
  caso (R25).
- **Vehículo.** Después de registrarla, la manager la asocia a un vehículo (CU-01.10).
  Sin vehículo, la tablet no permite tomar turno (CU-01.14, 1B).
- **Lista.** Cada tablet con su nombre, si está activa o revocada, su vehículo y su
  última sincronización (CU-04.11).
- **Revocar.** La credencial deja de valer al momento. El servidor rechaza la próxima
  sincronización de la tablet. La tablet borra los nombres de referencia y los datos de
  pasajeros y contactos, y conserva los hechos sin enviar (CU-05.13, 1A; CU-05.14, 1A).
  La clave de la red privada se borra en el servidor, fuera de este caso (R25).
- **Tablet revocada.** No vuelve a activarse. Si se recupera, se registra de nuevo, con
  una credencial nueva, y envía lo que conserva. El servidor ignora lo que ya tenía
  (RNF2).
- **Sin borrado.** Una tablet no se borra. Lo que registró conserva su tablet.
- **Registro de cambios.** Guarda quién registró o revocó qué tablet y cuándo, sin la
  credencial (RF10.3, CU-10.03).

## CU-01.10. Asociar una tablet a un vehículo

| Campo | Contenido |
|---|---|
| Código | CU-01.10 |
| Nombre | Asociar una tablet a un vehículo |
| Actor | Manager |
| Nivel | Breve |
| Requisitos | RF1.11 |
| Restricciones | R1, R6, R7 |

**Objetivo.** Asociar cada tablet al vehículo en el que está fija, y cambiar la
asociación.

**Reglas.**

- **Quién.** La manager y el administrador. Dirección solo consulta.
- **Asociación.** Una tablet activa (CU-01.09) con un vehículo activo (CU-02.05). Un
  vehículo tiene una sola tablet asociada.
- **Tablet de repuesto.** Al asociar una tablet a un vehículo que ya tenía otra, la
  anterior queda sin vehículo.
- **Desde cuándo.** La asociación nueva rige desde el próximo turno que se toma en la
  tablet. Un turno abierto conserva el vehículo con el que se tomó (CU-01.14). Los
  turnos, los hechos y las posiciones anteriores conservan su vehículo.
- **En la tablet.** La asociación baja con la sincronización (CU-05.13). Sin señal, la
  tablet sigue con la que tiene (R1).
- **Tablet sin vehículo.** No permite tomar turno (CU-01.14, 1B).
- **Vehículo desactivado.** Su tablet queda sin vehículo (CU-02.05).
- **Desde la tablet.** El chofer no cambia la asociación (R6).
- **Registro de cambios.** Guarda quién asoció qué tablet a qué vehículo y cuándo
  (RF10.3, CU-10.03).

## CU-01.11. Elegir el PIN

| Campo | Contenido |
|---|---|
| Código | CU-01.11 |
| Nombre | Elegir el PIN |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF1.12, RF1.13 |
| Restricciones | R1, R3, R6, R7, R13, R22, R23, R25 |

**Precondición.** La tablet está registrada (CU-01.09) y asociada a un vehículo
(CU-01.10). El chofer está activo (CU-01.07) y no tiene PIN, porque nunca lo eligió o
porque se lo restablecieron (CU-01.13).

**Postcondición.** El servidor guarda el PIN del chofer como resumen (R23) y, si es la
primera vez, su conformidad con los términos de uso y con el registro de la ubicación del
vehículo durante el turno, con la fecha, la hora y la versión de los términos (RF1.13,
R7). El chofer toma turno en
cada tablet desde que la tablet recibe su PIN. En esta tablet, el turno queda abierto
(CU-01.14). Las reservas y las asignaciones no cambian (R6).

**Escenario principal.**

1. En la toma de turno (CU-01.14), el chofer toca su nombre y la tablet indica que
   todavía no tiene PIN.
2. La tablet muestra los términos de uso y que la ubicación del vehículo se registra solo
   durante el turno (R7).
3. El chofer acepta con un toque.
4. Con el vehículo detenido, el chofer elige un PIN de 4 dígitos y lo repite (R22).
5. La tablet envía al servidor el PIN y la conformidad, por la red privada, con su
   credencial (R25).
6. El servidor guarda el PIN como resumen y la conformidad con la fecha, la hora y la
   versión de los términos, y lo confirma (RF1.12).
7. La tablet guarda el PIN como resumen y sigue en CU-01.14, paso 5, sin pedir de nuevo el
   PIN.
8. Las demás tablets reciben el PIN con su sincronización (CU-05.13).

**Extensiones.**

- **\*A. Sin señal, o el servidor no responde.**
  1. La tablet informa que elegir el PIN necesita señal (R1) y no guarda nada.
  2. El chofer no toma turno hasta elegir el PIN con señal. Sin turno, la tablet no
     registra posiciones (R7).
  3. Mientras tanto, la manager registra los hechos de sus servicios (CU-04.13).
- **\*B. La tablet se apaga.**
  1. Antes del paso 6, el chofer sigue sin PIN. Al encender, la aplicación se abre sola
     (RF5.24) y vuelve a la toma de turno.
  2. Si el PIN ya llegó al servidor, el chofer toma turno con ese PIN cuando la tablet lo
     recibe con la sincronización (CU-05.13).
- **1A. El chofer ya dio su conformidad, porque se le restableció el PIN.**
  1. La tablet no muestra los términos. La conformidad guardada sigue valiendo, con la
     versión de los términos que aceptó, también si los términos cambiaron después.
  2. Sigue en el paso 4.
- **3A. El chofer no acepta.**
  1. No se guarda nada. Sin PIN, el chofer no toma turno.
  2. La tablet vuelve a la toma de turno. La manager ve en el detalle del chofer que no
     tiene PIN (CU-01.07).
- **4A. Los dos PIN no coinciden o el PIN no tiene 4 dígitos.**
  1. La tablet lo indica y no envía nada.
  2. Vuelve al paso 4.
- **6A. El servidor no guarda el PIN.**
  1. Pasa cuando el chofer ya eligió su PIN en otra tablet, está desactivado o la
     credencial de la tablet está revocada (CU-05.13, 1A).
  2. La tablet lo informa y no guarda nada.

**Datos en la tablet.** Cada tablet guarda el PIN de cada chofer activo solo como resumen,
para tomar turno sin señal. El PIN no se muestra mientras se escribe ni después. Nadie lo
ve, tampoco la manager ni Dirección (R23). Los términos no llevan datos de pasajeros ni
contactos.

**Relaciones.**

- Este caso extiende CU-01.14 (2A).

## CU-01.12. Cambiar el PIN

| Campo | Contenido |
|---|---|
| Código | CU-01.12 |
| Nombre | Cambiar el PIN |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF1.12, RF1.16 |
| Restricciones | R1, R3, R13, R22, R23, R25 |

**Precondición.** El chofer tomó turno en la tablet (CU-01.14).

**Postcondición.** El servidor guarda el PIN nuevo del chofer como resumen (R23). Cada
tablet acepta el PIN nuevo desde que lo recibe con la sincronización, y deja de aceptar el
anterior. El turno sigue abierto. El registro de cambios guarda quién cambió su PIN y
cuándo, sin el valor (RF10.3, CU-10.03).

**Escenario principal.**

1. El chofer pide cambiar su PIN.
2. Con el vehículo detenido, el chofer pone su PIN actual (R22).
3. La tablet verifica el PIN actual.
4. El chofer elige el PIN nuevo, de 4 dígitos, y lo repite.
5. La tablet envía el PIN nuevo al servidor, por la red privada, con su credencial (R25).
6. El servidor guarda el PIN nuevo como resumen y lo confirma.
7. La tablet guarda el PIN nuevo como resumen e informa que quedó cambiado.
8. Las demás tablets reciben el PIN nuevo con su sincronización (CU-05.13). Hasta
   entonces, aceptan el anterior.

**Extensiones.**

- **\*A. Sin señal, o el servidor no responde.**
  1. La tablet informa que cambiar el PIN necesita señal (R1) y no cambia nada.
  2. El chofer sigue con el PIN anterior. El turno no cambia.
- **\*B. La tablet se apaga.**
  1. Antes del paso 6, el PIN sigue siendo el anterior. Al encender, la aplicación se abre
     sola (RF5.24), con el turno abierto, y el chofer vuelve al paso 1 si quiere.
- **3A. El PIN actual es incorrecto.**
  1. La tablet lo indica. Cuenta como intento incorrecto, con la espera de RF1.16
     (CU-01.14, 3A).
  2. Vuelve al paso 2.
- **4A. Los dos PIN nuevos no coinciden o el PIN no tiene 4 dígitos.**
  1. La tablet lo indica y no envía nada.
  2. Vuelve al paso 4.
- **4B. El chofer desiste.**
  1. Nada cambia.

**Datos en la tablet.** El PIN se guarda solo como resumen y no se muestra mientras se
escribe ni después (R23). Otro chofer no puede cambiar el PIN del chofer del turno, porque
el caso pide el PIN actual.

**Relaciones.**

- Ninguna.

## CU-01.13. Restablecer el PIN de un chofer

| Campo | Contenido |
|---|---|
| Código | CU-01.13 |
| Nombre | Restablecer el PIN de un chofer |
| Actor | Manager, Dirección |
| Nivel | Breve |
| Requisitos | RF1.14 |
| Restricciones | R1, R13, R23 |

**Objetivo.** Dejar sin PIN a un chofer que lo olvidó, para que elija uno nuevo.

**Reglas.**

- **Quién.** La manager, Dirección y el administrador.
- **Qué hace.** El chofer queda sin PIN. El PIN anterior deja de valer en cada tablet
  desde que la tablet lo sabe con la sincronización (CU-05.13). Hasta entonces, una
  tablet sin señal lo acepta.
- **Después.** El chofer elige un PIN nuevo la próxima vez que toma turno, con señal
  (CU-01.11). No vuelve a aceptar los términos. Su conformidad guardada sigue valiendo.
- **Turno abierto.** Sigue abierto. El restablecimiento no cierra turnos.
- **Ni la manager ni Dirección** ven el PIN anterior ni eligen el nuevo (R23).
- **Registro de cambios.** Guarda quién restableció el PIN de qué chofer y cuándo, sin
  el valor (RF10.3, CU-10.03).

## CU-01.14. Tomar turno

| Campo | Contenido |
|---|---|
| Código | CU-01.14 |
| Nombre | Tomar turno |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF1.15, RF1.16, RF1.18, RF1.19, RF1.20 |
| Restricciones | R1, R3, R5, R6, R7, R8, R13, R22, R23 |

**Precondición.** La tablet tiene la aplicación instalada (CU-01.09). El chofer está
activo (CU-01.07).

**Postcondición.** Queda un turno abierto del chofer, con el vehículo de la tablet y la
hora de la tablet, guardado en la tablet. Los hechos y las posiciones se atribuyen al
chofer del turno. Si la tablet tenía un turno abierto de otro chofer, ese turno queda
cerrado por otro chofer (RF1.18) y la pantalla no muestra nada del chofer anterior
(RF1.19). Las reservas y las asignaciones no cambian (R6).

**Escenario principal.**

1. La tablet, sin chofer en turno, muestra la lista de los choferes activos que tiene
   guardada.
2. El chofer toca su nombre.
3. Con el vehículo detenido, el chofer pone su PIN (R22).
4. La tablet verifica el PIN con lo que tiene guardado, sin necesidad de señal (R1).
5. La tablet abre el turno y lo guarda al momento, con un identificador único, el chofer,
   el vehículo de la tablet y la hora de la tablet.
6. La tablet registra las posiciones del vehículo (CU-06.01) y detecta las llegadas a las
   paradas (CU-05.04) mientras dure el turno.
7. La tablet muestra la hoja de ruta (CU-05.01) y, si el chofer tiene una versión sin
   confirmar, su notificación (CU-05.02).
8. El turno sube con la sincronización. Al tomar turno, la tablet baja también los hechos
   y las confirmaciones del día de los servicios del chofer registrados en otras tablets
   (CU-05.13, 1B).
9. Al recibir el turno, el servidor lo compara con los servicios no cancelados del chofer
   y del vehículo en la última versión publicada del día y los cambios de los servicios
   iniciados (CU-03.02, 5C; RF1.20).

**Extensiones.**

- **\*A. Sin señal.**
  1. El turno se toma igual, con el PIN guardado en la tablet (R1).
  2. Los hechos y las confirmaciones de otras tablets bajan en la próxima sincronización
     (CU-05.13, 1B). Los avisos de RF1.20 salen cuando el turno llega al servidor.
- **\*B. La tablet se apaga.**
  1. Antes del paso 5, no queda ningún turno. Al encender, la aplicación se abre sola
     (RF5.24) y vuelve al paso 1.
  2. Después del paso 5, el turno sigue abierto. Al encender, la aplicación se abre sola
     sin pedir el PIN. El tiempo apagado cuenta en el turno (CU-08.01).
- **1A. La tablet tiene un turno abierto de otro chofer.**
  1. La pantalla del turno abierto ofrece cambiar de chofer.
  2. El chofer lo pide. La tablet deja de mostrar lo del turno abierto y sigue en el
     paso 1.
  3. Si el chofer desiste, la tablet vuelve al turno abierto.
- **1B. La tablet no está asociada a un vehículo.**
  1. La tablet lo informa y no permite tomar turno (CU-01.10).
- **1C. La credencial de la tablet está revocada.**
  1. La tablet no permite tomar turno (CU-05.13, 1A).
- **2A. El chofer no tiene PIN.**
  1. Nunca lo eligió o se lo restablecieron (CU-01.13).
  2. Sigue en CU-01.11.
- **2B. El chofer no figura en la lista.**
  1. Si es un alta reciente, figura cuando la tablet sincroniza (CU-05.13).
  2. Un chofer desactivado no figura (CU-01.07).
- **3A. El PIN es incorrecto.**
  1. La tablet lo indica y vuelve al paso 3.
  2. Después de varios PIN incorrectos seguidos del mismo chofer en la tablet, la tablet
     espera cada vez más antes del próximo intento, hasta un máximo de 2 minutos. Nunca
     bloquea al chofer (RF1.16).
- **3B. El chofer olvidó su PIN.**
  1. Llama a la oficina. La manager o Dirección lo restablece (CU-01.13).
  2. Cuando la tablet lo sabe, sigue en 2A.
- **5A. La tablet tenía un turno abierto de otro chofer (1A).**
  1. La tablet cierra ese turno con cierre por otro chofer, a la hora del turno nuevo
     (RF1.18).
  2. La pantalla no muestra nada del chofer anterior (RF1.19). Desde el cierre, los hechos
     y las posiciones se atribuyen al chofer nuevo.
  3. El cierre sube con la sincronización, junto con el turno nuevo.
- **5B. El chofer anterior es el asignado de un servicio iniciado.**
  1. Sigue en 5A. La asignación no cambia sola (R6).
  2. El servicio sigue siendo del chofer asignado. El chofer nuevo lo ve como ajeno, sin
     montos ni datos de pasajeros y contactos (R13), y no registra sus hechos (CU-05.01,
     3D).
  3. Los kilómetros y las horas de uso del servicio salen del vehículo asignado
     (CU-06.03).
  4. Al recibir el turno, el servidor da el aviso de 9B. La manager le cambia el chofer al
     servicio (CU-04.06, 2A) o registra los hechos que faltan en su lugar (CU-04.13). Los
     hechos que registró la tablet cuentan con su hora (CU-05.13, 3B).
- **5C. El chofer tiene un turno abierto en otra tablet.**
  1. Los dos turnos siguen abiertos. El otro se cierra en su tablet (CU-01.15, CU-01.16 o
     el cierre por otro chofer).
  2. Cada turno cuenta entero en las horas trabajadas (CU-08.01).
  3. Donde el sistema usa la tablet en la que el chofer tiene el turno abierto, vale el
     turno más reciente (CU-04.12, CU-06.04).
- **8A. El chofer asignado sigue en otro vehículo.**
  1. El chofer de un servicio iniciado toma turno en la tablet de otro vehículo.
  2. La tablet le muestra el servicio como propio, con los hechos ya registrados en la
     otra tablet (CU-05.13, 1B), y el chofer registra los que faltan (CU-05.03, 1D).
  3. La asignación no cambia sola (R6). El servidor da el aviso de 9A. La manager puede
     cambiar el vehículo del servicio (CU-04.06, 2A).
- **9A. El vehículo de la tablet es distinto del de los servicios del chofer en el día.**
  1. El chofer tiene servicios no cancelados en la última versión publicada del día y
     los cambios de los servicios iniciados, y ninguno es con el vehículo de la tablet.
  2. El servidor da un aviso a la manager con el chofer, el vehículo de la tablet y el de
     sus servicios (CU-10.01, RF1.20).
  3. Si el chofer no tiene servicios en el día, no hay aviso por este motivo.
- **9B. El vehículo de la tablet tiene servicios del día asignados a otro chofer.**
  1. El servidor da un aviso a la manager con el chofer del turno, el vehículo y el
     chofer asignado (CU-10.01, RF1.20).
  2. Incluye el vehículo con un servicio iniciado del chofer anterior (5B).
  3. Si el chofer del turno también tiene servicios del día con ese vehículo, no hay
     aviso por este motivo.
- **9C. Se dan 9A y 9B.**
  1. El servidor da los dos avisos.

**Datos en la tablet.** La tablet guarda el nombre de cada chofer activo y su PIN como
resumen, sin el teléfono. Desde que se abre el turno, la pantalla muestra solo lo que le
corresponde al chofer del turno: los montos de las reservas que cobra él y los datos de
pasajeros y contactos de sus servicios (R13, CU-05.01). Al cerrarse el turno anterior, no
queda nada del chofer anterior en pantalla (RF1.19). Las posiciones se registran solo
durante el turno (R7). Los nombres de referencia y los datos de pasajeros y contactos se
borran de los días terminados (CU-05.14). Los avisos no bajan a la tablet.

**Relaciones.**

- CU-01.11 extiende este caso (2A).
- Este caso incluye CU-10.01 (9A y 9B).

## CU-01.15. Cerrar el turno

| Campo | Contenido |
|---|---|
| Código | CU-01.15 |
| Nombre | Cerrar el turno |
| Actor | Chofer |
| Nivel | Completo |
| Requisitos | RF1.17, RF1.19 |
| Restricciones | R1, R3, R6, R7, R13, R22 |

**Precondición.** El chofer tomó turno en la tablet (CU-01.14).

**Postcondición.** El turno queda cerrado por el chofer, con la hora de la tablet,
guardado en la tablet. La tablet deja de registrar posiciones (R7). La pantalla no muestra
nada del chofer (RF1.19). Los servicios, las reservas y las asignaciones no cambian (R6).
El día no termina con este cierre (CU-05.14, 1B).

**Escenario principal.**

1. El chofer pide cerrar el turno.
2. La tablet muestra cuántos hechos faltan enviar y pide confirmar.
3. Con el vehículo detenido, el chofer confirma con un toque (R22).
4. La tablet guarda el cierre al momento, con un identificador único, el chofer y la hora
   de la tablet.
5. La tablet deja de registrar posiciones y de detectar llegadas.
6. La tablet saca de la pantalla todo lo del chofer (RF1.19) y vuelve a la toma de turno
   (CU-01.14).
7. El cierre sube con la sincronización, que sigue sin chofer en turno (CU-05.13). El
   vehículo sale del mapa de la flota cuando el cierre llega al servidor (CU-06.02).

**Extensiones.**

- **\*A. Sin señal.**
  1. El cierre se guarda en la tablet y sube cuando vuelve la señal (RF5.20).
  2. Hasta entonces, el servidor cuenta el turno hasta lo último que recibió de él
     (CU-08.01).
- **\*B. La tablet se apaga.**
  1. Antes del paso 4, el turno sigue abierto. Al encender, la aplicación se abre sola
     (RF5.24) sin pedir el PIN, y el chofer vuelve al paso 1.
  2. Después del paso 4, el turno ya quedó cerrado.
- **2A. El chofer tiene un servicio iniciado.**
  1. La tablet lo indica, con lo que falta registrar (CU-05.03).
  2. Si el chofer cierra, el servicio sigue iniciado. Desde el cierre no hay posiciones
     del servicio (R7).
  3. Lo que falta lo registra el chofer al volver a tomar turno, o la manager en su lugar
     (CU-04.13). Si queda iniciado al terminar la jornada, la manager recibe un aviso
     (CU-01.17).
- **2B. Quedan hechos sin enviar.**
  1. Siguen en la tablet y suben con la sincronización, sin chofer en turno (CU-05.13).
- **3A. El chofer desiste.**
  1. Nada cambia. El turno sigue abierto.

**Datos en la tablet.** Al cerrar el turno, la pantalla no muestra montos, nombres de
referencia ni datos de pasajeros y contactos (R13). La tablet los conserva y, cuando otro
chofer toma turno, le muestra lo que le corresponde. Se borran cuando el día queda
terminado (CU-05.14).

**Relaciones.**

- Ninguna.

## CU-01.16. Cerrar los turnos abiertos

| Campo | Contenido |
|---|---|
| Código | CU-01.16 |
| Nombre | Cerrar los turnos abiertos |
| Actor | Sistema (tablet) |
| Nivel | Completo |
| Requisitos | RF1.18, RF1.19 |
| Restricciones | R1, R3, R5, R6, R7, R13 |

**Precondición.** La tablet está registrada (CU-01.09). Llega la hora del cierre
automático, un parámetro en la hora de la operación (CU-10.04, R5).

**Postcondición.** La tablet no tiene turnos abiertos. Un turno que estaba abierto queda
con cierre automático, a la hora del cierre, y cuenta hasta lo que ocurra más tarde entre
el último hecho y el último movimiento del vehículo (CU-08.01). La tablet deja de
registrar posiciones (R7).
La pantalla no muestra nada del chofer (RF1.19). El día anterior queda terminado en la
tablet (CU-05.14). Los servicios, las reservas y las asignaciones no cambian (R6).

**Escenario principal.**

1. Llega la hora del cierre automático según el reloj de la tablet.
2. La tablet cierra el turno abierto con cierre automático, a la hora del cierre, y lo
   guarda con un identificador único.
3. La tablet deja de registrar posiciones y de detectar llegadas.
4. La tablet saca de la pantalla todo lo del chofer (RF1.19) y vuelve a la toma de turno
   (CU-01.14).
5. El día anterior queda terminado en la tablet (CU-05.14).
6. El cierre sube con la sincronización (CU-05.13).

**Extensiones.**

- **\*A. Sin señal.**
  1. El cierre se guarda en la tablet y sube cuando vuelve la señal.
  2. El servidor no espera a la tablet. Desde la hora del cierre automático cuenta el
     turno como cerrado (CU-06.02, CU-06.04).
- **\*B. La tablet está apagada a la hora del cierre.**
  1. Al encender, la aplicación se abre sola (RF5.24).
  2. Si pasó la hora del cierre, la tablet sigue en el paso 2 con esa hora, sin pedir el
     PIN.
- **2A. La tablet no tiene un turno abierto.**
  1. No cierra nada. Sigue en el paso 5. El día termina igual (CU-05.14, 1C).
- **2B. El chofer del turno tiene un servicio iniciado.**
  1. El turno se cierra igual. El servicio sigue iniciado.
  2. La manager recibe el aviso de fin de jornada (CU-01.17). Registra lo que falta en
     lugar del chofer (CU-04.13).
- **2C. El turno no tuvo hechos ni movimiento del vehículo.**
  1. El servidor lo cuenta con cero horas (CU-08.01).

**Datos en la tablet.** Al cerrarse el turno, la pantalla no muestra montos, nombres de
referencia ni datos de pasajeros y contactos (R13).

**Relaciones.**

- Este caso incluye CU-05.14 (5).

## CU-01.17. Avisar los servicios sin finalizar al terminar la jornada

| Campo | Contenido |
|---|---|
| Código | CU-01.17 |
| Nombre | Avisar los servicios sin finalizar al terminar la jornada |
| Actor | Sistema (servidor) |
| Nivel | Breve |
| Requisitos | RF1.21 |
| Restricciones | R5, R6, R8, R13 |

**Objetivo.** Avisar a la manager de los servicios que al terminar la jornada siguen
publicados o iniciados.

**Reglas.**

- **Fin de la jornada.** La hora estimada de fin del último servicio no cancelado del
  día, más el margen de la jornada, un parámetro (CU-10.04). En la hora de la operación
  (R5).
- **Dónde corre.** Dentro de la vigilancia de los servicios del día. Este caso extiende
  CU-06.04 (1E).
- **Qué avisa.** Los servicios del día publicados o iniciados (RF1.21).
- **Tercerizado sin hechos.** Al terminar la jornada, un servicio tercerizado publicado
  sin hechos queda finalizado, sin aviso. Un tercerizado iniciado se avisa como cualquier
  servicio.
- **Un aviso.** Uno por día, con la lista de esos servicios, por CU-10.01. Si no queda
  ninguno, no hay aviso.
- **Día sin servicios.** No hay jornada ni aviso.
- **Servicios sin publicar.** Los servicios en borrador o planificados no se avisan.
- **Datos sin señal.** El servidor usa los hechos que recibió. Un hecho que llega
  después no cambia el aviso dado.
- **Sin efecto.** El aviso no cambia servicios, reservas, asignaciones ni estados (R8).
  La manager decide qué hacer (R6): registrar hechos en lugar del chofer (CU-04.13) o
  cancelar el servicio (CU-04.08).
- **Datos visibles.** La manager y Dirección, en el despacho (CU-10.02). La notificación
  al celular llega solo a la manager, sin montos ni datos de pasajeros y contactos
  (RF10.2). El aviso no baja a la tablet (R13).
