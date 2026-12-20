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
    {
        'seccion': 'lectura', 'tema': 'Evaluar argumentos', 'titulo': 'Evaluar argumentos y detectar falacias', 'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Premisas, conclusión y falacias frecuentes',
                         'narra': 'Hola. En lectura crítica no basta con entender el texto: hay que juzgar si sus argumentos se '
                                  'sostienen. Veamos cómo hacerlo.'}),
            ('ideas', {'t': 'Un argumento es fuerte si…', 'icono': 'banco-c-len-pergamino',
                       'p': ['Sus premisas son verdaderas o razonables.',
                             'Las premisas sí llevan a la conclusión.',
                             'Hay evidencia suficiente, no un solo caso.'],
                       'narra': 'Un argumento es fuerte si sus premisas son verdaderas o razonables, si esas premisas sí llevan '
                                'a la conclusión, y si se apoya en evidencia suficiente y pertinente, no en un solo caso.'}),
            ('situacion', {'lugar': 'reunión de padres',
                           'ctx': 'En una reunión, un acudiente opina sobre los jóvenes del colegio.',
                           'd': [('padre-explica', 'Dos estudiantes copiaron en el examen: los jóvenes de hoy no tienen valores.'),
                                 ('docente-rural-piensa', 'Dos casos no alcanzan para hablar de todos los jóvenes.')],
                           'narra': 'Escuchemos este argumento en una reunión de padres.'}),
            ('ideas', {'t': 'Falacias frecuentes', 'ancho': True,
                       'p': ['Generalización apresurada: de pocos casos a todos.',
                             'Ataque a la persona: descalificar a quien habla, no su argumento.',
                             'Falsa causa: si B vino después de A, A causó B.',
                             'Falso dilema: solo dos opciones cuando hay más.'],
                       'narra': 'Estas son las falacias más frecuentes. La generalización apresurada pasa de pocos casos a todos. '
                                'El ataque a la persona descalifica a quien habla en vez de su argumento. La falsa causa supone '
                                'que, porque algo vino después, fue causado por lo anterior. Y el falso dilema presenta solo dos '
                                'opciones cuando hay más.'}),
            ('pregunta', {'q': '«Desde que el colegio instaló cámaras, subieron los resultados de las pruebas; por tanto, las '
                               'cámaras mejoran el aprendizaje.» ¿Qué falacia comete?',
                          'o': ['Ataque a la persona.', 'Falso dilema.', 'Falsa causa.', 'Hombre de paja.'],
                          'r': 2,
                          'e': 'Supone que, porque los resultados subieron después de instalar cámaras, las cámaras los '
                               'causaron. Pudieron influir muchos otros factores.'}),
            ('ejemplo', {'t': 'Debilitar o fortalecer',
                         'p': ['Argumento: «La tutoría entre pares mejoró la lectura en sexto».',
                               'Lo debilita: ese año también se duplicó el tiempo de lectura en clase.',
                               'Lo fortalece: un grupo parecido, sin tutoría, no mejoró.'],
                         'res': 'Debilitar: otra explicación. Fortalecer: descartarla',
                         'narra': 'Para debilitar un argumento, busque otra explicación posible del resultado. Para fortalecerlo, '
                                  'busque el dato que descarta esas otras explicaciones, como un grupo parecido que no tuvo '
                                  'tutoría y no mejoró.'}),
            ('pregunta', {'q': '«La propuesta de la docente de ciencias no sirve: ella llegó hace apenas un año al colegio.» '
                               '¿Qué falacia es?',
                          'o': ['Ataque a la persona.', 'Generalización apresurada.', 'Falsa causa.', 'Apelación a la mayoría.'],
                          'r': 0,
                          'e': 'Descalifica a quien propone, por su antigüedad, en lugar de discutir la propuesta. Es un ataque '
                               'a la persona.'}),
            ('pregunta', {'q': 'Argumento: «El refuerzo de los sábados mejoró los resultados de matemáticas.» ¿Qué dato lo '
                               'DEBILITA más?',
                          'o': ['Los estudiantes asistieron con entusiasmo.', 'El refuerzo lo dio un docente con experiencia.',
                                'El colegio quiere repetir el refuerzo.',
                                'Los resultados también mejoraron en quienes no asistieron.'],
                          'r': 3,
                          'e': 'Si también mejoraron quienes no asistieron, la mejora pudo deberse a otra causa. Las demás '
                               'opciones no ponen a prueba la relación entre el refuerzo y los resultados.'}),
            ('cierre', {'p': ['Revise premisas, conexión y evidencia.',
                              'Nombre la falacia: generalización, ataque, falsa causa…',
                              'Debilitar: otra explicación. Fortalecer: descartarla.'],
                        'narra': 'Para recordar: revise premisas, conexión y evidencia; nombre la falacia; y recuerde que debilitar '
                                 'es mostrar otra explicación y fortalecer es descartarla. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'lectura', 'tema': 'Función de un enunciado', 'titulo': '¿Para qué está esta frase?', 'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'La función de un enunciado y la pista de los conectores',
                         'narra': 'Hola. Muchas preguntas no piden qué dice una frase, sino para qué está en el texto. Veamos '
                                  'cómo reconocer su función.'}),
            ('ideas', {'t': 'Funciones frecuentes', 'ancho': True,
                       'p': ['Ejemplificar: por ejemplo, es el caso de…',
                             'Contrastar u objetar: sin embargo, pero, en cambio…',
                             'Explicar una causa: porque, ya que, debido a…',
                             'Concluir: por tanto, en consecuencia, así…'],
                       'narra': 'Una frase puede ejemplificar, con «por ejemplo» o «es el caso de». Puede contrastar u objetar, '
                                'con «sin embargo» o «pero». Puede explicar una causa, con «porque» o «ya que». O puede concluir, '
                                'con «por tanto» o «en consecuencia». También puede plantear el tema o definir un término.'}),
            ('situacion', {'lugar': 'sala de profesores',
                           'ctx': 'Dos docentes preparan un taller de lectura crítica.',
                           'd': [('docente-matematicas-piensa', '«¿Qué función cumple la frase?» ¿No es lo mismo que qué dice?'),
                                 ('docente-rural-explica', 'No: pregunta qué hace la frase en el texto. Mire los conectores.')],
                           'narra': 'Escuchemos esta conversación en la sala de profesores.'}),
            ('ejemplo', {'t': 'Una concesión',
                         'p': ['«Si bien las tareas en casa refuerzan hábitos,',
                               'su exceso reduce el tiempo de juego y de descanso.»',
                               'La primera parte admite una ventaja antes de objetar.'],
                         'res': 'Función: concesión («si bien…», «aunque…»)',
                         'narra': 'En esta frase, la primera parte admite una ventaja de las tareas antes de presentar la '
                                  'objeción. Esa función se llama concesión, y suele empezar con «si bien» o «aunque».'}),
            ('pregunta', {'q': '«El colegio amplió la jornada de lectura; por tanto, los estudiantes leen más libros al año.» '
                               '¿Qué función cumple la parte que empieza con «por tanto»?',
                          'o': ['Ejemplificar.', 'Concluir.', 'Contrastar.', 'Definir.'],
                          'r': 1,
                          'e': '«Por tanto» introduce una conclusión a partir de lo anterior.'}),
            ('ideas', {'t': 'Cómo responder', 'icono': 'banco-c-len-libro',
                       'p': ['Lea la frase anterior y la siguiente.',
                             'Busque el conector: es la pista principal.',
                             'Pregúntese qué hace la frase, no qué dice.'],
                       'narra': 'Para responder, lea la frase anterior y la siguiente, porque la función se ve en la relación '
                                'entre ellas. Busque el conector, que es la pista principal. Y pregúntese qué hace la frase, no '
                                'qué dice.'}),
            ('pregunta', {'q': '«Muchos creen que repetir el año ayuda a aprender. Sin embargo, varios estudios señalan que '
                               'aumenta la deserción.» ¿Qué función cumple la segunda oración?',
                          'o': ['Dar un ejemplo de la primera.', 'Explicar la causa de la primera.', 'Definir un término.',
                                'Objetar la idea de la primera.'],
                          'r': 3,
                          'e': 'El conector «sin embargo» introduce una objeción a lo que «muchos creen».'}),
            ('pregunta', {'q': '«Las fracciones cuestan a muchos estudiantes. Por ejemplo, creen que 1/4 es mayor que 1/3 '
                               'porque 4 es mayor que 3.» ¿Qué función cumple la segunda oración?',
                          'o': ['Ejemplificar la dificultad.', 'Concluir el texto.', 'Objetar la primera oración.',
                                'Plantear un tema nuevo.'],
                          'r': 0,
                          'e': '«Por ejemplo» introduce un caso concreto de la dificultad que plantea la primera oración.'}),
            ('cierre', {'p': ['Pregunte qué hace la frase, no qué dice.',
                              'Los conectores son la pista principal.',
                              'Lea la frase anterior y la siguiente.'],
                        'narra': 'Para recordar: pregunte qué hace la frase, no qué dice; los conectores son la pista principal; '
                                 'y lea siempre la frase anterior y la siguiente. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'lectura', 'tema': 'Lectura de textos educativos', 'titulo': 'Leer textos educativos con datos',
        'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Puntos porcentuales, causas y supuestos',
                         'narra': 'Hola. Los textos educativos suelen traer datos: porcentajes, promedios, resultados. Veamos '
                                  'cómo leerlos con ojo crítico.'}),
            ('ideas', {'t': 'Tres cosas que se evalúan', 'icono': 'banco-c-len-libro',
                       'p': ['Entender lo que dice el texto.',
                             'Comprender cómo se articulan sus partes.',
                             'Reflexionar sobre el texto y evaluar su contenido.'],
                       'narra': 'En lectura crítica se evalúan tres cosas: entender lo que dice el texto, comprender cómo se '
                                'articulan sus partes para darle sentido, y reflexionar sobre el texto y evaluar su contenido.'}),
            ('situacion', {'lugar': 'consejo académico',
                           'ctx': 'Un informe dice: «La aprobación pasó de 40 % a 50 %: subió un 10 %».',
                           'd': [('rector-piensa', 'Subió diez por ciento. ¿Está bien dicho?'),
                                 ('docente-rural-explica', 'Subió 10 puntos porcentuales; en términos relativos, un 25 %.')],
                           'narra': 'Veamos este informe en el consejo académico.'}),
            ('ejemplo', {'t': 'Puntos porcentuales y porcentaje',
                         'p': ['De 40 % a 50 %: 50 − 40 = 10 puntos porcentuales.',
                               'Aumento relativo: 10 ÷ 40 = 0,25 → 25 %.',
                               'Los dos datos son ciertos, pero dicen cosas distintas.'],
                         'res': 'Puntos porcentuales no es lo mismo que porcentaje de cambio',
                         'narra': 'De cuarenta a cincuenta por ciento hay diez puntos porcentuales. Pero, en términos relativos, '
                                  'diez sobre cuarenta es un aumento del veinticinco por ciento. Los dos datos son ciertos, pero '
                                  'dicen cosas distintas.'}),
            ('pregunta', {'q': 'La asistencia a la escuela de padres pasó de 20 % a 30 %. ¿Qué afirmación es correcta?',
                          'o': ['Aumentó 10 %.', 'Aumentó 10 puntos porcentuales, es decir, un 50 % relativo.',
                                'Aumentó 30 %.', 'Aumentó 1,5 puntos porcentuales.'],
                          'r': 1,
                          'e': '30 − 20 = 10 puntos porcentuales, y 10 ÷ 20 = 0,5: un aumento relativo del 50 %.'}),
            ('ideas', {'t': 'Correlación no es causalidad', 'icono': 'banco-c-mat-grafica',
                       'p': ['Que dos cosas cambien juntas no prueba que una cause la otra.',
                             'Hace falta comparar con un grupo parecido.',
                             'Supuesto implícito: idea no escrita que el argumento necesita.'],
                       'narra': 'Que dos cosas cambien juntas no prueba que una cause la otra. Para concluirlo hace falta un grupo '
                                'de comparación y controlar otras variables. Y conviene buscar el supuesto implícito: la idea no '
                                'escrita que debe ser cierta para que el argumento funcione.'}),
            ('pregunta', {'q': '«Este año usamos tabletas en clase y el promedio subió; las tabletas mejoraron el aprendizaje.» '
                               '¿Qué supuesto implícito tiene el argumento?',
                          'o': ['Que ningún otro factor explica la subida del promedio.', 'Que las tabletas son costosas.',
                                'Que los estudiantes prefieren las tabletas.', 'Que el año escolar fue más corto.'],
                          'r': 0,
                          'e': 'Para que la conclusión funcione, hay que suponer que nada más cambió: otros docentes, otra prueba '
                               'u otro grupo. Ese es el supuesto que hay que revisar.'}),
            ('pregunta', {'q': 'Un colegio quiere saber si su programa de lectura funcionó. ¿Qué dato permite una conclusión más '
                               'sólida?',
                          'o': ['La opinión del docente que lo diseñó.', 'El promedio del grupo que participó, sin comparar.',
                                'El testimonio de un estudiante que mejoró.',
                                'La comparación con un grupo parecido que no participó.'],
                          'r': 3, 'situacional': True,
                          'e': 'Comparar con un grupo parecido que no participó ayuda a descartar otras explicaciones. Las demás '
                               'opciones son útiles, pero no permiten concluir que el programa causó la mejora.'}),
            ('cierre', {'p': ['Puntos porcentuales no son porcentaje de cambio.',
                              'Correlación no es causalidad: busque la comparación.',
                              'Identifique el supuesto que el argumento necesita.'],
                        'narra': 'Para recordar: puntos porcentuales no son porcentaje de cambio; correlación no es causalidad; '
                                 'e identifique el supuesto implícito. Ahora, haga el reto del tema.'}),
        ],
    },
]
