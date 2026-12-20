"""Referentes de calidad del Ministerio de Educación Nacional (MEN) para el concurso docente.

Los documentos del MEN (Estándares, Lineamientos, DBA, guías) tienen derechos de autor del Ministerio, así que aquí
NO se copian: se enlaza el PDF oficial y se ofrece una presentación propia con citas breves y textuales (cita con
fines de enseñanza, indicando la fuente y la página). Las citas se verificaron contra el PDF oficial.
"""

# slug: datos del documento. «comps» = unidades de la prueba escrita donde aparece como lección.
REFERENTES = {
    'estandares-basicos': {
        'titulo': 'Estándares Básicos de Competencias',
        'nombre': 'Lenguaje, Matemáticas, Ciencias y Ciudadanas · MEN, 2006',
        'pdf': 'https://www.mineducacion.gov.co/1621/articles-340021_recurso_1.pdf',
        'pagina': 'https://www.mineducacion.gov.co/1621/article-340021.html',
        'comps': ('pedagogica', 'disciplinar', 'gestion'),
    },
    'estandares-matematicas': {
        'titulo': 'Estándares de Matemáticas: procesos y pensamientos',
        'nombre': 'Capítulo de Matemáticas de los Estándares Básicos de Competencias · MEN, 2006',
        'pdf': 'https://www.mineducacion.gov.co/1621/articles-340021_recurso_1.pdf',
        'pagina': 'https://www.mineducacion.gov.co/1621/article-340021.html',
        'comps': ('disciplinar', 'pedagogica'),
    },
    'lineamientos-matematicas': {
        'titulo': 'Lineamientos Curriculares de Matemáticas',
        'nombre': 'Serie Lineamientos Curriculares · MEN, 1998',
        'pdf': 'https://www.mineducacion.gov.co/1780/articles-339975_matematicas.pdf',
        'pagina': 'https://www.mineducacion.gov.co/1621/article-89869.html',
        'comps': ('disciplinar', 'pedagogica'),
    },
    'dba-matematicas': {
        'titulo': 'Derechos Básicos de Aprendizaje (DBA) de Matemáticas',
        'nombre': 'DBA V.2, grados 1.° a 11.° · MEN, 2016',
        'pdf': 'https://www.colombiaaprende.edu.co/sites/default/files/files_public/2026-06/dba_matematicas-min.pdf',
        'pagina': 'https://www.colombiaaprende.edu.co/recurso-coleccion/derechos-basicos-de-aprendizaje-matematicas',
        'comps': ('disciplinar', 'pedagogica', 'gestion'),
    },
    'guia-34': {
        'titulo': 'Guía 34: Guía para el mejoramiento institucional',
        'nombre': 'De la autoevaluación al plan de mejoramiento · MEN, 2008',
        'pdf': 'https://www.mineducacion.gov.co/1621/articles-177745_archivo_pdf.pdf',
        'pagina': '',
        'comps': ('gestion', 'pedagogica', 'situacional'),
    },
    'competencias-ciudadanas': {
        'titulo': 'Estándares de Competencias Ciudadanas',
        'nombre': 'Serie Guías n.° 6 «Formar para la ciudadanía… ¡sí es posible!» · MEN, 2004',
        'pdf': 'https://www.mineducacion.gov.co/1621/articles-75768_archivo_pdf.pdf',
        'pagina': '',
        'comps': ('convivencia', 'pedagogica', 'situacional'),
    },
}

# Otros documentos útiles del MEN: solo el enlace oficial.
OTROS = [
    ('DBA de Lenguaje (grados 1.° a 11.°)', 'https://www.colombiaaprende.edu.co/sites/default/files/files_public/2022-06/DBA_Lenguaje-min.pdf'),
    ('DBA de Ciencias Naturales (grados 1.° a 11.°)', 'https://www.colombiaaprende.edu.co/sites/default/files/files_public/2022-06/DBA_C.Naturales-min.pdf'),
    ('DBA de Transición (preescolar)', 'https://www.colombiaaprende.edu.co/sites/default/files/files_public/2022-06/DBA_Transicion-min_0.pdf'),
    ('Lineamientos Curriculares (todas las áreas)', 'https://www.mineducacion.gov.co/1621/article-89869.html'),
]

# Presentaciones: ideas en palabras propias + una cita breve y textual con su página del PDF oficial («pag»).
PRESENTACIONES = {
    'estandares-basicos': [
        {'t': '¿Qué es un estándar?', 'i': 'fa-ruler-combined', 'pag': 9,
         'cita': 'los estándares básicos de competencias constituyen uno de los parámetros de lo que todo niño, niña y joven debe saber y saber hacer para lograr el nivel de calidad esperado a su paso por el sistema educativo',
         'p': ['Es un criterio claro y público que dice qué deben saber y saber hacer los estudiantes.',
               'Sirve para evaluar si se cumple: la evaluación interna y la externa (Saber) se miran contra ellos.',
               'Con los resultados se hacen los planes de mejoramiento.']},
        {'t': '¿Qué es una competencia?', 'i': 'fa-person-running', 'pag': 12,
         'cita': 'saber hacer en situaciones concretas que requieren la aplicación creativa, flexible y responsable de conocimientos, habilidades y actitudes.',
         'p': ['No es memorizar: es usar lo aprendido en situaciones distintas a aquellas en las que se aprendió.',
               'Integra conocimientos, habilidades y actitudes.',
               'Por eso las preguntas del concurso y de las pruebas Saber parten de situaciones.']},
        {'t': 'Organizados por grupos de grados', 'i': 'fa-layer-group',
         'p': ['Hay estándares para 1.° a 3.°, 4.° y 5.°, 6.° y 7.°, 8.° y 9.°, y 10.° y 11.°.',
               'Al final de cada grupo se espera que el estudiante los haya alcanzado.',
               'Áreas: Lenguaje, Matemáticas, Ciencias Naturales, Ciencias Sociales y Competencias Ciudadanas.']},
        {'t': 'Coherencia vertical', 'i': 'fa-stairs', 'pag': 15,
         'cita': 'Es en este sentido que se habla de una coherencia vertical.',
         'p': ['Los estándares de un grupo de grados incluyen los del grupo anterior.',
               'Las competencias crecen en espiral, con complejidad creciente: no son una suma de contenidos.']},
        {'t': 'Coherencia horizontal', 'i': 'fa-arrows-left-right', 'pag': 17,
         'cita': 'los tres grupos de estándares se entrelazan; esto lo llamamos coherencia horizontal de los estándares.',
         'p': ['Dentro de un mismo grupo de grados, las columnas (los tipos de pensamiento o los ejes) se relacionan entre sí.',
               'Una buena actividad trabaja varias columnas a la vez.']},
        {'q': 'Un docente planea su año copiando la lista de estándares de 6.° y 7.° y dando un tema por semana. ¿Qué le diría el coordinador?',
         'o': ['Que está bien: los estándares son la lista de temas del año.',
               'Que los estándares orientan competencias de un grupo de grados; deben articularse en el plan de área y trabajarse en situaciones, no como lista de temas.',
               'Que debe usar solo los DBA y olvidarse de los estándares.',
               'Que los estándares solo sirven para las pruebas Saber 11.'],
         'r': 1, 'pag': 12,
         'cita': 'saber hacer en situaciones concretas que requieren la aplicación creativa, flexible y responsable de conocimientos, habilidades y actitudes.',
         'e': 'Los estándares son referentes de competencias para un grupo de grados; la institución los concreta en su PEI, plan de estudios y plan de área.'},
    ],
    'estandares-matematicas': [
        {'t': 'Cinco procesos generales', 'i': 'fa-gears', 'pag': 51,
         'cita': 'formular y resolver problemas; modelar procesos y fenómenos de la realidad; comunicar; razonar, y formular comparar y ejercitar procedimientos y algoritmos.',
         'p': ['Están presentes en toda actividad matemática y vienen de los Lineamientos de 1998.',
               'Resolver problemas es el proceso que involucra a todos los demás.',
               'Ser matemáticamente competente se concreta en el desarrollo de estos procesos.']},
        {'t': 'Cinco tipos de pensamiento', 'i': 'fa-shapes',
         'p': ['Numérico y sistemas numéricos.',
               'Espacial y sistemas geométricos.',
               'Métrico y sistemas de medidas.',
               'Aleatorio y sistemas de datos.',
               'Variacional y sistemas algebraicos y analíticos.']},
        {'t': 'Pensamiento numérico', 'i': 'fa-hashtag',
         'p': ['Comprender el uso y el significado de los números y la numeración.',
               'Entender el sentido de las operaciones y las relaciones entre números.',
               'Desarrollar técnicas de cálculo y de estimación, ligadas a la medida de magnitudes.']},
        {'t': 'Pensamiento aleatorio', 'i': 'fa-dice', 'pag': 64,
         'cita': 'Este tipo de pensamiento, llamado también probabilístico o estocástico, ayuda a tomar decisiones en situaciones de incertidumbre',
         'p': ['Trabaja con datos reales: recoger, organizar, representar e interpretar.',
               'Sirve para decidir cuando no se puede predecir con seguridad lo que va a pasar.']},
        {'t': 'Cómo se leen los estándares de matemáticas', 'i': 'fa-table-columns', 'pag': 16,
         'cita': 'en cinco columnas que corresponde cada una de ellas a cinco tipos de pensamiento matemático',
         'p': ['Cada grupo de grados tiene cinco columnas, una por tipo de pensamiento.',
               'Leer de arriba abajo una columna muestra la coherencia vertical; a lo ancho, la horizontal.']},
        {'q': 'En 9.° los estudiantes encuestan a la comunidad sobre el consumo de agua, organizan los datos en tablas y gráficas y deciden si la campaña de ahorro funcionó. ¿Qué pensamiento se trabaja principalmente?',
         'o': ['Pensamiento espacial', 'Pensamiento aleatorio', 'Pensamiento métrico', 'Pensamiento variacional'],
         'r': 1, 'pag': 64,
         'cita': 'Este tipo de pensamiento, llamado también probabilístico o estocástico, ayuda a tomar decisiones en situaciones de incertidumbre',
         'e': 'Recoger, organizar e interpretar datos para tomar decisiones es el corazón del pensamiento aleatorio y los sistemas de datos.'},
        {'q': '¿Cuál de estos NO es uno de los cinco procesos generales de la actividad matemática?',
         'o': ['Modelar procesos y fenómenos de la realidad', 'Comunicar', 'Memorizar fórmulas y tablas', 'Razonar'],
         'r': 2, 'pag': 51,
         'cita': 'formular y resolver problemas; modelar procesos y fenómenos de la realidad; comunicar; razonar, y formular comparar y ejercitar procedimientos y algoritmos.',
         'e': 'Los procesos son resolver problemas, modelar, comunicar, razonar y formular, comparar y ejercitar procedimientos. Memorizar no es uno de ellos.'},
    ],
    'lineamientos-matematicas': [
        {'t': '¿Para qué sirven los Lineamientos?', 'i': 'fa-compass',
         'p': ['Son orientaciones del MEN (1998) para que cada institución construya su currículo de matemáticas.',
               'Proponen una visión de las matemáticas como actividad humana, ligada a la resolución de problemas.',
               'Los Estándares (2006) y los DBA (2016) se construyeron sobre ellos.']},
        {'t': 'Tres grandes aspectos para organizar el currículo', 'i': 'fa-cube', 'pag': 18,
         'cita': 'proponemos considerar tres grandes aspectos para organizar el currículo en un todo armonioso',
         'p': ['Procesos generales (razonar, resolver y plantear problemas, comunicar, modelar, ejercitar procedimientos).',
               'Conocimientos básicos (los pensamientos y sus sistemas).',
               'El contexto (los ambientes que dan sentido a lo que se aprende).']},
        {'t': 'Conocimientos básicos', 'i': 'fa-shapes', 'pag': 19,
         'cita': 'sistemas numéricos, sistemas geométricos, sistemas de medida, sistemas de datos y sistemas algebraicos y analíticos.',
         'p': ['Los pensamientos: numérico, espacial, métrico, aleatorio y variacional.',
               'Cada uno se apoya en un sistema propio de las matemáticas.']},
        {'t': 'El contexto', 'i': 'fa-tree-city', 'pag': 19,
         'cita': 'El contexto tiene que ver con los ambientes que rodean al estudiante y que le dan sentido a las matemáticas que aprende.',
         'p': ['Cuentan las condiciones sociales, culturales y económicas del grupo.',
               'Del contexto salen las situaciones problema con las que se enseña.']},
        {'q': 'Una docente de una vereda cafetera diseña la unidad de proporciones a partir del pesaje y la venta de café de las familias. ¿Qué aspecto de los Lineamientos está aprovechando sobre todo?',
         'o': ['El contexto', 'La memorización de algoritmos', 'La evaluación externa', 'El gobierno escolar'],
         'r': 0, 'pag': 19,
         'cita': 'El contexto tiene que ver con los ambientes que rodean al estudiante y que le dan sentido a las matemáticas que aprende.',
         'e': 'Usar las situaciones del entorno del estudiante para dar sentido a las matemáticas es trabajar desde el contexto.'},
    ],
    'dba-matematicas': [
        {'t': '¿Qué son los DBA?', 'i': 'fa-list-check', 'pag': 6,
         'cita': 'Los DBA, en su conjunto, explicitan los aprendizajes estructurantes para un grado y un área particular.',
         'p': ['Dicen qué aprendizajes son fundamentales en cada grado.',
               'Se construyeron en coherencia con los Lineamientos y los Estándares.',
               'Ayudan a trazar rutas para que, año a año, se alcancen los estándares de cada grupo de grados.']},
        {'t': 'Su estructura', 'i': 'fa-sitemap',
         'p': ['El enunciado: el aprendizaje estructurante.',
               'Las evidencias de aprendizaje: indicios que muestran si se está logrando.',
               'El ejemplo: concreta y complementa las evidencias.']},
        {'t': 'No son un currículo', 'i': 'fa-triangle-exclamation', 'pag': 6,
         'cita': 'los DBA por sí solos no constituyen una propuesta curricular',
         'p': ['Se articulan con los enfoques, metodologías y contextos de cada institución.',
               'Se concretan en el PEI, el plan de área y el plan de aula.']},
        {'t': 'Flexibles', 'i': 'fa-arrows-spin', 'pag': 6,
         'cita': 'los DBA son una estrategia para promover la flexibilidad curricular',
         'p': ['Están numerados, pero el número no es el orden de trabajo en el aula.',
               'El maestro puede moverlos de un grado a otro según los procesos de sus estudiantes.',
               'Una misma experiencia puede aportar a varios DBA a la vez.']},
        {'q': 'Un docente dice: «El DBA 1 se ve en el primer periodo y el DBA 8 en el último, porque así están numerados». ¿Es correcto?',
         'o': ['Sí, la numeración define el orden obligatorio.',
               'No: la numeración no define un orden de trabajo; son aprendizajes para lograr al finalizar el año.',
               'Sí, pero solo en primaria.',
               'No, porque los DBA solo se usan en grado 11.'],
         'r': 1, 'pag': 7,
         'cita': 'Los DBA están numerados pero esto no define un orden de trabajo en el aula',
         'e': 'Los DBA se planean a lo largo del año con experiencias que pueden aportar a varios a la vez.'},
        {'q': 'En la revisión del plan de área, ¿qué elemento del DBA le sirve al docente para hacer observable el aprendizaje?',
         'o': ['El enunciado', 'Las evidencias de aprendizaje', 'El número del DBA', 'El grupo de grados'],
         'r': 1, 'pag': 7,
         'cita': 'Las evidencias de aprendizaje le sirven de referencia al maestro para hacer el aprendizaje observable.',
         'e': 'Las evidencias son los indicios clave para saber si el estudiante está alcanzando el aprendizaje del enunciado.'},
    ],
    'guia-34': [
        {'t': 'La ruta del mejoramiento', 'i': 'fa-route', 'pag': 7,
         'cita': 'La autoevaluación institucional, la elaboración de planes de mejoramiento y el seguimiento permanente al desarrollo de los planes de mejoramiento institucional.',
         'p': ['La guía organiza el mejoramiento en tres etapas.',
               'Primero se mira cómo está la institución, luego se planea y después se hace seguimiento.']},
        {'t': 'Cuatro áreas de gestión', 'i': 'fa-building-columns',
         'p': ['Directiva: cómo se orienta la institución (direccionamiento, cultura, clima, gobierno escolar).',
               'Académica: la esencia: cómo se logra que los estudiantes aprendan.',
               'Administrativa y financiera: el soporte (recursos, planta física, talento humano).',
               'De la comunidad: relaciones con la comunidad, participación, convivencia, inclusión.']},
        {'t': 'Gestión académica', 'i': 'fa-chalkboard-user', 'pag': 28,
         'cita': 'Gestión académica: ésta es la esencia del trabajo de un establecimiento educativo',
         'p': ['Incluye el diseño pedagógico (curricular), las prácticas pedagógicas, la gestión de aula y el seguimiento académico.',
               'Aquí entran el plan de estudios, la evaluación y el uso de los resultados.']},
        {'t': 'La escala de la autoevaluación', 'i': 'fa-stairs', 'pag': 45,
         'cita': '1 (“existencia”): hay un desarrollo incipiente, parcial o desordenado, y las acciones se llevan a cabo de manera desarticulada.',
         'p': ['1 Existencia: acciones sueltas y desordenadas.',
               '2 Pertinencia: algunos principios de planeación.',
               '3 Apropiación: acciones articuladas y conocidas por la comunidad.',
               '4 Mejoramiento continuo: procesos consolidados y evaluados periódicamente.']},
        {'q': 'En la autoevaluación, el equipo encuentra que el manual de convivencia existe, es conocido por todos y se aplica de forma articulada, pero nunca se ha evaluado para mejorarlo. ¿Qué nivel le corresponde?',
         'o': ['1 Existencia', '2 Pertinencia', '3 Apropiación', '4 Mejoramiento continuo'],
         'r': 2, 'pag': 45,
         'cita': '3 (“apropiación”): las acciones institucionales tienen un mayor grado de articulación y, en general, son conocidas por la comunidad educativa.',
         'e': 'Para llegar a 4 (mejoramiento continuo) el proceso tendría que evaluarse periódicamente para fortalecerlo.'},
        {'q': 'El rector quiere revisar el clima escolar y el funcionamiento del gobierno escolar. ¿En qué área de gestión está trabajando?',
         'o': ['Académica', 'Directiva', 'Administrativa y financiera', 'De la comunidad'],
         'r': 1, 'pag': 28,
         'cita': 'Esta área se centra en el direccionamiento estratégico, la cultura institucional, el clima y el gobierno escolar, además de las relaciones con el entorno.',
         'e': 'La gestión directiva orienta la institución: direccionamiento estratégico, cultura, clima y gobierno escolar.'},
    ],
    'competencias-ciudadanas': [
        {'t': '¿Qué son las competencias ciudadanas?', 'i': 'fa-people-group', 'pag': 8,
         'cita': 'competencias ciudadanas son el conjunto de conocimientos y de habilidades cognitivas, emocionales y comunicativas que, articulados entre sí, hacen posible que el ciudadano actúe de manera constructiva en la sociedad democrática.',
         'p': ['No basta con saber las normas: hay que ponerlas en práctica en la vida diaria.',
               'Se forman en toda la escuela, no solo en una clase.']},
        {'t': 'Tres grupos de estándares', 'i': 'fa-layer-group',
         'p': ['Convivencia y paz.',
               'Participación y responsabilidad democrática.',
               'Pluralidad, identidad y valoración de las diferencias.']},
        {'t': 'Tipos de competencias', 'i': 'fa-puzzle-piece',
         'p': ['Conocimientos: la información que se necesita.',
               'Cognitivas: procesos mentales, como ponerse en el lugar del otro o pensar en las consecuencias.',
               'Emocionales: identificar y manejar las propias emociones y las de los demás.',
               'Comunicativas: escuchar, expresar y dialogar.',
               'Integradoras: articulan todas las anteriores en la acción.']},
        {'t': 'Integradoras: todo junto', 'i': 'fa-handshake',
         'p': ['Manejar un conflicto de forma pacífica exige saber cómo funcionan los conflictos, pensar en opciones, controlar la rabia y escuchar.',
               'Por eso las situaciones del concurso suelen pedir la respuesta que integra.']},
        {'q': 'Dos estudiantes de 8.° discuten a gritos en el descanso. El docente los separa, espera a que se calmen y luego los invita a contar cada uno su versión y a proponer una solución. ¿Qué grupo de estándares fortalece sobre todo?',
         'o': ['Convivencia y paz', 'Participación y responsabilidad democrática',
               'Pluralidad, identidad y valoración de las diferencias', 'Pensamiento variacional'],
         'r': 0,
         'e': 'Manejar conflictos de manera pacífica y constructiva es el centro del grupo de convivencia y paz (y es una competencia integradora).'},
        {'q': 'Un curso no logra ponerse de acuerdo para elegir su representante y la docente orienta un proceso de propuestas, debate y votación. ¿Qué grupo de estándares trabaja?',
         'o': ['Convivencia y paz', 'Participación y responsabilidad democrática',
               'Pluralidad, identidad y valoración de las diferencias', 'Ninguno: es solo un trámite del gobierno escolar'],
         'r': 1,
         'e': 'Tomar decisiones colectivas de manera democrática es participación y responsabilidad democrática.'},
    ],
}


def existe(slug):
    return slug in REFERENTES


def info(slug):
    r = REFERENTES[slug]
    return {'slug': slug, 'titulo': r['titulo'], 'nombre': r['nombre'], 'pdf': r['pdf'], 'pagina': r['pagina'],
            'tiene_presentacion': slug in PRESENTACIONES}


def por_componente():
    salida = {}
    for slug, r in REFERENTES.items():
        for c in r['comps']:
            salida.setdefault(c, []).append(slug)
    return salida


def presentacion(slug):
    """Igual que las normas, pero la cita lleva la página del PDF oficial en vez del artículo."""
    if slug not in PRESENTACIONES:
        return None
    r = REFERENTES[slug]
    diapos = [{'tipo': 'portada', 't': r['titulo'], 'p': [r['nombre']]}]
    for d in PRESENTACIONES[slug]:
        x = dict(d)
        x['tipo'] = 'pregunta' if x.get('q') else 'idea'
        pag = x.pop('pag', None)
        if x.get('cita'):
            x['ref'] = f'pág. {pag}' if pag else 'documento oficial'
            x['href'] = f'{r["pdf"]}#page={pag}' if pag else r['pdf']
        diapos.append(x)
    return diapos
