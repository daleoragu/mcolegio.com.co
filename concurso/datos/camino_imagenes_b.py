"""Ilustraciones de los bancos ampliados (lote b) de Mi camino al saber, con su prompt, en lotes de 20 por área.

- Lectura: una imagen por texto (la comparten las 6 preguntas del texto): 15 por etapa.
- Ciencias: las preguntas con una situación (sin tabla ni gráfica, que las dibuja la plataforma).
- Ciudadanas y Matemáticas (1.° a 5.°): 20 por etapa, repartidas entre temáticas y competencias.
- Sociales e Inglés (Saber 11): 20 cada una. En Inglés no se ilustran las preguntas de inferencia (la imagen daría la
  respuesta), ni las de vocabulario y gramática, ni los avisos (el aviso es el texto).
- Contextos regionales (lote r): una por pregunta, con el paisaje y la vida de su región; los prompts van por región.

El prompt sale de la situación de la pregunta, así que no hay que escribirlo a mano. El nombre del archivo es estable
(sale de la clave de la pregunta), de modo que basta con guardar <nombre>.webp en concurso/static/concurso/camino/img/.
"""
import re

from .camino_bancos import BANCOS

GRADOS = {'e12': '1.° y 2.°', 'e3': '3.°', 'e5': '4.° y 5.°', 'e7': '6.° y 7.°', 'e9': '8.° y 9.°', 'e11': '10.° y 11.°'}
AREAS = {'lectura': 'Lectura', 'ciencias': 'Ciencias naturales', 'ciudadanas': 'Competencias ciudadanas',
         'matematicas': 'Matemáticas', 'sociales': 'Sociales y ciudadanas', 'ingles': 'Inglés'}
POR_ETAPA = 20
CUIDADO = {
    'lectura': 'Que la escena muestre el tema del texto sin revelar el final ni la respuesta a las preguntas.',
    'ciencias': 'Representación científicamente correcta; que la imagen no dé la respuesta ni muestre datos.',
    'ciudadanas': 'Escena respetuosa y tranquila, sin violencia explícita, armas, sangre ni burlas visibles; '
                  'que no se pueda reconocer a ninguna persona real.',
    'matematicas': 'Que NO se vea una cantidad exacta de objetos ni números: la imagen ambienta la situación, '
                   'los datos están en el enunciado.',
    'sociales': 'Escena respetuosa, sin violencia explícita, armas, sangre ni símbolos de partidos o grupos armados; '
                'que no se pueda reconocer a ninguna persona ni lugar real.',
    'ingles': 'Que la escena ambiente la situación sin mostrar la respuesta; sin palabras ni letreros en la imagen.',
}
PAISAJE = {
    'caribe': 'paisaje del Caribe colombiano (playas, ciénagas, manglares, calor, casas coloridas, palmeras)',
    'andina': 'paisaje andino colombiano (montañas verdes, cafetales, páramos con frailejones, pueblos de tejas)',
    'pacifica': 'paisaje del Pacífico colombiano (selva húmeda, ríos, manglares, casas de madera sobre pilotes, lluvia)',
    'orinoquia': 'paisaje de los Llanos Orientales (sabanas planas, morichales, ganado, atardeceres amplios)',
    'amazonia': 'paisaje de la Amazonía colombiana (selva espesa, grandes ríos, canoas, malocas y chagras)',
    'insular': 'paisaje de San Andrés y Providencia (mar de varios azules, arrecifes, casas de madera de colores)',
}
SIN_IMAGEN = {'Parte 2: avisos', 'Parte 6: lectura inferencial', 'Parte 7: vocabulario y gramática'}


def _plano(md):
    texto = re.sub(r'\*\*|__', '', md or '')
    return re.sub(r'\s+', ' ', ' '.join(l for l in texto.splitlines() if not l.strip().startswith(('|', '#')))).strip()


def _corto(texto, n):
    """Corta en el final de una oración, sin pasar de n caracteres."""
    if len(texto) <= n:
        return texto
    corte = texto[:n]
    fin = max(corte.rfind('. '), corte.rfind('? '), corte.rfind('! '))
    return (corte[:fin + 1] if fin > n // 3 else corte.rsplit(' ', 1)[0] + '…').strip()


def _titulo(md):
    m = re.search(r'^#{1,6}\s*(.+)$', md or '', re.M)
    return m.group(1).strip() if m else ''


def _apta(q):
    ctx = q.get('ctx') or ''
    return len(ctx) >= 60 and not q.get('graf') and '|' not in ctx and q.get('comp') not in SIN_IMAGEN


def _repartir(lista, n):
    """n elementos repartidos a lo largo de la lista (que viene ordenada por temática y competencia)."""
    if len(lista) <= n:
        return lista
    return [lista[round(j * (len(lista) - 1) / (n - 1))] for j in range(n)]


def _armar():
    imagenes = {}
    for etiqueta, banco in BANCOS:
        for etapa, areas in banco.items():
            for area, lista in areas.items():
                if etiqueta == 'r':  # contextos regionales: todas las preguntas, con el paisaje de su región
                    for i, q in enumerate(lista, 1):
                        clave = f'{etapa}-{area[:3]}-{etiqueta}{i:03d}'
                        escena = _corto(_plano(q['ctx']), 380)
                        imagenes[clave] = (
                            [clave], f'Ilustración de la situación: {_corto(escena, 150)}'[:200],
                            f'Ilustración para una pregunta de {AREAS[area]} de {GRADOS[etapa]} ({q.get("tema", "")}), '
                            f'ambientada en el {PAISAJE[q["zona"]]}. Situación: {escena} {CUIDADO[area]}')
                    continue
                if area not in AREAS or (area == 'matematicas' and etapa not in ('e12', 'e3', 'e5')) or \
                        (area in ('sociales', 'ingles') and etapa != 'e11'):
                    continue
                cortas = area[:3]
                numeradas = [(i, q) for i, q in enumerate(lista, 1)]
                if area == 'lectura':
                    textos = {}
                    for i, q in numeradas:
                        if q.get('ctx'):
                            textos.setdefault(q['ctx'], []).append(f'{etapa}-{cortas}-{etiqueta}{i:03d}')
                    for n, (ctx, claves) in enumerate(textos.items(), 1):
                        titulo = _titulo(ctx) or f'Texto {n}'
                        cuerpo = _corto(_plano(ctx), 420)
                        imagenes[f'{etapa}-lec-t{n:02d}'] = (
                            claves, f'Ilustración del texto «{titulo}».'[:200],
                            f'Ilustración para el texto «{titulo}», que leen estudiantes de {GRADOS[etapa]}. '
                            f'Escena principal del texto: {cuerpo} {CUIDADO[area]}')
                    continue
                aptas = [(i, q) for i, q in numeradas if _apta(q)]
                if area != 'ciencias':
                    aptas = _repartir(aptas, POR_ETAPA)
                for i, q in aptas:
                    clave = f'{etapa}-{cortas}-{etiqueta}{i:03d}'
                    escena = _corto(_plano(q['ctx']).replace(' _ ', ' … '), 380)
                    imagenes[clave] = (
                        [clave], f'Ilustración de la situación: {_corto(escena, 150)}'[:200],
                        f'Ilustración para una pregunta de {AREAS[area]} de {GRADOS[etapa]} ({q.get("tema", "")}). '
                        f'Situación: {escena} {CUIDADO[area]}')
    return imagenes


IMAGENES = _armar()


def lotes(area, tam=20):
    """[(número de lote, [(nombre, prompt)])] del área, en el orden de las etapas (sin los contextos regionales)."""
    lista = [(k, v[2]) for k, v in IMAGENES.items() if k.split('-')[1] == area[:3] and '-r' not in k]
    return [(n // tam + 1, lista[n:n + tam]) for n in range(0, len(lista), tam)]


def lotes_region():
    """{región: [(nombre, prompt)]} de los contextos regionales: un lote por región."""
    from .camino_bancos import BANCOS as _B
    por = {}
    for etiqueta, banco in _B:
        if etiqueta != 'r':
            continue
        for etapa, areas in banco.items():
            for area, lista in areas.items():
                for i, q in enumerate(lista, 1):
                    k = f'{etapa}-{area[:3]}-r{i:03d}'
                    por.setdefault(q['zona'], []).append((k, IMAGENES[k][2]))
    return por
