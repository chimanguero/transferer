// Webapp instalable: el service worker muestra una página propia cuando no hay conexión.
if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/sw.js");
}
