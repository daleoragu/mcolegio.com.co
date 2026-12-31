"""Videos de pizarra: gestión y saberes pedagógicos que faltaban (tanda 9b). Casos y preguntas propias, datos ficticios."""

VIDEOS = [
    {
        'seccion': 'gestion', 'tema': 'Fondos de servicios y gratuidad', 'titulo': 'El Fondo de Servicios Educativos',
        'guia': 'rector',
        'escenas': [
            ('portada', {'sub': 'Presupuesto, consejo directivo, rector y rendición de cuentas',
                         'narra': 'Hola. Para un directivo, manejar bien los recursos es parte del liderazgo. Veamos cómo funciona '
                                  'el Fondo de Servicios Educativos y quién decide qué.'}),
            ('ideas', {'t': 'Qué es el fondo', 'icono': 'banco-c-mat-calculadora',
                       'p': ['Una cuenta contable para manejar los recursos del colegio oficial.',
                             'Lo crea la Ley 715 de 2001 y lo reglamenta el Decreto 1075 de 2015.',
                             'Recibe, entre otros, los giros de gratuidad.'],
                       'narra': 'El Fondo de Servicios Educativos es una cuenta contable que permite al colegio oficial manejar '
                                'sus recursos. Lo crea la Ley 715 de 2001 y su reglamentación está hoy en el Decreto 1075 de 2015. '
                                'Allí llegan, entre otros, los recursos de gratuidad que gira la Nación.'}),
            ('ideas', {'t': 'Quién hace qué', 'icono': 'banco-c-tec-engranajes',
                       'p': ['Consejo directivo: aprueba el presupuesto y el reglamento del fondo.',
                             'Rector: ordena el gasto y responde por su ejecución.',
                             'Comunidad: recibe rendición de cuentas.'],
                       'narra': 'Los papeles están separados. El consejo directivo aprueba el presupuesto y el reglamento de '
                                'compras. El rector es el ordenador del gasto y responde por la ejecución. Y la comunidad tiene '
                                'derecho a que se le rindan cuentas sobre el uso de los recursos.'}),
            ('pregunta', {'q': '¿Quién aprueba el presupuesto del Fondo de Servicios Educativos de un colegio oficial?',
                          'o': ['El rector, como ordenador del gasto.', 'El consejo directivo.',
                                'La asociación de padres de familia.', 'El consejo académico.'],
                          'r': 1,
                          'e': 'El consejo directivo aprueba el presupuesto; el rector lo ejecuta como ordenador del gasto. El '
                               'consejo académico se ocupa de lo pedagógico.'}),
            ('situacion', {'lugar': 'rectoría',
                           'ctx': 'Una docente propone usar el dinero de la cooperativa escolar para pagar una salida.',
                           'd': [('docente-rural-explica', '¿Podemos pagar el bus con lo que sobró de la tienda escolar?'),
                                 ('rector-explica', 'Todo ingreso entra al presupuesto y se gasta según lo aprobado.')],
                           'narra': 'Veamos un caso frecuente.'}),
            ('pregunta', {'q': 'Ingresa al colegio un dinero que no estaba previsto en el presupuesto. ¿Qué debe hacerse?',
                          'o': ['Gastarlo de inmediato en lo más urgente.',
                                'Incorporarlo al presupuesto con aprobación del consejo directivo antes de gastarlo.',
                                'Guardarlo en efectivo en la rectoría para emergencias.',
                                'Entregarlo a la asociación de padres para que lo administre.'],
                          'r': 1,
                          'e': 'Todo ingreso debe incorporarse al presupuesto aprobado antes de comprometerlo. Gastarlo sin ese '
                               'paso o manejarlo en efectivo rompe las reglas del fondo.'}),
            ('cierre', {'p': ['El consejo directivo aprueba.', 'El rector ejecuta y responde.',
                              'Todo ingreso entra al presupuesto.'],
                        'narra': 'Para recordar: el consejo directivo aprueba, el rector ejecuta y responde, y todo ingreso entra '
                                 'al presupuesto antes de gastarse. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'gestion', 'tema': 'Funciones del coordinador', 'titulo': 'Qué hace un coordinador',
        'guia': 'coordinadora',
        'escenas': [
            ('portada', {'sub': 'Apoyo al rector en lo académico y en la convivencia',
                         'narra': 'Bienvenido. Si se presenta como coordinador, el concurso evaluará qué le corresponde hacer y qué '
                                  'no. Veamos sus funciones principales.'}),
            ('ideas', {'t': 'El cargo', 'icono': 'banco-c-esc-colegio',
                       'p': ['Es un directivo docente que auxilia y colabora con el rector.',
                             'Se ocupa de lo académico y curricular, de la convivencia, o de ambos.',
                             'Las funciones concretas las fija el manual de funciones del colegio.'],
                       'narra': 'El coordinador es un directivo docente que auxilia y colabora con el rector. Según el colegio, se '
                                'ocupa de lo académico y curricular, de la convivencia, o de las dos cosas. Sus funciones concretas '
                                'quedan en el manual de funciones de la institución.'}),
            ('ejemplo', {'t': 'Un día de coordinación',
                         'p': ['Organiza horarios y reemplazos.', 'Acompaña a docentes en su planeación.',
                               'Atiende casos de convivencia según el manual y la ruta.'],
                         'res': 'Gestiona, acompaña y hace seguimiento.',
                         'narra': 'En un día típico organiza horarios y reemplazos, acompaña a los docentes en su planeación y '
                                  'atiende situaciones de convivencia siguiendo el manual y la ruta de atención.'}),
            ('pregunta', {'q': 'Un docente falta sin aviso y su curso queda solo. ¿Qué le corresponde al coordinador?',
                          'o': ['Enviar a los estudiantes a casa para evitar riesgos.',
                                'Organizar de inmediato el acompañamiento del grupo y luego tratar la ausencia con el docente.',
                                'Esperar a que el rector decida qué hacer.',
                                'Dar la hora libre en el patio sin acompañamiento.'],
                          'r': 1,
                          'e': 'Primero se garantiza el cuidado y el aprendizaje del grupo; después se atiende la situación del '
                               'docente por el conducto regular.'}),
            ('ideas', {'t': 'Lo que no le corresponde', 'icono': 'banco-c-emo-pensando',
                       'p': ['Cambiar notas por su cuenta.', 'Sancionar sin debido proceso.',
                             'Reemplazar las decisiones de los órganos del gobierno escolar.'],
                       'narra': 'También hay cosas que no le corresponden: cambiar notas por su cuenta, sancionar sin debido '
                                'proceso o reemplazar las decisiones del consejo directivo o del consejo académico.'}),
            ('pregunta', {'q': 'Una familia pide al coordinador que suba la nota de su hijo porque el docente «se equivocó». ¿Qué hace?',
                          'o': ['Cambiarla si la familia muestra los trabajos.',
                                'Pedirle al docente que la suba para evitar problemas.',
                                'Revisar el caso con el docente y orientar la reclamación según el SIEE.',
                                'Negar la solicitud sin revisarla.'],
                          'r': 2,
                          'e': 'El coordinador no cambia notas: revisa con el docente y orienta el trámite de reclamación que '
                               'define el sistema institucional de evaluación.'}),
            ('cierre', {'p': ['Auxilia y colabora con el rector.', 'Gestiona, acompaña y hace seguimiento.',
                              'Respeta los conductos y los órganos del colegio.'],
                        'narra': 'Para recordar: el coordinador auxilia al rector, gestiona y acompaña, y respeta los conductos y '
                                 'los órganos del colegio. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'gestion', 'tema': 'Gestión comunitaria', 'titulo': 'La gestión de la comunidad',
        'guia': 'orientadora',
        'escenas': [
            ('portada', {'sub': 'Inclusión, proyección, participación y prevención',
                         'narra': 'Hola. La gestión de la comunidad es una de las cuatro áreas de la gestión escolar. Veamos qué '
                                  'abarca y cómo se reconoce en las preguntas.'}),
            ('ideas', {'t': 'Las cuatro áreas de gestión', 'icono': 'banco-c-tec-engranajes',
                       'p': ['Directiva.', 'Académica.', 'Administrativa y financiera.', 'De la comunidad.'],
                       'narra': 'La Guía 34 del Ministerio organiza la gestión escolar en cuatro áreas: directiva, académica, '
                                'administrativa y financiera, y de la comunidad.'}),
            ('ideas', {'t': 'Qué abarca la de la comunidad', 'icono': 'banco-c-soc-familia',
                       'p': ['Inclusión y atención a la diversidad.',
                             'Proyección a la comunidad: escuela de padres, servicio social.',
                             'Participación y convivencia.', 'Prevención de riesgos.'],
                       'narra': 'La gestión de la comunidad abarca la inclusión, la proyección del colegio hacia su entorno, como '
                                'la escuela de familias o el servicio social, la participación y la convivencia, y la prevención '
                                'de riesgos.'}),
            ('pregunta', {'q': '¿A qué área de gestión pertenece la escuela de familias del colegio?',
                          'o': ['A la gestión académica.', 'A la gestión administrativa y financiera.',
                                'A la gestión directiva.', 'A la gestión de la comunidad.'],
                          'r': 3,
                          'e': 'La escuela de familias hace parte de la proyección a la comunidad, un proceso de la gestión de la '
                               'comunidad.'}),
            ('situacion', {'lugar': 'comité de gestión',
                           'ctx': 'El barrio tiene problemas de inseguridad a la salida del colegio.',
                           'd': [('madre-preocupa', 'Los niños salen y hay peleas en la esquina.'),
                                 ('orientadora-explica', 'Hagamos un plan con la junta de acción comunal y la policía de infancia.')],
                           'narra': 'Veamos un caso que toca a la comunidad.'}),
            ('pregunta', {'q': 'Ante riesgos en el entorno del colegio, ¿qué acción corresponde a la gestión de la comunidad?',
                          'o': ['Construir con actores del barrio un plan de prevención y acompañamiento a la salida.',
                                'Cambiar el horario de salida sin consultar a nadie.',
                                'Pedir a las familias que resuelvan el problema por su cuenta.',
                                'Incluir el tema solo como un contenido de ciencias sociales.'],
                          'r': 0,
                          'e': 'La prevención de riesgos con participación de la comunidad es parte de esta área de gestión.'}),
            ('cierre', {'p': ['Cuatro áreas de gestión.', 'Comunidad: inclusión, proyección, participación, prevención.',
                              'Se trabaja con los actores del entorno.'],
                        'narra': 'Para recordar: hay cuatro áreas de gestión, y la de la comunidad incluye inclusión, proyección, '
                                 'participación y prevención, siempre con los actores del entorno. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'gestion', 'tema': 'Inclusión', 'titulo': 'La inclusión desde la dirección del colegio',
        'guia': 'rector',
        'escenas': [
            ('portada', {'sub': 'Matrícula, PIAR, apoyos y seguimiento institucional',
                         'narra': 'Bienvenido. La inclusión no es solo tarea del docente de aula: los directivos garantizan las '
                                  'condiciones. Veamos qué le corresponde a la dirección.'}),
            ('ideas', {'t': 'Responsabilidades del colegio', 'icono': 'banco-c-soc-balanza',
                       'p': ['Matricular sin discriminación por discapacidad.',
                             'Garantizar que cada estudiante tenga su PIAR.',
                             'Coordinar los apoyos con la secretaría de educación.'],
                       'narra': 'Según el Decreto 1421 de 2017, el colegio debe matricular sin discriminar por discapacidad, '
                                'garantizar que cada estudiante que lo necesite tenga su PIAR y coordinar los apoyos con la '
                                'secretaría de educación.'}),
            ('pregunta', {'q': 'Una familia quiere matricular a su hijo con discapacidad y el colegio aún no tiene docente de apoyo. ¿Qué hace el rector?',
                          'o': ['Negar el cupo hasta que llegue el docente de apoyo.',
                                'Recomendar un colegio especializado.',
                                'Matricularlo y gestionar los apoyos mientras se construye su PIAR.',
                                'Matricularlo solo por media jornada.'],
                          'r': 2,
                          'e': 'La falta de apoyos no justifica negar el cupo. El colegio matricula y gestiona los ajustes y '
                               'apoyos necesarios.'}),
            ('ideas', {'t': 'La inclusión en la institución', 'icono': 'banco-c-esc-colegio',
                       'p': ['Incluirla en el PEI y en el plan de mejoramiento.',
                             'Formar a los docentes y ajustar el SIEE.',
                             'Hacer seguimiento a los PIAR cada año.'],
                       'narra': 'A nivel institucional, la inclusión debe quedar en el PEI y en el plan de mejoramiento, con '
                                'formación a los docentes, ajustes al sistema de evaluación y seguimiento anual de los PIAR.'}),
            ('situacion', {'lugar': 'consejo académico',
                           'ctx': 'Un docente dice que no puede evaluar igual a un estudiante con discapacidad intelectual.',
                           'd': [('docente-matematicas-piensa', 'Si lo evalúo distinto, ¿no es injusto con los demás?'),
                                 ('rector-explica', 'Evalúe según los ajustes de su PIAR; eso es lo justo para él.')],
                           'narra': 'Veamos una duda común en el consejo académico.'}),
            ('pregunta', {'q': '¿Cómo se evalúa a un estudiante con PIAR?',
                          'o': ['Con las mismas pruebas del grupo, sin ningún ajuste.',
                                'Según los ajustes y metas definidos en su PIAR, en el marco del SIEE.',
                                'No se evalúa: se promueve automáticamente.',
                                'Solo con evaluaciones orales.'],
                          'r': 1,
                          'e': 'La evaluación tiene en cuenta los ajustes razonables del PIAR y se articula con el SIEE.'}),
            ('cierre', {'p': ['Matrícula sin discriminación.', 'PIAR y apoyos garantizados.',
                              'Inclusión en el PEI y el plan de mejoramiento.'],
                        'narra': 'Para recordar: matrícula sin discriminación, PIAR y apoyos garantizados, y la inclusión en el '
                                 'PEI y el plan de mejoramiento. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'gestion', 'tema': 'Talento humano', 'titulo': 'Gestionar el talento humano del colegio',
        'guia': 'coordinador',
        'escenas': [
            ('portada', {'sub': 'Inducción, evaluación de desempeño, formación y bienestar',
                         'narra': 'Hola. Los directivos acompañan a los docentes desde que llegan hasta su formación continua. '
                                  'Veamos los procesos de talento humano que más aparecen.'}),
            ('ideas', {'t': 'Los procesos', 'icono': 'banco-c-soc-familia',
                       'p': ['Inducción a quienes llegan.', 'Evaluación del desempeño con evidencias.',
                             'Formación y desarrollo profesional.', 'Bienestar y clima laboral.'],
                       'narra': 'Los procesos principales son: la inducción a quienes llegan, la evaluación del desempeño con '
                                'evidencias, la formación y el desarrollo profesional, y el bienestar y el clima laboral.'}),
            ('ideas', {'t': 'La evaluación de desempeño', 'icono': 'banco-c-mat-grafica',
                       'p': ['La hace el rector o director rural cada año a los docentes del Decreto 1278.',
                             'Se basa en evidencias y en un protocolo.',
                             'Debe llevar a un plan de desarrollo personal.'],
                       'narra': 'Para los docentes del Decreto 1278, la evaluación anual de desempeño la hace el rector o el '
                                'director rural. Debe basarse en evidencias, seguir un protocolo y terminar en un plan de '
                                'desarrollo personal y profesional.'}),
            ('pregunta', {'q': '¿Para qué sirve principalmente la evaluación anual de desempeño docente?',
                          'o': ['Para sancionar a quienes obtengan bajos resultados.',
                                'Para identificar fortalezas y oportunidades y orientar el desarrollo profesional.',
                                'Para decidir los aumentos salariales del año.',
                                'Para escoger a los docentes que cambiarán de sede.'],
                          'r': 1,
                          'e': 'Su propósito es formativo: valorar el desempeño con evidencias y orientar un plan de desarrollo '
                               'profesional.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'Llega un docente nuevo en mitad del año escolar.',
                           'd': [('docente-matematicas-piensa', 'No conozco el colegio ni sus formatos.'),
                                 ('coordinador-explica', 'Hagamos su inducción: PEI, manual, SIEE y su plan de área.')],
                           'narra': 'Veamos cómo empezar con un docente nuevo.'}),
            ('pregunta', {'q': '¿Qué debe incluir una buena inducción para un docente nuevo?',
                          'o': ['Solo la entrega del horario y la lista de estudiantes.',
                                'El PEI, el manual de convivencia, el SIEE y el acompañamiento en su plan de área.',
                                'Una prueba de conocimientos antes de iniciar clases.',
                                'La firma del acta de posesión y nada más.'],
                          'r': 1,
                          'e': 'La inducción presenta el horizonte institucional y las normas internas, y acompaña al docente en '
                               'sus primeras semanas.'}),
            ('cierre', {'p': ['Inducción al llegar.', 'Evaluación con evidencias y plan de desarrollo.',
                              'Formación y bienestar.'],
                        'narra': 'Para recordar: inducción al llegar, evaluación con evidencias y plan de desarrollo, y formación y '
                                 'bienestar. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'pedagogica', 'tema': 'Convivencia en el aula', 'titulo': 'Construir convivencia en el aula',
        'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Acuerdos, manejo de conflictos y disciplina formativa',
                         'narra': 'Hola. La convivencia en el aula se construye todos los días. Veamos las estrategias que '
                                  'suelen ser la mejor respuesta en el concurso.'}),
            ('ideas', {'t': 'Prevenir antes que sancionar', 'icono': 'banco-c-len-globo-dialogo',
                       'p': ['Construir acuerdos de aula con los estudiantes.',
                             'Rutinas claras y expectativas conocidas.',
                             'Reconocer los buenos comportamientos.'],
                       'narra': 'Lo primero es prevenir. Construya acuerdos de aula con los estudiantes, establezca rutinas claras '
                                'y expectativas conocidas, y reconozca los buenos comportamientos, no solo los errores.'}),
            ('situacion', {'lugar': 'salón de octavo',
                           'ctx': 'Dos estudiantes discuten fuerte por un puesto al iniciar la clase.',
                           'd': [('estudiante-mujer-preocupa', '¡Ese puesto es mío desde enero!'),
                                 ('docente-rural-explica', 'Respiremos. Hablamos los tres al terminar y recordamos el acuerdo.')],
                           'narra': 'Veamos una situación cotidiana.'}),
            ('pregunta', {'q': 'Dos estudiantes discuten en voz alta al comenzar la clase. ¿Qué es lo más adecuado?',
                          'o': ['Sacarlos a ambos del salón hasta la siguiente hora.',
                                'Calmar la situación, recordar el acuerdo y conversar con ellos después.',
                                'Ignorarlos para que el resto del grupo no pierda clase.',
                                'Anotarlos en el observador sin escucharlos.'],
                          'r': 1,
                          'e': 'Contener la situación, apoyarse en los acuerdos y dialogar después es formativo. Excluir o anotar '
                               'sin escuchar no resuelve el conflicto.'}),
            ('ideas', {'t': 'Si el conflicto crece', 'icono': 'banco-c-soc-balanza',
                       'p': ['Situación tipo I: se maneja en el aula con mediación.',
                             'Tipo II o III: se activa la ruta de la Ley 1620.',
                             'Siempre se informa por el conducto regular.'],
                       'narra': 'Si el conflicto crece, recuerde la clasificación de la Ley 1620: las situaciones tipo uno se '
                                'manejan en el aula con mediación; las tipo dos y tres activan la ruta de atención. Y siempre se '
                                'informa por el conducto regular.'}),
            ('pregunta', {'q': '¿Qué caracteriza a la disciplina formativa?',
                          'o': ['Castigos ejemplares para que nadie repita la falta.',
                                'Que el estudiante reconozca el daño, repare y aprenda de la situación.',
                                'Dejar que los estudiantes resuelvan solos sus problemas.',
                                'Bajar la nota académica por mal comportamiento.'],
                          'r': 1,
                          'e': 'La disciplina formativa busca responsabilidad y reparación, no solo castigo. Bajar notas '
                               'académicas por comportamiento mezcla dos cosas distintas.'}),
            ('cierre', {'p': ['Acuerdos y rutinas desde el inicio.', 'Diálogo y mediación en el aula.',
                              'Ruta 1620 cuando la situación es grave.'],
                        'narra': 'Para recordar: acuerdos y rutinas desde el inicio, diálogo y mediación en el aula, y la ruta de '
                                 'la Ley 1620 cuando la situación es grave. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'pedagogica', 'tema': 'Modelos pedagógicos', 'titulo': 'Los modelos pedagógicos en pocas palabras',
        'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'Tradicional, conductista, constructivista y social',
                         'narra': 'Bienvenido. Las preguntas sobre modelos pedagógicos piden reconocer qué papel tienen el docente '
                                  'y el estudiante en cada uno. Veamos los rasgos principales.'}),
            ('ideas', {'t': 'Cuatro modelos', 'icono': 'banco-c-len-libro',
                       'p': ['Tradicional: el docente transmite; el estudiante memoriza.',
                             'Conductista: objetivos observables, refuerzos y práctica.',
                             'Constructivista: el estudiante construye a partir de lo que sabe.',
                             'Social: aprender con otros y para transformar el entorno.'],
                       'narra': 'En el modelo tradicional el docente transmite y el estudiante memoriza. En el conductista se '
                                'definen objetivos observables y se refuerzan las conductas. En el constructivista el estudiante '
                                'construye el conocimiento a partir de lo que ya sabe. Y en el social se aprende con otros y para '
                                'transformar el entorno.'}),
            ('pregunta', {'q': 'Una docente empieza cada tema preguntando qué saben los estudiantes y propone retos para que construyan el concepto. ¿Qué modelo refleja?',
                          'o': ['El tradicional.', 'El conductista.', 'El constructivista.', 'Ninguno en particular.'],
                          'r': 2,
                          'e': 'Partir de los saberes previos y que el estudiante construya el concepto son rasgos del '
                               'constructivismo.'}),
            ('ideas', {'t': 'Autores que aparecen', 'icono': 'banco-c-tec-bombillo',
                       'p': ['Ausubel: aprendizaje significativo (conectar con lo que ya se sabe).',
                             'Vygotsky: zona de desarrollo próximo y mediación.',
                             'Piaget: etapas del desarrollo cognitivo.'],
                       'narra': 'Tres autores aparecen mucho. Ausubel y el aprendizaje significativo: lo nuevo se conecta con lo '
                                'que ya se sabe. Vygotsky y la zona de desarrollo próximo: lo que el estudiante logra con ayuda. Y '
                                'Piaget, con las etapas del desarrollo cognitivo.'}),
            ('pregunta', {'q': 'Un estudiante resuelve un problema solo con la ayuda de un compañero más avanzado. ¿Qué concepto lo explica?',
                          'o': ['Zona de desarrollo próximo.', 'Refuerzo positivo.', 'Aprendizaje memorístico.', 'Etapa preoperacional.'],
                          'r': 0,
                          'e': 'La zona de desarrollo próximo de Vygotsky es la distancia entre lo que el estudiante logra solo y '
                               'lo que logra con la ayuda de otro más experto.'}),
            ('cierre', {'p': ['Identifique el papel del docente y del estudiante.', 'Saberes previos: constructivismo.',
                              'Ayuda de otros: Vygotsky.'],
                        'narra': 'Para recordar: identifique el papel del docente y del estudiante; los saberes previos apuntan al '
                                 'constructivismo, y la ayuda de otros a Vygotsky. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'pedagogica', 'tema': 'Recursos y TIC', 'titulo': 'Usar recursos y TIC con propósito',
        'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Primero el aprendizaje, después la herramienta',
                         'narra': 'Hola. En las preguntas sobre recursos y tecnología, la clave es que la herramienta esté al '
                                  'servicio de un propósito de aprendizaje, y no al revés.'}),
            ('ideas', {'t': 'Tres preguntas antes de usar un recurso', 'icono': 'banco-c-tec-bombillo',
                       'p': ['¿Qué deben aprender los estudiantes?',
                             '¿Este recurso ayuda a lograrlo mejor que otro?',
                             '¿Todos pueden acceder a él?'],
                       'narra': 'Antes de usar un recurso, hágase tres preguntas: qué deben aprender los estudiantes, si este '
                                'recurso ayuda a lograrlo mejor que otro, y si todos pueden acceder a él.'}),
            ('pregunta', {'q': 'Un docente quiere usar una aplicación nueva en clase. ¿Qué debe considerar primero?',
                          'o': ['Que la aplicación sea la más moderna del mercado.',
                                'Que sirva al propósito de aprendizaje y que todos puedan usarla.',
                                'Que a los estudiantes les parezca divertida.',
                                'Que otros colegios ya la estén usando.'],
                          'r': 1,
                          'e': 'El criterio principal es pedagógico y de acceso: que la herramienta ayude a aprender y que nadie '
                               'quede por fuera.'}),
            ('situacion', {'lugar': 'sede rural',
                           'ctx': 'En la sede no hay internet estable y solo hay cuatro computadores.',
                           'd': [('docente-rural-piensa', 'No tenemos conexión, pero sí tenemos el entorno.'),
                                 ('estudiante-hombre-explica', 'Profe, podemos medir la huerta y hacer la tabla en el cuaderno.')],
                           'narra': 'Veamos un caso en una sede rural.'}),
            ('ideas', {'t': 'Cuando faltan equipos', 'icono': 'banco-c-mat-regla',
                       'p': ['Rotar grupos en los equipos disponibles.',
                             'Usar recursos del entorno y material concreto.',
                             'Descargar contenidos para trabajar sin conexión.'],
                       'narra': 'Cuando faltan equipos se pueden rotar grupos, usar recursos del entorno y material concreto, o '
                                'descargar contenidos para trabajar sin conexión.'}),
            ('pregunta', {'q': 'En una sede sin internet, ¿qué alternativa es la más adecuada?',
                          'o': ['Suspender las actividades que requieren tecnología.',
                                'Usar material concreto y recursos del entorno, y contenidos descargados.',
                                'Pedir a cada familia que pague un plan de datos.',
                                'Esperar a que llegue la conexión para empezar el tema.'],
                          'r': 1,
                          'e': 'Los recursos del entorno y los contenidos sin conexión mantienen el aprendizaje sin cobrar a las '
                               'familias ni aplazar el tema.'}),
            ('cierre', {'p': ['Primero el propósito.', 'Acceso para todos.', 'El entorno también es un recurso.'],
                        'narra': 'Para recordar: primero el propósito, acceso para todos, y el entorno también es un recurso. '
                                 'Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'pedagogica', 'tema': 'Resultados', 'titulo': 'Usar los resultados para mejorar',
        'guia': 'coordinadora',
        'escenas': [
            ('portada', {'sub': 'Del dato a la acción en el aula',
                         'narra': 'Bienvenido. Los resultados de las evaluaciones, internas y externas, solo sirven si se '
                                  'convierten en acciones de mejora. Veamos cómo.'}),
            ('ideas', {'t': 'Ciclo de uso de resultados', 'icono': 'banco-c-mat-grafica',
                       'p': ['Analizar por competencia, no solo el promedio.',
                             'Identificar los aprendizajes con más dificultad.',
                             'Planear acciones concretas y hacerles seguimiento.'],
                       'narra': 'El ciclo es sencillo. Analice los resultados por competencia y no solo por el promedio. '
                                'Identifique los aprendizajes con más dificultad. Y planee acciones concretas, con seguimiento.'}),
            ('ejemplo', {'t': 'Un análisis útil',
                         'p': ['Promedio de matemáticas: igual al año pasado.',
                               'Pero la competencia de razonamiento bajó y la de resolución subió.'],
                         'res': 'Sin desagregar, el problema no se ve.',
                         'narra': 'Un ejemplo: el promedio de matemáticas quedó igual al año pasado. Parece que no pasó nada. Pero '
                                  'al desagregar, el razonamiento bajó y la resolución subió. Sin desagregar, el problema no se ve.'}),
            ('pregunta', {'q': '¿Qué uso de los resultados de una prueba externa es más adecuado?',
                          'o': ['Publicar la lista de estudiantes con peores puntajes.',
                                'Analizar por competencia con los docentes y ajustar la planeación.',
                                'Comparar a los docentes para premiar al de mejor promedio.',
                                'Archivar el informe porque la prueba ya pasó.'],
                          'r': 1,
                          'e': 'El análisis colectivo por competencias permite ajustar la planeación. Exponer estudiantes o '
                               'comparar docentes no mejora los aprendizajes.'}),
            ('ideas', {'t': 'Del análisis al aula', 'icono': 'banco-c-len-cuaderno',
                       'p': ['Incluir las acciones en el plan de mejoramiento.',
                             'Ajustar planes de área y evaluaciones internas.',
                             'Revisar avances en el siguiente período.'],
                       'narra': 'Las acciones deben quedar en el plan de mejoramiento, ajustar los planes de área y las '
                                'evaluaciones internas, y revisarse en el siguiente período.'}),
            ('pregunta', {'q': 'Los resultados muestran dificultad en lectura inferencial en todas las áreas. ¿Qué acción es la mejor?',
                          'o': ['Dejar el problema al área de lenguaje.',
                                'Acordar estrategias de lectura inferencial en todas las áreas y hacer seguimiento.',
                                'Aumentar el número de evaluaciones de lenguaje.',
                                'Esperar los resultados del próximo año.'],
                          'r': 1,
                          'e': 'Si la dificultad aparece en todas las áreas, la respuesta debe ser institucional, con estrategias '
                               'comunes y seguimiento.'}),
            ('cierre', {'p': ['Analizar por competencia.', 'Acciones concretas en el plan de mejoramiento.',
                              'Seguimiento en el siguiente período.'],
                        'narra': 'Para recordar: analice por competencia, convierta el análisis en acciones del plan de '
                                 'mejoramiento y haga seguimiento. Ahora, haga el reto del tema.'}),
        ],
    },
]
