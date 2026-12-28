"""Mi camino al saber · Lectura: banco ampliado de 1.° a 11.° (lote b).

Textos y preguntas propios de mcolegio. Siguen la estructura pública de las pruebas del Icfes (lectura literal,
inferencial y crítica; en Saber 11, contenidos locales, sentido global y reflexión y evaluación), pero ningún texto
ni pregunta es copia o adaptación de material oficial ni de libros.

Cada etapa tiene 15 textos (5 por tipo de texto) y 6 preguntas por texto: 2 literales, 2 inferenciales y 2 críticas.
Así cada competencia tiene 30 preguntas, 10 por tipo de texto, como pide el estilo Khan Academy de los retos.
Cada pregunta trae una pista propia; antes va la estrategia de la competencia y al final la explicación.
Las opciones se escriben con la correcta de primera; aquí se ubica en una posición distinta en cada pregunta.
No se debe cambiar el orden de lo ya publicado (la clave sale del número de la pregunta): solo agregar al final.
"""
from . import camino_lec_e12, camino_lec_e3, camino_lec_e5, camino_lec_e7, camino_lec_e9, camino_lec_e11

TEMAS_PRIMARIA = ['Textos narrativos', 'Textos informativos', 'Textos de la vida diaria']
TEMAS_SECUNDARIA = ['Textos literarios', 'Textos informativos', 'Textos argumentativos']

COMP_BASICA = {'L': 'Literal', 'I': 'Inferencial', 'C': 'Crítica'}
COMP_SABER11 = {'L': 'Contenidos locales', 'I': 'Sentido global', 'C': 'Reflexión y evaluación'}

# La primera pista de cada pregunta es la estrategia de su competencia (en palabras de cada edad).
ESTRATEGIA_NINOS = {
    'L': 'La respuesta está escrita en el texto. Vuelve a leer la parte que habla de eso.',
    'I': 'La respuesta no está escrita igualita. Junta lo que dice el texto y piensa qué quiere decir.',
    'C': 'Piensa para qué se escribió el texto y qué razones da. Descarta lo que el texto no dice.',
}
ESTRATEGIA_JOVENES = {
    'L': 'La respuesta está en el texto: ubica el párrafo que trata ese punto y léelo otra vez con calma.',
    'I': 'La respuesta no está escrita de forma directa: relaciona dos o más ideas del texto y saca una conclusión que el texto respalde.',
    'C': 'Evalúa el texto: piensa en su propósito, en las razones que da y en si las opciones se apoyan en lo que dice.',
}
ESTRATEGIA_SABER11 = {
    'L': 'Contenidos locales: fíjate en la frase o la palabra que pregunta y en lo que la rodea; el sentido sale del contexto inmediato.',
    'I': 'Sentido global: piensa en el texto completo, su idea central, su estructura y la intención de quien lo escribe.',
    'C': 'Reflexión y evaluación: valora los argumentos, las evidencias y el punto de vista; descarta lo que el texto no sostiene.',
}

ETAPAS = [
    ('e12', camino_lec_e12.TEXTOS, TEMAS_PRIMARIA, COMP_BASICA, ESTRATEGIA_NINOS),
    ('e3', camino_lec_e3.TEXTOS, TEMAS_PRIMARIA, COMP_BASICA, ESTRATEGIA_NINOS),
    ('e5', camino_lec_e5.TEXTOS, TEMAS_PRIMARIA, COMP_BASICA, ESTRATEGIA_NINOS),
    ('e7', camino_lec_e7.TEXTOS, TEMAS_SECUNDARIA, COMP_BASICA, ESTRATEGIA_JOVENES),
    ('e9', camino_lec_e9.TEXTOS, TEMAS_SECUNDARIA, COMP_BASICA, ESTRATEGIA_JOVENES),
    ('e11', camino_lec_e11.TEXTOS, TEMAS_SECUNDARIA, COMP_SABER11, ESTRATEGIA_SABER11),
]


def _armar(textos, temas, comps, estrategia):
    lista = []
    for texto in textos:
        tema, titulo, cuerpo, preguntas = texto[:4]
        graf = texto[4] if len(texto) > 4 else None
        ctx = f'### {titulo}\n\n{cuerpo.strip()}'
        for comp, enun, ops, expl, pista in preguntas:
            pos = (len(lista) * 3 + 1) % 4
            ops = list(ops)
            correcta = ops.pop(0)
            ops.insert(pos, correcta)
            lista.append({'comp': comps[comp], 'tema': temas[tema], 'ctx': ctx, 'enun': enun, 'ops': ops, 'ok': pos,
                          'expl': expl, 'pistas': [estrategia[comp], pista], 'graf': graf})
    return lista


PREGUNTAS = {etapa: {'lectura': _armar(t, temas, comps, est)} for etapa, t, temas, comps, est in ETAPAS}
