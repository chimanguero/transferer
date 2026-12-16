// Webapp instalable: el service worker muestra una página propia cuando no hay conexión.
if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/sw.js");
}

// Notificaciones de los avisos (ADR 0011): cada celular las activa y las desactiva.
function claveVapid(base64) {
  const relleno = "=".repeat((4 - (base64.length % 4)) % 4);
  const texto = atob((base64 + relleno).replace(/-/g, "+").replace(/_/g, "/"));
  return Uint8Array.from(texto, (c) => c.charCodeAt(0));
}

function csrf() {
  const encabezados = document.body.getAttribute("hx-headers");
  return encabezados ? JSON.parse(encabezados)["X-CSRFToken"] : "";
}

async function enviarSuscripcion(url, datos) {
  const respuesta = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-CSRFToken": csrf() },
    body: JSON.stringify(datos),
  });
  if (!respuesta.ok) throw new Error("No se guardó");
}

document.addEventListener("DOMContentLoaded", () => {
  const panel = document.querySelector("[data-notificaciones]");
  if (!panel) return;
  const estado = panel.querySelector("[data-estado]");
  if (!("serviceWorker" in navigator) || !("PushManager" in window)) {
    estado.textContent = "Este navegador no recibe notificaciones.";
    return;
  }
  panel.querySelector("[data-activar]").addEventListener("click", async () => {
    try {
      if ((await Notification.requestPermission()) !== "granted") {
        estado.textContent = "El navegador no dio permiso para las notificaciones.";
        return;
      }
      const registro = await navigator.serviceWorker.ready;
      const suscripcion = await registro.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: claveVapid(panel.dataset.vapid),
      });
      await enviarSuscripcion(panel.dataset.url, suscripcion.toJSON());
      estado.textContent = "Notificaciones activadas en este celular.";
    } catch {
      estado.textContent = "No se pudieron activar. Probá de nuevo.";
    }
  });
  panel.querySelector("[data-desactivar]").addEventListener("click", async () => {
    try {
      const registro = await navigator.serviceWorker.ready;
      const suscripcion = await registro.pushManager.getSubscription();
      if (suscripcion) {
        await enviarSuscripcion(panel.dataset.url, { endpoint: suscripcion.endpoint, activar: false });
        await suscripcion.unsubscribe();
      }
      estado.textContent = "Notificaciones desactivadas en este celular.";
    } catch {
      estado.textContent = "No se pudieron desactivar. Probá de nuevo.";
    }
  });
});
