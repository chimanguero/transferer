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
    "django.contrib.gis",
    "django.contrib.postgres",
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
    "transferer.cuentas.middleware.ContrasenaProvisionalMiddleware",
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

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": f"django.contrib.auth.password_validation.{validador}"}
    for validador in (
        "UserAttributeSimilarityValidator",
        "MinimumLengthValidator",
        "CommonPasswordValidator",
        "NumericPasswordValidator",
    )
]

LANGUAGE_CODE = "es-ar"
# R5: la zona horaria es un valor de cada instalación (ADR 0020)
TIME_ZONE = env("ZONA_HORARIA")
USE_I18N = True
USE_TZ = True

# Ingreso provisorio hasta CU-01 (verificación en dos pasos)
LOGIN_URL = "ingresar"
LOGIN_REDIRECT_URL = "catalogos:cliente_lista"
LOGOUT_REDIRECT_URL = "ingresar"

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
