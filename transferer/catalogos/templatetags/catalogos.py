from django import template

register = template.Library()


@register.filter
def atributo(registro, nombre):
    """El valor de un campo o de un método sin argumentos, como `get_tipo_display`."""
    valor = getattr(registro, nombre, "")
    return valor() if callable(valor) else valor


@register.filter
def con_marca(valor):
    """Marca un registro relacionado desactivado (CU-02, reglas comunes)."""
    if getattr(valor, "activo", True) is False:
        return f"{valor} (desactivado)"
    return valor
