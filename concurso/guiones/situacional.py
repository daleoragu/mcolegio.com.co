"""Videos de pizarra: juicio situacional. Situaciones y preguntas propias, datos ficticios."""

VIDEOS = [
    {
        'seccion': 'situacional', 'tema': 'Convivencia y protección de derechos',
        'titulo': 'Decidir bien ante un caso de convivencia', 'guia': 'coordinador',
        'escenas': [
            ('portada', {'sub': 'Clasificar la situación y seguir el protocolo correcto',
                         'narra': 'Hola. En el juicio situacional no basta con saber la norma: hay que decidir qué hacer primero. '
                                  'Veamos un caso y los protocolos del Decreto 1965 de 2013.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'Una estudiante de décimo llega a contar algo que le pasa desde hace semanas.',
                           'd': [('estudiante-mujer-preocupa', 'En un grupo de chat del curso se burlan de mí y publican fotos mías editadas.'),
                                 ('coordinador-piensa', 'Gracias por contármelo. No está sola: vamos a actuar con el protocolo.')],
                           'narra': 'Escuchemos lo que pasa en la coordinación.'}),
            ('pregunta', {'situacional': True,
                          'q': 'Las burlas son repetidas, por redes y sin daño físico. ¿Cómo se clasifica la situación?',
                          'o': ['Tipo I, porque no hubo golpes.', 'Tipo II: ciberacoso repetido que no es delito.',
                                'Tipo III, siempre que haya redes sociales.', 'Es un asunto privado, fuera del colegio.'],
                          'r': 1,
                          'e': 'El ciberacoso repetido o sistemático, sin las características de un delito, es una situación '
                               'tipo II. Que ocurra por redes no lo saca del ámbito escolar: afecta a estudiantes del colegio.'}),
            ('ideas', {'t': 'Protocolo tipo II: lo primero', 'icono': 'banco-c-cie-corazon',
                       'p': ['Si hay daño, atención inmediata en salud física y mental.',
                             'Proteger a quien informa y evitar represalias.',
                             'Informar a las familias y dejar constancia.'],
                       'narra': 'En el protocolo tipo dos, lo primero es la persona. Si hay daño al cuerpo o a la salud, se '
                                'garantiza atención inmediata en salud física y mental. Se protege a quien informa, se evitan '
                                'las represalias, se informa a las familias y se deja constancia de todo.'}),
            ('pregunta', {'situacional': True,
                          'q': 'Un estudiante llega con una lesión leve después de una agresión que se repite. ¿Qué debe hacerse primero?',
                          'o': ['Garantizar la atención inmediata en salud física y mental.',
                                'Citar a las familias para la semana siguiente.',
                                'Suspender a los involucrados mientras se aclara.',
                                'Esperar la próxima reunión del comité de convivencia.'],
                          'r': 0,
                          'e': 'Cuando hay daño al cuerpo o a la salud, el primer paso del protocolo tipo II es garantizar la '
                               'atención inmediata en salud. Lo demás viene después.'}),
            ('ideas', {'t': 'Tipo III: presunto delito', 'icono': 'banco-c-soc-balanza',
                       'p': ['Atención en salud, si se requiere.',
                             'El presidente del comité informa de inmediato a la Policía Nacional.',
                             'Se cita al comité y se protege a la víctima.'],
                       'narra': 'Si la agresión constituye un presunto delito, es una situación tipo tres. Además de la atención '
                                'en salud, el presidente del comité escolar de convivencia pone el caso, de inmediato, en '
                                'conocimiento de la Policía Nacional; se informa a las familias, se cita al comité y se '
                                'adoptan medidas de protección.'}),
            ('pregunta', {'q': 'En una situación tipo III, ¿quién pone el caso en conocimiento de la Policía según el protocolo?',
                          'o': ['El docente que conoció el caso, en lugar del colegio.',
                                'Únicamente la familia de la víctima.',
                                'El presidente del comité escolar de convivencia.',
                                'El personero de los estudiantes.'],
                          'r': 2,
                          'e': 'El artículo 44 del Decreto 1965 asigna al presidente del comité escolar de convivencia poner '
                               'la situación, de inmediato, en conocimiento de la Policía Nacional, y dejar constancia.'}),
            ('cierre', {'p': ['Primero se escucha, se protege y se clasifica.',
                              'Tipo II con daño: atención en salud antes que nada.',
                              'Tipo III: el presidente del comité informa a la Policía.'],
                        'narra': 'Para recordar: primero se escucha, se protege y se clasifica la situación; si hay daño, la '
                                 'atención en salud va antes que todo; y en tipo tres, el presidente del comité informa a la '
                                 'Policía. Ahora, haga el reto del tema.'}),
        ],
    },
]
