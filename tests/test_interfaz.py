import json

import pytest
from django.contrib.staticfiles import finders
from django.template.loader import render_to_string
from django.urls import reverse

BIBLIOTECAS = [
    "vendor/htmx/htmx.min.js",
    "vendor/alpine/alpine.min.js",
    "vendor/maplibre/maplibre-gl.mjs",
    "vendor/maplibre/maplibre-gl-worker.mjs",
    "vendor/maplibre/maplibre-gl.css",
    "vendor/fuentes/overpass/overpass-latin.woff2",
    "vendor/fuentes/overpass-mono/overpass-mono-latin.woff2",
]

MUESTRARIO = ["muestrario/despacho.html", "muestrario/servicio-iniciado.html"]


@pytest.mark.parametrize("archivo", BIBLIOTECAS)
def test_las_bibliotecas_estan_en_el_repositorio(archivo):
    assert finders.find(archivo)


def test_la_base_carga_htmx_alpine_y_los_estilos(client):
    html = client.get(reverse("account_login")).content.decode()
    assert "vendor/htmx/htmx.min.js" in html
    assert "vendor/alpine/alpine.min.js" in html
    assert "css/app.css" in html
    assert reverse("manifiesto") in html


def test_el_manifiesto_permite_instalar_la_webapp(client):
    respuesta = client.get(reverse("manifiesto"))
    assert respuesta["Content-Type"] == "application/manifest+json"
    manifiesto = json.loads(respuesta.content)
    assert manifiesto["display"] == "standalone"
    tamanos = {icono["sizes"] for icono in manifiesto["icons"]}
    assert {"192x192", "512x512"} <= tamanos
    for icono in manifiesto["icons"]:
        assert finders.find(icono["src"].removeprefix("/static/"))


def test_el_service_worker_se_sirve_en_la_raiz_sin_cache(client):
    respuesta = client.get("/sw.js")
    assert respuesta.status_code == 200
    assert respuesta["Content-Type"].startswith("text/javascript")
    assert "no-cache" in respuesta["Cache-Control"]
    assert reverse("sin_conexion") in respuesta.content.decode()


def test_la_pagina_sin_conexion(client):
    assert client.get(reverse("sin_conexion")).status_code == 200


@pytest.mark.parametrize("plantilla", MUESTRARIO)
def test_el_muestrario_se_arma(plantilla):
    assert "Muestrario" in render_to_string(plantilla)
