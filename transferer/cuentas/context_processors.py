from allauth.mfa.models import Authenticator


def acceso(request):
    """Si el usuario completó el ingreso: contraseña definitiva y llave registrada."""
    usuario = getattr(request, "user", None)
    if usuario is None or not usuario.is_authenticated:
        return {"ingreso_completo": False}
    completo = (
        not usuario.contrasena_provisional
        and Authenticator.objects.filter(
            user=usuario, type=Authenticator.Type.WEBAUTHN
        ).exists()
    )
    return {"ingreso_completo": completo}
