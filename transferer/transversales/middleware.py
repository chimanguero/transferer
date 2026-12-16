from .registro import usuario_actual


class RegistroMiddleware:
    """Anota quién hace los cambios del pedido, para el registro (CU-10.03)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        usuario = getattr(request, "user", None)
        marca = usuario_actual.set(
            usuario if usuario is not None and usuario.is_authenticated else None
        )
        try:
            return self.get_response(request)
        finally:
            usuario_actual.reset(marca)
