"""Lecciones de cada tema para la página de unidad (como Khan Academy): Guía → Video → Presentación → Texto oficial → Reto.

Cada tema del banco puede llevar presentaciones de normas («n:<slug>») o de documentos del MEN («m:<slug>»).
Lo que no queda en ningún tema de la unidad aparece al final como «Más lecciones de la unidad».
"""
from django.urls import reverse

from . import normas as N
from . import referentes as R

# Tema (como está en el banco de preguntas) -> lecciones. Si el tema no está aquí, no lleva presentaciones propias.
TEMA_LECCIONES = {
    # Conocimientos normativos
    'Constitución y Ley 115': ['n:constitucion-1991', 'n:ley-115-1994'],
    'Convivencia escolar (Ley 1620)': ['n:ley-1620-2013', 'n:decreto-1965-2013'],
    'Derecho de petición': ['n:ley-1755-2015'],
    'Estatutos docentes': ['n:decreto-1278-2002', 'n:decreto-2277-1979'],
    'Evaluación y promoción (Decreto 1290)': ['n:decreto-1290-2009'],
    'Fondos de servicios y gratuidad': ['n:decreto-4791-2008', 'n:decreto-4807-2011'],
    'Inclusión (Decreto 1421)': ['n:decreto-1421-2017', 'n:ley-1618-2013', 'n:ley-2216-2022'],
    'Infancia y adolescencia (Ley 1098)': ['n:ley-1098-2006'],
    'Jornada y asignación académica': ['n:decreto-1850-2002'],
    'Ley 715 y Decreto 1075': ['n:ley-715-2001'],
    'PEI y gobierno escolar': ['n:decreto-1860-1994'],
    'Participación de las familias': ['n:decreto-1286-2005', 'n:ley-2025-2020'],
    'Referentes de calidad del MEN': ['m:estandares-basicos', 'm:dba-matematicas', 'm:lineamientos-matematicas'],
    'Régimen disciplinario': ['n:ley-1952-2019'],
    'Servicio social y proyectos obligatorios': ['n:ley-115-1994'],
    # Conocimientos disciplinares (matemáticas)
    'Procesos generales': ['m:estandares-matematicas', 'm:lineamientos-matematicas'],
    'Didáctica de las matemáticas': ['m:lineamientos-matematicas'],
    'Didáctica del pensamiento numérico': ['m:estandares-matematicas'],
    'Didáctica del pensamiento espacial': ['m:estandares-matematicas'],
    'Didáctica del pensamiento métrico': ['m:estandares-matematicas'],
    'Didáctica del pensamiento aleatorio': ['m:estandares-matematicas'],
    'Didáctica del pensamiento variacional': ['m:estandares-matematicas'],
    # Pedagogía
    'Evaluación': ['n:decreto-1290-2009'],
    'Inclusión': ['n:decreto-1421-2017'],
    'Planeación': ['m:dba-matematicas', 'm:estandares-basicos'],
    'Convivencia en el aula': ['m:competencias-ciudadanas', 'n:ley-1620-2013'],
    'Familias': ['n:ley-2025-2020'],
    'Resultados': ['m:guia-34'],
    # Gestión
    'Mejoramiento institucional': ['m:guia-34'],
    'Gestión académica': ['m:guia-34', 'n:decreto-1290-2009'],
    'Gestión comunitaria': ['m:guia-34', 'n:ley-2025-2020'],
    'Liderazgo pedagógico': ['m:guia-34'],
    'Gobierno escolar': ['n:decreto-1860-1994', 'n:ley-115-1994'],
    'PEI y currículo': ['n:ley-115-1994', 'n:decreto-1860-1994'],
    'Talento humano': ['n:decreto-1278-2002'],
    # Convivencia
    'Acoso escolar': ['n:ley-1620-2013'],
    'Ruta de atención (Ley 1620)': ['n:ley-1620-2013', 'n:decreto-1965-2013'],
    'Manual de convivencia': ['n:decreto-1965-2013'],
    'Prevención': ['n:decreto-1965-2013'],
    'Enfoque restaurativo': ['m:competencias-ciudadanas'],
    # Juicio situacional
    'Convivencia y protección de derechos': ['n:ley-1098-2006', 'n:ley-1620-2013'],
    'Evaluación y reclamos': ['n:decreto-1290-2009'],
    'Inclusión en situaciones reales': ['n:decreto-1421-2017'],
    'Peticiones y respuestas': ['n:ley-1755-2015'],
    'Recursos y gratuidad': ['n:decreto-4791-2008'],
    'Diálogo con las familias': ['n:ley-2025-2020'],
    # Saberes de orientación escolar (docente orientador)
    'El servicio de orientación escolar': ['n:decreto-1860-1994', 'n:ley-115-1994', 'n:decreto-1850-2002'],
    'El orientador en la convivencia escolar': ['n:ley-1620-2013'],
    'Detección, protocolos y remisión': ['n:decreto-1965-2013', 'n:ley-1098-2006'],
    'Confidencialidad, registro y seguimiento': ['n:decreto-1965-2013', 'n:ley-1620-2013'],
    'Proyecto de vida y orientación socio-ocupacional': ['n:ley-115-1994', 'n:decreto-1860-1994'],
    'Educación para la sexualidad y proyectos pedagógicos': ['n:ley-1620-2013', 'n:ley-115-1994'],
    'Inclusión y PIAR desde la orientación': ['n:decreto-1421-2017'],
    'Familias y escuela para padres': ['n:ley-2025-2020', 'n:decreto-459-2024'],
    # Saberes de lengua castellana (docente de lenguaje)
    'Referentes del área de lenguaje': ['m:lineamientos-lenguaje', 'm:estandares-lenguaje', 'm:dba-lenguaje', 'n:ley-115-1994'],
    'Enfoque y competencias del lenguaje': ['m:lineamientos-lenguaje'],
    'Comprensión e interpretación textual': ['m:lineamientos-lenguaje', 'm:estandares-lenguaje'],
    'Producción textual': ['m:estandares-lenguaje', 'm:dba-lenguaje'],
    'Literatura y formación de lectores': ['m:estandares-lenguaje', 'm:lineamientos-lenguaje'],
    'Medios de comunicación y otros sistemas simbólicos': ['m:estandares-lenguaje'],
    'Ética de la comunicación y diversidad': ['m:estandares-lenguaje', 'm:lineamientos-lenguaje'],
    'Sistemas de significación y metacognición': ['m:lineamientos-lenguaje', 'm:dba-lenguaje'],
    # Saberes de educación preescolar (docente de preescolar)
    'El preescolar en la ley y la educación inicial': ['n:d1075-preescolar', 'n:ley-115-1994'],
    'Principios pedagógicos: integralidad, participación y lúdica': ['m:lineamientos-preescolar'],
    'Dimensiones del desarrollo infantil': ['m:lineamientos-preescolar', 'm:dba-transicion'],
    'Actividades rectoras: juego, arte, literatura y exploración': ['m:bases-curriculares'],
    'Propósitos de la educación inicial y DBA de transición': ['m:dba-transicion', 'm:bases-curriculares'],
    'Lenguaje, lectura y escritura emergente': ['m:bases-curriculares', 'm:dba-transicion'],
    'Planear en preescolar: indagar, proyectar, vivir y valorar': ['m:bases-curriculares', 'm:lineamientos-preescolar'],
    'Valoración del desarrollo, transiciones y familia': ['n:d1075-preescolar', 'n:ley-2025-2020'],
    # Saberes de básica primaria (docente de primaria)
    'La básica primaria en la Ley General de Educación': ['n:ley-115-1994'],
    'Estándares y DBA para planear en primaria': ['m:estandares-basicos', 'm:dba-matematicas', 'm:dba-lenguaje'],
    'Alfabetización inicial y lectura en primaria': ['m:lineamientos-lenguaje', 'm:dba-lenguaje'],
    'Pensamiento matemático en primaria': ['m:estandares-matematicas', 'm:dba-matematicas'],
    'Ciencias naturales y sociales en primaria': ['m:dba-naturales', 'm:estandares-basicos'],
    'Proyectos pedagógicos e integración curricular': ['n:decreto-1860-1994'],
    'Evaluación formativa y promoción en primaria': ['n:decreto-1290-2009'],
    'Inclusión, convivencia y ciudadanía en primaria': ['n:decreto-1421-2017', 'm:competencias-ciudadanas'],
    # Saberes de inglés (docente de inglés)
    'Referentes y política de bilingüismo': ['n:ley-1651-2013', 'n:ley-115-1994'],
    'Bilingüismo, lengua extranjera y niveles del MCER': ['m:estandares-ingles'],
    'Competencia comunicativa en inglés': ['m:estandares-ingles'],
    'Habilidades de comprensión: escucha y lectura': ['m:estandares-ingles', 'm:dba-ingles-primaria'],
    'Habilidades de producción: escritura, monólogo y conversación': ['m:dba-ingles-primaria', 'm:curriculo-ingles'],
    'Estándares y DBA de inglés para planear': ['m:dba-ingles-primaria', 'm:estandares-ingles'],
    'Currículo sugerido: ejes, tareas, proyectos y problemas': ['m:curriculo-ingles'],
    'Evaluación y uso del inglés en el aula': ['n:decreto-1290-2009', 'm:curriculo-ingles'],
    # Saberes de ciencias naturales y educación ambiental (docente de ciencias naturales)
    'Referentes y sentido del área de ciencias naturales': ['n:ley-115-1994', 'm:lineamientos-naturales'],
    'Estándares de ciencias naturales: columnas y entornos': ['m:estandares-naturales'],
    'Pensamiento científico e indagación': ['m:estandares-naturales', 'm:lineamientos-naturales'],
    'Entorno vivo: procesos biológicos': ['m:dba-naturales', 'm:estandares-naturales'],
    'Entorno físico: procesos químicos y físicos': ['m:dba-naturales', 'm:estandares-naturales'],
    'Ciencia, tecnología y sociedad': ['m:lineamientos-naturales', 'm:estandares-naturales'],
    'Educación ambiental y PRAE': ['n:ley-1549-2012', 'n:d1075-ambiental'],
    'Didáctica y evaluación en ciencias': ['n:decreto-1290-2009', 'm:dba-naturales'],
    # Saberes de física (docente de física)
    'La física en el currículo y sus referentes': ['n:ley-115-1994', 'm:estandares-naturales'],
    'Cinemática: describir el movimiento': ['m:dba-naturales'],
    'Dinámica: fuerzas y leyes de Newton': ['m:dba-naturales', 'm:estandares-naturales'],
    'Trabajo, energía y su conservación': ['m:dba-naturales'],
    'Fluidos y termodinámica': ['m:dba-naturales', 'm:estandares-naturales'],
    'Ondas, sonido y luz': ['m:dba-naturales'],
    'Electricidad y magnetismo': ['m:dba-naturales', 'm:estandares-naturales'],
    'Didáctica y evaluación de la física': ['n:decreto-1290-2009', 'm:lineamientos-naturales'],
    # Saberes de química (docente de química)
    'La química en el currículo y sus referentes': ['n:ley-115-1994', 'm:estandares-naturales'],
    'Materia: propiedades, estados y mezclas': ['m:dba-naturales'],
    'Estructura atómica y tabla periódica': ['m:estandares-naturales'],
    'Enlace químico y nomenclatura inorgánica': ['m:dba-naturales'],
    'Reacciones químicas y estequiometría': ['m:dba-naturales', 'm:estandares-naturales'],
    'Soluciones, gases, equilibrio y pH': ['m:dba-naturales', 'm:estandares-naturales'],
    'Química orgánica y biomoléculas': ['m:dba-naturales'],
    'Didáctica, laboratorio seguro y química ambiental': ['n:decreto-1290-2009', 'n:d1075-ambiental'],
    # Saberes de ciencias sociales (docente de ciencias sociales)
    'Referentes y sentido del área de ciencias sociales': ['n:ley-115-1994', 'm:lineamientos-sociales'],
    'Lineamientos: ejes generadores y enfoque problematizador': ['m:lineamientos-sociales'],
    'Estándares de ciencias sociales: columnas y relaciones': ['m:estandares-sociales'],
    'Historia de Colombia y pensamiento histórico': ['n:ley-1874-2017', 'm:dba-sociales'],
    'Geografía: relaciones espaciales y ambientales': ['m:dba-sociales', 'm:estandares-sociales'],
    'Constitución, democracia y participación': ['n:constitucion-1991', 'm:competencias-ciudadanas'],
    'Cátedra de la Paz y Cátedra de Estudios Afrocolombianos': ['n:ley-1732-2014', 'n:d1075-catedra-paz',
                                                                'n:d1075-afrocolombianos'],
    'Didáctica y evaluación en ciencias sociales': ['n:decreto-1290-2009', 'm:dba-sociales'],
    # Filosofía (docente de aula · media): Documento N.° 14 del MEN y normas comunes
    'La filosofía en la media y sus referentes': ['n:ley-115-1994', 'm:orientaciones-filosofia'],
    'Competencias filosóficas: crítica, dialógica y creativa': ['m:orientaciones-filosofia'],
    'Lógica, argumentación y falacias': ['m:orientaciones-filosofia'],
    'Teoría del conocimiento y filosofía de la ciencia': ['m:orientaciones-filosofia'],
    'Estética y filosofía del arte': ['m:orientaciones-filosofia'],
    'Ética: virtudes, deber y consecuencias': ['m:orientaciones-filosofia', 'm:competencias-ciudadanas'],
    'Filosofía política, dignidad y derechos humanos': ['n:constitucion-1991', 'm:competencias-ciudadanas'],
    'Didáctica y evaluación de la filosofía': ['n:decreto-1290-2009', 'm:orientaciones-filosofia'],
    # Ciencias económicas y políticas (media): Documento N.° 26, referentes de sociales y Constitución
    'Las ciencias económicas y políticas en la media': ['n:ley-115-1994', 'm:estandares-sociales', 'm:lineamientos-sociales'],
    'Conceptos básicos de economía': ['m:orientaciones-eef'],
    'Mercado, oferta, demanda y precios': ['m:orientaciones-eef'],
    'Macroeconomía: indicadores y políticas económicas': ['n:constitucion-1991', 'm:orientaciones-eef'],
    'Desarrollo, globalización y sostenibilidad': ['m:estandares-sociales', 'm:orientaciones-eef'],
    'Educación económica y financiera': ['m:orientaciones-eef'],
    'Ciencia política: Estado, poder y democracia': ['n:constitucion-1991', 'm:competencias-ciudadanas'],
    'Didáctica y evaluación de las ciencias económicas y políticas': ['n:decreto-1290-2009', 'n:decreto-1860-1994',
                                                                       'm:orientaciones-eef'],
    # Educación física, recreación y deportes: Documento N.° 15, Ley 181 de 1995 y Ley 934 de 2004
    'La educación física en la ley y sus referentes': ['n:ley-181-1995', 'n:ley-934-2004', 'm:orientaciones-edfisica'],
    'Grandes metas de formación del área': ['m:orientaciones-edfisica', 'n:decreto-1421-2017'],
    'Competencia motriz': ['m:orientaciones-edfisica'],
    'Competencia expresiva corporal': ['m:orientaciones-edfisica'],
    'Competencia axiológica corporal': ['m:orientaciones-edfisica', 'm:competencias-ciudadanas'],
    'Deporte, recreación y tiempo libre': ['n:ley-181-1995', 'n:ley-115-1994'],
    'Desarrollo motor, condición física y salud': ['m:orientaciones-edfisica'],
    'Didáctica y evaluación de la educación física': ['n:decreto-1290-2009', 'm:orientaciones-edfisica'],
    # Educación artística y cultural: Documento N.° 16, Ley 115 y Ley 397 de 1997 (Ley General de Cultura)
    'La educación artística en la ley y sus referentes': ['n:ley-115-1994', 'n:ley-397-1997', 'm:orientaciones-artistica'],
    '¿Qué es la educación artística?': ['m:orientaciones-artistica', 'n:ley-397-1997'],
    'Competencia: sensibilidad': ['m:orientaciones-artistica'],
    'Competencia: apreciación estética': ['m:orientaciones-artistica'],
    'Competencia: comunicación': ['m:orientaciones-artistica'],
    'Procesos y productos: recepción, creación y socialización': ['m:orientaciones-artistica'],
    'Contextos, patrimonio y competencias básicas': ['m:orientaciones-artistica', 'n:ley-397-1997', 'm:competencias-ciudadanas'],
    'Didáctica, evaluación y currículo del área': ['n:decreto-1290-2009', 'm:orientaciones-artistica'],
    # Tecnología e informática: Serie Guías N.° 30, Ley 115 y Ley 1341 de 2009 (TIC)
    'La tecnología e informática en la ley y sus referentes': ['n:ley-115-1994', 'n:ley-1341-2009', 'm:orientaciones-tecnologia'],
    'Conceptos básicos: artefactos, procesos y sistemas': ['m:orientaciones-tecnologia'],
    'Innovación, invención, descubrimiento y diseño': ['m:orientaciones-tecnologia'],
    'Informática y TIC en la educación en tecnología': ['m:orientaciones-tecnologia', 'n:ley-1341-2009'],
    'Alfabetización tecnológica': ['m:orientaciones-tecnologia'],
    'Componentes y competencias del área': ['m:orientaciones-tecnologia'],
    'Tecnología, ética y sociedad': ['m:orientaciones-tecnologia', 'm:competencias-ciudadanas'],
    'Didáctica y evaluación de la tecnología': ['n:decreto-1290-2009', 'm:orientaciones-tecnologia'],
    'La ética y los valores en la ley y sus referentes': ['n:ley-115-1994', 'n:constitucion-1991', 'm:lineamientos-etica'],
    'Ética de mínimos, ética de máximos y contexto': ['m:lineamientos-etica', 'n:constitucion-1991'],
    'La formación de la persona moral': ['m:lineamientos-etica'],
    'Juicio y razonamiento moral': ['m:lineamientos-etica'],
    'Autonomía, autorrealización y proyecto de vida': ['m:lineamientos-etica'],
    'Componentes de la formación ética y moral': ['m:lineamientos-etica', 'm:competencias-ciudadanas'],
    'Escuela, currículo oculto y maestro formador': ['m:lineamientos-etica', 'n:decreto-1860-1994', 'n:ley-1620-2013'],
    'Didáctica y evaluación de la ética': ['n:decreto-1290-2009', 'm:lineamientos-etica'],
    'La educación religiosa en la Constitución y la ley': ['n:constitucion-1991', 'n:ley-115-1994', 'n:ley-133-1994'],
    'Libertad religiosa y de cultos': ['n:ley-133-1994', 'n:constitucion-1991'],
    'El área de educación religiosa en el Decreto 1075': ['n:d1075-religion'],
    'Libertad de optar y programa alternativo': ['n:d1075-religion', 'n:ley-133-1994'],
    'El docente de educación religiosa': ['n:d1075-religion', 'n:ley-133-1994'],
    'El hecho religioso y la dimensión trascendente': ['n:d1075-religion', 'm:competencias-ciudadanas'],
    'Pluralismo, diálogo y convivencia': ['n:ley-133-1994', 'n:ley-1620-2013', 'm:competencias-ciudadanas'],
    'Didáctica y evaluación de la educación religiosa': ['n:decreto-1290-2009', 'n:d1075-religion'],
}


# Orden de las lecciones en la unidad cuando no debe ser alfabético (por defecto los temas salen en orden alfabético).
ORDEN_TEMAS = {
    'orientacion': ['El servicio de orientación escolar', 'El orientador en la convivencia escolar',
                    'Detección, protocolos y remisión', 'Confidencialidad, registro y seguimiento',
                    'Proyecto de vida y orientación socio-ocupacional', 'Educación para la sexualidad y proyectos pedagógicos',
                    'Inclusión y PIAR desde la orientación', 'Familias y escuela para padres'],
    'disc_lenguaje': ['Referentes del área de lenguaje', 'Enfoque y competencias del lenguaje',
                      'Comprensión e interpretación textual', 'Producción textual', 'Literatura y formación de lectores',
                      'Medios de comunicación y otros sistemas simbólicos', 'Ética de la comunicación y diversidad',
                      'Sistemas de significación y metacognición'],
    'disc_preescolar': ['El preescolar en la ley y la educación inicial',
                        'Principios pedagógicos: integralidad, participación y lúdica', 'Dimensiones del desarrollo infantil',
                        'Actividades rectoras: juego, arte, literatura y exploración',
                        'Propósitos de la educación inicial y DBA de transición', 'Lenguaje, lectura y escritura emergente',
                        'Planear en preescolar: indagar, proyectar, vivir y valorar',
                        'Valoración del desarrollo, transiciones y familia'],
    'disc_primaria': ['La básica primaria en la Ley General de Educación', 'Estándares y DBA para planear en primaria',
                      'Alfabetización inicial y lectura en primaria', 'Pensamiento matemático en primaria',
                      'Ciencias naturales y sociales en primaria', 'Proyectos pedagógicos e integración curricular',
                      'Evaluación formativa y promoción en primaria', 'Inclusión, convivencia y ciudadanía en primaria'],
    'disc_ingles': ['Referentes y política de bilingüismo', 'Bilingüismo, lengua extranjera y niveles del MCER',
                    'Competencia comunicativa en inglés', 'Habilidades de comprensión: escucha y lectura',
                    'Habilidades de producción: escritura, monólogo y conversación',
                    'Estándares y DBA de inglés para planear',
                    'Currículo sugerido: ejes, tareas, proyectos y problemas', 'Evaluación y uso del inglés en el aula'],
    'disc_naturales': ['Referentes y sentido del área de ciencias naturales',
                       'Estándares de ciencias naturales: columnas y entornos', 'Pensamiento científico e indagación',
                       'Entorno vivo: procesos biológicos', 'Entorno físico: procesos químicos y físicos',
                       'Ciencia, tecnología y sociedad', 'Educación ambiental y PRAE', 'Didáctica y evaluación en ciencias'],
    'disc_fisica': ['La física en el currículo y sus referentes', 'Cinemática: describir el movimiento', 'Dinámica: fuerzas y leyes de Newton', 'Trabajo, energía y su conservación', 'Fluidos y termodinámica', 'Ondas, sonido y luz', 'Electricidad y magnetismo', 'Didáctica y evaluación de la física'],
    'disc_quimica': ['La química en el currículo y sus referentes', 'Materia: propiedades, estados y mezclas', 'Estructura atómica y tabla periódica', 'Enlace químico y nomenclatura inorgánica', 'Reacciones químicas y estequiometría', 'Soluciones, gases, equilibrio y pH', 'Química orgánica y biomoléculas', 'Didáctica, laboratorio seguro y química ambiental'],
    'disc_sociales': ['Referentes y sentido del área de ciencias sociales',
                      'Lineamientos: ejes generadores y enfoque problematizador',
                      'Estándares de ciencias sociales: columnas y relaciones',
                      'Historia de Colombia y pensamiento histórico', 'Geografía: relaciones espaciales y ambientales',
                      'Constitución, democracia y participación',
                      'Cátedra de la Paz y Cátedra de Estudios Afrocolombianos',
                      'Didáctica y evaluación en ciencias sociales'],
    'disc_filosofia': ['La filosofía en la media y sus referentes',
                       'Competencias filosóficas: crítica, dialógica y creativa', 'Lógica, argumentación y falacias',
                       'Teoría del conocimiento y filosofía de la ciencia', 'Estética y filosofía del arte',
                       'Ética: virtudes, deber y consecuencias', 'Filosofía política, dignidad y derechos humanos',
                       'Didáctica y evaluación de la filosofía'],
    'disc_economia': ['Las ciencias económicas y políticas en la media', 'Conceptos básicos de economía',
                      'Mercado, oferta, demanda y precios', 'Macroeconomía: indicadores y políticas económicas',
                      'Desarrollo, globalización y sostenibilidad', 'Educación económica y financiera',
                      'Ciencia política: Estado, poder y democracia',
                      'Didáctica y evaluación de las ciencias económicas y políticas'],
    'disc_deporte': ['La educación física en la ley y sus referentes', 'Grandes metas de formación del área',
                     'Competencia motriz', 'Competencia expresiva corporal', 'Competencia axiológica corporal',
                     'Deporte, recreación y tiempo libre', 'Desarrollo motor, condición física y salud',
                     'Didáctica y evaluación de la educación física'],
    'disc_artistica': ['La educación artística en la ley y sus referentes', '¿Qué es la educación artística?',
                       'Competencia: sensibilidad', 'Competencia: apreciación estética', 'Competencia: comunicación',
                       'Procesos y productos: recepción, creación y socialización',
                       'Contextos, patrimonio y competencias básicas', 'Didáctica, evaluación y currículo del área'],
    'disc_tecnologia': ['La tecnología e informática en la ley y sus referentes',
                        'Conceptos básicos: artefactos, procesos y sistemas', 'Innovación, invención, descubrimiento y diseño',
                        'Informática y TIC en la educación en tecnología', 'Alfabetización tecnológica',
                        'Componentes y competencias del área', 'Tecnología, ética y sociedad',
                        'Didáctica y evaluación de la tecnología'],
    'disc_etica': ['La ética y los valores en la ley y sus referentes', 'Ética de mínimos, ética de máximos y contexto',
                   'La formación de la persona moral', 'Juicio y razonamiento moral',
                   'Autonomía, autorrealización y proyecto de vida', 'Componentes de la formación ética y moral',
                   'Escuela, currículo oculto y maestro formador', 'Didáctica y evaluación de la ética'],
    'disc_religion': ['La educación religiosa en la Constitución y la ley', 'Libertad religiosa y de cultos',
                      'El área de educación religiosa en el Decreto 1075', 'Libertad de optar y programa alternativo',
                      'El docente de educación religiosa', 'El hecho religioso y la dimensión trascendente',
                      'Pluralismo, diálogo y convivencia', 'Didáctica y evaluación de la educación religiosa'],
}


def ordenar_temas(componente, temas):
    orden = ORDEN_TEMAS.get(componente, [])
    return sorted(temas, key=lambda t: (orden.index(t) if t in orden else len(orden), t))


def existe(clave):
    tipo, _, slug = clave.partition(':')
    if tipo == 'n':
        return N.existe(slug)
    return tipo == 'm' and R.existe(slug)


def ficha(clave):
    """Lo que necesita la página: título, nombre, enlace a la presentación (p) y al texto oficial o PDF (x)."""
    tipo, _, slug = clave.partition(':')
    if tipo == 'n':
        t, n, _g, _c = N.NORMAS[slug]
        return {'t': t, 'n': n, 'p': reverse('concurso:norma_presentacion', args=[slug]) if slug in N.PRESENTACIONES else '',
                'x': reverse('concurso:norma', args=[slug]), 'pdf': False, 's': slug}
    r = R.REFERENTES[slug]
    return {'t': r['titulo'], 'n': r['nombre'], 'p': reverse('concurso:referente_presentacion', args=[slug]),
            'x': r['pdf'], 'pdf': True, 's': slug}


def para_inicio():
    """{'tema': {tema: [claves]}, 'unidad': {componente: [claves]}, 'fichas': {clave: ficha}} para concurso.js."""
    tema = {t: [c for c in cs if existe(c)] for t, cs in TEMA_LECCIONES.items()}
    unidad = {}
    for c, slugs in N.por_componente().items():
        unidad.setdefault(c, []).extend(f'n:{s}' for s in slugs)
    for c, slugs in R.por_componente().items():
        unidad.setdefault(c, []).extend(f'm:{s}' for s in slugs)
    claves = {c for cs in tema.values() for c in cs} | {c for cs in unidad.values() for c in cs}
    return {'tema': tema, 'unidad': unidad, 'fichas': {c: ficha(c) for c in sorted(claves)}}
