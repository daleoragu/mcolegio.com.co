"""Videos de pizarra (tanda 7c): fondos de servicios, referentes de calidad y reclamos de evaluación.
Situaciones y preguntas propias, datos ficticios. Datos normativos del texto oficial en concurso/datos/normas."""

VIDEOS = [
    {
        'seccion': 'normativa', 'tema': 'Fondos de servicios y gratuidad', 'titulo': 'El Fondo de Servicios Educativos',
        'guia': 'rector',
        'escenas': [
            ('portada', {'sub': 'Decreto 1075 de 2015, antes Decreto 4791 de 2008',
                         'narra': 'Hola. Cada colegio oficial maneja su dinero a través del Fondo de Servicios Educativos. Veamos '
                                  'qué es, quién lo administra y qué no se puede pagar con él.'}),
            ('ideas', {'t': 'Qué es y quién lo maneja', 'icono': 'banco-c-mat-calculadora',
                       'p': ['Cuentas contables para gastos de funcionamiento e inversión, distintos a los de personal.',
                             'Lo administra el rector o director rural con el consejo directivo.',
                             'El rector es el ordenador del gasto.'],
                       'narra': 'Los fondos de servicios educativos son cuentas contables para atender gastos de funcionamiento e '
                                'inversión distintos a los de personal. Los administra el rector o director rural en coordinación '
                                'con el consejo directivo, y el rector es el ordenador del gasto.'}),
            ('pregunta', {'q': '¿Quién aprueba el presupuesto anual del Fondo de Servicios Educativos?',
                          'o': ['La secretaría de educación.', 'El consejo directivo, mediante acuerdo.',
                                'El consejo académico.', 'La asociación de padres.'],
                          'r': 1,
                          'e': 'El consejo directivo, antes de cada vigencia fiscal, ajusta y aprueba mediante acuerdo el '
                               'presupuesto presentado por el rector o director rural.'}),
            ('ideas', {'t': 'Lo que no se puede pagar', 'icono': 'banco-c-soc-balanza',
                       'p': ['Donaciones y subsidios.',
                             'Viáticos y gastos de personal.',
                             'Aseo y vigilancia; cursos preparatorios del ICFES.'],
                       'narra': 'Entre las prohibiciones: dar donaciones o subsidios, pagar viáticos y otros gastos de personal, '
                                'contratar aseo y vigilancia, y financiar cursos preparatorios del examen del ICFES.'}),
            ('ejemplo', {'t': 'Gratuidad y transparencia',
                         'p': ['Gratuidad: ningún cobro por derechos académicos ni servicios complementarios.',
                               'Se publican el informe de ejecución y los contratos.'],
                         'res': 'El dinero del fondo es público y está sometido a control.',
                         'narra': 'Con la gratuidad, los colegios oficiales no pueden cobrar derechos académicos ni servicios '
                                  'complementarios. Y el rector debe publicar el informe de ejecución y la relación de contratos.'}),
            ('pregunta', {'q': '¿Cuál de estos gastos está prohibido con recursos del fondo?',
                          'o': ['Materiales didácticos.', 'Mantenimiento de la planta física.',
                                'Contratar el servicio de vigilancia.', 'Pagar servicios públicos.'],
                          'r': 2,
                          'e': 'El decreto prohíbe contratar servicios de aseo y vigilancia con recursos del fondo.'}),
            ('cierre', {'p': ['Lo administra el rector con el consejo directivo.', 'El consejo directivo aprueba el presupuesto.',
                              'No paga aseo, vigilancia ni gastos de personal.'],
                        'narra': 'Para recordar: el rector administra el fondo con el consejo directivo, que aprueba el presupuesto; '
                                 'y no se pagan aseo, vigilancia ni gastos de personal. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'normativa', 'tema': 'Referentes de calidad del MEN', 'titulo': 'Lineamientos, estándares y DBA',
        'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Tres referentes que se complementan',
                         'narra': 'Bienvenido. Para planear, el Ministerio de Educación ofrece tres referentes: los lineamientos '
                                  'curriculares, los estándares básicos de competencias y los derechos básicos de aprendizaje.'}),
            ('ideas', {'t': 'Del más general al más concreto', 'icono': 'banco-c-len-libro',
                       'p': ['Lineamientos (1998): orientaciones de fondo de cada área.',
                             'Estándares (2006): lo que se debe saber y saber hacer por grupos de grados.',
                             'DBA: aprendizajes estructurantes grado a grado.'],
                       'narra': 'Los lineamientos curriculares, de 1998, dan las orientaciones de fondo de cada área. Los estándares '
                                'básicos de competencias, de 2006, dicen lo que el estudiante debe saber y saber hacer, por '
                                'grupos de grados. Y los DBA concretan aprendizajes grado a grado.'}),
            ('pregunta', {'q': '¿Cómo se organizan los estándares básicos de competencias de 2006?',
                          'o': ['Grado a grado.', 'Por grupos de grados, como primero a tercero.',
                                'Solo para la media.', 'Por períodos académicos.'],
                          'r': 1,
                          'e': 'Los estándares se organizan por grupos de grados: primero a tercero, cuarto a quinto, sexto a '
                               'séptimo, octavo a noveno y décimo a undécimo. Los DBA sí van grado a grado.'}),
            ('situacion', {'lugar': 'reunión de área',
                           'ctx': 'Una docente nueva pregunta con cuál referente debe hacer su plan de aula.',
                           'd': [('docente-rural-piensa', '¿Uso los estándares o los DBA?'),
                                 ('coordinadora-explica', 'Los dos: se complementan, junto con los lineamientos y el PEI.')],
                           'narra': 'Veamos una duda frecuente al planear.'}),
            ('pregunta', {'q': '¿Cuál afirmación sobre los DBA es correcta?',
                          'o': ['Reemplazan a los estándares.', 'Son el currículo obligatorio completo.',
                                'Complementan a los estándares y orientan los aprendizajes de cada grado.',
                                'Solo existen para preescolar.'],
                          'r': 2,
                          'e': 'Los DBA no reemplazan los estándares ni son el currículo completo: los complementan y se '
                               'articulan con el PEI y el plan de estudios.'}),
            ('cierre', {'p': ['Lineamientos: el porqué del área.', 'Estándares: por grupos de grados.',
                              'DBA: grado a grado; se complementan.'],
                        'narra': 'Para recordar: los lineamientos dan el fondo del área, los estándares van por grupos de grados, y '
                                 'los DBA grado a grado. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'situacional', 'tema': 'Evaluación y reclamos', 'titulo': 'Atender un reclamo por una nota',
        'guia': 'coordinador',
        'escenas': [
            ('portada', {'sub': 'Decreto 1290 de 2009: instancias y conducto regular',
                         'narra': 'Hola. Cuando un estudiante o su familia reclama por una nota, hay un camino definido. Veamos '
                                  'cuál es y qué responder en el juicio situacional.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'Una estudiante de noveno reclama porque cree que su examen final está mal calificado.',
                           'd': [('estudiante-mujer-preocupa', 'Revisé mi examen y creo que me calificaron mal.'),
                                 ('coordinador-explica', 'Primero hablemos con tu profesor; si no hay acuerdo, sigues el conducto del SIEE.')],
                           'narra': 'Imagine esta situación en la coordinación.'}),
            ('ideas', {'t': 'Lo que dice el Decreto 1290', 'icono': 'banco-c-len-cuaderno',
                       'p': ['El SIEE fija las instancias y procedimientos de reclamación.',
                             'El estudiante tiene derecho a recibir respuestas oportunas.',
                             'El consejo directivo es instancia para decidir reclamaciones.'],
                       'narra': 'El sistema institucional de evaluación debe fijar las instancias y procedimientos para resolver '
                                'reclamaciones. El estudiante tiene derecho a conocer sus resultados y recibir respuestas '
                                'oportunas. Y el consejo directivo sirve de instancia para decidir reclamaciones sobre evaluación '
                                'o promoción.'}),
            ('pregunta', {'q': 'Un estudiante reclama por una nota. ¿Qué debe hacer primero el coordinador?',
                          'o': ['Cambiar la nota él mismo.', 'Llevarlo al consejo directivo de inmediato.',
                                'Orientarlo a seguir el conducto regular del SIEE, empezando por el docente.',
                                'Decirle que las notas no se discuten.'],
                          'r': 2,
                          'e': 'El conducto regular empieza por el docente y sigue las instancias del SIEE. El consejo directivo '
                               'decide al final, si el reclamo llega hasta allí.'}),
            ('pregunta', {'q': '¿Qué órgano sirve de instancia para decidir reclamaciones sobre evaluación o promoción?',
                          'o': ['El consejo directivo.', 'El personero.', 'La secretaría de educación.',
                                'El consejo de estudiantes.'],
                          'r': 0,
                          'e': 'El artículo 11 del Decreto 1290 dice que el establecimiento, a través del consejo directivo, sirve '
                               'de instancia para decidir esas reclamaciones.'}),
            ('cierre', {'p': ['Primero, el docente.', 'Luego, las instancias del SIEE.',
                              'Al final, el consejo directivo.'],
                        'narra': 'Para recordar: primero el docente, luego las instancias del SIEE y, al final, el consejo '
                                 'directivo. Ahora, haga el reto del tema.'}),
        ],
    },
]
