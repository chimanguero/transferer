# Restricciones

Cada restricción indica el límite y por qué existe. Las que dependen de una decisión
técnica remiten al ADR correspondiente en `docs/adr/`.

## Del entorno

**R1. Conectividad intermitente.** Gran parte de los recorridos pasa por zonas sin señal o
con señal débil (Ruta 3, Paso Garibaldi, camino a Río Grande y a la frontera). La
aplicación del chofer debe funcionar completa sin conexión, salvo elegir o cambiar el PIN,
que necesita llegar al servidor. Lee siempre de la tablet y
sincroniza en segundo plano. Esta es la condición que da origen al sistema, así que entra
desde la primera versión.

**R2. Tablets Android de la empresa.** La aplicación del chofer corre en tablets Android
con chip de datos (LTE con banda 28, la de mayor alcance en las rutas de la zona), fijas
en el vehículo y alimentadas por él. La aplicación del chofer no tiene soporte en iOS ni
en celulares personales de los choferes. La instalación no pasa por tiendas, la hace el
administrador. Las tablets usan solo datos móviles y voz, con altavoz para las llamadas.
Lo chico y crítico (la aplicación, el WebView, Chrome y los parches de seguridad) se
actualiza por datos. Lo grande (las actualizaciones de Android y el mapa de la zona) se
actualiza con Wi-Fi.

**R3. Alimentación y temperatura.** La tablet queda fija en el vehículo, se carga con el
vehículo en contacto y pasa la noche con su propia batería. En invierno puede no cargar
hasta que el habitáculo se calienta, y si la batería se agota se apaga sin aviso. Por eso
la aplicación guarda todo en la tablet al momento de registrarlo, se abre sola al encender
y retoma la sincronización donde quedó, sin perder nada.

**R4. Cruce de frontera.** Los traslados a Chile cruzan la frontera. El chofer nunca
cobra en la frontera. Esas reservas se facturan desde la oficina en Argentina. Es una
regla de la operación que el sistema no controla en la primera versión. Para el cruce
puede hacer falta la lista de pasajeros con sus documentos.

**R5. Zona horaria.** Argentina y la región de Magallanes (Chile) usan UTC-3 todo el año.
Todos los instantes se guardan en UTC y se muestran en la zona de la operación
(`America/Argentina/Ushuaia`), sin desplazamientos fijos escritos a mano.

## Del negocio

**R6. Autoridad única de la manager.** Solo la manager decide quién hace qué. El chofer
registra hechos, nunca cambia una reserva ni una asignación, ni cambia a mano el estado de
un servicio. Si en la calle pasa algo distinto de lo planeado, el sistema lo registra y
se lo muestra a la manager. No lo corrige solo.

**R7. Rastreo solo durante el turno.** La posición del vehículo se registra únicamente
mientras hay un chofer en turno. Fuera del turno no se registra nada. Las posiciones son
datos personales, porque permiten saber dónde estuvo una persona, y su tratamiento se rige
por la Ley 25.326 de protección de datos personales. El comitente informa a los choferes
personalmente, al enseñarles el sistema. Cada chofer da su conformidad una vez, al elegir
su PIN, junto con los términos de uso, y queda guardada con fecha y hora. El recorrido
completo se conserva 12 meses. Después, una tarea programada lo reduce a la posición
inicial y final de cada turno y de cada servicio, más una posición cada 5 minutos, que se
conservan junto con los kilómetros y las horas calculados.

**R8. De la posición solo sale la llegada.** La tablet registra sola la llegada del
vehículo a una parada cuando queda detenido cerca de ella. Es un hecho automático, con su
hora y su posición, que puede cambiar el estado del servicio y que el chofer o la manager
pueden anular. Los pasajeros, las ausencias, las entregas y los cobros los registra
siempre una persona. Ni la posición ni los avisos cambian una reserva o una asignación.

**R9. Lo registrado no se borra.** Los hechos de los servicios y los cobros nunca se
modifican ni se eliminan; los errores se corrigen con un registro nuevo. La base de datos
lo garantiza. Es lo que hace confiable la auditoría de cobros.

**R10. Todo monto lleva su moneda.** La operación cobra en ARS, CLP y USD. Ningún importe
existe sin moneda, y el monto original nunca se reemplaza por su conversión. Un cobro en
otra moneda guarda, además, cuánto cubre en la moneda de la reserva y la cotización con
que se calculó, también si la reserva es sin cargo. Un cobro sin cuánto cubre en la
moneda actual de la reserva, por falta de cotización o porque la reserva cambió de
moneda, queda señalado y no suma en el estado de cobro hasta corregirse. La reserva sin
cargo muestra sus cobros y no los cuenta en su estado de cobro. La consolidación en pesos
argentinos queda para la expansión de finanzas.

**R11. El sistema registra cobros, no los procesa.** No cobra con tarjeta, no genera links
de pago ni se conecta con bancos o billeteras. Registra lo que el chofer o la oficina
cobraron y por qué medio.

**R12. La planilla se mantiene.** La exportación de la hoja de ruta a PDF y Excel no se
elimina en ninguna versión. Es la vía de adopción. El respaldo cuando falla una tablet en
la ruta es la agenda del chofer.

**R13. Montos y datos visibles solo a quien corresponde.** En la tablet, el chofer ve el
monto de una reserva únicamente cuando le toca cobrarla. La tablet es compartida entre
choferes, así que al cerrar el turno no queda información del chofer anterior en pantalla.
De las reservas de los servicios que tiene asignados ve el nombre de referencia y el
nombre, el teléfono, la observación y el lugar y el vuelo propios de los pasajeros, y el
documento solo en las reservas que cruzan a Chile. El resumen de los demás servicios no
muestra montos, nombres de referencia, datos de pasajeros ni contactos. La tablet guarda
los servicios del día en curso y, una vez publicado, del siguiente, y borra los nombres
de referencia y los datos de pasajeros y contactos de los días terminados, una vez
enviados sus hechos (Ley 25.326).
Las agendas que la manager comparte con los choferes siguen la misma regla. La del día de
toda la empresa no lleva montos, nombres de referencia ni datos de pasajeros y contactos.
La de un chofer lleva el monto de las reservas que le toca cobrar, el nombre de
referencia, los nombres de los pasajeros con su lugar y su vuelo propios y su
observación, y el teléfono del contacto, sin documentos ni teléfonos de pasajeros.

## Del alcance

**R14. Sin cuentas para externos.** Clientes, proveedores y guías no tienen usuario en la
primera versión. Se comunican por los canales habituales; los proveedores reciben la
información del servicio exportada.

**R15. Sin facturación electrónica.** La emisión de comprobantes ante ARCA queda fuera de
la primera versión. Los datos fiscales de los clientes se guardan desde el inicio.

**R16. Sin cálculo de rutas.** La hora estimada de llegada con un motor de rutas y el
trazado de la ruta en el mapa de la tablet quedan fuera de la primera versión. Los avisos
se calculan con horarios y distancias simples. La navegación se delega en la aplicación de
mapas de la tablet.

**R17. Sin rastreo permanente.** No se instalan rastreadores GPS dedicados. La posición la
reporta la tablet durante el turno, así que un vehículo estacionado fuera de turno no se
ve en el mapa.

**R18. Sin mensajería en la primera versión.** No hay mensajes entre la oficina y los
choferes. La comunicación urgente sigue siendo por teléfono; el sistema comunica los
cambios a través de las publicaciones y, en un servicio iniciado o finalizado, con el
cambio mismo, que baja a la tablet. La mensajería queda planteada como expansión futura
(ver `03-descripcion-general.md`).

## Técnicas y de mantenimiento

**R19. Un solo desarrollador.** El sistema lo desarrolla, despliega y mantiene una
persona. Por eso el stack usa pocas tecnologías, interfaz generada en el servidor, un solo
servidor y nada que requiera un equipo de operaciones (ver `docs/adr/`). La excepción son
las pantallas del chofer en la tablet, que van empaquetadas en la aplicación (ADR 0004).
El administrador no tiene tareas rutinarias. Copias, actualizaciones, certificados y
tareas programadas corren solas, y el sistema le avisa cuando alguna falla.

**R20. Infraestructura acotada.** Un servidor virtual propio con Docker Compose,
PostgreSQL con PostGIS, la aplicación Django y Caddy con HTTPS automático (ADR 0002 y
0009). Copia diaria de la base de datos fuera del servidor, con prueba de restauración
antes de la puesta en marcha. La copia va al Drive de la empresa con un cliente de Google
propio (ADR 0001).

**R21. Escala.** El diseño apunta a 6 vehículos, 6 choferes, una manager y hasta 60
reservas por día, con margen para crecer al doble sin cambios de arquitectura. No se
optimiza para volúmenes que la operación no tiene.

**R22. Uso de la tablet con el vehículo detenido.** Ninguna función de la aplicación del
chofer requiere interacción mientras el vehículo está en movimiento. Los controles son
grandes, legibles al sol y utilizables con guantes. La tablet no bloquea funciones según
el movimiento del vehículo.

**R23. Seguridad básica.** Contraseñas con hash, verificación en dos pasos obligatoria
para la manager, el dueño y el administrador (llave de acceso o códigos de recuperación),
límite de intentos de ingreso, bloqueo temporal de direcciones atacantes, HTTPS
obligatorio, protección contra CSRF y XSS, y tablets autenticadas con una credencial
propia que el administrador puede revocar. Los secretos (claves, contraseñas, tokens)
viven solo en tres lugares:

- **En el equipo que los usa,** en archivos que solo puede leer root o su dueño: el `.env`
  del servidor, la configuración de las copias y de la VPN, y las claves SSH y de la VPN
  de la PC de administración.
- **En el gestor de contraseñas del administrador,** con una copia de los que hacen falta
  para recuperar el acceso o reconstruir el servidor.
- **En el sobre cerrado del comitente,** solo los necesarios para restaurar las copias.

Nunca van en el repositorio, que incluye un `.env.example` sin valores reales.

**R24. Código abierto, datos privados.** El código del sistema es libre. Los datos de la
empresa (clientes, tarifas, choferes, recorridos) nunca forman parte del repositorio. Las
demostraciones y pruebas usan datos inventados.

**R25. Acceso en dos niveles.** La aplicación web para la manager y el dueño se publica en
internet, con dominio propio, certificado de Let's Encrypt y la verificación en dos pasos
de R23, para que puedan entrar desde cualquier equipo sin configurar nada. Todo lo demás
vive en una red privada virtual propia con WireGuard, administrada desde el mismo
servidor. Ahí quedan las tablets (como candado adicional a su credencial), el panel de
administración, la base de datos y el acceso SSH. Un equipo robado o dado de baja se
excluye borrando su clave de la red privada y revocando su credencial en el sistema. Todo
el software involucrado es libre.

**R26. El acceso de administración nunca se pierde.** El administrador accede al servidor
por SSH dentro de la red privada, solo con claves (una principal y una de respaldo
guardada aparte). Como camino de emergencia independiente de la red, se usa la consola web
del proveedor del servidor, probada antes de cerrar cualquier acceso. Los cambios de
firewall o de la red privada se aplican con reversión automática y nunca junto con cambios
de SSH. La configuración del servidor se versiona en el repositorio, sin secretos, para
poder reconstruirlo desde cero.
