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

// Notificación de un aviso (ADR 0011). Al tocarla, abre el aviso en la webapp.
self.addEventListener("push", (evento) => {
  const datos = evento.data ? evento.data.json() : {};
  evento.waitUntil(
    self.registration.showNotification(datos.titulo || "Transferer", {
      body: datos.texto || "",
      icon: "{% static 'iconos/icono-192.png' %}",
      data: { url: datos.url || "/" },
    }),
  );
});

self.addEventListener("notificationclick", (evento) => {
  evento.notification.close();
  evento.waitUntil(self.clients.openWindow(evento.notification.data.url));
});
