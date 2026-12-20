"""Normas del concurso docente: el texto oficial completo y una presentación por norma.

El texto de cada norma está en concurso/datos/normas/<slug>.json, tomado tal cual del Gestor Normativo de Función
Pública (se quitaron solo las listas «Ver …» que el portal intercala; las notas de vigencia como «Modificado por…» o
«declarado EXEQUIBLE…» se dejan porque ayudan a saber qué está vigente). Formato::

    {"fuente", "url", "consultado", "parcial", "b": [[tipo, texto(, artículo)], …]}

tipo: "t" título centrado, "a" comienzo de un artículo (con su número), "p" párrafo.

Las presentaciones (PRESENTACIONES) son nuestras: ideas clave en palabras sencillas. Cada diapositiva puede citar un
artículo («art») y la cita textual se toma del texto oficial al mostrarla (nunca se escribe a mano). Si se pide un
fragmento («cita»), debe aparecer tal cual en el artículo; las pruebas lo verifican.
"""
import json
import os
import re
from functools import lru_cache

DIR = os.path.join(os.path.dirname(__file__), 'datos', 'normas')

GRUPOS = [
    ('base', 'Constitución y ley general', 'fa-landmark'),
    ('carrera', 'Carrera, jornada y deberes del servidor', 'fa-id-badge'),
    ('pedagogica', 'Evaluación e inclusión', 'fa-clipboard-check'),
    ('convivencia', 'Convivencia y protección de la niñez', 'fa-hand-holding-heart'),
    ('familia', 'Familias y comunidad', 'fa-people-roof'),
    ('gestion', 'Recursos de la institución', 'fa-coins'),
    ('compilado', 'Decreto 1075 de 2015 (compilación vigente)', 'fa-book'),
]

# slug: (título, nombre corto, grupo, compilado en)
NORMAS = {
    'constitucion-1991': ('Constitución Política de 1991', 'Principios y derechos (artículos 1 a 95)', 'base', ''),
    'ley-115-1994': ('Ley 115 de 1994', 'Ley General de Educación', 'base', ''),
    'decreto-1860-1994': ('Decreto 1860 de 1994', 'PEI, gobierno escolar y manual de convivencia', 'base', 'd1075-pei'),
    'ley-715-2001': ('Ley 715 de 2001', 'Competencias, recursos y funciones del rector', 'base', ''),
    'decreto-1278-2002': ('Decreto 1278 de 2002', 'Estatuto de Profesionalización Docente', 'carrera', 'd1075-carrera'),
    'decreto-2277-1979': ('Decreto 2277 de 1979', 'Estatuto Docente (régimen anterior)', 'carrera', ''),
    'decreto-1850-2002': ('Decreto 1850 de 2002', 'Jornada escolar y jornada laboral', 'carrera', 'd1075-jornada'),
    'ley-1952-2019': ('Ley 1952 de 2019', 'Código General Disciplinario', 'carrera', ''),
    'ley-1755-2015': ('Ley 1755 de 2015', 'Derecho de petición', 'carrera', ''),
    'decreto-1290-2009': ('Decreto 1290 de 2009', 'Evaluación y promoción de los estudiantes', 'pedagogica', 'd1075-evaluacion'),
    'decreto-1421-2017': ('Decreto 1421 de 2017', 'Educación inclusiva de personas con discapacidad', 'pedagogica', 'd1075-inclusion'),
    'ley-1618-2013': ('Ley 1618 de 2013', 'Derechos de las personas con discapacidad', 'pedagogica', ''),
    'ley-2216-2022': ('Ley 2216 de 2022', 'Trastornos específicos del aprendizaje', 'pedagogica', ''),
    'ley-1620-2013': ('Ley 1620 de 2013', 'Sistema Nacional de Convivencia Escolar', 'convivencia', ''),
    'decreto-1965-2013': ('Decreto 1965 de 2013', 'Reglamento de la convivencia escolar', 'convivencia', 'd1075-convivencia'),
    'ley-1098-2006': ('Ley 1098 de 2006', 'Código de la Infancia y la Adolescencia', 'convivencia', ''),
    'decreto-1286-2005': ('Decreto 1286 de 2005', 'Participación de los padres de familia', 'familia', 'd1075-padres'),
    'ley-2025-2020': ('Ley 2025 de 2020', 'Escuelas para padres, madres y cuidadores', 'familia', ''),
    'decreto-459-2024': ('Decreto 459 de 2024', 'Alianza Familias-Escuela', 'familia', 'd1075-padres'),
    'decreto-4791-2008': ('Decreto 4791 de 2008', 'Fondos de Servicios Educativos', 'gestion', 'd1075-fondos'),
    'decreto-4807-2011': ('Decreto 4807 de 2011', 'Gratuidad educativa', 'gestion', 'd1075-fondos'),
    'd1075-pei': ('Decreto 1075 · PEI y gobierno escolar', 'Libro 2, Parte 3, Título 3, Capítulo 1', 'compilado', ''),
    'd1075-evaluacion': ('Decreto 1075 · Evaluación de estudiantes', 'Sección 2.3.3.3.3 (antes Decreto 1290)', 'compilado', ''),
    'd1075-inclusion': ('Decreto 1075 · Educación inclusiva', 'Sección 2.3.3.5.2 (antes Decreto 1421)', 'compilado', ''),
    'd1075-fondos': ('Decreto 1075 · Fondos y gratuidad', 'Secciones 2.3.1.6.3 y 2.3.1.6.4', 'compilado', ''),
    'd1075-padres': ('Decreto 1075 · Padres de familia', 'Título 2.3.4 (antes Decreto 1286 y Decreto 459)', 'compilado', ''),
    'd1075-convivencia': ('Decreto 1075 · Convivencia escolar', 'Título 2.3.5 (antes Decreto 1965)', 'compilado', ''),
    'd1075-jornada-unica': ('Decreto 1075 · Jornada única', 'Capítulo 2.3.3.6', 'compilado', ''),
    'd1075-carrera': ('Decreto 1075 · Carrera docente', 'Concurso, período de prueba y evaluaciones (2.4.1)', 'compilado', ''),
    'd1075-jornada': ('Decreto 1075 · Jornada escolar y laboral', 'Capítulo 2.4.3 (antes Decreto 1850)', 'compilado', ''),
    'd1075-preescolar': ('Decreto 1075 · Educación inicial y preescolar', 'Capítulo 2.3.3.2 (modificado por el Decreto 1411 de 2022)', 'compilado', ''),
    'ley-1651-2013': ('Ley 1651 de 2013', 'Ley de bilingüismo (modifica la Ley 115)', 'pedagogica', ''),
    'ley-1549-2012': ('Ley 1549 de 2012', 'Política Nacional de Educación Ambiental y PRAE', 'pedagogica', ''),
    'd1075-ambiental': ('Decreto 1075 · Educación ambiental (PRAE)', 'Sección 2.3.3.4.1 (antes Decreto 1743 de 1994)', 'compilado', ''),
}

# En qué unidades (componentes de la prueba escrita) aparece cada norma como lección.
COMPONENTES_NORMA = {
    'constitucion-1991': ('normativa', 'situacional'),
    'ley-115-1994': ('normativa', 'pedagogica', 'gestion', 'orientacion', 'disc_preescolar', 'disc_primaria',
                     'disc_ingles', 'disc_naturales', 'disc_fisica', 'disc_quimica'),
    'decreto-1860-1994': ('normativa', 'gestion', 'orientacion', 'disc_primaria'),
    'ley-715-2001': ('normativa', 'gestion'),
    'decreto-1278-2002': ('normativa',),
    'decreto-2277-1979': ('normativa',),
    'decreto-1850-2002': ('normativa', 'gestion', 'orientacion'),
    'ley-1952-2019': ('normativa', 'situacional'),
    'ley-1755-2015': ('normativa', 'situacional'),
    'decreto-1290-2009': ('normativa', 'pedagogica', 'gestion', 'disc_primaria', 'disc_ingles', 'disc_naturales',
                          'disc_fisica', 'disc_quimica'),
    'decreto-1421-2017': ('normativa', 'pedagogica', 'gestion', 'orientacion', 'disc_primaria'),
    'ley-1618-2013': ('normativa', 'pedagogica'),
    'ley-2216-2022': ('normativa', 'pedagogica'),
    'ley-1620-2013': ('normativa', 'convivencia', 'situacional', 'orientacion'),
    'decreto-1965-2013': ('normativa', 'convivencia', 'situacional', 'orientacion'),
    'ley-1098-2006': ('normativa', 'convivencia', 'situacional', 'orientacion'),
    'decreto-1286-2005': ('normativa', 'gestion'),
    'ley-2025-2020': ('normativa', 'gestion', 'convivencia', 'orientacion', 'disc_preescolar'),
    'decreto-459-2024': ('normativa', 'gestion', 'orientacion'),
    'decreto-4791-2008': ('normativa', 'gestion'),
    'decreto-4807-2011': ('normativa', 'gestion'),
    'd1075-preescolar': ('disc_preescolar',),
    'ley-1651-2013': ('disc_ingles',),
    'ley-1549-2012': ('disc_naturales', 'gestion'),
    'd1075-ambiental': ('disc_naturales', 'gestion'),
}


def por_componente():
    """{componente: [norma, …]} con las normas que tienen presentación (las lecciones de cada unidad)."""
    salida = {}
    for slug, comps in COMPONENTES_NORMA.items():
        for c in comps:
            salida.setdefault(c, []).append(slug)
    return salida


# Para encontrar en una guía las normas que menciona («Ley 115 de 1994», «Decreto 1290 de 2009»…).
_MENCION = re.compile(r'\b(Ley|Decreto)\s+(\d{3,4})\s+de\s+(\d{4})', re.I)


def existe(slug):
    return slug in NORMAS


def info(slug):
    t, n, g, c = NORMAS[slug]
    return {'slug': slug, 'titulo': t, 'nombre': n, 'grupo': g, 'compilado': c,
            'compilado_titulo': NORMAS[c][0] if c else '', 'tiene_presentacion': slug in PRESENTACIONES}


def catalogo():
    grupos = []
    for gid, nombre, icono in GRUPOS:
        normas = [info(s) for s, v in NORMAS.items() if v[2] == gid]
        grupos.append({'id': gid, 'nombre': nombre, 'icono': icono, 'normas': normas})
    return grupos


@lru_cache(maxsize=40)
def texto(slug):
    with open(os.path.join(DIR, f'{slug}.json'), encoding='utf-8') as fh:
        return json.load(fh)


def bloques(slug):
    """Los bloques para la página, con un id único por artículo (algunas normas citan artículos de otras)."""
    vistos, salida = {}, []
    for b in texto(slug)['b']:
        ancla = ''
        if b[0] == 'a':
            base = 'art-' + re.sub(r'[^0-9A-Za-z]+', '-', b[2])
            vistos[base] = vistos.get(base, 0) + 1
            ancla = base if vistos[base] == 1 else f'{base}-{vistos[base]}'
        salida.append({'tipo': b[0], 'texto': b[1], 'num': b[2] if b[0] == 'a' else '', 'ancla': ancla})
    return salida


def articulo(slug, num):
    """El texto completo de un artículo (la primera vez que aparece), como lista de párrafos."""
    parrafos, dentro = [], False
    for b in texto(slug)['b']:
        if b[0] == 'a':
            if dentro:
                break
            dentro = b[2] == num
        if dentro and b[0] != 't':
            parrafos.append(b[1])
    return parrafos


def cita(slug, num, fragmento='', largo=420):
    """Un pedazo textual del artículo: el fragmento pedido (si está) o el comienzo, cortado en una palabra."""
    todo = ' '.join(articulo(slug, num))
    if not todo:
        return ''
    if fragmento:
        return fragmento if fragmento in todo else ''
    if len(todo) <= largo:
        return todo
    corte = todo.rfind(' ', 0, largo)
    return todo[:corte if corte > 0 else largo].rstrip(',;:') + '…'


def menciones(texto_guia):
    """Slugs de las normas que una guía menciona, en el orden en que aparecen."""
    vistos = []
    for tipo, num, anio in _MENCION.findall(texto_guia or ''):
        slug = f'{tipo.lower()}-{num}-{anio}'
        if slug in NORMAS and slug not in vistos:
            vistos.append(slug)
    if re.search(r'Constituci[oó]n Pol[ií]tica', texto_guia or '') and 'constitucion-1991' not in vistos:
        vistos.append('constitucion-1991')
    return vistos


def presentacion(slug):
    """La presentación lista para mostrar: cada diapositiva con su cita textual tomada del texto oficial."""
    if slug not in PRESENTACIONES:
        return None
    t, n, _g, _c = NORMAS[slug]
    diapos = [{'tipo': 'portada', 't': t, 'p': [n]}]
    for d in PRESENTACIONES[slug]:
        x = dict(d)
        if x.get('q'):
            x['tipo'] = 'pregunta'
        else:
            x['tipo'] = 'idea'
        if x.get('art'):
            x['cita'] = cita(slug, x['art'], x.get('cita', ''))
        diapos.append(x)
    return diapos


# ---------------------------------------------------------------------------------------------------------------------
# Presentaciones: ideas clave por norma. «art» = artículo que se cita textualmente; «cita» = fragmento exacto (opcional).
# Las situaciones de las preguntas son inventadas.
# ---------------------------------------------------------------------------------------------------------------------
PRESENTACIONES = {
    'constitucion-1991': [
        {'t': 'Un Estado social de derecho', 'i': 'fa-landmark', 'art': '1',
         'p': ['Colombia se funda en la dignidad humana, el trabajo, la solidaridad y la prevalencia del interés general.',
               'Todo lo que hace la escuela pública parte de aquí: respeto por la dignidad de cada estudiante.']},
        {'t': 'Igualdad y no discriminación', 'i': 'fa-scale-balanced', 'art': '13',
         'p': ['Todas las personas reciben la misma protección y trato, sin discriminación.',
               'El Estado protege especialmente a quienes están en condición de debilidad manifiesta.']},
        {'t': 'Derecho de petición', 'i': 'fa-envelope-open-text', 'art': '23',
         'p': ['Toda persona puede presentar peticiones respetuosas y obtener pronta resolución.',
               'Lo desarrolla la Ley 1755 de 2015 (términos para responder).']},
        {'t': 'Libertad de enseñanza y estudio de la Constitución', 'i': 'fa-book-open', 'art': '41',
         'p': ['El artículo 27 garantiza las libertades de enseñanza, aprendizaje, investigación y cátedra.',
               'El artículo 41 hace obligatorio el estudio de la Constitución y la Instrucción Cívica en todas las instituciones.']},
        {'t': 'Los derechos de los niños prevalecen', 'i': 'fa-child-reaching', 'art': '44',
         'cita': 'Los derechos de los niños prevalecen sobre los derechos de los demás.',
         'p': ['Son derechos fundamentales: vida, integridad, salud, educación, cultura, recreación y libre expresión, entre otros.',
               'La familia, la sociedad y el Estado tienen la obligación de asistirlos y protegerlos.']},
        {'t': 'La educación: derecho y servicio público', 'i': 'fa-school', 'art': '67',
         'cita': 'El Estado, la sociedad y la familia son responsables de la educación, que será obligatoria entre los cinco y los quince años de edad y que comprenderá como minimo, un año de preescolar y nueve de educación básica.',
         'p': ['Es un derecho de la persona y un servicio público con función social.',
               'Obligatoria entre los 5 y los 15 años: mínimo un año de preescolar y nueve de básica.',
               'Gratuita en las instituciones del Estado.']},
        {'t': 'Comunidad educativa e idoneidad docente', 'i': 'fa-people-group', 'art': '68',
         'cita': 'La enseñanza estará a cargo de personas de reconocida idoneidad etica y pedagogica.',
         'p': ['La comunidad educativa participa en la dirección de las instituciones.',
               'En los establecimientos del Estado nadie puede ser obligado a recibir educación religiosa.',
               'La educación de personas con discapacidad o capacidades excepcionales es obligación especial del Estado.']},
        {'t': 'La tutela', 'i': 'fa-gavel', 'art': '86',
         'p': ['Protege de inmediato los derechos fundamentales cuando son vulnerados o amenazados.',
               'Es un procedimiento preferente y sumario ante los jueces.']},
        {'q': 'La madre de un estudiante de 14 años pide que su hijo no asista a la clase de religión de la institución oficial. ¿Qué debe hacer el rector?',
         'o': ['Negarlo, porque la religión es un área obligatoria y nadie puede eximirse.',
               'Aceptarlo: en los establecimientos del Estado nadie puede ser obligado a recibir educación religiosa.',
               'Pedir autorización a la Secretaría de Educación antes de responder.',
               'Aceptarlo solo si el estudiante tiene buenas notas.'],
         'r': 1, 'art': '68', 'cita': 'En los establecimientos del Estado ninguna persona podrá ser obligada a recibir educación religiosa.',
         'e': 'El artículo 68 lo dice expresamente. La institución ofrece el área, pero respeta la decisión de la familia y organiza una actividad alternativa.'},
    ],
    'ley-115-1994': [
        {'t': 'Qué es la educación para la ley', 'i': 'fa-seedling', 'art': '1',
         'p': ['Un proceso de formación permanente, personal, cultural y social.',
               'Se fundamenta en una concepción integral de la persona, su dignidad, sus derechos y sus deberes.']},
        {'t': 'Fines de la educación', 'i': 'fa-bullseye', 'art': '5',
         'p': ['El artículo 5 enumera trece fines: libre desarrollo de la personalidad, respeto a la vida y a los derechos humanos, participación, conocimiento científico, conciencia ambiental, entre otros.',
               'Son la brújula del PEI y del plan de estudios.']},
        {'t': 'La comunidad educativa', 'i': 'fa-people-group', 'art': '6',
         'p': ['La forman estudiantes, educadores, padres de familia, egresados, directivos docentes y administradores escolares.',
               'Participa en el diseño, la ejecución y la evaluación del PEI.']},
        {'t': 'Niveles de la educación formal', 'i': 'fa-stairs', 'art': '11',
         'p': ['Preescolar: mínimo un grado obligatorio.',
               'Básica: nueve grados, en primaria (5) y secundaria (4).',
               'Media: dos grados.']},
        {'t': 'Áreas obligatorias y fundamentales', 'i': 'fa-shapes', 'art': '23',
         'p': ['Nueve grupos de áreas que todo establecimiento debe ofrecer en básica, entre ellos matemáticas, humanidades, ciencias naturales y sociales.',
               'El plan de estudios los organiza con autonomía (artículo 77).']},
        {'t': 'PEI, currículo y plan de estudios', 'i': 'fa-sitemap', 'art': '73',
         'p': ['Cada establecimiento elabora y pone en práctica su Proyecto Educativo Institucional.',
               'Currículo (art. 76): criterios, planes, programas, metodología y procesos.',
               'Plan de estudios (art. 79): esquema de áreas obligatorias, fundamentales y optativas.']},
        {'t': 'Manual de convivencia y estudiantes', 'i': 'fa-handshake', 'art': '87',
         'p': ['El manual define derechos y obligaciones de los estudiantes; padres y estudiantes lo aceptan al firmar la matrícula.',
               'El estudiante es el centro del proceso educativo (art. 91).']},
        {'t': 'Personero de los estudiantes', 'i': 'fa-user-shield', 'art': '94',
         'p': ['Un estudiante del último grado, elegido cada año por los estudiantes.',
               'Promueve los derechos y deberes y presenta solicitudes al rector.']},
        {'t': 'Gobierno escolar', 'i': 'fa-building-columns', 'art': '142',
         'p': ['Rector, Consejo Directivo y Consejo Académico.',
               'Consejo Directivo (art. 143): rector, dos docentes, dos padres, un estudiante del último grado, un exalumno y un representante del sector productivo.',
               'Consejo Académico (art. 145): directivos docentes y un docente por cada área o grado.']},
        {'q': 'En una institución oficial se va a conformar el Consejo Directivo. ¿Cuántos representantes de los docentes deben integrarlo según la Ley 115?',
         'o': ['Uno por cada sede.', 'Dos representantes de los docentes.', 'Todos los jefes de área.', 'Un docente y el coordinador.'],
         'r': 1, 'art': '143', 'cita': 'b. Dos representantes de los docentes de la institución;',
         'e': 'El artículo 143 fija la integración: rector, dos docentes, dos padres, un estudiante, un exalumno y un representante del sector productivo.'},
    ],
    'decreto-1860-1994': [
        {'t': 'Contenido del PEI', 'i': 'fa-sitemap', 'art': '14',
         'p': ['Todo establecimiento elabora su PEI con participación de la comunidad educativa.',
               'Incluye principios, análisis de la situación institucional, objetivos, estrategia pedagógica, plan de estudios, manual de convivencia, gobierno escolar, entre otros.']},
        {'t': 'Manual de convivencia', 'i': 'fa-handshake', 'art': '17',
         'p': ['Hace parte integral del PEI.',
               'Debe contemplar reglas de higiene, respeto, procedimientos para resolver conflictos, pautas de presentación personal y debido proceso, entre otras.']},
        {'t': 'Gobierno escolar obligatorio', 'i': 'fa-building-columns', 'art': '19',
         'p': ['Todos los establecimientos organizan un gobierno para la participación democrática.',
               'En los estatales: Consejo Directivo, Consejo Académico y rector (art. 20).']},
        {'t': 'Consejo Académico', 'i': 'fa-chalkboard-user', 'art': '24',
         'p': ['Lo preside el rector; lo integran los directivos docentes y un docente por cada área del plan de estudios.',
               'Estudia el currículo, organiza el plan de estudios y participa en la evaluación institucional.']},
        {'t': 'Funciones del rector', 'i': 'fa-user-tie', 'art': '25',
         'p': ['Orientar la ejecución del PEI y aplicar las decisiones del gobierno escolar.',
               'Promover el mejoramiento continuo de la calidad y ejercer funciones disciplinarias según el manual.']},
        {'t': 'Personero y consejo de estudiantes', 'i': 'fa-user-shield', 'art': '28',
         'p': ['El personero es un estudiante del último grado que promueve los derechos y deberes.',
               'El consejo de estudiantes (art. 29) es el máximo órgano colegiado de participación de los estudiantes.']},
        {'t': 'Servicio de orientación', 'i': 'fa-compass', 'art': '40',
         'p': ['Todos los establecimientos prestan orientación estudiantil para contribuir al pleno desarrollo de la personalidad.']},
        {'q': 'Un coordinador propone que el manual de convivencia se apruebe sin incluirlo en el PEI, «como documento aparte». ¿Qué dice la norma?',
         'o': ['Es válido: el manual es independiente del PEI.',
               'El manual de convivencia hace parte integrante del PEI.',
               'Solo lo aprueba la Secretaría de Educación.',
               'El manual solo es obligatorio en colegios privados.'],
         'r': 1, 'art': '17',
         'e': 'El artículo 17 dice que todos los establecimientos deben tener el manual como parte integrante del proyecto educativo institucional.'},
    ],
    'ley-715-2001': [
        {'t': 'Quién hace qué', 'i': 'fa-diagram-project', 'art': '5',
         'p': ['La Nación formula políticas, define estándares y evalúa (art. 5).',
               'Departamentos (art. 6) y distritos y municipios certificados (art. 7) administran el servicio en su territorio.']},
        {'t': 'Qué es una institución educativa', 'i': 'fa-school', 'art': '9',
         'p': ['Conjunto de personas y bienes que presta, como mínimo, un año de preescolar y nueve grados de básica.',
               'Las que no ofrecen todos esos grados se asocian con otras.']},
        {'t': 'Funciones del rector', 'i': 'fa-user-tie', 'art': '10',
         'p': ['Dirigir la preparación del PEI, formular planes anuales y administrar el personal.',
               'Distribuir asignaciones académicas, evaluar anualmente el desempeño de docentes y directivos, rendir cuentas.']},
        {'t': 'Fondos de Servicios Educativos', 'i': 'fa-coins', 'art': '11',
         'p': ['Las instituciones estatales pueden administrar Fondos de Servicios Educativos.',
               'Los reglamenta el Decreto 4791 de 2008 (hoy en el Decreto 1075).']},
        {'t': 'Para qué son los recursos del SGP', 'i': 'fa-sack-dollar', 'art': '15',
         'p': ['La participación para educación del Sistema General de Participaciones financia la prestación del servicio: personal, calidad, construcción y dotación, entre otros.']},
        {'q': 'Según la Ley 715, ¿a quién le corresponde realizar la evaluación anual de desempeño de los docentes de una institución oficial?',
         'o': ['Al secretario de educación.', 'Al rector o director.', 'Al consejo de padres.', 'A la CNSC.'],
         'r': 1, 'art': '10',
         'e': 'El artículo 10 incluye entre las funciones del rector realizar la evaluación anual del desempeño de los docentes, directivos docentes y administrativos a su cargo.'},
    ],
    'decreto-1278-2002': [
        {'t': 'Para quién es este estatuto', 'i': 'fa-id-badge', 'art': '2',
         'p': ['Para quienes se vinculan desde 2002 a cargos docentes y directivos docentes del Estado.',
               'Quienes entraron antes siguen con el Decreto 2277 de 1979.']},
        {'t': 'Profesionales de la educación', 'i': 'fa-graduation-cap', 'art': '3',
         'p': ['Licenciados, profesionales con título diferente que superen el concurso y normalistas superiores.',
               'Función docente (art. 4): diagnóstico, planificación, ejecución y evaluación de los procesos de enseñanza-aprendizaje.']},
        {'t': 'Docentes y directivos docentes', 'i': 'fa-users', 'art': '6',
         'p': ['Docentes (art. 5): trabajan directa y personalmente con los estudiantes.',
               'Directivos docentes: rector o director rural, coordinador y supervisor de educación.']},
        {'t': 'El concurso de méritos', 'i': 'fa-award', 'art': '8',
         'p': ['Evalúa aptitudes, experiencia, competencias básicas, relaciones interpersonales y condiciones de personalidad.',
               'Se obtiene la lista de elegibles para proveer las vacantes.']},
        {'t': 'Período de prueba', 'i': 'fa-hourglass-half', 'art': '12',
         'cita': 'La persona seleccionada por concurso abierto para un cargo docente o directivo docente será nombrada en período de prueba hasta culminar el correspondiente año escolar en el cual fue nombrado, siempre y cuando haya desempeñado el cargo por lo menos durante cuatro (4) meses.',
         'p': ['Dura hasta terminar el año escolar, con mínimo cuatro meses en el cargo.',
               'Se aprueba con el 60% o más en la evaluación de desempeño y competencias (art. 31).']},
        {'t': 'Escalafón docente', 'i': 'fa-stairs', 'art': '20',
         'p': ['Tres grados según la formación académica.',
               'Cada grado tiene cuatro niveles salariales (A, B, C y D).']},
        {'t': 'Las evaluaciones', 'i': 'fa-clipboard-check', 'art': '27',
         'p': ['Período de prueba, desempeño anual y competencias (para ascenso o reubicación salarial).',
               'Dos años seguidos por debajo del 60% en desempeño: el docente sale del escalafón y del servicio (art. 36).']},
        {'q': 'Una docente fue nombrada en período de prueba en septiembre y el año escolar terminó en noviembre. ¿Qué pasa con su evaluación de período de prueba?',
         'o': ['Se evalúa en noviembre, como todos.',
               'No se evalúa ese año porque no completó cuatro meses; espera al año académico siguiente.',
               'Queda inscrita en el escalafón sin evaluación.',
               'Pierde el nombramiento.'],
         'r': 1, 'art': '31',
         'e': 'El artículo 31 exige haber servido el cargo al menos cuatro meses en el año; de lo contrario, se espera al año académico siguiente.'},
    ],
    'decreto-2277-1979': [
        {'t': 'El régimen anterior', 'i': 'fa-clock-rotate-left', 'art': '1',
         'p': ['Regula ingreso, ejercicio, estabilidad, ascenso y retiro de los educadores vinculados antes del Decreto 1278 de 2002.',
               'Hoy conviven los dos estatutos.']},
        {'t': 'Educadores oficiales', 'i': 'fa-user-tie', 'art': '3',
         'p': ['Son empleados oficiales de régimen especial.']},
        {'t': 'Escalafón Nacional Docente', 'i': 'fa-stairs', 'art': '8',
         'p': ['Sistema de clasificación por preparación académica, experiencia docente y méritos.',
               'Tiene catorce grados (art. 10).']},
        {'t': 'Carrera y estabilidad', 'i': 'fa-shield-halved', 'art': '26',
         'p': ['La carrera garantiza la estabilidad en el empleo y el derecho a ascender.',
               'El educador escalafonado no puede ser suspendido o destituido sin antes ser suspendido o excluido del escalafón (art. 28), salvo las excepciones de los artículos 29 y 30.']},
        {'q': '¿Qué estatuto se aplica a un docente que se vinculó en propiedad en 1998 y sigue en el mismo cargo?',
         'o': ['El Decreto 1278 de 2002.', 'El Decreto 2277 de 1979.', 'Ninguno: solo el Código Disciplinario.', 'El que el docente elija cada año.'],
         'r': 1, 'art': '1',
         'e': 'El Decreto 1278 se aplica a quienes se vinculan desde su vigencia (2002). Quien entró antes sigue con el 2277.'},
    ],
    'decreto-1850-2002': [
        {'t': 'Jornada escolar', 'i': 'fa-sun', 'art': '1',
         'p': ['Es el tiempo diario que el establecimiento dedica a sus estudiantes.',
               'El rector define el horario al comienzo de cada año lectivo (art. 2).']},
        {'t': 'Asignación académica', 'i': 'fa-calendar-week', 'art': '5',
         'cita': 'El tiempo total de la asignación académica semanal de cada docente de educación básica secundaria y educación media, será de veintidós (22) horas efectivas de sesenta (60) minutos',
         'p': ['Preescolar y primaria: igual a la jornada escolar de los estudiantes.',
               'Secundaria y media: 22 horas efectivas de 60 minutos a la semana.']},
        {'t': 'Distribución del año', 'i': 'fa-calendar-days', 'art': '7',
         'p': ['Cuarenta semanas lectivas de trabajo académico con estudiantes.',
               'Además, semanas de desarrollo institucional (art. 8).']},
        {'t': 'Jornada laboral', 'i': 'fa-briefcase', 'art': '9',
         'p': ['Docentes: asignación académica más actividades curriculares complementarias.',
               'Directivos docentes (art. 10): funciones de dirección, planeación, coordinación y evaluación.',
               'Deben dedicar todo el tiempo de su jornada laboral a sus funciones (art. 11).']},
        {'q': 'Un docente de matemáticas de secundaria pregunta cuántas horas de clase semanales le corresponden. ¿Qué responde el coordinador?',
         'o': ['25 horas de 45 minutos.', '22 horas efectivas de 60 minutos.', '30 horas, igual que los estudiantes.', 'Las que defina el docente.'],
         'r': 1, 'art': '5',
         'e': 'El parágrafo del artículo 5 fija 22 horas efectivas de 60 minutos para secundaria y media, distribuidas por el rector en períodos de clase.'},
    ],
    'ley-1952-2019': [
        {'t': 'A quién se aplica', 'i': 'fa-users-gear', 'art': '25',
         'p': ['A los servidores públicos, aunque estén retirados del servicio, y a ciertos particulares.',
               'Los docentes y directivos oficiales son servidores públicos.']},
        {'t': 'Qué es una falta disciplinaria', 'i': 'fa-triangle-exclamation', 'art': '26',
         'p': ['Incumplir deberes, abusar de derechos, extralimitarse en funciones o incurrir en prohibiciones, inhabilidades o conflictos de intereses.',
               'Solo se sanciona con culpabilidad: dolo o culpa (art. 10).']},
        {'t': 'Deberes y prohibiciones', 'i': 'fa-list-check', 'art': '38',
         'p': ['El artículo 38 lista los deberes de todo servidor público.',
               'El artículo 39 lista lo que le está prohibido.']},
        {'t': 'Gravísimas, graves y leves', 'i': 'fa-layer-group', 'art': '47',
         'p': ['Las faltas gravísimas están señaladas taxativamente en la ley.',
               'La gravedad o levedad de las demás se determina con los criterios del artículo 47.']},
        {'t': 'Las sanciones', 'i': 'fa-gavel', 'art': '48',
         'p': ['Destitución e inhabilidad general, suspensión, multa y amonestación escrita, según la falta y la culpabilidad.']},
        {'q': 'Según el Código General Disciplinario, ¿cuándo se puede sancionar a un servidor público?',
         'o': ['Siempre que haya una queja.', 'Solo por conductas realizadas con culpabilidad (dolo o culpa).', 'Cuando lo decida el rector.', 'Solo si hay un delito.'],
         'r': 1, 'art': '10',
         'e': 'El artículo 10 consagra la culpabilidad: solo se sanciona por conductas realizadas con dolo o culpa; queda proscrita la responsabilidad objetiva.'},
    ],
    'ley-1755-2015': [
        {'t': 'Objeto y modalidades', 'i': 'fa-envelope-open-text', 'art': '13',
         'p': ['Toda persona puede presentar peticiones respetuosas y obtener pronta respuesta.',
               'Incluye solicitudes de información, copias, consultas, quejas, reclamos y recursos.']},
        {'t': 'Términos para responder', 'i': 'fa-stopwatch', 'art': '14',
         'cita': 'toda petición deberá resolverse dentro de los quince (15) días siguientes a su recepción.',
         'p': ['Regla general: 15 días.',
               'Documentos e información: 10 días.',
               'Consultas: 30 días.']},
        {'t': 'Cómo se presentan', 'i': 'fa-inbox', 'art': '15',
         'p': ['Verbalmente (dejando constancia) o por escrito, por cualquier medio idóneo.',
               'Si está incompleta, se pide completar (art. 17).']},
        {'t': 'Si no es de mi competencia', 'i': 'fa-share-from-square', 'art': '21',
         'p': ['Se informa al interesado y se remite al competente dentro de los cinco días siguientes.']},
        {'t': 'Peticiones ante particulares', 'i': 'fa-building', 'art': '32',
         'p': ['También se pueden presentar ante organizaciones privadas para garantizar derechos fundamentales, por ejemplo ante un colegio privado.']},
        {'q': 'Un padre pide por escrito a la institución oficial copia del acta de una reunión del Consejo Directivo. ¿En qué plazo debe responderse?',
         'o': ['30 días.', '10 días.', '15 días hábiles después de la siguiente reunión.', 'No hay plazo.'],
         'r': 1, 'art': '14',
         'e': 'Las peticiones de documentos e información se resuelven dentro de los 10 días siguientes a su recepción (artículo 14, numeral 1).'},
    ],
    'decreto-1290-2009': [
        {'t': 'Tres ámbitos de evaluación', 'i': 'fa-earth-americas', 'art': '1',
         'p': ['Internacional, nacional (pruebas Saber) e institucional.',
               'La institucional es continua, integral y la hace el establecimiento.']},
        {'t': 'Para qué evaluamos', 'i': 'fa-bullseye', 'art': '3',
         'p': ['Identificar características, ritmos y estilos de aprendizaje.',
               'Orientar el proceso, apoyar a quienes tienen dificultades, determinar la promoción y mejorar el plan institucional.']},
        {'t': 'El SIEE', 'i': 'fa-list-ol', 'art': '4',
         'p': ['Hace parte del PEI y contiene once elementos: criterios, escala, estrategias, seguimiento, autoevaluación, apoyos, informes, reclamaciones y participación, entre otros.',
               'Se crea con el procedimiento del artículo 8 y lo aprueba el Consejo Directivo.']},
        {'t': 'Escala nacional', 'i': 'fa-chart-simple', 'art': '5',
         'p': ['Desempeño Superior, Alto, Básico y Bajo.',
               'Cada institución define su escala y su equivalencia con la nacional.']},
        {'t': 'Promoción', 'i': 'fa-forward', 'art': '6',
         'cita': 'Cuando un establecimiento educativo determine que un estudiante no puede ser promovido al grado siguiente, debe garantizarle en todos los casos, el cupo para que continúe con su proceso formativo.',
         'p': ['Cada establecimiento fija sus criterios de promoción y el porcentaje de asistencia.',
               'Si un estudiante no es promovido, se le garantiza el cupo.']},
        {'t': 'Promoción anticipada', 'i': 'fa-rocket', 'art': '7',
         'p': ['En el primer período, el Consejo Académico (con consentimiento de los padres) la recomienda al Consejo Directivo.',
               'Para el estudiante con rendimiento superior; la decisión queda en acta y en el registro escolar.']},
        {'t': 'Derechos y deberes', 'i': 'fa-scale-balanced', 'art': '12',
         'p': ['Estudiantes (arts. 12 y 13) y padres de familia (arts. 14 y 15).',
               'Ejemplo: conocer el SIEE desde el comienzo del año y recibir informes periódicos.']},
        {'q': 'En marzo, la familia de una estudiante de 4.° con rendimiento sobresaliente pide la promoción anticipada. ¿Quién la recomienda y quién decide?',
         'o': ['La recomienda el docente y decide el rector.',
               'La recomienda el Consejo Académico y decide el Consejo Directivo.',
               'La decide la Secretaría de Educación.',
               'La recomienda el consejo de padres y decide el Consejo Académico.'],
         'r': 1, 'art': '7',
         'e': 'El artículo 7: durante el primer período, el Consejo Académico, previo consentimiento de los padres, recomienda ante el Consejo Directivo la promoción anticipada.'},
    ],
    'decreto-1421-2017': [
        {'t': 'De qué trata', 'i': 'fa-universal-access', 'art': '2.3.3.5.2.1.1',
         'p': ['Reglamenta la ruta, el esquema y las condiciones para la atención educativa de la población con discapacidad en preescolar, básica y media.',
               'Hoy está en el Decreto 1075 de 2015, sección 2.3.3.5.2.']},
        {'t': 'Conceptos clave', 'i': 'fa-lightbulb', 'art': '2.3.3.5.1.4',
         'p': ['Ajustes razonables, Diseño Universal del Aprendizaje (DUA), educación inclusiva, estudiante con discapacidad.',
               'PIAR: Plan Individual de Ajustes Razonables.']},
        {'t': 'Acceso', 'i': 'fa-door-open', 'art': '2.3.3.5.2.3.3',
         'p': ['La entidad territorial garantiza el acceso oportuno y en igualdad de condiciones.']},
        {'t': 'El PIAR', 'i': 'fa-file-signature', 'art': '2.3.3.5.2.3.5',
         'p': ['Se construye con la valoración pedagógica, la familia y los docentes.',
               'Incluye los ajustes razonables por área y se revisa periódicamente.',
               'Después se firma un acta de acuerdo con la familia (2.3.3.5.2.3.6).']},
        {'t': 'No discriminación', 'i': 'fa-hand', 'art': '2.3.3.5.2.3.10',
         'p': ['Ningún establecimiento puede rechazar la matrícula de un estudiante por su discapacidad.']},
        {'q': 'Un colegio dice a una familia que no puede matricular a su hijo con discapacidad visual «porque no tiene docente de apoyo». ¿Qué dice la norma?',
         'o': ['Puede negarlo si no tiene los recursos.',
               'Ningún establecimiento puede rechazar la matrícula en razón de la discapacidad.',
               'Debe remitirlo a un colegio especial.',
               'Solo lo recibe si la familia paga el apoyo.'],
         'r': 1, 'art': '2.3.3.5.2.3.10',
         'e': 'El artículo 2.3.3.5.2.3.10 prohíbe rechazar la matrícula por discapacidad; los apoyos se gestionan con la entidad territorial y el PIAR.'},
    ],
    'ley-1618-2013': [
        {'t': 'Objeto', 'i': 'fa-universal-access', 'art': '1',
         'p': ['Garantizar el ejercicio efectivo de los derechos de las personas con discapacidad.',
               'Con medidas de inclusión, acción afirmativa y ajustes razonables, eliminando toda discriminación.']},
        {'t': 'Definiciones', 'i': 'fa-book', 'art': '2',
         'p': ['Inclusión social, acciones afirmativas, acceso y accesibilidad, barreras, ajustes razonables, entre otras.']},
        {'t': 'Derecho a la educación', 'i': 'fa-school', 'art': '11',
         'p': ['El MEN define la política y el esquema de atención educativa inclusiva.',
               'Las entidades territoriales y los establecimientos tienen obligaciones concretas: identificar, asignar apoyos y ajustar la evaluación.']},
        {'q': '¿Qué busca, según su objeto, la Ley 1618 de 2013?',
         'o': ['Crear colegios especiales separados.',
               'Garantizar el ejercicio efectivo de los derechos de las personas con discapacidad con medidas de inclusión y ajustes razonables.',
               'Reglamentar la jornada escolar.',
               'Definir el escalafón docente.'],
         'r': 1, 'art': '1', 'e': 'Así lo dice el artículo 1.'},
    ],
    'ley-2216-2022': [
        {'t': 'Objeto', 'i': 'fa-brain', 'art': '1',
         'p': ['Promover la educación inclusiva y el desarrollo integral de niños, niñas, adolescentes y jóvenes con trastornos específicos del aprendizaje.']},
        {'t': 'Qué es un trastorno específico del aprendizaje', 'i': 'fa-book-open-reader', 'art': '2',
         'p': ['Dificultades para recibir, procesar, analizar o memorizar información, que afectan lectura, escritura o cálculo.']},
        {'t': 'Formación docente y caracterización', 'i': 'fa-chalkboard-user', 'art': '3',
         'p': ['Planes territoriales de formación docente (art. 3).',
               'Diagnóstico y detección temprana de señales de alerta (art. 4).']},
        {'t': 'Atención en el aula regular', 'i': 'fa-people-roof', 'art': '6',
         'p': ['La atención no debe ser individualizada ni exclusiva: se busca la permanencia en el aula regular, con ajustes razonables.']},
        {'q': 'Según la Ley 2216 de 2022, ¿cómo debe ser la atención a un estudiante con dislexia?',
         'o': ['En un aula aparte, todo el año.',
               'Orientada a su permanencia en el aula regular, con ajustes razonables.',
               'Solo en jornada contraria.',
               'Solo con terapia externa.'],
         'r': 1, 'art': '6', 'e': 'El artículo 6 indica que la atención no debe ser individualizada ni exclusiva.'},
    ],
    'ley-1620-2013': [
        {'t': 'Objeto', 'i': 'fa-dove', 'art': '1',
         'p': ['Formar ciudadanos activos y promover la convivencia escolar, los derechos humanos, la educación para la sexualidad y la prevención de la violencia escolar.']},
        {'t': 'Definiciones', 'i': 'fa-book', 'art': '2',
         'p': ['Competencias ciudadanas, educación para la sexualidad, acoso escolar (bullying) y ciberacoso.']},
        {'t': 'Principios', 'i': 'fa-star', 'art': '5',
         'p': ['Participación, corresponsabilidad, autonomía, diversidad e integralidad.']},
        {'t': 'Comité Escolar de Convivencia', 'i': 'fa-people-group', 'art': '12',
         'p': ['Rector (lo preside), personero, docente orientador, coordinador, presidente del consejo de padres, presidente del consejo de estudiantes y un docente que lidere convivencia.',
               'Sus funciones están en el artículo 13.']},
        {'t': 'Responsabilidades', 'i': 'fa-list-check', 'art': '18',
         'p': ['Del establecimiento (art. 17), del rector (art. 18) y de los docentes (art. 19).',
               'El manual de convivencia (art. 21) y la familia (art. 22) también tienen su papel.']},
        {'t': 'Ruta de Atención Integral', 'i': 'fa-route', 'art': '30',
         'cita': 'La Ruta de Atención Integral tendrá como mínimo cuatro componentes: de promoción, de prevención, de atención y de seguimiento.',
         'p': ['Promoción, prevención, atención y seguimiento.',
               'Los protocolos (art. 31) empiezan con la identificación de la situación.']},
        {'q': '¿Quién preside el Comité Escolar de Convivencia?',
         'o': ['El coordinador de convivencia.', 'El rector del establecimiento.', 'El personero estudiantil.', 'El docente orientador.'],
         'r': 1, 'art': '12', 'cita': 'El rector del establecimiento educativo, quien preside el comité',
         'e': 'El artículo 12 lo establece; el coordinador hace parte del comité cuando exista el cargo.'},
    ],
    'decreto-1965-2013': [
        {'t': 'El comité en cada institución', 'i': 'fa-people-group', 'art': '22',
         'p': ['Todas las instituciones, oficiales y no oficiales, conforman su Comité Escolar de Convivencia.',
               'Sesiona como mínimo una vez cada dos meses (art. 23).']},
        {'t': 'Manual de convivencia', 'i': 'fa-book', 'art': '29',
         'p': ['Debe incluir las situaciones que afectan la convivencia, los protocolos y las medidas pedagógicas.']},
        {'t': 'Promoción y prevención', 'i': 'fa-seedling', 'art': '36',
         'p': ['Promoción: fomentar la convivencia y el clima escolar.',
               'Prevención (art. 37): intervenir a tiempo en comportamientos de riesgo.']},
        {'t': 'Tres tipos de situaciones', 'i': 'fa-layer-group', 'art': '40',
         'p': ['Tipo I: conflictos mal manejados y situaciones esporádicas sin daño al cuerpo o a la salud.',
               'Tipo II: agresión, acoso o ciberacoso repetido, o con daño sin incapacidad.',
               'Tipo III: presuntos delitos.']},
        {'t': 'Los protocolos', 'i': 'fa-route', 'art': '42',
         'p': ['Tipo I (art. 42): mediación pedagógica en el aula.',
               'Tipo II (art. 43): atención en salud si se requiere, aviso a las familias, comité.',
               'Tipo III (art. 44): informar de inmediato a la Policía Nacional y activar la ruta.']},
        {'q': 'Dos estudiantes discuten en el descanso y se empujan sin lastimarse; es la primera vez. ¿Qué tipo de situación es?',
         'o': ['Tipo I.', 'Tipo II.', 'Tipo III.', 'No es una situación de convivencia.'],
         'r': 0, 'art': '40',
         'e': 'Es un conflicto manejado inadecuadamente, esporádico y sin daño al cuerpo o a la salud: Tipo I (artículo 40, numeral 1).'},
    ],
    'ley-1098-2006': [
        {'t': 'Sujetos de derechos', 'i': 'fa-children', 'art': '3',
         'p': ['Todas las personas menores de 18 años.',
               'Niño o niña: de 0 a 12 años; adolescente: de 12 a 18 años.']},
        {'t': 'Principios', 'i': 'fa-star', 'art': '8',
         'p': ['Protección integral (art. 7), interés superior (art. 8), prevalencia de derechos (art. 9) y corresponsabilidad (art. 10).']},
        {'t': 'Derecho a la educación', 'i': 'fa-school', 'art': '28',
         'p': ['Educación de calidad, obligatoria por parte del Estado en un año de preescolar y nueve de básica.']},
        {'t': 'Obligaciones de las instituciones', 'i': 'fa-list-check', 'art': '42',
         'p': ['Especiales (art. 42), ética fundamental (art. 43) y complementarias (art. 44).',
               'Por ejemplo: detectar y reportar casos de maltrato, abuso o explotación.']},
        {'t': 'Sanciones prohibidas', 'i': 'fa-ban', 'art': '45',
         'p': ['Directivos y docentes no pueden imponer sanciones que conlleven maltrato físico o psicológico.']},
        {'q': 'Un docente quiere castigar a un grupo dejándolo sin descanso y gritándole frente a otros cursos. ¿Qué dice el Código de Infancia y Adolescencia?',
         'o': ['Está permitido si el manual lo dice.',
               'Están prohibidas las sanciones crueles, humillantes o degradantes.',
               'Solo lo puede hacer el coordinador.',
               'Es válido con aviso a los padres.'],
         'r': 1, 'art': '45', 'e': 'El artículo 45 prohíbe las sanciones que conlleven maltrato físico o psicológico de los estudiantes.'},
    ],
    'decreto-1286-2005': [
        {'t': 'Objeto', 'i': 'fa-people-roof', 'art': '1',
         'p': ['Promover y facilitar la participación efectiva de los padres de familia en el mejoramiento educativo.']},
        {'t': 'Derechos y deberes', 'i': 'fa-scale-balanced', 'art': '2',
         'p': ['Derechos (art. 2): conocer el PEI, el manual, la evaluación; participar; recibir información.',
               'Deberes (art. 3): matricular, cumplir el manual, acompañar el proceso.']},
        {'t': 'Asamblea general de padres', 'i': 'fa-users', 'art': '4',
         'p': ['La conforman todos los padres de familia; se reúne mínimo dos veces al año.']},
        {'t': 'Consejo de padres', 'i': 'fa-user-group', 'art': '5',
         'p': ['Órgano de participación para asegurar la continua participación de los padres.',
               'Se conforma en todos los establecimientos (art. 6) y elige a los dos representantes al Consejo Directivo (art. 8).']},
        {'t': 'Asociación de padres', 'i': 'fa-building', 'art': '9',
         'p': ['Entidad de derecho privado sin ánimo de lucro, que se constituye por decisión libre de los padres.']},
        {'q': '¿Quién elige a los representantes de los padres de familia ante el Consejo Directivo?',
         'o': ['El rector.', 'El consejo de padres de familia.', 'La asociación de padres, siempre.', 'Los docentes.'],
         'r': 1, 'art': '8', 'e': 'El artículo 8: el consejo de padres, en reunión convocada por el rector, elige a los dos representantes.'},
    ],
    'ley-2025-2020': [
        {'t': 'Objeto', 'i': 'fa-people-roof', 'art': '1',
         'p': ['Fomentar la participación de padres, madres y cuidadores en la formación integral de los estudiantes.']},
        {'t': 'Obligación de las instituciones', 'i': 'fa-school', 'art': '2',
         'p': ['Las instituciones públicas y privadas implementan las escuelas para padres y madres de familia y cuidadores.',
               'Se articulan con el PEI (art. 3).']},
        {'t': 'Compromiso en la matrícula', 'i': 'fa-file-signature', 'art': '4',
         'p': ['Desde el inicio del año, en la matrícula, las familias firman su compromiso de participar.']},
        {'t': 'Contenidos', 'i': 'fa-list', 'art': '5',
         'p': ['Los define la institución con el Consejo Directivo, según su contexto (derechos, crianza, prevención, salud, entre otros).']},
        {'q': '¿En qué momento firman las familias su compromiso de participar en la escuela para padres?',
         'o': ['Al final del año.', 'En el formato de matrícula, desde el inicio del año académico.', 'Solo si hay problemas de convivencia.', 'Nunca: es voluntario.'],
         'r': 1, 'art': '4', 'e': 'Así lo dispone el artículo 4 (obligatoriedad).'},
    ],
    'decreto-459-2024': [
        {'t': 'Alianza Familias-Escuela', 'i': 'fa-handshake', 'art': '2.3.4.1.1.1',
         'p': ['Reglamenta la Ley 2025 de 2020 y crea la Alianza Familias-Escuela por el desarrollo integral.',
               'Se incorporó al Decreto 1075 de 2015 (Título 2.3.4, Capítulo 1).']},
        {'t': 'Finalidad y principios', 'i': 'fa-bullseye', 'art': '2.3.4.1.1.2',
         'p': ['Fortalecer el vínculo entre familias e instituciones para el desarrollo integral.',
               'Sus principios están en el artículo 2.3.4.1.1.4.']},
        {'t': 'Articulación con el PEI', 'i': 'fa-sitemap', 'art': '2.3.4.1.1.7',
         'p': ['La alianza se integra al PEI y al plan de mejoramiento institucional.']},
        {'t': 'Responsabilidades', 'i': 'fa-list-check', 'art': '2.3.4.1.2.3',
         'p': ['Del MEN, de las secretarías, de los establecimientos y de las familias (2.3.4.1.2.1 a 2.3.4.1.2.4).']},
        {'q': '¿Qué norma reglamenta el Decreto 459 de 2024?',
         'o': ['La Ley 1620 de 2013.', 'La Ley 2025 de 2020 (escuelas para padres, madres y cuidadores).', 'El Decreto 1278 de 2002.', 'La Ley 715 de 2001.'],
         'r': 1, 'art': '2.3.4.1.1.1', 'e': 'El Decreto 459 de 2024 desarrolla la Ley 2025 de 2020 con la Alianza Familias-Escuela.'},
    ],
    'decreto-4791-2008': [
        {'t': 'Qué es el Fondo de Servicios Educativos', 'i': 'fa-coins', 'art': '2',
         'p': ['Cuentas contables creadas por la ley para gestionar y ejecutar los recursos de los establecimientos estatales.',
               'Carece de personería jurídica (art. 4).']},
        {'t': 'Quién lo administra', 'i': 'fa-user-tie', 'art': '3',
         'p': ['El rector o director rural, en coordinación con el Consejo Directivo.',
               'El rector es el ordenador del gasto (art. 4).']},
        {'t': 'Consejo Directivo y rector', 'i': 'fa-people-group', 'art': '5',
         'p': ['Consejo Directivo (art. 5): aprueba el presupuesto, reglamenta la contratación menor, verifica.',
               'Rector (art. 6): elabora el presupuesto, ejecuta, rinde cuentas y publica informes.']},
        {'t': 'En qué se puede gastar', 'i': 'fa-cart-shopping', 'art': '11',
         'p': ['Solo en conceptos con estricta relación con el PEI.',
               'Hay prohibiciones expresas (art. 13).']},
        {'t': 'Contratación', 'i': 'fa-file-contract', 'art': '17',
         'cita': 'cuando supere la cuantía de veinte (20) salarios mínimos legales mensuales vigentes.',
         'p': ['Por encima de 20 SMMLV: estatuto contractual de la administración pública.',
               'Por debajo: el reglamento que expide el Consejo Directivo.']},
        {'q': 'La institución va a comprar material didáctico por un valor menor a 20 SMMLV con recursos del FSE. ¿Qué procedimiento sigue?',
         'o': ['El estatuto contractual completo (licitación).',
               'El reglamento de contratación expedido por el Consejo Directivo.',
               'Ninguno: el rector compra directamente sin reglas.',
               'Lo decide la asociación de padres.'],
         'r': 1, 'art': '17',
         'e': 'El artículo 17: si la cuantía es inferior a 20 SMMLV se siguen los procedimientos del reglamento expedido por el Consejo Directivo.'},
    ],
    'decreto-4807-2011': [
        {'t': 'Objeto', 'i': 'fa-hand-holding-dollar', 'art': '1',
         'p': ['Reglamenta la gratuidad educativa para los estudiantes de las instituciones estatales, de transición a undécimo.']},
        {'t': 'Alcance de la gratuidad', 'i': 'fa-ban', 'art': '2',
         'p': ['Exención del pago de derechos académicos y servicios complementarios.',
               'Las instituciones no pueden cobrar por esos conceptos a los beneficiarios.']},
        {'t': 'Financiación y giro', 'i': 'fa-building-columns', 'art': '3',
         'p': ['Con recursos del SGP para calidad (gratuidad).',
               'El MEN los gira directamente a los Fondos de Servicios Educativos (art. 6).']},
        {'q': '¿En qué consiste la gratuidad educativa según el Decreto 4807 de 2011?',
         'o': ['En entregar uniformes gratis.',
               'En la exención del pago de derechos académicos y servicios complementarios.',
               'En el transporte escolar gratuito.',
               'En becas para la universidad.'],
         'r': 1, 'art': '2', 'e': 'El artículo 2 define así el alcance de la gratuidad.'},
    ],
    'd1075-preescolar': [
        {'t': 'Un derecho impostergable', 'i': 'fa-child-reaching', 'art': '2.3.3.2.1.1',
         'cita': 'la educación inicial es un derecho impostergable de las niñas y los niños menores de seis (6) años',
         'p': ['Hace parte del servicio educativo (art. 2 de la Ley 115) y se da en el marco de la atención integral.',
               'Sus experiencias se apoyan en el juego, las expresiones artísticas, la literatura y la exploración del medio.']},
        {'t': 'Principios de la educación inicial', 'i': 'fa-compass', 'art': '2.3.3.2.1.2',
         'p': ['Universalidad, equidad, complementariedad, corresponsabilidad, intersectorialidad, e inclusión y diversidad.',
               'Los principios pedagógicos de integralidad, participación y lúdica vienen del Decreto 2247 de 1997 y los recogen los Lineamientos de Preescolar.']},
        {'t': 'Dos ciclos y tres grados', 'i': 'fa-stairs', 'art': '2.3.3.2.2.1.2',
         'cita': 'El segundo ciclo corresponde a los tres grados de la educación preescolar a la cual se refieren los artículos 15 y 18 de la Ley 115 de 1994, estos son, prejardín, jardín y transición.',
         'p': ['Primer ciclo: desde el nacimiento hasta antes de los tres años. Segundo ciclo: de los tres hasta antes de los seis.',
               'Transición es el grado obligatorio. Prejardín y jardín: máximo 20 niños por docente en zona urbana y 15 en zona rural.']},
        {'t': 'Ingreso sin pruebas', 'i': 'fa-door-open', 'art': '2.3.3.2.2.1.4',
         'cita': 'No estará sujeto a ningún tipo de prueba de admisión o examen psicológico o de conocimientos',
         'p': ['El ingreso se puede dar en cualquier momento del año, mientras el niño sea menor de seis años.',
               'Si falta algún documento, la matrícula se formaliza de todas maneras y el prestador ayuda a conseguirlo.']},
        {'t': 'La edad es un referente', 'i': 'fa-cake-candles', 'art': '2.3.3.2.2.2.1',
         'cita': 'En ningún caso se podrá exigir a las niñas y los niños la vinculación previa a servicios de educación inicial o la realización de los grados prejardín y jardín como requisito para ingresar al grado obligatorio de transición.',
         'p': ['El ingreso a transición se promueve a los cinco años, pero esa edad no es un criterio para restringir el acceso.',
               'Con un niño de seis años o más que no hizo transición: se admite en el grado de básica que corresponde, con nivelación (art. 2.3.3.2.2.2.2).']},
        {'t': 'Valoración cualitativa', 'i': 'fa-magnifying-glass', 'art': '2.3.3.2.2.3.4',
         'cita': 'El resultado de la valoración y seguimiento se expresará en informes descriptivos y periódicos de corte cualitativo',
         'p': ['Se valora mediante la observación y la escucha pedagógica, y se documenta el proceso de cada niño.',
               'La documentación presta especial atención a las alertas del desarrollo, en articulación con el sector salud.']},
        {'t': 'No se reprueba', 'i': 'fa-forward', 'art': '2.3.3.2.2.3.4',
         'cita': 'La promoción del grado de transición al grado de primero será automática.',
         'p': ['En la educación inicial no se reprueban grados ni actividades.',
               'Los establecimientos facilitan la continuidad de la trayectoria educativa de los niños que vienen de la educación inicial (art. 2.3.3.2.2.2.3).']},
        {'q': 'En febrero llega una familia a matricular en transición a su hija de cinco años. La institución oficial pide un examen de aprestamiento y el certificado de jardín. ¿Qué dice la norma?',
         'o': ['Que la institución puede pedir ambos para organizar los grupos.',
               'Que no puede pedir ninguno de los dos: el ingreso no está sujeto a pruebas y no se puede exigir haber cursado jardín.',
               'Que puede pedir el certificado de jardín, pero no el examen.',
               'Que solo puede pedirlos si la niña llega después de iniciado el año.'],
         'r': 1, 'art': '2.3.3.2.2.1.4',
         'cita': 'No estará sujeto a ningún tipo de prueba de admisión o examen psicológico o de conocimientos',
         'e': 'El artículo 2.3.3.2.2.1.4 prohíbe las pruebas de admisión, y el 2.3.3.2.2.2.1 prohíbe exigir prejardín o jardín como requisito para transición.'},
        {'q': 'En noviembre, la docente de transición dice que un niño debe repetir el grado porque todavía no lee. ¿Qué responde la coordinación?',
         'o': ['Que lo repita, para que llegue mejor preparado a primero.',
               'Que la promoción de transición a primero es automática: lo que corresponde es un informe cualitativo y acompañar su paso a primero.',
               'Que lo decida el consejo académico con una prueba de lectura.',
               'Que pase a primero solo si la familia firma un compromiso.'],
         'r': 1, 'art': '2.3.3.2.2.3.4',
         'cita': 'En la educación inicial no se reprueban grados ni actividades.',
         'e': 'El artículo 2.3.3.2.2.3.4 dice que en la educación inicial no se reprueban grados ni actividades y que la promoción de transición a primero es automática.'},
    ],    'ley-1651-2013': [
        {'t': 'La ley de bilingüismo', 'i': 'fa-language', 'art': '2',
         'cita': 'Desarrollar las habilidades comunicativas para leer, comprender, escribir, escuchar, hablar y expresarse correctamente en una lengua extranjera.',
         'p': ['La Ley 1651 de 2013 no crea un sistema aparte: modifica los artículos 13, 20, 21, 22, 30 y 38 de la Ley 115 de 1994.',
               'El artículo 2 agrega este objetivo general a la educación básica (literal g del artículo 20 de la Ley 115).']},
        {'t': 'Desde la básica primaria', 'i': 'fa-child', 'art': '3',
         'cita': 'El desarrollo de habilidades de conversación, lectura y escritura al menos en una lengua extranjera.',
         'p': ['Es el nuevo literal m) del artículo 21 de la Ley 115: objetivos de los cinco primeros grados de la básica.',
               'El artículo 4 deja el mismo texto en el literal l) del artículo 22, para la básica secundaria.']},
        {'t': 'Igualdad de oportunidades', 'i': 'fa-scale-balanced', 'art': '1',
         'cita': 'con especial énfasis en los departamentos que tengan bajos niveles de cobertura en educación',
         'p': ['El artículo 1 añade el literal j) al artículo 13 de la Ley 115: desarrollar competencias que den acceso, en igualdad y equidad, a la educación superior y al mundo laboral.',
               'El bilingüismo se presenta como una herramienta de equidad, no como un privilegio de algunos colegios.']},
        {'t': 'Calidad en la enseñanza de idiomas', 'i': 'fa-certificate', 'art': '6',
         'cita': 'sólo podrán contratar la enseñanza de idiomas con organizaciones que cuenten con los certificados de calidad previstos en el presente artículo',
         'p': ['Las instituciones de educación para el trabajo y el desarrollo humano que ofrezcan idiomas deben tener certificación de calidad de la institución y del programa.',
               'Las entidades del Estado solo pueden contratar la enseñanza de idiomas con organizaciones certificadas.']},
        {'t': 'Prelación del inglés y respeto a los pueblos', 'i': 'fa-earth-americas', 'art': '8',
         'cita': 'sin perjuicio de la educación especial que debe garantizarse a los pueblos indígenas y tribales',
         'p': ['El Gobierno reglamenta la ley dando prelación al fomento de la lengua inglesa en los establecimientos oficiales.',
               'Esa prelación no desplaza las lenguas nativas: la etnoeducación de los pueblos indígenas y tribales se sigue garantizando.']},
        {'t': 'Financiación y gradualidad', 'i': 'fa-hourglass-half', 'art': '7',
         'cita': 'deberá explicitar los períodos de transición y gradualidad que se requieren para el cumplimiento de la misma',
         'p': ['El Gobierno Nacional debe financiar los costos de la implementación.',
               'La ley rige desde su promulgación (artículo 9) y deroga lo que le sea contrario.']},
        {'q': 'En una sede rural de básica primaria, el rector propone dejar inglés solo para secundaria porque «la Ley 115 no lo pide en primaria». ¿Qué responde usted?',
         'o': ['Que tiene razón: la lengua extranjera solo es objetivo de la secundaria.',
               'Que la Ley 1651 modificó el artículo 21 de la Ley 115: el desarrollo de habilidades en al menos una lengua extranjera también es objetivo de la básica primaria.',
               'Que depende de si la secretaría de educación asigna un docente licenciado en inglés.',
               'Que el inglés en primaria es voluntario y lo decide cada familia.'],
         'r': 1, 'art': '3',
         'cita': 'El desarrollo de habilidades de conversación, lectura y escritura al menos en una lengua extranjera.',
         'e': 'El artículo 3 de la Ley 1651 modificó el literal m) del artículo 21 de la Ley 115, que fija los objetivos de los cinco primeros grados.'},
        {'q': 'En una institución etnoeducativa wayuu, un docente dice que, como el inglés tiene prelación, debe reemplazar las clases de wayuunaiki. ¿Qué dice la Ley 1651?',
         'o': ['Que sí: la ley da prelación al inglés sobre cualquier otra lengua.',
               'Que solo se puede mantener el wayuunaiki si la comunidad lo pide por escrito.',
               'Que la prelación del inglés no afecta la educación especial que se debe garantizar a los pueblos indígenas y tribales.',
               'Que el wayuunaiki cuenta como la lengua extranjera de la institución.'],
         'r': 2, 'art': '8',
         'cita': 'sin perjuicio de la educación especial que debe garantizarse a los pueblos indígenas y tribales',
         'e': 'El artículo 8 da prelación al fomento del inglés en los establecimientos oficiales, pero «sin perjuicio» de la educación de los pueblos indígenas y tribales.'},
    ],
    'ley-1549-2012': [
        {'t': '¿Qué es la educación ambiental?', 'i': 'fa-leaf', 'art': '1',
         'cita': 'un proceso dinámico y participativo, orientado a la formación de personas críticas y reflexivas',
         'p': ['Forma personas capaces de comprender los problemas ambientales de su localidad, su región y el país.',
               'Y de participar en propuestas técnicas, políticas y pedagógicas que transformen su realidad.']},
        {'t': 'Un derecho y una responsabilidad', 'i': 'fa-people-group', 'art': '2',
         'cita': 'Todas las personas tienen el derecho y la responsabilidad de participar directamente en procesos de educación ambiental',
         'p': ['La educación ambiental no es solo para los estudiantes: incluye a familias, docentes y comunidad.',
               'Busca un marco ético de valoración y respeto por el ambiente.']},
        {'t': 'Para qué existe la ley', 'i': 'fa-bullseye', 'art': '3',
         'cita': 'fortalecer la institucionalización de la Política Nacional de Educación Ambiental',
         'p': ['Lleva la política al desarrollo territorial: departamentos, municipios y corporaciones autónomas regionales.',
               'Los artículos 4 a 6 reparten responsabilidades entre las entidades nacionales y territoriales.']},
        {'t': 'El PRAE dentro del PEI', 'i': 'fa-school', 'art': '7',
         'cita': 'procesos formativos para el fortalecimiento de los Proyectos Ambientales Escolares (PRAE), en el marco de los PEI',
         'p': ['El MEN, con las secretarías de educación, acompaña a los colegios públicos y privados de preescolar, básica y media.',
               'El PRAE no es un proyecto suelto: hace parte del Proyecto Educativo Institucional.']},
        {'t': 'Problemas reales del contexto', 'i': 'fa-water', 'art': '8',
         'cita': 'cambio climático, biodiversidad, agua, manejo de suelo, gestión del riesgo y gestión integral de residuos sólidos',
         'p': ['El PRAE incorpora de manera transversal los problemas ambientales del diagnóstico de cada contexto.',
               'Desarrolla competencias básicas y ciudadanas para decidir de forma ética y responsable.']},
        {'q': 'Un colegio celebra cada año el «día del medio ambiente» con carteleras y lo reporta como su PRAE. ¿Qué le falta según la Ley 1549?',
         'o': ['Nada: una celebración anual cumple con la ley.',
               'Que lo dirija exclusivamente el docente de ciencias naturales.',
               'Incorporar de manera transversal, a las dinámicas curriculares, problemas ambientales de su propio contexto con proyectos concretos.',
               'Que lo apruebe el Ministerio de Ambiente.'],
         'r': 2, 'art': '8',
         'cita': 'incorporarán, a las dinámicas curriculares de los establecimientos educativos, de manera transversal',
         'e': 'El artículo 8 pide que el PRAE lleve al currículo, de manera transversal, problemas ambientales del diagnóstico del contexto, con proyectos concretos.'},
    ],
    'd1075-ambiental': [
        {'t': 'Todos los colegios tienen PRAE', 'i': 'fa-seedling', 'art': '2.3.3.4.1.1.1',
         'cita': 'incluirán dentro de sus proyectos educativos institucionales, proyectos ambientales, escolares',
         'p': ['Aplica a los establecimientos oficiales y privados de preescolar, básica y media.',
               'Se hace en el marco de diagnósticos ambientales locales, regionales o nacionales, para ayudar a resolver problemas concretos.']},
        {'t': 'Los principios', 'i': 'fa-compass', 'art': '2.3.3.4.1.1.2',
         'cita': 'Debe estar presente en todos los componentes del currículo.',
         'p': ['Interculturalidad, formación en valores, regionalización, interdisciplina, participación y formación para la democracia, la gestión y la resolución de problemas.']},
        {'t': 'Responsabilidad compartida', 'i': 'fa-handshake', 'art': '2.3.3.4.1.1.3',
         'cita': 'tienen una responsabilidad compartida en el diseño y desarrollo del Proyecto Ambiental Escolar',
         'p': ['Estudiantes, familias, docentes y comunidad participan a través del gobierno escolar.',
               'El colegio busca apoyo en universidades y en organismos públicos y privados de la región.']},
        {'t': 'Se evalúa cada año', 'i': 'fa-clipboard-check', 'art': '2.3.3.4.1.2.3',
         'cita': 'por lo menos una vez al año',
         'p': ['La evalúan el consejo directivo y la secretaría de educación, con la comunidad educativa.',
               'Se mira el impacto en la calidad de vida y en los problemas del diagnóstico ambiental.']},
        {'t': 'Servicio social en educación ambiental', 'i': 'fa-hands-holding-circle', 'art': '2.3.3.4.1.2.4',
         'cita': 'podrán prestar el servicio social obligatorio previsto en los artículos 66 y 97 de la Ley 115 de 1994 en educación ambiental',
         'p': ['Los estudiantes de media pueden apoyar el PRAE, los grupos ecológicos escolares o actividades comunitarias.']},
        {'q': 'En el consejo directivo se propone que el PRAE lo diseñe y ejecute solo el docente de ciencias naturales, para no «quitar tiempo» a las demás áreas. ¿Qué dice la norma?',
         'o': ['Que es correcto: el PRAE es un proyecto del área de ciencias naturales.',
               'Que estudiantes, padres, docentes y comunidad tienen una responsabilidad compartida en su diseño y desarrollo, a través del gobierno escolar.',
               'Que el PRAE lo diseña la secretaría de educación y el colegio solo lo aplica.',
               'Que el PRAE es voluntario en los colegios privados.'],
         'r': 1, 'art': '2.3.3.4.1.1.3',
         'cita': 'tienen una responsabilidad compartida en el diseño y desarrollo del Proyecto Ambiental Escolar',
         'e': 'El artículo 2.3.3.4.1.1.3 reparte la responsabilidad entre toda la comunidad educativa, y el 2.3.3.4.1.1.2 pide que la educación ambiental esté en todos los componentes del currículo.'},
    ],
}
