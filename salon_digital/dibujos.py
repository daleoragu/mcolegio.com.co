"""Dibujos de mcolegio (menús, títulos, pestañas y tarjetas): salon_digital/static/salon_digital/iconos/<clave>.webp

pro-… programas propios · cap-… capacitaciones · pru-… pruebas tipo Icfes y retos · eva-… y pla-… evaluaciones y
planeación. Los demás (esc-, con-, mat-…) son copias pequeñas del banco de las presentaciones.
Cada clave existe también en los otros estilos (iconos/<estilo>/<clave>.webp): ver temas_iconos.py.
En las plantillas: {% load dibujos %} {% dibujo 'pro-mappo' 36 'me-2' %}   o   {{ clave|dibujo_url }}
"""
from functools import lru_cache
from pathlib import Path

from django.templatetags.static import static

CARPETA = Path(__file__).resolve().parent / 'static' / 'salon_digital' / 'iconos'


@lru_cache(maxsize=None)
def existe(clave, tema=''):
    return bool(clave) and (CARPETA / (tema if tema != 'clasico' else '') / f'{clave}.webp').exists()


def url(clave, tema=None):
    """Dirección del dibujo en el estilo de quien mira (o en el que se pida). Si ese estilo no lo tiene, el clásico; si
    tampoco está (o el sitio se desplegó sin él) devuelve '': la página sale sin dibujo, no con error."""
    if tema is None:
        from . import temas_iconos
        tema = temas_iconos.actual()
    for t in dict.fromkeys((tema, 'clasico')):
        if not existe(clave, t):
            continue
        try:
            return static(f'salon_digital/iconos/{clave}.webp' if t == 'clasico' else f'salon_digital/iconos/{t}/{clave}.webp')
        except ValueError:      # el almacenamiento con manifiesto no lo conoce
            continue
    return ''
