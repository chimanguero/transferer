"""Regla de la contraseña: al menos una letra y un número (CU-01.03).

El largo mínimo lo controla el validador de Django. La protección fuerte es el segundo
paso obligatorio (R23), así que no se exige más.
"""

from django.core.exceptions import ValidationError


class LetrasYNumeros:
    def validate(self, password, user=None):
        if not (
            any(c.isalpha() for c in password) and any(c.isdigit() for c in password)
        ):
            raise ValidationError(
                "La contraseña tiene que tener al menos una letra y un número.",
                code="sin_letras_y_numeros",
            )

    def get_help_text(self):
        return "Al menos 8 caracteres, con letras y números."
