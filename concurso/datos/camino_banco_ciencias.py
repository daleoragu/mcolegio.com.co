"""Mi camino al saber · Ciencias naturales: banco ampliado de 4.° a 11.° (lote b).

Preguntas propias de mcolegio. Siguen la estructura pública de las pruebas del Icfes (uso comprensivo del
conocimiento científico, explicación de fenómenos e indagación), pero ninguna es copia o adaptación de material
oficial ni de libros.

Cada etapa tiene 90 preguntas: 30 por competencia y 10 por temática (estilo Khan Academy de los retos).
En 4.° a 9.° las temáticas son los componentes Entorno vivo, Entorno físico y Ciencia, tecnología y sociedad;
en Saber 11, Biología, Física y Química. Cada pregunta trae una pista propia; antes va la estrategia de la
competencia y al final la explicación. La correcta se escribe de primera y aquí se ubica en otra posición.
No se debe cambiar el orden de lo ya publicado (la clave sale del número de la pregunta): solo agregar al final.
"""
import re

from . import camino_cie_e5, camino_cie_e7, camino_cie_e9, camino_cie_e11

TEMAS_BASICA = ['Entorno vivo', 'Entorno físico', 'Ciencia, tecnología y sociedad']
TEMAS_SABER11 = ['Biología', 'Física', 'Química']
COMP = {'U': 'Uso comprensivo del conocimiento', 'E': 'Explicación de fenómenos', 'I': 'Indagación'}

ESTRATEGIA_NINOS = {
    'U': 'Recuerda qué significa la palabra o el concepto de la pregunta y busca la opción que lo usa bien.',
    'E': 'Piensa por qué pasa: busca la causa que de verdad produce lo que se describe.',
    'I': 'Fíjate en qué se cambia, qué se mide o qué muestran los datos. Escoge lo que los datos sí dicen.',
}
ESTRATEGIA_JOVENES = {
    'U': 'Identifica el concepto científico que está en juego y descarta las opciones que lo usan mal o lo confunden con otro.',
    'E': 'Busca la explicación que relaciona causa y efecto con un concepto científico, no la que solo describe lo que pasa.',
    'I': 'Identifica la variable que cambia, la que se mide y lo que se mantiene igual; concluye solo lo que los datos permiten.',
}
ETAPAS = [
    ('e5', camino_cie_e5.PREGUNTAS, TEMAS_BASICA, ESTRATEGIA_NINOS),
    ('e7', camino_cie_e7.PREGUNTAS, TEMAS_BASICA, ESTRATEGIA_JOVENES),
    ('e9', camino_cie_e9.PREGUNTAS, TEMAS_BASICA, ESTRATEGIA_JOVENES),
    ('e11', camino_cie_e11.PREGUNTAS, TEMAS_SABER11, ESTRATEGIA_JOVENES),
]


def _coma(graf):
    """En las tablas, los decimales se escriben con coma (0,2), como se usa en Colombia."""
    if graf and graf.get('tipo') == 'tabla':
        graf = dict(graf, filas=[[re.sub(r'^(-?\d+)\.(\d{1,2})$', r'\1,\2', c) for c in f] for f in graf['filas']])
    return graf


def _armar(preguntas, temas, estrategia):
    lista = []
    for q in preguntas:
        tema, comp, ctx, enun, ops, expl, pista = q[:7]
        graf = _coma(q[7] if len(q) > 7 else None)
        pos = (len(lista) * 3 + 2) % 4
        ops = list(ops)
        correcta = ops.pop(0)
        ops.insert(pos, correcta)
        lista.append({'comp': COMP[comp], 'tema': temas[tema], 'ctx': ctx, 'enun': enun, 'ops': ops, 'ok': pos,
                      'expl': expl, 'pistas': [estrategia[comp], pista], 'graf': graf})
    return lista


PREGUNTAS = {etapa: {'ciencias': _armar(p, temas, est)} for etapa, p, temas, est in ETAPAS}
