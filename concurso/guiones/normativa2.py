"""Videos de pizarra: normatividad educativa (tanda 7). Situaciones y preguntas propias, datos ficticios.
Cada dato normativo sale del texto oficial guardado en concurso/datos/normas."""

VIDEOS = [
    {
        'seccion': 'normativa', 'tema': 'Evaluación y promoción (Decreto 1290)', 'titulo': 'El SIEE y la promoción escolar',
        'guia': 'coordinadora',
        'escenas': [
            ('portada', {'sub': 'Decreto 1290 de 2009: escala, SIEE, promoción y reclamos',
                         'narra': 'Hola. Cada colegio diseña su propio sistema de evaluación, pero dentro de unas reglas comunes: '
                                  'las del Decreto 1290 de 2009. Veamos las que más aparecen en el concurso.'}),
            ('ideas', {'t': 'La escala nacional', 'icono': 'banco-c-mat-grafica',
                       'p': ['Superior, alto, básico y bajo.',
                             'Cada colegio tiene su escala, con equivalencia a la nacional.',
                             'Básico es superar los desempeños necesarios; bajo, no superarlos.'],
                       'narra': 'El artículo 5 fija la escala nacional: desempeño superior, alto, básico y bajo. Cada colegio '
                                'adopta su propia escala, por ejemplo de uno a cinco, pero debe expresar su equivalencia con la '
                                'nacional para que los estudiantes puedan cambiar de colegio. Desempeño básico significa superar '
                                'los desempeños necesarios; desempeño bajo, no superarlos.'}),
            ('pregunta', {'q': 'Según el Decreto 1290, ¿cuál es la escala de valoración nacional?',
                          'o': ['Excelente, sobresaliente, aceptable, insuficiente y deficiente.',
                                'Superior, alto, básico y bajo.', 'De 1 a 5, con 3 para aprobar.',
                                'Aprobado y reprobado.'],
                          'r': 1,
                          'e': 'El artículo 5 fija cuatro desempeños: superior, alto, básico y bajo. La escala numérica la '
                               'define cada colegio, con su equivalencia a la nacional.'}),
            ('ideas', {'t': 'Cómo se crea el SIEE', 'icono': 'banco-c-esc-colegio',
                       'p': ['Se define y se socializa con la comunidad.',
                             'Lo aprueba el consejo directivo, con acta.',
                             'Se incorpora al PEI y se divulga, con sus mecanismos de reclamación.'],
                       'narra': 'El artículo 8 dice cómo se crea el sistema institucional de evaluación, el SIEE: se define, se '
                                'socializa con la comunidad educativa, se aprueba en sesión del consejo directivo con su acta, se '
                                'incorpora al PEI y se divulga, junto con los procedimientos de reclamación. También se informa a '
                                'quienes llegan durante el año.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'En febrero, una madre pregunta por su hijo, que lee y resuelve problemas por encima de su grado.',
                           'd': [('madre-piensa', 'Mi hijo va muy adelantado. ¿Lo pueden pasar de grado este año?'),
                                 ('coordinadora-explica', 'Sí puede estudiarse en el primer período, con su consentimiento.')],
                           'narra': 'Ahora una situación de comienzo de año.'}),
            ('ideas', {'t': 'Promoción anticipada', 'icono': 'banco-c-dep-medalla',
                       'p': ['Durante el primer período del año.',
                             'El consejo académico recomienda, con consentimiento de los padres.',
                             'Decide el consejo directivo y queda en su acta.'],
                       'narra': 'Es la promoción anticipada del artículo 7. Durante el primer período, el consejo académico, con '
                                'el consentimiento de los padres, recomienda ante el consejo directivo promover al estudiante que '
                                'demuestra un rendimiento superior. La decisión queda en el acta del consejo directivo y, si es '
                                'positiva, en el registro escolar.'}),
            ('pregunta', {'q': '¿Quién recomienda la promoción anticipada y ante quién?',
                          'o': ['El docente del área, ante el rector.',
                                'El consejo académico, ante el consejo directivo, con consentimiento de los padres.',
                                'La comisión de evaluación, ante la secretaría de educación.',
                                'Los padres, ante el consejo académico.'],
                          'r': 1,
                          'e': 'Así lo dice el artículo 7: recomienda el consejo académico, previo consentimiento de los padres, '
                               'y decide el consejo directivo.'}),
            ('ejemplo', {'t': 'Si un estudiante no es promovido',
                         'p': ['Cada colegio fija sus criterios de promoción y el porcentaje de asistencia que incide.',
                               'Si no es promovido, el colegio le garantiza el cupo.'],
                         'res': 'Además, el colegio adopta criterios para facilitar la promoción de quien no la obtuvo el año anterior.',
                         'narra': 'Los criterios de promoción, y el porcentaje de asistencia que cuenta, los fija cada colegio en su '
                                  'SIEE. Pero si decide que un estudiante no es promovido, debe garantizarle el cupo para que '
                                  'continúe. Y debe tener criterios para facilitar la promoción de quien no la obtuvo el año '
                                  'anterior.'}),
            ('cierre', {'p': ['Escala nacional: superior, alto, básico y bajo.',
                              'El SIEE lo aprueba el consejo directivo y va en el PEI.',
                              'Promoción anticipada: primer período; recomienda el consejo académico.'],
                        'narra': 'Para recordar: la escala nacional tiene cuatro desempeños; el SIEE lo aprueba el consejo '
                                 'directivo y hace parte del PEI; y la promoción anticipada se estudia en el primer período. '
                                 'Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'normativa', 'tema': 'Inclusión (Decreto 1421)', 'titulo': 'El PIAR paso a paso', 'guia': 'orientadora',
        'escenas': [
            ('portada', {'sub': 'Decreto 1421 de 2017: el Plan Individual de Apoyos y Ajustes Razonables',
                         'narra': 'Bienvenido. El Decreto 1421 de 2017 reglamenta la atención educativa de los estudiantes con '
                                  'discapacidad. Su herramienta central en el aula es el PIAR. Veamos quién lo hace, cuándo y qué '
                                  'contiene.'}),
            ('ideas', {'t': 'Qué es el PIAR', 'icono': 'banco-c-len-cuaderno',
                       'p': ['Plan Individual de Apoyos y Ajustes Razonables.',
                             'Garantiza la pertinencia de la enseñanza en el aula, con sus compañeros.',
                             'Complementa el Diseño Universal de los Aprendizajes.'],
                       'narra': 'El PIAR es el Plan Individual de Apoyos y Ajustes Razonables. Es la herramienta para que la '
                                'enseñanza sea pertinente para el estudiante con discapacidad dentro del aula, con los demás '
                                'estudiantes de su clase, respetando sus estilos y ritmos. Y complementa el Diseño Universal de '
                                'los Aprendizajes, el DUA, que se piensa para todo el grupo.'}),
            ('situacion', {'lugar': 'sala de profesores',
                           'ctx': 'Una estudiante con discapacidad auditiva llega a grado sexto en enero.',
                           'd': [('docente-matematicas-piensa', '¿El PIAR lo debe hacer la orientadora sola?'),
                                 ('orientadora-explica', 'No. Lo lideran ustedes, los docentes de aula, con la docente de apoyo, la familia y la estudiante.')],
                           'narra': 'Veamos una duda muy común en la sala de profesores.'}),
            ('pregunta', {'q': '¿Quiénes lideran el diseño del PIAR?',
                          'o': ['El orientador escolar, solo.',
                                'Los docentes de aula con el docente de apoyo, la familia y el estudiante.',
                                'La secretaría de educación.', 'El médico tratante.'],
                          'r': 1,
                          'e': 'El decreto dice que el diseño lo lideran el o los docentes de aula con el docente de apoyo, la '
                               'familia y el estudiante. Según la organización escolar, participan los directivos y el orientador.'}),
            ('ideas', {'t': 'Los tiempos del PIAR', 'icono': 'banco-c-esc-reloj',
                       'p': ['Se elabora en el primer trimestre del año escolar.',
                             'Se actualiza cada año y facilita la entrega entre grados.',
                             'Si el estudiante llega tarde: no más de 30 días.'],
                       'narra': 'El PIAR se elabora durante el primer trimestre del año escolar, se actualiza anualmente y '
                                'facilita la entrega pedagógica entre grados. Si el estudiante llega a mitad de año, hay un plazo '
                                'no mayor a treinta días para elaborarlo y firmar el acta de acuerdo.'}),
            ('ideas', {'t': 'Qué contiene, entre otros', 'icono': 'banco-c-tec-engranajes',
                       'p': ['Contexto del estudiante y valoración pedagógica.',
                             'Objetivos y metas de aprendizaje.',
                             'Ajustes curriculares, didácticos, evaluativos y metodológicos.',
                             'Recursos y actividades en casa para los recesos.'],
                       'narra': 'Entre sus contenidos mínimos están: la descripción del contexto del estudiante, la valoración '
                                'pedagógica, los informes de los profesionales de la salud, los objetivos y metas de aprendizaje, '
                                'los ajustes curriculares, didácticos, evaluativos y metodológicos, los recursos necesarios y '
                                'actividades en casa para los tiempos de receso.'}),
            ('ejemplo', {'t': 'El acta de acuerdo',
                         'p': ['Se elabora al terminar el diseño del PIAR.',
                               'La firman el acudiente, el directivo, el docente de apoyo y los docentes a cargo.'],
                         'res': 'Con ella la familia hace seguimiento, control y veeduría al derecho a la educación inclusiva.',
                         'narra': 'Al terminar el diseño se firma el acta de acuerdo, con los compromisos de cada uno. La firman el '
                                  'acudiente, el directivo, el docente de apoyo y los docentes a cargo, y cada uno guarda una '
                                  'copia. Con ella, la familia puede hacer seguimiento y veeduría.'}),
            ('pregunta', {'q': '¿En qué momento del año escolar se debe elaborar el PIAR?',
                          'o': ['Al final del año, para la promoción.', 'Durante el primer trimestre del año escolar.',
                                'Solo cuando la familia lo pida.', 'Cada período académico, desde cero.'],
                          'r': 1,
                          'e': 'Se elabora durante el primer trimestre, se actualiza anualmente y se le hace el seguimiento '
                               'periódico que fije el sistema institucional de evaluación.'}),
            ('cierre', {'p': ['El PIAR lo lideran los docentes de aula con el docente de apoyo, la familia y el estudiante.',
                              'Primer trimestre; 30 días si llega tarde.',
                              'Acta de acuerdo firmada por todos.'],
                        'narra': 'Para recordar: el PIAR lo lideran los docentes de aula con el docente de apoyo, la familia y el '
                                 'estudiante; se hace en el primer trimestre; y termina con un acta de acuerdo. Ahora, haga el reto '
                                 'del tema.'}),
        ],
    },
    {
        'seccion': 'normativa', 'tema': 'Derecho de petición', 'titulo': 'Responder un derecho de petición', 'guia': 'rector',
        'escenas': [
            ('portada', {'sub': 'Ley 1755 de 2015: términos y reglas para responder',
                         'narra': 'Hola. En el colegio llegan peticiones todo el tiempo: certificados, copias, quejas, consultas. '
                                  'La Ley 1755 de 2015 dice cómo y en cuánto tiempo responderlas.'}),
            ('ideas', {'t': 'Qué es una petición', 'icono': 'banco-c-len-sobre',
                       'p': ['Toda actuación ante una autoridad lo es, aunque no se diga «derecho de petición».',
                             'Es gratuita y no necesita abogado.',
                             'Se debe obtener una respuesta pronta, completa y de fondo.'],
                       'narra': 'Según el artículo 13, toda actuación que una persona inicie ante una autoridad es un derecho de '
                                'petición, sin que sea necesario invocarlo. Es gratuito, no requiere abogado, y la persona tiene '
                                'derecho a una resolución pronta, completa y de fondo.'}),
            ('ideas', {'t': 'Los términos', 'icono': 'banco-c-esc-reloj',
                       'p': ['Regla general: 15 días.',
                             'Documentos e información: 10 días.',
                             'Consultas: 30 días.'],
                       'narra': 'Los términos están en el artículo 14. La regla general es de quince días siguientes a la '
                                'recepción. Las peticiones de documentos y de información, diez días. Y las consultas sobre las '
                                'materias a cargo de la autoridad, treinta días.'}),
            ('pregunta', {'q': 'Un padre pide copia del observador de su hijo. ¿Cuál es el término para responder?',
                          'o': ['5 días.', '10 días.', '15 días.', '30 días.'],
                          'r': 1,
                          'e': 'Es una petición de documentos: 10 días. Si no se responde a tiempo, se entiende aceptada y las '
                               'copias se entregan dentro de los 3 días siguientes.'}),
            ('situacion', {'lugar': 'rectoría',
                           'ctx': 'Llega una petición sobre un traslado de docentes, que decide la secretaría de educación.',
                           'd': [('secretaria-piensa', 'Esto no lo decide el colegio. ¿La devolvemos?'),
                                 ('rector-explica', 'No: la remitimos a la secretaría y avisamos a quien la envió.')],
                           'narra': 'Ahora, una situación que confunde a muchos.'}),
            ('ideas', {'t': 'Si no es competente', 'icono': 'banco-c-soc-brujula',
                       'p': ['Se informa al interesado: de inmediato si fue verbal; en 5 días si fue escrita.',
                             'Se remite al competente, con copia al peticionario.',
                             'El término corre desde que la recibe el competente.'],
                       'narra': 'El artículo 21 lo resuelve. Si la autoridad no es competente, informa al interesado de inmediato '
                                'si actuó verbalmente, o dentro de los cinco días si lo hizo por escrito. Remite la petición al '
                                'competente y envía copia del oficio al peticionario.'}),
            ('ejemplo', {'t': 'Petición incompleta',
                         'p': ['Se requiere al peticionario dentro de los 10 días siguientes a la radicación.',
                               'Tiene hasta 1 mes para completarla; puede pedir prórroga.'],
                         'res': 'Si no la completa, se decreta el desistimiento con acto administrativo motivado.',
                         'narra': 'Y si la petición llega incompleta, el artículo 17 dice que se le pide completarla dentro de los '
                                  'diez días siguientes a la radicación. La persona tiene hasta un mes para hacerlo. Si no lo hace, '
                                  'se decreta el desistimiento.'}),
            ('pregunta', {'q': 'Si la petición llegó incompleta, ¿cuánto tiempo tiene el peticionario para completarla?',
                          'o': ['5 días.', '10 días.', 'Hasta 1 mes.', '3 meses.'],
                          'r': 2,
                          'e': 'Tiene hasta un mes, y puede pedir prórroga por un término igual antes de que venza. Los 10 días '
                               'son el plazo de la autoridad para pedirle que la complete.'}),
            ('cierre', {'p': ['15 días por regla general.', '10 días documentos; 30 días consultas.',
                              'Si no es competente: avisar y remitir.'],
                        'narra': 'Para recordar: quince días por regla general, diez para documentos e información, treinta para '
                                 'consultas; y si no es competente, avise y remita. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'normativa', 'tema': 'Convivencia escolar (Ley 1620)', 'titulo': 'El comité escolar de convivencia',
        'guia': 'coordinador',
        'escenas': [
            ('portada', {'sub': 'Ley 1620 de 2013: quiénes lo integran y qué hace',
                         'narra': 'Bienvenido. La Ley 1620 de 2013 creó el Sistema Nacional de Convivencia Escolar. En cada '
                                  'colegio, su pieza clave es el comité escolar de convivencia. Veamos cómo se conforma y qué hace.'}),
            ('ideas', {'t': 'Quiénes lo integran', 'icono': 'banco-c-soc-familia',
                       'p': ['El rector, que lo preside; el personero; el docente orientador.',
                             'El coordinador, cuando exista el cargo.',
                             'Los presidentes del consejo de padres y del consejo de estudiantes.',
                             'Un docente que lidere procesos de convivencia.'],
                       'narra': 'El artículo 12 lo conforma así: el rector, que lo preside; el personero estudiantil; el docente '
                                'con función de orientación; el coordinador, cuando exista el cargo; el presidente del consejo de '
                                'padres; el presidente del consejo de estudiantes; y un docente que lidere procesos de convivencia.'}),
            ('pregunta', {'q': '¿Quién preside el comité escolar de convivencia?',
                          'o': ['El orientador escolar.', 'El coordinador de convivencia.', 'El rector.',
                                'El personero estudiantil.'],
                          'r': 2,
                          'e': 'El artículo 12 dice que el rector preside el comité. El orientador y el coordinador son miembros.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'El comité estudia un conflicto y quiere escuchar a la bibliotecaria, que vio lo ocurrido.',
                           'd': [('coordinador-piensa', '¿Puede la bibliotecaria votar en el comité?'),
                                 ('orientadora-explica', 'Puede ser invitada con voz, pero sin voto, para ampliar la información.')],
                           'narra': 'Veamos una situación en una sesión del comité.'}),
            ('ideas', {'t': 'Algunas funciones', 'icono': 'banco-c-soc-balanza',
                       'p': ['Identificar, documentar, analizar y resolver conflictos.',
                             'Liderar acciones de convivencia y prevención.',
                             'Convocar a conciliación.',
                             'Activar la Ruta de Atención Integral.'],
                       'narra': 'Entre sus funciones, según el artículo 13: identificar, documentar, analizar y resolver los '
                                'conflictos entre docentes y estudiantes, directivos y estudiantes, entre estudiantes y entre '
                                'docentes; liderar acciones de convivencia y prevención; convocar espacios de conciliación; y '
                                'activar la Ruta de Atención Integral.'}),
            ('ejemplo', {'t': 'La conciliación en el comité',
                         'p': ['La puede pedir cualquier miembro de la comunidad, o convocarse de oficio.',
                               'El estudiante va acompañado por su padre, madre, acudiente o un compañero.'],
                         'res': 'Busca evitar perjuicios irremediables a los miembros de la comunidad educativa.',
                         'narra': 'La conciliación la puede pedir cualquier miembro de la comunidad educativa, o el comité la '
                                  'convoca de oficio. El estudiante va acompañado por su padre, su madre, su acudiente o un '
                                  'compañero del colegio.'}),
            ('pregunta', {'q': 'En una conciliación ante el comité, ¿quién puede acompañar al estudiante?',
                          'o': ['Solo un abogado.', 'Nadie: asiste solo.',
                                'Su padre, madre, acudiente o un compañero del establecimiento.',
                                'Únicamente el personero.'],
                          'r': 2,
                          'e': 'El numeral 4 del artículo 13 lo dice así: padre, madre de familia, acudiente o un compañero del '
                               'establecimiento educativo.'}),
            ('cierre', {'p': ['Lo preside el rector.', 'Invitados: con voz, sin voto.',
                              'Resuelve conflictos, concilia y activa la ruta.'],
                        'narra': 'Para recordar: el comité lo preside el rector; los invitados tienen voz pero no voto; y el comité '
                                 'resuelve conflictos, concilia y activa la ruta de atención. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'normativa', 'tema': 'PEI y gobierno escolar', 'titulo': 'Cómo se adopta el PEI', 'guia': 'rector',
        'escenas': [
            ('portada', {'sub': 'Ley 115 de 1994 y Decreto 1860 de 1994',
                         'narra': 'Hola. Todo colegio debe tener un Proyecto Educativo Institucional, el PEI, y un gobierno escolar. '
                                  'Veamos qué dice la ley y cómo se adopta el PEI con participación de la comunidad.'}),
            ('ideas', {'t': 'El PEI en la Ley 115', 'icono': 'banco-c-len-libro',
                       'p': ['Artículo 73: cada establecimiento elabora y pone en práctica un PEI.',
                             'Incluye principios y fines, recursos, estrategia pedagógica, reglamento y sistema de gestión.',
                             'Su fin: la formación integral del educando.'],
                       'narra': 'El artículo 73 de la Ley 115 dice que, para lograr la formación integral del educando, cada '
                                'establecimiento debe elaborar y poner en práctica un PEI, que especifique, entre otros aspectos, '
                                'los principios y fines, los recursos docentes y didácticos, la estrategia pedagógica, el '
                                'reglamento para docentes y estudiantes y el sistema de gestión.'}),
            ('ideas', {'t': 'Cómo se adopta', 'icono': 'banco-c-tec-engranajes',
                       'p': ['Formulación y deliberación: el consejo directivo convoca a los estamentos.',
                             'Adopción: el consejo directivo, en consulta con el consejo académico.',
                             'Es un proceso con participación de toda la comunidad educativa.'],
                       'narra': 'El artículo 15 del Decreto 1860 describe la adopción. Primero, la formulación y deliberación: el '
                                'consejo directivo convoca grupos donde participan en forma equitativa los diversos estamentos. '
                                'Luego, la adopción: el consejo directivo, en consulta con el consejo académico, revisa la '
                                'propuesta y la integra en un todo coherente.'}),
            ('pregunta', {'q': 'En la adopción del PEI, ¿quién revisa la propuesta en consulta con el consejo académico?',
                          'o': ['El consejo de padres.', 'El consejo directivo.', 'La secretaría de educación.',
                                'El personero estudiantil.'],
                          'r': 1,
                          'e': 'El artículo 15 del Decreto 1860 asigna esa revisión al consejo directivo, en consulta con el '
                               'consejo académico.'}),
            ('ideas', {'t': 'El gobierno escolar', 'icono': 'banco-c-esc-colegio',
                       'p': ['En los colegios del Estado: rector, consejo directivo y consejo académico.',
                             'Los representantes se eligen para períodos anuales.',
                             'Los colegios privados lo establecen en su reglamento.'],
                       'narra': 'El artículo 142 de la Ley 115 dice que el gobierno escolar de los colegios del Estado lo forman el '
                                'rector, el consejo directivo y el consejo académico. Los representantes en los órganos colegiados '
                                'se eligen para períodos anuales. Los colegios privados establecen su gobierno escolar en su '
                                'reglamento.'}),
            ('situacion', {'lugar': 'consejo directivo',
                           'ctx': 'Un colegio oficial quiere ajustar su plan de estudios para el próximo año.',
                           'd': [('docente-rural-piensa', '¿Quién estudia los ajustes al currículo?'),
                                 ('rector-explica', 'El consejo académico, con un docente por cada área o grado.')],
                           'narra': 'Veamos quién hace qué en el gobierno escolar.'}),
            ('pregunta', {'q': '¿Cómo está integrado el consejo académico, según el artículo 145 de la Ley 115?',
                          'o': ['Por el rector y dos padres de familia.',
                                'Por los directivos docentes y un docente por cada área o grado.',
                                'Por todos los docentes del colegio.', 'Por el personero y el contralor.'],
                          'r': 1,
                          'e': 'Lo convoca y preside el rector, y lo integran los directivos docentes y un docente por cada área '
                               'o grado que ofrezca la institución.'}),
            ('cierre', {'p': ['PEI: artículo 73 de la Ley 115.', 'Lo adopta el consejo directivo con el consejo académico.',
                              'Gobierno escolar: rector, consejo directivo y consejo académico.'],
                        'narra': 'Para recordar: el PEI está en el artículo 73 de la Ley 115; lo adopta el consejo directivo, en '
                                 'consulta con el académico; y el gobierno escolar lo forman el rector y los dos consejos. Ahora, '
                                 'haga el reto del tema.'}),
        ],
    },
]
