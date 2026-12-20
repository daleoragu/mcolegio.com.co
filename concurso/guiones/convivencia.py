"""Videos de pizarra: convivencia escolar (directivos docentes). Situaciones y preguntas propias, datos ficticios."""

VIDEOS = [
    {
        'seccion': 'convivencia', 'tema': 'Ruta de atención (Ley 1620)', 'titulo': 'La Ruta de Atención Integral',
        'guia': 'orientadora',
        'escenas': [
            ('portada', {'sub': 'Ley 1620 de 2013, Decreto 1965 y el comité escolar de convivencia',
                         'narra': 'Hola. La Ley 1620 de 2013 crea el Sistema Nacional de Convivencia Escolar y la Ruta de '
                                  'Atención Integral. El Decreto 1965 de 2013 la reglamenta. Veamos lo que más se pregunta.'}),
            ('ideas', {'t': 'Los cuatro componentes de la Ruta', 'icono': 'banco-c-soc-brujula',
                       'p': ['Promoción: fortalecer el buen clima escolar.',
                             'Prevención: intervenir a tiempo los riesgos.',
                             'Atención: actuar ante una situación con un protocolo.',
                             'Seguimiento: verificar y reportar lo que se hizo.'],
                       'narra': 'La Ruta tiene cuatro componentes. Promoción, para fortalecer la convivencia. Prevención, para '
                                'intervenir a tiempo los factores de riesgo. Atención, para actuar ante cada situación con su '
                                'protocolo. Y seguimiento, para verificar lo que se hizo y reportarlo en el sistema de '
                                'información unificado.'}),
            ('pregunta', {'q': '¿Cuáles son los componentes de la Ruta de Atención Integral para la Convivencia Escolar?',
                          'o': ['Denuncia, sanción y expulsión.', 'Diagnóstico, planeación y evaluación.',
                                'Prevención, castigo y reparación.', 'Promoción, prevención, atención y seguimiento.'],
                          'r': 3,
                          'e': 'El artículo 30 de la Ley 1620 define cuatro componentes: promoción, prevención, atención y '
                               'seguimiento. La Ruta tiene un enfoque formativo, no solo sancionatorio.'}),
            ('situacion', {'lugar': 'patio, en el descanso',
                           'ctx': 'Dos estudiantes de octavo se insultan una vez por un partido. No hay golpes ni lesiones.',
                           'd': [('coordinadora-preocupa', 'Se gritaron delante de todos. ¿Lo llevamos de una vez a la Policía?'),
                                 ('orientadora-explica', 'Calma: primero clasifiquemos la situación. Eso define el protocolo.')],
                           'narra': 'Veamos qué pasó en el patio durante el descanso.'}),
            ('ideas', {'t': 'Tres tipos de situaciones', 'ancho': True, 'tam': 40,
                       'p': ['Tipo I: conflicto mal manejado o hecho esporádico, sin daño al cuerpo ni a la salud.',
                             'Tipo II: agresión, acoso o ciberacoso repetido o sistemático, o con daño sin incapacidad; no es delito.',
                             'Tipo III: agresión que constituye un presunto delito.'],
                       'narra': 'El Decreto 1965, en su artículo 40, clasifica las situaciones en tres tipos. Tipo uno: '
                                'conflictos mal manejados o hechos esporádicos, sin daño al cuerpo ni a la salud. Tipo dos: '
                                'agresión, acoso o ciberacoso que no es delito, pero se repite o es sistemático, o causa daño '
                                'sin generar incapacidad. Tipo tres: agresiones que constituyen un presunto delito.'}),
            ('pregunta', {'q': 'Dos estudiantes se insultan una vez en el descanso, sin golpes ni lesiones. ¿Cómo se clasifica?',
                          'o': ['Situación tipo I.', 'Situación tipo II.', 'Situación tipo III.',
                                'No es una situación de convivencia escolar.'],
                          'r': 0,
                          'e': 'Es un conflicto esporádico, sin daño al cuerpo ni a la salud: tipo I. Su protocolo empieza por '
                               'reunir a las partes y mediar de manera pedagógica.'}),
            ('ideas', {'t': 'El comité escolar de convivencia', 'icono': 'banco-c-soc-familia',
                       'p': ['Lo preside el rector.', 'Sesiona como mínimo cada dos meses.',
                             'No sesiona sin su presidente, aunque haya quórum.'],
                       'narra': 'El comité escolar de convivencia lo preside el rector. Según el Decreto 1965, sesiona como '
                                'mínimo una vez cada dos meses, y no puede sesionar sin su presidente, aunque haya quórum.'}),
            ('pregunta', {'q': '¿Quién preside el comité escolar de convivencia?',
                          'o': ['El coordinador de convivencia.', 'El orientador escolar.', 'El rector.',
                                'El personero de los estudiantes.'],
                          'r': 2,
                          'e': 'El artículo 12 de la Ley 1620 establece que el rector preside el comité. El coordinador y el '
                               'orientador lo integran, pero no lo presiden.'}),
            ('cierre', {'p': ['Ruta: promoción, prevención, atención y seguimiento.',
                              'Primero se clasifica: tipo I, II o III.',
                              'El comité lo preside el rector y sesiona cada dos meses.'],
                        'narra': 'Para recordar: la Ruta tiene cuatro componentes; ante cualquier caso, primero se clasifica la '
                                 'situación; y el comité lo preside el rector. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'convivencia', 'tema': 'Acoso escolar', 'titulo': 'Acoso escolar y ciberacoso', 'guia': 'orientadora',
        'escenas': [
            ('portada', {'sub': 'Cómo reconocerlo y cómo actuar (Ley 1620 y Decreto 1965)',
                         'narra': 'Hola. No todo conflicto es acoso, y confundirlos lleva a responder mal. Veamos cómo '
                                  'reconocer el acoso escolar y qué hacer.'}),
            ('ideas', {'t': 'Tres señales del acoso', 'icono': 'banco-c-emo-triste',
                       'p': ['Es intencional.',
                             'Se repite en el tiempo.',
                             'Hay desequilibrio de poder: la víctima no logra defenderse.'],
                       'narra': 'La Ley 1620 describe el acoso escolar como una conducta negativa, intencional, metódica y '
                                'sistemática, en una relación de poder asimétrica, que se presenta de forma reiterada. Puede ser '
                                'física, verbal, psicológica o por medios electrónicos: eso es el ciberacoso.'}),
            ('situacion', {'lugar': 'orientación',
                           'ctx': 'Una estudiante cuenta que todos los días se burlan de ella en el chat del curso.',
                           'd': [('estudiante-mujer-preocupa', 'Ya no quiero venir. Me escriben cosas feas todos los días.'),
                                 ('orientadora-explica', 'Gracias por contarme. Te creo y vamos a protegerte.')],
                           'narra': 'Escuchemos lo que pasa en orientación.'}),
            ('ideas', {'t': 'Conflicto no es acoso', 'ancho': True,
                       'p': ['Conflicto: desacuerdo entre partes en condiciones parecidas; puede ser ocasional.',
                             'Acoso: una víctima que no logra defenderse y una agresión que se repite.',
                             'Por eso no sirve pedir que «se den la mano» de inmediato.'],
                       'narra': 'En un conflicto, las partes están en condiciones parecidas y el desacuerdo puede ser ocasional. '
                                'En el acoso hay una víctima que no logra defenderse y la agresión se repite. Por eso no sirve '
                                'pedirles que se den la mano, como si fuera un conflicto entre iguales.'}),
            ('pregunta', {'q': 'Según el Decreto 1965 de 2013, un caso de ciberacoso repetido que no constituye delito se '
                               'clasifica como situación…',
                          'o': ['tipo I.', 'tipo III.', 'tipo II.', 'que no se clasifica, porque ocurre fuera del colegio.'],
                          'r': 2,
                          'e': 'El art. 40 ubica en el tipo II la agresión, el acoso y el ciberacoso que no son delito y que se '
                               'repiten o causan daño al cuerpo o a la salud sin incapacidad.'}),
            ('ejemplo', {'t': 'Cómo actuar en una situación tipo II',
                         'p': ['Proteger a los involucrados y dejar constancia.',
                               'Informar de inmediato a las familias de todos los estudiantes involucrados.',
                               'Escuchar a las partes y definir acciones restaurativas.',
                               'Informar al comité escolar de convivencia.'],
                         'res': 'El comité hace análisis y seguimiento del caso',
                         'narra': 'El artículo 43 del Decreto 1965 fija el protocolo mínimo: si hay daño, atención en salud; '
                                  'medidas de protección; informar de inmediato a las familias; espacios para que las partes '
                                  'expongan lo ocurrido; acciones restaurativas; y el presidente del comité informa al comité '
                                  'escolar de convivencia, que hace el análisis y el seguimiento.'}),
            ('pregunta', {'q': 'En el descanso, un docente ve que un grupo aísla y humilla todos los días al mismo estudiante. '
                               '¿Cuál es la mejor primera respuesta?',
                          'o': ['Pedirles que se den la mano y olvidar el asunto.',
                                'Cambiar de salón al estudiante agredido como única medida.',
                                'Esperar a que la familia presente una queja formal.',
                                'Proteger al estudiante, escucharlo y activar el protocolo del manual de convivencia.'],
                          'r': 3, 'situacional': True,
                          'e': 'Primero se protege a la víctima y se activa el protocolo. Darse la mano lo trata como un '
                               'conflicto entre iguales, y cambiarla de salón como única medida la castiga a ella.'}),
            ('pregunta', {'q': 'En el acoso escolar, ¿por qué conviene trabajar con los espectadores del grupo?',
                          'o': ['Porque su silencio o sus risas sostienen el acoso, y su apoyo puede frenarlo.',
                                'Porque deben recibir la misma sanción que el agresor.',
                                'Porque así se evita informar a las familias.',
                                'Porque el acoso es un conflicto entre iguales.'],
                          'r': 0,
                          'e': 'Los espectadores pueden sostener el acoso con su silencio o frenarlo con su apoyo. Por eso el '
                               'trabajo con el grupo es parte de la respuesta.'}),
            ('cierre', {'p': ['Acoso: intencional, repetido y con desequilibrio de poder.',
                              'Ciberacoso repetido sin delito: situación tipo II.',
                              'Proteger, informar, restaurar y hacer seguimiento.'],
                        'narra': 'Para recordar: el acoso es intencional, se repite y hay desequilibrio de poder; el ciberacoso '
                                 'repetido que no es delito es una situación tipo II; y la respuesta es proteger, informar, '
                                 'restaurar y hacer seguimiento. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'convivencia', 'tema': 'Debido proceso', 'titulo': 'Debido proceso en el colegio', 'guia': 'coordinadora',
        'escenas': [
            ('portada', {'sub': 'Garantías mínimas antes de decidir una sanción',
                         'narra': 'Hola. Cuando un estudiante comete una falta, la prisa puede llevar a decisiones injustas. El '
                                  'debido proceso protege a todos. Veamos sus garantías mínimas.'}),
            ('ideas', {'t': 'Un derecho fundamental', 'icono': 'banco-c-soc-balanza',
                       'p': ['Art. 29 de la Constitución: aplica a toda clase de actuaciones.',
                             'También en los procesos disciplinarios del colegio.',
                             'La falta y la sanción deben estar antes en el manual.'],
                       'narra': 'El artículo 29 de la Constitución dice que el debido proceso se aplica a toda clase de '
                                'actuaciones judiciales y administrativas. La Corte Constitucional lo ha aplicado a los procesos '
                                'disciplinarios en los colegios. Por eso, la falta y la sanción deben estar establecidas antes en '
                                'el manual de convivencia.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'Un estudiante rompió un vidrio en el descanso. Un docente quiere que lo suspendan hoy mismo.',
                           'd': [('docente-matematicas-preocupa', '¡Que lo suspendan hoy mismo! No hay nada que hablar.'),
                                 ('coordinadora-explica', 'Primero lo escuchamos y seguimos el manual. Así la decisión será justa.')],
                           'narra': 'Veamos esta situación en coordinación.'}),
            ('ideas', {'t': 'Garantías mínimas', 'ancho': True,
                       'p': ['Falta y sanción previamente establecidas en el manual.',
                             'Comunicar los hechos al estudiante y a su familia.',
                             'Escuchar sus descargos y recibir sus pruebas.',
                             'Decidir de forma motivada y proporcional, y permitir recursos.'],
                       'narra': 'Las garantías mínimas son: que la falta y la sanción estén previamente en el manual; comunicar '
                                'formalmente los hechos al estudiante y a su familia; escuchar sus descargos y recibir sus '
                                'pruebas; decidir de forma motivada y proporcional; y permitir los recursos que prevea el manual.'}),
            ('pregunta', {'q': 'Un coordinador suspende a un estudiante el mismo día, sin escucharlo y por una conducta que no está '
                               'en el manual. ¿Qué ocurre?',
                          'o': ['La sanción es válida porque la conducta fue grave.',
                                'Se vulnera el debido proceso, aunque la conducta haya sido grave.',
                                'Es válida si la familia firma después.',
                                'Es válida porque el coordinador tiene autonomía.'],
                          'r': 1, 'situacional': True,
                          'e': 'Sin escuchar al estudiante y sin una falta prevista en el manual, se vulnera el debido proceso. '
                               'La gravedad de la conducta no reemplaza las garantías.'}),
            ('ejemplo', {'t': 'Proporcional y formativa',
                         'p': ['Considere la edad del estudiante y su historia.',
                               'Tenga en cuenta atenuantes y agravantes.',
                               'Prefiera medidas pedagógicas y de reparación del daño.'],
                         'res': 'La sanción debe ser proporcional a la falta',
                         'narra': 'Al decidir, considere la edad del estudiante, su historia, y las circunstancias atenuantes y '
                                  'agravantes. Prefiera medidas pedagógicas y de reparación del daño. La sanción debe ser '
                                  'proporcional a la falta y tener carácter formativo.'}),
            ('pregunta', {'q': 'En un proceso disciplinario escolar, la decisión final debe ser…',
                          'o': ['motivada y proporcional a la falta.', 'tomada por votación del curso.',
                                'igual para todos, sin importar las circunstancias.', 'secreta, para proteger al colegio.'],
                          'r': 0,
                          'e': 'La decisión se explica (es motivada) y guarda proporción con la falta, teniendo en cuenta '
                               'atenuantes y agravantes. Tratar igual casos distintos no es justo.'}),
            ('pregunta', {'q': '¿Cuál de estas disposiciones de un manual de convivencia NO sería válida?',
                          'o': ['Pedir que el estudiante presente sus descargos.', 'Informar a la familia de los hechos.',
                                'Permitir apelar la decisión.', 'Sancionar a una estudiante por estar embarazada.'],
                          'r': 3,
                          'e': 'El manual no puede ir contra la Constitución ni la ley: sancionar a una estudiante por estar '
                               'embarazada es discriminatorio. Las otras tres son garantías del debido proceso.'}),
            ('cierre', {'p': ['El debido proceso también aplica en el colegio.',
                              'Manual previo, descargos, decisión motivada y recursos.',
                              'Sanción proporcional, formativa y respetuosa de la dignidad.'],
                        'narra': 'Para recordar: el debido proceso también aplica en el colegio; exige un manual previo, '
                                 'descargos, decisión motivada y recursos; y la sanción debe ser proporcional, formativa y '
                                 'respetuosa de la dignidad. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'convivencia', 'tema': 'Manual de convivencia', 'titulo': 'El manual de convivencia', 'guia': 'orientadora',
        'escenas': [
            ('portada', {'sub': 'Qué incluye, cómo se construye y cuáles son sus límites',
                         'narra': 'Hola. El manual de convivencia es la carta de navegación de la vida diaria del colegio. Veamos '
                                  'qué debe incluir, cómo se construye y hasta dónde puede llegar.'}),
            ('ideas', {'t': 'Qué es', 'icono': 'banco-c-len-pergamino',
                       'p': ['Ley 115, art. 87: define derechos y obligaciones de los estudiantes.',
                             'Al firmar la matrícula, familias y estudiantes lo aceptan.',
                             'Lo adopta el consejo directivo (Decreto 1860, art. 23).'],
                       'narra': 'El artículo 87 de la Ley 115 dice que cada establecimiento tendrá un reglamento o manual de '
                                'convivencia, que define los derechos y obligaciones de los estudiantes, y que al firmar la '
                                'matrícula se acepta. Lo adopta el consejo directivo, según el artículo 23 del Decreto 1860.'}),
            ('situacion', {'lugar': 'consejo directivo',
                           'ctx': 'Proponen agregar al manual una norma que prohíba matricular estudiantes con tatuajes.',
                           'd': [('padre-piensa', 'Si la mayoría vota a favor, ¿se puede incluir en el manual?'),
                                 ('orientadora-explica', 'No: el manual no puede ir contra derechos fundamentales, aunque se vote.')],
                           'narra': 'Veamos esta discusión en el consejo directivo.'}),
            ('ideas', {'t': 'Qué debe incluir', 'ancho': True,
                       'p': ['Derechos y deberes de estudiantes, docentes y familias.',
                             'La ruta de atención integral y sus protocolos (Ley 1620, art. 21).',
                             'Procedimientos con debido proceso y medidas pedagógicas.',
                             'Mecanismos de participación y de conciliación.'],
                       'narra': 'El manual incluye los derechos y deberes de la comunidad; la ruta de atención integral y los '
                                'protocolos, como exige el artículo 21 de la Ley 1620; los procedimientos con debido proceso y las '
                                'medidas pedagógicas; y los mecanismos de participación y conciliación.'}),
            ('pregunta', {'q': '¿Qué órgano del gobierno escolar adopta el manual de convivencia?',
                          'o': ['El consejo académico.', 'El comité escolar de convivencia.', 'El consejo directivo.',
                                'El consejo de padres.'],
                          'r': 2,
                          'e': 'El art. 23 del Decreto 1860 incluye entre las funciones del consejo directivo adoptar el manual '
                               'de convivencia y el reglamento de la institución.'}),
            ('ejemplo', {'t': 'Construirlo con todos',
                         'p': ['Mesas de trabajo con estudiantes, familias, docentes y directivos.',
                               'Revisión de la ruta y los protocolos de la Ley 1620.',
                               'Adopción en el consejo directivo y difusión a toda la comunidad.'],
                         'res': 'Participativo, actualizado y conocido por todos',
                         'narra': 'La Ley 1620 dice que el manual es una herramienta construida, evaluada y ajustada por la '
                                  'comunidad educativa, con participación activa de estudiantes y familias. Se adopta en el '
                                  'consejo directivo y se da a conocer a todos.'}),
            ('pregunta', {'q': 'Un consejo directivo quiere incluir en el manual la prohibición de matricular estudiantes con '
                               'tatuajes. ¿Qué es lo correcto?',
                          'o': ['Incluirla si la mayoría vota a favor.', 'Incluirla solo para bachillerato.',
                                'Incluirla si las familias firman la matrícula.',
                                'No incluirla, porque vulnera derechos fundamentales.'],
                          'r': 3, 'situacional': True,
                          'e': 'El manual está por debajo de la Constitución y la ley: no puede negar el derecho a la educación '
                               'por la apariencia. Ni el voto ni la firma de la matrícula lo hacen válido.'}),
            ('pregunta', {'q': 'Según el art. 21 de la Ley 1620 de 2013, ¿qué debe incluir el manual de convivencia?',
                          'o': ['La ruta de atención integral y los protocolos de la ley.', 'Solo la lista de sanciones.',
                                'El horario de los docentes.', 'El presupuesto del colegio.'],
                          'r': 0,
                          'e': 'El art. 21 dice que el manual de convivencia deberá incluir la ruta de atención integral y los '
                               'protocolos de que trata la ley.'}),
            ('cierre', {'p': ['Hace parte del PEI y lo adopta el consejo directivo.',
                              'Incluye la ruta de atención y sus protocolos.',
                              'No puede vulnerar derechos fundamentales.'],
                        'narra': 'Para recordar: el manual hace parte del PEI y lo adopta el consejo directivo; incluye la ruta '
                                 'de atención y sus protocolos; y no puede vulnerar derechos fundamentales. Ahora, haga el reto '
                                 'del tema.'}),
        ],
    },
    {
        'seccion': 'convivencia', 'tema': 'Enfoque restaurativo', 'titulo': 'Prácticas restaurativas', 'guia': 'orientadora',
        'escenas': [
            ('portada', {'sub': 'Reparar el daño, no solo castigar',
                         'narra': 'Hola. Cuando algo sale mal en la convivencia, el castigo solo rara vez enseña. El enfoque '
                                  'restaurativo propone otra pregunta. Veámosla.'}),
            ('ideas', {'t': 'Otra pregunta', 'icono': 'banco-c-len-globo-dialogo',
                       'p': ['¿Qué daño se causó y a quién?',
                             '¿Cómo se repara?',
                             'En lugar de solo: ¿qué norma se violó y qué castigo corresponde?'],
                       'narra': 'El enfoque restaurativo pregunta qué daño se causó, a quién, y cómo se repara, en lugar de '
                                'preguntar solo qué norma se violó y qué castigo corresponde.'}),
            ('situacion', {'lugar': 'pasillo',
                           'ctx': 'Un estudiante rayó la cartelera que preparó otro curso.',
                           'd': [('estudiante-hombre-preocupa', 'Fue una broma. ¿Me van a anotar en el observador?'),
                                 ('orientadora-explica', 'Primero hablemos con ese curso: escuchemos cómo se sintieron y veamos cómo reparar.')],
                           'narra': 'Veamos esta situación en el pasillo.'}),
            ('ideas', {'t': 'Preguntas restaurativas', 'ancho': True,
                       'p': ['¿Qué pasó?',
                             '¿Qué estabas pensando en ese momento?',
                             '¿A quién afectó lo que hiciste y de qué manera?',
                             '¿Qué necesitas hacer para reparar el daño?'],
                       'narra': 'Estas son las preguntas restaurativas: qué pasó; qué estabas pensando en ese momento; a quién '
                                'afectó lo que hiciste y de qué manera; y qué necesitas hacer para reparar el daño.'}),
            ('pregunta', {'q': 'Un estudiante rayó la cartelera de otro curso. ¿Cuál es una respuesta restaurativa?',
                          'o': ['Anotarlo en el observador y no hablar más del tema.', 'Suspenderlo un día.',
                                'Que escuche al curso afectado y acuerde ayudar a rehacer la cartelera.',
                                'Pedirle que escriba cien veces «no debo rayar».'],
                          'r': 2, 'situacional': True,
                          'e': 'La respuesta restaurativa reconoce el daño, escucha a los afectados y acuerda una reparación '
                               'concreta. Las otras opciones castigan, pero no reparan.'}),
            ('ejemplo', {'t': 'Prácticas restaurativas',
                         'p': ['Círculos de diálogo, para prevenir y para resolver.',
                               'Mediación escolar, también entre pares.',
                               'Acuerdos de reparación concretos, verificables y con seguimiento.'],
                         'res': 'Acuerdos que se cumplen y se revisan',
                         'narra': 'Las prácticas más usadas son los círculos de diálogo, la mediación escolar, también entre '
                                  'pares, y los acuerdos de reparación, que deben ser concretos, verificables y con seguimiento.'}),
            ('pregunta', {'q': 'En un caso de acoso escolar, ¿por qué no se pone a la víctima a negociar directamente con el '
                               'agresor?',
                          'o': ['Porque hay desequilibrio de poder: primero se protege y se aplica el protocolo.',
                                'Porque la mediación está prohibida en los colegios.',
                                'Porque el agresor siempre debe ser expulsado.',
                                'Porque la víctima no tiene nada que decir.'],
                          'r': 0,
                          'e': 'La mediación supone condiciones parecidas entre las partes. En el acoso hay desequilibrio de '
                               'poder: primero se protege a la víctima y se aplica el protocolo.'}),
            ('pregunta', {'q': '¿Cuál de estos es un buen acuerdo de reparación?',
                          'o': ['«Me voy a portar bien».', '«No vuelvo a hacerlo nunca».', '«Pido perdón y ya».',
                                '«Esta semana ayudo a rehacer la cartelera y el viernes lo revisamos con orientación».'],
                          'r': 3,
                          'e': 'Un buen acuerdo es concreto, verificable y tiene seguimiento. Las otras opciones son promesas '
                               'generales que no se pueden comprobar.'}),
            ('cierre', {'p': ['Pregunte qué daño se causó y cómo se repara.',
                              'Círculos, mediación y acuerdos con seguimiento.',
                              'En acoso, primero proteger: no se negocia con la víctima.'],
                        'narra': 'Para recordar: pregunte qué daño se causó y cómo se repara; use círculos, mediación y acuerdos '
                                 'con seguimiento; y en el acoso, primero proteja. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'convivencia', 'tema': 'Prevención', 'titulo': 'Promoción y prevención', 'guia': 'orientadora',
        'escenas': [
            ('portada', {'sub': 'Actuar antes de que pase: clima escolar y riesgos (Ley 1620)',
                         'narra': 'Hola. La convivencia no se trabaja solo cuando hay una pelea. Veamos los componentes de la '
                                  'ruta que actúan antes de que ocurra un caso.'}),
            ('ideas', {'t': 'Los cuatro componentes de la ruta', 'ancho': True,
                       'p': ['Promoción: competencias ciudadanas y buen clima escolar.',
                             'Prevención: intervenir a tiempo sobre los riesgos.',
                             'Atención: actuar ante los casos.',
                             'Seguimiento: reportar y revisar cada caso.'],
                       'narra': 'El artículo 30 de la Ley 1620 de 2013 organiza la ruta en cuatro componentes: promoción, '
                                'prevención, atención y seguimiento. Hoy nos centramos en los dos primeros.'}),
            ('ideas', {'t': 'Promoción y prevención', 'icono': 'banco-c-tec-bombillo',
                       'p': ['Promoción: para todos; fortalece la convivencia.',
                             'Prevención: sobre riesgos identificados.',
                             'Las dos son parte de la ruta, no solo la sanción.'],
                       'narra': 'La promoción es para todos: desarrolla competencias y mejora el clima escolar. La prevención '
                                'actúa sobre riesgos ya identificados, antes de que se vuelvan patrones. Las dos son parte de '
                                'la ruta, tanto como la atención.'}),
            ('situacion', {'lugar': 'orientación',
                           'ctx': 'El comité escolar de convivencia revisa los reportes del semestre.',
                           'd': [('coordinador-piensa', 'Casi todos los conflictos de séptimo pasan en el descanso.'),
                                 ('orientadora-explica', 'Ahí está el riesgo: planeemos acciones con ese curso antes de que crezca.')],
                           'narra': 'Veamos cómo los reportes ayudan a prevenir.'}),
            ('pregunta', {'q': 'El comité detecta que los conflictos de un curso se concentran en el descanso y diseña acciones '
                               'con ese curso para que no se repitan. ¿A qué componente de la ruta corresponde?',
                          'o': ['Atención.', 'Prevención.', 'Seguimiento.', 'Sanción.'],
                          'r': 1,
                          'e': 'La prevención interviene a tiempo sobre riesgos identificados para evitar que se vuelvan '
                               'patrones. La atención actúa cuando ya ocurrió un caso.'}),
            ('ejemplo', {'t': 'Acciones de prevención',
                         'p': ['1. Identificar los riesgos según el clima escolar y el contexto.',
                               '2. Fortalecer acciones que mitiguen esas situaciones.',
                               '3. Diseñar protocolos para las situaciones más comunes.'],
                         'res': 'Decreto 1965 de 2013, art. 37',
                         'narra': 'El artículo 37 del Decreto 1965 de 2013 señala tres acciones de prevención: identificar los '
                                  'riesgos a partir del clima escolar y del contexto, fortalecer las acciones que los mitiguen '
                                  'y diseñar protocolos para atender las situaciones más comunes.'}),
            ('pregunta', {'q': '¿Cuál de estas es una acción de promoción de la convivencia?',
                          'o': ['Llamar a las familias de dos estudiantes que se golpearon.',
                                'Remitir un caso a la Policía de Infancia y Adolescencia.',
                                'Desarrollar con todos los cursos un proyecto de competencias ciudadanas.',
                                'Reportar un caso en el sistema de información.'],
                          'r': 2,
                          'e': 'La promoción fortalece la convivencia de todos sin esperar a que haya un caso. Las demás '
                               'opciones responden a casos ya ocurridos o los reportan.'}),
            ('pregunta', {'q': 'En un colegio solo se habla de convivencia cuando hay una pelea, y siempre para sancionar. ¿Qué '
                               'le recomendaría al comité escolar de convivencia?',
                          'o': ['Incluir acciones de promoción y prevención, como identificar riesgos y mejorar el clima.',
                                'Aumentar las sanciones para que sirvan de ejemplo.',
                                'Dejar la convivencia en manos de cada docente.',
                                'Esperar a que haya más casos para justificar un proyecto.'],
                          'r': 0, 'situacional': True,
                          'e': 'La ruta no es solo atender y sancionar: la promoción y la prevención actúan antes de que '
                               'pase. Sanciones más fuertes no cambian las causas.'}),
            ('cierre', {'p': ['Promoción: para todos, clima y competencias.',
                              'Prevención: sobre riesgos identificados.',
                              'Los reportes muestran dónde actuar.'],
                        'narra': 'Para recordar: la promoción es para todos; la prevención actúa sobre riesgos identificados; '
                                 'y los reportes muestran dónde y cuándo actuar. Ahora, haga el reto del tema.'}),
        ],
    },
]
