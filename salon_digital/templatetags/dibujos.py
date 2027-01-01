from django import template
from django.utils.html import format_html

from salon_digital import dibujos

register = template.Library()


@register.simple_tag
def dibujo(clave, lado=24, clase=''):
    """<img> de un dibujo de mcolegio. Es un adorno: va con alt vacío y el texto de al lado dice qué es."""
    u = dibujos.url(clave)
    if not u:
        return ''
    return format_html('<img class="dib flex-shrink-0 {}" src="{}" alt="" width="{}" height="{}" decoding="async">', clase, u, lado, lado)


@register.simple_tag
def dibujo_app(clave, icono, lado=60):
    """El dibujo de una opción del panel del colegio; si el archivo no está, su ícono de siempre (nunca un cuadro vacío)."""
    return dibujo(clave, lado) or format_html('<i class="fas {}"></i>', icono)


@register.filter
def dibujo_url(clave):
    return dibujos.url(clave)


@register.simple_tag
def mini_logica(clave):
    """Miniatura de un juego de lógica (la misma del catálogo de Mis juegos); si falta, el dibujo de los juegos de lógica."""
    from materiales.views_juegos import _mini
    return format_html('<img class="mini" src="{}" alt="" width="400" height="250" loading="lazy">',
                       _mini(f'l-{clave}') or dibujos.url('pro-juegos-logica'))
