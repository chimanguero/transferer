# Planificación

Estimación, entregas, margen, orden de recorte y cronograma del desarrollo. Las
estimaciones son orientativas (ver `docs/metodologia.md`) y se corrigen al cerrar cada
entrega.

## Cómo se estima

- **Punto.** Un punto equivale a 3 horas de trabajo. Incluye programar, probar y dejar
  la documentación al día, según la definición de terminado.
- **Casos de uso.** Cada caso se estima por su tamaño: las reglas y extensiones que
  tiene. Un caso breve lleva 2 puntos como mínimo. Los casos que corren en la tablet
  llevan un 50 % más, por la prueba sin señal y con apagados.
- **Pasos técnicos.** Los pasos de las fases 2, 3 y 5 se estiman aparte. La compra de la
  tablet (paso 3.1) y la marcha en paralelo (paso 5.4) no llevan puntos.
- **Margen.** 30 % sobre lo estimado. Lo que corre en la tablet (la fase 3 y las
  entregas 2 y 3) lleva 40 %, por Capacitor, el GPS y el trabajo sin señal.
- **Pantallas del administrador.** Lo que hace solo el administrador (tablets y su
  vehículo, segundo paso, usuarios) usa el panel de administración de Django, dentro de
  la VPN (R25). Lo de la manager usa vistas genéricas con una plantilla compartida. Las
  estimaciones de esos casos se ajustan al cerrar la parte 1a.
- **Velocidad.** No hay horas semanales fijas. Al cerrar la primera parte de la entrega
  1 se mide cuántos puntos por semana salieron, y con eso se fechan las siguientes.

## Fuera de la primera versión

Los cobros, las cotizaciones y el registro de cobros en la tablet (CU-07 y CU-05.08)
pasan a la expansión de finanzas. No se estiman acá.

## Orden de trabajo

El desarrollo es iterativo, en espiral: cada entrega suma módulos que funcionan de punta
a punta, desde lo básico hacia lo específico.

1. **Base técnica (fase 2).** Esqueleto, calidad automática, base de la interfaz, datos
   de demostración y despliegue continuo.
2. **Entrega 1, oficina.** Gestión y despacho de la manager. Se divide en dos partes:
   - **1a.** El camino principal de los casos marcados "(1a)", sin sus extensiones. La
     manager carga reservas, arma y publica los servicios del día y exporta la hoja de
     ruta y las agendas. La planilla sigue en paralelo para lo que todavía no cubre
     (R12).
   - **1b.** Las extensiones de los casos de 1a y el resto de los casos de la entrega.
3. **Prueba de riesgo de la tablet (fase 3).** En paralelo con la entrega 1a, en su
   propio worktree, apenas hay una tablet. Es el riesgo más grande: si falla, cambian
   los ADR 0004 a 0006 y la entrega 2. Termina antes de la entrega 2.
4. **Entrega 2, seguimiento de la flota.** Mapa en vivo y recorrido de cada vehículo.
   Lleva una app del chofer mínima: tablets, PIN, tomar y cerrar el turno, posición y
   la subida de la sincronización. La posición solo se registra con un chofer en turno
   (R7).
5. **Entrega 3, app del chofer.** Hoja de ruta, hechos, bajada de
   las versiones publicadas y vigilancia de los servicios.
6. **Entrega 4, control.** Trabajo de los choferes, uso de los vehículos, estadísticas y
   reducción de los recorridos antiguos.
7. **Puesta en marcha (fase 5).**

Algunos casos se reparten entre entregas. Sus puntos quedan en la entrega donde figuran:

- **Lo publicado, iniciado o finalizado.** Las extensiones de los casos de la entrega 1
  sobre servicios iniciados o finalizados y hechos se hacen con la entrega 3.
- **Sincronización y turno (CU-05.13, CU-01.14).** La entrega 2 sube turnos y
  posiciones y baja los catálogos y los choferes. La bajada de versiones y hechos y el
  aviso de vehículo distinto (RF1.20) van con la entrega 3.
- **Recorridos (CU-06.02, CU-06.03).** La entrega 2 muestra el mapa y el recorrido de
  un vehículo. El servicio iniciado y los kilómetros de un servicio van con la entrega 3.

## Pasos técnicos

| Paso | Puntos |
|---|---|
| 2.1 Esqueleto del proyecto | 4 |
| 2.2 Calidad automática | 3 |
| 2.3 Base de la interfaz | 5 |
| 2.4 Datos de demostración | 3 |
| 2.5 Despliegue continuo | 6 |
| **Fase 2** | **21** |
| 3.2 Prototipo mínimo | 8 |
| 3.3 Prueba de campo | 3 |
| 3.4 Decidir, preparar la distribución y comprar | 6 |
| **Fase 3** | **17** |
| 5.1 Instalar las tablets | 2 |
| 5.2 Cargar los datos reales | 3 |
| 5.3 Capacitar y dar de alta los equipos | 3 |
| 5.5 Salida a producción | 1 |
| **Fase 5** | **9** |

Los datos de demostración crecen con cada entrega. Ese trabajo va en la estimación de
cada caso.

## Despliegue en tajadas (paso 2.5)

El paso 2.5 se hace primero entero dentro de la VPN. Caddy y la web escuchan solo en la
dirección del servidor en la VPN hasta la T5. El SSH y el firewall del servidor no se
tocan hasta la T5. Cada tajada se ejecuta con una sesión de reserva abierta (R26) y queda
en la bitácora del repositorio de la instalación. Las migraciones de la base se aplican
siempre a mano.

- **T1. Base y web en la VPN.** Docker en el servidor. La base con los tres roles del
  ADR 0014: dueño para las migraciones, aplicación sin UPDATE ni DELETE en las tablas de
  solo agregado, y reducción de recorridos. La web con Gunicorn de 3 workers, publicada
  solo en la dirección de la VPN. Se verifica:
  - la web responde desde la VPN y no desde internet;
  - el rol de la aplicación no puede modificar ni borrar una versión publicada, y el
    trigger también lo rechaza;
  - las migraciones corren con el rol dueño.
- **T2. Caddy en la VPN.** Certificado por DNS-01 con un token de Cloudflare limitado a
  editar el DNS. `PROXIES_CONFIABLES` es solo Caddy y `RED_PRIVADA` es solo la subred de
  la VPN. Se verifica:
  - HTTPS con certificado válido;
  - Django ve la IP real del cliente, con un pedido real;
  - el administrador entra desde la VPN;
  - Gunicorn ya no se publica fuera de la red de Docker.
- **T3. Copias.** Copia nocturna de la base con restic, con una retención máxima de 12
  meses (ADR 0013). Se verifica con una restauración sobre una base aparte, antes del
  primer dato real.
- **T4. Tareas y avisos.** Contenedor de tareas programadas (ADR 0015), correo saliente
  con msmtp y control de latidos (ADR 0019). Se verifica con un aviso de prueba que
  llega por correo y con un latido que falta a propósito.
- **T5. Dominio público.** CrowdSec y el dominio público van juntos. Antes de abrir se
  verifica:
  - el administrador entra desde la VPN y es rechazado desde internet;
  - el puerto de Django no se publica;
  - la manager entra con su llave.

  Después de abrir, se prueban los accesos desde internet.

Si hay atraso, se recorta el despliegue automático del ADR 0017. En enero se despliega a
mano por la VPN y se automatiza en febrero. Las copias, los roles de la base y CrowdSec
no se recortan.

## Tajada 1a+

Antes de la puesta en marcha entra una tajada corta con tres operaciones de todos los días
durante el período en paralelo: cancelar un servicio (CU-04.08), cancelar una parte de una
reserva (CU-03.04, 2A) y copiar una reserva (CU-03.07). Se hace en su propio worktree, en
paralelo con el paso 2.5, porque no toca el servidor.

## Puesta en marcha de la 1a

La 1a se usa en paralelo con la planilla desde mediados de enero de 2027. La planilla se
deja a principios de febrero.

- **Catálogos.** Se importan con un comando de gestión desde un CSV que se sube por la
  VPN. El CSV nunca entra al repositorio y se borra después de importarlo (R24). De los
  lugares, se cargan con mapa los 30 a 50 más usados.
- **Capacitación.** Dos sesiones presenciales de una hora, con una hoja de una página.
  Las llaves se registran en persona y los códigos de recuperación se imprimen.
- **Período en paralelo.** Dura dos semanas. La planilla se deja después de 5 días
  hábiles seguidos sin diferencias. En temporada alta, con presencia los tres primeros
  días y un paralelo liviano que se puede pausar.

Después de la 1a, la 1b sigue este orden: tercerización (CU-04.07), reparto (CU-04.05),
registro de cambios (CU-10.03), lista de pasajeros (CU-03.03), revertir cambios y
avisos.

## Entrega 1, oficina

| Caso de uso | Prioridad | Puntos |
|---|---|---|
| CU-01.01 Ingresar a la aplicación web (1a) | alta | 3 |
| CU-01.02 Registrar el segundo paso (1a) | alta | 2 |
| CU-01.03 Cambiar la contraseña propia (1a) | alta | 2 |
| CU-01.04 Restablecer la contraseña de un usuario | alta | 2 |
| CU-01.05 Gestionar las sesiones abiertas | baja | 2 |
| CU-01.06 Gestionar usuarios (1a) | alta | 3 |
| CU-01.07 Gestionar choferes (1a) | alta | 3 |
| CU-01.08 Restablecer el segundo paso de un usuario | alta | 2 |
| CU-02.01 Gestionar clientes (1a) | alta | 2 |
| CU-02.02 Gestionar lugares (1a) | alta | 3 |
| CU-02.03 Gestionar proveedores | alta | 2 |
| CU-02.04 Gestionar contactos | alta | 2 |
| CU-02.05 Gestionar vehículos (1a) | alta | 3 |
| CU-02.06 Marcar un vehículo como no disponible | alta | 3 |
| CU-02.07 Buscar en un catálogo | alta | 2 |
| CU-03.01 Crear una reserva (1a) | alta | 7 |
| CU-03.02 Modificar una reserva (1a) | alta | 12 |
| CU-03.03 Cargar la lista de pasajeros | alta | 6 |
| CU-03.04 Cancelar una reserva (1a) | alta | 6 |
| CU-03.05 Crear una reserva recurrente | media | 4 |
| CU-03.06 Modificar o cancelar una reserva recurrente | alta | 6 |
| CU-03.07 Copiar una reserva | baja | 3 |
| CU-03.08 Consultar las reservas (1a) | alta | 4 |
| CU-04.01 Consultar el calendario de reservas y servicios (1a) | alta | 6 |
| CU-04.02 Consultar la disponibilidad de vehículos y choferes (1a, camino principal) | alta | 4 |
| CU-04.03 Armar un servicio (1a) | alta | 6 |
| CU-04.04 Modificar un servicio (1a, camino principal) | alta | 9 |
| CU-04.05 Repartir una reserva entre servicios | alta | 8 |
| CU-04.06 Asignar vehículo y chofer a un servicio (1a) | alta | 8 |
| CU-04.07 Tercerizar un servicio | alta | 7 |
| CU-04.08 Cancelar un servicio | alta | 6 |
| CU-04.09 Publicar el día (1a) | alta | 7 |
| CU-04.10 Publicar o revertir los cambios (1a, camino principal) | alta | 12 |
| CU-09.01 Exportar la hoja de ruta (1a) | alta | 3 |
| CU-09.02 Exportar la agenda del día (1a) | alta | 3 |
| CU-09.03 Exportar la agenda de un chofer (1a) | alta | 4 |
| CU-09.04 Exportar los servicios tercerizados a un proveedor | alta | 3 |
| CU-09.05 Exportar la lista de pasajeros para la frontera | media | 3 |
| CU-10.01 Dar un aviso | alta | 4 |
| CU-10.02 Ver los avisos | alta | 3 |
| CU-10.03 Ver el registro de cambios | media | 3 |
| CU-10.04 Configurar los parámetros | alta | 4 |
| CU-10.05 Ejecutar las tareas automáticas | alta | 3 |
| **Total** | | **190** |

La parte 1a suma 87 puntos con todas sus extensiones. Su camino principal se estima en
un 40 %, unos 35 puntos. Con la base técnica, la parte 1a lleva unos 56 puntos (168
horas), y con el margen, unas 220 horas.

## Entrega 2, seguimiento de la flota

| Caso de uso | Prioridad | Puntos |
|---|---|---|
| CU-01.09 Gestionar tablets | alta | 3 |
| CU-01.10 Asociar una tablet a un vehículo | alta | 2 |
| CU-01.11 Elegir el PIN | alta | 8 |
| CU-01.12 Cambiar el PIN | alta | 6 |
| CU-01.13 Restablecer el PIN de un chofer | alta | 2 |
| CU-01.14 Tomar turno | alta | 14 |
| CU-01.15 Cerrar el turno | alta | 6 |
| CU-01.16 Cerrar los turnos abiertos | alta | 6 |
| CU-05.13 Sincronizar la tablet | alta | 14 |
| CU-06.01 Registrar la posición del vehículo | alta | 3 |
| CU-06.02 Ver el mapa de la flota | alta | 2 |
| CU-06.03 Consultar un recorrido | alta | 4 |
| **Total** | | **70** |

## Entrega 3, app del chofer

| Caso de uso | Prioridad | Puntos |
|---|---|---|
| CU-01.17 Avisar los servicios sin finalizar al terminar la jornada | media | 2 |
| CU-04.11 Consultar la recepción de cada versión | alta | 3 |
| CU-04.12 Consultar los hechos de un servicio | alta | 5 |
| CU-04.13 Registrar un hecho en lugar del chofer | alta | 6 |
| CU-05.01 Ver la hoja de ruta | alta | 12 |
| CU-05.02 Confirmar una versión | alta | 8 |
| CU-05.03 Ver el servicio iniciado | alta | 9 |
| CU-05.04 Detectar la llegada a una parada | alta | 8 |
| CU-05.05 Registrar la llegada a una parada | alta | 6 |
| CU-05.06 Registrar la búsqueda de los pasajeros | alta | 8 |
| CU-05.07 Registrar la entrega de los pasajeros | alta | 6 |
| CU-05.09 Registrar una incidencia | media | 4 |
| CU-05.10 Anular un hecho | alta | 8 |
| CU-05.11 Abrir la navegación a la próxima parada | media | 4 |
| CU-05.12 Llamar al contacto de una reserva | media | 4 |
| CU-05.14 Borrar los datos de los días terminados | alta | 6 |
| CU-06.04 Vigilar los servicios del día | alta | 7 |
| **Total** | | **106** |

## Entrega 4, control

| Caso de uso | Prioridad | Puntos |
|---|---|---|
| CU-06.05 Reducir los recorridos antiguos | alta | 2 |
| CU-08.01 Consultar el trabajo de los choferes | alta | 4 |
| CU-08.02 Consultar el uso de los vehículos | alta | 3 |
| CU-08.03 Registrar el odómetro de un vehículo | baja | 2 |
| CU-09.06 Consultar las estadísticas de un período | alta | 5 |
| CU-09.07 Exportar un listado o una estadística | media | 2 |
| **Total** | | **18** |

## Resumen

| Bloque | Puntos | Horas | Con margen |
|---|---|---|---|
| Fase 2, base técnica | 21 | 63 | 82 |
| Entrega 1, oficina | 190 | 570 | 741 |
| Fase 3, prueba de la tablet | 17 | 51 | 71 |
| Entrega 2, seguimiento | 70 | 210 | 294 |
| Entrega 3, app del chofer | 106 | 318 | 445 |
| Entrega 4, control | 18 | 54 | 70 |
| Fase 5, puesta en marcha | 9 | 27 | 35 |
| **Total** | **431** | **1.293** | **1.738** |

Las fases 2 y 5 y las entregas 1 y 4 llevan 30 % de margen. La fase 3 y las entregas 2 y
3 llevan 40 %, porque corren en la tablet.

## Orden de recorte

Si el tiempo de una entrega no alcanza, se posterga primero lo de prioridad baja y
después lo de prioridad media de esa entrega, en este orden. Lo de prioridad alta no se
posterga, salvo CU-03.06, que solo existe con CU-03.05.

- **Entrega 1.**
  1. CU-01.05 Gestionar las sesiones abiertas y CU-03.07 Copiar una reserva.
  2. CU-10.03 Ver el registro de cambios. El registro se guarda igual (R9).
  3. CU-09.05 Exportar la lista de pasajeros para la frontera.
  4. CU-03.05 Crear una reserva recurrente, junto con CU-03.06.
- **Entrega 3.**
  1. CU-05.11 Abrir la navegación y CU-05.12 Llamar al contacto.
- **Entrega 4.**
  1. CU-08.03 Registrar el odómetro de un vehículo.
  2. CU-09.07 Exportar un listado o una estadística.

CU-05.09 y CU-01.17 son de prioridad media y no se recortan: otros casos de prioridad
alta usan sus reglas. La entrega 2 no tiene casos de prioridad baja ni media.

## Dependencias

- La fase 2 necesita la fase 0 terminada (servidor, dominio y VPN).
- La entrega 1 no necesita tablets.
- La fase 3 necesita una tablet comprada (paso 3.1). Corre en paralelo con la entrega
  1a, sin tocar el servidor.
- La entrega 2 necesita la fase 3: la prueba de campo confirma el GPS y Capacitor antes
  de construir encima.
- La entrega 3 necesita la entrega 2 (turno, sincronización y posición en la tablet).
- La entrega 4 necesita la 3 (hechos, turnos y kilómetros).

## Cronograma

| Bloque | Fecha |
|---|---|
| Fase 2 y entrega 1a | Enero de 2027 |
| Entrega 1b | Se fecha al cerrar la 1a, con la velocidad medida |
| Fase 3, entregas 2 a 4 y fase 5 | Ídem |

La parte 1a pide unas 31 horas por semana para llegar a fines de enero de 2027.

Los puntos están estimados en horas de trabajo a mano. Con agentes que escriben código y
pruebas, el ritmo real puede ser más alto, sobre todo en altas, bajas y modificaciones,
exportaciones y consultas. La revisión y la prueba en la calle no se aceleran igual. La
velocidad real se mide al cerrar la 1a. Hasta entonces no se compromete ninguna fecha
más allá de la 1a.
