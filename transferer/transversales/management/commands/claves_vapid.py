"""Genera el par de claves VAPID de las notificaciones (ADR 0011). Se corre una vez en
el servidor y las claves van a su .env: nunca al repositorio (R23, R24)."""

import base64

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from django.core.management.base import BaseCommand


def _b64(datos):
    return base64.urlsafe_b64encode(datos).rstrip(b"=").decode()


class Command(BaseCommand):
    help = "Genera las claves VAPID para el .env del servidor."

    def handle(self, *args, **opciones):
        privada = ec.generate_private_key(ec.SECP256R1())
        numero = privada.private_numbers().private_value.to_bytes(32, "big")
        publica = privada.public_key().public_bytes(
            serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint
        )
        self.stdout.write(f"VAPID_PUBLICA={_b64(publica)}")
        self.stdout.write(f"VAPID_PRIVADA={_b64(numero)}")
