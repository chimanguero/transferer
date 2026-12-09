# Introducción

Este documento describe Transferer, un sistema de gestión operativa para empresas chicas
de traslados de pasajeros. Su primera instalación es una empresa de traslados turísticos
con base en Ushuaia (Tierra del Fuego, Argentina), que opera dentro de la ciudad y hacia
Tolhuin, Río Grande y Punta Arenas (Chile).

Hoy esa operación se coordina con planillas de cálculo que la manager arma y reparte al
final de cada día, y con mensajes y llamadas cuando algo cambia. Transferer reemplaza ese
circuito por tres piezas que trabajan juntas: un despacho para la manager, una
aplicación en una tablet fija en cada vehículo para el chofer, y un mapa con la posición
de la flota en tiempo real.

El sistema está pensado para una escala concreta: 6 choferes, 6 vehículos (2 buses, 2
minibuses y 2 vans), una manager y entre 30 y 60 reservas por día en temporada alta. Con
ese volumen los datos son pocos. Lo que define el diseño son tres condiciones del lugar y
del negocio: la conectividad intermitente en las rutas de Tierra del Fuego, los cambios de
último momento propios del turismo (vuelos demorados, cruceros, pasajeros que no se
presentan) y que una sola persona desarrolla y mantiene el sistema.

El desarrollo es independiente y el código es libre. El autor instala el sistema para la
empresa, lo pone en marcha y lo mantiene actualizado.

---

## Nombre del sistema

El sistema se llama Transferer.

## El problema

La operación diaria se apoya hoy en una planilla que se emite al cerrar el día. Ese método
tiene cuatro limitaciones:

- **La planilla envejece apenas se imprime.** Un vuelo demorado, una reserva nueva a
  última hora o un chofer enfermo obligan a avisar uno por uno por teléfono o mensajería.
  No hay forma de saber si cada chofer recibió el cambio, ni cuál es la versión vigente de
  su día.
- **No se sabe qué pasó hasta que el chofer vuelve.** Si el pasajero subió, si no se
  presentó, si se cobró y cuánto, todo se reconstruye después, de memoria o con papeles.
  Los errores de cobro se descubren tarde.
- **Decidir si se acepta un pedido es cálculo mental.** Para saber si hay un vehículo y un
  chofer libres en una franja horaria hay que recorrer la planilla y la cabeza de la
  manager. Lo mismo para decidir cuándo conviene tercerizar un servicio a otra empresa.
- **No se sabe dónde está cada vehículo.** Para responder "¿ya salió?", "¿cuánto le
  falta?" o "¿quién está más cerca?", la única herramienta es llamar al chofer mientras
  maneja.

Además, la información queda dispersa. Lo que se cobró, los kilómetros de cada vehículo y
las horas de cada chofer no se acumulan en ningún lado de forma confiable.

## Para qué sirve el sistema

Transferer cumple cinco funciones.

**Planifica.** Muestra a la manager un calendario de reservas y servicios con la
disponibilidad real de vehículos y choferes, para decidir antes de aceptar un pedido.
Permite agrupar varias reservas en un mismo viaje, repartir un grupo grande en varios
vehículos, tercerizar lo que la flota propia no cubre y publicar el día.

**Comunica.** Cada vez que la manager publica el día, genera una versión numerada de la
hoja de ruta que llega a la tablet de cada vehículo. El chofer ve qué cambió respecto de
la versión anterior, y la manager ve qué tablet ya recibió la última versión. Los cambios
posteriores se publican uno por uno y le llegan al chofer de cada servicio afectado.

**Registra lo que pasa en la calle.** El chofer marca en la tablet los hechos del viaje
(subieron los pasajeros, no se presentaron, entregó, cobró)
con un toque, aunque no haya señal. Lo registrado se sube solo cuando vuelve la conexión,
y el estado de cada servicio se deriva de esos hechos.

**Sigue a la flota.** Durante el turno, la tablet registra la posición del vehículo. La
manager ve en un mapa dónde está cada uno y desde cuándo no reporta, consulta el recorrido
y los kilómetros, y recibe avisos simples (un vehículo que no llegó a una parada a
horario, un vehículo detenido más de lo esperado). La tablet detecta sola la llegada a
cada parada.

**Ordena la plata y la información.** Lleva los cobros, incluidos los pagos parciales y en
distintas monedas, lo pendiente de cada reserva y las estadísticas de la operación.
Mantiene además la exportación de la hoja de ruta a planilla (PDF y Excel) y las agendas
de los choferes. La agenda del chofer es el respaldo cuando falla una tablet en la ruta
(R12, CU-09.03).

## A quiénes está dirigido

A empresas chicas de traslados de pasajeros, con una flota de pocos vehículos, una persona
que arma la operación y choferes que trabajan en la calle, con frecuencia lejos de la
señal de celular. La primera instalación es una empresa de traslados turísticos de Ushuaia
que trabaja con agencias, hoteles, cruceros y pasajeros particulares.

Los usuarios directos son la manager, que usa el sistema desde una computadora en la
oficina; los choferes, que lo usan desde la tablet del vehículo; y el dueño de la empresa,
que consulta toda la operación sin modificarla. Los perfiles se describen en
`03-descripcion-general.md`.

## Plataforma

Transferer es una sola aplicación web, escrita una vez, que se usa de dos formas:

- **Desde el navegador**, para la manager, el dueño y la administración, en la computadora
  o en el celular. Se puede instalar desde el mismo navegador como una aplicación más, con
  su ícono, y se actualiza sola. Recibe las notificaciones push.
- **Empaquetada como aplicación Android**, para el chofer, en una tablet fija en cada
  vehículo, alimentada por el vehículo y con chip de datos móviles. El empaquetado
  (Capacitor) permite registrar el GPS con la pantalla apagada o la aplicación en segundo
  plano, y abrir la aplicación sola al encender la tablet, dos cosas que el navegador no
  permite. Funciona sin conexión. Lee siempre de un almacenamiento local en la tablet y
  sincroniza con el servidor en segundo plano cuando hay señal.

La aplicación de la tablet no se distribuye por tiendas. La parte web, que concentra casi
todos los cambios, se actualiza sola desde el servidor propio. El envoltorio nativo, que
cambia pocas veces por año, se actualiza con una aplicación libre (Obtainium) instalada
en cada tablet, que lee las versiones publicadas en GitHub. El administrador confirma la
instalación con un toque (ADR 0008).

## Integración con otros sistemas

- **Mapas de terceros para navegar.** Junto a cada lugar, la aplicación del chofer ofrece
  abrir la navegación en la aplicación de mapas de la tablet (Google Maps u otra). Es solo
  un enlace hacia afuera y no se lee ni se escribe nada de vuelta.
- **OpenStreetMap.** Los mapas de la flota y de la tablet usan datos de OpenStreetMap, con
  teselas propias generadas para la zona de operación, que la tablet guarda para usar sin
  conexión. No dependen de los servidores de OpenStreetMap.
- **Facturación electrónica (ARCA).** Fuera del alcance de la primera versión. El modelo
  guarda desde el inicio los datos fiscales de los clientes (documento y condición frente
  al IVA) para no tener que migrar datos el día que se agregue.
- **Planillas.** Exportación de la hoja de ruta y de reportes a PDF y Excel.
- **Cotizaciones del Banco Central (BCRA).** El sistema guarda cada mañana, de la API
  pública de Estadísticas Cambiarias del BCRA, la cotización oficial de las monedas que
  usa la operación (dólar y peso chileno, en pesos argentinos). Sirve para saber cuánto
  cubre un cobro hecho en otra moneda. Los fines de semana y feriados sigue vigente la
  última publicada. Las cotizaciones entre monedas sin pesos argentinos las carga la
  manager (ADR 0018).
- **Notificaciones push (Web Push).** Los avisos le llegan a la manager también como
  notificación en su celular, a través de la aplicación web instalada, sin aplicaciones
  extra. Se usa el estándar Web Push. El mensaje viaja cifrado de punta a punta por el
  servicio de notificaciones del navegador (Google, en Android), que lo transporta pero no
  puede leerlo. No tiene costo. Las notificaciones no llevan montos, datos de pasajeros,
  contactos ni posición.
