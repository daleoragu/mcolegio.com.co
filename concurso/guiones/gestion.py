"""Videos de pizarra: gestión escolar (directivos docentes). Situaciones y preguntas propias."""

VIDEOS = [
    {
        'seccion': 'gestion', 'tema': 'Gobierno escolar', 'titulo': 'El gobierno escolar', 'guia': 'rector',
        'escenas': [
            ('portada', {'sub': 'Quién decide qué: rector, consejo directivo, consejo académico y personero',
                         'narra': 'Bienvenido. La Ley 115 de 1994 ordena que cada colegio tenga un gobierno escolar, '
                                  'reglamentado en el Decreto 1860, hoy compilado en el Decreto 1075 de 2015. Veamos sus órganos '
                                  'y la trampa de siempre: confundir sus funciones.'}),
            ('ideas', {'t': 'Los tres órganos', 'icono': 'banco-c-esc-colegio',
                       'p': ['Rector: representante legal y ejecutor de las decisiones.',
                             'Consejo directivo: participación y orientación académica y administrativa.',
                             'Consejo académico: orientación pedagógica.'],
                       'narra': 'El gobierno escolar tiene tres órganos. El rector, representante legal del establecimiento y '
                                'ejecutor de las decisiones. El consejo directivo, instancia de participación de la comunidad y '
                                'de orientación académica y administrativa. Y el consejo académico, instancia de orientación '
                                'pedagógica.'}),
            ('situacion', {'lugar': 'rectoría',
                           'ctx': 'Se terminó de ajustar el manual de convivencia con aportes de toda la comunidad.',
                           'd': [('coordinadora-piensa', 'Rector, ya está listo el manual. ¿Lo aprueba usted con una resolución?'),
                                 ('rector-explica', 'No me corresponde solo a mí: hay que llevarlo a la instancia que lo adopta.')],
                           'narra': 'Veamos una conversación en la rectoría.'}),
            ('pregunta', {'q': '¿Qué instancia del gobierno escolar adopta el manual de convivencia?',
                          'o': ['El consejo académico.', 'El rector, por resolución.', 'El consejo directivo.',
                                'La asociación de padres de familia.'],
                          'r': 2,
                          'e': 'Adoptar el manual de convivencia y aprobar el SIEE son funciones del consejo directivo. El '
                               'rector lo ejecuta y lo divulga, pero no lo adopta solo.'}),
            ('ideas', {'t': '¿Quiénes los integran?', 'ancho': True, 'tam': 40,
                       'p': ['Consejo directivo: rector, 2 docentes, 2 padres, 1 estudiante del último grado, 1 exalumno y 1 del sector productivo.',
                             'Consejo académico: rector, directivos docentes y un docente por cada área.',
                             'Personero: estudiante del último grado, elegido por los estudiantes.'],
                       'narra': 'El consejo directivo lo integran el rector, dos representantes de los docentes, dos de los '
                                'padres, un estudiante del último grado, un exalumno y un representante del sector productivo. '
                                'El consejo académico lo integran el rector, los directivos docentes y un docente por cada área '
                                'del plan de estudios. Y el personero es un estudiante del último grado elegido por los '
                                'estudiantes.'}),
            ('pregunta', {'q': '¿Quiénes integran el consejo académico?',
                          'o': ['El rector, los directivos docentes y un docente por cada área del plan de estudios.',
                                'El rector, dos docentes, dos padres de familia y un estudiante.',
                                'Todos los docentes del colegio.',
                                'El personero y el consejo de estudiantes.'],
                          'r': 0,
                          'e': 'El consejo académico es la instancia pedagógica: rector, directivos docentes y un docente por '
                               'área. La opción con padres y estudiante describe parte del consejo directivo.'}),
            ('pregunta', {'q': '¿Cómo se escoge el personero de los estudiantes?',
                          'o': ['Lo designa el rector entre los mejores promedios.',
                                'Lo eligen los estudiantes entre los del último grado que ofrece el colegio.',
                                'Lo nombra el consejo directivo.',
                                'Lo eligen los docentes en el consejo académico.'],
                          'r': 1,
                          'e': 'El personero es un estudiante del último grado, elegido por los estudiantes. Una trampa '
                               'frecuente es pensar que lo nombra el rector.'}),
            ('cierre', {'p': ['Consejo directivo: decide y adopta (manual, SIEE).',
                              'Consejo académico: orienta lo pedagógico (plan de estudios).',
                              'Personero: elegido por los estudiantes, del último grado.'],
                        'narra': 'Para recordar: el consejo directivo decide y adopta, por ejemplo el manual y el SIEE; el '
                                 'consejo académico orienta lo pedagógico, como el plan de estudios; y al personero lo eligen '
                                 'los estudiantes. Ahora, haga el reto del tema.'}),
        ],
    },
]
