"""Videos de pizarra: juicio situacional (tanda 7b). Situaciones y preguntas propias, datos ficticios."""

VIDEOS = [
    {
        'seccion': 'situacional', 'tema': 'Diálogo con las familias', 'titulo': 'Conversar con una familia molesta',
        'guia': 'orientadora',
        'escenas': [
            ('portada', {'sub': 'Escuchar, informar con evidencias y acordar compromisos',
                         'narra': 'Hola. Muchas preguntas de juicio situacional ponen al docente frente a una familia preocupada o '
                                  'molesta. Veamos qué respuesta suele ser la mejor y por qué.'}),
            ('situacion', {'lugar': 'sala de atención a padres',
                           'ctx': 'Un padre llega sin cita, molesto porque su hija perdió matemáticas en el segundo período.',
                           'd': [('padre-explica', '¡Mi hija estudia mucho! Ese profesor la tiene montada.'),
                                 ('docente-matematicas-explica', 'Gracias por venir. Revisemos juntos sus trabajos y lo que necesita.')],
                           'narra': 'Imagine esta escena al final de la jornada.'}),
            ('ideas', {'t': 'Lo que funciona', 'icono': 'banco-c-len-globo-dialogo',
                       'p': ['Escuchar primero y reconocer la preocupación.',
                             'Mostrar evidencias: trabajos, criterios del SIEE, registros.',
                             'Cerrar con compromisos de la familia, del estudiante y del colegio.'],
                       'narra': 'La mejor respuesta suele tener tres pasos. Primero, escuchar y reconocer la preocupación, sin '
                                'ponerse a la defensiva. Segundo, informar con evidencias: los trabajos, los criterios del sistema '
                                'de evaluación, los registros. Y tercero, cerrar con compromisos de todos, por escrito.'}),
            ('pregunta', {'q': 'Un padre llega molesto por una nota. ¿Cuál es la mejor primera acción del docente?',
                          'o': ['Pedirle que se retire y vuelva con cita.',
                                'Escucharlo, reconocer su preocupación y revisar con él las evidencias.',
                                'Remitirlo de inmediato a la rectoría.',
                                'Cambiar la nota para evitar el conflicto.'],
                          'r': 1,
                          'e': 'Escuchar y revisar evidencias abre el diálogo y mantiene los criterios. Cambiar la nota sin '
                               'razones o evadir la conversación no resuelve el problema.'}),
            ('ideas', {'t': 'Errores que hay que evitar', 'icono': 'banco-c-emo-pensando',
                       'p': ['Discutir delante del estudiante o de otras familias.',
                             'Prometer lo que no depende del docente.',
                             'Comparar con otros estudiantes o revelar sus datos.'],
                       'narra': 'También hay respuestas que casi siempre son incorrectas: discutir en público, prometer cosas que '
                                'no dependen de uno, o comparar con otros estudiantes y revelar sus datos. Recuerde que la '
                                'información de cada estudiante es reservada.'}),
            ('ejemplo', {'t': 'Si la familia no queda conforme',
                         'p': ['Se le explica el conducto regular del SIEE.',
                               'Puede presentar su reclamación por escrito ante la instancia que corresponda.'],
                         'res': 'El docente informa el camino; no lo bloquea ni lo salta.',
                         'narra': 'Y si la familia no queda conforme, el docente le explica el conducto regular que fija el sistema '
                                  'institucional de evaluación, para que presente su reclamación ante la instancia que corresponda. '
                                  'No la bloquea, ni se salta los pasos.'}),
            ('pregunta', {'q': 'La familia sigue en desacuerdo después de revisar las evidencias. ¿Qué debe hacer el docente?',
                          'o': ['Dar por terminada la conversación.',
                                'Explicarle el conducto regular de reclamación del SIEE.',
                                'Decirle que demande al colegio.', 'Pedir a otro docente que cambie la nota.'],
                          'r': 1,
                          'e': 'El sistema institucional de evaluación debe tener mecanismos de reclamación. Informarlos respeta '
                               'el derecho de la familia y el debido proceso.'}),
            ('cierre', {'p': ['Escuchar y reconocer.', 'Informar con evidencias.',
                              'Acordar compromisos y mostrar el conducto regular.'],
                        'narra': 'Para recordar: escuche, informe con evidencias y acuerde compromisos; y si no hay acuerdo, muestre '
                                 'el conducto regular. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'situacional', 'tema': 'Trabajo con docentes y colegas', 'titulo': 'Resolver un desacuerdo entre colegas',
        'guia': 'coordinadora',
        'escenas': [
            ('portada', {'sub': 'Diálogo directo, acuerdos de área y foco en los estudiantes',
                         'narra': 'Bienvenido. En el concurso aparecen situaciones de desacuerdo entre colegas. La clave para '
                                  'elegir bien es pensar primero en los estudiantes y en los acuerdos institucionales.'}),
            ('situacion', {'lugar': 'reunión de área',
                           'ctx': 'Dos docentes de grado séptimo evalúan el mismo tema con criterios muy distintos.',
                           'd': [('docente-matematicas-preocupa', 'Mis estudiantes dicen que en el otro curso todo es más fácil.'),
                                 ('coordinadora-explica', 'Pongámonos de acuerdo en el área: mismos criterios para el mismo grado.')],
                           'narra': 'Veamos un caso en la reunión de área.'}),
            ('ideas', {'t': 'Cómo actuar', 'icono': 'banco-c-soc-familia',
                       'p': ['Hablar directamente con el colega, con respeto y en privado.',
                             'Llevar el tema al área para acordar criterios comunes.',
                             'Si persiste, acudir a la coordinación por el conducto regular.'],
                       'narra': 'La secuencia que suele ser correcta es: primero, hablar directamente con el colega, con respeto y '
                                'en privado. Después, llevar el tema a la reunión de área para acordar criterios comunes. Y solo '
                                'si el problema persiste, acudir a la coordinación por el conducto regular.'}),
            ('pregunta', {'q': 'Usted nota que un colega califica el mismo tema con criterios muy distintos a los suyos. ¿Qué hace primero?',
                          'o': ['Comentarlo con los estudiantes.', 'Quejarse por escrito ante la rectoría.',
                                'Conversar con el colega y proponer acordar criterios en el área.',
                                'No hacer nada: cada docente es autónomo.'],
                          'r': 2,
                          'e': 'El diálogo directo y el acuerdo en el área atienden el problema sin exponer al colega y '
                               'protegen la equidad en la evaluación de los estudiantes.'}),
            ('ideas', {'t': 'Señales de una buena respuesta', 'icono': 'banco-c-tec-engranajes',
                       'p': ['Pone en el centro el aprendizaje de los estudiantes.',
                             'Usa los espacios institucionales: área, consejo académico.',
                             'No expone ni desautoriza a nadie frente a los estudiantes.'],
                       'narra': 'En estas preguntas, la mejor opción casi siempre pone en el centro el aprendizaje de los '
                                'estudiantes, usa los espacios institucionales, como el área o el consejo académico, y no expone '
                                'ni desautoriza a ningún colega frente a los estudiantes.'}),
            ('ejemplo', {'t': 'Colaborar, no competir',
                         'p': ['Compartir planeaciones y materiales.',
                               'Observar clases entre pares con un propósito de mejora.'],
                         'res': 'El trabajo en equipo mejora la práctica de todos.',
                         'narra': 'Y más allá del conflicto, el trabajo con colegas es una oportunidad: compartir planeaciones y '
                                  'materiales, u observar clases entre pares con un propósito de mejora.'}),
            ('pregunta', {'q': 'Un estudiante critica en clase la forma de enseñar de otro docente. ¿Cuál es la respuesta más adecuada?',
                          'o': ['Darle la razón para ganar su confianza.',
                                'Escucharlo sin desautorizar al colega y sugerirle hablar con él o con su director de grupo.',
                                'Regañarlo delante del grupo.', 'Contarle al colega quién lo criticó.'],
                          'r': 1,
                          'e': 'Escuchar sin desautorizar al colega y orientar al estudiante hacia el diálogo y el conducto regular '
                               'protege la convivencia y el respeto entre docentes.'}),
            ('cierre', {'p': ['Primero, diálogo directo y respetuoso.', 'Luego, acuerdos en el área.',
                              'Siempre: foco en los estudiantes.'],
                        'narra': 'Para recordar: primero el diálogo directo, luego los acuerdos en el área, y siempre con el foco '
                                 'en los estudiantes. Ahora, haga el reto del tema.'}),
        ],
    },
]
