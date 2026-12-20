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
    {
        'seccion': 'situacional', 'tema': 'Peticiones y respuestas', 'titulo': 'El derecho de petición en el colegio', 'guia': 'coordinador',
        'escenas': [
            ('portada', {'sub': 'Plazos y decisiones con la Ley 1755 de 2015',
                         'narra': 'Hola. Familias, docentes y estudiantes hacen peticiones al colegio todos los días. Responder '
                                  'bien y a tiempo es una obligación. Veamos los plazos y las decisiones más frecuentes.'}),
            ('ideas', {'t': 'Tres plazos clave', 'icono': 'banco-c-len-sobre',
                       'p': ['Regla general: 15 días para resolver.',
                             'Documentos e información: 10 días.',
                             'Consultas: 30 días.'],
                       'narra': 'El derecho de petición está en el artículo 23 de la Constitución, y hoy lo regula la Ley 1755 '
                                'de 2015. Su artículo 14 fija los plazos: como regla general, quince días siguientes a la '
                                'recepción; para documentos e información, diez días; y para consultas, treinta días.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'Un padre pide en persona una copia del informe académico de su hijo.',
                           'd': [('padre-explica', 'Necesito copia del informe de mi hijo. ¿Tengo que traer una carta?'),
                                 ('coordinador-explica', 'No hace falta: su petición verbal vale. Dejo constancia y le respondo a tiempo.')],
                           'narra': 'Veamos esta situación en coordinación. El artículo 15 permite presentar peticiones '
                                    'verbalmente, dejando constancia.'}),
            ('pregunta', {'q': 'Una madre pide por escrito copia de un documento del proceso de su hijo. ¿En qué plazo debe '
                               'resolverse esta petición?',
                          'o': ['15 días', '30 días', '5 días', '10 días'],
                          'r': 3,
                          'e': 'Es una petición de documentos: según el art. 14, num. 1, de la Ley 1755 se resuelve dentro de '
                               'los 10 días siguientes a su recepción.'}),
            ('ideas', {'t': 'Si no alcanza el tiempo', 'icono': 'banco-c-esc-reloj',
                       'p': ['Informe antes de que venza el plazo.',
                             'Explique el motivo y dé una nueva fecha.',
                             'La nueva fecha no puede pasar del doble del plazo inicial.'],
                       'narra': 'Si excepcionalmente no se alcanza a responder, el parágrafo del artículo 14 indica qué hacer: '
                                'informar al interesado antes del vencimiento, explicar el motivo de la demora y señalar un plazo '
                                'razonable, que no puede exceder el doble del inicial.'}),
            ('pregunta', {'q': 'Llega al colegio una petición escrita sobre un asunto que solo puede resolver la secretaría de '
                               'educación. ¿Qué debe hacer el colegio?',
                          'o': ['Archivarla porque no es de su competencia.',
                                'Informar al interesado y remitirla a la secretaría dentro de los 5 días.',
                                'Responder lo que se pueda, aunque no sea competente.',
                                'Devolverla al peticionario sin explicación.'],
                          'r': 1, 'situacional': True,
                          'e': 'El art. 21 indica que, si la petición escrita no es de su competencia, se informa al interesado '
                               'y se remite al competente dentro de los 5 días siguientes a la recepción.'}),
            ('pregunta', {'q': 'A una petición le falta un documento necesario para decidir. ¿Qué indica la ley?',
                          'o': ['Requerir al peticionario dentro de 10 días para que la complete en máximo un mes.',
                                'Negarla de inmediato.',
                                'Esperar a que el peticionario la complete, sin avisarle.',
                                'Resolverla sin el documento.'],
                          'r': 0, 'situacional': True,
                          'e': 'Según el art. 17, se requiere al peticionario dentro de los 10 días siguientes para que la '
                               'complete en máximo un mes. Si no lo hace, se entiende que desistió.'}),
            ('cierre', {'p': ['General 15 días; documentos 10; consultas 30.',
                              'La petición verbal también vale: se deja constancia.',
                              'Si no es competente: informar y remitir en 5 días.'],
                        'narra': 'Para recordar: quince días como regla general, diez para documentos y treinta para consultas; '
                                 'la petición verbal también vale, dejando constancia; y si no es de su competencia, se informa y '
                                 'se remite en cinco días. Ahora, haga el reto del tema.'}),
        ],
    },
]
