# Bibliotecas incluidas

Se incluyen en el repositorio para no depender de un CDN (ADR 0002). Dependabot no las
ve: se actualizan a mano, bajando el paquete de npm y copiando los archivos de `dist/`.

| Biblioteca | Versión | Licencia | Archivos |
|---|---|---|---|
| htmx | 2.0.11 | 0BSD (`htmx/LICENSE`) | `htmx.min.js` |
| Alpine.js | 3.17.6 | MIT | `cdn.min.js`, renombrado `alpine.min.js` |
| MapLibre GL JS | 6.22.0 | BSD-3-Clause (`maplibre/LICENSE.txt`) | `maplibre-gl.mjs`, `maplibre-gl-worker.mjs`, `maplibre-gl.css` |
| Overpass | Google Fonts | OFL 1.1 (`fuentes/overpass/OFL.txt`) | `overpass-latin.woff2`, `overpass-latin-ext.woff2` |
| Overpass Mono | Google Fonts | OFL 1.1 (`fuentes/overpass-mono/OFL.txt`) | `overpass-mono-latin.woff2`, `overpass-mono-latin-ext.woff2` |

MapLibre se publica como módulo ES y carga su worker desde la misma carpeta.

Las fuentes son variables: un archivo por juego de caracteres sirve todos los pesos.
