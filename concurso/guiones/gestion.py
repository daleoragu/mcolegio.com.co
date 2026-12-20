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
    {
        'seccion': 'gestion', 'tema': 'Mejoramiento institucional', 'titulo': 'Las cuatro áreas de gestión', 'guia': 'rector',
        'escenas': [
            ('portada', {'sub': 'La Guía 34 y la ruta del mejoramiento institucional',
                         'narra': 'Hola. Para dirigir un colegio hay que verlo completo. La Guía 34 del Ministerio de Educación '
                                  'lo organiza en cuatro áreas de gestión y propone una ruta para mejorar.'}),
            ('ideas', {'t': 'Cuatro áreas de gestión', 'icono': 'banco-c-esc-colegio',
                       'p': ['Directiva: PEI, gobierno escolar y clima escolar.',
                             'Académica: plan de estudios, prácticas de aula y seguimiento.',
                             'Administrativa y financiera: matrícula, recursos y talento humano.',
                             'De la comunidad: inclusión, participación y prevención de riesgos.'],
                       'narra': 'La gestión directiva cubre el direccionamiento estratégico, el PEI, el gobierno escolar y el '
                                'clima escolar. La académica, el plan de estudios, las prácticas de aula y el seguimiento '
                                'académico. La administrativa y financiera, la matrícula, los recursos, el talento humano y el '
                                'presupuesto. Y la de la comunidad, la inclusión, la participación, la convivencia y la '
                                'prevención de riesgos.'}),
            ('situacion', {'lugar': 'rectoría',
                           'ctx': 'La autoevaluación muestra que nadie hace seguimiento a los estudiantes que reprueban.',
                           'd': [('coordinadora-preocupa', 'Hagamos ya un taller de refuerzo para todos y listo.'),
                                 ('rector-explica', 'Miremos las evidencias y llevémoslo al plan de mejoramiento, con metas y responsables.')],
                           'narra': 'Veamos esta conversación en la rectoría.'}),
            ('ideas', {'t': 'La ruta del mejoramiento', 'icono': 'banco-c-tec-engranajes',
                       'p': ['1. Autoevaluación institucional con evidencias.',
                             '2. Plan de mejoramiento: metas, acciones, responsables, recursos y plazos.',
                             '3. Seguimiento y evaluación periódicos para ajustar.'],
                       'narra': 'La ruta tiene tres pasos. Primero, la autoevaluación institucional, valorando cada proceso con '
                                'evidencias. Segundo, el plan de mejoramiento, con metas, acciones, responsables, recursos y '
                                'plazos para lo priorizado. Y tercero, el seguimiento periódico para ver si las acciones '
                                'funcionan y ajustar.'}),
            ('pregunta', {'q': 'La revisión del plan de estudios y el seguimiento académico de los estudiantes, ¿a qué área de '
                               'gestión pertenecen?',
                          'o': ['Directiva', 'Académica', 'Administrativa y financiera', 'De la comunidad'],
                          'r': 1,
                          'e': 'El diseño pedagógico (plan de estudios y evaluación) y el seguimiento académico son procesos '
                               'de la gestión académica en la Guía 34.'}),
            ('ejemplo', {'t': 'Una acción del plan, completa',
                         'p': ['Meta: que todo estudiante que reprueba un periodo tenga plan de apoyo.',
                               'Acción: comisión de evaluación por periodo. Responsable: coordinación.',
                               'Seguimiento: revisar los resultados en el periodo siguiente.'],
                         'res': 'Meta + acción + responsable + plazo + seguimiento',
                         'narra': 'Así se ve una acción completa del plan de mejoramiento: una meta clara, una acción, un '
                                  'responsable, un plazo y un seguimiento para saber si funcionó.'}),
            ('pregunta', {'q': 'Un colegio quiere mejorar sus resultados, pero cada docente propone una acción distinta. Según '
                               'la ruta de mejoramiento, ¿cuál es el primer paso?',
                          'o': ['Comprar material nuevo para todas las áreas.', 'Copiar el plan de mejoramiento de otro colegio.',
                                'Hacer la autoevaluación institucional con evidencias y priorizar.',
                                'Aplicar más simulacros a los estudiantes.'],
                          'r': 2, 'situacional': True,
                          'e': 'El punto de partida es el diagnóstico: la autoevaluación con evidencias permite priorizar y '
                               'luego formular el plan de mejoramiento.'}),
            ('pregunta', {'q': 'Las acciones de inclusión, la proyección a la comunidad y la prevención de riesgos corresponden '
                               'a la gestión…',
                          'o': ['de la comunidad.', 'académica.', 'directiva.', 'administrativa y financiera.'],
                          'r': 0,
                          'e': 'En la Guía 34, la gestión de la comunidad agrupa inclusión, proyección a la comunidad, '
                               'participación y convivencia, y prevención de riesgos.'}),
            ('cierre', {'p': ['Directiva, académica, administrativa y financiera, y de la comunidad.',
                              'Autoevaluación → plan de mejoramiento → seguimiento.',
                              'El primer paso es el diagnóstico con evidencias.'],
                        'narra': 'Para recordar: son cuatro áreas de gestión; la ruta va de la autoevaluación al plan de '
                                 'mejoramiento y al seguimiento; y el primer paso es el diagnóstico con evidencias. Ahora, haga '
                                 'el reto del tema.'}),
        ],
    },
]
