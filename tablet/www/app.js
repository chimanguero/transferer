// Prototipo del paso 3.2: la posición cada 30 segundos, guardada en la tablet y
// subida al servidor. Empaquetado con Capacitor usa SQLite y el GPS en segundo plano;
// como webapp instalada usa el GPS del navegador y localStorage.

const INTERVALO_MS = 30_000;
const TOLERANCIA_MS = 1_000;
const LOTE = 500;

const nativo = window.Capacitor?.isNativePlatform?.() ?? false;
const plugins = window.Capacitor?.Plugins ?? {};

function almacenSqlite() {
  const S = plugins.CapacitorSQLite;
  const db = { database: "prototipo", readonly: false };
  return {
    async abrir() {
      const { result } = await S.isConnection(db);
      if (!result) {
        await S.createConnection({ ...db, version: 1, encrypted: false, mode: "no-encryption" });
      }
      await S.open(db);
      await S.execute({
        ...db,
        statements: `CREATE TABLE IF NOT EXISTS posicion (
          id TEXT PRIMARY KEY,
          hora_tablet TEXT NOT NULL,
          latitud REAL NOT NULL,
          longitud REAL NOT NULL,
          precision REAL,
          velocidad REAL,
          enviada INTEGER NOT NULL DEFAULT 0
        );`,
      });
    },
    async guardar(p) {
      await S.run({
        ...db,
        statement: `INSERT INTO posicion (id, hora_tablet, latitud, longitud, precision, velocidad)
          VALUES (?, ?, ?, ?, ?, ?)`,
        values: [p.id, p.hora_tablet, p.latitud, p.longitud, p.precision, p.velocidad],
      });
    },
    async pendientes() {
      const r = await S.query({
        ...db,
        statement: `SELECT id, hora_tablet, latitud, longitud, precision, velocidad
          FROM posicion WHERE enviada = 0 ORDER BY hora_tablet LIMIT ${LOTE}`,
        values: [],
      });
      return r.values ?? [];
    },
    async marcarEnviadas(ids) {
      if (!ids.length) return;
      await S.run({
        ...db,
        statement: `UPDATE posicion SET enviada = 1
          WHERE id IN (${ids.map(() => "?").join(", ")})`,
        values: ids,
      });
    },
    async contar() {
      const r = await S.query({
        ...db,
        statement: `SELECT COUNT(*) AS total, COALESCE(SUM(enviada = 0), 0) AS pendientes
          FROM posicion`,
        values: [],
      });
      return r.values[0];
    },
  };
}

function almacenNavegador() {
  const leer = () => JSON.parse(localStorage.getItem("posiciones") ?? "[]");
  const escribir = (lista) => localStorage.setItem("posiciones", JSON.stringify(lista));
  return {
    async abrir() {},
    async guardar(p) {
      escribir([...leer(), { ...p, enviada: 0 }]);
    },
    async pendientes() {
      return leer().filter((p) => !p.enviada).slice(0, LOTE);
    },
    async marcarEnviadas(ids) {
      const enviadas = new Set(ids);
      escribir(leer().map((p) => (enviadas.has(p.id) ? { ...p, enviada: 1 } : p)));
    },
    async contar() {
      const lista = leer();
      return { total: lista.length, pendientes: lista.filter((p) => !p.enviada).length };
    },
  };
}

const almacen = nativo ? almacenSqlite() : almacenNavegador();

// Llama a alRecibir con cada lectura del GPS. Devuelve una función que lo detiene.
async function escucharGps(alRecibir, alFallar) {
  if (nativo) {
    const BG = plugins.BackgroundGeolocation;
    const id = await BG.addWatcher(
      {
        backgroundTitle: "Transferer",
        backgroundMessage: "Registrando la posición del turno",
        requestPermissions: true,
        stale: false,
        distanceFilter: 0,
      },
      (loc, error) => {
        if (error) return alFallar(error.code ?? error.message);
        alRecibir({
          hora: loc.time ?? Date.now(),
          latitud: loc.latitude,
          longitud: loc.longitude,
          precision: loc.accuracy,
          velocidad: loc.speed,
        });
      },
    );
    return () => BG.removeWatcher({ id });
  }
  const id = navigator.geolocation.watchPosition(
    (pos) =>
      alRecibir({
        hora: pos.timestamp,
        latitud: pos.coords.latitude,
        longitud: pos.coords.longitude,
        precision: pos.coords.accuracy,
        velocidad: pos.coords.speed,
      }),
    (error) => alFallar(error.message),
    { enableHighAccuracy: true, maximumAge: 0 },
  );
  return () => navigator.geolocation.clearWatch(id);
}

document.addEventListener("alpine:init", () => {
  Alpine.data("prototipo", () => ({
    modo: nativo ? "Empaquetada (Capacitor)" : "Webapp",
    servidor: localStorage.getItem("servidor") ?? "http://10.8.0.1:8765",
    tablet: localStorage.getItem("tablet") ?? "tablet-1",
    activo: false,
    total: 0,
    pendientes: 0,
    ultimaLectura: null,
    precision: null,
    ultimoEnvio: null,
    error: "",
    detener: null,
    horaUltimaGuardada: 0,
    enviando: false,

    async init() {
      this.$watch("servidor", (v) => localStorage.setItem("servidor", v));
      this.$watch("tablet", (v) => localStorage.setItem("tablet", v));
      window.addEventListener("online", () => this.enviar());
      try {
        await almacen.abrir();
        await this.refrescar();
      } catch (e) {
        this.error = `Base local: ${e.message ?? e}`;
      }
    },

    async alternar() {
      if (this.activo) {
        await this.detener();
        this.activo = false;
        return;
      }
      this.error = "";
      this.detener = await escucharGps(
        (lectura) => this.recibir(lectura),
        (motivo) => (this.error = `GPS: ${motivo}`),
      );
      this.activo = true;
    },

    async recibir(lectura) {
      this.ultimaLectura = new Date(lectura.hora).toLocaleTimeString();
      this.precision = Math.round(lectura.precision);
      if (lectura.hora - this.horaUltimaGuardada < INTERVALO_MS - TOLERANCIA_MS) return;
      this.horaUltimaGuardada = lectura.hora;
      await almacen.guardar({
        id: crypto.randomUUID(),
        hora_tablet: new Date(lectura.hora).toISOString(),
        latitud: lectura.latitud,
        longitud: lectura.longitud,
        precision: lectura.precision,
        velocidad: lectura.velocidad,
      });
      await this.refrescar();
      await this.enviar();
    },

    // Un solo pedido por envío. El servidor devuelve los identificadores que ya tiene,
    // también los repetidos, y la tablet los marca como enviados (ADR 0007).
    async enviar() {
      if (this.enviando) return;
      this.enviando = true;
      try {
        const lote = await almacen.pendientes();
        if (!lote.length) return;
        const respuesta = await fetch(`${this.servidor}/posiciones`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ tablet: this.tablet, posiciones: lote }),
        });
        if (!respuesta.ok) throw new Error(`HTTP ${respuesta.status}`);
        const { recibidas } = await respuesta.json();
        await almacen.marcarEnviadas(recibidas);
        this.ultimoEnvio = new Date().toLocaleTimeString();
        if (this.error.startsWith("Envío")) this.error = "";
      } catch (e) {
        this.error = `Envío: ${e.message ?? e}`;
      } finally {
        this.enviando = false;
        await this.refrescar();
      }
    },

    async refrescar() {
      const { total, pendientes } = await almacen.contar();
      this.total = total;
      this.pendientes = pendientes;
    },
  }));
});

if ("serviceWorker" in navigator && !nativo) {
  navigator.serviceWorker.register("sw.js");
}
