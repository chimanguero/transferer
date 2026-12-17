# ADR 0025 - Despliegue manual de las actualizaciones

Estado: aceptado
Fecha: 2026-12-17
Reemplaza: ADR 0017, en el despliegue

## Contexto

El ADR 0017 eligió un despliegue automático. Los cambios de Dependabot integrados con las
pruebas en verde se despliegan solos dentro de una ventana fuera de la operación. Después
hay un chequeo de salud, la vuelta sola a la imagen anterior y un aviso al
administrador.

Es la pieza más compleja del paso 2.5. Necesita un proceso en el servidor que siga a la
rama principal, una ventana que no choque con la copia ni con el cierre de los turnos, el
chequeo de salud, la vuelta atrás y su aviso, que no tiene canal desde el ADR 0024. El
despliegue manual por la VPN ya existe, está escrito en el repositorio de la instalación
y lleva unos diez minutos. Para una empresa de seis personas (R21), el despliegue
automático no compensa lo que cuesta.

RNF10 pide aplicar las actualizaciones de seguridad dentro de la semana, de forma
automática donde se pueda.

## Opciones consideradas

- **Despliegue manual, con plazo para la seguridad.** El administrador despliega con el
  procedimiento escrito. Está mirando cuando despliega, así que una actualización rota no
  deja sin despacho a la mañana.
- **Despliegue automático del ADR 0017.** Descartada por su costo de construcción y
  mantenimiento.

## Decisión

Las actualizaciones de la aplicación y de sus imágenes se despliegan a mano, con el
procedimiento de despliegue de la instalación. Las del sistema operativo siguen
automáticas.

Reglas operativas:

- **Sistema operativo.** unattended-upgrades, como en el ADR 0017.
- **Dependabot.** Sigue con la revisión semanal y las versiones fijadas. Los parches y
  las versiones menores se integran solos en la rama principal con las pruebas en verde,
  con las mismas excepciones del ADR 0017. Integrar no despliega.
- **Parches de seguridad.** Se despliegan dentro de la semana del aviso (RNF10), sin
  esperar al despliegue mensual. El aviso es la alerta de seguridad de Dependabot, que
  GitHub manda por correo.
- **Lo demás.** Se despliega una vez por mes, junto con los arreglos del mes.
- **Antes de desplegar.** El procedimiento revisa las migraciones nuevas, hace una copia
  previa y deja la imagen anterior para volver atrás.
- **Imágenes de la instalación.** Las imágenes que fija el repositorio de la instalación
  (base de datos y Caddy) también se revisan con Dependabot en ese repositorio.

## Consecuencias

- **Servidor.** No hay proceso de despliegue automático, ni ventana, ni chequeo de salud
  automático. La verificación es la del procedimiento.
- **Avisos.** La vuelta atrás no necesita aviso: la hace el administrador.
- **Rama principal.** Puede tener cambios integrados que todavía no están en producción.
  El procedimiento despliega lo que está en la rama principal al momento.
- **Tarea del administrador.** Desplegar una vez por mes, y en la semana de cada alerta de
  seguridad. Es una tarea rutinaria chica, aceptada frente al costo del automático
  (R19).
- **Parámetros.** La ventana del despliegue automático deja de ser un parámetro de la
  instalación.
- **ADR 0017.** Queda reemplazado en el despliegue. Sistema operativo y Dependabot siguen.

## Se reabre si

- Los despliegues pendientes se acumulan o un parche de seguridad pasa la semana sin
  desplegar.
- El administrador deja de tener tiempo para desplegar a mano.
