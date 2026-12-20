"""Videos de pizarra: competencias pedagógicas. Situaciones y preguntas propias (datos ficticios)."""

VIDEOS = [
    {
        'seccion': 'pedagogica', 'tema': 'Evaluación', 'titulo': 'La evaluación formativa', 'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Evaluar para aprender, no solo para poner una nota',
                         'narra': 'Bienvenido. En este video vamos a repasar la evaluación formativa: para qué se evalúa, '
                                  'cómo dar una buena retroalimentación y qué dice el Decreto 1290.'}),
            ('ideas', {'t': '¿Para qué evaluamos?', 'icono': 'banco-c-mat-grafica',
                       'p': ['Diagnóstica: al inicio, para saber de dónde parte el grupo.',
                             'Formativa: durante el proceso, para ajustar la enseñanza.',
                             'Sumativa: al final, para valorar lo logrado.'],
                       'narra': 'Hay tres momentos. La evaluación diagnóstica, al inicio, nos dice de dónde parte el grupo. '
                                'La formativa ocurre durante el proceso y sirve para ajustar la enseñanza. Y la sumativa, '
                                'al final, valora lo que se logró. En el concurso casi siempre gana la mirada formativa.'}),
            ('situacion', {'lugar': 'sala de profesores',
                           'ctx': 'Grado séptimo. La mitad del curso confundió área y perímetro en el quiz.',
                           'd': [('docente-matematicas-preocupa', 'La mitad del grupo confundió área y perímetro. Ya puse las notas.'),
                                 ('coordinadora-explica', '¿Y qué piensa hacer con esa información antes de seguir?')],
                           'narra': 'Veamos una situación en la sala de profesores.'}),
            ('pregunta', {'situacional': True,
                          'q': '¿Qué decisión refleja mejor una evaluación formativa en este caso?',
                          'o': ['Dejar la nota y pasar al siguiente tema para no atrasarse.',
                                'Retomar área y perímetro con otra estrategia y volver a revisar lo aprendido.',
                                'Repetir el mismo quiz la semana siguiente.',
                                'Pedir a las familias que refuercen el tema en casa.'],
                          'r': 1,
                          'e': 'La evaluación formativa sirve para ajustar la enseñanza: si la mitad del grupo no '
                               'comprendió, se cambia la estrategia y se vuelve a verificar el aprendizaje.'}),
            ('ideas', {'t': 'Retroalimentación que funciona', 'icono': 'banco-c-len-globo-dialogo',
                       'p': ['Oportuna: llega cuando todavía sirve.',
                             'Específica: dice qué está bien y qué falta.',
                             'Dice cómo mejorar: «revisa el signo al despejar».',
                             'Sobre el trabajo, no sobre la persona.'],
                       'narra': 'Una buena retroalimentación es oportuna, porque llega cuando todavía sirve; es específica, '
                                'porque señala qué está bien y qué falta; y dice cómo mejorar. Además se da sobre el trabajo, '
                                'nunca sobre la persona. Decir solo «bien» o «mal» no orienta a nadie.'}),
            ('pregunta', {'q': 'Un estudiante entrega un problema con un error al despejar. ¿Cuál retroalimentación es más formativa?',
                          'o': ['«Mal. Repítalo.»',
                                '«Usted siempre se equivoca en lo mismo.»',
                                '«El planteamiento está bien; revise el signo al pasar el 5 al otro lado y compruebe.»',
                                '«Le pongo 3,0 para que mejore.»'],
                          'r': 2,
                          'e': 'Reconoce lo que está bien, señala el error concreto y dice cómo corregirlo. Las demás '
                               'opciones califican o juzgan, pero no orientan.'}),
            ('ideas', {'t': 'El Decreto 1290 en tres ideas', 'icono': 'banco-c-soc-balanza',
                       'p': ['Cada colegio construye su SIEE y el consejo directivo lo aprueba.',
                             'Escala nacional: Superior, Alto, Básico y Bajo.',
                             'El SIEE prevé estrategias de apoyo y la promoción anticipada.'],
                       'narra': 'El Decreto 1290 de 2009, hoy compilado en el Decreto 1075 de 2015, regula la evaluación en '
                                'básica y media. Cada colegio construye su Sistema Institucional de Evaluación, el SIEE, que '
                                'aprueba el consejo directivo. La escala nacional tiene cuatro desempeños: superior, alto, '
                                'básico y bajo. Y el SIEE debe prever estrategias de apoyo y la promoción anticipada.'}),
            ('pregunta', {'q': '¿Quién aprueba el Sistema Institucional de Evaluación de los Estudiantes (SIEE)?',
                          'o': ['El consejo académico.', 'El consejo directivo.', 'La secretaría de educación.',
                                'El rector, por resolución.'],
                          'r': 1,
                          'e': 'El artículo 8 del Decreto 1290 ordena aprobar el SIEE en sesión del consejo directivo, con '
                               'constancia en el acta. El consejo académico participa en su construcción.'}),
            ('cierre', {'p': ['Evaluar es para aprender y para ajustar la enseñanza.',
                              'Retroalimentar: oportuno, específico y con cómo mejorar.',
                              'SIEE: lo aprueba el consejo directivo; escala de cuatro desempeños.'],
                        'narra': 'Para recordar: la evaluación es para aprender y para ajustar la enseñanza. La '
                                 'retroalimentación debe ser oportuna, específica y decir cómo mejorar. Y el SIEE lo aprueba '
                                 'el consejo directivo, con la escala nacional de cuatro desempeños. Ahora, haga el reto del tema.'}),
        ],
    },
]
