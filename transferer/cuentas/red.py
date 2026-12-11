"""Dirección del cliente y red privada (R25, R26, ADR 0010)."""

import ipaddress

from django.conf import settings


def _en(direccion, redes):
    try:
        ip = ipaddress.ip_address(direccion)
    except ValueError:
        return False
    return any(ip in ipaddress.ip_network(red.strip(), strict=False) for red in redes)


def ip_del_cliente(request):
    """La dirección real. X-Forwarded-For cuenta solo si llega de un proxy confiable.

    Se recorre la cadena de derecha a izquierda y se toma la primera dirección que no es
    de un proxy confiable: las de la izquierda las puede inventar el cliente.
    """
    remota = request.META.get("REMOTE_ADDR", "")
    if not _en(remota, settings.PROXIES_CONFIABLES):
        return remota
    cadena = [
        d.strip() for d in request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")
    ]
    for direccion in reversed([d for d in cadena if d]):
        if not _en(direccion, settings.PROXIES_CONFIABLES):
            return direccion
    return remota


def desde_red_privada(request):
    return _en(ip_del_cliente(request), settings.RED_PRIVADA)
