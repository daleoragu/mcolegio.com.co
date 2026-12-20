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
    {
        'seccion': 'lectura', 'tema': 'Idea principal', 'titulo': 'Encontrar la idea principal', 'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Tema, idea y tres filtros para descartar opciones',
                         'narra': 'Hola. Muchas preguntas de lectura crítica piden la idea principal. Veamos cómo encontrarla '
                                  'y cómo descartar las opciones que parecen buenas, pero no lo son.'}),
            ('ideas', {'t': 'Tema e idea no son lo mismo', 'icono': 'banco-c-len-libro',
                       'p': ['Tema: de qué habla el texto.',
                             'Idea principal: qué afirma el texto sobre ese tema.',
                             'Los ejemplos y los datos están para sostenerla.'],
                       'narra': 'El tema es de qué habla el texto; suele caber en una palabra. La idea principal es lo que el '
                                'texto afirma sobre ese tema. Los ejemplos, los datos y las anécdotas están para sostenerla.'}),
            ('situacion', {'lugar': 'biblioteca',
                           'ctx': 'Una docente prepara a su grupo para la prueba de lectura.',
                           'd': [('estudiante-mujer-piensa', 'Yo siempre escojo la frase más bonita del texto. ¿Está mal?'),
                                 ('docente-rural-explica', 'Puede ser solo un detalle. Pregúntese qué dice el texto entero.')],
                           'narra': 'Escuchemos esta conversación en la biblioteca.'}),
            ('ideas', {'t': 'Tres filtros para descartar', 'icono': 'banco-c-emo-pensando',
                       'p': ['Muy específica: habla solo de un ejemplo.',
                             'Muy general: serviría para cualquier texto.',
                             'Dice algo que el texto no dice, aunque sea cierto.'],
                       'narra': 'Use tres filtros. Descarte la opción muy específica, que habla solo de un ejemplo o de un '
                                'párrafo. Descarte la muy general, que serviría para cualquier texto. Y descarte la que dice algo '
                                'que el texto no dice, aunque sea cierto en la vida real.'}),
            ('ejemplo', {'t': 'Leamos un texto corto',
                         'p': ['«En la vereda, la huerta escolar enseña fracciones al repartir las parcelas,',
                               'ciencias al observar cómo crecen las plantas',
                               'y lenguaje al escribir el diario del cultivo.»'],
                         'res': 'Idea principal: la huerta escolar sirve para aprender varias áreas',
                         'narra': 'Leamos este texto. Habla de fracciones, de ciencias y de lenguaje, pero todas las frases '
                                  'dicen lo mismo: la huerta escolar sirve para aprender varias áreas. Esa es la idea principal.'}),
            ('pregunta', {'q': 'En el texto de la huerta, ¿por qué «la huerta enseña fracciones» NO es la idea principal?',
                          'o': ['Porque es falsa.', 'Porque es demasiado general.', 'Porque el texto no lo dice.',
                                'Porque es solo uno de los ejemplos.'],
                          'r': 3,
                          'e': 'Es un detalle: uno de los tres ejemplos que sostienen la idea. El texto sí lo dice y no es '
                               'general; es demasiado específica.'}),
            ('pregunta', {'q': '«Las tutorías entre estudiantes mejoran la comprensión de quien explica y de quien aprende; '
                               'además, fortalecen la confianza del grupo.» ¿Cuál es la idea principal?',
                          'o': ['Las tutorías entre estudiantes benefician a ambos y al grupo.', 'Explicar es difícil.',
                                'La confianza es un valor importante.', 'Los docentes deben explicar más.'],
                          'r': 0,
                          'e': 'A recoge todo el enunciado. B y D no aparecen en el texto, y C es demasiado general.'}),
            ('pregunta', {'q': 'Un texto presenta datos de tres colegios que redujeron la deserción con tutorías. ¿Qué opción '
                               'es demasiado general para ser la idea principal?',
                          'o': ['Las tutorías pueden ayudar a reducir la deserción.', 'La educación es importante.',
                                'Un colegio redujo la deserción a la mitad.', 'Los colegios usaron tutorías entre pares.'],
                          'r': 1,
                          'e': '«La educación es importante» serviría para casi cualquier texto. C es un detalle y A es la '
                               'idea que el texto sostiene con los datos.'}),
            ('cierre', {'p': ['Tema: de qué habla. Idea: qué afirma.',
                              'Descarte lo muy específico y lo muy general.',
                              'Descarte lo que el texto no dice.'],
                        'narra': 'Para recordar: el tema es de qué habla el texto y la idea es lo que afirma. Descarte lo muy '
                                 'específico, lo muy general y lo que el texto no dice. Ahora, haga el reto del tema.'}),
        ],
    },
]
