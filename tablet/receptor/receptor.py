"""Receptor del prototipo de la tablet (plan, paso 3.2).

Recibe las posiciones, las agrega a posiciones.jsonl sin repetir identificadores y
muestra un resumen con los huecos. Solo para el prototipo y la prueba de campo: no
es el servidor de Transferer.

    python3 receptor.py [--host 10.8.0.1] [--puerto 8765]
"""

import argparse
import json
import statistics
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import pairwise
from pathlib import Path
from threading import Lock

ARCHIVO = Path(__file__).with_name("posiciones.jsonl")
HUECO_S = 90

recibidas = {}
candado = Lock()


def cargar():
    if ARCHIVO.exists():
        for linea in ARCHIVO.read_text().splitlines():
            p = json.loads(linea)
            recibidas[p["id"]] = p


def guardar(tablet, posiciones):
    ahora = datetime.now(UTC).isoformat()
    with candado, ARCHIVO.open("a") as f:
        for p in posiciones:
            if p["id"] in recibidas:
                continue
            p = {**p, "tablet": tablet, "hora_servidor": ahora}
            recibidas[p["id"]] = p
            f.write(json.dumps(p) + "\n")


def resumen():
    por_tablet = {}
    for p in recibidas.values():
        por_tablet.setdefault(p["tablet"], []).append(p)
    salida = {}
    for tablet, lista in por_tablet.items():
        lista.sort(key=lambda p: p["hora_tablet"])
        horas = [datetime.fromisoformat(p["hora_tablet"]) for p in lista]
        huecos = [
            {
                "desde": a.isoformat(),
                "hasta": b.isoformat(),
                "segundos": int((b - a).total_seconds()),
            }
            for a, b in pairwise(horas)
            if (b - a).total_seconds() > HUECO_S
        ]
        demoras = [
            (datetime.fromisoformat(p["hora_servidor"]) - h).total_seconds()
            for p, h in zip(lista, horas, strict=True)
        ]
        precisiones = [p["precision"] for p in lista if p.get("precision") is not None]
        precision = round(statistics.median(precisiones)) if precisiones else None
        salida[tablet] = {
            "posiciones": len(lista),
            "primera": horas[0].isoformat(),
            "ultima": horas[-1].isoformat(),
            "huecos": huecos,
            "demora_mediana_s": round(statistics.median(demoras)),
            "precision_mediana_m": precision,
        }
    return salida


class Manejador(BaseHTTPRequestHandler):
    def responder(self, codigo, cuerpo):
        datos = json.dumps(cuerpo, ensure_ascii=False, indent=2).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path != "/resumen":
            return self.responder(404, {"error": "no existe"})
        self.responder(200, resumen())

    def do_POST(self):
        if self.path != "/posiciones":
            return self.responder(404, {"error": "no existe"})
        largo = int(self.headers.get("Content-Length", 0))
        cuerpo = json.loads(self.rfile.read(largo))
        posiciones = cuerpo["posiciones"]
        guardar(cuerpo["tablet"], posiciones)
        self.responder(200, {"recibidas": [p["id"] for p in posiciones]})


if __name__ == "__main__":
    argumentos = argparse.ArgumentParser()
    argumentos.add_argument("--host", default="127.0.0.1")
    argumentos.add_argument("--puerto", type=int, default=8765)
    a = argumentos.parse_args()
    cargar()
    print(f"Escuchando en http://{a.host}:{a.puerto}")
    ThreadingHTTPServer((a.host, a.puerto), Manejador).serve_forever()
