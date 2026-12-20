"""Videos de pizarra: normatividad educativa. Situaciones y preguntas propias, datos ficticios."""

VIDEOS = [
    {
        'seccion': 'normativa', 'tema': 'Estatutos docentes', 'titulo': 'El Decreto 1278 para el docente',
        'guia': 'coordinadora',
        'escenas': [
            ('portada', {'sub': 'Período de prueba, evaluación de desempeño y escalafón',
                         'narra': 'Bienvenido. Quien gane el concurso entra al Estatuto de Profesionalización Docente, el '
                                  'Decreto 1278 de 2002. Veamos el período de prueba, las evaluaciones y el escalafón.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'Un docente que acaba de posesionarse pregunta por su período de prueba.',
                           'd': [('docente-matematicas-piensa', 'Me posesioné en agosto. ¿Cuándo me evalúan el período de prueba?'),
                                 ('coordinadora-explica', 'Al terminar el año escolar, si ya cumplió al menos cuatro meses en el cargo.')],
                           'narra': 'Empecemos con una pregunta muy común en la coordinación.'}),
            ('ideas', {'t': 'El período de prueba', 'icono': 'banco-c-esc-reloj',
                       'p': ['Va hasta el fin del año escolar, con al menos 4 meses en el cargo.',
                             'Se aprueba con 60 % o más.',
                             'El profesional no licenciado acredita formación en pedagogía.'],
                       'narra': 'El período de prueba va hasta el final del año escolar, siempre que se hayan cumplido al '
                                'menos cuatro meses en el cargo. Se aprueba con el sesenta por ciento o más; con menos, el '
                                'docente es retirado del servicio. Y el profesional que no es licenciado debe acreditar un '
                                'posgrado en educación o un programa de pedagogía.'}),
            ('pregunta', {'q': '¿Qué puntaje mínimo se necesita para superar el período de prueba?',
                          'o': ['50 %', '60 %', '70 %', '80 %'],
                          'r': 1,
                          'e': 'El período de prueba se supera con 60 % o más. El 80 % aparece en otra regla: el puntaje de '
                               'la evaluación de competencias para ser candidato a ascenso.'}),
            ('ideas', {'t': 'Las evaluaciones', 'icono': 'banco-c-len-cuaderno',
                       'p': ['De período de prueba.',
                             'Ordinaria anual de desempeño: la hace el rector o director.',
                             'De competencias: para ascender o reubicarse.'],
                       'narra': 'El decreto prevé tres evaluaciones: la de período de prueba; la ordinaria anual de desempeño, '
                                'que hace el rector o director al cierre del año escolar; y la de competencias, que sirve para '
                                'ascender en el escalafón o reubicarse de nivel. Con menos del sesenta por ciento en desempeño '
                                'dos años seguidos, el docente sale del escalafón.'}),
            ('pregunta', {'q': '¿Quién realiza la evaluación anual de desempeño del docente de aula?',
                          'o': ['El rector o director del establecimiento.', 'La secretaría de educación.',
                                'La Comisión Nacional del Servicio Civil.', 'El consejo académico.'],
                          'r': 0,
                          'e': 'La evaluación ordinaria anual de desempeño la hace el rector o director, al cierre del año '
                               'escolar. La CNSC adelanta el concurso, no la evaluación anual.'}),
            ('ideas', {'t': 'El escalafón del 1278', 'icono': 'banco-c-dep-medalla',
                       'p': ['Tres grados, según la formación académica.',
                             'Cuatro niveles salariales en cada grado: A, B, C y D.',
                             'El viejo Decreto 2277 tenía 14 grados.'],
                       'narra': 'El escalafón del Decreto 1278 tiene tres grados, según la formación académica, y cuatro '
                                'niveles salariales en cada grado: A, B, C y D. No lo confunda con el Decreto 2277 de 1979, '
                                'el estatuto anterior, que tenía catorce grados.'}),
            ('pregunta', {'q': '¿Cómo está organizado el escalafón del Decreto 1278 de 2002?',
                          'o': ['En 14 grados.', 'En 2 grados y 3 niveles.', 'En 4 grados y 3 niveles.',
                                'En 3 grados y 4 niveles salariales (A, B, C y D).'],
                          'r': 3,
                          'e': 'Son 3 grados por formación y 4 niveles salariales en cada uno. Los 14 grados corresponden al '
                               'Decreto 2277 de 1979.'}),
            ('cierre', {'p': ['Período de prueba: se aprueba con 60 %.',
                              'Evaluación anual de desempeño: la hace el rector o director.',
                              'Escalafón: 3 grados y 4 niveles (A a D).'],
                        'narra': 'Para recordar: el período de prueba se aprueba con el sesenta por ciento; la evaluación anual '
                                 'de desempeño la hace el rector o director; y el escalafón tiene tres grados y cuatro niveles. '
                                 'Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'normativa', 'tema': 'Constitución y Ley 115', 'titulo': 'La Constitución en el colegio', 'guia': 'coordinadora',
        'escenas': [
            ('portada', {'sub': 'Artículos 44, 67 y 68 en situaciones de todos los días',
                         'narra': 'Hola. Tres artículos de la Constitución aparecen una y otra vez en el concurso y en la vida '
                                  'del colegio: el 44, el 67 y el 68. Veamos qué dicen y cómo se aplican.'}),
            ('ideas', {'t': 'Artículo 67 en tres frases', 'icono': 'banco-c-soc-balanza',
                       'p': ['La educación es un derecho de la persona y un servicio público con función social.',
                             'Obligatoria entre los 5 y los 15 años: mínimo un año de preescolar y nueve de básica.',
                             'Gratuita en las instituciones del Estado.'],
                       'narra': 'El artículo 67 dice que la educación es un derecho de la persona y un servicio público que '
                                'tiene una función social. Es obligatoria entre los cinco y los quince años, y comprende como '
                                'mínimo un año de preescolar y nueve de educación básica. Y es gratuita en las instituciones del '
                                'Estado, sin perjuicio del cobro de derechos académicos a quienes puedan sufragarlos.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'Un padre pide que su hijo no reciba la clase de educación religiosa por sus creencias.',
                           'd': [('padre-explica', 'Respeto la clase, pero no queremos que nuestro hijo la reciba.'),
                                 ('coordinadora-explica', 'Está en su derecho: en los colegios del Estado nadie puede ser obligado a recibirla.')],
                           'narra': 'Veamos esta conversación en coordinación.'}),
            ('pregunta', {'q': 'Según el artículo 67 de la Constitución, la educación obligatoria comprende como mínimo…',
                          'o': ['un año de preescolar y nueve de educación básica.',
                                'tres años de preescolar y cinco de básica primaria.',
                                'nueve años de básica y dos de media.',
                                'once grados, de primero a undécimo.'],
                          'r': 0,
                          'e': 'El art. 67 dice que la educación es obligatoria entre los 5 y los 15 años y comprende, como '
                               'mínimo, un año de preescolar y nueve de educación básica.'}),
            ('ideas', {'t': 'Artículo 68: libertad y participación', 'icono': 'banco-c-esc-colegio',
                       'p': ['Los padres pueden escoger el tipo de educación para sus hijos menores.',
                             'En los colegios del Estado nadie puede ser obligado a recibir educación religiosa.',
                             'La comunidad educativa participa en la dirección del colegio.'],
                       'narra': 'El artículo 68 dice que los padres tienen derecho a escoger el tipo de educación para sus hijos '
                                'menores, y que en los establecimientos del Estado ninguna persona puede ser obligada a recibir '
                                'educación religiosa. También dice que la comunidad educativa participa en la dirección de las '
                                'instituciones.'}),
            ('pregunta', {'q': 'En un colegio oficial, ¿qué dice la Constitución sobre la educación religiosa?',
                          'o': ['Es obligatoria para todos los estudiantes.', 'Solo pueden recibirla los mayores de 15 años.',
                                'Nadie puede ser obligado a recibirla.', 'Está prohibido enseñarla.'],
                          'r': 2,
                          'e': 'El art. 68 dice que en los establecimientos del Estado ninguna persona podrá ser obligada a '
                               'recibir educación religiosa. No la prohíbe: protege la libertad de cada familia.'}),
            ('ideas', {'t': 'Artículo 44: los niños primero', 'icono': 'banco-c-soc-familia',
                       'p': ['Los derechos de los niños prevalecen sobre los de los demás.',
                             'La familia, la sociedad y el Estado deben asistirlos y protegerlos.',
                             'Cualquier persona puede exigir que se cumplan.'],
                       'narra': 'El artículo 44 enumera los derechos fundamentales de los niños, entre ellos la educación, y dice '
                                'que la familia, la sociedad y el Estado tienen la obligación de asistirlos y protegerlos. '
                                'Cualquier persona puede exigir su cumplimiento. Y cierra con una regla clave: los derechos de '
                                'los niños prevalecen sobre los derechos de los demás.'}),
            ('pregunta', {'q': 'Un acudiente se opone a una medida que protege la integridad de un estudiante porque le resulta '
                               'incómoda. ¿Qué principio constitucional orienta la decisión del colegio?',
                          'o': ['La autonomía de las familias está por encima de todo.',
                                'La prevalencia de los derechos de los niños sobre los de los demás (art. 44).',
                                'La gratuidad de la educación (art. 67).',
                                'La libertad de enseñanza (art. 27).'],
                          'r': 1, 'situacional': True,
                          'e': 'El art. 44 dice que los derechos de los niños prevalecen sobre los derechos de los demás. La '
                               'comodidad de un adulto no está por encima de la integridad de un estudiante.'}),
            ('cierre', {'p': ['Art. 67: obligatoria de 5 a 15 años y gratuita en colegios del Estado.',
                              'Art. 68: nadie puede ser obligado a recibir educación religiosa.',
                              'Art. 44: los derechos de los niños prevalecen.'],
                        'narra': 'Para recordar: el artículo 67 hace la educación obligatoria de los cinco a los quince años y '
                                 'gratuita en los colegios del Estado; el 68 protege la libertad frente a la educación religiosa; '
                                 'y el 44 dice que los derechos de los niños prevalecen. Ahora, haga el reto del tema.'}),
        ],
    },
]
