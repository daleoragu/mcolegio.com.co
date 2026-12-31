"""Color y dibujo de cada clase: los mismos en su tarjeta de «Mis aulas» y en el encabezado de la clase."""

import re
import unicodedata
from pathlib import Path

CARPETA_PORTADAS = Path(__file__).resolve().parent / 'static' / 'aula' / 'portadas'
# Los que puede escoger el docente: con todos se lee bien el nombre en letras blancas.
COLORES = [('#2563eb', 'Azul'), ('#0369a1', 'Azul mar'), ('#0f766e', 'Turquesa'), ('#15803d', 'Verde'), ('#4d7c0f', 'Oliva'),
           ('#a16207', 'Mostaza'), ('#c2410c', 'Naranja'), ('#b91c1c', 'Rojo'), ('#be185d', 'Fucsia'), ('#7c3aed', 'Morado'),
           ('#4338ca', 'Índigo'), ('#334155', 'Gris oscuro')]
PALETA = ['#2563eb', '#0f766e', '#7c3aed', '#c2410c', '#be185d', '#15803d', '#0369a1', '#a16207']
# El dibujo de cada clase sale de su nombre (el orden importa: «educación física» antes que «física»).
DIBUJOS = [(('educación física', 'educacion fisica', 'deporte', 'recreación'), 'dep-balon'),
            (('matem', 'cálculo', 'calculo', 'geometr', 'estadíst', 'aritm', 'álgebra', 'algebra'), 'mat-calculadora'),
            (('físic', 'fisic'), 'cie-iman'), (('químic', 'quimic'), 'cie-matraz'),
            (('econom', 'polític', 'politic'), 'mat-grafica'),
            (('social', 'histor', 'geograf', 'cátedra', 'catedra'), 'soc-globo'),
            (('biolog', 'natural', 'ciencia'), 'cie-microscopio'),
            (('ingl', 'english', 'idioma', 'extranjer'), 'ing-dialogo'),
            (('lengua', 'español', 'espanol', 'castellan', 'lectura', 'literat', 'lenguaje'), 'len-libro'),
            (('artíst', 'artist', 'arte', 'músic', 'music', 'danza', 'teatro'), 'art-paleta'),
            (('tecnolog', 'informát', 'informat', 'sistemas'), 'tec-computador'),
            (('ética', 'etica', 'valores'), 'eti-espejo'), (('religi',), 'rel-vela'), (('filosof',), 'fil-buho'),
            (('preescolar', 'transición', 'transicion', 'jardín', 'jardin', 'párvulos'), 'emo-feliz')]


def dibujo(nombre):
    from django.templatetags.static import static
    n = (nombre or '').lower()
    clave = next((d for palabras, d in DIBUJOS if any(p in n for p in palabras)), 'esc-pupitre')
    return static(f'materiales/presentaciones/banco/banco-c-{clave}.webp')


def portadas():
    """[(clave, url)] de las portadas que ya están en aula/static/aula/portadas (una imagen panorámica por clase)."""
    from django.templatetags.static import static
    if not CARPETA_PORTADAS.is_dir():
        return []
    return [(f.stem, static(f'aula/portadas/{f.name}')) for f in sorted(CARPETA_PORTADAS.glob('*.webp'))]


def url_portada(clave):
    from django.templatetags.static import static
    if clave and re.fullmatch(r'[a-z0-9-]{1,40}', clave) and (CARPETA_PORTADAS / f'{clave}.webp').is_file():
        return static(f'aula/portadas/{clave}.webp')
    return ''


_GRADOS = [('undecimo', 11), ('once', 11), ('decimo', 10), ('noveno', 9), ('octavo', 8), ('septimo', 7), ('sexto', 6), ('quinto', 5),
           ('cuarto', 4), ('tercero', 3), ('segundo', 2), ('primero', 1), ('transicion', 0), ('prejardin', -2), ('jardin', -1)]


def grado_de_nombre(nombre):
    """El grado que dice el nombre de un curso: «7-01», «701», «1104», «Demo 7°», «Séptimo B». None si no se reconoce."""
    n = _llano(nombre)
    for palabra, g in _GRADOS:
        if re.search(rf'\b{palabra}\b', n):
            return g
    m = (re.search(r'\b(1[01]|[1-9])\s*(?:°|º|\.[°ºo]|-\s*\d{1,2}\b|-?[a-f]\b)', n)     # 7° · 7.º · 7-01 · 7B
         or re.search(r'\b(1[01]|[1-9])0[1-9]\b', n)                                    # 701 · 1104
         or re.search(r'\bgrado\s+(1[01]|[1-9])\b', n) or re.fullmatch(r'\s*(1[01]|[1-9])\s*', n))
    return int(m.group(1)) if m else None


_AREAS = [(('matem', 'calculo', 'geometr', 'estadist', 'aritm', 'algebra', 'trigonom'), 'matematicas'),
          (('ingl', 'english'), 'ingles'),
          (('social', 'histor', 'geograf', 'catedra', 'paz', 'ciudadan', 'politic', 'econom'), 'sociales'),
          (('biolog', 'natural', 'fisica', 'quimic', 'ciencia'), 'naturales'),
          (('lengua', 'espanol', 'castellan', 'lectura', 'lector', 'literat', 'lenguaje'), 'lenguaje')]


def area_de_nombre(nombre):
    n = _llano(nombre)
    if 'educacion fisica' in n or 'ed. fisica' in n:
        return ''
    return next((a for palabras, a in _AREAS if any(p in n for p in palabras)), '')


def _llano(t):
    t = unicodedata.normalize('NFD', (t or '').lower().replace('º', '°'))
    return ''.join(c for c in t if not unicodedata.combining(c))


def de_aula(aula):
    """{'color', 'dibujo', 'portada'} de un aula: lo que escogió el docente o, si no, lo que sale de la materia
    (la semilla es la asignación o el grupo, igual que en las tarjetas)."""
    if aula.asignacion_id:
        semilla, nombre = aula.asignacion_id, aula.asignacion.materia.nombre
    else:
        semilla, nombre = aula.grupo_id or aula.pk, f'{aula.grupo.nombre} {aula.grupo.descripcion}' if aula.grupo_id else ''
    automatico = PALETA[semilla % len(PALETA)]
    return {'color': aula.color if aula.color in dict(COLORES) else automatico, 'automatico': automatico, 'dibujo': dibujo(nombre), 'portada': url_portada(aula.portada)}
