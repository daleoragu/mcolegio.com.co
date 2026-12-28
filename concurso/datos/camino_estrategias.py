"""Mi camino al saber: la primera pista de una pregunta que no tiene pistas propias.

Es una estrategia de la competencia (cómo pensar este tipo de pregunta), escrita por mcolegio; no revela la respuesta.
"""

POR_COMPETENCIA = {
    'lectura': {
        'Literal': 'La respuesta está escrita en el texto. Busca la parte que habla de lo que te preguntan y léela otra vez con calma.',
        'Inferencial': 'La respuesta no está escrita tal cual: júntala con pistas del texto. Pregúntate qué se puede concluir de lo que sí dice.',
        'Crítica': 'Piensa en la intención del autor y en la forma del texto: ¿para qué lo escribió, a quién le habla y qué opina?',
        'Contenidos locales': 'Concéntrate en la palabra, la frase o el párrafo que te señalan y en lo que está justo antes y después.',
        'Sentido global': 'Piensa en el texto completo: ¿cuál es la idea que une todos los párrafos y cómo se relacionan entre sí?',
        'Reflexión y evaluación': 'Evalúa el texto: ¿qué tan sólidos son sus argumentos, qué supone el autor y qué opinión defiende?',
    },
    'matematicas': {
        'Comunicación y representación': 'Identifica qué datos muestra la tabla, la gráfica o la figura y qué representa cada número.',
        'Razonamiento y argumentación': 'Pon a prueba cada afirmación con un ejemplo: si encuentras uno que la contradice, no es válida.',
        'Resolución de problemas': 'Escribe los datos, decide qué operación los relaciona y resuelve paso a paso. Al final revisa si el resultado tiene sentido.',
        'Interpretación y representación': 'Lee con cuidado los ejes, las unidades y los encabezados antes de comparar los valores.',
        'Formulación y ejecución': 'Plantea la ecuación o el procedimiento con los datos y resuélvelo con orden. Comprueba tu resultado en el enunciado.',
        'Argumentación': 'Revisa si el razonamiento sirve siempre o solo en algunos casos. Busca un contraejemplo.',
    },
    'ciencias': {
        'Uso comprensivo del conocimiento': 'Recuerda el concepto de ciencias que explica la situación y aplícalo a los datos que te dan.',
        'Explicación de fenómenos': 'Piensa en la causa: ¿qué proceso o qué ley hace que ocurra lo que se describe?',
        'Indagación': 'Fíjate en qué variable cambia, qué se mide y qué se mantiene igual en el experimento. Las conclusiones deben salir de los datos.',
    },
    'ciudadanas': {
        'Conocimientos': 'Recuerda qué dice la Constitución sobre ese derecho, deber o institución, y para qué sirve cada mecanismo.',
        'Multiperspectivismo': 'Ponte en el lugar de cada persona o grupo: ¿qué le interesa a cada uno y por qué?',
        'Pensamiento sistémico': 'Busca las relaciones: ¿qué causa el problema y a quiénes o a qué más afecta?',
        'Argumentación': 'Distingue entre una opinión y un argumento con razones. ¿La conclusión se apoya en lo que se dice?',
    },
    'sociales': {
        'Pensamiento social': 'Recuerda los conceptos de ciencias sociales y de la Constitución que se relacionan con la situación.',
        'Interpretación y análisis de perspectivas': 'Identifica quién habla, qué intereses tiene y en qué se diferencia de los otros actores.',
        'Pensamiento reflexivo y sistémico': 'Relaciona las dimensiones del problema (económica, política, ambiental, cultural) y sus consecuencias.',
    },
    'ingles': {
        'Parte 1: vocabulario': 'Think about where you would see this word or sign and what it is used for.',
        'Parte 2: avisos': 'Read the notice and imagine where it is. What does it want people to do?',
        'Parte 3: conversaciones': 'Read the first line again. Which answer is a natural reply in a real conversation?',
        'Parte 4: gramática en texto': 'Look at the words before and after the gap: they tell you the tense and the kind of word you need.',
        'Parte 5: lectura literal': 'The answer is in the text. Find the sentence that talks about it.',
        'Parte 6: lectura inferencial': 'The answer is not written directly. What can you conclude from the text?',
        'Parte 7: vocabulario y gramática': 'Read the whole sentence: the right word must fit both the meaning and the grammar.',
    },
}

GENERAL = 'Lee otra vez la pregunta y descarta primero las opciones que con seguridad no son.'


def estrategia(area, competencia):
    return POR_COMPETENCIA.get(area, {}).get(competencia) or GENERAL
