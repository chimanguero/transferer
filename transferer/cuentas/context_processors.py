def acceso(request):
    """Si el usuario completó el ingreso: contraseña definitiva."""
    usuario = getattr(request, "user", None)
    if usuario is None or not usuario.is_authenticated:
        return {"ingreso_completo": False}
    return {"ingreso_completo": not usuario.contrasena_provisional}
