{% load static %}// Service worker de la webapp. La webapp necesita conexión: el service worker solo
// muestra una página propia cuando no la hay. Las pantallas del chofer tienen el suyo
// (ADR 0004).
const CACHE = "transferer-1";
const SIN_CONEXION = "{% url 'sin_conexion' %}";
const ARCHIVOS = [SIN_CONEXION, "{% static 'css/app.css' %}", "{% static 'iconos/icono.svg' %}"];

self.addEventListener("install", (evento) => {
  evento.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(ARCHIVOS)));
  self.skipWaiting();
});

self.addEventListener("activate", (evento) => {
  evento.waitUntil(
    caches
      .keys()
      .then((claves) => Promise.all(claves.filter((c) => c !== CACHE).map((c) => caches.delete(c)))),
  );
  self.clients.claim();
});

self.addEventListener("fetch", (evento) => {
  if (evento.request.mode !== "navigate") return;
  evento.respondWith(fetch(evento.request).catch(() => caches.match(SIN_CONEXION)));
});
