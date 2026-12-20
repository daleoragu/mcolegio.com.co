"""Videos de pizarra: competencias básicas (lectura crítica). Textos, situaciones y preguntas propias."""

TEXTO_TAREAS = ('«Se dice que dejar muchas tareas forma disciplina. Sin embargo, una tarea solo sirve si el estudiante '
                'entiende para qué la hace. Por eso, más que aumentar la cantidad, hay que cuidar el sentido de cada tarea.»')

VIDEOS = [
    {
        'seccion': 'lectura', 'tema': 'Tesis', 'titulo': 'Encontrar la tesis de un texto', 'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'La postura que el autor defiende y cómo reconocerla',
                         'narra': 'Bienvenido. En lectura crítica muchas preguntas piden la tesis de un texto. Veamos qué es, '
                                  'qué señales la delatan y cuál es la trampa más común.'}),
            ('ideas', {'t': 'Tesis y argumentos', 'icono': 'banco-c-len-libro',
                       'p': ['Tesis: la postura que el autor defiende.',
                             'Argumentos: las razones que la sostienen.',
                             'Prueba: ¿todo el texto sirve para convencerme de esto?'],
                       'narra': 'La tesis es la postura que el autor defiende. Los argumentos son las razones que da para '
                                'sostenerla. Una prueba sencilla: pregúntese si todo lo demás del texto sirve para convencerlo '
                                'de esa idea. Si la respuesta es sí, encontró la tesis.'}),
            ('situacion', {'lugar': 'consejo académico',
                           'ctx': 'Dos docentes leen un texto de opinión para la reunión de área.',
                           'd': [('docente-rural-piensa', 'El autor dice que las tareas forman disciplina. Esa es su tesis, ¿no?'),
                                 ('docente-matematicas-explica', 'Ojo: eso lo cita para contradecirlo. Mire lo que viene después del «sin embargo».')],
                           'narra': 'Escuchemos esta conversación en el consejo académico.'}),
            ('ejemplo', {'t': 'Leamos el texto', 'p': [TEXTO_TAREAS], 'tam': 44,
                         'res': 'Señal: «Sin embargo…» anuncia la postura del autor.',
                         'narra': 'Este es el texto. Empieza con una opinión ajena: que muchas tareas forman disciplina. Luego '
                                  'aparece «sin embargo», que anuncia la postura del autor. Fíjese en la última oración: empieza '
                                  'con «por eso».'}),
            ('pregunta', {'q': '¿Cuál es la tesis del texto?',
                          'o': ['Dejar muchas tareas forma disciplina.',
                                'Hay que dejar más tareas en todas las áreas.',
                                'Más que la cantidad, importa que cada tarea tenga sentido para el estudiante.',
                                'Los estudiantes no hacen las tareas.'],
                          'r': 2,
                          'e': 'El autor presenta una opinión ajena (las tareas forman disciplina) para contradecirla. Su '
                               'postura aparece al final: cuidar el sentido de cada tarea más que la cantidad.'}),
            ('pregunta', {'q': 'En el texto, la oración «una tarea solo sirve si el estudiante entiende para qué la hace» es…',
                          'o': ['la tesis del autor.', 'un argumento que apoya la tesis.',
                                'la opinión que el autor refuta.', 'un ejemplo sin relación con la tesis.'],
                          'r': 1,
                          'e': 'Es la razón que lleva a la conclusión («por eso…»): un argumento. La tesis es la idea que '
                               'ese argumento sostiene.'}),
            ('ideas', {'t': 'Señales que ayudan', 'icono': 'banco-c-len-lapiz',
                       'p': ['«Considero que», «es necesario», «por tanto».',
                             '«Se suele decir… pero…»: viene la postura del autor.',
                             'Trampa: tomar como tesis la idea que se refuta.'],
                       'narra': 'Algunas expresiones ayudan: considero que, es necesario, por tanto. Y una estructura muy '
                                'frecuente: se suele decir tal cosa, pero en realidad otra. Lo que viene después del pero suele '
                                'ser la tesis. La trampa más común es elegir la opinión que el autor cita para refutarla.'}),
            ('pregunta', {'q': '¿Qué expresión suele anunciar que el autor va a contradecir una idea ajena?',
                          'o': ['«Por ejemplo».', '«Además».', '«En primer lugar».', '«Sin embargo».'],
                          'r': 3,
                          'e': '«Sin embargo» es un conector de contraste: introduce una idea que se opone a lo anterior. '
                               '«Además» suma, «por ejemplo» ilustra y «en primer lugar» ordena.'}),
            ('cierre', {'p': ['Tesis: la postura que el autor defiende.',
                              'Lo que viene tras «sin embargo» o «pero» suele ser la tesis.',
                              'No confunda la tesis con un argumento o con la idea refutada.'],
                        'narra': 'Para recordar: la tesis es la postura del autor; lo que viene después de un sin embargo o '
                                 'un pero suele ser la tesis; y no la confunda con un argumento ni con la idea que el autor '
                                 'refuta. Ahora, haga el reto del tema.'}),
        ],
    },
]
