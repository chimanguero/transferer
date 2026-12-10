# ADR 0005 - Datos en la tablet: SQLite con un plugin de Capacitor

Estado: aceptado
Fecha: 2026-12-08

## Contexto

La tablet guarda todo al momento de registrarlo (R3). Se alimenta con el vehículo, en
invierno puede no cargar hasta que el habitáculo se calienta y, si la batería se agota,
se apaga sin aviso. Lo registrado tiene que sobrevivir a ese apagado (RNF1) y la
sincronización retoma donde quedó, sin perder nada.

La tablet guarda los servicios del día en curso y del siguiente, los hechos y las
posiciones sin enviar y los ya enviados hasta una copia confirmada (RF5.25).

## Opciones consideradas

- **IndexedDB en el WebView.** No agrega un plugin. Descartada por la tolerancia a
  apagados (R3), que es el criterio que decide.
- **SQLite con un plugin de Capacitor.** Una base transaccional en un archivo de la
  tablet.

## Decisión

Los datos de la tablet viven en SQLite, a través de un plugin de Capacitor. Las pantallas
del chofer (ADR 0004) leen y escriben ahí.

Reglas operativas:

- **Se guarda al registrar.** Cada hecho queda en la base de la tablet al momento de
  registrarlo (R3).
- **Los identificadores nacen en la tablet.** Cada hecho, cobro (con la expansión de
  finanzas), confirmación, posición y turno lleva un UUID creado en la tablet, para que
  reenviarlo no lo duplique (ADR 0007).
- **Borrado de datos de pasajeros.** La tablet borra los nombres de referencia y los datos
  de pasajeros y contactos de los días terminados, una vez enviados sus hechos (R13).

## Consecuencias

- **Plugin.** Queda por elegir el plugin de SQLite.
- **Prueba de campo.** El paso 3.3 prueba apagados y reinicios.
- **Dos esquemas.** La tablet tiene su propio esquema, parte del contenido del servidor.
  Los cambios del modelo de datos que bajan a la tablet exigen migrar la base local.

## Se reabre si

- La prueba de campo (paso 3.3) muestra pérdida de datos con SQLite en un apagado.
- El plugin deja de mantenerse.
