"""Videos de pizarra: competencias pedagógicas. Situaciones y preguntas propias (datos ficticios)."""

VIDEOS = [
    {
        'seccion': 'pedagogica', 'tema': 'Evaluación', 'titulo': 'La evaluación formativa', 'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Evaluar para aprender, no solo para poner una nota',
                         'narra': 'Bienvenido. En este video vamos a repasar la evaluación formativa: para qué se evalúa, '
                                  'cómo dar una buena retroalimentación y qué dice el Decreto 1290.'}),
            ('ideas', {'t': '¿Para qué evaluamos?', 'icono': 'banco-c-mat-grafica',
                       'p': ['Diagnóstica: al inicio, para saber de dónde parte el grupo.',
                             'Formativa: durante el proceso, para ajustar la enseñanza.',
                             'Sumativa: al final, para valorar lo logrado.'],
                       'narra': 'Hay tres momentos. La evaluación diagnóstica, al inicio, nos dice de dónde parte el grupo. '
                                'La formativa ocurre durante el proceso y sirve para ajustar la enseñanza. Y la sumativa, '
                                'al final, valora lo que se logró. En el concurso casi siempre gana la mirada formativa.'}),
            ('situacion', {'lugar': 'sala de profesores',
                           'ctx': 'Grado séptimo. La mitad del curso confundió área y perímetro en el quiz.',
                           'd': [('docente-matematicas-preocupa', 'La mitad del grupo confundió área y perímetro. Ya puse las notas.'),
                                 ('coordinadora-explica', '¿Y qué piensa hacer con esa información antes de seguir?')],
                           'narra': 'Veamos una situación en la sala de profesores.'}),
            ('pregunta', {'situacional': True,
                          'q': '¿Qué decisión refleja mejor una evaluación formativa en este caso?',
                          'o': ['Dejar la nota y pasar al siguiente tema para no atrasarse.',
                                'Retomar área y perímetro con otra estrategia y volver a revisar lo aprendido.',
                                'Repetir el mismo quiz la semana siguiente.',
                                'Pedir a las familias que refuercen el tema en casa.'],
                          'r': 1,
                          'e': 'La evaluación formativa sirve para ajustar la enseñanza: si la mitad del grupo no '
                               'comprendió, se cambia la estrategia y se vuelve a verificar el aprendizaje.'}),
            ('ideas', {'t': 'Retroalimentación que funciona', 'icono': 'banco-c-len-globo-dialogo',
                       'p': ['Oportuna: llega cuando todavía sirve.',
                             'Específica: dice qué está bien y qué falta.',
                             'Dice cómo mejorar: «revisa el signo al despejar».',
                             'Sobre el trabajo, no sobre la persona.'],
                       'narra': 'Una buena retroalimentación es oportuna, porque llega cuando todavía sirve; es específica, '
                                'porque señala qué está bien y qué falta; y dice cómo mejorar. Además se da sobre el trabajo, '
                                'nunca sobre la persona. Decir solo «bien» o «mal» no orienta a nadie.'}),
            ('pregunta', {'q': 'Un estudiante entrega un problema con un error al despejar. ¿Cuál retroalimentación es más formativa?',
                          'o': ['«Mal. Repítalo.»',
                                '«Usted siempre se equivoca en lo mismo.»',
                                '«El planteamiento está bien; revise el signo al pasar el 5 al otro lado y compruebe.»',
                                '«Le pongo 3,0 para que mejore.»'],
                          'r': 2,
                          'e': 'Reconoce lo que está bien, señala el error concreto y dice cómo corregirlo. Las demás '
                               'opciones califican o juzgan, pero no orientan.'}),
            ('ideas', {'t': 'El Decreto 1290 en tres ideas', 'icono': 'banco-c-soc-balanza',
                       'p': ['Cada colegio construye su SIEE y el consejo directivo lo aprueba.',
                             'Escala nacional: Superior, Alto, Básico y Bajo.',
                             'El SIEE prevé estrategias de apoyo y la promoción anticipada.'],
                       'narra': 'El Decreto 1290 de 2009, hoy compilado en el Decreto 1075 de 2015, regula la evaluación en '
                                'básica y media. Cada colegio construye su Sistema Institucional de Evaluación, el SIEE, que '
                                'aprueba el consejo directivo. La escala nacional tiene cuatro desempeños: superior, alto, '
                                'básico y bajo. Y el SIEE debe prever estrategias de apoyo y la promoción anticipada.'}),
            ('pregunta', {'q': '¿Quién aprueba el Sistema Institucional de Evaluación de los Estudiantes (SIEE)?',
                          'o': ['El consejo académico.', 'El consejo directivo.', 'La secretaría de educación.',
                                'El rector, por resolución.'],
                          'r': 1,
                          'e': 'El artículo 8 del Decreto 1290 ordena aprobar el SIEE en sesión del consejo directivo, con '
                               'constancia en el acta. El consejo académico participa en su construcción.'}),
            ('cierre', {'p': ['Evaluar es para aprender y para ajustar la enseñanza.',
                              'Retroalimentar: oportuno, específico y con cómo mejorar.',
                              'SIEE: lo aprueba el consejo directivo; escala de cuatro desempeños.'],
                        'narra': 'Para recordar: la evaluación es para aprender y para ajustar la enseñanza. La '
                                 'retroalimentación debe ser oportuna, específica y decir cómo mejorar. Y el SIEE lo aprueba '
                                 'el consejo directivo, con la escala nacional de cuatro desempeños. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'pedagogica', 'tema': 'Planeación', 'titulo': 'Planear la clase con diseño inverso', 'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Objetivo, evidencia y secuencia didáctica',
                         'narra': 'Hola. Una buena clase empieza mucho antes de entrar al salón. Veamos un orden de planeación '
                                  'que funciona y que aparece con frecuencia en las preguntas del concurso.'}),
            ('ideas', {'t': 'El orden que funciona', 'icono': 'banco-c-len-cuaderno',
                       'p': ['1. ¿Qué deben aprender? (estándares, DBA y plan de área)',
                             '2. ¿Cómo sabré que lo aprendieron? (la evidencia)',
                             '3. ¿Qué actividades los llevan ahí?'],
                       'narra': 'Primero, qué deben aprender, a partir de los estándares, los DBA y el plan de área. Segundo, '
                                'cómo sabré que lo aprendieron: la evidencia se define antes de las actividades. A esto se le '
                                'llama diseño inverso. Y tercero, qué actividades los llevan hasta esa evidencia.'}),
            ('situacion', {'lugar': 'sala de profesores',
                           'ctx': 'Un docente nuevo muestra su planeación de la semana a la coordinadora.',
                           'd': [('docente-matematicas-piensa', 'Mi objetivo es «ver proporcionalidad». La evaluación la decido después.'),
                                 ('coordinadora-explica', 'Escribámoslo como algo que el estudiante hará, y definamos primero la evidencia.')],
                           'narra': 'Veamos esta conversación entre un docente nuevo y la coordinadora.'}),
            ('ejemplo', {'t': 'Un objetivo bien escrito',
                         'p': ['Mal: «Ver el tema de proporcionalidad».',
                               'Bien: «Resolver problemas de proporcionalidad inversa del entorno, justificando el procedimiento».',
                               'Evidencia: un problema de la tienda escolar resuelto y explicado.'],
                         'res': 'Objetivo, actividades y evaluación deben ser coherentes',
                         'narra': '«Ver el tema» no dice qué hará el estudiante. «Resolver problemas de proporcionalidad '
                                  'inversa del entorno, justificando el procedimiento» sí lo dice, y deja clara la evidencia. '
                                  'Objetivo, actividades y evaluación deben ser coherentes.'}),
            ('pregunta', {'q': 'Un docente planea una unidad de estadística. Según el diseño inverso, ¿qué debe definir justo '
                               'después del objetivo de aprendizaje?',
                          'o': ['Las actividades de la primera clase.', 'Las páginas del libro que usará.',
                                'La evidencia que mostrará que el estudiante aprendió.', 'La fecha del examen final.'],
                          'r': 2,
                          'e': 'En el diseño inverso, después de qué deben aprender se define cómo se sabrá que lo '
                               'aprendieron. Las actividades se diseñan luego, para llegar a esa evidencia.'}),
            ('ideas', {'t': 'La secuencia didáctica', 'icono': 'banco-c-esc-reloj',
                       'p': ['Inicio: motivación y saberes previos.',
                             'Desarrollo: construcción y práctica.',
                             'Cierre: síntesis y evaluación.'],
                       'narra': 'Las actividades se organizan en una secuencia didáctica: un inicio con motivación y saberes '
                                'previos, un desarrollo de construcción y práctica, y un cierre con síntesis y evaluación. Y '
                                'siempre con tiempo para que los estudiantes piensen y hablen.'}),
            ('pregunta', {'q': '¿Cuál de estos objetivos está mejor formulado?',
                          'o': ['Que los estudiantes vean el teorema de Pitágoras.',
                                'Explicar el teorema de Pitágoras en el tablero.',
                                'Terminar la unidad 4 del libro de texto.',
                                'Usar el teorema de Pitágoras para calcular distancias en un plano del colegio y justificar el cálculo.'],
                          'r': 3,
                          'e': 'D dice qué hará el estudiante y cómo se verá. A no es observable, B describe lo que hace el '
                               'docente y C es una meta de cobertura, no de aprendizaje.'}),
            ('pregunta', {'q': 'A mitad de la clase, un grupo ya terminó la práctica y otro no ha comprendido el procedimiento. '
                               '¿Qué muestra una buena planeación?',
                          'o': ['Repetir la explicación a todo el curso desde el inicio.',
                                'Tener previstos un reto para quienes avanzan y un apoyo para quienes lo necesitan.',
                                'Dejar salir antes al grupo que terminó.',
                                'Pasar al siguiente tema para cumplir el cronograma.'],
                          'r': 1, 'situacional': True,
                          'e': 'Una buena planeación prevé ajustes: retos de ampliación para quienes avanzan y apoyos, como '
                               'ejemplos o material concreto, para quienes lo necesitan.'}),
            ('cierre', {'p': ['Objetivo: lo que el estudiante será capaz de hacer.',
                              'Evidencia antes que actividades (diseño inverso).',
                              'Inicio, desarrollo y cierre, con ajustes previstos.'],
                        'narra': 'Para recordar: el objetivo dice qué será capaz de hacer el estudiante; la evidencia se define '
                                 'antes que las actividades; y la secuencia tiene inicio, desarrollo y cierre, con ajustes '
                                 'previstos. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'pedagogica', 'tema': 'Inclusión', 'titulo': 'Educación inclusiva: DUA y PIAR', 'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Diseño universal, PIAR y ajustes razonables (Decreto 1421 de 2017)',
                         'narra': 'Hola. La educación inclusiva parte de una idea sencilla: es la escuela la que se ajusta a los '
                                  'estudiantes, y no al revés. Veamos cómo se concreta en el aula.'}),
            ('ideas', {'t': 'La escuela se ajusta al estudiante', 'icono': 'banco-c-esc-pupitre',
                       'p': ['Todos aprenden en el aula regular, con los demás.',
                             'DUA: planear desde el inicio para la diversidad.',
                             'Ajustes razonables: cambian los apoyos, no la meta.'],
                       'narra': 'Todos los estudiantes aprenden en el aula regular, junto a sus compañeros. El diseño universal '
                                'para el aprendizaje, o DUA, planea desde el inicio pensando en la diversidad. Y los ajustes '
                                'razonables cambian los apoyos, no la meta de aprendizaje.'}),
            ('situacion', {'lugar': 'aula de grado cuarto',
                           'ctx': 'Un estudiante en silla de ruedas no puede subir al laboratorio, que queda en el segundo piso.',
                           'd': [('estudiante-silla-preocupa', 'Otra vez me quedo en el salón mientras todos van al laboratorio.'),
                                 ('docente-rural-explica', 'Eso no es justo. Hoy la práctica la hacemos aquí abajo, todos juntos.')],
                           'narra': 'Veamos esta situación en un aula de cuarto grado.'}),
            ('ideas', {'t': 'DUA: tres formas', 'icono': 'banco-c-tec-bombillo',
                       'p': ['Varias formas de presentar la información.',
                             'Varias formas de expresar lo aprendido.',
                             'Varias formas de motivar y comprometer.'],
                       'narra': 'El DUA propone varias formas de presentar la información: visual, oral o manipulativa. Varias '
                                'formas de expresar lo aprendido: escrito, oral, gráfico o con un modelo. Y varias formas de '
                                'motivar y comprometer a los estudiantes.'}),
            ('pregunta', {'q': 'Según el Decreto 1421 de 2017, ¿quiénes lideran el diseño del PIAR?',
                          'o': ['El médico tratante y la secretaría de educación.', 'Solo el orientador escolar.',
                                'Los docentes de aula con el docente de apoyo, la familia y el estudiante.',
                                'El rector, por resolución.'],
                          'r': 2,
                          'e': 'El decreto dice que el diseño del PIAR lo lideran los docentes de aula con el docente de apoyo, '
                               'la familia y el estudiante. Se elabora en el primer trimestre y se actualiza cada año.'}),
            ('ejemplo', {'t': 'Ajuste razonable, no rebaja',
                         'p': ['Baja visión: guía con letra ampliada y más tiempo en la prueba.',
                               'Dificultad motora: responder de forma oral o en computador.',
                               'La meta de aprendizaje es la misma para todo el grupo.'],
                         'res': 'Cambian los apoyos; no baja la exigencia',
                         'narra': 'Un ajuste razonable puede ser una guía con letra ampliada y más tiempo, o responder de forma '
                                  'oral o en computador. No es un privilegio ni rebaja lo que el estudiante debe aprender: la meta '
                                  'es la misma; cambian los apoyos.'}),
            ('pregunta', {'q': 'Una familia llega a matricular a su hijo con discapacidad, pero aún no tiene diagnóstico médico. '
                               '¿Qué debe hacer el colegio?',
                          'o': ['Negar la matrícula hasta que traiga el diagnóstico.', 'Remitirlo a un colegio especializado.',
                                'Matricularlo solo en la jornada contraria.',
                                'Hacer la matrícula y registrar en el SIMAT la información que da la familia.'],
                          'r': 3, 'situacional': True,
                          'e': 'El Decreto 1421 indica que, si el estudiante no cuenta con el diagnóstico, se procede con la '
                               'matrícula y con el registro en el SIMAT con base en la información de la familia.'}),
            ('pregunta', {'q': 'Un estudiante con discapacidad motriz no puede escribir a mano con facilidad. ¿Cuál de estas '
                               'acciones es un ajuste razonable?',
                          'o': ['Permitirle responder de forma oral la misma prueba.', 'Eximirlo de la evaluación.',
                                'Sacarlo a un aula aparte durante la clase.', 'Ponerle siempre la nota mínima aprobatoria.'],
                          'r': 0,
                          'e': 'Responder de forma oral cambia el apoyo y mantiene la meta. Eximirlo, separarlo o regalarle la '
                               'nota rebajan la exigencia o lo excluyen.'}),
            ('cierre', {'p': ['DUA: planear para todos desde el inicio.',
                              'PIAR: docentes, docente de apoyo, familia y estudiante.',
                              'Ajustes razonables: cambian los apoyos, no la meta.'],
                        'narra': 'Para recordar: el DUA planea para todos desde el inicio; el PIAR lo construyen los docentes con '
                                 'el docente de apoyo, la familia y el estudiante; y los ajustes razonables cambian los apoyos, no '
                                 'la meta. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'pedagogica', 'tema': 'Trabajo cooperativo', 'titulo': 'Aprendizaje cooperativo', 'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Más que poner a los estudiantes juntos',
                         'narra': 'Hola. Poner a los estudiantes en grupo no basta: muchas veces uno trabaja y los demás miran. '
                                  'Veamos qué hace que un grupo aprenda de verdad.'}),
            ('ideas', {'t': 'Dos condiciones clave', 'icono': 'banco-c-tec-engranajes',
                       'p': ['Interdependencia positiva: la meta exige el aporte de todos.',
                             'Responsabilidad individual: cada uno responde por lo aprendido.',
                             'Además: interacción, habilidades sociales y reflexión del grupo.'],
                       'narra': 'Hay dos condiciones clave. La interdependencia positiva: el grupo solo logra la meta si todos '
                                'aportan. Y la responsabilidad individual: cada estudiante responde por lo aprendido, no solo el '
                                'grupo. Se suman la interacción cara a cara, las habilidades sociales y la reflexión del grupo.'}),
            ('situacion', {'lugar': 'aula de grado octavo',
                           'ctx': 'En un trabajo en grupo, una estudiante hace todo y los demás miran.',
                           'd': [('estudiante-mujer-preocupa', 'Siempre termino haciendo el trabajo sola, y la nota es para todos.'),
                                 ('docente-rural-explica', 'Vamos a cambiarlo: cada uno tendrá una parte necesaria y responderá por ella.')],
                           'narra': 'Una queja que se escucha en muchos salones.'}),
            ('ejemplo', {'t': 'El rompecabezas',
                         'p': ['Cada integrante estudia un tipo de cuadrilátero.',
                               'Se reúne con los expertos de otros grupos y vuelve a enseñarlo.',
                               'La evaluación es individual: todos deben saber los cuatro.'],
                         'res': 'Interdependencia + responsabilidad individual',
                         'narra': 'En el rompecabezas, cada integrante estudia un tipo de cuadrilátero, se reúne con los '
                                  'expertos de otros grupos y vuelve a enseñarlo a su grupo. La evaluación es individual: todos '
                                  'deben saber los cuatro. Hay interdependencia y responsabilidad individual.'}),
            ('pregunta', {'q': 'Una docente asigna un trabajo en grupo y pone la misma nota a todos según el producto final. '
                               '¿Qué elemento del aprendizaje cooperativo falta?',
                          'o': ['La interacción cara a cara.', 'La responsabilidad individual.',
                                'El uso de material concreto.', 'La competencia entre grupos.'],
                          'r': 1,
                          'e': 'Sin evidencia de lo que aprendió cada estudiante, no hay responsabilidad individual: unos pueden '
                               'aprobar sin haber aprendido.'}),
            ('ideas', {'t': 'Roles rotativos', 'icono': 'banco-c-esc-reloj',
                       'p': ['Coordinador, secretario, portavoz y encargado del tiempo.',
                             'Los roles cambian en cada actividad.',
                             'Las habilidades sociales también se enseñan.'],
                       'narra': 'Los roles ayudan: coordinador, secretario, portavoz y encargado del tiempo, y cambian en cada '
                                'actividad. Escuchar, turnarse y resolver desacuerdos también se enseña.'}),
            ('pregunta', {'q': 'En la estrategia de rompecabezas, ¿qué hace cada integrante del grupo?',
                          'o': ['Copia la parte de un compañero.', 'Escoge si participa o no.',
                                'Se vuelve experto en una parte y la enseña a los demás.', 'Hace todo el trabajo por turnos.'],
                          'r': 2,
                          'e': 'Cada integrante se vuelve experto en una parte y la enseña. Así, el grupo necesita a todos.'}),
            ('pregunta', {'q': 'Al terminar un trabajo cooperativo, ¿qué práctica ayuda más a que el grupo mejore la próxima vez?',
                          'o': ['Que el grupo revise qué funcionó y qué debe mejorar.',
                                'Que el docente elija al mejor estudiante del grupo.',
                                'Cambiar de grupo a quien menos aportó, sin hablarlo.',
                                'Evitar los desacuerdos para no perder tiempo.'],
                          'r': 0, 'situacional': True,
                          'e': 'La reflexión del grupo es uno de los elementos del aprendizaje cooperativo: revisar qué '
                               'funcionó y qué mejorar.'}),
            ('cierre', {'p': ['Interdependencia positiva: todos son necesarios.',
                              'Responsabilidad individual: cada uno responde.',
                              'Roles, habilidades sociales y reflexión del grupo.'],
                        'narra': 'Para recordar: interdependencia positiva, responsabilidad individual, y roles, habilidades '
                                 'sociales y reflexión del grupo. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'pedagogica', 'tema': 'Aprendizaje', 'titulo': 'Cómo se aprende', 'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Saberes previos, zona de desarrollo próximo y andamiaje',
                         'narra': 'Hola. Para enseñar bien hay que saber cómo se aprende. Veamos los enfoques que más aparecen '
                                  'en las preguntas y cómo se ven en el aula.'}),
            ('ideas', {'t': 'Enfoques que conviene distinguir', 'ancho': True,
                       'p': ['Conductismo: estímulos, refuerzos y práctica.',
                             'Constructivismo (Piaget): construir a partir de lo que se sabe.',
                             'Aprendizaje significativo (Ausubel): conectar lo nuevo con los saberes previos.',
                             'Sociocultural (Vygotsky): se aprende con otros.'],
                       'narra': 'El conductismo explica el aprendizaje por estímulos, refuerzos y práctica. El constructivismo de '
                                'Piaget dice que el estudiante construye el conocimiento a partir de lo que ya sabe. Ausubel '
                                'habla de aprendizaje significativo: lo nuevo se conecta con los saberes previos. Y Vygotsky '
                                'destaca que se aprende con otros.'}),
            ('situacion', {'lugar': 'aula de grado sexto',
                           'ctx': 'La docente va a empezar el tema de porcentajes.',
                           'd': [('docente-rural-explica', '¿Dónde han visto porcentajes? ¿En la tienda? ¿En el celular?'),
                                 ('estudiante-hombre-explica', '¡En la batería del celular! Y en los descuentos del mercado.')],
                           'narra': 'Veamos cómo empieza esta clase.'}),
            ('ideas', {'t': 'Zona de desarrollo próximo', 'icono': 'banco-c-tec-bombillo',
                       'p': ['Lo que el estudiante hace solo…',
                             '…y lo que logra con ayuda.',
                             'Andamiaje: apoyos que se retiran poco a poco.'],
                       'narra': 'La zona de desarrollo próximo es la distancia entre lo que el estudiante hace solo y lo que logra '
                                'con ayuda. Ahí conviene enseñar, con un andamiaje: apoyos que se retiran poco a poco.'}),
            ('pregunta', {'q': 'Antes de enseñar porcentajes, la docente pregunta dónde los han visto y parte de esos ejemplos. '
                               '¿Qué está haciendo?',
                          'o': ['Aplicando refuerzo positivo.', 'Activando saberes previos para un aprendizaje significativo.',
                                'Evaluando de forma sumativa.', 'Evitando que los estudiantes se equivoquen.'],
                          'r': 1,
                          'e': 'Al partir de lo que los estudiantes ya conocen, conecta lo nuevo con sus saberes previos: es el '
                               'aprendizaje significativo de Ausubel.'}),
            ('ejemplo', {'t': 'Andamiaje en acción',
                         'p': ['Primero: la docente resuelve un problema pensando en voz alta.',
                               'Luego: lo resuelven juntos, con preguntas guía.',
                               'Al final: el estudiante lo resuelve solo y explica cómo.'],
                         'res': 'El apoyo se retira a medida que el estudiante avanza',
                         'narra': 'Así se ve el andamiaje: la docente modela pensando en voz alta, luego resuelven juntos con '
                                  'preguntas guía y, al final, el estudiante lo hace solo y explica cómo. El apoyo se retira a '
                                  'medida que avanza.'}),
            ('pregunta', {'q': 'Según Vygotsky, ¿dónde conviene situar la enseñanza?',
                          'o': ['En lo que el estudiante ya domina solo.', 'En tareas imposibles, para retarlo.',
                                'En la zona de desarrollo próximo: lo que logra con ayuda.',
                                'En la memorización de definiciones.'],
                          'r': 2,
                          'e': 'La enseñanza rinde más en la zona de desarrollo próximo: retos que el estudiante aún no logra '
                               'solo, pero sí con apoyo.'}),
            ('pregunta', {'q': 'Un estudiante resuelve ecuaciones siguiendo pasos, pero no sabe explicar por qué funcionan. ¿Qué '
                               'actividad favorece mejor la comprensión?',
                          'o': ['Darle veinte ecuaciones más del mismo tipo.', 'Premiarlo por la rapidez.',
                                'Pedirle que copie los pasos en el cuaderno.',
                                'Pedirle que explique su procedimiento con una balanza o un modelo.'],
                          'r': 3, 'situacional': True,
                          'e': 'Explicar con un modelo lo obliga a darle sentido a cada paso. Repetir más ejercicios iguales '
                               'automatiza, pero no construye comprensión.'}),
            ('cierre', {'p': ['Parta de los saberes previos.',
                              'Enseñe en la zona de desarrollo próximo, con andamiaje.',
                              'Que el estudiante haga, explique y reflexione.'],
                        'narra': 'Para recordar: parta de los saberes previos; enseñe en la zona de desarrollo próximo, con '
                                 'andamiaje; y que el estudiante haga, explique y reflexione. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'pedagogica', 'tema': 'Motivación', 'titulo': 'Motivar para aprender', 'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Intrínseca y extrínseca, sentido, reto y autonomía',
                         'narra': 'Hola. Un estudiante motivado aprende más y se rinde menos. Veamos qué dice la pedagogía '
                                  'sobre cómo motivar, y qué respuestas suelen ser trampa en la prueba.'}),
            ('ideas', {'t': 'Dos tipos de motivación', 'icono': 'banco-c-tec-bombillo',
                       'p': ['Intrínseca: la tarea interesa o reta. Es la más duradera.',
                             'Extrínseca: un premio o un castigo. Sirve a ratos.',
                             'En exceso, los premios pueden apagar la intrínseca.'],
                       'narra': 'La motivación intrínseca nace de la tarea misma, porque interesa o reta, y es la más '
                                'duradera. La extrínseca depende de premios o castigos: sirve en momentos puntuales, pero '
                                'en exceso puede apagar la intrínseca.'}),
            ('situacion', {'lugar': 'salón de clase',
                           'ctx': 'La docente entrega una guía con 20 ejercicios de porcentajes.',
                           'd': [('estudiante-hombre-preocupa', '¿Y esto para qué me sirve, profe?'),
                                 ('docente-rural-explica', 'Buena pregunta. Calculemos cuánto ahorraría el colegio con bombillos LED.')],
                           'narra': 'Veamos cómo la misma matemática puede tener sentido.'}),
            ('ideas', {'t': 'Qué favorece la motivación', 'ancho': True,
                       'p': ['Sentido: saber para qué sirve lo que se aprende.',
                             'Reto adecuado: ni tan fácil que aburra ni tan difícil que frustre.',
                             'Autonomía: opciones sobre cómo trabajar o presentar.',
                             'Sentirse capaz: reconocer el esfuerzo, la estrategia y el progreso.',
                             'Expectativas altas para todos los estudiantes.'],
                       'narra': 'Cinco claves: que la tarea tenga sentido; que el reto sea adecuado; que haya autonomía para '
                                'elegir cómo trabajar; que el estudiante se sienta capaz, porque se reconoce su esfuerzo; y '
                                'expectativas altas para todos.'}),
            ('pregunta', {'q': 'Un docente quiere que sus estudiantes se interesen por la estadística. ¿Qué estrategia favorece '
                               'más la motivación intrínseca?',
                          'o': ['Dar puntos extra a quien termine primero.',
                                'Hacer una encuesta real en el colegio y analizar sus resultados.',
                                'Advertir que el tema saldrá en el examen final.',
                                'Premiar con dulces las respuestas correctas.'],
                          'r': 1,
                          'e': 'Un problema real da sentido y reto a la tarea. Las otras opciones dependen de premios o '
                               'amenazas: motivan desde afuera, no por la tarea misma.'}),
            ('ejemplo', {'t': 'Elogiar el esfuerzo, no la etiqueta',
                         'p': ['«Eres muy inteligente» → evita retos para no fallar.',
                               '«Probaste otra estrategia y funcionó» → sigue intentando.',
                               'La habilidad se desarrolla con práctica.'],
                         'res': 'Mentalidad de crecimiento',
                         'narra': 'Decir «eres muy inteligente» puede hacer que el estudiante evite retos para no fallar. '
                                  'Reconocer la estrategia y el esfuerzo le muestra que la habilidad se desarrolla con '
                                  'práctica. Es la mentalidad de crecimiento.'}),
            ('pregunta', {'q': 'Una estudiante dice «yo soy mala para matemáticas» y ni siquiera intenta los problemas. ¿Qué '
                               'haría usted?',
                          'o': ['Decirle que no todos nacen para las matemáticas.',
                                'Bajarle la exigencia para que no se frustre.',
                                'Ponerla a trabajar sola hasta que mejore.',
                                'Darle retos alcanzables y reconocer su estrategia y su progreso.'],
                          'r': 3, 'situacional': True,
                          'e': 'Los retos alcanzables y el reconocimiento de la estrategia le muestran que puede mejorar con '
                               'práctica. Bajar la exigencia o confirmar la etiqueta refuerza la creencia.'}),
            ('pregunta', {'q': '¿Qué riesgo tiene usar la nota como la única forma de motivar?',
                          'o': ['Que los estudiantes trabajen solo por la nota y dejen de esforzarse cuando no cuenta.',
                                'Que las notas suban demasiado.',
                                'Ninguno: la nota es la mejor motivación.',
                                'Que las familias no entiendan el boletín.'],
                          'r': 0,
                          'e': 'Si todo depende de la nota, la motivación es extrínseca: cuando la actividad no se califica, '
                               'el interés desaparece.'}),
            ('cierre', {'p': ['La motivación intrínseca es la más duradera.',
                              'Sentido, reto adecuado y autonomía.',
                              'Elogie el esfuerzo y la estrategia.'],
                        'narra': 'Para recordar: la motivación intrínseca es la más duradera; dele a la tarea sentido, un reto '
                                 'adecuado y autonomía; y elogie el esfuerzo y la estrategia. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'pedagogica', 'tema': 'Familias', 'titulo': 'Trabajar con las familias', 'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'Corresponsabilidad, comunicación y acuerdos',
                         'narra': 'Hola. La familia es corresponsable de la educación de sus hijos. Veamos cómo comunicarnos '
                                  'con ella para que esa alianza funcione.'}),
            ('ideas', {'t': 'Una alianza', 'icono': 'banco-c-soc-familia',
                       'p': ['El colegio necesita a la familia.',
                             'La familia necesita información clara y a tiempo.',
                             'Juntos acuerdan qué hace cada uno.'],
                       'narra': 'El colegio necesita a la familia, y la familia necesita información clara y a tiempo. La '
                                'clave es acordar qué hará cada uno y revisar si funciona.'}),
            ('ideas', {'t': 'Comunicación que funciona', 'ancho': True,
                       'p': ['Oportuna: no esperar al informe del periodo.',
                             'Con evidencias: trabajos, registros y fechas.',
                             'Escuchando: la familia ve causas que el docente no ve.',
                             'Empezando por las fortalezas del estudiante.',
                             'Con acuerdos y una fecha para revisarlos.'],
                       'narra': 'La comunicación funciona cuando es oportuna, cuando muestra evidencias concretas, cuando '
                                'escucha, porque la familia conoce causas que el docente no ve, cuando empieza por las '
                                'fortalezas y cuando termina en acuerdos con una fecha para revisarlos.'}),
            ('situacion', {'lugar': 'reunión de padres',
                           'ctx': 'La docente citó a la madre apenas notó que el estudiante bajó su rendimiento.',
                           'd': [('madre-preocupa', 'Me preocupa. En casa lo noto cansado y distraído.'),
                                 ('docente-matematicas-explica', 'Gracias por contarme. Veamos sus trabajos y acordemos cómo apoyarlo.')],
                           'narra': 'Veamos una citación a tiempo.'}),
            ('pregunta', {'q': 'Un estudiante bajó mucho su rendimiento a mitad del periodo. ¿Qué es lo más adecuado?',
                          'o': ['Esperar al informe del periodo para que la familia lo vea.',
                                'Enviar una nota diciendo que el estudiante no estudia.',
                                'Citar a la familia, mostrar evidencias, escuchar y acordar compromisos con seguimiento.',
                                'Pedir a la familia que le enseñe en casa lo que no aprendió en clase.'],
                          'r': 2, 'situacional': True,
                          'e': 'La comunicación oportuna, con evidencias, escucha y acuerdos con seguimiento permite actuar '
                               'a tiempo. Esperar al boletín llega tarde.'}),
            ('ejemplo', {'t': 'Si la familia llega molesta',
                         'p': ['1. Escuchar sin interrumpir.',
                               '2. Reconocer su preocupación.',
                               '3. Volver a los hechos y acordar pasos.'],
                         'res': 'Calma, hechos y acuerdos',
                         'narra': 'Si la familia llega molesta: primero, escuche sin interrumpir. Segundo, reconozca su '
                                  'preocupación. Tercero, vuelva a los hechos y acuerden los pasos.'}),
            ('pregunta', {'q': 'Un padre llega molesto y alzando la voz por una nota baja de su hija. ¿Cuál es la primera '
                               'acción más adecuada?',
                          'o': ['Responderle con el mismo tono para poner límites.',
                                'Escucharlo sin interrumpir y reconocer su preocupación.',
                                'Pedirle que se retire y vuelva otro día.',
                                'Cambiar la nota para evitar el conflicto.'],
                          'r': 1,
                          'e': 'Escuchar y reconocer la preocupación baja la tensión; después se revisan los hechos y se '
                               'acuerdan pasos. Cambiar la nota sin razón académica no es una opción.'}),
            ('ideas', {'t': 'Cuando hay vulneración de derechos', 'icono': 'banco-c-soc-balanza',
                       'p': ['El maltrato o el abandono no se resuelven solo con la familia.',
                             'El colegio activa la ruta y reporta a la autoridad.',
                             'Primero se protege al estudiante.'],
                       'narra': 'Ojo: si hay indicios de maltrato o abandono, no es algo que se resuelva solo hablando con la '
                                'familia. El colegio activa la ruta y reporta a las autoridades competentes. Primero se '
                                'protege al estudiante.'}),
            ('pregunta', {'q': 'Un estudiante le cuenta a su docente que en su casa lo golpean con frecuencia. ¿Qué debe hacer '
                               'el docente?',
                          'o': ['Citar a los padres para que se comprometan a no hacerlo más.',
                                'Guardar el secreto porque el estudiante se lo pidió.',
                                'Esperar a ver si se repite.',
                                'Informar al colegio para activar la ruta y reportar a las autoridades competentes.'],
                          'r': 3,
                          'e': 'Es un indicio de vulneración de derechos: el colegio activa la ruta y reporta. Citar solo a '
                               'los padres puede poner al estudiante en mayor riesgo.'}),
            ('cierre', {'p': ['Comunicación oportuna y con evidencias.',
                              'Escuchar, empezar por las fortalezas y acordar.',
                              'Si hay vulneración de derechos: ruta y reporte.'],
                        'narra': 'Para recordar: comuníquese a tiempo y con evidencias; escuche, empiece por las fortalezas y '
                                 'termine en acuerdos; y si hay vulneración de derechos, active la ruta y reporte. Ahora, haga '
                                 'el reto del tema.'}),
        ],
    },
]
