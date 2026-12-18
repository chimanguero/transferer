"""Configuración común a desarrollo y producción (ADR 0002)."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]


def env(nombre, defecto=None):
    valor = os.environ.get(nombre, defecto)
    if valor is None:
        raise RuntimeError(f"Falta la variable de entorno {nombre}")
    return valor


INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Las plantillas de allauth que no se reemplazan lo usan (lista de llaves)
    "django.contrib.humanize",
    "django.contrib.gis",
    "django.contrib.postgres",
    # Ingreso, segundo paso y sesiones (ADR 0021)
    "allauth",
    "allauth.account",
    "allauth.mfa",
    "allauth.usersessions",
    # Módulos, de la capa más baja a la más alta (ADR 0003)
    "transferer.configuracion",
    "transferer.catalogos",
    "transferer.cuentas",
    "transferer.reservas",
    "transferer.despacho",
    "transferer.ejecucion",
    "transferer.seguimiento",
    "transferer.flota",
    "transferer.transversales",
    "transferer.reportes",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "allauth.usersessions.middleware.UserSessionsMiddleware",
    "transferer.cuentas.middleware.AccesoMiddleware",
    "transferer.transversales.middleware.RegistroMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "transferer.cuentas.context_processors.acceso",
            ],
        },
    },
]

DATABASES = {
    "default": {
        "ENGINE": "django.contrib.gis.db.backends.postgis",
        "NAME": env("POSTGRES_DB"),
        "USER": env("POSTGRES_USER"),
        "PASSWORD": env("POSTGRES_PASSWORD"),
        "HOST": env("POSTGRES_HOST", "db"),
        "PORT": env("POSTGRES_PORT", "5432"),
    }
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "cuentas.Usuario"
# Los permisos salen del rol (ADR 0021)
AUTHENTICATION_BACKENDS = ["transferer.cuentas.backends.RolBackend"]

# Contraseña simple: 8 caracteres, letras y números. Lo fuerte es el segundo paso (R23).
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 8},
    },
    {"NAME": "transferer.cuentas.validadores.LetrasYNumeros"},
]

LANGUAGE_CODE = "es-ar"
# R5: la zona horaria es un valor de cada instalación (ADR 0020)
TIME_ZONE = env("ZONA_HORARIA")
USE_I18N = True
USE_TZ = True

# Ingreso, segundo paso y sesiones con allauth (ADR 0021, CU-01.01 a CU-01.05)
LOGIN_URL = "account_login"
LOGIN_REDIRECT_URL = "despacho:dia"
ACCOUNT_LOGOUT_REDIRECT_URL = "account_login"
ACCOUNT_ADAPTER = "transferer.cuentas.adapter.AdaptadorCuentas"
# Sin segundo paso: usuario y contraseña (ADR 0026)
MFA_ADAPTER = "transferer.cuentas.adapter.SinSegundoPaso"
ACCOUNT_LOGIN_METHODS = {"username"}
ACCOUNT_SIGNUP_FIELDS = ["username*", "password1*"]
ACCOUNT_USER_MODEL_EMAIL_FIELD = None
ACCOUNT_EMAIL_VERIFICATION = "none"
ACCOUNT_SESSION_REMEMBER = True
ACCOUNT_LOGOUT_ON_GET = False
# Bloqueo temporal tras intentos fallidos, nunca permanente (RNF9)
ACCOUNT_RATE_LIMITS = {"login_failed": "10/m/ip,5/300s/key"}
MFA_SUPPORTED_TYPES = ["webauthn", "recovery_codes"]
MFA_WEBAUTHN_USER_VERIFICATION = "required"
MFA_RECOVERY_CODE_COUNT = 10
MFA_RECOVERY_CODES_SHOW_ONCE = True
MFA_TRUST_ENABLED = False
USERSESSIONS_TRACK_ACTIVITY = True
# La sesión dura 30 días o hasta que se cierra (CU-01.01)
SESSION_COOKIE_AGE = 30 * 24 * 60 * 60

# Avisos (CU-10.01). Notificaciones Web Push a la manager (ADR 0011): sin las claves
# VAPID no salen, y los avisos se ven igual en el despacho.
VAPID_PUBLICA = env("VAPID_PUBLICA", "")
VAPID_PRIVADA = env("VAPID_PRIVADA", "")
VAPID_CONTACTO = env("VAPID_CONTACTO", "mailto:administrador@example.com")
# Avisos al administrador por correo, con msmtp (ADR 0019). La cuenta y su contraseña
# están en la configuración de msmtp del servidor. Destinos separados por comas.
AVISOS_ADMINISTRADOR = [c for c in env("AVISOS_ADMINISTRADOR", "").split(",") if c]
# Señal de vida al control externo (ADR 0019), cada LATIDO_MINUTOS. Sin dirección,
# no sale
LATIDO_URL = env("LATIDO_URL", "")
LATIDO_MINUTOS = int(env("LATIDO_MINUTOS", "5"))
MAILERS = {"default": {"BACKEND": "transferer.transversales.correo.MsmtpBackend"}}
DEFAULT_FROM_EMAIL = env("EMAIL_REMITENTE", "transferer@example.com")

# Red privada: panel de administración y administrador (R25, R26). Los proxies
# confiables (Caddy) son los únicos cuyo X-Forwarded-For se tiene en cuenta.
RED_PRIVADA = env("RED_PRIVADA", "10.8.0.0/24").split(",")
PROXIES_CONFIABLES = [p for p in env("PROXIES_CONFIABLES", "").split(",") if p]

# Los límites de intentos se cuentan en un caché compartido por los procesos
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
        "LOCATION": "/tmp/transferer-cache",
    }
}

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
