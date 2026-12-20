"""Videos de pizarra: convivencia escolar (directivos docentes). Situaciones y preguntas propias, datos ficticios."""

VIDEOS = [
    {
        'seccion': 'convivencia', 'tema': 'Ruta de atención (Ley 1620)', 'titulo': 'La Ruta de Atención Integral',
        'guia': 'orientadora',
        'escenas': [
            ('portada', {'sub': 'Ley 1620 de 2013, Decreto 1965 y el comité escolar de convivencia',
                         'narra': 'Hola. La Ley 1620 de 2013 crea el Sistema Nacional de Convivencia Escolar y la Ruta de '
                                  'Atención Integral. El Decreto 1965 de 2013 la reglamenta. Veamos lo que más se pregunta.'}),
            ('ideas', {'t': 'Los cuatro componentes de la Ruta', 'icono': 'banco-c-soc-brujula',
                       'p': ['Promoción: fortalecer el buen clima escolar.',
                             'Prevención: intervenir a tiempo los riesgos.',
                             'Atención: actuar ante una situación con un protocolo.',
                             'Seguimiento: verificar y reportar lo que se hizo.'],
                       'narra': 'La Ruta tiene cuatro componentes. Promoción, para fortalecer la convivencia. Prevención, para '
                                'intervenir a tiempo los factores de riesgo. Atención, para actuar ante cada situación con su '
                                'protocolo. Y seguimiento, para verificar lo que se hizo y reportarlo en el sistema de '
                                'información unificado.'}),
            ('pregunta', {'q': '¿Cuáles son los componentes de la Ruta de Atención Integral para la Convivencia Escolar?',
                          'o': ['Denuncia, sanción y expulsión.', 'Diagnóstico, planeación y evaluación.',
                                'Prevención, castigo y reparación.', 'Promoción, prevención, atención y seguimiento.'],
                          'r': 3,
                          'e': 'El artículo 30 de la Ley 1620 define cuatro componentes: promoción, prevención, atención y '
                               'seguimiento. La Ruta tiene un enfoque formativo, no solo sancionatorio.'}),
            ('situacion', {'lugar': 'patio, en el descanso',
                           'ctx': 'Dos estudiantes de octavo se insultan una vez por un partido. No hay golpes ni lesiones.',
                           'd': [('coordinadora-preocupa', 'Se gritaron delante de todos. ¿Lo llevamos de una vez a la Policía?'),
                                 ('orientadora-explica', 'Calma: primero clasifiquemos la situación. Eso define el protocolo.')],
                           'narra': 'Veamos qué pasó en el patio durante el descanso.'}),
            ('ideas', {'t': 'Tres tipos de situaciones', 'ancho': True, 'tam': 40,
                       'p': ['Tipo I: conflicto mal manejado o hecho esporádico, sin daño al cuerpo ni a la salud.',
                             'Tipo II: agresión, acoso o ciberacoso repetido o sistemático, o con daño sin incapacidad; no es delito.',
                             'Tipo III: agresión que constituye un presunto delito.'],
                       'narra': 'El Decreto 1965, en su artículo 40, clasifica las situaciones en tres tipos. Tipo uno: '
                                'conflictos mal manejados o hechos esporádicos, sin daño al cuerpo ni a la salud. Tipo dos: '
                                'agresión, acoso o ciberacoso que no es delito, pero se repite o es sistemático, o causa daño '
                                'sin generar incapacidad. Tipo tres: agresiones que constituyen un presunto delito.'}),
            ('pregunta', {'q': 'Dos estudiantes se insultan una vez en el descanso, sin golpes ni lesiones. ¿Cómo se clasifica?',
                          'o': ['Situación tipo I.', 'Situación tipo II.', 'Situación tipo III.',
                                'No es una situación de convivencia escolar.'],
                          'r': 0,
                          'e': 'Es un conflicto esporádico, sin daño al cuerpo ni a la salud: tipo I. Su protocolo empieza por '
                               'reunir a las partes y mediar de manera pedagógica.'}),
            ('ideas', {'t': 'El comité escolar de convivencia', 'icono': 'banco-c-soc-familia',
                       'p': ['Lo preside el rector.', 'Sesiona como mínimo cada dos meses.',
                             'No sesiona sin su presidente, aunque haya quórum.'],
                       'narra': 'El comité escolar de convivencia lo preside el rector. Según el Decreto 1965, sesiona como '
                                'mínimo una vez cada dos meses, y no puede sesionar sin su presidente, aunque haya quórum.'}),
            ('pregunta', {'q': '¿Quién preside el comité escolar de convivencia?',
                          'o': ['El coordinador de convivencia.', 'El orientador escolar.', 'El rector.',
                                'El personero de los estudiantes.'],
                          'r': 2,
                          'e': 'El artículo 12 de la Ley 1620 establece que el rector preside el comité. El coordinador y el '
                               'orientador lo integran, pero no lo presiden.'}),
            ('cierre', {'p': ['Ruta: promoción, prevención, atención y seguimiento.',
                              'Primero se clasifica: tipo I, II o III.',
                              'El comité lo preside el rector y sesiona cada dos meses.'],
                        'narra': 'Para recordar: la Ruta tiene cuatro componentes; ante cualquier caso, primero se clasifica la '
                                 'situación; y el comité lo preside el rector. Ahora, haga el reto del tema.'}),
        ],
    },
]
