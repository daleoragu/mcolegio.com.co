"""Videos de pizarra: el primer tema (normas y referentes) de cada unidad por área (tanda 10).

Los datos salen de las guías de cada unidad; los casos y las preguntas son propios.
"""


def _v(seccion, tema, titulo, guia, sub, intro, ideas1, ejemplo, preg1, ideas2, preg2, cierre):
    return {
        'seccion': seccion, 'tema': tema, 'titulo': titulo, 'guia': guia,
        'escenas': [('portada', {'sub': sub, 'narra': intro}), ('ideas', ideas1), ('ejemplo', ejemplo),
                    ('pregunta', preg1), ('ideas', ideas2), ('pregunta', preg2), ('cierre', cierre)],
    }


VIDEOS = [
    _v('disc_artistica', 'La educación artística en la ley y sus referentes', 'La educación artística y cultural', 'docente-rural',
       'Ley 115, Ley 397 y el Documento 16',
       'Hola. Empecemos la unidad de educación artística con sus normas y referentes. Son pocos, y conviene asociar cada uno con su aporte.',
       {'t': 'Las normas del área', 'icono': 'banco-c-len-pergamino',
        'p': ['Ley 115 de 1994: área obligatoria y fundamental (art. 23).',
              'Ley 397 de 1997: el área pasa a llamarse «Educación artística y cultural».',
              'Objetivos por ciclo: expresión en primaria, apreciación en secundaria.'],
        'narra': 'La Ley 115 de 1994 incluyó la educación artística entre las áreas obligatorias y fundamentales. La Ley 397 de '
                 '1997, Ley General de Cultura, modificó ese numeral, y desde entonces el área se llama educación artística y '
                 'cultural. La Ley 115 también fija objetivos por ciclo: la expresión en primaria y la apreciación en secundaria.'},
       {'t': 'El Documento 16 del MEN',
        'p': ['Tres competencias: sensibilidad, apreciación estética y comunicación.',
              'Tres procesos: recepción, creación y socialización.'],
        'res': 'No fija contenidos: los define cada práctica artística y cada colegio.',
        'narra': 'El referente central son las Orientaciones Pedagógicas, Documento 16, de 2010. Propone tres competencias: '
                 'sensibilidad, apreciación estética y comunicación, que se desarrollan en procesos de recepción, creación y '
                 'socialización. Y aclara que no fija contenidos: los define cada práctica artística y cada institución.'},
       {'q': '¿Qué norma le dio al área el nombre de «Educación artística y cultural»?',
        'o': ['La Ley 115 de 1994, en su texto original.', 'La Ley 397 de 1997, Ley General de Cultura.',
              'El Decreto 1290 de 2009.', 'La Ley 1620 de 2013.'],
        'r': 1,
        'e': 'La Ley 397 de 1997 modificó el numeral 3 del artículo 23 de la Ley 115, que desde entonces dice «Educación '
             'artística y cultural».'},
       {'t': 'Qué significa para el aula', 'icono': 'banco-c-tec-bombillo',
        'p': ['No basta la destreza técnica: también sensibilidad y apreciación.',
              'Crear obras propias y mostrarlas a otros.',
              'Valorar el patrimonio y las expresiones de la comunidad.'],
        'narra': 'En el aula esto significa que no basta la destreza técnica: también se forman la sensibilidad y la apreciación. '
                 'Los estudiantes crean obras propias y las muestran, y valoran el patrimonio y las expresiones de su comunidad.'},
       {'q': 'Según el Documento 16, ¿cuáles son las competencias específicas de la educación artística?',
        'o': ['Dibujo, pintura y escultura.', 'Técnica, disciplina y talento.',
              'Sensibilidad, apreciación estética y comunicación.', 'Música, danza y teatro.'],
        'r': 2,
        'e': 'El Documento 16 propone tres competencias: sensibilidad, apreciación estética y comunicación. Las demás opciones '
             'son técnicas o lenguajes, no competencias.'},
       {'p': ['Ley 115: área obligatoria.', 'Ley 397: «artística y cultural».', 'Documento 16: competencias y procesos.'],
        'narra': 'Para recordar: la Ley 115 hace obligatoria el área, la Ley 397 le da su nombre actual, y el Documento 16 define '
                 'competencias y procesos. Ahora, haga el reto del tema.'}),

    _v('disc_deporte', 'La educación física en la ley y sus referentes', 'La educación física en la ley', 'docente-matematicas',
       'Ley 115, Ley 181, Ley 934 y el Documento 15',
       'Bienvenido. La educación física tiene un marco legal propio, además de la Ley General de Educación. Veamos qué aporta cada norma.',
       {'t': 'Tres leyes clave', 'icono': 'banco-c-dep-medalla',
        'p': ['Ley 115: «Educación física, recreación y deportes», área obligatoria.',
              'Ley 181 de 1995: define la educación física como disciplina científica.',
              'Ley 934 de 2004: el plan del área y sus proyectos en el PEI.'],
        'narra': 'Son tres leyes clave. La Ley 115 hace obligatoria el área de educación física, recreación y deportes. La Ley 181 '
                 'de 1995 define la educación física como una disciplina científica, centrada en la expresión corporal y el '
                 'movimiento. Y la Ley 934 de 2004 ordena incluir en el PEI el plan del área y sus proyectos complementarios.'},
       {'t': 'El Documento 15 del MEN',
        'p': ['Competencia motriz.', 'Competencia expresiva corporal.', 'Competencia axiológica corporal.'],
        'res': 'Formación integral por el cuerpo, el movimiento y el juego.',
        'narra': 'Las Orientaciones Pedagógicas, Documento 15, proponen tres competencias: motriz, expresiva corporal y axiológica '
                 'corporal. Y advierten que no basta adquirir destrezas: el área forma integralmente a través del cuerpo, el '
                 'movimiento y el juego.'},
       {'q': '¿Qué ley ordena que el PEI incluya el plan integral del área y proyectos pedagógicos complementarios de educación física?',
        'o': ['La Ley 934 de 2004.', 'La Ley 115 de 1994.', 'La Ley 1098 de 2006.', 'La Ley 397 de 1997.'],
        'r': 0,
        'e': 'La Ley 934 de 2004 oficializa la política de desarrollo de la educación física y ordena incluir en el PEI el plan '
             'del área y sus proyectos complementarios.'},
       {'t': 'Lo que no es la clase', 'icono': 'banco-c-emo-pensando',
        'p': ['No es solo entrenamiento deportivo.', 'No es seleccionar a los mejores.',
              'No se reduce a medir marcas y tiempos.'],
        'narra': 'Tenga presente lo que no es la clase: no es solo entrenamiento deportivo, no es seleccionar a los mejores, y no '
                 'se reduce a medir marcas y tiempos.'},
       {'q': '¿Cuál de estas es una competencia específica del área según el Documento 15?',
        'o': ['La competencia táctica.', 'La competencia de rendimiento.',
              'La competencia axiológica corporal.', 'La competencia reglamentaria.'],
        'r': 2,
        'e': 'Las competencias del Documento 15 son motriz, expresiva corporal y axiológica corporal.'},
       {'p': ['Ley 115: área obligatoria.', 'Ley 181: disciplina científica.', 'Ley 934: el área en el PEI.'],
        'narra': 'Para recordar: Ley 115, área obligatoria; Ley 181, disciplina científica; Ley 934, el área en el PEI. Y el '
                 'Documento 15 con sus tres competencias. Ahora, haga el reto del tema.'}),

    _v('disc_economia', 'Las ciencias económicas y políticas en la media', 'Economía y política en la media', 'coordinador',
       'Ley 115, Estándares de sociales y Documento 26',
       'Hola. Las ciencias económicas y políticas son áreas propias de la media académica. Veamos de dónde salen y con qué se planean.',
       {'t': 'Un área de la media', 'icono': 'banco-c-soc-balanza',
        'p': ['Ley 115, art. 31: en la media son obligatorias, además, las ciencias económicas, políticas y la filosofía.',
              'No reemplazan a ciencias sociales: las dos áreas conviven en 10.° y 11.°.'],
        'narra': 'El artículo 31 de la Ley 115 dice que en la media académica son obligatorias las mismas áreas de la básica, '
                 'además de las ciencias económicas, políticas y la filosofía. Y los Lineamientos de sociales aclaran que '
                 'economía y política no reemplazan a sociales: las dos áreas conviven en décimo y undécimo.'},
       {'t': 'Con qué se planea',
        'p': ['Estándares de ciencias sociales de 10.° y 11.°.', 'La Constitución y las competencias ciudadanas.',
              'Documento 26: educación económica y financiera.'],
        'res': 'Globalización, democracia participativa, impuestos y gasto público.',
        'narra': 'Se planea con los Estándares de sociales de décimo y undécimo, la Constitución, las competencias ciudadanas y el '
                 'Documento 26, de educación económica y financiera. Temas como la globalización, la democracia participativa, '
                 'los impuestos y el gasto público.'},
       {'q': 'Un colegio quiere reemplazar ciencias sociales por economía en grado 11. ¿Es correcto?',
        'o': ['Sí, porque economía es un área de la media.', 'Sí, si el consejo académico lo aprueba.',
              'No, porque sociales no puede eliminarse ni reemplazarse en la media.', 'Solo en los colegios privados.'],
        'r': 2,
        'e': 'Los Lineamientos de ciencias sociales señalan que el área no puede ser eliminada ni reemplazada en la media por '
             'economía o política. Las dos áreas conviven.'},
       {'t': 'La educación económica y financiera', 'icono': 'banco-c-mat-calculadora',
        'p': ['Documento 26 del MEN (2014).', 'Proyecto pedagógico transversal, para todos los grados.',
              'Decisiones informadas sobre ahorro, consumo y deuda.'],
        'narra': 'El Documento 26, de 2014, propone la educación económica y financiera como proyecto pedagógico transversal para '
                 'todos los grados, con el fin de que los estudiantes tomen decisiones informadas sobre ahorro, consumo y deuda.'},
       {'q': '¿Cómo propone el Documento 26 trabajar la educación económica y financiera?',
        'o': ['Como asignatura aparte solo en 11.°.', 'Como proyecto pedagógico transversal en todos los grados.',
              'Como curso optativo en la jornada contraria.', 'Solo en la media técnica comercial.'],
        'r': 1,
        'e': 'El Documento 26 propone la educación económica y financiera para todos los grados, como proyecto transversal.'},
       {'p': ['Áreas propias de la media (art. 31).', 'No reemplazan a sociales.', 'Documento 26: proyecto transversal.'],
        'narra': 'Para recordar: son áreas propias de la media según el artículo 31, no reemplazan a sociales, y el Documento 26 '
                 'propone la educación económica y financiera como proyecto transversal. Ahora, haga el reto del tema.'}),

    _v('disc_etica', 'La ética y los valores en la ley y sus referentes', 'La ética en la ley y en la escuela', 'orientadora',
       'Un área obligatoria que atraviesa toda la vida escolar',
       'Bienvenido. La ética tiene un lugar propio en el plan de estudios, pero también atraviesa toda la vida del colegio. Veamos por qué.',
       {'t': 'Las normas', 'icono': 'banco-c-soc-balanza',
        'p': ['Ley 115, art. 23: «Educación ética y en valores humanos», área obligatoria.',
              'Constitución, art. 67: formar en derechos humanos, paz y democracia.',
              'Ley 115, art. 25: la formación ética se promueve con el currículo, el ambiente y el ejemplo.'],
        'narra': 'La Ley 115 hace obligatoria el área de educación ética y en valores humanos. La Constitución, en su artículo 67, '
                 'pide formar en el respeto a los derechos humanos, la paz y la democracia. Y el artículo 25 de la Ley 115 dice '
                 'que la formación ética se promueve con el currículo, el ambiente, el comportamiento honesto de directivos y '
                 'docentes, y la aplicación justa de las normas.'},
       {'t': 'La ética no es solo una clase',
        'p': ['Se enseña en el aula del área.', 'Y también con el ejemplo y el clima del colegio.',
              'Gobierno escolar, personero y manual: espacios para vivirla.'],
        'res': 'La responsabilidad es de toda la institución.',
        'narra': 'Por eso la ética no es solo una clase. Se enseña en el aula del área, pero también con el ejemplo y el clima del '
                 'colegio. El gobierno escolar, el personero y el manual de convivencia son espacios para vivirla.'},
       {'q': 'Según el artículo 25 de la Ley 115, ¿cómo se promueve la formación ética y moral?',
        'o': ['Solo en la clase de ética, a cargo de su docente.',
              'Con el currículo, el ambiente, el ejemplo de los adultos y la aplicación justa de las normas.',
              'Con charlas de orientación una vez por período.', 'Con sanciones ejemplares a quienes cometen faltas.'],
        'r': 1,
        'e': 'El artículo 25 señala varios medios: el currículo, el ambiente, el comportamiento honesto de directivos y docentes y '
             'la aplicación recta y justa de las normas.'},
       {'t': 'Los referentes del MEN', 'icono': 'banco-c-len-libro',
        'p': ['Lineamientos curriculares de ética y valores humanos.',
              'Estándares Básicos de Competencias Ciudadanas (Guía 6).',
              'Los lineamientos abren caminos para la discusión, no dan recetas.'],
        'narra': 'Los referentes son los Lineamientos curriculares de ética y valores humanos y los Estándares de competencias '
                 'ciudadanas, que el área comparte con todo el colegio. Los lineamientos se presentan como una propuesta abierta, '
                 'que abre caminos para la discusión en lugar de dar recetas.'},
       {'q': 'Una opción de respuesta dice que la formación ética depende solo del docente del área. ¿Cómo la evalúa?',
        'o': ['Correcta, porque es su asignatura.', 'Incorrecta: la formación ética es responsabilidad de toda la institución.',
              'Correcta, si el docente es licenciado en ética.', 'Incorrecta, porque la ética la enseñan las familias.'],
        'r': 1,
        'e': 'La ley distribuye la formación ética en todo el colegio: currículo, ambiente, ejemplo y normas justas.'},
       {'p': ['Área obligatoria (art. 23).', 'Art. 25: currículo, ambiente y ejemplo.', 'Responsabilidad de todo el colegio.'],
        'narra': 'Para recordar: la ética es área obligatoria, el artículo 25 la extiende al currículo, el ambiente y el ejemplo, '
                 'y es responsabilidad de todo el colegio. Ahora, haga el reto del tema.'}),

    _v('disc_filosofia', 'La filosofía en la media y sus referentes', 'Para qué filosofía en la media', 'docente-matematicas',
       'Ley 115 y el Documento 14 del MEN',
       'Hola. La filosofía es un área de la media académica. Veamos su marco legal y la idea central de su referente oficial.',
       {'t': 'Marco legal', 'icono': 'banco-c-len-pergamino',
        'p': ['Ley 115, art. 31: filosofía, área obligatoria de la media académica.',
              'Fin 9 de la educación: capacidad crítica, reflexiva y analítica.',
              'No hay Estándares ni DBA de filosofía.'],
        'narra': 'El artículo 31 de la Ley 115 hace obligatoria la filosofía en la media académica. Se conecta con el fin noveno de '
                 'la educación: desarrollar la capacidad crítica, reflexiva y analítica. Y un dato que se pregunta: no hay '
                 'Estándares ni DBA de filosofía.'},
       {'t': 'El Documento 14',
        'p': ['Competencias: crítica, dialógica y creativa.',
              'Tres núcleos: el conocimiento, la estética y la moral (con la política).'],
        'res': 'Privilegia el ejercicio de filosofar sobre la erudición.',
        'narra': 'El referente oficial son las Orientaciones Pedagógicas para la Filosofía en la Educación Media, Documento 14. '
                 'Propone tres competencias, crítica, dialógica y creativa, y tres núcleos de problemas: el conocimiento, la '
                 'estética y la moral, con la política. Y privilegia el ejercicio de filosofar sobre la acumulación de doctrinas.'},
       {'q': '¿Qué referente oficial orienta la enseñanza de la filosofía en la media?',
        'o': ['Los Estándares Básicos de Competencias en Filosofía.', 'Los DBA de filosofía de 10.° y 11.°.',
              'Las Orientaciones Pedagógicas para la Filosofía, Documento 14.', 'La Guía 30 del MEN.'],
        'r': 2,
        'e': 'No existen Estándares ni DBA de filosofía. El referente es el Documento 14, de 2010.'},
       {'t': 'Qué significa para el aula', 'icono': 'banco-c-len-globo-dialogo',
        'p': ['Partir de problemas y preguntas cercanas.', 'Leer textos de la tradición para pensarlos.',
              'Debatir, argumentar y dialogar.'],
        'narra': 'En el aula, la filosofía parte de problemas y preguntas cercanas, lee los textos de la tradición para pensarlos, '
                 'y promueve el debate, la argumentación y el diálogo.'},
       {'q': '¿Qué propuesta de clase es más coherente con el Documento 14?',
        'o': ['Memorizar fechas y autores de cada escuela filosófica.',
              'Discutir un dilema actual a partir de un texto filosófico y argumentar posiciones.',
              'Copiar resúmenes de la historia de la filosofía.',
              'Presentar un examen de definiciones al final del período.'],
        'r': 1,
        'e': 'El Documento 14 busca aprender a filosofar: preguntar, argumentar y dialogar a partir de problemas y textos.'},
       {'p': ['Área de la media (art. 31).', 'Documento 14: crítica, dialógica y creativa.', 'Aprender a filosofar.'],
        'narra': 'Para recordar: área de la media por el artículo 31; Documento 14 con competencias crítica, dialógica y creativa; '
                 'y el propósito de aprender a filosofar. Ahora, haga el reto del tema.'}),

    _v('disc_fisica', 'La física en el currículo y sus referentes', 'La física en el currículo', 'docente-matematicas',
       'Integrada hasta 9.°, propia en 10.° y 11.°',
       'Bienvenido. La física no aparece como área propia en la ley. Veamos dónde está y qué esperan los referentes.',
       {'t': 'Dónde está la física', 'icono': 'banco-c-tec-engranajes',
        'p': ['Hace parte del área «Ciencias naturales y educación ambiental».',
              'Hasta 9.°, integrada con química y biología.',
              'En 10.° y 11.°, los procesos físicos son columna propia.'],
        'narra': 'La física hace parte del área obligatoria de ciencias naturales y educación ambiental. En los Estándares se '
                 'trabaja integrada con química y biología hasta noveno, y solo en décimo y undécimo los procesos físicos aparecen '
                 'como columna propia.'},
       {'t': 'Los DBA de física',
        'p': ['8.°: máquinas térmicas y termodinámica.', '9.°: describir y predecir el movimiento.',
              '10.°: leyes de Newton y energía mecánica.', '11.°: ondas, electricidad y circuitos.'],
        'res': 'Modelar fenómenos, predecir con matemáticas y contrastar con experimentos.',
        'narra': 'Los DBA avanzan así: en octavo, máquinas térmicas y termodinámica; en noveno, describir y predecir el '
                 'movimiento; en décimo, leyes de Newton y energía mecánica; y en undécimo, ondas, electricidad y circuitos.'},
       {'q': '¿En qué grados aparecen los procesos físicos como columna propia de los Estándares?',
        'o': ['Desde primero.', 'En 6.° y 7.°.', 'En 10.° y 11.°.', 'Solo en la media técnica.'],
        'r': 2,
        'e': 'Hasta noveno los Estándares integran física, química y biología; en 10.° y 11.° el entorno físico se divide en '
             'procesos químicos y procesos físicos.'},
       {'t': 'Lo que se espera', 'icono': 'banco-c-tec-bombillo',
        'p': ['No una lista de fórmulas.', 'Modelar fuerzas, energía, ondas y circuitos.',
              'Interpretar resultados considerando el error experimental.'],
        'narra': 'Lo que se espera no es una lista de fórmulas, sino modelar fenómenos como las fuerzas, la energía, las ondas o los '
                 'circuitos, y contrastar con experimentos, interpretando los resultados con su error experimental.'},
       {'q': 'Según los DBA, ¿en qué grado se trabajan las leyes de Newton y la conservación de la energía mecánica?',
        'o': ['8.°', '9.°', '10.°', '11.°'],
        'r': 2,
        'e': 'El DBA de física de 10.° trata las leyes de Newton y la conservación de la energía mecánica.'},
       {'p': ['Parte de ciencias naturales.', 'Columna propia en 10.° y 11.°.', 'Modelar y experimentar.'],
        'narra': 'Para recordar: la física es parte de ciencias naturales, tiene columna propia en décimo y undécimo, y se enseña '
                 'modelando y experimentando. Ahora, haga el reto del tema.'}),

    _v('disc_ingles', 'Referentes y política de bilingüismo', 'La política de bilingüismo', 'docente-rural',
       'Ley 1651, Guía 22, DBA y currículo sugerido',
       'Hola. El inglés escolar tiene una ley propia y varios referentes del MEN. Veamos qué dice cada uno.',
       {'t': 'La Ley 1651 de 2013', 'icono': 'banco-c-len-pergamino',
        'p': ['Ajustó los objetivos de la Ley 115 sobre lengua extranjera.',
              'Pide habilidades para leer, escribir, escuchar y hablar en al menos una lengua extranjera.',
              'Da prelación al inglés en los colegios oficiales.'],
        'narra': 'La Ley 1651 de 2013, ley de bilingüismo, ajustó los objetivos de la Ley 115: pide desarrollar habilidades para '
                 'leer, escribir, escuchar y hablar en al menos una lengua extranjera, y da prelación al fomento del inglés en '
                 'los colegios oficiales, sin perjuicio de la educación propia de los pueblos indígenas y tribales.'},
       {'t': 'Los referentes del MEN',
        'p': ['Guía 22 (2006): Estándares de inglés con niveles del Marco Común Europeo.',
              'DBA de inglés de transición a 5.°.', 'Currículo sugerido de 6.° a 11.°, con sus DBA.'],
        'res': 'Cada uno responde a una pregunta distinta de la planeación.',
        'narra': 'Los referentes son la Guía 22, de 2006, con los Estándares de inglés y los niveles del Marco Común Europeo; los '
                 'DBA de transición a quinto; y el currículo sugerido de sexto a undécimo, con sus propios DBA.'},
       {'q': '¿Qué documento del MEN contiene los Estándares Básicos de Competencias en inglés?',
        'o': ['La Guía 30.', 'La Guía 22.', 'El Documento 16.', 'La Guía 34.'],
        'r': 1,
        'e': 'La Guía 22, «Formar en lenguas extranjeras: ¡el reto!», contiene los Estándares de inglés. La Guía 30 es de '
             'tecnología y la 34 de mejoramiento institucional.'},
       {'t': 'Lo que pide la ley', 'icono': 'banco-c-soc-balanza',
        'p': ['Al menos una lengua extranjera.', 'Prelación del inglés en los colegios oficiales.',
              'Respeto por la educación propia de los pueblos étnicos.'],
        'narra': 'En resumen, la ley pide al menos una lengua extranjera, da prelación al inglés en los colegios oficiales y '
                 'respeta la educación propia de los pueblos indígenas y tribales.'},
       {'q': 'Una comunidad indígena pregunta si la prelación del inglés anula la enseñanza de su lengua propia. ¿Qué responde?',
        'o': ['Sí: el inglés reemplaza las demás lenguas en los colegios oficiales.',
              'No: la ley da prelación al inglés sin perjuicio de la educación de los pueblos indígenas y tribales.',
              'Depende de lo que decida el docente de inglés.',
              'Sí, salvo en los colegios privados.'],
        'r': 1,
        'e': 'La Ley 1651 da prelación al inglés, pero deja a salvo la educación que debe garantizarse a los pueblos indígenas y '
             'tribales.'},
       {'p': ['Ley 1651: al menos una lengua extranjera.', 'Guía 22: Estándares y MCER.', 'DBA y currículo sugerido.'],
        'narra': 'Para recordar: la Ley 1651 pide al menos una lengua extranjera; la Guía 22 trae los Estándares; y los DBA y el '
                 'currículo sugerido completan la planeación. Ahora, haga el reto del tema.'}),

    _v('disc_lenguaje', 'Referentes del área de lenguaje', 'Tres referentes para el lenguaje', 'docente-rural',
       'Lineamientos, Estándares y DBA: cada uno responde una pregunta',
       'Bienvenido. El docente de lengua castellana planea con tres referentes del MEN. No compiten entre sí: cada uno responde a una pregunta distinta.',
       {'t': 'Tres referentes', 'icono': 'banco-c-len-libro',
        'p': ['Lineamientos (1998): desde qué concepción del lenguaje pensar el currículo.',
              'Estándares (2006): qué saber y saber hacer por grupo de grados.',
              'DBA (2016): aprendizajes estructurantes de cada grado.'],
        'narra': 'Los Lineamientos de 1998 responden desde qué concepción del lenguaje pensar el currículo. Los Estándares de 2006, '
                 'qué debe saber y saber hacer el estudiante al terminar cada grupo de grados. Y los DBA de 2016, qué aprendizajes '
                 'estructurantes se esperan en cada grado.'},
       {'t': 'Los cinco factores de los Estándares',
        'p': ['Producción textual; comprensión e interpretación textual; literatura.',
              'Medios de comunicación y otros sistemas simbólicos; ética de la comunicación.'],
        'res': 'Son las columnas de los cuadros de los Estándares.',
        'narra': 'Los Estándares de lenguaje usan cinco factores de organización: producción textual; comprensión e interpretación '
                 'textual; literatura; medios de comunicación y otros sistemas simbólicos; y ética de la comunicación.'},
       {'q': '¿Qué referente responde a la pregunta «qué aprendizajes estructurantes se esperan en cada grado»?',
        'o': ['Los Lineamientos Curriculares.', 'Los Estándares Básicos de Competencias.',
              'Los Derechos Básicos de Aprendizaje.', 'El Decreto 1290.'],
        'r': 2,
        'e': 'Los DBA son un conjunto de aprendizajes estructurantes por grado. Los Estándares van por grupos de grados.'},
       {'t': 'Una advertencia de los DBA', 'icono': 'banco-c-emo-pensando',
        'p': ['Están numerados, pero eso no define un orden de trabajo.',
              'Por sí solos no son un currículo.', 'El plan de área los articula con Lineamientos y Estándares.'],
        'narra': 'Los DBA advierten que están numerados, pero eso no define un orden de trabajo en el aula. Por sí solos no son un '
                 'currículo: el plan de área los articula con los Lineamientos y los Estándares.'},
       {'q': 'Un docente decide dictar los DBA de lenguaje en el orden de su numeración. ¿Qué le diría?',
        'o': ['Que es lo correcto, porque así están organizados.',
              'Que la numeración no define un orden de trabajo y deben articularse en el plan de área.',
              'Que debe empezar por el último DBA.', 'Que los DBA no se usan en lenguaje.'],
        'r': 1,
        'e': 'Los propios DBA aclaran que su numeración no define un orden de trabajo en el aula.'},
       {'p': ['Lineamientos: concepción del lenguaje.', 'Estándares: cinco factores por grupos de grados.',
              'DBA: aprendizajes por grado, sin orden fijo.'],
        'narra': 'Para recordar: los Lineamientos dan la concepción, los Estándares los cinco factores por grupos de grados, y los '
                 'DBA los aprendizajes por grado, sin un orden fijo. Ahora, haga el reto del tema.'}),

    _v('disc_naturales', 'Referentes y sentido del área de ciencias naturales', 'Ciencias naturales y educación ambiental', 'docente-rural',
       'Lineamientos, Estándares, DBA y el mundo de la vida',
       'Hola. Empecemos la unidad de ciencias naturales con su nombre completo, sus referentes y una idea central de los Lineamientos.',
       {'t': 'El área en la ley', 'icono': 'banco-c-soc-brujula',
        'p': ['«Ciencias naturales y educación ambiental»: primera área obligatoria del art. 23.',
              'Lo ambiental no es un tema al final: es parte del área.',
              'La educación ambiental se incorpora al currículo, por ejemplo con el PRAE.'],
        'narra': 'La Ley 115 pone ciencias naturales y educación ambiental como la primera de las áreas obligatorias. El nombre '
                 'importa: lo ambiental no es un tema al final del programa. Y la educación ambiental se incorpora al currículo, '
                 'por ejemplo con el proyecto ambiental escolar, el PRAE.'},
       {'t': 'El mundo de la vida',
        'p': ['Se parte de la experiencia cotidiana del estudiante.', 'Y se vuelve a ella desde las teorías científicas.'],
        'res': 'Aprender el ciclo del agua debe cambiar las decisiones de la vida diaria.',
        'narra': 'Los Lineamientos proponen partir del mundo de la vida, la experiencia cotidiana que todos compartimos, y volver a '
                 'él desde las teorías científicas. Por ejemplo, aprender el ciclo del agua debería cambiar decisiones cotidianas, '
                 'como dejar de arrancar el musgo de los bosques.'},
       {'q': '¿Qué piden los Estándares sobre su propia lectura?',
        'o': ['Que se lean solos, porque son suficientes para planear.',
              'Que no se lean descontextualizados, sino desde el marco de los Lineamientos.',
              'Que se reemplacen por los DBA.', 'Que se usen solo en la media.'],
        'r': 1,
        'e': 'Los Estándares piden no hacer una lectura descontextualizada, sino partir del marco conceptual de los Lineamientos.'},
       {'t': 'Tres referentes', 'icono': 'banco-c-len-libro',
        'p': ['Lineamientos (1998): marco conceptual.', 'Estándares (2006): qué saber y hacer por grupo de grados.',
              'DBA (2016): aprendizajes de cada grado.'],
        'narra': 'Los tres referentes son: los Lineamientos de 1998, con el marco conceptual; los Estándares de 2006, por grupos de '
                 'grados; y los DBA de 2016, con los aprendizajes de cada grado.'},
       {'q': 'Una clase bien pensada según los Lineamientos de ciencias naturales…',
        'o': ['Empieza por la definición del libro y termina con un examen.',
              'Parte de una situación cercana y devuelve al estudiante a ella con mejores explicaciones.',
              'Se centra en memorizar la clasificación de los seres vivos.',
              'Deja lo ambiental para el último período.'],
        'r': 1,
        'e': 'Partir del mundo de la vida y volver a él es la idea central de los Lineamientos.'},
       {'p': ['Lo ambiental es parte del área.', 'Partir del mundo de la vida y volver a él.', 'Lineamientos, Estándares y DBA.'],
        'narra': 'Para recordar: lo ambiental es parte del área, se parte del mundo de la vida y se vuelve a él, y se planea con '
                 'Lineamientos, Estándares y DBA. Ahora, haga el reto del tema.'}),

    _v('disc_preescolar', 'El preescolar en la ley y la educación inicial', 'El preescolar y la educación inicial', 'orientadora',
       'Ley 115 y el Decreto 1075 modificado por el Decreto 1411 de 2022',
       'Bienvenido. El preescolar tiene reglas claras sobre grados, edades e ingreso. Veamos las que más se preguntan.',
       {'t': 'Lo que dice la ley', 'icono': 'banco-c-esc-colegio',
        'p': ['Ley 115, art. 17: al menos un grado obligatorio, el de transición.',
              'Constitución, art. 67: como mínimo un año de preescolar.',
              'El preescolar de tres grados se generaliza de forma gradual.'],
        'narra': 'La Ley 115, en su artículo 17, establece como mínimo un grado obligatorio de preescolar. La Constitución dice que '
                 'la educación obligatoria comprende al menos un año de preescolar. Y el preescolar de tres grados se generaliza '
                 'de forma gradual.'},
       {'t': 'La educación inicial',
        'p': ['Derecho impostergable de los niños menores de seis años.',
              'Segundo ciclo: prejardín, jardín y transición.'],
        'res': 'Se aprende con juego, arte, literatura y exploración del medio.',
        'narra': 'El Decreto 1075, modificado por el 1411 de 2022, define la educación inicial como un derecho impostergable de los '
                 'niños menores de seis años. Su segundo ciclo comprende prejardín, jardín y transición, y se aprende con el juego, '
                 'el arte, la literatura y la exploración del medio.'},
       {'q': 'Una familia quiere matricular a su hija en transición, pero el colegio le exige una prueba de conocimientos. ¿Es válido?',
        'o': ['Sí, para saber si está preparada.', 'No: el ingreso no puede estar sujeto a pruebas de admisión.',
              'Sí, si la prueba es sencilla.', 'Solo si la niña no cursó jardín.'],
        'r': 1,
        'e': 'El Decreto 1075 prohíbe sujetar el ingreso a pruebas de admisión o exámenes psicológicos o de conocimientos.'},
       {'t': 'Reglas de ingreso', 'icono': 'banco-c-soc-balanza',
        'p': ['La edad de cinco años es un referente, no una barrera.',
              'No se exige haber cursado prejardín o jardín.',
              'Si faltan documentos, se matricula de todas maneras.'],
        'narra': 'Otras reglas de ingreso: la edad de cinco años para transición es un referente, no una barrera; no se puede exigir '
                 'haber cursado prejardín o jardín; y si faltan documentos, la matrícula se formaliza de todas maneras.'},
       {'q': 'Un niño de seis años que no cursó transición llega a matricularse. ¿Qué hace el colegio?',
        'o': ['Lo matricula en transición, aunque tenga seis años.',
              'Le niega el cupo hasta el año siguiente.',
              'Lo admite en el grado de básica que le corresponde, con nivelación.',
              'Le exige cursar transición en otro colegio.'],
        'r': 2,
        'e': 'El niño de seis años o más que no cursó transición es admitido en el grado de básica correspondiente, con '
             'mecanismos de nivelación.'},
       {'p': ['Al menos un grado obligatorio: transición.', 'Sin pruebas de admisión.', 'La edad es un referente, no una barrera.'],
        'narra': 'Para recordar: al menos un grado obligatorio, transición; sin pruebas de admisión; y la edad es un referente, no '
                 'una barrera. Ahora, haga el reto del tema.'}),

    _v('disc_primaria', 'La básica primaria en la Ley General de Educación', 'La primaria en la ley', 'docente-rural',
       'Objetivos, áreas obligatorias y enseñanza obligatoria',
       'Hola. El docente de primaria suele orientar todas las áreas de un grado. Eso le da una ventaja: puede integrar. Veamos la ley.',
       {'t': 'Dónde está la primaria', 'icono': 'banco-c-esc-pupitre',
        'p': ['La básica tiene nueve grados; los cinco primeros son la primaria.',
              'Objetivos: habilidades comunicativas, cálculo y solución de problemas, valores para la convivencia.',
              'Nueve áreas obligatorias y fundamentales (art. 23).'],
        'narra': 'La educación básica tiene nueve grados, y los cinco primeros forman la primaria. Entre sus objetivos están las '
                 'habilidades comunicativas, los conocimientos matemáticos para solucionar problemas y los valores para la '
                 'convivencia democrática. Y se orientan las nueve áreas obligatorias y fundamentales.'},
       {'t': 'La enseñanza obligatoria (art. 14)',
        'p': ['Constitución e instrucción cívica; tiempo libre y deporte formativo.',
              'Ambiente; justicia, paz y democracia; educación sexual.'],
        'res': 'Salvo los dos primeros, no exigen asignatura: se incorporan al currículo.',
        'narra': 'El artículo 14 pide además la enseñanza obligatoria de la Constitución, el aprovechamiento del tiempo libre, la '
                 'protección del ambiente, la educación para la justicia y la paz, y la educación sexual. Salvo los dos primeros, '
                 'no exigen asignatura aparte: se incorporan a todo el plan de estudios.'},
       {'q': '¿Cuántos grados tiene el ciclo de básica primaria según la Ley 115?',
        'o': ['Cuatro grados.', 'Cinco grados.', 'Seis grados, con transición.', 'Nueve grados.'],
        'r': 1,
        'e': 'La básica tiene nueve grados: cinco de primaria y cuatro de secundaria. Transición pertenece al preescolar.'},
       {'t': 'La ventaja de integrar', 'icono': 'banco-c-tec-bombillo',
        'p': ['Un mismo docente tiene todas las áreas del grado.',
              'Proyectos que unen lenguaje, matemáticas, ciencias y sociales.',
              'La educación ambiental o la sexual se viven en todo el plan de estudios.'],
        'narra': 'Como el docente de primaria tiene todas las áreas del grado, puede diseñar proyectos que unan lenguaje, '
                 'matemáticas, ciencias y sociales, y trabajar temas como la educación ambiental a lo largo del plan de estudios.'},
       {'q': 'Según el parágrafo del artículo 14, ¿cómo se trabaja la educación ambiental en primaria?',
        'o': ['Como asignatura aparte con su propia nota.',
              'Incorporada al currículo y desarrollada en todo el plan de estudios.',
              'Solo en una semana ambiental al año.', 'Solo en el área de ciencias naturales.'],
        'r': 1,
        'e': 'Salvo los literales a) y b), la enseñanza obligatoria del artículo 14 se incorpora al currículo y se desarrolla '
             'en todo el plan de estudios.'},
       {'p': ['Primaria: cinco grados.', 'Nueve áreas y la enseñanza obligatoria.', 'Integrar es la gran ventaja.'],
        'narra': 'Para recordar: la primaria tiene cinco grados, nueve áreas y la enseñanza obligatoria del artículo 14; y su gran '
                 'ventaja es la integración. Ahora, haga el reto del tema.'}),

    _v('disc_quimica', 'La química en el currículo y sus referentes', 'La química en el currículo', 'docente-matematicas',
       'Estándares, DBA y los tres niveles de la química',
       'Bienvenido. Como la física, la química hace parte de ciencias naturales. Veamos cómo crece en los referentes y una idea clave para enseñarla.',
       {'t': 'Dónde está la química', 'icono': 'banco-c-tec-engranajes',
        'p': ['Hace parte de «Ciencias naturales y educación ambiental».',
              'Hasta 9.°, dentro del entorno físico.', 'En 10.° y 11.°, los procesos químicos son columna propia.'],
        'narra': 'La química hace parte del área de ciencias naturales. Hasta noveno está dentro del entorno físico, y en décimo y '
                 'undécimo los procesos químicos aparecen como columna propia de los Estándares.'},
       {'t': 'Los DBA de química',
        'p': ['8.°: reacciones, enlaces y gases.', '9.°: ácidos, bases y soluciones.',
              '10.°: mecanismos de reacción inorgánicos.', '11.°: compuestos orgánicos y grupos funcionales.'],
        'res': 'De la observación a la explicación y la representación.',
        'narra': 'Los DBA avanzan así: en octavo, reacciones, enlaces y gases; en noveno, ácidos, bases y soluciones; en décimo, '
                 'mecanismos de reacción de compuestos inorgánicos; y en undécimo, compuestos orgánicos y grupos funcionales.'},
       {'q': 'Según los DBA, ¿en qué grado se estudian la acidez, la basicidad y la formación de soluciones?',
        'o': ['8.°', '9.°', '10.°', '11.°'],
        'r': 1,
        'e': 'El DBA de química de 9.° trata la acidez y la basicidad y la formación de soluciones.'},
       {'t': 'Los tres niveles', 'icono': 'banco-c-tec-bombillo',
        'p': ['Macroscópico: lo que se observa (cambia el color, sale un gas).',
              'Submicroscópico: lo que lo explica (átomos, moléculas, enlaces).',
              'Simbólico: cómo se representa (fórmulas y ecuaciones).'],
        'narra': 'Una idea clave: la química se mueve entre tres niveles. El macroscópico, lo que se observa; el submicroscópico, '
                 'lo que lo explica con átomos y enlaces; y el simbólico, cómo se representa con fórmulas y ecuaciones. Muchas '
                 'dificultades vienen de saltar entre ellos sin hacerlo explícito.'},
       {'q': 'Un estudiante escribe bien la ecuación de una reacción, pero no sabe explicar qué pasa con los átomos. ¿Qué nivel le falta conectar?',
        'o': ['El macroscópico.', 'El submicroscópico.', 'El simbólico.', 'Ninguno: domina el tema.'],
        'r': 1,
        'e': 'Maneja el nivel simbólico, pero no lo conecta con el submicroscópico, que explica la reacción con átomos y enlaces.'},
       {'p': ['Parte de ciencias naturales.', 'Columna propia en 10.° y 11.°.', 'Conectar los tres niveles.'],
        'narra': 'Para recordar: la química es parte de ciencias naturales, tiene columna propia en décimo y undécimo, y se enseña '
                 'conectando los tres niveles. Ahora, haga el reto del tema.'}),

    _v('disc_religion', 'La educación religiosa en la Constitución y la ley', 'Ofrecer no es imponer', 'rector',
       'Área obligatoria y libertad religiosa',
       'Hola. La educación religiosa es un área obligatoria que nadie está obligado a recibir. Veamos cómo se armonizan esas dos ideas.',
       {'t': 'Las normas', 'icono': 'banco-c-soc-balanza',
        'p': ['Constitución, arts. 18 y 19: libertad de conciencia y de cultos.',
              'Constitución, art. 68: en los establecimientos del Estado nadie puede ser obligado a recibir educación religiosa.',
              'Ley 115, art. 23: educación religiosa, área obligatoria y fundamental.'],
        'narra': 'La Constitución protege la libertad de conciencia y de cultos, y su artículo 68 dice que en los establecimientos '
                 'del Estado nadie puede ser obligado a recibir educación religiosa. Al mismo tiempo, la Ley 115 incluye la '
                 'educación religiosa entre las áreas obligatorias y fundamentales.'},
       {'t': 'Cómo se armonizan',
        'p': ['El colegio debe ofrecer el área.', 'El estudiante, o sus padres si es menor, decide si la recibe.'],
        'res': 'Se imparte según la Ley 133 de 1994, de libertad religiosa.',
        'narra': 'Se armonizan así: el colegio debe ofrecer el área, y el estudiante, o sus padres si es menor de edad, decide si la '
                 'recibe. Y se imparte de acuerdo con la Ley 133 de 1994, que desarrolla la libertad religiosa y de cultos.'},
       {'q': 'En un colegio oficial, una familia pide que su hijo no reciba la clase de religión. ¿Qué hace el colegio?',
        'o': ['Le exige asistir porque el área es obligatoria.',
              'Respeta la decisión, porque nadie puede ser obligado a recibir educación religiosa.',
              'Le pide un certificado de otra iglesia.', 'Le pone nota mínima en el área.'],
        'r': 1,
        'e': 'El artículo 68 de la Constitución y el parágrafo del artículo 23 de la Ley 115 garantizan que en los colegios '
             'oficiales nadie sea obligado a recibir educación religiosa.'},
       {'t': 'Dos errores frecuentes', 'icono': 'banco-c-emo-pensando',
        'p': ['Creer que el colegio puede obligar a cursar un credo.',
              'Creer que el colegio puede dejar de ofrecer el área.'],
        'narra': 'Hay dos errores frecuentes en las opciones: creer que el colegio oficial puede obligar a cursar la clase de un '
                 'credo, y creer que el colegio puede dejar de ofrecer el área. Los dos son incorrectos.'},
       {'q': 'Un rector propone eliminar el área de educación religiosa del plan de estudios para evitar conflictos. ¿Es correcto?',
        'o': ['Sí, porque nadie está obligado a recibirla.', 'No: el área es obligatoria y debe ofrecerse.',
              'Sí, si lo aprueba el consejo de padres.', 'Solo en los colegios rurales.'],
        'r': 1,
        'e': 'El área debe ofrecerse en todos los establecimientos. Lo que no se puede es obligar a recibirla.'},
       {'p': ['El colegio ofrece el área.', 'El estudiante o su familia decide.', 'Ley 133 de 1994: libertad religiosa.'],
        'narra': 'Para recordar: el colegio ofrece el área, el estudiante o su familia decide si la recibe, y se imparte según la '
                 'Ley 133 de 1994. Ahora, haga el reto del tema.'}),

    _v('disc_sociales', 'Referentes y sentido del área de ciencias sociales', 'Para qué ciencias sociales', 'coordinadora',
       'Comprender la sociedad y actuar en ella',
       'Bienvenido. Las ciencias sociales escolares tienen un propósito que la prueba evalúa mucho. Veamos sus referentes y su sentido.',
       {'t': 'El área en la ley', 'icono': 'banco-c-soc-brujula',
        'p': ['«Ciencias sociales, historia, geografía, constitución política y democracia» (art. 23).',
              'La historia de Colombia, integrada a las ciencias sociales (Ley 1874 de 2017).',
              'En la media no se reemplaza por economía o política.'],
        'narra': 'La Ley 115 nombra el área ciencias sociales, historia, geografía, constitución política y democracia. La Ley 1874 '
                 'de 2017 reforzó la historia de Colombia como disciplina integrada a las ciencias sociales. Y en la media el área '
                 'no se reemplaza por economía o política.'},
       {'t': 'El propósito',
        'p': ['No es formar científicos sociales.', 'Sí es aprender a manejar fuentes y elementos de cartografía.'],
        'res': 'Reflexionar sobre la sociedad, ligado a la acción ciudadana.',
        'narra': 'Los Lineamientos aclaran que el objetivo no es formar científicos sociales. Pero el estudiante sí debe aprender a '
                 'manejar fuentes y elementos de cartografía. Los Estándares lo resumen: reflexionar sobre la sociedad, siempre '
                 'ligado a la acción ciudadana.'},
       {'q': 'Según los Lineamientos, ¿cuál es el objetivo del área de ciencias sociales en la básica y la media?',
        'o': ['Formar historiadores y geógrafos.',
              'Comprender la sociedad y actuar en ella, usando herramientas de las disciplinas sociales.',
              'Memorizar fechas, mapas y artículos de la Constitución.',
              'Preparar solo para la prueba Saber.'],
        'r': 1,
        'e': 'El área no busca formar científicos sociales, sino comprender la sociedad y actuar en ella, con herramientas como el '
             'manejo de fuentes y la cartografía.'},
       {'t': 'Los referentes', 'icono': 'banco-c-len-libro',
        'p': ['Lineamientos (2002): ejes generadores y preguntas problematizadoras.',
              'Estándares (2006) y DBA (2016).',
              'Lineamientos de Constitución y de Cátedra de Estudios Afrocolombianos.'],
        'narra': 'Los referentes son los Lineamientos de 2002, con ejes generadores y preguntas problematizadoras; los Estándares de '
                 '2006 y los DBA de 2016; y los lineamientos de Constitución política y de la Cátedra de Estudios Afrocolombianos.'},
       {'q': 'Una opción de respuesta reduce la clase de sociales a memorizar fechas y capitales. ¿Cómo la valora?',
        'o': ['Correcta, porque son la base del área.', 'Casi siempre incorrecta: el área busca comprender y actuar.',
              'Correcta, solo en primaria.', 'Correcta, si se evalúa con examen escrito.'],
        'r': 1,
        'e': 'El área integra disciplinas para comprender la sociedad y actuar en ella; reducirla a memorizar casi siempre es la '
             'opción equivocada.'},
       {'p': ['Comprender la sociedad y actuar en ella.', 'Manejar fuentes y cartografía.', 'Lineamientos, Estándares y DBA.'],
        'narra': 'Para recordar: el área busca comprender la sociedad y actuar en ella, con fuentes y cartografía, y se planea con '
                 'Lineamientos, Estándares y DBA. Ahora, haga el reto del tema.'}),

    _v('disc_tecnologia', 'La tecnología e informática en la ley y sus referentes', 'Tecnología no es solo informática', 'docente-matematicas',
       'Ley 115, Ley 1341 y la Guía 30',
       'Hola. El área se llama tecnología e informática, pero su referente deja claro que la informática es solo una parte. Veamos.',
       {'t': 'Las normas', 'icono': 'banco-c-tec-engranajes',
        'p': ['Ley 115, art. 23: «Tecnología e informática», área obligatoria.',
              'Fin 13: crear, investigar y adoptar la tecnología para el desarrollo.',
              'Ley 1341 de 2009: alfabetización digital y cátedra de TIC.'],
        'narra': 'La Ley 115 hace obligatoria el área de tecnología e informática, y su fin trece habla de la capacidad para crear, '
                 'investigar y adoptar la tecnología. La Ley 1341 de 2009, de TIC, pide apoyar la alfabetización digital, la '
                 'capacitación docente y la cátedra de TIC.'},
       {'t': 'La Guía 30',
        'p': ['Cuatro componentes y cinco grupos de grados.',
              'La tecnología es un campo interdisciplinario y transversal.'],
        'res': 'Cada colegio diseña sus planes según su PEI.',
        'narra': 'El referente es la Guía 30, de 2008: organiza las competencias en cuatro componentes y cinco grupos de grados, y '
                 'presenta la tecnología como un campo interdisciplinario, presente en todas las áreas. Cada colegio diseña sus '
                 'planes según su PEI.'},
       {'q': '¿Qué documento del MEN orienta la educación en tecnología?',
        'o': ['La Guía 22.', 'La Guía 30.', 'El Documento 14.', 'La Guía 34.'],
        'r': 1,
        'e': 'La Guía 30, «Ser competente en tecnología: ¡una necesidad para el desarrollo!», es el referente del área.'},
       {'t': 'Los cuatro componentes', 'icono': 'banco-c-tec-bombillo',
        'p': ['Naturaleza y evolución de la tecnología.', 'Apropiación y uso de la tecnología.',
              'Solución de problemas con tecnología.', 'Tecnología y sociedad.'],
        'narra': 'Los cuatro componentes son: naturaleza y evolución de la tecnología; apropiación y uso; solución de problemas con '
                 'tecnología; y tecnología y sociedad.'},
       {'q': 'Un colegio reduce el área a clases de ofimática. ¿Qué diría la Guía 30?',
        'o': ['Que es correcto, porque la informática es el área.',
              'Que la informática es una parte del campo tecnológico, no su totalidad.',
              'Que la ofimática solo se enseña en la media técnica.',
              'Que el área debe eliminarse si no hay computadores.'],
        'r': 1,
        'e': 'La Guía 30 deja claro que la informática es una parte del campo tecnológico; el área abarca también diseño, '
             'solución de problemas y relación con la sociedad.'},
       {'p': ['Área obligatoria (art. 23).', 'Guía 30: cuatro componentes.', 'La informática es solo una parte.'],
        'narra': 'Para recordar: es área obligatoria, la Guía 30 la organiza en cuatro componentes, y la informática es solo una '
                 'parte. Ahora, haga el reto del tema.'}),

    {
        'seccion': 'orientacion', 'tema': 'El servicio de orientación escolar', 'titulo': 'El servicio de orientación escolar',
        'guia': 'orientadora',
        'escenas': [
            ('portada', {'sub': 'Un servicio institucional, preventivo y articulado con el PEI',
                         'narra': 'Hola. La orientación escolar no es un consultorio aparte: es un servicio de todo el colegio. '
                                  'Veamos qué dice la norma y qué le corresponde al orientador.'}),
            ('ideas', {'t': 'Lo que dice la norma', 'icono': 'banco-c-len-pergamino',
                       'p': ['Decreto 1860 de 1994 (art. 40), hoy en el Decreto 1075 de 2015.',
                             'Objetivo: contribuir al pleno desarrollo de la personalidad de los estudiantes.',
                             'Ley 115, art. 13: acciones de orientación escolar, profesional y ocupacional.'],
                       'narra': 'El Decreto 1860 de 1994, hoy compilado en el Decreto 1075 de 2015, ordena que todos los '
                                'establecimientos presten un servicio de orientación, con el objetivo de contribuir al pleno '
                                'desarrollo de la personalidad de los estudiantes. Y la Ley 115 pone entre sus objetivos '
                                'desarrollar acciones de orientación escolar, profesional y ocupacional.'}),
            ('ejemplo', {'t': 'Los frentes del servicio',
                         'p': ['Toma de decisiones y aptitudes e intereses.',
                               'Solución de conflictos; participación; desarrollo de valores.'],
                         'res': 'El orientador lidera y articula; no reemplaza a los docentes.',
                         'narra': 'El servicio tiene varios frentes: la toma de decisiones, la identificación de aptitudes e '
                                  'intereses, la solución de conflictos, la participación y el desarrollo de valores. Todos los '
                                  'docentes orientan; el orientador lidera, articula y da método a ese trabajo.'}),
            ('pregunta', {'q': '¿Cuál es el objetivo general del servicio de orientación según el Decreto 1860 de 1994?',
                          'o': ['Atender a los estudiantes con problemas de disciplina.',
                                'Contribuir al pleno desarrollo de la personalidad de los estudiantes.',
                                'Hacer diagnósticos clínicos a los estudiantes.',
                                'Reemplazar a los docentes en la dirección de grupo.'],
                          'r': 1,
                          'e': 'El artículo 40 del Decreto 1860, compilado en el Decreto 1075, fija ese objetivo general.'}),
            ('situacion', {'lugar': 'sala de orientación',
                           'ctx': 'El rector pide a la orientadora atender solo los casos graves que le remitan.',
                           'd': [('rector-explica', 'Usted encárguese de los casos difíciles; lo demás lo vemos después.'),
                                 ('orientadora-explica', 'También necesitamos un plan preventivo con los cursos y las familias.')],
                           'narra': 'Veamos una situación frecuente.'}),
            ('pregunta', {'q': '¿Qué enfoque del servicio de orientación es más adecuado?',
                          'o': ['Atender solo los casos cuando ya hay una crisis.',
                                'Un enfoque preventivo y planeado, articulado con el PEI, además de la atención de casos.',
                                'Hacer charlas masivas sin seguimiento.', 'Trabajar solo con los docentes.'],
                          'r': 1,
                          'e': 'La orientación es preventiva, planeada y articulada con el PEI; no se reduce a atender casos que '
                               'ya estallaron.'}),
            ('cierre', {'p': ['Servicio institucional (Decreto 1075).', 'Pleno desarrollo de la personalidad.',
                              'Preventivo, planeado y articulado.'],
                        'narra': 'Para recordar: la orientación es un servicio institucional, busca el pleno desarrollo de la '
                                 'personalidad, y es preventiva, planeada y articulada con el PEI. Ahora, haga el reto del tema.'}),
        ],
    },
]
