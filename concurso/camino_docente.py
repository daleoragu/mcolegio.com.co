"""Las preguntas de Mi camino al saber, listas para los bancos de preguntas de los docentes.

El docente las agrega con un botón al banco de los juegos (aula) o al banco de los documentos (Mis materiales),
por grado y por área. Como esos bancos guardan texto plano, el contexto se pasa sin formato y las gráficas se
escriben como datos («Enero: 2; Febrero: 3…»), para que la pregunta se pueda responder igual.
"""
import re

from .models import AREAS_CAMINO, ETAPAS_CAMINO, PreguntaCamino

AREA_CORTA = {'lectura': 'Lectura', 'matematicas': 'Matemáticas', 'ciencias': 'Ciencias', 'ciudadanas': 'Ciudadanas',
              'sociales': 'Sociales', 'ingles': 'Inglés'}
# Nombre del área en Mis materiales (materiales/areas.py).
AREA_MATERIALES = {'lectura': 'Lenguaje', 'matematicas': 'Matemáticas', 'ciencias': 'Ciencias Naturales',
                   'ciudadanas': 'Ciencias Sociales', 'sociales': 'Ciencias Sociales', 'ingles': 'Inglés'}


def opciones_etapas():
    """[(etapa, nombre, [(área, nombre)])] para los formularios."""
    return [(k, e['nombre'], [(a, AREAS_CAMINO[a]['nombre']) for a in e['areas']]) for k, e in ETAPAS_CAMINO.items()]


def grado_de(etapa):
    """El grado que se evalúa en la etapa (2, 3, 5, 7, 9 u 11)."""
    return ETAPAS_CAMINO[etapa]['grados'][-1]


def _num(v):
    if isinstance(v, float):
        v = round(v, 2)
        return (str(int(v)) if v == int(v) else str(v)).replace('.', ',')
    return str(v)


def _plano(md):
    """El contexto en markdown, como texto plano: sin ###, sin ** y las tablas en filas «a | b»."""
    lineas = []
    for linea in (md or '').splitlines():
        s = linea.strip()
        if re.fullmatch(r'\|?[\s:\-|]+\|?', s) and '-' in s:
            continue                                  # separador de la tabla
        if s.startswith('|'):
            s = ' | '.join(c.strip() for c in s.strip('|').split('|'))
        s = re.sub(r'^#{1,6}\s*', '', s)
        s = re.sub(r'\*\*(.+?)\*\*|__(.+?)__', lambda m: m.group(1) or m.group(2), s)
        lineas.append(s)
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(lineas)).strip()


def grafica_texto(g):
    """La gráfica como datos en texto."""
    if not g:
        return ''
    titulo = g.get('titulo') or 'Datos'
    tipo = g.get('tipo')
    if tipo == 'tabla':
        filas = [' | '.join(map(str, g.get('cols') or []))] + [' | '.join(_num(c) for c in f) for f in g.get('filas') or []]
        return f'{titulo}:\n' + '\n'.join(filas)
    eje = g.get('ejeY') or ''
    cab = f'{titulo}' + (f' ({eje})' if eje else '') + ':'
    if tipo == 'puntos':
        return cab + ' ' + '; '.join((f'{p[2]} ' if len(p) > 2 else '') + f'({_num(p[0])}; {_num(p[1])})'
                                     for p in g.get('pts') or [] if len(p) >= 2)
    x = g.get('x') or []
    if g.get('series'):
        return cab + '\n' + '\n'.join(f"{s.get('nombre', '')}: " + '; '.join(f'{a}: {_num(b)}' for a, b in zip(x, s.get('v') or []))
                                      for s in g['series'])
    return cab + ' ' + '; '.join(f'{a}: {_num(b)}' for a, b in zip(x, g.get('y') or []))


def texto_de(p):
    """Contexto, imagen (descrita), gráfica y enunciado en un solo texto."""
    partes = [_plano(p.contexto)]
    from .camino import url_imagen
    if p.imagen and p.imagen_alt and url_imagen(p.imagen):
        partes.append(f'(Imagen: {p.imagen_alt})')
    partes += [grafica_texto(p.grafica), p.enunciado]
    return '\n\n'.join(x for x in partes if x)


def preguntas(etapa, areas=None):
    """Las preguntas activas de la etapa (y de las áreas dadas), en el orden del camino."""
    qs = PreguntaCamino.objects.filter(etapa=etapa, activa=True)
    if areas:
        qs = qs.filter(area__in=areas)
    return qs.order_by('area', 'competencia', 'tema', 'clave')


def para_aula(etapa, areas=None):
    """Para aula.PreguntaBanco (juegos y cuestionarios): texto, opciones [{texto, correcta}], tema, competencia, grado."""
    nombre, grado = ETAPAS_CAMINO[etapa]['nombre'], grado_de(etapa)
    for p in preguntas(etapa, areas):
        tema = f"Mi camino {nombre} · {AREA_CORTA.get(p.area, p.area)}" + (f' · {p.tema}' if p.tema else '')
        yield {'texto': texto_de(p)[:3000], 'tema': tema[:80], 'competencia': p.competencia[:80], 'grado': grado,
               'opciones': [{'texto': str(o)[:300], 'correcta': i == p.correcta} for i, o in enumerate(p.opciones)]}


def para_materiales(etapa, areas=None):
    """Para materiales.PreguntaBanco (documentos y evaluaciones): bloque de pregunta de selección única con su solución."""
    grado = str(grado_de(etapa))
    for p in preguntas(etapa, areas):
        bloque = {'tipo': 'pregunta', 'modo': 'unica', 'enunciado': texto_de(p), 'opciones': [str(o) for o in p.opciones],
                  'correcta': p.correcta, 'solucion': p.explicacion}
        tema = 'Mi camino · ' + ' · '.join(x for x in [p.tema, p.competencia] if x)
        yield {'bloque': bloque, 'area': AREA_MATERIALES.get(p.area, ''), 'grado': grado, 'tema': tema[:120]}
