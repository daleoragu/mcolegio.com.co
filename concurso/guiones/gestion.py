"""Videos de pizarra: gestión escolar (directivos docentes). Situaciones y preguntas propias."""

VIDEOS = [
    {
        'seccion': 'gestion', 'tema': 'Gobierno escolar', 'titulo': 'El gobierno escolar', 'guia': 'rector',
        'escenas': [
            ('portada', {'sub': 'Quién decide qué: rector, consejo directivo, consejo académico y personero',
                         'narra': 'Bienvenido. La Ley 115 de 1994 ordena que cada colegio tenga un gobierno escolar, '
                                  'reglamentado en el Decreto 1860, hoy compilado en el Decreto 1075 de 2015. Veamos sus órganos '
                                  'y la trampa de siempre: confundir sus funciones.'}),
            ('ideas', {'t': 'Los tres órganos', 'icono': 'banco-c-esc-colegio',
                       'p': ['Rector: representante legal y ejecutor de las decisiones.',
                             'Consejo directivo: participación y orientación académica y administrativa.',
                             'Consejo académico: orientación pedagógica.'],
                       'narra': 'El gobierno escolar tiene tres órganos. El rector, representante legal del establecimiento y '
                                'ejecutor de las decisiones. El consejo directivo, instancia de participación de la comunidad y '
                                'de orientación académica y administrativa. Y el consejo académico, instancia de orientación '
                                'pedagógica.'}),
            ('situacion', {'lugar': 'rectoría',
                           'ctx': 'Se terminó de ajustar el manual de convivencia con aportes de toda la comunidad.',
                           'd': [('coordinadora-piensa', 'Rector, ya está listo el manual. ¿Lo aprueba usted con una resolución?'),
                                 ('rector-explica', 'No me corresponde solo a mí: hay que llevarlo a la instancia que lo adopta.')],
                           'narra': 'Veamos una conversación en la rectoría.'}),
            ('pregunta', {'q': '¿Qué instancia del gobierno escolar adopta el manual de convivencia?',
                          'o': ['El consejo académico.', 'El rector, por resolución.', 'El consejo directivo.',
                                'La asociación de padres de familia.'],
                          'r': 2,
                          'e': 'Adoptar el manual de convivencia y aprobar el SIEE son funciones del consejo directivo. El '
                               'rector lo ejecuta y lo divulga, pero no lo adopta solo.'}),
            ('ideas', {'t': '¿Quiénes los integran?', 'ancho': True, 'tam': 40,
                       'p': ['Consejo directivo: rector, 2 docentes, 2 padres, 1 estudiante del último grado, 1 exalumno y 1 del sector productivo.',
                             'Consejo académico: rector, directivos docentes y un docente por cada área.',
                             'Personero: estudiante del último grado, elegido por los estudiantes.'],
                       'narra': 'El consejo directivo lo integran el rector, dos representantes de los docentes, dos de los '
                                'padres, un estudiante del último grado, un exalumno y un representante del sector productivo. '
                                'El consejo académico lo integran el rector, los directivos docentes y un docente por cada área '
                                'del plan de estudios. Y el personero es un estudiante del último grado elegido por los '
                                'estudiantes.'}),
            ('pregunta', {'q': '¿Quiénes integran el consejo académico?',
                          'o': ['El rector, los directivos docentes y un docente por cada área del plan de estudios.',
                                'El rector, dos docentes, dos padres de familia y un estudiante.',
                                'Todos los docentes del colegio.',
                                'El personero y el consejo de estudiantes.'],
                          'r': 0,
                          'e': 'El consejo académico es la instancia pedagógica: rector, directivos docentes y un docente por '
                               'área. La opción con padres y estudiante describe parte del consejo directivo.'}),
            ('pregunta', {'q': '¿Cómo se escoge el personero de los estudiantes?',
                          'o': ['Lo designa el rector entre los mejores promedios.',
                                'Lo eligen los estudiantes entre los del último grado que ofrece el colegio.',
                                'Lo nombra el consejo directivo.',
                                'Lo eligen los docentes en el consejo académico.'],
                          'r': 1,
                          'e': 'El personero es un estudiante del último grado, elegido por los estudiantes. Una trampa '
                               'frecuente es pensar que lo nombra el rector.'}),
            ('cierre', {'p': ['Consejo directivo: decide y adopta (manual, SIEE).',
                              'Consejo académico: orienta lo pedagógico (plan de estudios).',
                              'Personero: elegido por los estudiantes, del último grado.'],
                        'narra': 'Para recordar: el consejo directivo decide y adopta, por ejemplo el manual y el SIEE; el '
                                 'consejo académico orienta lo pedagógico, como el plan de estudios; y al personero lo eligen '
                                 'los estudiantes. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'gestion', 'tema': 'Mejoramiento institucional', 'titulo': 'Las cuatro áreas de gestión', 'guia': 'rector',
        'escenas': [
            ('portada', {'sub': 'La Guía 34 y la ruta del mejoramiento institucional',
                         'narra': 'Hola. Para dirigir un colegio hay que verlo completo. La Guía 34 del Ministerio de Educación '
                                  'lo organiza en cuatro áreas de gestión y propone una ruta para mejorar.'}),
            ('ideas', {'t': 'Cuatro áreas de gestión', 'icono': 'banco-c-esc-colegio',
                       'p': ['Directiva: PEI, gobierno escolar y clima escolar.',
                             'Académica: plan de estudios, prácticas de aula y seguimiento.',
                             'Administrativa y financiera: matrícula, recursos y talento humano.',
                             'De la comunidad: inclusión, participación y prevención de riesgos.'],
                       'narra': 'La gestión directiva cubre el direccionamiento estratégico, el PEI, el gobierno escolar y el '
                                'clima escolar. La académica, el plan de estudios, las prácticas de aula y el seguimiento '
                                'académico. La administrativa y financiera, la matrícula, los recursos, el talento humano y el '
                                'presupuesto. Y la de la comunidad, la inclusión, la participación, la convivencia y la '
                                'prevención de riesgos.'}),
            ('situacion', {'lugar': 'rectoría',
                           'ctx': 'La autoevaluación muestra que nadie hace seguimiento a los estudiantes que reprueban.',
                           'd': [('coordinadora-preocupa', 'Hagamos ya un taller de refuerzo para todos y listo.'),
                                 ('rector-explica', 'Miremos las evidencias y llevémoslo al plan de mejoramiento, con metas y responsables.')],
                           'narra': 'Veamos esta conversación en la rectoría.'}),
            ('ideas', {'t': 'La ruta del mejoramiento', 'icono': 'banco-c-tec-engranajes',
                       'p': ['1. Autoevaluación institucional con evidencias.',
                             '2. Plan de mejoramiento: metas, acciones, responsables, recursos y plazos.',
                             '3. Seguimiento y evaluación periódicos para ajustar.'],
                       'narra': 'La ruta tiene tres pasos. Primero, la autoevaluación institucional, valorando cada proceso con '
                                'evidencias. Segundo, el plan de mejoramiento, con metas, acciones, responsables, recursos y '
                                'plazos para lo priorizado. Y tercero, el seguimiento periódico para ver si las acciones '
                                'funcionan y ajustar.'}),
            ('pregunta', {'q': 'La revisión del plan de estudios y el seguimiento académico de los estudiantes, ¿a qué área de '
                               'gestión pertenecen?',
                          'o': ['Directiva', 'Académica', 'Administrativa y financiera', 'De la comunidad'],
                          'r': 1,
                          'e': 'El diseño pedagógico (plan de estudios y evaluación) y el seguimiento académico son procesos '
                               'de la gestión académica en la Guía 34.'}),
            ('ejemplo', {'t': 'Una acción del plan, completa',
                         'p': ['Meta: que todo estudiante que reprueba un periodo tenga plan de apoyo.',
                               'Acción: comisión de evaluación por periodo. Responsable: coordinación.',
                               'Seguimiento: revisar los resultados en el periodo siguiente.'],
                         'res': 'Meta + acción + responsable + plazo + seguimiento',
                         'narra': 'Así se ve una acción completa del plan de mejoramiento: una meta clara, una acción, un '
                                  'responsable, un plazo y un seguimiento para saber si funcionó.'}),
            ('pregunta', {'q': 'Un colegio quiere mejorar sus resultados, pero cada docente propone una acción distinta. Según '
                               'la ruta de mejoramiento, ¿cuál es el primer paso?',
                          'o': ['Comprar material nuevo para todas las áreas.', 'Copiar el plan de mejoramiento de otro colegio.',
                                'Hacer la autoevaluación institucional con evidencias y priorizar.',
                                'Aplicar más simulacros a los estudiantes.'],
                          'r': 2, 'situacional': True,
                          'e': 'El punto de partida es el diagnóstico: la autoevaluación con evidencias permite priorizar y '
                               'luego formular el plan de mejoramiento.'}),
            ('pregunta', {'q': 'Las acciones de inclusión, la proyección a la comunidad y la prevención de riesgos corresponden '
                               'a la gestión…',
                          'o': ['de la comunidad.', 'académica.', 'directiva.', 'administrativa y financiera.'],
                          'r': 0,
                          'e': 'En la Guía 34, la gestión de la comunidad agrupa inclusión, proyección a la comunidad, '
                               'participación y convivencia, y prevención de riesgos.'}),
            ('cierre', {'p': ['Directiva, académica, administrativa y financiera, y de la comunidad.',
                              'Autoevaluación → plan de mejoramiento → seguimiento.',
                              'El primer paso es el diagnóstico con evidencias.'],
                        'narra': 'Para recordar: son cuatro áreas de gestión; la ruta va de la autoevaluación al plan de '
                                 'mejoramiento y al seguimiento; y el primer paso es el diagnóstico con evidencias. Ahora, haga '
                                 'el reto del tema.'}),
        ],
    },
    {
        'seccion': 'gestion', 'tema': 'Gestión académica', 'titulo': 'Gestión académica: el corazón del colegio', 'guia': 'coordinador',
        'escenas': [
            ('portada', {'sub': 'Currículo, seguimiento y acompañamiento a los docentes',
                         'narra': 'Hola. La gestión académica busca algo muy concreto: que los estudiantes aprendan lo que '
                                  'necesitan. Veamos sus procesos y cómo actuar cuando los resultados preocupan.'}),
            ('ideas', {'t': 'Cuatro procesos', 'icono': 'banco-c-len-cuaderno',
                       'p': ['Diseño pedagógico: plan de estudios, metodología y SIEE.',
                             'Prácticas pedagógicas: lo que pasa en las clases.',
                             'Gestión de aula: relación pedagógica, planeación y evaluación.',
                             'Seguimiento académico: resultados, asistencia y apoyos.'],
                       'narra': 'El diseño pedagógico define el plan de estudios, el enfoque metodológico y los criterios de '
                                'evaluación. Las prácticas pedagógicas son lo que realmente pasa en las clases. La gestión de aula '
                                'cubre la relación pedagógica, la planeación y la evaluación. Y el seguimiento académico revisa '
                                'resultados, asistencia y apoyos a quienes tienen dificultades.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'En grado séptimo, la reprobación de matemáticas se duplicó este periodo.',
                           'd': [('docente-matematicas-preocupa', 'Pongamos más tareas para la casa y que estudien más.'),
                                 ('coordinador-explica', 'Antes, revisemos juntos los resultados y las evaluaciones para ver las causas.')],
                           'narra': 'Veamos esta conversación en coordinación.'}),
            ('ejemplo', {'t': 'Un plan con causas, no con castigos',
                         'p': ['1. Reunir al área y analizar resultados y evaluaciones.',
                               '2. Observar clases con acuerdo previo y retroalimentar.',
                               '3. Definir estrategias de apoyo y seguimiento mensual.'],
                         'res': 'Primero las causas; después las acciones',
                         'narra': 'Un buen plan empieza por reunir al área y analizar resultados y evaluaciones. Sigue con '
                                  'observación de clases acordada y retroalimentación. Y termina con estrategias de apoyo y un '
                                  'seguimiento mensual. Primero las causas; después las acciones.'}),
            ('pregunta', {'q': 'Un coordinador quiere observar clases para mejorar las prácticas del área. ¿Cuál es la forma '
                               'más adecuada?',
                          'o': ['Entrar sin aviso para sorprender a los docentes.',
                                'Acordar la observación, con propósito formativo y retroalimentación respetuosa.',
                                'Pedir a los estudiantes que califiquen en público a sus docentes.',
                                'Usar la observación para iniciar procesos disciplinarios.'],
                          'r': 1, 'situacional': True,
                          'e': 'La observación de clase acompaña y forma: se acuerda con el docente, tiene un propósito claro y '
                               'termina en una retroalimentación respetuosa. No es un mecanismo de castigo.'}),
            ('ideas', {'t': 'Acompañar a los docentes', 'icono': 'banco-c-len-globo-dialogo',
                       'p': ['Observación de clase acordada y formativa.',
                             'Comunidades de aprendizaje para analizar resultados.',
                             'Formación situada, a partir de necesidades reales.'],
                       'narra': 'Para acompañar a los docentes: observación de clase acordada y formativa; comunidades de '
                                'aprendizaje donde se analizan resultados y se comparten estrategias; y formación situada, que '
                                'parte de las necesidades reales del colegio.'}),
            ('pregunta', {'q': 'Revisar la coherencia del plan de estudios con el PEI, los estándares y los DBA es parte del '
                               'proceso de…',
                          'o': ['diseño pedagógico.', 'gestión administrativa.', 'gestión de la comunidad.', 'gestión financiera.'],
                          'r': 0,
                          'e': 'El diseño pedagógico, dentro de la gestión académica, define un plan de estudios coherente con '
                               'el PEI, los estándares y los DBA.'}),
            ('pregunta', {'q': 'Tras el primer periodo, un grupo tiene muchos estudiantes con bajo desempeño. ¿Cuál es la mejor '
                               'decisión desde la gestión académica?',
                          'o': ['Bajar la exigencia de las evaluaciones para que aprueben.',
                                'Esperar al final del año para ver si mejoran.',
                                'Cambiar de grupo a los estudiantes con bajo desempeño.',
                                'Analizar las causas con los docentes y definir planes de apoyo con seguimiento.'],
                          'r': 3, 'situacional': True,
                          'e': 'El seguimiento académico analiza causas y define apoyos a tiempo. Bajar la exigencia o esperar '
                               'no atiende el problema.'}),
            ('cierre', {'p': ['Diseño pedagógico, prácticas, aula y seguimiento.',
                              'Analice las causas antes de decidir acciones.',
                              'Acompañe con observación acordada y comunidades de aprendizaje.'],
                        'narra': 'Para recordar: la gestión académica tiene cuatro procesos; se analizan las causas antes de '
                                 'actuar; y se acompaña a los docentes con observación acordada y comunidades de aprendizaje. '
                                 'Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'gestion', 'tema': 'PEI y currículo', 'titulo': 'El PEI: el proyecto de todos', 'guia': 'rector',
        'escenas': [
            ('portada', {'sub': 'Qué es, quién dirige su preparación y quién lo adopta',
                         'narra': 'Hola. El proyecto educativo institucional orienta todo lo que hace un colegio. Veamos qué es, '
                                  'cómo se construye y quién decide.'}),
            ('ideas', {'t': 'El proyecto del colegio', 'icono': 'banco-c-esc-colegio',
                       'p': ['Ley 115, art. 73: cada colegio debe tener su PEI.',
                             'Incluye principios, estrategia pedagógica, plan de estudios y manual de convivencia.',
                             'Se construye con la participación de la comunidad.'],
                       'narra': 'El artículo 73 de la Ley 115 obliga a cada establecimiento a elaborar y poner en práctica un '
                                'proyecto educativo institucional. Según el Decreto 1860, incluye, entre otros, los principios, '
                                'la estrategia pedagógica, los planes de estudio, el manual de convivencia y el gobierno escolar.'}),
            ('situacion', {'lugar': 'rectoría',
                           'ctx': 'El colegio debe actualizar su PEI y queda poco tiempo.',
                           'd': [('coordinador-piensa', 'Que lo escriban los directivos este fin de semana y lo presentamos.'),
                                 ('rector-explica', 'El PEI es de todos: hagámoslo con estudiantes, familias y docentes.')],
                           'narra': 'Veamos esta conversación en la rectoría.'}),
            ('ideas', {'t': '¿Quién hace qué?', 'ancho': True,
                       'p': ['El rector dirige su preparación con la comunidad (Ley 715, art. 10.1).',
                             'El consejo directivo lo adopta, en consulta con el consejo académico.',
                             'Cualquier estamento puede pedir modificaciones al rector.'],
                       'narra': 'El rector dirige la preparación del PEI con la participación de la comunidad educativa, según '
                                'el artículo 10 de la Ley 715. El consejo directivo lo adopta, en consulta con el consejo '
                                'académico. Y cualquier estamento puede solicitar modificaciones al rector, según el artículo 15 '
                                'del Decreto 1860.'}),
            ('pregunta', {'q': 'Según la Ley 715 de 2001, ¿quién dirige la preparación del PEI?',
                          'o': ['El secretario de educación.', 'El consejo de padres.', 'El personero estudiantil.',
                                'El rector, con la participación de la comunidad educativa.'],
                          'r': 3,
                          'e': 'El art. 10.1 de la Ley 715 asigna al rector dirigir la preparación del PEI con la participación '
                               'de los distintos actores de la comunidad educativa.'}),
            ('ejemplo', {'t': 'El PEI en la vida diaria',
                         'p': ['El plan de estudios hace parte del PEI.',
                             'El manual de convivencia hace parte del PEI.',
                             'Los criterios de evaluación (SIEE) se incorporan al PEI.'],
                         'res': 'El PEI orienta todo lo que hace el colegio',
                         'narra': 'El PEI no es un documento para guardar: el plan de estudios, el manual de convivencia y los '
                                  'criterios de evaluación del SIEE hacen parte de él. Orienta todo lo que hace el colegio.'}),
            ('pregunta', {'q': '¿Qué órgano adopta el PEI?',
                          'o': ['El consejo directivo.', 'El consejo de estudiantes.', 'La asamblea de padres.',
                                'El comité escolar de convivencia.'],
                          'r': 0,
                          'e': 'Según el art. 15 del Decreto 1860, el consejo directivo adopta el PEI, en consulta con el '
                               'consejo académico.'}),
            ('pregunta', {'q': 'Un grupo de familias propone incluir en el PEI un proyecto de huerta escolar. ¿Qué debe hacer '
                               'el colegio?',
                          'o': ['Rechazarla, porque solo los directivos pueden modificar el PEI.',
                                'Recibirla y tramitarla, pues cualquier estamento puede pedir modificaciones.',
                                'Aplicarla de inmediato, sin consultar a nadie.',
                                'Pedir permiso al Ministerio de Educación.'],
                          'r': 1, 'situacional': True,
                          'e': 'Cualquier estamento puede solicitar modificaciones al rector; se discuten con los demás '
                               'estamentos y decide el consejo directivo, previa consulta con el consejo académico.'}),
            ('cierre', {'p': ['El PEI es obligatorio (Ley 115, art. 73).',
                              'El rector dirige su preparación; el consejo directivo lo adopta.',
                              'Se construye y se modifica con participación.'],
                        'narra': 'Para recordar: el PEI es obligatorio; el rector dirige su preparación y el consejo directivo '
                                 'lo adopta; y se construye y se modifica con participación. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'gestion', 'tema': 'Liderazgo pedagógico', 'titulo': 'Liderazgo pedagógico', 'guia': 'rector',
        'escenas': [
            ('portada', {'sub': 'El aprendizaje en el centro de las decisiones',
                         'narra': 'Hola. Un directivo puede pasar el día apagando incendios o liderar el aprendizaje del colegio. '
                                  'Veamos qué caracteriza al liderazgo pedagógico.'}),
            ('ideas', {'t': 'Rasgos del liderazgo pedagógico', 'ancho': True,
                       'p': ['Visión compartida: metas de aprendizaje claras y conocidas.',
                             'Liderazgo distribuido: forma líderes entre los docentes.',
                             'Acompaña la enseñanza: está en las aulas y retroalimenta.',
                             'Decide con evidencia y cuida un clima de confianza.'],
                       'narra': 'El liderazgo pedagógico construye una visión compartida con metas de aprendizaje claras; '
                                'distribuye el liderazgo y forma líderes entre los docentes; acompaña la enseñanza en las aulas; '
                                'decide con evidencia; y cuida un clima de confianza donde el error es oportunidad de mejora.'}),
            ('situacion', {'lugar': 'sala de profesores',
                           'ctx': 'Varios docentes proponen cambiar la forma de evaluar en el colegio.',
                           'd': [('coordinadora-piensa', '¿Lo aprobamos ya para todo el colegio o lo dejamos como está?'),
                                 ('rector-explica', 'Ni lo uno ni lo otro: lo analizamos juntos, lo probamos en un área y revisamos.')],
                           'narra': 'Veamos esta conversación en la sala de profesores.'}),
            ('ideas', {'t': 'Tres estilos', 'icono': 'banco-c-emo-pensando',
                       'p': ['Autoritario: decide solo e impone.',
                             'Dejar hacer: no orienta ni acompaña.',
                             'Transformacional: inspira, desarrolla a las personas y promueve el cambio.'],
                       'narra': 'Conviene distinguir tres estilos. El autoritario decide solo e impone: logra cumplimiento, no '
                                'compromiso. El de dejar hacer no orienta ni acompaña. Y el transformacional inspira, desarrolla '
                                'a las personas y promueve el cambio: es el que mejor se asocia con el liderazgo pedagógico.'}),
            ('pregunta', {'q': '¿Qué estilo de liderazgo se asocia mejor con el liderazgo pedagógico?',
                          'o': ['Autoritario.', 'De dejar hacer.', 'Transformacional.', 'Burocrático.'],
                          'r': 2,
                          'e': 'El liderazgo transformacional inspira, desarrolla a las personas y promueve el cambio, rasgos '
                               'propios del liderazgo pedagógico.'}),
            ('ejemplo', {'t': 'Un cambio con evidencia',
                         'p': ['1. Abrir un espacio para que los docentes analicen la propuesta.',
                               '2. Probarla primero en un área.',
                               '3. Revisar resultados antes de extenderla.'],
                         'res': 'Participativo y basado en evidencia',
                         'narra': 'Ante la propuesta de cambiar la evaluación, el directivo abre un espacio de análisis, la prueba '
                                  'en un área y revisa los resultados antes de extenderla. Es un liderazgo participativo y basado '
                                  'en evidencia.'}),
            ('pregunta', {'q': 'Los resultados de lectura bajaron en primaria. ¿Qué haría un directivo con liderazgo pedagógico?',
                          'o': ['Analizar con los docentes los datos y las prácticas, y acordar un plan con seguimiento.',
                                'Señalar a los docentes en la reunión general.',
                                'Esperar los resultados del próximo año.',
                                'Cambiar a todos los docentes de grado sin consultarlos.'],
                          'r': 0, 'situacional': True,
                          'e': 'El liderazgo pedagógico decide con evidencia y con los docentes, y hace seguimiento. Culpar o '
                               'esperar no mejora el aprendizaje.'}),
            ('pregunta', {'q': '¿Qué es el liderazgo distribuido?',
                          'o': ['Que el rector delegue todo y no participe.', 'Repartir los recursos en partes iguales.',
                                'Rotar el cargo de rector cada año.',
                                'Formar líderes entre los docentes y compartir responsabilidades.'],
                          'r': 3,
                          'e': 'Distribuir el liderazgo es formar líderes entre los docentes, como jefes de área o responsables '
                               'de proyectos, sin que el directivo deje de orientar.'}),
            ('cierre', {'p': ['El aprendizaje en el centro de las decisiones.',
                              'Liderazgo distribuido y acompañamiento en el aula.',
                              'Decisiones con evidencia y clima de confianza.'],
                        'narra': 'Para recordar: el aprendizaje en el centro; liderazgo distribuido y acompañamiento en el aula; '
                                 'y decisiones con evidencia en un clima de confianza. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'gestion', 'tema': 'Permanencia', 'titulo': 'Permanencia escolar', 'guia': 'coordinadora',
        'escenas': [
            ('portada', {'sub': 'Alertas tempranas y estrategias contra la deserción',
                         'narra': 'Hola. Que los estudiantes sigan estudiando es una tarea de todo el colegio. Veamos por qué '
                                  'se van, cómo detectarlo a tiempo y qué hacer.'}),
            ('ideas', {'t': 'Por qué se van', 'ancho': True,
                       'p': ['Del estudiante: bajo rendimiento, extraedad, desmotivación, trabajo infantil.',
                             'De la familia: cambios de domicilio o dificultades económicas.',
                             'Del colegio: clima escolar negativo, acoso, clases poco pertinentes.',
                             'Del contexto: distancia, transporte, violencia.'],
                       'narra': 'Las causas de la deserción pueden ser del estudiante, de la familia, del colegio o del '
                                'contexto. Las del colegio, como el clima escolar o el acoso, son las que la institución '
                                'puede cambiar más directamente.'}),
            ('ideas', {'t': 'Alertas tempranas', 'icono': 'banco-c-esc-reloj',
                       'p': ['Ausencias repetidas.',
                             'Bajas notas en varias áreas.',
                             'Cambios bruscos de conducta o repitencia.'],
                       'narra': 'Las alertas tempranas son señales de riesgo: ausencias repetidas, bajas notas en varias '
                                'áreas, cambios bruscos de conducta o repitencia. Detectarlas a tiempo permite actuar.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'Un estudiante de grado octavo faltó tres días seguidos.',
                           'd': [('docente-rural-preocupa', '¿Lo reporto cuando complete las fallas del periodo?'),
                                 ('coordinadora-explica', 'No esperemos: llamemos hoy a la familia y averigüemos qué pasa.')],
                           'narra': 'Veamos una alerta temprana en la coordinación.'}),
            ('pregunta', {'q': 'Un estudiante de octavo falta tres días seguidos sin excusa. ¿Qué es lo más adecuado?',
                          'o': ['Esperar a que complete el máximo de fallas para reportarlo.',
                                'Contactar de inmediato a la familia, indagar la causa y activar apoyos.',
                                'Retirarlo del SIMAT.',
                                'Anotarlo en el observador y esperar.'],
                          'r': 1, 'situacional': True,
                          'e': 'Las ausencias repetidas son una alerta temprana: actuar de inmediato permite conocer la causa '
                               'y apoyar al estudiante antes de que deserte.'}),
            ('ideas', {'t': 'Estrategias que funcionan', 'ancho': True,
                       'p': ['Seguimiento diario a la asistencia y contacto rápido con la familia.',
                             'Planes de apoyo académico y tutorías.',
                             'Alimentación escolar, transporte y útiles.',
                             'Modelos educativos flexibles para estudiantes en extraedad.',
                             'Un clima escolar acogedor.'],
                       'narra': 'Las estrategias que funcionan atacan la causa: seguimiento a la asistencia, apoyo académico, '
                                'alimentación y transporte, modelos flexibles para la extraedad y un clima escolar que haga '
                                'que el estudiante quiera estar.'}),
            ('pregunta', {'q': 'Un colegio rural tiene muchos estudiantes de 15 años en grados de primaria. ¿Qué estrategia '
                               'atiende mejor esta causa de deserción?',
                          'o': ['Exigirles más tareas para que se pongan al día.',
                                'Pedirles que busquen otro colegio.',
                                'Ofrecer un modelo educativo flexible para estudiantes en extraedad.',
                                'Esperar a que terminen la primaria.'],
                          'r': 2,
                          'e': 'La extraedad es un factor de riesgo de deserción. Los modelos educativos flexibles les '
                               'permiten avanzar a su ritmo y seguir estudiando.'}),
            ('pregunta', {'q': 'Al analizar la deserción, el colegio encuentra que varios estudiantes se fueron por acoso '
                               'escolar. ¿A qué tipo de causa corresponde?',
                          'o': ['Del colegio: el clima escolar.', 'Del contexto.', 'De la familia.', 'Del estudiante.'],
                          'r': 0,
                          'e': 'El acoso depende del clima escolar: es una causa institucional, y el colegio puede actuar '
                               'sobre ella con prevención y con la ruta de atención.'}),
            ('cierre', {'p': ['Las ausencias son la primera alerta: actuar ya.',
                              'Atender la causa: escolar, familiar o del contexto.',
                              'Apoyos, flexibilidad y buen clima escolar.'],
                        'narra': 'Para recordar: ante las ausencias, actúe ya; identifique la causa; y ofrezca apoyos, '
                                 'flexibilidad y un buen clima escolar. Ahora, haga el reto del tema.'}),
        ],
    },
]
