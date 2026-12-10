import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    """Usuario del sistema. Los campos del modelo de datos llegan con CU-01."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
