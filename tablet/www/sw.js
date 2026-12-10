// Guarda las pantallas para abrir la webapp instalada sin señal.
const CACHE = "prototipo-v1";
const ARCHIVOS = ["./", "index.html", "app.js", "vendor/alpine.min.js", "manifest.json"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(ARCHIVOS)));
});

self.addEventListener("fetch", (e) => {
  e.respondWith(caches.match(e.request).then((r) => r || fetch(e.request)));
});
