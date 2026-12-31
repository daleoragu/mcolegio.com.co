"""Boletín de preescolar «por dimensiones».

Cada dimensión (una materia del curso de preescolar) sale en su propio bloque:
docente, fallas, horas, desempeño con una carita, una imagen y el texto de los
indicadores. La imagen es la que el administrador escogió en el banco de imágenes
(banco_imagenes.py); si no, la que subió a la materia y, si no hay, la ilustración de
la plataforma según el nombre de la dimensión.
"""
import base64
import os
import unicodedata
from functools import lru_cache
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
<path d="M26 76V50a16 16 0 0 1 32 0v26z" fill="#3b82f6"/><path d="M62 76V50a16 16 0 0 1 32 0v26z" fill="#ec4899"/>
<circle cx="40" cy="24" r="12" fill="#f4c7a1"/><path d="M28 22a12 12 0 0 1 24-2c-6 0-12-3-14-6-2 4-6 7-10 8z" fill="#7c4a1e"/>
<circle cx="80" cy="24" r="12" fill="#c68b59"/><path d="M68 21a12 12 0 0 1 24 0c-3-1-6-4-7-7-4 4-11 6-17 7z" fill="#1f2937"/><circle cx="92" cy="30" r="4" fill="#1f2937"/>
<circle cx="36" cy="25" r="1.6" fill="#1f2937"/><circle cx="45" cy="25" r="1.6" fill="#1f2937"/><path d="M36 30q4 4 9 0" stroke="#1f2937" stroke-width="1.6" fill="none" stroke-linecap="round"/>
<circle cx="76" cy="25" r="1.6" fill="#1f2937"/><circle cx="85" cy="25" r="1.6" fill="#1f2937"/><path d="M75 30q5 4 9 0" stroke="#1f2937" stroke-width="1.6" fill="none" stroke-linecap="round"/>
<circle cx="33" cy="29" r="2.4" fill="#f9a8a8" opacity=".7"/><circle cx="88" cy="29" r="2.4" fill="#f9a8a8" opacity=".7"/>
<path d="M48 46q18-8 40 0" stroke="#f4c7a1" stroke-width="7" fill="none" stroke-linecap="round"/><circle cx="89" cy="47" r="4.5" fill="#f4c7a1"/>
<path d="M72 58q-18 8-40 0" stroke="#c68b59" stroke-width="7" fill="none" stroke-linecap="round"/><circle cx="31" cy="57" r="4.5" fill="#c68b59"/>
<path d="M60 12c-3-6-12-3-8 4l8 7 8-7c4-7-5-10-8-4z" fill="#ef4444"/>
<path d="M14 14l3 3M106 14l-3 3M10 34h4M110 34h-4" stroke="#f59e0b" stroke-width="2.5" stroke-linecap="round"/></svg>""",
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


# Ilustraciones de fábrica: si existe notas/static/notas/dimensiones/<tipo>.png (o .webp/.jpg)
# se usa esa imagen; si no, el dibujo SVG de arriba.
_CARPETA_FABRICA = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'notas', 'dimensiones')
_MIMES = (('.png', 'image/png'), ('.webp', 'image/webp'), ('.jpg', 'image/jpeg'))


@lru_cache(maxsize=None)
def _ilustracion(tipo):
    for ext, mime in _MIMES:
        ruta = os.path.join(_CARPETA_FABRICA, tipo + ext)
        if os.path.isfile(ruta):
            with open(ruta, 'rb') as f:
                return f'data:{mime};base64,' + base64.b64encode(f.read()).decode()
    return ''


def dibujo(tipo):
    tipo = tipo if tipo in _DIBUJOS else 'otra'
    return _ilustracion(tipo) or 'data:image/svg+xml;charset=utf-8,' + quote(_DIBUJOS[tipo])


def imagen_de(materia, nombre=''):
    """Data URI de la imagen de la dimensión: la del banco, la subida a la materia o la de fábrica según el nombre."""
    escogida = getattr(materia, 'imagen_banco', '')
    if escogida:
        from .banco_imagenes import datos
        uri = datos(escogida, getattr(materia, 'colegio_id', None))
        if uri:
            return uri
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


def ordenar(dimensiones, orden, clave):
    """Los bloques en el orden que escogió el administrador; los nuevos, después; sin orden, comportamiento al final."""
    puesto = {pk: i for i, pk in enumerate(orden or [])}
    if puesto:
        return sorted(dimensiones, key=lambda d: puesto.get(clave(d), len(puesto)))
    return sorted(dimensiones, key=lambda d: d['es_comportamiento'])


def preparar(boletines, orden=None):
    """Agrega a cada boletín la lista plana de dimensiones que usa la plantilla."""
    imagenes = {}               # la misma imagen para todo el curso: se lee una sola vez
    for boletin in boletines:
        dimensiones = []
        for area in boletin.get('areas', []):
            for m in area.get('materias', []):
                nombre = m.get('nombre', '')
                docente = m.get('docente')
                pk = getattr(m.get('materia'), 'pk', None)
                if (pk, nombre) not in imagenes:
                    imagenes[pk, nombre] = imagen_de(m.get('materia'), nombre)
                dimensiones.append({
                    **m,
                    'docente_nombre': (docente.user.get_full_name() or docente.user.username) if docente else '',
                    'imagen': imagenes[pk, nombre],
                    'materia_pk': pk,
                    'es_comportamiento': es_comportamiento(nombre),
                    'desempeno_txt': NOMBRES.get(m.get('v_n') or '', (m.get('v_n') or '').capitalize()),
                    'letra': LETRAS.get(m.get('v_n') or '', (m.get('v_n') or '')[:2].capitalize()),
                })
        dimensiones = ordenar(dimensiones, orden, lambda d: d['materia_pk'])
        boletin['dimensiones'] = dimensiones
        boletin['filas_dimensiones'] = en_filas(dimensiones, 2)
    return boletines


# ---------------------------------------------------------------------------
# Diseño que escoge cada colegio (Colegio.diseno_preescolar)
# ---------------------------------------------------------------------------
OPCIONES_DESEMPENO = [
    ('CARITA_TEXTO', 'Carita y texto (Superior, Alto…)'),
    ('CARITA', 'Solo la carita'),
    ('LETRA', 'Letra (S, A, Bs, Bj) y texto'),
    ('TEXTO', 'Solo el texto'),
]
OPCIONES_IMAGEN = [('NORMAL', 'Normal'), ('GRANDE', 'Grande'), ('PEQUENA', 'Pequeña'), ('NINGUNA', 'Sin imagen')]
OPCIONES_INDICADORES = [
    ('COLEGIO', 'Como en los demás boletines del colegio'),
    ('REDACTADOS', 'Redactados según el desempeño («Demuestra con excelencia que…»)'),
    ('TAL_CUAL', 'Tal como los escribió el docente'),
]
OPCIONES_ETIQUETA = [('DIMENSION', 'Dimensión'), ('AREA', 'Área'), ('ASIGNATURA', 'Asignatura')]
OPCIONES_POR_FILA = [(1, 'Una dimensión por fila'), (2, 'Dos dimensiones por fila (cabe en menos hojas)')]
TAMANO_IMAGEN = {'NORMAL': (26, 88), 'GRANDE': (32, 120), 'PEQUENA': (18, 55), 'NINGUNA': (0, 0)}
LETRAS = {'SUPERIOR': 'S', 'ALTO': 'A', 'BASICO': 'Bs', 'BAJO': 'Bj'}

CARITA_EMOJI = {'SUPERIOR': '😄', 'ALTO': '🙂', 'BASICO': '😐', 'BAJO': '🙁'}


def nivel_carita(nombre):
    """'BÁSICO', 'Básico'… → 'BASICO' (la clave de la carita), o '' si no es uno de los cuatro niveles."""
    llano = _llano(nombre).upper()
    return llano if llano in NOMBRES else ''


def en_boletin(nombre, dz):
    """Cómo sale en el boletín de preescolar el desempeño `nombre` con el diseño `dz` (texto plano).

    Lo usan la planilla en línea y el Excel para que el docente vea la carita/letra al poner la nota.
    """
    v = nivel_carita(nombre)
    txt = NOMBRES.get(v) or (nombre or '').capitalize()
    if dz.get('letra'):
        return f"{LETRAS.get(v) or (nombre or '')[:2].capitalize()} · {txt}"
    if dz.get('carita') and v:
        return f'{CARITA_EMOJI[v]} {txt}'
    return txt


DISENO_DEFECTO = {
    'docente': True, 'fallas': True, 'horas': True, 'desempeno': 'CARITA_TEXTO', 'imagen': 'NORMAL',
    'indicadores': 'COLEGIO', 'por_fila': 1, 'color': '', 'leyenda': True, 'titulo': '', 'etiqueta': 'DIMENSION',
    # Nota y puesto: para colegios que califican preescolar con números (planilla o Excel).
    'puesto': False,
    # Orden de los bloques: [id de la materia, …]. Vacío: el de siempre (comportamiento al final).
    'orden': [],
}


def _color_valido(valor):
    valor = (valor or '').strip()
    if len(valor) == 7 and valor.startswith('#') and all(c in '0123456789abcdefABCDEF' for c in valor[1:]):
        return valor.lower()
    return ''


def limpiar_diseno(datos):
    """Solo claves y valores conocidos; lo demás toma el valor por defecto."""
    d = dict(DISENO_DEFECTO)
    datos = datos if isinstance(datos, dict) else {}
    for clave in ('docente', 'fallas', 'horas', 'leyenda', 'puesto'):
        if clave in datos:
            d[clave] = bool(datos[clave])
    for clave, opciones in (('desempeno', OPCIONES_DESEMPENO), ('imagen', OPCIONES_IMAGEN),
                            ('indicadores', OPCIONES_INDICADORES), ('etiqueta', OPCIONES_ETIQUETA)):
        if datos.get(clave) in dict(opciones):
            d[clave] = datos[clave]
    try:
        if int(datos.get('por_fila', 1)) in (1, 2):
            d['por_fila'] = int(datos.get('por_fila', 1))
    except (TypeError, ValueError):
        pass
    orden = datos.get('orden')
    d['orden'] = [int(x) for x in dict.fromkeys(orden if isinstance(orden, list) else []) if str(x).isdigit()][:60]
    d['color'] = _color_valido(datos.get('color'))
    d['titulo'] = ' '.join(str(datos.get('titulo') or '').split())[:120]
    return d


def diseno(colegio):
    """El diseño del colegio con todo lo que la plantilla necesita ya calculado."""
    d = limpiar_diseno(getattr(colegio, 'diseno_preescolar', None))
    d['ancho_imagen'], d['alto_imagen'] = TAMANO_IMAGEN[d['imagen']]
    d['nombre_bloque'] = dict(OPCIONES_ETIQUETA)[d['etiqueta']]                 # «Dimensión», «Área»…
    d['nombre_bloque_plural'] = {'DIMENSION': 'Dimensiones', 'AREA': 'Áreas', 'ASIGNATURA': 'Asignaturas'}[d['etiqueta']]
    d['con_imagen'] = d['imagen'] != 'NINGUNA'
    d['carita'] = d['desempeno'] in ('CARITA_TEXTO', 'CARITA')
    d['texto'] = d['desempeno'] in ('CARITA_TEXTO', 'LETRA', 'TEXTO')
    d['letra'] = d['desempeno'] == 'LETRA'
    d['redactar'] = (d['indicadores'] == 'REDACTADOS' or
                     (d['indicadores'] == 'COLEGIO' and getattr(colegio, 'formatear_logros_automatico', False)))
    n_desemp = int(d['texto']) + int(d['carita'])
    d['n_columnas'] = 1 + int(d['docente']) + int(d['fallas']) + int(d['horas']) + int(d['puesto']) + n_desemp
    d['n_columnas_comp'] = 1 + int(d['docente']) + int(d['puesto']) + n_desemp
    d['colspan_texto'] = d['n_columnas'] - 1 if d['con_imagen'] else d['n_columnas']
    d['colspan_texto_comp'] = d['n_columnas_comp'] - 1 if d['con_imagen'] else d['n_columnas_comp']
    d['n_desempeno'] = n_desemp
    d['borde'] = d['color'] or '#555555'
    d['fondo_cabecera'] = d['color'] or '#f3f4f6'
    d['texto_cabecera'] = '#ffffff' if d['color'] else '#222222'
    return d


def plantilla(colegio):
    """La plantilla del boletín por dimensiones: la propia del colegio si existe, si no la general.

    Diseño propio (nivel 2): notas/templates/notas/boletin/colegios/<slug>/boletin_prescolar_dimensiones_pdf.html
    """
    from django.template import TemplateDoesNotExist
    from django.template.loader import get_template
    general = 'notas/boletin/boletin_prescolar_dimensiones_pdf.html'
    slug = getattr(colegio, 'slug', '') or ''
    if slug and all(c.isalnum() or c in '-_' for c in slug):
        propia = f'notas/boletin/colegios/{slug}/boletin_prescolar_dimensiones_pdf.html'
        try:
            get_template(propia)
            return propia
        except TemplateDoesNotExist:
            pass
    return general


def en_filas(dimensiones, por_fila):
    """[[d1, d2], [d3, d4], …] para el diseño de dos por fila."""
    por_fila = max(1, por_fila)
    return [dimensiones[i:i + por_fila] for i in range(0, len(dimensiones), por_fila)]
