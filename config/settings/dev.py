from .base import *  # noqa: F403
from .base import env

DEBUG = True
SECRET_KEY = env("DJANGO_SECRET_KEY", "solo-para-desarrollo")
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

# Llaves de acceso por http://localhost (ADR 0021)
MFA_WEBAUTHN_ALLOW_INSECURE_ORIGIN = True
# En desarrollo la red de Docker cuenta como privada, para probar el panel
RED_PRIVADA = env("RED_PRIVADA", "10.8.0.0/24,127.0.0.0/8,172.16.0.0/12").split(",")

# En desarrollo, los correos se muestran en la consola
MAILERS = {"default": {"BACKEND": "django.core.mail.backends.console.EmailBackend"}}
