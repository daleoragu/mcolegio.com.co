"""Mi camino al saber · Competencias ciudadanas: banco ampliado de 4.° a 9.° (lote b).

Preguntas propias de mcolegio. Siguen la estructura pública de las pruebas del Icfes (conocimientos,
multiperspectivismo, pensamiento sistémico y argumentación), pero ninguna es copia o adaptación de material oficial
ni de libros. Los casos, personajes y cifras son imaginarios.

Cada etapa tiene 120 preguntas: 30 por competencia y 10 por temática en cada competencia. Las temáticas son
Convivencia y paz, Participación y democracia, y Pluralidad e identidad. Cada pregunta trae una pista propia; antes va
la estrategia de la competencia y al final la explicación. La correcta se escribe de primera y aquí se ubica en otra
posición. No se debe cambiar el orden de lo ya publicado (la clave sale del número de la pregunta): solo agregar al final.
"""
from . import camino_ciu_e5, camino_ciu_e7, camino_ciu_e9
from .camino_banco_ciencias import _coma

TEMAS = ['Convivencia y paz', 'Participación y democracia', 'Pluralidad e identidad']
COMP = {'C': 'Conocimientos', 'M': 'Multiperspectivismo', 'S': 'Pensamiento sistémico', 'A': 'Argumentación'}

ESTRATEGIA_NINOS = {
    'C': 'Recuerda qué significa la palabra: ¿qué es ese derecho, deber, norma o institución y para qué sirve?',
    'M': 'Ponte en los zapatos de cada persona del caso: ¿qué quiere y qué siente cada una?',
    'S': 'Piensa en qué causa el problema y a quién más afecta. Si hay una gráfica, mírala con calma.',
    'A': 'Pregúntate si lo que dice la persona tiene buenas razones o si solo es una opinión sin pruebas.',
}
ESTRATEGIA_JOVENES = {
    'C': 'Identifica el derecho, mecanismo o institución de la Constitución y descarta las opciones que lo confunden con otro.',
    'M': 'Reconoce los intereses de cada actor y busca la opción que los considera sin quedarse con una sola mirada.',
    'S': 'Relaciona causas, consecuencias y dimensiones del problema (económica, política, cultural); concluye solo lo que los datos permiten.',
    'A': 'Distingue hechos de opiniones y revisa si la conclusión se apoya en razones y evidencias; busca falacias.',
}
ETAPAS = [
    ('e5', camino_ciu_e5.PREGUNTAS, ESTRATEGIA_NINOS),
    ('e7', camino_ciu_e7.PREGUNTAS, ESTRATEGIA_JOVENES),
    ('e9', camino_ciu_e9.PREGUNTAS, ESTRATEGIA_JOVENES),
]


def _armar(preguntas, estrategia):
    lista = []
    for q in preguntas:
        tema, comp, ctx, enun, ops, expl, pista = q[:7]
        graf = _coma(q[7] if len(q) > 7 else None)
        pos = (len(lista) * 3 + 2) % 4
        ops = list(ops)
        correcta = ops.pop(0)
        ops.insert(pos, correcta)
        lista.append({'comp': COMP[comp], 'tema': TEMAS[tema], 'ctx': ctx, 'enun': enun, 'ops': ops, 'ok': pos,
                      'expl': expl, 'pistas': [estrategia[comp], pista], 'graf': graf})
    return lista


PREGUNTAS = {etapa: {'ciudadanas': _armar(p, est)} for etapa, p, est in ETAPAS}
