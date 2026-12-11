"""Boletín de preescolar «por dimensiones».

Cada dimensión (una materia del curso de preescolar) sale en su propio bloque:
docente, fallas, horas, desempeño con una carita, una imagen y el texto de los
indicadores. La imagen es la que el colegio subió a la materia o, si no hay, un
dibujo sencillo de la plataforma escogido por el nombre de la dimensión.
"""
import base64
import unicodedata
from urllib.parse import quote

# Dibujos propios de la plataforma (SVG), uno por tipo de dimensión.
_DIBUJOS = {
    'cognitiva': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 80">
<rect x="6" y="40" width="30" height="30" rx="4" fill="#f59e0b"/><text x="21" y="62" font-size="20" font-family="Arial" font-weight="bold" fill="#fff" text-anchor="middle">1</text>
<rect x="40" y="40" width="30" height="30" rx="4" fill="#3b82f6"/><text x="55" y="62" font-size="20" font-family="Arial" font-weight="bold" fill="#fff" text-anchor="middle">2</text>
<rect x="23" y="8" width="30" height="30" rx="4" fill="#10b981"/><text x="38" y="30" font-size="20" font-family="Arial" font-weight="bold" fill="#fff" text-anchor="middle">3</text>
<path d="M80 30h14a7 7 0 1 1 10 0h10v16a7 7 0 1 0 0 10v14H80V56a7 7 0 1 1 0-10z" fill="#ec4899"/></svg>""",
    'comunicativa': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 80">
<path d="M8 8h62a6 6 0 0 1 6 6v28a6 6 0 0 1-6 6H30l-12 12v-12H8a6 6 0 0 1-6-6V14a6 6 0 0 1 6-6z" fill="#3b82f6"/>
<text x="38" y="34" font-size="18" font-family="Arial" font-weight="bold" fill="#fff" text-anchor="middle">A b c</text>
<path d="M58 34h54a6 6 0 0 1 6 6v24a6 6 0 0 1-6 6h-8v10l-10-10H58a6 6 0 0 1-6-6V40a6 6 0 0 1 6-6z" fill="#f59e0b"/>
<circle cx="72" cy="52" r="4" fill="#fff"/><circle cx="85" cy="52" r="4" fill="#fff"/><circle cx="98" cy="52" r="4" fill="#fff"/></svg>""",
    'corporal': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 80">
<circle cx="45" cy="14" r="9" fill="#f4c7a1"/><path d="M45 23v26M45 31l-16-10M45 31l18-8M45 49l-14 22M45 49l16 20" stroke="#ef4444" stroke-width="6" stroke-linecap="round" fill="none"/>
<circle cx="92" cy="60" r="14" fill="#fff" stroke="#111" stroke-width="2"/><path d="M92 46l5 9-5 6-5-6zM80 56l7 5M104 56l-7 5M86 73l3-6M98 73l-3-6" stroke="#111" stroke-width="2" fill="#111"/>
<path d="M10 76h100" stroke="#10b981" stroke-width="4" stroke-linecap="round"/></svg>""",
    'socioafectiva': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 80">
<circle cx="36" cy="22" r="10" fill="#f4c7a1"/><path d="M22 72V46a14 14 0 0 1 28 0v26z" fill="#3b82f6"/>
<circle cx="84" cy="22" r="10" fill="#c68b59"/><path d="M70 72V46a14 14 0 0 1 28 0v26z" fill="#ec4899"/>
<path d="M50 50h20" stroke="#f4c7a1" stroke-width="6" stroke-linecap="round"/>
<path d="M60 18c-4-8-16-4-11 5l11 10 11-10c5-9-7-13-11-5z" fill="#ef4444"/></svg>""",
    'estetica': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 80">
<path d="M52 8C24 8 6 26 8 46c2 18 22 28 36 22 8-3 4-12 12-14 8-2 16 4 24-4C96 34 82 8 52 8z" fill="#fde68a" stroke="#b45309" stroke-width="2"/>
<circle cx="30" cy="36" r="6" fill="#ef4444"/><circle cx="44" cy="22" r="6" fill="#3b82f6"/><circle cx="64" cy="22" r="6" fill="#10b981"/><circle cx="76" cy="38" r="6" fill="#8b5cf6"/>
<path d="M88 70l24-46" stroke="#92400e" stroke-width="5" stroke-linecap="round"/><path d="M84 78l6-10 5 3z" fill="#ec4899"/></svg>""",
    'etica': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 80">
<path d="M60 30c-6-14-28-10-24 6 3 10 24 26 24 26s21-16 24-26c4-16-18-20-24-6z" fill="#ef4444"/>
<path d="M10 58c10 0 18 4 26 12h24M110 58c-10 0-18 4-26 12H60" stroke="#f4c7a1" stroke-width="9" stroke-linecap="round" fill="none"/>
<path d="M20 20l4 6M100 20l-4 6M60 6v7" stroke="#f59e0b" stroke-width="3" stroke-linecap="round"/></svg>""",
    'comportamiento': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 80">
<rect x="44" y="4" width="32" height="70" rx="8" fill="#374151"/>
<circle cx="60" cy="18" r="9" fill="#ef4444"/><circle cx="60" cy="39" r="9" fill="#facc15"/><circle cx="60" cy="60" r="9" fill="#22c55e"/>
<path d="M14 40h22M84 40h22" stroke="#9ca3af" stroke-width="3" stroke-dasharray="4 4"/></svg>""",
    'otra': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 80">
<path d="M60 6l10 22 24 2-18 16 6 24-22-13-22 13 6-24-18-16 24-2z" fill="#facc15" stroke="#b45309" stroke-width="2"/></svg>""",
}

# Palabra del nombre de la dimensión → dibujo (sin tildes y en minúsculas).
_CLAVES = [
    ('comportamiento', 'comportamiento'), ('conducta', 'comportamiento'), ('convivencia', 'comportamiento'),
    ('cognitiv', 'cognitiva'), ('matemat', 'cognitiva'), ('pensamiento', 'cognitiva'),
    ('comunicativ', 'comunicativa'), ('lenguaje', 'comunicativa'), ('ingles', 'comunicativa'),
    ('corporal', 'corporal'), ('motri', 'corporal'), ('fisica', 'corporal'),
    ('socio', 'socioafectiva'), ('afectiv', 'socioafectiva'),
    ('estetic', 'estetica'), ('artistic', 'estetica'), ('arte', 'estetica'), ('music', 'estetica'),
    ('etic', 'etica'), ('valores', 'etica'), ('espiritual', 'etica'), ('religi', 'etica'),
]


def _llano(texto):
    texto = unicodedata.normalize('NFKD', texto or '')
    return ''.join(c for c in texto if not unicodedata.combining(c)).lower()


def tipo_de_dimension(nombre):
    llano = _llano(nombre)
    for palabra, tipo in _CLAVES:
        if palabra in llano:
            return tipo
    return 'otra'


def es_comportamiento(nombre):
    return tipo_de_dimension(nombre) == 'comportamiento'


def dibujo(tipo):
    return 'data:image/svg+xml;charset=utf-8,' + quote(_DIBUJOS.get(tipo, _DIBUJOS['otra']))


def imagen_de(materia, nombre=''):
    """Data URI de la imagen de la dimensión: la subida por el colegio o el dibujo de fábrica."""
    archivo = getattr(materia, 'imagen_boletin', None)
    if archivo:
        try:
            with archivo.open('rb') as f:
                datos = f.read()
            nombre_archivo = archivo.name.lower()
            mime = ('image/png' if nombre_archivo.endswith('.png') else
                    'image/webp' if nombre_archivo.endswith('.webp') else 'image/jpeg')
            return f'data:{mime};base64,' + base64.b64encode(datos).decode()
        except Exception:
            pass
    return dibujo(tipo_de_dimension(nombre or getattr(materia, 'nombre', '')))


NOMBRES = {'SUPERIOR': 'Superior', 'ALTO': 'Alto', 'BASICO': 'Básico', 'BAJO': 'Bajo'}
ESCALA_CARITAS = list(NOMBRES.items())


def preparar(boletines):
    """Agrega a cada boletín la lista plana de dimensiones que usa la plantilla."""
    for boletin in boletines:
        dimensiones = []
        for area in boletin.get('areas', []):
            for m in area.get('materias', []):
                nombre = m.get('nombre', '')
                docente = m.get('docente')
                dimensiones.append({
                    **m,
                    'docente_nombre': (docente.user.get_full_name() or docente.user.username) if docente else '',
                    'imagen': imagen_de(m.get('materia'), nombre),
                    'es_comportamiento': es_comportamiento(nombre),
                    'desempeno_txt': NOMBRES.get(m.get('v_n') or '', (m.get('v_n') or '').capitalize()),
                })
        # Comportamiento va al final, como en los informes de preescolar.
        dimensiones.sort(key=lambda d: d['es_comportamiento'])
        boletin['dimensiones'] = dimensiones
    return boletines
