"""Dibujos de mcolegio (menús, títulos, pestañas y tarjetas): salon_digital/static/salon_digital/iconos/<clave>.webp

pro-… programas propios · cap-… capacitaciones · pru-… pruebas tipo Icfes y retos · eva-… y pla-… evaluaciones y
planeación. Los demás (esc-, con-, mat-…) son copias pequeñas del banco de las presentaciones.
En las plantillas: {% load dibujos %} {% dibujo 'pro-mappo' 36 'me-2' %}   o   {{ clave|dibujo_url }}
"""
from functools import lru_cache
from pathlib import Path

from django.templatetags.static import static

CARPETA = Path(__file__).resolve().parent / 'static' / 'salon_digital' / 'iconos'


@lru_cache(maxsize=None)
def existe(clave):
    return bool(clave) and (CARPETA / f'{clave}.webp').exists()


def url(clave):
    """Dirección del dibujo. Si no está (o el sitio se desplegó sin él) devuelve '': la página sale sin dibujo, no con error."""
    if not existe(clave):
        return ''
    try:
        return static(f'salon_digital/iconos/{clave}.webp')
    except ValueError:      # el almacenamiento con manifiesto no lo conoce
        return ''
