"""Mi camino al saber alineado con las pruebas del Icfes (Saber 3.°, 5.°, 7.°, 9.° y 11.°).

Aquí solo hay DATOS DE ESTRUCTURA tomados de las guías de orientación públicas del Icfes (nombres de las competencias,
porcentaje aproximado de preguntas, número de preguntas y tiempo de cada prueba) y los ENLACES a esas guías. No se copia
ni se adapta ninguna pregunta del Icfes: sus publicaciones lo prohíben, y todas las preguntas de mcolegio son propias.

Fuentes (consultadas en diciembre de 2026, www.icfes.gov.co):
- Guía de orientación Saber 11.° 2021, 2025, 2026 y 2026-2 (cuadernillo estándar y tablas de competencias).
- Guías de orientación Saber 3.° 2022, Saber 7.° 2022 y 2023, Saber 9.° 2023, Saber 5.°, 7.° y 9.° 2025.
"""

ICFES = 'https://www.icfes.gov.co'
_W = ICFES + '/wp-content/uploads'

# Competencias de cada prueba con su porcentaje aproximado de preguntas (según la guía más reciente que lo trae).
# El nombre es el que se guarda en PreguntaCamino.competencia; la descripción se muestra al estudiante.
COMPETENCIAS = {
    'e12': {  # No hay prueba en 1.° y 2.°: se prepara con la estructura de Saber 3.°.
        'lectura': [('Literal', 40, 'Recupera información explícita del texto.'),
                    ('Inferencial', 35, 'Comprende el sentido local y global con información implícita.'),
                    ('Crítica', 25, 'Asume una posición frente a la forma y el contenido del texto.')],
        'matematicas': [('Comunicación y representación', 24, 'Lee, usa y relaciona representaciones (números, tablas, gráficas, figuras).'),
                        ('Razonamiento y argumentación', 29, 'Justifica, encuentra patrones y valida afirmaciones.'),
                        ('Resolución de problemas', 47, 'Plantea y resuelve problemas en situaciones cotidianas.')],
    },
    'e3': {  # Saber 3.° 2022
        'lectura': [('Literal', 40, 'Recupera información explícita del texto.'),
                    ('Inferencial', 35, 'Comprende el sentido local y global con información implícita.'),
                    ('Crítica', 25, 'Asume una posición frente a la forma y el contenido del texto.')],
        'matematicas': [('Comunicación y representación', 24, 'Lee, usa y relaciona representaciones (números, tablas, gráficas, figuras).'),
                        ('Razonamiento y argumentación', 29, 'Justifica, encuentra patrones y valida afirmaciones.'),
                        ('Resolución de problemas', 47, 'Plantea y resuelve problemas en situaciones cotidianas.')],
    },
    'e5': {  # Saber 5.° 2025
        'lectura': [('Literal', 30, 'Recupera información explícita del texto.'),
                    ('Inferencial', 40, 'Comprende el sentido local y global con información implícita.'),
                    ('Crítica', 30, 'Asume una posición frente a la forma y el contenido del texto.')],
        'matematicas': [('Comunicación y representación', 25, 'Lee, usa y relaciona representaciones (números, tablas, gráficas, figuras).'),
                        ('Razonamiento y argumentación', 37, 'Justifica, encuentra patrones y valida afirmaciones.'),
                        ('Resolución de problemas', 38, 'Plantea y resuelve problemas en situaciones cotidianas.')],
        'ciencias': [('Uso comprensivo del conocimiento', 33, 'Usa conceptos de las ciencias para entender situaciones.'),
                     ('Explicación de fenómenos', 33, 'Explica por qué y cómo ocurren los fenómenos.'),
                     ('Indagación', 34, 'Plantea preguntas, interpreta datos y saca conclusiones.')],
        'ciudadanas': [('Conocimientos', 27, 'Conoce la Constitución, los derechos y la organización del Estado.'),
                       ('Multiperspectivismo', 27, 'Reconoce y compara las perspectivas de distintos actores.'),
                       ('Pensamiento sistémico', 26, 'Relaciona causas, efectos y dimensiones de un problema.'),
                       ('Argumentación', 20, 'Evalúa la solidez de argumentos en contextos ciudadanos.')],
    },
    'e7': {  # Saber 7.° 2023 (Matemáticas y Lectura) y Saber 9.°/5.° 2025 (Ciencias y Ciudadanas)
        'lectura': [('Literal', 25, 'Recupera información explícita del texto.'),
                    ('Inferencial', 40, 'Comprende el sentido local y global con información implícita.'),
                    ('Crítica', 35, 'Asume una posición frente a la forma y el contenido del texto.')],
        'matematicas': [('Comunicación y representación', 30, 'Lee, usa y relaciona representaciones (números, tablas, gráficas, figuras).'),
                        ('Razonamiento y argumentación', 29, 'Justifica, encuentra patrones y valida afirmaciones.'),
                        ('Resolución de problemas', 41, 'Plantea y resuelve problemas en situaciones cotidianas.')],
        'ciencias': [('Uso comprensivo del conocimiento', 33, 'Usa conceptos de las ciencias para entender situaciones.'),
                     ('Explicación de fenómenos', 33, 'Explica por qué y cómo ocurren los fenómenos.'),
                     ('Indagación', 34, 'Plantea preguntas, interpreta datos y saca conclusiones.')],
        'ciudadanas': [('Conocimientos', 27, 'Conoce la Constitución, los derechos y la organización del Estado.'),
                       ('Multiperspectivismo', 27, 'Reconoce y compara las perspectivas de distintos actores.'),
                       ('Pensamiento sistémico', 26, 'Relaciona causas, efectos y dimensiones de un problema.'),
                       ('Argumentación', 20, 'Evalúa la solidez de argumentos en contextos ciudadanos.')],
    },
    'e9': {  # Saber 9.° 2023 y 2025
        'lectura': [('Literal', 20, 'Recupera información explícita del texto.'),
                    ('Inferencial', 40, 'Comprende el sentido local y global con información implícita.'),
                    ('Crítica', 40, 'Asume una posición frente a la forma y el contenido del texto.')],
        'matematicas': [('Comunicación y representación', 26, 'Lee, usa y relaciona representaciones (números, tablas, gráficas, figuras).'),
                        ('Razonamiento y argumentación', 14, 'Justifica, encuentra patrones y valida afirmaciones.'),
                        ('Resolución de problemas', 60, 'Plantea y resuelve problemas en situaciones cotidianas.')],
        'ciencias': [('Uso comprensivo del conocimiento', 33, 'Usa conceptos de las ciencias para entender situaciones.'),
                     ('Explicación de fenómenos', 33, 'Explica por qué y cómo ocurren los fenómenos.'),
                     ('Indagación', 34, 'Plantea preguntas, interpreta datos y saca conclusiones.')],
        'ciudadanas': [('Conocimientos', 27, 'Conoce la Constitución, los derechos y la organización del Estado.'),
                       ('Multiperspectivismo', 27, 'Reconoce y compara las perspectivas de distintos actores.'),
                       ('Pensamiento sistémico', 26, 'Relaciona causas, efectos y dimensiones de un problema.'),
                       ('Argumentación', 20, 'Evalúa la solidez de argumentos en contextos ciudadanos.')],
    },
    'e11': {  # Saber 11.° 2026-2
        'lectura': [('Contenidos locales', 25, 'Identifica y entiende los contenidos locales que conforman un texto.'),
                    ('Sentido global', 42, 'Comprende cómo se articulan las partes de un texto para darle un sentido global.'),
                    ('Reflexión y evaluación', 33, 'Reflexiona a partir de un texto y evalúa su contenido.')],
        'matematicas': [('Interpretación y representación', 34, 'Comprende y transforma información en tablas, gráficas y expresiones.'),
                        ('Formulación y ejecución', 43, 'Plantea y ejecuta estrategias para resolver problemas.'),
                        ('Argumentación', 23, 'Valida o refuta afirmaciones y procedimientos.')],
        'sociales': [('Pensamiento social', 30, 'Usa conceptos de las ciencias sociales y la Constitución.'),
                     ('Interpretación y análisis de perspectivas', 40, 'Analiza argumentos, fuentes y posturas de distintos actores.'),
                     ('Pensamiento reflexivo y sistémico', 30, 'Relaciona dimensiones y evalúa usos y efectos de soluciones.')],
        'ciencias': [('Uso comprensivo del conocimiento', 30, 'Usa conceptos de biología, física y química para entender situaciones.'),
                     ('Explicación de fenómenos', 30, 'Explica cómo y por qué ocurren los fenómenos naturales.'),
                     ('Indagación', 40, 'Plantea preguntas, diseña procedimientos e interpreta datos.')],
        'ingles': [('Parte 1: vocabulario', 11, 'Relaciona descripciones con palabras.'),
                   ('Parte 2: avisos', 11, 'Reconoce dónde aparece un aviso y para qué sirve.'),
                   ('Parte 3: conversaciones', 11, 'Escoge la respuesta adecuada en una conversación corta.'),
                   ('Parte 4: gramática en texto', 18, 'Completa un texto con la palabra gramaticalmente correcta.'),
                   ('Parte 5: lectura literal', 16, 'Comprende la información explícita de un texto.'),
                   ('Parte 6: lectura inferencial', 11, 'Infiere la intención del autor y las ideas del texto.'),
                   ('Parte 7: vocabulario y gramática', 22, 'Completa un texto escogiendo la palabra adecuada.')],
    },
}

# Formato oficial del cuadernillo estándar (número de preguntas por prueba y tiempo total).
FORMATO = {
    'e3': {'prueba': 'Saber 3.°', 'fuente': 'Guía de orientación Saber 3.° 2022',
           'pruebas': {'matematicas': 36, 'lectura': 36}, 'tiempo': '2 h 40 min (incluye cuestionario)'},
    'e5': {'prueba': 'Saber 5.°', 'fuente': 'Guía de orientación Saber 5.° 2025',
           'pruebas': {'matematicas': 24, 'ciencias': 24, 'lectura': 24, 'ciudadanas': 24},
           'tiempo': '3 h 15 min por grupo (cada estudiante presenta dos pruebas)'},
    'e7': {'prueba': 'Saber 7.°', 'fuente': 'Guía de orientación Saber 7.° 2023',
           'pruebas': {'matematicas': 36, 'lectura': 36, 'ciencias': 30, 'ciudadanas': 30},
           'tiempo': '4 h 55 min (incluye cuestionario)',
           'nota': 'En 2025, Saber 7.° evaluó Competencias en Tecnología e Informática (34 preguntas).'},
    'e9': {'prueba': 'Saber 9.°', 'fuente': 'Guía de orientación Saber 9.° 2025',
           'pruebas': {'matematicas': 24, 'ciencias': 24, 'lectura': 24, 'ciudadanas': 24},
           'tiempo': '3 h 15 min por grupo (cada estudiante presenta dos pruebas)'},
    'e11': {'prueba': 'Saber 11.°', 'fuente': 'Guía de orientación Saber 11.° 2026-2',
            'pruebas': {'matematicas': 50, 'lectura': 41, 'sociales': 50, 'ciencias': 58, 'ingles': 55},
            'tiempo': 'Dos sesiones de 4 h 30 min'},
}
FORMATO['e12'] = dict(FORMATO['e3'], prueba='Saber 3.° (para llegar preparado)')

# Guías oficiales por año: solo se enlazan (no se copian).
GUIAS = {
    'e3': [('Guía de orientación Saber 3.° 2022', f'{_W}/2024/11/Guia-de-orientacion-Saber-3-2022.pdf'),
           ('Marco de referencia de Lenguaje (Saber 3.°, 5.°, 7.° y 9.°)', f'{_W}/2024/11/Marco-de-Referencia-Competencias-Comunicativas-en-Lenguaje-Saber-3579.pdf'),
           ('Marco de referencia de Matemáticas (Saber 3.°, 5.°, 7.° y 9.°)', f'{_W}/2024/11/Marco-de-Referencia-Matematicas-Saber-3579.pdf')],
    'e5': [('Guía de orientación Saber 5.° 2025', f'{_W}/2025/09/07-octubre-guia-de-orientacion-saber-5-2025.pdf'),
           ('Marco de referencia de Ciencias Naturales (Saber 3.°, 5.°, 7.° y 9.°)', f'{_W}/2024/11/Marco-de-Referencia-Ciencias-Naturales-y-Educacion-Ambiental-Saber-3579.pdf'),
           ('Marco de referencia de Competencias Ciudadanas (Saber 3.°, 5.°, 7.° y 9.°)', f'{_W}/2024/11/Marco-de-Referencia-Competencias-Ciudadanas-Saber-3579.pdf')],
    'e7': [('Guía de orientación Saber 7.° 2025', f'{_W}/2025/09/07-octubre-guia-de-orientacion-saber-7-2025.pdf'),
           ('Guía de orientación Saber 7.° 2023', f'{_W}/2024/11/05-Abril_Guia-de-orientacion-Saber-7.o_2023.pdf'),
           ('Guía de orientación Saber 7.° 2022', f'{_W}/2024/11/Guia-de-orientacion-Saber-7-2022.pdf')],
    'e9': [('Guía de orientación Saber 9.° 2025', f'{_W}/2025/09/07-octubre-guia-de-orientacion-saber-9-2025.pdf'),
           ('Guía de orientación Saber 9.° 2023', f'{_W}/2024/11/05-Abril_Guia-de-orientacion-Saber-9.o_2023.pdf')],
    'e11': [('Guía de orientación Saber 11.° 2026-2', f'{_W}/2026/12/guia-orientacion-saber-11-2026-2.pdf'),
            ('Guía de orientación Saber 11.° 2026', f'{_W}/2025/12/02-diciembre-guia-de-orientacion-saber-11-2026.pdf'),
            ('Guía de orientación Saber 11.° 2025', f'{_W}/2025/04/30-abril-guia-orientacion-saber-11o-2025-2.pdf'),
            ('Guía de orientación Saber 11.° 2021', f'{_W}/2024/11/Guia-de-orientacion-Saber-11.%C2%B0-2021-1-Pdf-accesible.pdf'),
            ('Marcos de referencia de Saber 11.°', f'{ICFES}/evaluaciones-icfes/saber-11/marcos-de-referencia-examen-saber-11/'),
            ('Familiarízate con el examen (cuadernillos del Icfes)', f'{ICFES}/evaluaciones-icfes/saber-11/familiarizate-con-el-examen-saber-11/')],
}
GUIAS['e12'] = GUIAS['e3']
for _e in ('e3', 'e5', 'e7', 'e9'):
    GUIAS[_e] = GUIAS[_e] + [('Pruebas Saber 3.°, 5.°, 7.° y 9.° (página del Icfes)', f'{ICFES}/evaluaciones-icfes/pruebas-saber-3-5-7-y-9/')]

# Cómo pasar las etiquetas viejas del banco a las competencias del Icfes (la etiqueta vieja queda como tema).
_LEC_3579 = {'Literal': 'Literal', 'Inferencial': 'Inferencial', 'Global': 'Inferencial', 'Cohesión': 'Inferencial',
             'Vocabulario': 'Inferencial', 'Uso del lenguaje': 'Inferencial', 'Literatura': 'Inferencial',
             'Crítica': 'Crítica', 'Tipo de texto': 'Crítica', 'Intención del texto': 'Crítica', 'Intención': 'Crítica'}
_MAT_3579 = {'Comunicación': 'Comunicación y representación', 'Datos': 'Comunicación y representación',
             'Razonamiento': 'Razonamiento y argumentación', 'Resolución': 'Resolución de problemas',
             'Medición': 'Resolución de problemas', 'Aleatorio': 'Resolución de problemas', 'Geometría': 'Resolución de problemas'}
_CIE = {'Uso del conocimiento': 'Uso comprensivo del conocimiento', 'Explicación': 'Explicación de fenómenos',
        'Indagación': 'Indagación'}
_CIU = {'Conocimientos': 'Conocimientos', 'Derechos': 'Conocimientos', 'Participación': 'Conocimientos',
        'Pluralidad': 'Multiperspectivismo', 'Multiperspectiva': 'Multiperspectivismo', 'Convivencia': 'Multiperspectivismo',
        'Pensamiento sistémico': 'Pensamiento sistémico'}
RENOMBRAR = {
    'lectura': {'e11': {'Global': 'Sentido global', 'Intención': 'Sentido global', 'Crítica': 'Reflexión y evaluación',
                        'Relación entre textos': 'Reflexión y evaluación', 'Literal': 'Contenidos locales'},
                '*': _LEC_3579},
    'matematicas': {'e11': {'Resolución': 'Formulación y ejecución', 'Geometría': 'Formulación y ejecución',
                            'Razonamiento': 'Argumentación', 'Aleatorio': 'Interpretación y representación',
                            'Datos': 'Interpretación y representación', 'Comunicación': 'Interpretación y representación'},
                    '*': _MAT_3579},
    'ciencias': {'*': _CIE},
    'ciudadanas': {'*': _CIU},
    'sociales': {'*': {'Conocimientos': 'Pensamiento social', 'Pensamiento histórico': 'Pensamiento social',
                       'Multiperspectiva': 'Interpretación y análisis de perspectivas',
                       'Pensamiento sistémico': 'Pensamiento reflexivo y sistémico'}},
    'ingles': {'*': {'Signs': 'Parte 2: avisos', 'Conversation': 'Parte 3: conversaciones',
                     'Grammar': 'Parte 4: gramática en texto', 'Reading': 'Parte 5: lectura literal'}},
}


def competencia_icfes(etapa, area, vieja):
    tabla = RENOMBRAR.get(area, {})
    return (tabla.get(etapa) or tabla.get('*') or {}).get(vieja, vieja)


def pesos(etapa, area):
    """{competencia: porcentaje} oficial de la prueba (vacío si no hay)."""
    return {n: p for n, p, _ in COMPETENCIAS.get(etapa, {}).get(area, [])}


def descripcion(etapa, area, comp):
    for n, _, d in COMPETENCIAS.get(etapa, {}).get(area, []):
        if n == comp:
            return d
    return ''


def renombrar_banco(modelo):
    """Pone en cada pregunta la competencia del Icfes; la etiqueta anterior pasa al tema si estaba vacío."""
    n = 0
    for p in modelo.objects.all():
        nueva = competencia_icfes(p.etapa, p.area, p.competencia)
        if nueva != p.competencia:
            if not p.tema:
                p.tema = p.competencia
            p.competencia = nueva
            p.save(update_fields=['competencia', 'tema'])
            n += 1
    return n
