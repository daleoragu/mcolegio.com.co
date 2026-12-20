"""Videos de pizarra: normatividad educativa. Situaciones y preguntas propias, datos ficticios."""

VIDEOS = [
    {
        'seccion': 'normativa', 'tema': 'Estatutos docentes', 'titulo': 'El Decreto 1278 para el docente',
        'guia': 'coordinadora',
        'escenas': [
            ('portada', {'sub': 'Período de prueba, evaluación de desempeño y escalafón',
                         'narra': 'Bienvenido. Quien gane el concurso entra al Estatuto de Profesionalización Docente, el '
                                  'Decreto 1278 de 2002. Veamos el período de prueba, las evaluaciones y el escalafón.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'Un docente que acaba de posesionarse pregunta por su período de prueba.',
                           'd': [('docente-matematicas-piensa', 'Me posesioné en agosto. ¿Cuándo me evalúan el período de prueba?'),
                                 ('coordinadora-explica', 'Al terminar el año escolar, si ya cumplió al menos cuatro meses en el cargo.')],
                           'narra': 'Empecemos con una pregunta muy común en la coordinación.'}),
            ('ideas', {'t': 'El período de prueba', 'icono': 'banco-c-esc-reloj',
                       'p': ['Va hasta el fin del año escolar, con al menos 4 meses en el cargo.',
                             'Se aprueba con 60 % o más.',
                             'El profesional no licenciado acredita formación en pedagogía.'],
                       'narra': 'El período de prueba va hasta el final del año escolar, siempre que se hayan cumplido al '
                                'menos cuatro meses en el cargo. Se aprueba con el sesenta por ciento o más; con menos, el '
                                'docente es retirado del servicio. Y el profesional que no es licenciado debe acreditar un '
                                'posgrado en educación o un programa de pedagogía.'}),
            ('pregunta', {'q': '¿Qué puntaje mínimo se necesita para superar el período de prueba?',
                          'o': ['50 %', '60 %', '70 %', '80 %'],
                          'r': 1,
                          'e': 'El período de prueba se supera con 60 % o más. El 80 % aparece en otra regla: el puntaje de '
                               'la evaluación de competencias para ser candidato a ascenso.'}),
            ('ideas', {'t': 'Las evaluaciones', 'icono': 'banco-c-len-cuaderno',
                       'p': ['De período de prueba.',
                             'Ordinaria anual de desempeño: la hace el rector o director.',
                             'De competencias: para ascender o reubicarse.'],
                       'narra': 'El decreto prevé tres evaluaciones: la de período de prueba; la ordinaria anual de desempeño, '
                                'que hace el rector o director al cierre del año escolar; y la de competencias, que sirve para '
                                'ascender en el escalafón o reubicarse de nivel. Con menos del sesenta por ciento en desempeño '
                                'dos años seguidos, el docente sale del escalafón.'}),
            ('pregunta', {'q': '¿Quién realiza la evaluación anual de desempeño del docente de aula?',
                          'o': ['El rector o director del establecimiento.', 'La secretaría de educación.',
                                'La Comisión Nacional del Servicio Civil.', 'El consejo académico.'],
                          'r': 0,
                          'e': 'La evaluación ordinaria anual de desempeño la hace el rector o director, al cierre del año '
                               'escolar. La CNSC adelanta el concurso, no la evaluación anual.'}),
            ('ideas', {'t': 'El escalafón del 1278', 'icono': 'banco-c-dep-medalla',
                       'p': ['Tres grados, según la formación académica.',
                             'Cuatro niveles salariales en cada grado: A, B, C y D.',
                             'El viejo Decreto 2277 tenía 14 grados.'],
                       'narra': 'El escalafón del Decreto 1278 tiene tres grados, según la formación académica, y cuatro '
                                'niveles salariales en cada grado: A, B, C y D. No lo confunda con el Decreto 2277 de 1979, '
                                'el estatuto anterior, que tenía catorce grados.'}),
            ('pregunta', {'q': '¿Cómo está organizado el escalafón del Decreto 1278 de 2002?',
                          'o': ['En 14 grados.', 'En 2 grados y 3 niveles.', 'En 4 grados y 3 niveles.',
                                'En 3 grados y 4 niveles salariales (A, B, C y D).'],
                          'r': 3,
                          'e': 'Son 3 grados por formación y 4 niveles salariales en cada uno. Los 14 grados corresponden al '
                               'Decreto 2277 de 1979.'}),
            ('cierre', {'p': ['Período de prueba: se aprueba con 60 %.',
                              'Evaluación anual de desempeño: la hace el rector o director.',
                              'Escalafón: 3 grados y 4 niveles (A a D).'],
                        'narra': 'Para recordar: el período de prueba se aprueba con el sesenta por ciento; la evaluación anual '
                                 'de desempeño la hace el rector o director; y el escalafón tiene tres grados y cuatro niveles. '
                                 'Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'normativa', 'tema': 'Constitución y Ley 115', 'titulo': 'La Constitución en el colegio', 'guia': 'coordinadora',
        'escenas': [
            ('portada', {'sub': 'Artículos 44, 67 y 68 en situaciones de todos los días',
                         'narra': 'Hola. Tres artículos de la Constitución aparecen una y otra vez en el concurso y en la vida '
                                  'del colegio: el 44, el 67 y el 68. Veamos qué dicen y cómo se aplican.'}),
            ('ideas', {'t': 'Artículo 67 en tres frases', 'icono': 'banco-c-soc-balanza',
                       'p': ['La educación es un derecho de la persona y un servicio público con función social.',
                             'Obligatoria entre los 5 y los 15 años: mínimo un año de preescolar y nueve de básica.',
                             'Gratuita en las instituciones del Estado.'],
                       'narra': 'El artículo 67 dice que la educación es un derecho de la persona y un servicio público que '
                                'tiene una función social. Es obligatoria entre los cinco y los quince años, y comprende como '
                                'mínimo un año de preescolar y nueve de educación básica. Y es gratuita en las instituciones del '
                                'Estado, sin perjuicio del cobro de derechos académicos a quienes puedan sufragarlos.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'Un padre pide que su hijo no reciba la clase de educación religiosa por sus creencias.',
                           'd': [('padre-explica', 'Respeto la clase, pero no queremos que nuestro hijo la reciba.'),
                                 ('coordinadora-explica', 'Está en su derecho: en los colegios del Estado nadie puede ser obligado a recibirla.')],
                           'narra': 'Veamos esta conversación en coordinación.'}),
            ('pregunta', {'q': 'Según el artículo 67 de la Constitución, la educación obligatoria comprende como mínimo…',
                          'o': ['un año de preescolar y nueve de educación básica.',
                                'tres años de preescolar y cinco de básica primaria.',
                                'nueve años de básica y dos de media.',
                                'once grados, de primero a undécimo.'],
                          'r': 0,
                          'e': 'El art. 67 dice que la educación es obligatoria entre los 5 y los 15 años y comprende, como '
                               'mínimo, un año de preescolar y nueve de educación básica.'}),
            ('ideas', {'t': 'Artículo 68: libertad y participación', 'icono': 'banco-c-esc-colegio',
                       'p': ['Los padres pueden escoger el tipo de educación para sus hijos menores.',
                             'En los colegios del Estado nadie puede ser obligado a recibir educación religiosa.',
                             'La comunidad educativa participa en la dirección del colegio.'],
                       'narra': 'El artículo 68 dice que los padres tienen derecho a escoger el tipo de educación para sus hijos '
                                'menores, y que en los establecimientos del Estado ninguna persona puede ser obligada a recibir '
                                'educación religiosa. También dice que la comunidad educativa participa en la dirección de las '
                                'instituciones.'}),
            ('pregunta', {'q': 'En un colegio oficial, ¿qué dice la Constitución sobre la educación religiosa?',
                          'o': ['Es obligatoria para todos los estudiantes.', 'Solo pueden recibirla los mayores de 15 años.',
                                'Nadie puede ser obligado a recibirla.', 'Está prohibido enseñarla.'],
                          'r': 2,
                          'e': 'El art. 68 dice que en los establecimientos del Estado ninguna persona podrá ser obligada a '
                               'recibir educación religiosa. No la prohíbe: protege la libertad de cada familia.'}),
            ('ideas', {'t': 'Artículo 44: los niños primero', 'icono': 'banco-c-soc-familia',
                       'p': ['Los derechos de los niños prevalecen sobre los de los demás.',
                             'La familia, la sociedad y el Estado deben asistirlos y protegerlos.',
                             'Cualquier persona puede exigir que se cumplan.'],
                       'narra': 'El artículo 44 enumera los derechos fundamentales de los niños, entre ellos la educación, y dice '
                                'que la familia, la sociedad y el Estado tienen la obligación de asistirlos y protegerlos. '
                                'Cualquier persona puede exigir su cumplimiento. Y cierra con una regla clave: los derechos de '
                                'los niños prevalecen sobre los derechos de los demás.'}),
            ('pregunta', {'q': 'Un acudiente se opone a una medida que protege la integridad de un estudiante porque le resulta '
                               'incómoda. ¿Qué principio constitucional orienta la decisión del colegio?',
                          'o': ['La autonomía de las familias está por encima de todo.',
                                'La prevalencia de los derechos de los niños sobre los de los demás (art. 44).',
                                'La gratuidad de la educación (art. 67).',
                                'La libertad de enseñanza (art. 27).'],
                          'r': 1, 'situacional': True,
                          'e': 'El art. 44 dice que los derechos de los niños prevalecen sobre los derechos de los demás. La '
                               'comodidad de un adulto no está por encima de la integridad de un estudiante.'}),
            ('cierre', {'p': ['Art. 67: obligatoria de 5 a 15 años y gratuita en colegios del Estado.',
                              'Art. 68: nadie puede ser obligado a recibir educación religiosa.',
                              'Art. 44: los derechos de los niños prevalecen.'],
                        'narra': 'Para recordar: el artículo 67 hace la educación obligatoria de los cinco a los quince años y '
                                 'gratuita en los colegios del Estado; el 68 protege la libertad frente a la educación religiosa; '
                                 'y el 44 dice que los derechos de los niños prevalecen. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'normativa', 'tema': 'Infancia y adolescencia (Ley 1098)', 'titulo': 'Código de Infancia y Adolescencia',
        'guia': 'orientadora',
        'escenas': [
            ('portada', {'sub': 'Lo que la Ley 1098 de 2006 le pide al colegio',
                         'narra': 'Hola. La Ley 1098 de 2006, el Código de Infancia y Adolescencia, le asigna al colegio '
                                  'obligaciones muy concretas. Veamos las que más aparecen en el concurso.'}),
            ('ideas', {'t': '¿A quién protege?', 'icono': 'banco-c-soc-familia',
                       'p': ['A todas las personas menores de 18 años (art. 3).',
                             'Niño o niña: de 0 a 12 años. Adolescente: de 12 a 18.',
                             'Si hay duda sobre la edad, se presume la inferior.'],
                       'narra': 'El artículo 3 dice que son titulares de derechos todas las personas menores de dieciocho años. '
                                'Niño o niña es la persona entre cero y doce años, y adolescente, entre doce y dieciocho. Si hay '
                                'duda sobre la edad, se presume la edad inferior.'}),
            ('situacion', {'lugar': 'salón de clase',
                           'ctx': 'Una docente nota que un estudiante llega a menudo con moretones y evita hablar de su casa.',
                           'd': [('docente-rural-preocupa', 'No quiero tener problemas con la familia. Mejor espero.'),
                                 ('orientadora-explica', 'No podemos esperar: activemos la ruta y reportemos a las autoridades.')],
                           'narra': 'Veamos esta conversación entre una docente y la orientadora.'}),
            ('ideas', {'t': 'Obligaciones del colegio', 'ancho': True,
                       'p': ['Art. 42: acceso, permanencia, calidad, dignidad y no discriminación.',
                             'Art. 43: garantizar la dignidad, la vida y la integridad física y moral.',
                             'Art. 44: detectar y reportar el maltrato y el abuso.',
                             'Art. 45: prohibidas las sanciones que maltraten o humillen.'],
                       'narra': 'El artículo 42 fija obligaciones especiales: facilitar el acceso y garantizar la permanencia, '
                                'una educación de calidad, respetar la dignidad y evitar toda discriminación. El 43 es la '
                                'obligación ética fundamental: garantizar la dignidad, la vida y la integridad física y moral. El '
                                '44 pide detectar y reportar el maltrato y el abuso. Y el 45 prohíbe las sanciones que maltraten '
                                'o afecten la dignidad, también en el manual de convivencia.'}),
            ('pregunta', {'q': 'Una docente detecta señales de maltrato en un estudiante. Según el art. 44 de la Ley 1098, ¿qué '
                               'corresponde?',
                          'o': ['Esperar a tener pruebas completas antes de decir algo.',
                                'Hablar solo con la familia y dejar el asunto ahí.',
                                'Reportar la situación a las autoridades competentes, por la ruta del colegio.',
                                'Pedirle al estudiante que no se lo cuente a nadie.'],
                          'r': 2, 'situacional': True,
                          'e': 'El art. 44, num. 9, pide reportar a las autoridades competentes el abuso o el maltrato '
                               'detectados. No hace falta tener pruebas completas: el colegio detecta y reporta.'}),
            ('pregunta', {'q': 'Según la Ley 1098 de 2006, ¿quién es adolescente?',
                          'o': ['La persona entre 12 y 18 años.', 'La persona entre 14 y 18 años.',
                                'La persona entre 10 y 16 años.', 'Toda persona menor de 14 años.'],
                          'r': 0,
                          'e': 'El art. 3 define al niño o niña entre 0 y 12 años y al adolescente entre 12 y 18 años.'}),
            ('pregunta', {'q': 'Un manual de convivencia incluye como sanción dejar al estudiante de pie frente al curso durante '
                               'toda la clase. ¿Qué dice la Ley 1098?',
                          'o': ['Es válida si la familia la aprueba.', 'Es válida si está escrita en el manual.',
                                'Es válida solo para faltas graves.', 'Está prohibida, porque afecta la dignidad (art. 45).'],
                          'r': 3,
                          'e': 'El art. 45 prohíbe las sanciones que conlleven maltrato físico o psicológico o afecten la '
                               'dignidad, y prohíbe incluirlas en los manuales de convivencia.'}),
            ('cierre', {'p': ['Protege a menores de 18: niños hasta 12, adolescentes de 12 a 18.',
                              'Detectar y reportar el maltrato es obligación (art. 44).',
                              'Ninguna sanción puede maltratar ni humillar (art. 45).'],
                        'narra': 'Para recordar: la ley protege a los menores de dieciocho años; detectar y reportar el maltrato es '
                                 'una obligación; y ninguna sanción puede maltratar ni humillar. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'normativa', 'tema': 'Ley 715 y Decreto 1075', 'titulo': 'Ley 715: las funciones del rector',
        'guia': 'coordinadora',
        'escenas': [
            ('portada', {'sub': 'El artículo 10 de la Ley 715 de 2001',
                         'narra': 'Hola. La Ley 715 de 2001 aparece en casi todas las pruebas de directivos. Veamos las '
                                  'funciones del rector que fija su artículo 10.'}),
            ('ideas', {'t': 'La Ley 715 en pocas palabras', 'icono': 'banco-c-soc-balanza',
                       'p': ['Distribuye competencias entre la Nación y las entidades territoriales.',
                             'Regula el Sistema General de Participaciones (SGP).',
                             'El art. 10 fija las funciones de rectores y directores.'],
                       'narra': 'La Ley 715 distribuye competencias entre la Nación y las entidades territoriales, y regula los '
                                'recursos del Sistema General de Participaciones. Su artículo 10 fija las funciones de los '
                                'rectores y directores de las instituciones públicas.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'Un docente pregunta quién decide la asignación académica del próximo año.',
                           'd': [('docente-matematicas-piensa', '¿La asignación académica la decide la coordinación o la secretaría?'),
                                 ('coordinadora-explica', 'La distribuye el rector, según el artículo 10 de la Ley 715.')],
                           'narra': 'Una pregunta frecuente en la sala de profesores.'}),
            ('ideas', {'t': 'Funciones del rector (art. 10)', 'ancho': True,
                       'p': ['Dirigir la preparación del PEI con la comunidad (10.1).',
                             'Presidir el consejo directivo y el consejo académico (10.2).',
                             'Distribuir las asignaciones académicas (10.9).',
                             'Evaluar cada año el desempeño del personal a su cargo (10.10).'],
                       'narra': 'Entre sus funciones están: dirigir la preparación del PEI con la comunidad; presidir el consejo '
                                'directivo y el consejo académico; distribuir las asignaciones académicas; y realizar la evaluación '
                                'anual del desempeño de los docentes, directivos docentes y administrativos a su cargo.'}),
            ('pregunta', {'q': '¿Quién preside el consejo académico de una institución educativa oficial?',
                          'o': ['El coordinador académico.', 'El rector.', 'El docente más antiguo.', 'El jefe de área.'],
                          'r': 1,
                          'e': 'El art. 10.2 de la Ley 715 asigna al rector presidir el consejo directivo y el consejo '
                               'académico, y coordinar los órganos del gobierno escolar.'}),
            ('ideas', {'t': 'Más funciones del rector', 'ancho': True,
                       'p': ['Rendir informe al consejo directivo al menos cada seis meses (10.15).',
                             'Administrar el Fondo de Servicios Educativos (10.16).',
                             'Publicar cada semestre los horarios y la carga de cada docente (10.17).'],
                       'narra': 'El rector también rinde un informe al consejo directivo al menos cada seis meses; administra el '
                                'Fondo de Servicios Educativos; y publica una vez al semestre los horarios y la carga docente, '
                                'comunicándolos por escrito a las familias.'}),
            ('pregunta', {'q': 'Según la Ley 715, ¿cada cuánto debe el rector rendir un informe al consejo directivo?',
                          'o': ['Cada mes.', 'Cada año.', 'Al menos cada seis meses.', 'Solo cuando se lo pidan.'],
                          'r': 2,
                          'e': 'El art. 10.15 dice que el rector rinde un informe al consejo directivo de la institución al menos '
                               'cada seis meses.'}),
            ('pregunta', {'q': '¿Quién administra el Fondo de Servicios Educativos de la institución?',
                          'o': ['El tesorero de la secretaría de educación.', 'El consejo de padres.',
                                'El contador del municipio.', 'El rector.'],
                          'r': 3,
                          'e': 'El art. 10.16 asigna al rector administrar el Fondo de Servicios Educativos y los recursos que '
                               'por incentivos se le asignen.'}),
            ('cierre', {'p': ['Art. 10: las funciones del rector.',
                              'Preside los consejos, distribuye la asignación y evalúa al personal.',
                              'Informe cada seis meses y administración del FSE.'],
                        'narra': 'Para recordar: el artículo 10 fija las funciones del rector: preside los consejos, distribuye '
                                 'la asignación académica y evalúa al personal; rinde informe cada seis meses y administra el '
                                 'Fondo de Servicios Educativos. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'normativa', 'tema': 'Participación de las familias', 'titulo': 'Las familias en el gobierno escolar',
        'guia': 'coordinadora',
        'escenas': [
            ('portada', {'sub': 'Asamblea, consejo de padres y representantes (Decreto 1286 de 2005)',
                         'narra': 'Hola. Las familias tienen espacios propios de participación en el colegio. Veamos cuáles son, '
                                  'cuándo se conforman y quién puede integrarlos, según el Decreto 1286 de 2005.'}),
            ('ideas', {'t': 'Tres instancias', 'ancho': True,
                       'p': ['Asamblea general: todos los padres; mínimo dos reuniones al año.',
                             'Consejo de padres: de 1 a 3 padres por grado; mínimo tres reuniones al año.',
                             'Consejo directivo: dos representantes de los padres.'],
                       'narra': 'La asamblea general la forman todos los padres y se reúne mínimo dos veces al año, convocada por '
                                'el rector. El consejo de padres tiene de uno a tres padres por grado, según el PEI, y se reúne '
                                'mínimo tres veces al año. Y en el consejo directivo hay dos representantes de los padres.'}),
            ('situacion', {'lugar': 'rectoría',
                           'ctx': 'Empieza el año escolar y hay que conformar el consejo de padres.',
                           'd': [('madre-piensa', '¿Hay que pagar una cuota para hacer parte del consejo de padres?'),
                                 ('coordinadora-explica', 'No: no se pueden cobrar cuotas, y no se registra ante ninguna autoridad.')],
                           'narra': 'Una pregunta frecuente al inicio del año.'}),
            ('ideas', {'t': 'Plazos y requisitos', 'ancho': True,
                       'p': ['Primer mes del año escolar: el rector convoca a elegir el consejo de padres.',
                             'Primeros 30 días del año lectivo: se eligen los representantes al consejo directivo.',
                             'Los docentes del colegio no pueden representar a los padres en él.'],
                       'narra': 'Durante el primer mes del año escolar, el rector convoca a elegir el consejo de padres. Dentro de '
                                'los primeros treinta días del año lectivo, el consejo de padres elige a los dos representantes '
                                'en el consejo directivo. Y los docentes, directivos o administrativos del colegio no pueden ser '
                                'representantes de los padres en ese consejo.'}),
            ('pregunta', {'q': '¿Cuántas veces al año debe reunirse, como mínimo, el consejo de padres?',
                          'o': ['Una vez.', 'Dos veces.', 'Tres veces.', 'Cada mes.'],
                          'r': 2,
                          'e': 'El art. 6 del Decreto 1286 dice que el consejo de padres se reúne como mínimo tres veces al año. '
                               'Dos veces es el mínimo de la asamblea general.'}),
            ('pregunta', {'q': 'Una docente del colegio, que también es madre de un estudiante, quiere ser representante de los '
                               'padres en el consejo directivo. ¿Qué dice el Decreto 1286?',
                          'o': ['No puede: los docentes del colegio no pueden representar a los padres en su consejo directivo.',
                                'Puede, porque es madre de un estudiante.', 'Puede, si el rector lo autoriza.',
                                'Puede, si la asamblea vota a favor.'],
                          'r': 0, 'situacional': True,
                          'e': 'El art. 8 dice que los docentes, directivos o administrativos del establecimiento no pueden ser '
                               'representantes de los padres en el consejo directivo del colegio donde trabajan.'}),
            ('pregunta', {'q': 'Según el Decreto 1286, ¿cuántos padres por grado integran el consejo de padres?',
                          'o': ['Exactamente uno.', 'Dos.', 'Cinco.', 'De uno a tres, según el PEI.'],
                          'r': 3,
                          'e': 'El art. 5 dice que el consejo de padres tiene mínimo uno y máximo tres padres por cada grado, '
                               'según lo que establezca el PEI.'}),
            ('cierre', {'p': ['Asamblea: mínimo dos reuniones; consejo de padres: mínimo tres.',
                              'Consejo de padres sin cuotas ni registro.',
                              'Dos representantes al consejo directivo, que no trabajen en el colegio.'],
                        'narra': 'Para recordar: la asamblea se reúne mínimo dos veces y el consejo de padres mínimo tres; el '
                                 'consejo de padres no cobra cuotas ni se registra; y hay dos representantes al consejo directivo, '
                                 'que no pueden trabajar en el colegio. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'normativa', 'tema': 'Jornada y asignación académica', 'titulo': 'Jornada escolar y asignación académica',
        'guia': 'coordinador',
        'escenas': [
            ('portada', {'sub': 'Horas mínimas, asignación académica y jornada laboral',
                         'narra': 'Hola. La jornada escolar y la laboral las regula el Decreto 1850 de 2002, compilado en el '
                                  'Decreto 1075 de 2015 y modificado en 2025 por el Decreto 277. Veamos los números que más se '
                                  'preguntan.'}),
            ('ideas', {'t': 'Intensidad mínima semanal (horas de 60 minutos)', 'ancho': True,
                       'p': ['Preescolar: 20 horas.',
                             'Básica primaria: 25 horas (1000 al año).',
                             'Secundaria y media académica: 30 horas (1200 al año).',
                             'Media técnica: 37 horas (1480 al año).',
                             'Mínimo el 80 % para las áreas obligatorias y fundamentales.'],
                       'narra': 'Los estudiantes deben recibir como mínimo 20 horas semanales en preescolar, 25 en primaria, 30 '
                                'en secundaria y media académica y 37 en media técnica, en horas de 60 minutos. Y al menos el '
                                '80 por ciento se dedica a las áreas obligatorias y fundamentales.'}),
            ('ideas', {'t': 'Asignación académica semanal', 'icono': 'banco-c-esc-reloj',
                       'p': ['Preescolar: 20 horas.',
                             'Básica primaria: 25 horas.',
                             'Secundaria y media: 22 horas.'],
                       'narra': 'La asignación académica es el tiempo de clase directa del docente: 20 horas semanales en '
                                'preescolar, 25 en primaria y 22 en secundaria y media.'}),
            ('pregunta', {'q': '¿Cuál es la asignación académica semanal de un docente de básica secundaria y media?',
                          'o': ['20 horas.', '25 horas.', '30 horas.', '22 horas.'],
                          'r': 3,
                          'e': 'Son 22 horas efectivas de 60 minutos. 30 horas es la intensidad mínima de los estudiantes de '
                               'secundaria y media académica, no la asignación del docente.'}),
            ('situacion', {'lugar': 'coordinación',
                           'ctx': 'Un docente de secundaria asumió la dirección de grupo de décimo.',
                           'd': [('docente-matematicas-piensa', '¿Me bajan horas de clase por ser director de grupo?'),
                                 ('coordinador-explica', 'No: la dirección de grupo no disminuye sus 22 horas de asignación.')],
                           'narra': 'Una pregunta frecuente en la coordinación.'}),
            ('ejemplo', {'t': 'La jornada laboral del docente de aula',
                         'p': ['8 horas diarias en total.',
                               '6 horas continuas de permanencia en el colegio.',
                               '2 horas autónomas en actividades propias del cargo.'],
                         'res': 'Jornada laboral: 6 + 2 = 8 horas',
                         'narra': 'La jornada laboral es de 8 horas diarias. El docente de aula permanece 6 horas continuas en '
                                  'el colegio, y las otras 2 las cumple de forma autónoma en actividades propias del cargo, '
                                  'como preparar clases o calificar.'}),
            ('pregunta', {'q': 'Desde el Decreto 277 de 2025, ¿qué es el descanso pedagógico estudiantil?',
                          'o': ['Cinco minutos de cada periodo de sesenta, dentro de la jornada, para el bienestar estudiantil.',
                                'Un recreo adicional de media hora al final de la jornada.',
                                'Un día libre al mes para los estudiantes.',
                                'Una pausa que solo aplica en preescolar.'],
                          'r': 0,
                          'e': 'Son 5 minutos de cada periodo de 60 minutos de la asignación académica: una actividad '
                               'pedagógica de bienestar incluida en la jornada escolar.'}),
            ('pregunta', {'q': 'Además de las 40 semanas lectivas con estudiantes, ¿cuántas semanas dedican docentes y '
                               'directivos a actividades de desarrollo institucional?',
                          'o': ['Dos semanas.', 'Cinco semanas.', 'Siete semanas.', 'Diez semanas.'],
                          'r': 1,
                          'e': 'Son 5 semanas para revisar el PEI y el plan de estudios, hacer la evaluación institucional y '
                               'actualizarse, distintas a las 40 semanas lectivas.'}),
            ('cierre', {'p': ['Intensidad mínima: 20, 25, 30 o 37 horas según el nivel.',
                              'Asignación: 20, 25 o 22 horas; la dirección de grupo no la reduce.',
                              'Jornada laboral: 8 horas, 6 de permanencia continua.'],
                        'narra': 'Para recordar: la intensidad mínima depende del nivel; la asignación es de 20, 25 o 22 horas y '
                                 'la dirección de grupo no la reduce; y la jornada laboral es de 8 horas, con 6 de permanencia '
                                 'continua. Ahora, haga el reto del tema.'}),
        ],
    },
]
