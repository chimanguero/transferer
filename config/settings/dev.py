from .base import *  # noqa: F403
from .base import env

DEBUG = True
SECRET_KEY = env("DJANGO_SECRET_KEY", "solo-para-desarrollo")
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
