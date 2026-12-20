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
    {
        'seccion': 'convivencia', 'tema': 'Acoso escolar', 'titulo': 'Acoso escolar y ciberacoso', 'guia': 'orientadora',
        'escenas': [
            ('portada', {'sub': 'Cómo reconocerlo y cómo actuar (Ley 1620 y Decreto 1965)',
                         'narra': 'Hola. No todo conflicto es acoso, y confundirlos lleva a responder mal. Veamos cómo '
                                  'reconocer el acoso escolar y qué hacer.'}),
            ('ideas', {'t': 'Tres señales del acoso', 'icono': 'banco-c-emo-triste',
                       'p': ['Es intencional.',
                             'Se repite en el tiempo.',
                             'Hay desequilibrio de poder: la víctima no logra defenderse.'],
                       'narra': 'La Ley 1620 describe el acoso escolar como una conducta negativa, intencional, metódica y '
                                'sistemática, en una relación de poder asimétrica, que se presenta de forma reiterada. Puede ser '
                                'física, verbal, psicológica o por medios electrónicos: eso es el ciberacoso.'}),
            ('situacion', {'lugar': 'orientación',
                           'ctx': 'Una estudiante cuenta que todos los días se burlan de ella en el chat del curso.',
                           'd': [('estudiante-mujer-preocupa', 'Ya no quiero venir. Me escriben cosas feas todos los días.'),
                                 ('orientadora-explica', 'Gracias por contarme. Te creo y vamos a protegerte.')],
                           'narra': 'Escuchemos lo que pasa en orientación.'}),
            ('ideas', {'t': 'Conflicto no es acoso', 'ancho': True,
                       'p': ['Conflicto: desacuerdo entre partes en condiciones parecidas; puede ser ocasional.',
                             'Acoso: una víctima que no logra defenderse y una agresión que se repite.',
                             'Por eso no sirve pedir que «se den la mano» de inmediato.'],
                       'narra': 'En un conflicto, las partes están en condiciones parecidas y el desacuerdo puede ser ocasional. '
                                'En el acoso hay una víctima que no logra defenderse y la agresión se repite. Por eso no sirve '
                                'pedirles que se den la mano, como si fuera un conflicto entre iguales.'}),
            ('pregunta', {'q': 'Según el Decreto 1965 de 2013, un caso de ciberacoso repetido que no constituye delito se '
                               'clasifica como situación…',
                          'o': ['tipo I.', 'tipo III.', 'tipo II.', 'que no se clasifica, porque ocurre fuera del colegio.'],
                          'r': 2,
                          'e': 'El art. 40 ubica en el tipo II la agresión, el acoso y el ciberacoso que no son delito y que se '
                               'repiten o causan daño al cuerpo o a la salud sin incapacidad.'}),
            ('ejemplo', {'t': 'Cómo actuar en una situación tipo II',
                         'p': ['Proteger a los involucrados y dejar constancia.',
                               'Informar de inmediato a las familias de todos los estudiantes involucrados.',
                               'Escuchar a las partes y definir acciones restaurativas.',
                               'Informar al comité escolar de convivencia.'],
                         'res': 'El comité hace análisis y seguimiento del caso',
                         'narra': 'El artículo 43 del Decreto 1965 fija el protocolo mínimo: si hay daño, atención en salud; '
                                  'medidas de protección; informar de inmediato a las familias; espacios para que las partes '
                                  'expongan lo ocurrido; acciones restaurativas; y el presidente del comité informa al comité '
                                  'escolar de convivencia, que hace el análisis y el seguimiento.'}),
            ('pregunta', {'q': 'En el descanso, un docente ve que un grupo aísla y humilla todos los días al mismo estudiante. '
                               '¿Cuál es la mejor primera respuesta?',
                          'o': ['Pedirles que se den la mano y olvidar el asunto.',
                                'Cambiar de salón al estudiante agredido como única medida.',
                                'Esperar a que la familia presente una queja formal.',
                                'Proteger al estudiante, escucharlo y activar el protocolo del manual de convivencia.'],
                          'r': 3, 'situacional': True,
                          'e': 'Primero se protege a la víctima y se activa el protocolo. Darse la mano lo trata como un '
                               'conflicto entre iguales, y cambiarla de salón como única medida la castiga a ella.'}),
            ('pregunta', {'q': 'En el acoso escolar, ¿por qué conviene trabajar con los espectadores del grupo?',
                          'o': ['Porque su silencio o sus risas sostienen el acoso, y su apoyo puede frenarlo.',
                                'Porque deben recibir la misma sanción que el agresor.',
                                'Porque así se evita informar a las familias.',
                                'Porque el acoso es un conflicto entre iguales.'],
                          'r': 0,
                          'e': 'Los espectadores pueden sostener el acoso con su silencio o frenarlo con su apoyo. Por eso el '
                               'trabajo con el grupo es parte de la respuesta.'}),
            ('cierre', {'p': ['Acoso: intencional, repetido y con desequilibrio de poder.',
                              'Ciberacoso repetido sin delito: situación tipo II.',
                              'Proteger, informar, restaurar y hacer seguimiento.'],
                        'narra': 'Para recordar: el acoso es intencional, se repite y hay desequilibrio de poder; el ciberacoso '
                                 'repetido que no es delito es una situación tipo II; y la respuesta es proteger, informar, '
                                 'restaurar y hacer seguimiento. Ahora, haga el reto del tema.'}),
        ],
    },
]
