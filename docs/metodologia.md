# Metodología de desarrollo

Transferer se desarrolla de forma iterativa e incremental, en espiral, con prácticas
ágiles adaptadas a una sola persona que diseña, programa, despliega y mantiene el sistema.

## Resumen de la metodología elegida

Se adopta un desarrollo iterativo e incremental en espiral, cercano a un RUP ágil con un
tablero Kanban liviano: cada vuelta suma módulos y funciones, desde lo básico hacia lo
específico. Trabajo dividido en tareas pequeñas, entregas parciales que funcionan,
integración continua y revisión sistemática antes de integrar cada cambio.

Los casos de uso se elaboran, revisan y corrigen de forma iterativa, contrastando su
coherencia con los requisitos funcionales y no funcionales y con las restricciones de la
especificación. Una vez validados con el comitente y la manager, junto con el diagrama
entidad-relación y los diagramas de estados, constituyen la fuente de verdad que guía la
implementación. Durante el desarrollo se contrastan con el código al terminar cada caso de
uso y al cerrar cada entrega, para detectar diferencias, errores o riesgos. Cada
diferencia se resuelve con una decisión explícita, ajustando la documentación o el código
según corresponda.

Los elementos centrales son:

- **Alcance por entregas:** el sistema se construye en cuatro entregas que funcionan de
  punta a punta (oficina, seguimiento de la flota, app del chofer y control). Cada entrega
  tiene un margen sobre el mínimo necesario y un orden de recorte, que se definen en la
  planificación (paso 1.6) para decidir qué se posterga si falta tiempo.
- **Vertical slicing:** cada tarea atraviesa modelo, lógica, interfaz y pruebas, y deja
  una funcionalidad completa y usable. Cada tajada sigue el mismo ciclo: primero las
  pruebas, escritas desde el caso de uso; después el código, hasta que pasen; la
  integración continua en verde; una sola revisión por tema al final, la que corresponde
  al caso; y la revisión del diff antes de integrar.
- **Estimación y orden de trabajo:** las tareas se estiman en puntos (1 punto equivale a 3
  horas) y se ordenan en las siete fases del plan: cimientos, análisis y diseño, base
  técnica común, prueba de riesgo de la tablet, desarrollo por entregas, puesta en marcha
  y operación. Las dependencias entre tareas se anotan en la planificación.
- **Riesgo primero:** lo que puede invalidar el diseño se prueba antes de construir
  encima. El caso principal es la tablet. En la prueba de campo (paso 3.3), una unidad y
  un prototipo mínimo recorren un turno completo a Tolhuin. Se miden los huecos y la
  precisión del GPS con la pantalla apagada, la detección de llegadas, el mapa sin
  conexión, los apagados y reinicios, la lectura al sol y el frío. Todo eso se prueba
  antes de comprar el resto y de programar la app del chofer.
- **Contratos entre módulos:** cada módulo ofrece funciones públicas y no consulta las
  tablas de otro. Las dependencias van en una sola dirección y se verifican
  automáticamente en cada cambio.
- **Flujo de trabajo:** commits pequeños y la rama principal protegida contra borrados y
  reescrituras. Desde la calidad automática (paso 2.2), cada cambio entra por una rama y
  un pull request, y la rama principal exige que las pruebas pasen. Un error integrado se
  corrige con un commit nuevo, nunca reescribiendo la historia.
- **Definición de terminado:** un caso de uso está terminado cuando funciona en Docker,
  cada regla de negocio que toca tiene su prueba automática, la integración continua pasa
  en verde, las revisiones por tema no encuentran violaciones, su recorrido se probó con
  los datos de demostración y la documentación quedó al día. Si el caso se usa en la
  tablet, además pasa la prueba en tablet real, sin señal y con un apagado a mitad del
  recorrido.
- **Verificación en capas:** análisis de estilo y pruebas de lo modificado en cada commit;
  la suite completa en GitHub Actions (Ruff, djLint, pre-commit, pytest con PostGIS y
  cobertura, y el control de dependencias entre módulos); una revisión por tema al final
  de cada tajada (dominio, seguridad, privacidad, funcionamiento sin conexión o uso en el
  vehículo, según el caso); una prueba
  manual del recorrido con cuentas de demostración que se cargan con un único comando
  reproducible; y, para la app del chofer, la prueba en tablet real.
- **Documentación mínima durante el desarrollo:** desde la fase 2, la documentación de
  análisis y diseño queda congelada. Solo cambia cuando el código descubre que estaba
  mal, con un cambio chico en el mismo pull request. Lo que falte documentar se escribe
  mínimo y se amplía al cerrar la entrega. Los casos límite nuevos siguen el criterio de
  alcance: lo raro se registra y lo corrige la manager.
- **Trabajo en paralelo:** hasta tres tareas a la vez, cada una en su propia rama y su
  propio worktree de git, elegidas para no pisarse según las capas de los módulos
  (ADR 0003).
- **Ajuste continuo:** al cerrar cada entrega se contrastan el código y la documentación.
  Las diferencias se resuelven con una decisión explícita, las decisiones técnicas quedan
  registradas como ADR y el avance se anota en `docs/4-planificacion/iteraciones.md`.
- **Despliegue en un servidor propio:** desde la base técnica (paso 2.5), la aplicación
  corre en un servidor virtual con Docker Compose (PostgreSQL con PostGIS, la aplicación
  Django con Gunicorn y Caddy). La intención es usar el mismo Compose que en desarrollo,
  más un archivo de producción con lo que cambia. La decisión queda en el ADR del stack
  (paso 1.4). Cada cambio integrado se publica con un procedimiento corto y repetible, y
  todo cambio en el servidor se registra en `infra/servidor/bitacora.md`, sin secretos,
  para poder reconstruirlo desde cero.

## Adecuación de la metodología

### Al proyecto

Transferer reemplaza una planilla que hoy sostiene la operación diaria de una empresa
real. Tiene reglas de negocio que dependen unas de otras (reservas, servicios,
publicaciones, hechos del servicio, cobros), una app que tiene que funcionar sin señal en
rutas de Tierra del Fuego, seguimiento GPS y datos sensibles (documentos de pasajeros,
recorridos de los choferes, montos). Esto condiciona la metodología de cinco maneras:

- **Validación con quien usa el sistema:** los casos de uso se revisan con el comitente y
  la manager antes de programarlos. Durante la puesta en marcha, la operación sigue un
  tiempo en paralelo con la planilla, así la adopción no depende de que todo funcione
  desde el primer día. La exportación a la planilla queda siempre (R12).
- **Sin conexión desde el diseño:** cada caso de uso del chofer indica qué pasa sin señal
  y qué pasa si la tablet se apaga. La prueba en tablet real forma parte de la definición
  de terminado.
- **Reglas que no se rompen:** las restricciones de la especificación (lo registrado no se
  borra, todo monto lleva su moneda, de la posición solo sale la llegada, entre otras) se
  verifican con pruebas automáticas. Cuando se puede, además las garantiza
  la base de datos, como en el caso de lo registrado (R9).
- **Privacidad desde el diseño:** el rastreo funciona solo durante el turno. Después de
  doce meses, cada recorrido se reduce a la posición inicial y final de cada turno y de
  cada servicio, más una cada 5 minutos, y los kilómetros se conservan. La tablet muestra
  montos solo a quien tiene que cobrar y, al cerrar el turno, no deja en pantalla
  información del chofer anterior. La tablet borra los nombres de referencia y los datos
  de pasajeros y contactos de los días terminados. Esas reglas se verifican con pruebas
  automáticas.
- **Servidor chico y expuesto:** la aplicación web de la manager y el dueño queda en
  internet con verificación en dos pasos. Las tablets, la administración, la base de datos
  y el acceso SSH viven dentro de una red privada. Las copias se cifran antes de salir del
  servidor, y la restauración se ensaya al prepararlas (paso 0.8), al activarlas (paso
  2.5) y antes de la salida a producción (paso 5.5).

### A trabajar en solitario

Una sola persona hace todo, sin fechas comprometidas ni horas semanales fijas. Por eso la
metodología se mantiene liviana: no hay roles formales, reuniones ni pull requests
revisados por otra persona. Lo que en un equipo resuelve la revisión entre pares se cubre
de otras formas:

- **Controles automáticos obligatorios:** desde el paso 2.2, la integración continua y la
  protección de la rama principal impiden integrar algo que no pasa las pruebas.
- **Revisiones por tema con listas de control:** al final de cada tajada, el cambio se
  revisa contra las restricciones del tema que le corresponde (dominio, seguridad,
  privacidad, funcionamiento sin conexión o uso en el vehículo).
- **Memoria escrita:** como no hay con quién recordar por qué se decidió algo, cada
  decisión técnica queda en un ADR y cada cambio del servidor en la bitácora.

Las estimaciones en puntos son orientativas. Sirven para ordenar el trabajo y decidir el
alcance de cada entrega. Los plazos del cronograma son tentativos.
