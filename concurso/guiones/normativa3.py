"""Videos de pizarra: normatividad educativa (tanda 7b). Situaciones y preguntas propias, datos ficticios.
Cada dato normativo sale del texto oficial guardado en concurso/datos/normas."""

VIDEOS = [
    {
        'seccion': 'normativa', 'tema': 'Régimen disciplinario', 'titulo': 'Faltas y sanciones disciplinarias',
        'guia': 'coordinador',
        'escenas': [
            ('portada', {'sub': 'Ley 1952 de 2019, Código General Disciplinario',
                         'narra': 'Hola. Los docentes y directivos oficiales son servidores públicos, y responden '
                                  'disciplinariamente según el Código General Disciplinario, la Ley 1952 de 2019. Veamos qué es una '
                                  'falta y qué sanciones existen.'}),
            ('ideas', {'t': 'Qué es una falta disciplinaria', 'icono': 'banco-c-soc-balanza',
                       'p': ['Incumplir deberes o extralimitarse en derechos y funciones.',
                             'Incurrir en prohibiciones.',
                             'Violar el régimen de inhabilidades, incompatibilidades, impedimentos y conflicto de intereses.'],
                       'narra': 'El artículo 26 dice que hay falta disciplinaria cuando se incurre en conductas que impliquen '
                                'incumplir deberes, extralimitarse en el ejercicio de derechos y funciones, incurrir en '
                                'prohibiciones, o violar el régimen de inhabilidades, incompatibilidades, impedimentos y conflicto '
                                'de intereses, sin estar amparado por una causal de exclusión de responsabilidad.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'Un docente pregunta si dejar de hacer algo puede ser falta, aunque no haya hecho nada indebido.',
                           'd': [('docente-matematicas-piensa', 'Si yo no hago nada, ¿cómo voy a cometer una falta?'),
                                 ('coordinador-explica', 'La falta puede ser por acción o por omisión en los deberes del cargo.')],
                           'narra': 'Veamos una duda frecuente en la sala de profesores.'}),
            ('pregunta', {'q': 'Según la Ley 1952 de 2019, ¿cómo puede realizarse una falta disciplinaria?',
                          'o': ['Solo por acción.', 'Solo por omisión.',
                                'Por acción u omisión en el cumplimiento de los deberes del cargo, o por extralimitación.',
                                'Solo cuando hay daño económico.'],
                          'r': 2,
                          'e': 'El artículo 27 dice que la falta puede realizarse por acción u omisión en el cumplimiento de los '
                               'deberes propios del cargo o función, o con ocasión de ellos, o por extralimitación de funciones.'}),
            ('ideas', {'t': 'Gravísimas, graves y leves', 'icono': 'banco-c-mat-grafica',
                       'p': ['Las gravísimas están señaladas taxativamente en la ley.',
                             'Graves o leves: según criterios como la culpabilidad y la perturbación del servicio.',
                             'También cuentan la jerarquía del cargo y la trascendencia social de la falta.'],
                       'narra': 'El artículo 47 dice que las faltas gravísimas están señaladas taxativamente en la ley. Si una '
                                'falta es grave o leve se decide con criterios como la forma de culpabilidad, la naturaleza del '
                                'servicio, el grado de perturbación, la jerarquía del servidor y la trascendencia social de la '
                                'falta.'}),
            ('ejemplo', {'t': 'Las sanciones del artículo 48',
                         'p': ['Gravísimas: destitución e inhabilidad general.',
                               'Graves: suspensión en el ejercicio del cargo.',
                               'Leves dolosas: multa. Leves culposas: amonestación escrita.'],
                         'res': 'La sanción depende de la gravedad y de si hubo dolo o culpa.',
                         'narra': 'Las sanciones están en el artículo 48. Para las faltas gravísimas, destitución e inhabilidad '
                                  'general. Para las graves, suspensión en el ejercicio del cargo. Para las leves dolosas, multa. '
                                  'Y para las leves culposas, amonestación escrita.'}),
            ('pregunta', {'q': '¿Qué sanción corresponde a una falta leve culposa?',
                          'o': ['Destitución.', 'Suspensión de 1 a 12 meses.', 'Multa.', 'Amonestación escrita.'],
                          'r': 3,
                          'e': 'El numeral 6 del artículo 48 fija la amonestación escrita para las faltas leves culposas. La '
                               'multa es para las leves dolosas.'}),
            ('cierre', {'p': ['La falta puede ser por acción u omisión.', 'Las gravísimas las fija la ley.',
                              'Leve culposa: amonestación escrita.'],
                        'narra': 'Para recordar: la falta puede ser por acción u omisión; las gravísimas las señala la ley; y la '
                                 'falta leve culposa se sanciona con amonestación escrita. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'normativa', 'tema': 'Servicio social y proyectos obligatorios',
        'titulo': 'Proyectos obligatorios y servicio social', 'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Artículos 14 y 97 de la Ley 115 y Decreto 1860 de 1994',
                         'narra': 'Bienvenido. Hay enseñanzas que todo colegio debe impartir, y un servicio social que prestan '
                                  'los estudiantes de la media. Veamos qué dice la ley y cómo se organizan.'}),
            ('ideas', {'t': 'Enseñanza obligatoria (art. 14)', 'icono': 'banco-c-len-libro',
                       'p': ['Constitución e instrucción cívica.',
                             'Tiempo libre, educación física, recreación y deporte.',
                             'Protección del ambiente.',
                             'Justicia, paz, democracia y valores humanos; educación sexual.'],
                       'narra': 'El artículo 14 de la Ley 115 hace obligatorio, en preescolar, básica y media: el estudio de la '
                                'Constitución y la instrucción cívica; el aprovechamiento del tiempo libre, la educación física y '
                                'el deporte; la protección del ambiente; la educación para la justicia, la paz, la democracia y '
                                'los valores humanos; y la educación sexual.'}),
            ('situacion', {'lugar': 'consejo académico',
                           'ctx': 'Se discute si la educación ambiental debe ser una asignatura aparte en el plan de estudios.',
                           'd': [('docente-rural-piensa', '¿Hay que crear una materia de educación ambiental?'),
                                 ('coordinadora-explica', 'No es obligatorio: se incorpora al currículo y se trabaja en todo el plan de estudios.')],
                           'narra': 'Veamos cómo se resuelve una discusión frecuente en el consejo académico.'}),
            ('pregunta', {'q': 'Según el parágrafo 1 del artículo 14, ¿cuáles de estas enseñanzas sí exigen asignatura específica?',
                          'o': ['Todas.', 'Ninguna.',
                                'Solo la Constitución e instrucción cívica, y la educación física y el tiempo libre (literales a y b).',
                                'Solo la educación sexual.'],
                          'r': 2,
                          'e': 'El parágrafo 1 dice que, salvo los literales a) y b), estos temas no exigen asignatura específica: '
                               'se incorporan al currículo y se desarrollan en todo el plan de estudios.'}),
            ('ideas', {'t': 'Los proyectos pedagógicos', 'icono': 'banco-c-tec-bombillo',
                       'p': ['La enseñanza del artículo 14 se cumple con proyectos pedagógicos.',
                             'Resuelven problemas cotidianos ligados al entorno del estudiante.',
                             'Su intensidad y duración se definen en el plan de estudios.'],
                       'narra': 'El artículo 36 del Decreto 1860 dice que esa enseñanza se cumple bajo la modalidad de proyectos '
                                'pedagógicos: actividades planificadas del plan de estudios que ejercitan al estudiante en la '
                                'solución de problemas cotidianos de su entorno. Su intensidad horaria y su duración se definen en '
                                'el plan de estudios.'}),
            ('ejemplo', {'t': 'El servicio social estudiantil',
                         'p': ['Lo prestan los estudiantes de educación media, durante los dos grados.',
                               'Busca integrarse a la comunidad y contribuir a su mejoramiento.',
                               'Sus temas y objetivos se definen en el PEI.'],
                         'res': 'Desarrolla valores de solidaridad y el conocimiento del entorno social.',
                         'narra': 'El artículo 97 de la Ley 115 establece el servicio social obligatorio para los estudiantes de '
                                  'educación media, durante los dos grados. Según el artículo 39 del Decreto 1860, busca que se '
                                  'integren a la comunidad y contribuyan a su mejoramiento, y sus temas y objetivos se definen en '
                                  'el PEI.'}),
            ('pregunta', {'q': '¿Quiénes prestan el servicio social estudiantil obligatorio?',
                          'o': ['Los estudiantes de básica secundaria.', 'Los estudiantes de educación media.',
                                'Todos los estudiantes desde sexto.', 'Solo los bachilleres técnicos.'],
                          'r': 1,
                          'e': 'El artículo 97 de la Ley 115 lo establece para los estudiantes de educación media, durante los dos '
                               'grados de estudio.'}),
            ('cierre', {'p': ['Art. 14: enseñanzas obligatorias; solo a) y b) con asignatura.',
                              'Se cumplen con proyectos pedagógicos.',
                              'Servicio social: educación media; objetivos en el PEI.'],
                        'narra': 'Para recordar: solo los literales a y b del artículo 14 exigen asignatura; las demás enseñanzas '
                                 'se trabajan con proyectos pedagógicos; y el servicio social lo presta la media. Ahora, haga el '
                                 'reto del tema.'}),
        ],
    },
]
