"""Mi camino al saber · Sociales y ciudadanas e Inglés de Saber 11: banco ampliado (lote b).

Preguntas propias de mcolegio. Siguen la estructura pública de la prueba (en Sociales, sus tres competencias; en
Inglés, sus siete partes), pero ninguna es copia o adaptación de material oficial ni de libros. Casos, personajes y
cifras de las situaciones son imaginarios.

Sociales: 90 preguntas, 30 por competencia y 10 por temática (Historia y memoria; Estado, Constitución y
ciudadanía; Economía, ambiente y territorio). Inglés: 90 preguntas repartidas en las siete partes; en Inglés la
temática es la parte. Cada pregunta trae una pista propia; antes va la estrategia de la competencia y al final la
explicación. La correcta se escribe de primera y aquí se ubica en otra posición. No se debe cambiar el orden de lo
ya publicado (la clave sale del número de la pregunta): solo agregar al final.
"""
from . import camino_ing_e11, camino_soc_e11
from .camino_banco_ciencias import _coma
from .camino_estrategias import POR_COMPETENCIA

TEMAS_SOCIALES = ['Historia y memoria', 'Estado, Constitución y ciudadanía', 'Economía, ambiente y territorio']
COMP_SOCIALES = {'P': 'Pensamiento social', 'I': 'Interpretación y análisis de perspectivas',
                 'R': 'Pensamiento reflexivo y sistémico'}
PARTES_INGLES = list(POR_COMPETENCIA['ingles'])


def _ubicar(lista, ops):
    pos = (len(lista) * 3 + 1) % 4
    ops = list(ops)
    correcta = ops.pop(0)
    ops.insert(pos, correcta)
    return ops, pos


def _sociales():
    lista = []
    for q in camino_soc_e11.PREGUNTAS:
        tema, comp, ctx, enun, ops, expl, pista = q[:7]
        ops, pos = _ubicar(lista, ops)
        c = COMP_SOCIALES[comp]
        lista.append({'comp': c, 'tema': TEMAS_SOCIALES[tema], 'ctx': ctx, 'enun': enun, 'ops': ops, 'ok': pos,
                      'expl': expl, 'pistas': [POR_COMPETENCIA['sociales'][c], pista],
                      'graf': _coma(q[7] if len(q) > 7 else None)})
    return lista


def _ingles():
    lista = []
    for parte, ctx, enun, ops, expl, pista in camino_ing_e11.PREGUNTAS:
        ops, pos = _ubicar(lista, ops)
        c = PARTES_INGLES[parte]
        lista.append({'comp': c, 'tema': c, 'ctx': ctx, 'enun': enun, 'ops': ops, 'ok': pos, 'expl': expl,
                      'pistas': [POR_COMPETENCIA['ingles'][c], pista], 'graf': None})
    return lista


PREGUNTAS = {'e11': {'sociales': _sociales(), 'ingles': _ingles()}}
