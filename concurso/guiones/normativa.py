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
]
