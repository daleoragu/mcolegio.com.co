from django import template
from django.templatetags.static import static
from django.utils.html import format_html

from salon_digital import dibujos, temas_iconos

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


@register.simple_tag(takes_context=True)
def estilo_iconos(context):
    """Va en el <head>: la hoja y la clase del estilo de íconos de quien mira. Con el clásico no pone nada."""
    request = context.get('request')
    tema = temas_iconos.de_la_peticion(request) if request is not None else temas_iconos.CLASICO
    if tema == temas_iconos.CLASICO:
        return ''
    return format_html('<link rel="stylesheet" href="{}"><style>:root{{--ico-colegio:{}}}</style>'
                       '<script>document.documentElement.classList.add("ico-tema","ico-{}","{}")</script>',
                       static('salon_digital/iconos/temas.css'),
                       temas_iconos.color_institucional(getattr(request, 'colegio', None)), tema,
                       'ico-lleno' if tema in temas_iconos.LLENOS else 'ico-trazo')
