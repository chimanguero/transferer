---
name: Transferer
description: Despacho y tablet de a bordo que hablan el idioma de la señalización vial.
colors:
  ruta: "#0b6b45"
  ruta-oscuro: "#07502f"
  ruta-claro: "#e1efe7"
  ruta-filete: "#cfe5da"
  chapa: "#ffffff"
  tinta: "#111614"
  tinta-suave: "#47524d"
  banquina: "#e9eeec"
  linea: "#cdd6d2"
  rombo: "#f2b705"
  rombo-claro: "#fff4cc"
  asfalto: "#0c0f0e"
  asfalto-claro: "#1b201e"
  reflectivo: "#f4f6f5"
typography:
  cartel:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "3rem"
    fontWeight: 800
    lineHeight: 1.25
    letterSpacing: "-0.025em"
  titulo:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 800
    lineHeight: 1.333
    letterSpacing: "-0.025em"
  seccion:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 800
    lineHeight: 1.5
  cuerpo:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.5
  cuerpo-tablet:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 400
    lineHeight: 1.4
  etiqueta:
    fontFamily: "Overpass, system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 700
    lineHeight: 1.333
  hora:
    fontFamily: "Overpass Mono, ui-monospace, monospace"
    fontSize: "1rem"
    fontWeight: 700
    lineHeight: 1.5
    fontFeature: "tnum"
rounded:
  estado: "0.25rem"
  boton: "0.375rem"
  panel: "0.5rem"
  placa: "0.75rem"
  mojon: "0.6rem 0.6rem 0.2rem 0.2rem"
spacing:
  celda-y: "0.75rem"
  celda-x: "1rem"
  tablet: "1.25rem"
  pagina: "1.5rem"
  franja: "72px"
  toque: "96px"
components:
  franja:
    backgroundColor: "{colors.ruta}"
    textColor: "{colors.chapa}"
    height: "{spacing.franja}"
  placa:
    backgroundColor: "{colors.ruta}"
    textColor: "{colors.chapa}"
    rounded: "{rounded.placa}"
  mojon:
    backgroundColor: "{colors.chapa}"
    textColor: "{colors.tinta}"
    typography: "{typography.hora}"
    rounded: "{rounded.mojon}"
    width: "4.25rem"
  mojon-actual:
    backgroundColor: "{colors.ruta}"
    textColor: "{colors.chapa}"
    rounded: "{rounded.mojon}"
  boton-publicar:
    backgroundColor: "{colors.chapa}"
    textColor: "{colors.ruta}"
    rounded: "{rounded.boton}"
    padding: "10px 16px 8px"
  boton-publicar-hover:
    backgroundColor: "{colors.ruta-claro}"
  boton-secundario:
    backgroundColor: "{colors.chapa}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.boton}"
    padding: "10px 16px 8px"
  boton-secundario-hover:
    backgroundColor: "{colors.banquina}"
  boton-hecho:
    backgroundColor: "{colors.ruta}"
    textColor: "{colors.chapa}"
    rounded: "{rounded.panel}"
    padding: "0 24px"
    height: "{spacing.toque}"
    width: "9rem"
  boton-hecho-hover:
    backgroundColor: "{colors.ruta-oscuro}"
  boton-hecho-secundario:
    backgroundColor: "{colors.chapa}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.panel}"
    padding: "0 24px"
    height: "{spacing.toque}"
    width: "9rem"
  boton-hecho-secundario-hover:
    backgroundColor: "{colors.banquina}"
  estado-iniciado:
    backgroundColor: "{colors.ruta}"
    textColor: "{colors.chapa}"
    typography: "{typography.etiqueta}"
    rounded: "{rounded.estado}"
    padding: "4px 8px 2px"
  estado-mirar:
    backgroundColor: "{colors.rombo}"
    textColor: "{colors.tinta}"
    typography: "{typography.etiqueta}"
    rounded: "{rounded.estado}"
    padding: "4px 8px 2px"
  estado-finalizado:
    backgroundColor: "{colors.banquina}"
    textColor: "{colors.tinta}"
    typography: "{typography.etiqueta}"
    rounded: "{rounded.estado}"
    padding: "4px 8px 2px"
  fila-en-curso:
    backgroundColor: "{colors.ruta-claro}"
  fila-mirar:
    backgroundColor: "{colors.rombo-claro}"
  panel:
    backgroundColor: "{colors.chapa}"
    rounded: "{rounded.panel}"
---

# Design System: Transferer

## Overview

**Creative North Star: "El cartel de ruta"**

Transferer habla el idioma de la ruta. La manager y los choferes leen señales viales todos
los días, y esas señales ya resuelven lo que la pantalla necesita: leerse de lejos, de un
vistazo y con mala luz. El verde de cartel, el blanco de chapa con su filete interior, el
amarillo del rombo de advertencia y el mojón con la hora son el material de todo el
sistema. La letra es Overpass, heredera de la tipografía de las rutas.

El despacho se lee como la planilla de siempre, en orden de hora, con los problemas
marcados en amarillo y lo que está en curso en verde. La tablet muestra la próxima parada
como un cartel grande, con un botón grande por hecho. De noche, la tablet pasa a asfalto
negro con placas verdes y blanco reflectivo, como un cartel bajo los faros.

Se rechaza el panel blanco con barra lateral y azul de cualquier sistema de gestión.
Tampoco hay sombras de elevación, degradados ni íconos decorativos.

**Key Characteristics:**
- Franja verde arriba, superficies de chapa blanca sobre fondo gris verdoso.
- Cada hora de servicio es un mojón.
- El color dice estado. El verde marca lo actual y el amarillo lo que está mal.
- Números en Overpass Mono con cifras tabulares.
- Tablet con objetivos de toque de 96 px como mínimo.

## Colors

Una paleta de cartel vial: un verde, un blanco, una tinta y un amarillo que solo avisa.

### Primary
- **Verde de ruta** (#0b6b45). Franja superior, placas, el mojón de lo actual, el estado
  Iniciado, la línea Ahora y los botones de hecho de la tablet. También es el
  `theme-color` y el fondo del ícono.
- **Verde de ruta oscuro** (#07502f). Hover de los botones verdes, franja de la tablet de
  noche, texto de la novedad de un servicio en curso.
- **Verde claro** (#e1efe7). Fondo de la fila en curso y de un registro ya hecho en la
  tablet. Hover del botón Publicar cambios.
- **Filete verde** (#cfe5da). Texto secundario sobre la franja y las placas, y texto
  secundario de la tablet de noche.

### Secondary
- **Amarillo de rombo** (#f2b705). El rombo, el estado de lo que hay que mirar, el anillo
  de foco y la selección de texto.
- **Amarillo claro** (#fff4cc). Fondo de la fila que hay que mirar.

### Neutral
- **Blanco de chapa** (#ffffff). Superficies de paneles, tabla, mojones y botones.
- **Tinta** (#111614). Texto principal y bordes fuertes.
- **Tinta suave** (#47524d). Texto secundario, encabezados de tabla, filas terminadas.
- **Banquina** (#e9eeec). Fondo de la página y del estado Finalizado.
- **Línea** (#cdd6d2). Bordes de paneles y divisores.
- **Asfalto** (#0c0f0e). Fondo de la tablet de noche.
- **Asfalto claro** (#1b201e). Paneles y tarjetas de la tablet de noche.
- **Reflectivo** (#f4f6f5). Texto y bordes de la tablet de noche.

### Named Rules

**The Rombo Rule.** El amarillo marca solo lo que está mal: conflictos, servicios sin
asignar, reservas sin cubrir. Fuera de eso aparece únicamente como anillo de foco y
selección de texto. Si una pantalla tiene amarillo y nada está mal, sobra.

**The Placa Rule.** La placa verde con el filete blanco interior marca lo que está en
curso o es actual: la marca, la próxima parada, el servicio iniciado. Un servicio
publicado que todavía no arrancó lleva solo borde verde.

**The Tachado Rule.** Una línea tachada significa cancelado y nada más. Un tilde
significa visitado o registrado.

## Typography

**Fuente de texto.** Overpass, servida desde el propio proyecto (OFL), con pesos de 100 a
900. Se usa para todo el texto, en 400, 700 y 800.

**Fuente de números.** Overpass Mono, también servida desde el proyecto, de 300 a 700, con
cifras tabulares. Va solo en horas, patentes, cantidades y códigos.

### Hierarchy
- **Cartel** (800, 3rem, 1.25, -0.025em). El nombre de la próxima parada en la tablet.
- **Título** (800, 1.5rem, -0.025em). La fecha del despacho y el nombre de una reserva en
  la tablet.
- **Sección** (800, 1rem). Títulos de los paneles del despacho.
- **Cuerpo** (400, 0.9375rem, 1.5). Texto de la tabla del despacho. Lo secundario baja a
  0.875rem.
- **Cuerpo de tablet** (400, 1.25rem, 1.4). Texto base de la tablet. Nada baja de
  1.125rem.
- **Etiqueta** (700, 0.75rem). Estados y encabezados de tabla.
- **Hora** (Overpass Mono 700, tabular). Mojones, códigos y patentes.

**The Mono Rule.** Overpass Mono solo para horas, patentes, cantidades y códigos. Un
nombre, una dirección o una frase nunca van en mono.

El punto medio separa datos en una línea y lleva la utilidad `separador` (0.3em a la
derecha), porque en Overpass queda pegado a la palabra siguiente.

## Layout

**Despacho.** Franja de 72 px, una barra blanca con la fecha y el período (Día, Semana,
Mes) y debajo una grilla con 1.5rem de margen y separación. Desde 1280 px, la agenda ocupa
el espacio y a la derecha va una columna de 22rem con reservas sin cubrir y avisos. Más
angosto, la columna baja debajo de la agenda.

**Tabla compacta.** Desde 1024 px la agenda es una tabla con columnas de hora, servicio y
paradas, pax, vehículo, chofer y estado. Debajo de 1024 px quedan dos columnas, hora y
servicio, y patente, chofer, pax y estado bajan a una línea dentro de la celda del
servicio. Las celdas usan 0.75rem por 1rem.

**Agenda por chofer.** Es la vista de inicio del despacho. Una fila por chofer, con su
vehículo habitual en mono, y al final una fila de servicios sin chofer. Las horas van de
izquierda a derecha, de 6 a 22 como mínimo, en columnas de cinco minutos, y cada hora
mide al menos 6rem: lo que no entra se desplaza en horizontal. Cada servicio es un bloque
de su horario con la hora en mono, las paradas y el vehículo. Con vehículo y chofer va
en verde claro con borde verde; si le falta alguno, con borde de tinta punteado; en
conflicto, en amarillo claro con el rombo. Una fila sin servicios dice "Libre". La lista
en orden de hora es la otra vista, y el despacho recuerda la última que se usó.

**Línea Ahora.** Una línea verde de 2 px cruza la agenda entre el último servicio
empezado y el siguiente, con la etiqueta "Ahora" y la hora en mono sobre verde.

**Tablet.** Pensada para 1280x800 en horizontal. Franja de 80 px como mínimo con el
servicio en placa, la hora, la patente, el chofer y el estado de conexión. Debajo, la
grilla con 1.25rem de margen: la próxima parada y sus reservas a la izquierda, y una
columna de 24rem con las paradas en orden y lo que falta registrar.

**Objetivos de toque.** En la tablet, todo control mide al menos 96 px (unos 18 mm a
1280x800) de alto y de ancho. Los botones con texto llevan 9rem de ancho mínimo.

## Elevation & Depth

No hay sombras de elevación. La profundidad sale del tono: chapa blanca sobre banquina, y
asfalto claro sobre asfalto de noche, con bordes de 1 px en color línea.

**Shadow Vocabulary**
- **Filete de placa** (`inset 0 0 0 4px #0b6b45, inset 0 0 0 6px #ffffff`). El filete
  blanco interior de la chapa. Hace de borde y va solo en la placa.

## Shapes

Esquinas apenas curvas, como una chapa cortada. Estados con 0.25rem, botones del despacho
con 0.375rem, paneles y botones de la tablet con 0.5rem, placas con 0.75rem. El mojón
tiene la parte de arriba más redondeada que la de abajo (0.6rem arriba, 0.2rem abajo) y
borde de 2 px del color del texto.

El rombo es un cuadrado de 0.85em girado 45 grados, amarillo con borde de tinta de 2 px.

Los íconos son SVG de trazo, en línea, de 2.5 a 3 de grosor, con color heredado. Solo se
usan donde un ícono dice algo: navegar, llamar, sin señal, el tilde.

## Components

### Franja
Verde de ruta, de lado a lado, con la marca en placa. En el despacho tiene la navegación
(el actual en 800 con subrayado de 2 px, el resto en filete verde), la versión publicada y
el botón Publicar cambios a la derecha.

### Placa
Verde con el filete blanco interior. Marca lo actual: la marca, el servicio en la tablet y
la próxima parada como cartel grande, con sus botones sobre la placa.

### Mojón
La hora de un servicio o de una parada, en mono 700 sobre chapa, con 4.25rem de ancho
mínimo. El mojón de lo actual va en verde con texto blanco. En la tablet, los mojones se
alinean sobre una barra verde vertical de 6 px que dibuja la ruta.

### Rombo
Antecede al código de un servicio, a un filtro o a un título que tiene algo mal. Siempre
con una frase que explica qué está mal y qué pasa.

### Estados
- **Iniciado.** Verde lleno, texto blanco.
- **Publicado.** Borde verde de 2 px, texto verde.
- **Sin publicar.** Borde de tinta de 2 px punteado.
- **En conflicto y Sin asignar.** Amarillo lleno, texto de tinta.
- **Finalizado.** Banquina, texto de tinta. La fila entera baja a tinta suave.
- **Cancelado.** Sin fondo, tachado. El código del servicio también va tachado.

### Filas de la agenda
La fila en curso va en verde claro con el mojón verde y una línea en verde oscuro con la
última novedad. La fila que hay que mirar va en amarillo claro con el rombo y la
explicación en 700.

### Botones del despacho
- **Publicar cambios.** Chapa sobre la franja, texto verde, 700. Hover en verde claro.
- **Secundario.** Chapa con borde línea. Hover en banquina.
- **Período.** Grupo con borde línea. El elegido en tinta con texto blanco.
- **Filtro.** El elegido con borde de tinta de 2 px sobre chapa. Lleva la cantidad en
  mono.

### Botones de hecho (tablet)
Un toque por hecho, 96 px como mínimo.
- **Principal.** Verde lleno, texto blanco en 800 a 1.5rem. Hover en verde oscuro.
- **Secundario.** Chapa con borde de tinta de 2 px. De noche, asfalto con borde
  reflectivo.
- **Sobre la placa.** Chapa con texto verde, o solo borde blanco.

Un hecho registrado reemplaza los botones por el tilde, el hecho y la hora en verde, con
un botón Anular al lado. La tarjeta pasa a verde claro con borde verde de 2 px.

### Tema de noche
Se activa con `data-tema="noche"` en el contenedor de la tablet y la variante `noche:` de
Tailwind. El fondo pasa a asfalto, los paneles a asfalto claro, el texto a reflectivo, el
texto secundario a filete verde y la franja a verde oscuro. Las placas siguen verdes.

## Do's and Don'ts

### Do:
- **Do** usar el amarillo de rombo (#f2b705) solo para lo que está mal, siempre con una
  frase que lo explique.
- **Do** marcar lo actual con la placa verde (#0b6b45) y su filete blanco interior.
- **Do** escribir cada hora de servicio como mojón, en Overpass Mono 700 tabular.
- **Do** dar a cada control de la tablet 96 px de alto y de ancho como mínimo.
- **Do** probar cada pantalla de la tablet con `data-tema="noche"`.
- **Do** bajar los datos de la agenda a una línea dentro de la celda debajo de 1024 px.

### Don't:
- **Don't** usar amarillo para decorar, destacar algo bueno o marcar una novedad.
- **Don't** tachar nada que no esté cancelado, ni usar el tilde para otra cosa que un
  hecho registrado o una parada visitada.
- **Don't** poner Overpass Mono en nombres, direcciones o frases.
- **Don't** agregar sombras de elevación, degradados ni azul de sistema de gestión.
- **Don't** usar una barra lateral de navegación. La navegación va en la franja.
- **Don't** cargar fuentes de un servicio externo. Las dos viven en
  `static/vendor/fuentes`.

## Pendientes

- **Resolución de la tablet.** Falta confirmar la resolución y la densidad reales de la
  tablet de cada instalación para fijar la escala. Los 96 px equivalen a 18 mm solo si
  la tablet trabaja a 1280x800.
- **Estilo del mapa.** No está definido el estilo de MapLibre para las zonas sin señal.
- **App de la tablet.** El prototipo de `tablet/www` todavía no usa estos tokens.
