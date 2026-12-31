"""Videos de pizarra: segundo tema de cada unidad por área, casi siempre la didáctica y la evaluación (tanda 11).

Los datos salen de las guías de cada unidad; los casos y las preguntas son propios.
"""
from .tanda10_areas import _v

VIDEOS = [
    _v('disc_artistica', 'Didáctica, evaluación y currículo del área', 'Evaluar en educación artística', 'docente-rural',
       'Proceso, imaginación y autoevaluación',
       'Hola. En artes, evaluar solo el producto final se queda corto. Veamos qué propone el Documento 16 para evaluar bien.',
       {'t': 'Una evaluación formativa', 'icono': 'banco-c-art-paleta',
        'p': ['Motivadora y nunca sancionatoria.', 'Continua y centrada en cómo aprende el estudiante.',
              'Usa varias técnicas y fomenta la autoevaluación.'],
        'narra': 'El Documento 16 describe una evaluación formativa: motivadora y nunca sancionatoria, continua, centrada en cómo '
                 'aprende el estudiante sin descuidar la calidad de lo que aprende, con varias técnicas y con espacio para la '
                 'autoevaluación.'},
       {'t': 'Qué evaluar',
        'p': ['Habilidad técnica.', 'Aspectos estéticos y expresivos.', 'Imaginación creadora y gestión de la obra ante el público.'],
        'res': 'No todo lo técnicamente bien hecho supone imaginación.',
        'narra': 'Siguiendo a Eisner, se evalúan la habilidad técnica, los aspectos estéticos y expresivos, la imaginación creadora '
                 'y, como aporte del documento, la gestión para mostrar la obra al público. Y una advertencia: no todo lo '
                 'técnicamente bien realizado supone imaginación.'},
       {'q': 'Un docente califica los dibujos solo por lo parecidos que quedan al modelo. ¿Qué le falta según el Documento 16?',
        'o': ['Nada: la técnica es lo único que se puede medir.', 'Valorar también lo expresivo, la imaginación y el proceso.',
              'Calificar por la calidad de los materiales.', 'Poner más ejercicios de copia.'],
        'r': 1,
        'e': 'El documento pide evaluar, además de la técnica, los aspectos expresivos, la imaginación creadora y el proceso.'},
       {'t': 'Cómo evaluar', 'icono': 'banco-c-len-cuaderno',
        'p': ['Diagnóstica, para partir de puntos de partida distintos.', 'Coevaluación entre estudiantes y docente.',
              'Autoevaluación del propio trabajo.'],
        'narra': 'En cuanto al cómo: una evaluación diagnóstica para partir de los puntos de partida de cada uno, la coevaluación '
                 'entre estudiantes y docente, y la autoevaluación del propio trabajo.'},
       {'q': '¿Qué instrumento recoge mejor el proceso creativo de un estudiante a lo largo del período?',
        'o': ['Un examen escrito de historia del arte.', 'Una bitácora o portafolio con bocetos, pruebas y reflexiones.',
              'La nota de la obra final.', 'La lista de asistencia.'],
        'r': 1,
        'e': 'La bitácora o el portafolio muestran el proceso, no solo el resultado, y permiten la autoevaluación.'},
       {'p': ['Formativa, nunca sancionatoria.', 'Técnica, expresión, imaginación y gestión.', 'Diagnóstica, coevaluación y autoevaluación.'],
        'narra': 'Para recordar: la evaluación en artes es formativa; mira la técnica, la expresión, la imaginación y la gestión; y '
                 'usa diagnóstico, coevaluación y autoevaluación. Ahora, haga el reto del tema.'}),

    _v('disc_deporte', 'Didáctica y evaluación de la educación física', 'Enseñar y evaluar en educación física', 'docente-matematicas',
       'Del mando directo al descubrimiento guiado',
       'Bienvenido. La clase de educación física ha cambiado: el estudiante pasa a ser protagonista. Veamos cómo se enseña y se evalúa.',
       {'t': 'El estudiante protagonista', 'icono': 'banco-c-dep-balon',
        'p': ['Pasar de un estudiante pasivo a uno activo y con iniciativa.',
              'La técnica motriz no es un fin en sí misma.',
              'El docente estimula aprendizajes en lugar de solo mandar.'],
        'narra': 'El Documento 15 busca pasar de un estudiante dependiente y pasivo a uno participativo y con iniciativa. La técnica '
                 'motriz no es un fin en sí misma, y el docente cede el autoritarismo para estimular aprendizajes.'},
       {'t': 'Dos estilos de enseñanza',
        'p': ['Directivo (mando directo): para momentos breves, como la seguridad.',
              'No directivo (descubrimiento guiado, resolución de problemas): la mayor parte del proceso.'],
        'res': 'Pluralidad de métodos, con predominio del enfoque no directivo.',
        'narra': 'Hay dos estilos. El directivo, o mando directo, sirve para momentos breves, como una técnica de riesgo o la '
                 'seguridad. El no directivo, con descubrimiento guiado y resolución de problemas, debe ocupar la mayor parte del '
                 'proceso.'},
       {'q': 'Un docente quiere que los estudiantes encuentren distintas formas de pasar un obstáculo. ¿Qué estilo usa?',
        'o': ['Mando directo.', 'Descubrimiento guiado o resolución de problemas.', 'Asignación de tareas sin retroalimentación.',
              'Ninguno: es juego libre.'],
        'r': 1,
        'e': 'Cuando el estudiante busca y decide soluciones motrices, el estilo es no directivo: descubrimiento guiado o '
             'resolución de problemas.'},
       {'t': 'Evaluar por desempeños', 'icono': 'banco-c-dep-cronometro',
        'p': ['El desempeño es la manifestación observable de una competencia.',
              'Técnicas cualitativas y cuantitativas.', 'La retroalimentación es clave en el aprendizaje motor.'],
        'narra': 'La evaluación se hace por desempeños, que son la manifestación observable de una competencia, con técnicas '
                 'cualitativas y cuantitativas. Y la retroalimentación sobre la ejecución es una condición clave del aprendizaje motor.'},
       {'q': '¿Qué forma de evaluar es más coherente con el Documento 15?',
        'o': ['Calificar solo el tiempo en una prueba de velocidad.',
              'Observar el progreso de cada estudiante en sus desempeños, con criterios claros.',
              'Calificar el uniforme y la asistencia.', 'Dar la nota según el puesto en la competencia.'],
        'r': 1,
        'e': 'Se evalúan desempeños observables y el progreso de cada estudiante, no solo marcas o puestos.'},
       {'p': ['Estudiante protagonista.', 'Más descubrimiento guiado que mando directo.', 'Evaluar desempeños y retroalimentar.'],
        'narra': 'Para recordar: el estudiante es protagonista, predomina el descubrimiento guiado sobre el mando directo, y se '
                 'evalúan desempeños con retroalimentación. Ahora, haga el reto del tema.'}),

    _v('disc_economia', 'Didáctica y evaluación de las ciencias económicas y políticas', 'Enseñar economía desde el contexto', 'coordinador',
       'La ruta del Documento 26 y las estrategias activas',
       'Hola. La economía se aprende mejor cuando parte de la vida real de los estudiantes. Veamos la ruta que propone el Documento 26.',
       {'t': 'La ruta del proyecto', 'icono': 'banco-c-soc-brujula',
        'p': ['Motivación con situaciones cotidianas y de la región.',
              'Lectura de contexto: actores, quién gana y quién pierde.',
              'Selección de una problemática, proyecto, socialización y evaluación.'],
        'narra': 'El Documento 26 propone una ruta: motivar con situaciones cotidianas y actividades económicas de la región; leer '
                 'el contexto preguntando qué actores intervienen, a quién beneficia y a quién perjudica; escoger una '
                 'problemática; desarrollar el proyecto; y socializar y evaluar.'},
       {'t': 'Estrategias activas',
        'p': ['Simulación de un mercado escolar.', 'Análisis de prensa y datos.', 'Estudio de caso y debate con argumentos.'],
        'res': 'Interpretar, argumentar con datos y proponer.',
        'narra': 'Algunas estrategias activas: simular un mercado escolar con precios que cambian según la oferta y la demanda, '
                 'analizar noticias y datos, estudiar un caso del municipio o debatir con argumentos.'},
       {'q': 'Según la ruta del Documento 26, ¿qué pregunta corresponde a la «lectura de contexto»?',
        'o': ['¿Cuál es la definición de inflación?', '¿Qué actores están involucrados y a quiénes beneficia o perjudica la situación?',
              '¿Cuántas páginas tiene el informe?', '¿Qué nota sacó el grupo?'],
        'r': 1,
        'e': 'La lectura de contexto analiza la situación, sus actores y a quiénes beneficia o perjudica.'},
       {'t': 'Evaluar', 'icono': 'banco-c-mat-grafica',
        'p': ['Evaluación formativa, no solo un momento final.', 'Desempeños: interpretar gráficos, argumentar, proponer.',
              'Rúbricas de debate y de proyecto.'],
        'narra': 'La evaluación es formativa, como pide el Decreto 1290, y no solo un momento final. Se evalúan desempeños como '
                 'interpretar un gráfico, argumentar con datos o proponer soluciones, con instrumentos como rúbricas de debate y de proyecto.'},
       {'q': '¿Qué actividad desarrolla mejor la comprensión de la oferta y la demanda?',
        'o': ['Copiar la definición del libro.', 'Simular un mercado en el que los precios cambian según la oferta y la demanda.',
              'Memorizar la curva de demanda.', 'Responder un cuestionario de verdadero o falso.'],
        'r': 1,
        'e': 'La simulación permite vivir y analizar cómo cambian los precios, y luego explicarlo con conceptos.'},
       {'p': ['Partir del contexto.', 'Estrategias activas con datos reales.', 'Evaluación formativa por desempeños.'],
        'narra': 'Para recordar: partir del contexto, usar estrategias activas con datos reales y evaluar de forma formativa por '
                 'desempeños. Ahora, haga el reto del tema.'}),

    _v('disc_etica', 'Didáctica y evaluación de la ética', 'Enseñar y evaluar la ética', 'orientadora',
       'Dilemas, diálogo y una evaluación especial',
       'Bienvenido. La ética no se aprende con sermones ni se evalúa diciendo quién es bueno. Veamos estrategias y criterios.',
       {'t': 'Estrategias de aula', 'icono': 'banco-c-len-globo-dialogo',
        'p': ['Dilemas morales y análisis de casos.', 'Juego de roles para ponerse en el lugar del otro.',
              'Asambleas y construcción de acuerdos; diario reflexivo.'],
        'narra': 'Algunas estrategias: discutir dilemas morales y analizar casos, el juego de roles para ponerse en el lugar del '
                 'otro, las asambleas para construir acuerdos y el diario reflexivo.'},
       {'t': 'Una evaluación especial',
        'p': ['Es un campo particular: el ser humano como totalidad.', 'No homogeneizante: no hay un solo patrón.',
              'Permanente, participativa y con autoevaluación.'],
        'res': 'Se evalúan procesos observables, no si el estudiante «es bueno».',
        'narra': 'Los lineamientos dicen que la evaluación en ética es un campo especial. Debe ser contextualizada, no '
                 'homogeneizante, permanente, participativa y con autoevaluación. Se evalúan procesos observables, no si el '
                 'estudiante es bueno o malo.'},
       {'q': '¿Qué evalúa el docente de ética según los lineamientos?',
        'o': ['Si el estudiante es una buena persona.', 'La calidad de sus argumentos, su participación y su reflexión sobre sus acciones.',
              'Sus creencias religiosas.', 'Su nota de comportamiento.'],
        'r': 1,
        'e': 'Se evalúan procesos observables: argumentos, participación en acuerdos, toma de perspectiva y reflexión.'},
       {'t': 'El papel del diálogo', 'icono': 'banco-c-soc-familia',
        'p': ['El diálogo es la herramienta fundamental de la evaluación.', 'Intervienen todos los actores.',
              'El estudiante confronta sus juicios con sus acciones.'],
        'narra': 'El diálogo es la herramienta fundamental: intervienen todos los actores y el estudiante confronta la coherencia '
                 'entre sus juicios morales y sus acciones.'},
       {'q': 'Un docente presenta un dilema y pide que los estudiantes argumenten distintas posiciones. ¿Qué desarrolla?',
        'o': ['La memoria de las normas.', 'El juicio y el razonamiento moral.', 'La obediencia a la autoridad.', 'La caligrafía.'],
        'r': 1,
        'e': 'Discutir dilemas con argumentos desarrolla el juicio moral y la capacidad de considerar otras perspectivas.'},
       {'p': ['Dilemas, casos, roles y acuerdos.', 'Evaluación permanente y participativa.', 'Procesos, no etiquetas.'],
        'narra': 'Para recordar: dilemas, casos, juego de roles y acuerdos; una evaluación permanente y participativa; y procesos, '
                 'no etiquetas. Ahora, haga el reto del tema.'}),

    _v('disc_filosofia', 'Didáctica y evaluación de la filosofía', 'No se aprende filosofía, se aprende a filosofar', 'docente-matematicas',
       'Problemas significativos, textos y seminario',
       'Hola. El Documento 14 parte de una idea de Kant: no se aprende filosofía, se aprende a filosofar. Veamos qué implica en el aula.',
       {'t': 'Un currículo basado en problemas', 'icono': 'banco-c-tec-bombillo',
        'p': ['Problemas significativos, que los estudiantes de verdad enfrentan.',
              'Núcleos de problemas que integran preguntas, autores y situaciones.',
              'El docente como investigador; el estudiante, protagonista.'],
        'narra': 'El currículo se organiza en problemas significativos, que los estudiantes de verdad enfrentan, agrupados en '
                 'núcleos que integran preguntas, autores y situaciones cotidianas. El docente asume una postura de investigador y '
                 'el estudiante es protagonista.'},
       {'t': 'Estrategias',
        'p': ['Lectura y comentario de textos filosóficos.', 'Seminario con relator, correlator y protocolante.',
              'Disertación escrita y debate.'],
        'res': 'Ningún ejercicio filosófico desligado de los filósofos.',
        'narra': 'Las estrategias son la lectura y el comentario de textos, el seminario, con papeles de relator, correlator y '
                 'protocolante que se alternan, la disertación escrita y el debate. El documento insiste en que no hay ejercicio '
                 'filosófico desligado de los textos de los filósofos.'},
       {'q': 'En un seminario, ¿qué papel registra lo discutido en la sesión?',
        'o': ['El relator.', 'El correlator.', 'El protocolante.', 'El moderador externo.'],
        'r': 2,
        'e': 'El protocolante elabora el protocolo, el registro de lo discutido; el relator presenta el texto y el correlator lo comenta.'},
       {'t': 'Lo que hay que evitar', 'icono': 'banco-c-emo-pensando',
        'p': ['La transmisión de conocimientos sin problema.', 'La galería de filósofos e ideas.',
              'El monólogo o la escucha pasiva.'],
        'narra': 'Hay que evitar la transmisión de conocimientos sin un problema de fondo, la exposición erudita de una galería de '
                 'filósofos, y el monólogo o la escucha pasiva: ahí no hay trabajo filosófico.'},
       {'q': '¿Qué propuesta es más coherente con el Documento 14?',
        'o': ['Exponer la vida de cada filósofo en orden cronológico.',
              'Organizar el curso en preguntas significativas y trabajarlas con textos, seminario y disertación.',
              'Dictar resúmenes para memorizar.', 'Evaluar con preguntas de fechas.'],
        'r': 1,
        'e': 'El documento propone partir de problemas significativos y trabajarlos con textos y estrategias de diálogo y escritura.'},
       {'p': ['Aprender a filosofar.', 'Problemas significativos y textos.', 'Seminario, disertación y debate.'],
        'narra': 'Para recordar: aprender a filosofar, con problemas significativos y textos, a través del seminario, la '
                 'disertación y el debate. Ahora, haga el reto del tema.'}),

    _v('disc_fisica', 'Didáctica y evaluación de la física', 'Enseñar física desde las ideas previas', 'docente-matematicas',
       'Predecir, probar y modelar',
       'Bienvenido. Los estudiantes llegan a la clase de física con ideas sobre el movimiento, el calor o la electricidad. Partir de ellas es clave.',
       {'t': 'Ideas previas frecuentes', 'icono': 'banco-c-emo-pensando',
        'p': ['«Sin fuerza, el movimiento se acaba».', '«Los cuerpos pesados caen más rápido».',
              '«La corriente se gasta en el bombillo».'],
        'narra': 'Algunas ideas previas frecuentes: que sin fuerza el movimiento se acaba, cuando en realidad lo frena la fricción; '
                 'que los cuerpos pesados caen más rápido, cuando sin aire todos caen con la misma aceleración; o que la corriente '
                 'se gasta en el bombillo, cuando lo que se transforma es la energía.'},
       {'t': 'Una secuencia para modelar',
        'p': ['Fenómeno → pregunta → hipótesis → datos.', 'Modelo (ecuación) → predicción → contraste.'],
        'res': 'La ecuación llega como resumen de una regularidad ya vista.',
        'narra': 'Una secuencia recomendable: fenómeno cotidiano, pregunta, hipótesis, datos en tablas y gráficas, modelo, '
                 'predicción y contraste. La ecuación llega como resumen de una regularidad que los estudiantes ya vieron, no como '
                 'punto de partida.'},
       {'q': 'Un estudiante cree que una piedra cae más rápido que una hoja de papel arrugada del mismo tamaño. ¿Qué hace el docente?',
        'o': ['Le explica la fórmula de la caída libre y sigue.',
              'Le pide predecir, soltarlas juntas y discutir el resultado y el papel del aire.',
              'Le dice que está equivocado.', 'Le pone ejercicios de la guía.'],
        'r': 1,
        'e': 'Poner a prueba la idea previa con una predicción y discutir el resultado es más efectivo que repetir la explicación.'},
       {'t': 'Laboratorio y error', 'icono': 'banco-c-cie-tubo-ensayo',
        'p': ['Materiales sencillos: carritos, péndulos, resortes.', 'Simulaciones para lo que no se ve.',
              'Interpretar resultados con su error experimental.'],
        'narra': 'Un laboratorio no necesita equipos costosos: carritos, péndulos y resortes sirven si parten de una pregunta. Las '
                 'simulaciones ayudan con lo que no se ve, y los resultados se interpretan considerando el error experimental.'},
       {'q': 'Un grupo obtiene g = 9,4 m/s² con un péndulo. ¿Qué es lo más formativo?',
        'o': ['Decirles que cambien el dato a 9,8.', 'Analizar las fuentes de error y si la diferencia es razonable.',
              'Repetir la práctica el docente.', 'Calificar la práctica como perdida.'],
        'r': 1,
        'e': 'Interpretar el resultado con su error experimental es parte del trabajo científico que piden los Estándares.'},
       {'p': ['Partir de las ideas previas.', 'Predecir, probar y modelar.', 'Interpretar el error experimental.'],
        'narra': 'Para recordar: partir de las ideas previas, predecir, probar y modelar, e interpretar el error experimental. '
                 'Ahora, haga el reto del tema.'}),

    _v('disc_ingles', 'Bilingüismo, lengua extranjera y niveles del MCER', 'Lengua extranjera y niveles del Marco Común', 'docente-rural',
       'Bilingüismo, segunda lengua, lengua extranjera y metas por grados',
       'Hola. En las preguntas de inglés aparecen conceptos que se confunden y una escala de niveles. Veamos ambos.',
       {'t': 'Tres conceptos', 'icono': 'banco-c-len-globo-dialogo',
        'p': ['Bilingüismo: grados de dominio para comunicarse en más de una lengua.',
              'Segunda lengua: imprescindible en la vida oficial y social del entorno.',
              'Lengua extranjera: no se habla en el entorno; se aprende sobre todo en el aula.'],
        'narra': 'La Guía 22 distingue tres conceptos. El bilingüismo son los grados de dominio con que una persona se comunica en '
                 'más de una lengua. La segunda lengua es imprescindible en la vida oficial y social del entorno. Y la lengua '
                 'extranjera es la que no se habla en el ambiente inmediato y se aprende principalmente en el aula.'},
       {'t': 'Las metas por grados',
        'p': ['1.° a 3.°: A1. 4.° y 5.°: A2.1. 6.° y 7.°: A2.2.', '8.° y 9.°: B1.1. 10.° y 11.°: B1.2.'],
        'res': 'Meta al egresar: B1. Para docentes de inglés: B2.',
        'narra': 'Las metas por grados son: A1 de primero a tercero; A2.1 en cuarto y quinto; A2.2 en sexto y séptimo; B1.1 en '
                 'octavo y noveno; y B1.2 en décimo y undécimo. La meta al terminar el colegio es B1, y para los docentes de inglés, B2.'},
       {'q': 'Según la Guía 22, ¿qué carácter tiene el inglés en el contexto colombiano?',
        'o': ['Segunda lengua.', 'Lengua materna.', 'Lengua extranjera.', 'Lengua oficial.'],
        'r': 2,
        'e': 'La Guía 22 concluye que en el contexto colombiano el inglés tiene carácter de lengua extranjera.'},
       {'t': 'Un punto de partida', 'icono': 'banco-c-mat-grafica',
        'p': ['Los niveles son referencia, no un techo.', 'A2 y B1 se dividieron para que las metas fueran alcanzables.',
              'Cada colegio parte de su realidad.'],
        'narra': 'Los niveles son un punto de referencia y no un techo. A2 y B1 se dividieron en dos para que las metas fueran '
                 'alcanzables, y cada colegio parte de su propia realidad.'},
       {'q': '¿Qué nivel del Marco Común Europeo se espera al terminar el grado 11?',
        'o': ['A1', 'A2', 'B1', 'C1'],
        'r': 2,
        'e': 'La meta de la Guía 22 para quien termina el colegio es el nivel B1 (pre intermedio).'},
       {'p': ['El inglés es lengua extranjera en Colombia.', 'Metas de A1 a B1 por grados.', 'B2 para los docentes.'],
        'narra': 'Para recordar: en Colombia el inglés es lengua extranjera, las metas van de A1 a B1 por grados, y B2 es el nivel '
                 'para los docentes. Ahora, haga el reto del tema.'}),

    _v('disc_lenguaje', 'Enfoque y competencias del lenguaje', 'El enfoque y las competencias del lenguaje', 'docente-rural',
       'De lo semántico-comunicativo a la significación',
       'Bienvenido. Los Lineamientos de lengua castellana proponen un enfoque y una lista de competencias que aparecen mucho en la prueba.',
       {'t': 'El enfoque', 'icono': 'banco-c-len-libro',
        'p': ['Semántico-comunicativo: el significado y el acto de comunicación como unidad de trabajo.',
              'Los Lineamientos amplían hacia la significación.',
              'El lenguaje sirve para comunicar, conocer y construir identidad.'],
        'narra': 'La renovación curricular trajo el enfoque semántico-comunicativo: atender a la construcción del significado y '
                 'tomar el acto de comunicación como unidad de trabajo. Los Lineamientos amplían la mirada hacia la significación: '
                 'el lenguaje también sirve para conocer el mundo y construir la identidad.'},
       {'t': 'Las competencias',
        'p': ['Gramatical, textual y semántica.', 'Pragmática, enciclopédica, literaria y poética.'],
        'res': 'Siete competencias asociadas a la significación.',
        'narra': 'Los Lineamientos asocian siete competencias a la significación: gramatical, textual, semántica, pragmática o '
                 'sociocultural, enciclopédica, literaria y poética.'},
       {'q': 'Un estudiante adapta su forma de hablar cuando se dirige al rector y cuando habla con sus amigos. ¿Qué competencia muestra?',
        'o': ['La gramatical.', 'La pragmática o sociocultural.', 'La literaria.', 'La enciclopédica.'],
        'r': 1,
        'e': 'Reconocer y usar las reglas contextuales de la comunicación, como el registro según el interlocutor, es la '
             'competencia pragmática.'},
       {'t': 'Distinguir las competencias', 'icono': 'banco-c-len-lapiz',
        'p': ['Textual: coherencia y cohesión.', 'Semántica: significados y léxico según el contexto.',
              'Poética: inventar mundos y buscar un estilo propio.'],
        'narra': 'Para distinguirlas: la textual tiene que ver con la coherencia y la cohesión; la semántica, con los significados y '
                 'el léxico según el contexto; y la poética, con inventar mundos posibles y buscar un estilo propio.'},
       {'q': 'Un texto tiene buenas ideas, pero los párrafos no se conectan y salta de un tema a otro. ¿Qué competencia hay que fortalecer?',
        'o': ['La textual (coherencia y cohesión).', 'La poética.', 'La pragmática.', 'La enciclopédica.'],
        'r': 0,
        'e': 'La coherencia y la cohesión de los enunciados y del texto son propias de la competencia textual.'},
       {'p': ['Enfoque semántico-comunicativo y significación.', 'Siete competencias.', 'Pragmática: el contexto; textual: coherencia.'],
        'narra': 'Para recordar: enfoque semántico-comunicativo ampliado a la significación, siete competencias, la pragmática para '
                 'el contexto y la textual para la coherencia. Ahora, haga el reto del tema.'}),

    _v('disc_naturales', 'Didáctica y evaluación en ciencias', 'Cómo enseñar ciencias según los referentes', 'docente-rural',
       'Indagación orientada y profundidad antes que cobertura',
       'Hola. Los Estándares de ciencias naturales dicen con claridad cómo enseñar. Veamos sus ideas principales.',
       {'t': 'Ideas de los Estándares', 'icono': 'banco-c-cie-microscopio',
        'p': ['Conceptos, maneras de proceder y compromiso social, juntos.',
              'Ni transmisión ni descubrimiento puro: indagación orientada.',
              'Profundidad antes que cobertura.'],
        'narra': 'Los Estándares piden desarrollar juntos los conceptos científicos, las maneras de proceder y el compromiso social. '
                 'Rechazan tanto la transmisión como el descubrimiento puro, y proponen la indagación orientada. Y piden privilegiar '
                 'la profundidad sobre la cobertura de contenidos.'},
       {'t': 'El papel del docente',
        'p': ['Acompaña la investigación de los estudiantes.', 'Pequeñas comunidades científicas en el aula.'],
        'res': 'Aprendizaje significativo: aplicar lo aprendido en otro contexto.',
        'narra': 'El docente no se limita a transmitir o a hacer demostraciones: acompaña la investigación de sus estudiantes, que '
                 'trabajan como pequeñas comunidades científicas. Y el aprendizaje es significativo cuando se puede aplicar en un '
                 'contexto distinto.'},
       {'q': 'Un docente tiene que escoger entre ver todo el libro rápido o profundizar en menos temas. ¿Qué recomiendan los Estándares?',
        'o': ['Cubrir todo el libro, aunque sea rápido.', 'Privilegiar la profundización sobre el cubrimiento.',
              'Dejar los temas difíciles para el otro año.', 'Escoger los temas que más le gustan.'],
        'r': 1,
        'e': 'Los Estándares piden privilegiar la profundización sobre el cubrimiento de los contenidos disciplinares.'},
       {'t': 'Ciencias desde temprano', 'icono': 'banco-c-cie-planta',
        'p': ['Si la formación se aplaza, cuesta más cambiar las ideas alternativas.',
              'Los DBA: enunciado, evidencias y ejemplo.', 'Las evidencias muestran si se alcanza el aprendizaje.'],
        'narra': 'También piden empezar desde los primeros años: si la formación se aplaza, es más difícil cambiar las concepciones '
                 'alternativas. Y para planear, los DBA traen un enunciado, evidencias de aprendizaje y un ejemplo.'},
       {'q': '¿Qué se entiende por indagación orientada?',
        'o': ['Que el docente explique todo y los estudiantes copien.',
              'Que los estudiantes investiguen con el acompañamiento y la guía del docente.',
              'Que redescubran solos todo lo que ya se sabe.', 'Que hagan experimentos sin pregunta.'],
        'r': 1,
        'e': 'La indagación orientada evita los extremos: ni transmisión pura ni descubrimiento sin guía.'},
       {'p': ['Indagación orientada.', 'Profundidad antes que cobertura.', 'El docente acompaña.'],
        'narra': 'Para recordar: indagación orientada, profundidad antes que cobertura y un docente que acompaña la investigación. '
                 'Ahora, haga el reto del tema.'}),

    _v('disc_preescolar', 'Principios pedagógicos: integralidad, participación y lúdica', 'Los tres principios del preescolar', 'orientadora',
       'Integralidad, participación y lúdica',
       'Bienvenido. Los Lineamientos de preescolar se apoyan en tres principios pedagógicos. Veamos cómo se reconocen en el aula.',
       {'t': 'Los tres principios', 'icono': 'banco-c-emo-feliz',
        'p': ['Integralidad: el niño como ser único y social, en todas sus dimensiones.',
              'Participación: el trabajo en grupo para aceptarse a sí mismo y al otro.',
              'Lúdica: el juego como dinamizador de la vida del niño.'],
        'narra': 'Los tres principios son: la integralidad, que reconoce al niño como ser único y social y abarca todas las '
                 'dimensiones de su desarrollo; la participación, que ve el trabajo en grupo como espacio para aceptarse a sí mismo '
                 'y al otro; y la lúdica, que reconoce el juego como dinamizador de la vida del niño.'},
       {'t': 'Una experiencia integral',
        'p': ['Preparar una ensalada de frutas en el aula.', 'Se habla, se cuenta, se comparte y se cuida.'],
        'res': 'Lenguaje, pensamiento, convivencia y cuidado en una misma experiencia.',
        'narra': 'Por ejemplo, preparar una ensalada de frutas: los niños conversan, cuentan, comparten y cuidan su cuerpo. En una '
                 'misma experiencia se trabajan varias dimensiones. Eso es integralidad.'},
       {'q': 'Una docente usa el juego solo como premio cuando los niños terminan sus planas. ¿Qué principio desconoce?',
        'o': ['La integralidad.', 'La participación.', 'La lúdica.', 'Ninguno.'],
        'r': 2,
        'e': 'Según la lúdica, el juego es el centro de la jornada y medio de aprendizaje, no un premio después del trabajo.'},
       {'t': 'La participación en el aula', 'icono': 'banco-c-soc-familia',
        'p': ['Asambleas y acuerdos construidos con los niños.', 'Familias que participan en los proyectos.',
              'Escuchar y valorar las ideas de todos.'],
        'narra': 'La participación se ve en las asambleas, en los acuerdos construidos con los niños, en las familias que '
                 'participan en los proyectos y en un aula donde se escuchan y valoran las ideas de todos.'},
       {'q': 'Los niños y la docente construyen juntos los acuerdos del salón. ¿Qué principio se evidencia?',
        'o': ['La participación.', 'La lúdica.', 'La integralidad.', 'La autonomía institucional.'],
        'r': 0,
        'e': 'Construir acuerdos en grupo es expresión del principio de participación.'},
       {'p': ['Integralidad: todas las dimensiones.', 'Participación: el grupo y la familia.', 'Lúdica: el juego en el centro.'],
        'narra': 'Para recordar: integralidad, todas las dimensiones; participación, el grupo y la familia; lúdica, el juego en el '
                 'centro. Ahora, haga el reto del tema.'}),

    _v('disc_primaria', 'Estándares y DBA para planear en primaria', 'Estándares y DBA en primaria', 'coordinadora',
       'Qué es un estándar y cómo se articula con los DBA',
       'Hola. Para planear en primaria hay que tener claro qué es un estándar, qué no es, y cómo se relaciona con los DBA.',
       {'t': 'Qué es un estándar', 'icono': 'banco-c-len-libro',
        'p': ['Un criterio claro y público para juzgar si se cumplen expectativas comunes de calidad.',
              'No es un mínimo, ni un objetivo, ni un logro.',
              'En primaria: grupos de 1.° a 3.° y de 4.° a 5.°.'],
        'narra': 'Un estándar es un criterio claro y público que permite juzgar si se cumplen unas expectativas comunes de calidad. '
                 'Los Estándares aclaran que no son criterios mínimos, ni objetivos, ni logros. En primaria se organizan en dos '
                 'grupos de grados: de primero a tercero y de cuarto a quinto.'},
       {'t': 'Construir a lo largo del grupo',
        'p': ['Lo esperado al final de 3.° no se dicta en 3.°.', 'Se construye en 1.°, 2.° y 3.°.'],
        'res': 'Los DBA trazan la ruta año a año.',
        'narra': 'Lo que se espera al final de tercero no se dicta en tercero: se construye a lo largo de primero, segundo y '
                 'tercero. Y los DBA ayudan a trazar esa ruta año a año.'},
       {'q': 'Según los Estándares, ¿qué afirmación es correcta?',
        'o': ['Un estándar es el mínimo que debe alcanzar un estudiante.', 'Un estándar es lo mismo que un logro.',
              'Un estándar es un criterio claro y público de calidad, no un mínimo ni un logro.', 'Un estándar es un tema para dictar.'],
        'r': 2,
        'e': 'Los propios Estándares aclaran que no son criterios mínimos, ni objetivos, ni logros.'},
       {'t': 'Los DBA', 'icono': 'banco-c-esc-pupitre',
        'p': ['Aprendizajes estructurantes por grado y área.', 'Por sí solos no son una propuesta curricular.',
              'Se articulan con el PEI, el plan de área y el plan de aula.'],
        'narra': 'Los DBA explicitan los aprendizajes estructurantes de un grado y un área, pero por sí solos no son una propuesta '
                 'curricular: se articulan con el PEI, el plan de área y el plan de aula.'},
       {'q': 'Un colegio quiere usar los DBA como su único plan de estudios. ¿Qué le diría?',
        'o': ['Que es correcto, porque los DBA son el currículo nacional.',
              'Que los DBA solos no son una propuesta curricular y deben articularse con el PEI y el plan de área.',
              'Que solo sirven en secundaria.', 'Que deben reemplazar a los Estándares.'],
        'r': 1,
        'e': 'Los DBA señalan que por sí solos no constituyen una propuesta curricular.'},
       {'p': ['Estándar: criterio público de calidad.', 'Se construye a lo largo del grupo de grados.', 'DBA articulados con el PEI.'],
        'narra': 'Para recordar: el estándar es un criterio público de calidad que se construye a lo largo del grupo de grados, y '
                 'los DBA se articulan con el PEI. Ahora, haga el reto del tema.'}),

    _v('disc_quimica', 'Didáctica, laboratorio seguro y química ambiental', 'Laboratorio seguro y química cercana', 'docente-matematicas',
       'Ideas previas, normas de seguridad y química del ambiente',
       'Bienvenido. Enseñar química implica cuidar la seguridad y conectar con la vida diaria. Veamos lo esencial.',
       {'t': 'Ideas previas en química', 'icono': 'banco-c-emo-pensando',
        'p': ['«Al quemarse, la materia desaparece».', '«Disolver es lo mismo que fundir».',
              '«Lo químico es dañino y lo natural es bueno».'],
        'narra': 'Algunas ideas previas frecuentes: que al quemarse la materia desaparece, cuando se transforma en gases que no '
                 'vemos; que disolver es lo mismo que fundir; o que lo químico es dañino y lo natural es bueno, cuando todo está '
                 'hecho de sustancias químicas.'},
       {'t': 'Normas de laboratorio',
        'p': ['Bata, gafas y guantes según la práctica.', 'Leer etiquetas y pictogramas de peligro.',
              'Agregar siempre el ácido al agua, nunca al revés.'],
        'res': 'Oler abanicando y no echar todo al desagüe.',
        'narra': 'Normas básicas: usar bata, gafas y guantes según la práctica; leer las etiquetas y los pictogramas de peligro; '
                 'agregar siempre el ácido al agua y nunca al revés; oler abanicando; y no echar todos los residuos al desagüe.'},
       {'q': 'Para preparar una solución diluida de un ácido, ¿qué es lo correcto?',
        'o': ['Agregar el agua sobre el ácido.', 'Agregar el ácido lentamente sobre el agua.',
              'Calentar primero el ácido.', 'Mezclarlos en un recipiente cerrado.'],
        'r': 1,
        'e': 'Se agrega el ácido al agua para evitar salpicaduras por el calor que se libera.'},
       {'t': 'Química y ambiente', 'icono': 'banco-c-cie-planta',
        'p': ['Cambios químicos en la cocina, la industria y el ambiente.', 'Lluvia ácida, efecto invernadero, agua contaminada.',
              'Prácticas caseras: vinagre, bicarbonato, repollo morado.'],
        'narra': 'Los Estándares piden explicar cambios químicos en la cocina, la industria y el ambiente, con temas como la lluvia '
                 'ácida o la contaminación del agua. Y muchas prácticas se hacen con materiales caseros como vinagre, bicarbonato '
                 'o repollo morado, con menos riesgo y costo.'},
       {'q': 'Un estudiante dice que al quemar papel «la materia desaparece». ¿Qué actividad ayuda?',
        'o': ['Explicarle que está mal y seguir.',
              'Analizar con el grupo qué productos se forman (gases, cenizas) y si la masa total se conserva.',
              'Pedirle que memorice la ley de conservación.', 'Evitar el tema porque es peligroso.'],
        'r': 1,
        'e': 'Analizar los productos de la combustión muestra que la materia se transforma; conecta lo observado con la explicación.'},
       {'p': ['Partir de las ideas previas.', 'Ácido al agua; leer pictogramas.', 'Química de la vida diaria.'],
        'narra': 'Para recordar: partir de las ideas previas, cuidar la seguridad, ácido al agua, y conectar con la química de la '
                 'vida diaria. Ahora, haga el reto del tema.'}),

    _v('disc_religion', 'Didáctica y evaluación de la educación religiosa', 'Enseñar y evaluar la educación religiosa', 'rector',
       'Comprensión del hecho religioso, no la fe del estudiante',
       'Hola. La educación religiosa se evalúa, y cuenta para la promoción. Pero hay cosas que nunca se califican. Veamos.',
       {'t': 'Estrategias', 'icono': 'banco-c-len-libro',
        'p': ['Análisis de símbolos y ritos de distintas tradiciones.', 'Lectura de textos como fuentes culturales.',
              'Estudio de casos sobre libertad religiosa.'],
        'narra': 'Algunas estrategias: analizar símbolos y ritos de distintas tradiciones de la comunidad, leer textos sagrados y de '
                 'sabiduría como fuentes culturales, y estudiar casos sobre libertad religiosa en la escuela.'},
       {'t': 'Lo que dice la norma',
        'p': ['La evaluación del área hace parte de los informes periódicos.', 'Se tiene en cuenta para la promoción.'],
        'res': 'Para quien no toma el área: programa alternativo.',
        'narra': 'El Decreto 1075 dice que la evaluación en educación religiosa hace parte de los informes periódicos y se tiene en '
                 'cuenta para la promoción. Para quien no toma el área, se evalúa con el programa alternativo previsto en el PEI.'},
       {'q': '¿Qué NO debe evaluarse en educación religiosa?',
        'o': ['La comprensión del hecho religioso.', 'La capacidad de argumentar con respeto.',
              'La fe personal del estudiante o su asistencia a cultos.', 'El análisis de textos y símbolos.'],
        'r': 2,
        'e': 'Se evalúan comprensión, argumentación y análisis; nunca la fe personal ni la práctica de un culto.'},
       {'t': 'Se evalúa / no se evalúa', 'icono': 'banco-c-soc-balanza',
        'p': ['Sí: conceptos, argumentos, análisis y proyectos.', 'No: la fe, la práctica de un culto o la adhesión a una doctrina.'],
        'narra': 'En resumen: sí se evalúan los conceptos, los argumentos, el análisis y los proyectos; no se evalúan la fe, la '
                 'práctica de un culto ni la adhesión a una doctrina.'},
       {'q': 'Un estudiante no toma la clase de religión por decisión de su familia. ¿Cómo se evalúa?',
        'o': ['No se evalúa y pierde el área.', 'Con el programa alternativo previsto en el PEI.',
              'Con la nota del grupo.', 'Con un examen de la religión mayoritaria.'],
        'r': 1,
        'e': 'Para quien no toma el área, la evaluación se hace con base en el programa alternativo del PEI.'},
       {'p': ['Cuenta para la promoción.', 'Comprensión, no fe.', 'Programa alternativo para quien no la toma.'],
        'narra': 'Para recordar: la educación religiosa cuenta para la promoción, se evalúa la comprensión y no la fe, y hay '
                 'programa alternativo para quien no la toma. Ahora, haga el reto del tema.'}),

    _v('disc_sociales', 'Didáctica y evaluación en ciencias sociales', 'El enfoque problematizador en el aula', 'coordinadora',
       'Ni solo transmitir, ni solo hacer actividades',
       'Bienvenido. Los Lineamientos de sociales advierten dos errores opuestos en la enseñanza. Veamos la salida que proponen.',
       {'t': 'Dos errores', 'icono': 'banco-c-emo-pensando',
        'p': ['La transmisión unidireccional del docente al estudiante.',
              'Actividades diversas e inconexas, sin un horizonte conceptual.'],
        'narra': 'Los Lineamientos señalan dos errores opuestos: una metodología transmisiva, del docente al estudiante en una sola '
                 'dirección; y actividades diversas e inconexas, sin un horizonte conceptual claro.'},
       {'t': 'La salida',
        'p': ['El enfoque problematizador con ámbitos conceptuales.',
              'Convertir un problema común en una situación abierta a varias perspectivas.'],
        'res': 'Estudio de caso, análisis de fuentes, debate, cartografía social.',
        'narra': 'La salida es el enfoque problematizador: convertir un problema común en una situación abierta a varias '
                 'perspectivas. Encajan estrategias como el estudio de caso, el análisis de fuentes, el debate y la cartografía social.'},
       {'q': '¿Qué actividad es más coherente con el enfoque problematizador?',
        'o': ['Dictar la historia de la independencia en orden.',
              'Analizar un conflicto por el agua en el municipio desde varias disciplinas y perspectivas.',
              'Colorear un mapa sin una pregunta.', 'Hacer una sopa de letras de próceres.'],
        'r': 1,
        'e': 'Una situación real abierta a varias perspectivas, analizada desde varias disciplinas, es el corazón del enfoque.'},
       {'t': 'Evaluar procesos', 'icono': 'banco-c-mat-grafica',
        'p': ['Las preguntas problematizadoras promueven una evaluación integral.', 'Evaluar argumentos, uso de fuentes y propuestas.',
              'Los DBA no fijan un orden de trabajo.'],
        'narra': 'Las preguntas problematizadoras promueven una evaluación integral: se evalúan los argumentos, el uso de fuentes y '
                 'las propuestas, no solo datos. Y los DBA ayudan a planear, aunque su numeración no fija un orden de trabajo.'},
       {'q': 'Al analizar una fuente histórica, ¿qué preguntas conviene hacer?',
        'o': ['Solo la fecha.', '¿Quién la produjo, cuándo y con qué propósito?', '¿Cuántas palabras tiene?', 'Ninguna: se copia.'],
        'r': 1,
        'e': 'Interrogar el origen, el momento y la intención de una fuente es la base del análisis de fuentes.'},
       {'p': ['Ni solo transmitir ni solo actividades.', 'Enfoque problematizador.', 'Evaluar argumentos y fuentes.'],
        'narra': 'Para recordar: ni solo transmitir ni solo hacer actividades; enfoque problematizador; y evaluar argumentos y '
                 'fuentes. Ahora, haga el reto del tema.'}),

    _v('disc_tecnologia', 'Didáctica y evaluación de la tecnología', 'Enseñar tecnología haciendo', 'docente-matematicas',
       'Diseñar, construir, probar y mejorar',
       'Hola. La educación en tecnología se aprende haciendo: diseñando, construyendo y probando. Veamos qué propone la Guía 30.',
       {'t': 'Acciones propias del área', 'icono': 'banco-c-tec-engranajes',
        'p': ['Diseñar, explorar e identificar problemas.', 'Construir, modelar y probar.', 'Reparar y evaluar.'],
        'narra': 'La Guía 30 dice que la educación en tecnología implica acciones propias de su naturaleza: diseñar, explorar, '
                 'identificar problemas, construir, modelar, probar, reparar y evaluar.'},
       {'t': 'Pistas para empezar',
        'p': ['Proyectos transversales con otras áreas.', 'Salidas de campo, expertos y artefactos locales.',
              'Ferias de la ciencia y la tecnología.'],
        'res': 'Muchas respuestas posibles a una pregunta propician la innovación.',
        'narra': 'Algunas pistas: proyectos transversales con otras áreas, salidas de campo y visitas de expertos, experimentar con '
                 'artefactos de la realidad local, y ferias de la ciencia y la tecnología. El manejo creativo de la incertidumbre '
                 'propicia la innovación.'},
       {'q': 'Un radio deja de funcionar y los estudiantes revisan pieza por pieza hasta encontrar la falla. ¿Qué estrategia aplican?',
        'o': ['Diseño.', 'Detección de fallas por prueba y descarte.', 'Investigación histórica.', 'Ninguna.'],
        'r': 1,
        'e': 'La Guía 30 menciona la detección de fallas siguiendo un proceso de prueba y descarte.'},
       {'t': 'Evaluar por desempeños', 'icono': 'banco-c-len-cuaderno',
        'p': ['Los desempeños de la Guía 30 son ejemplos.', 'Se evalúa el proceso: bitácora, bocetos, pruebas y mejoras.',
              'No solo el prototipo final.'],
        'narra': 'La evaluación es por desempeños: los de la Guía 30 son ejemplos y cada colegio define los suyos. Se evalúa el '
                 'proceso, con la bitácora de diseño, los bocetos, las pruebas y las mejoras, no solo el prototipo final.'},
       {'q': '¿Qué evaluación es más coherente con la Guía 30?',
        'o': ['Calificar solo si el prototipo funciona el día de la entrega.',
              'Valorar con una rúbrica el proceso de diseño, las pruebas y la justificación de las decisiones.',
              'Calificar el costo de los materiales.', 'Calificar la presentación visual.'],
        'r': 1,
        'e': 'Se evalúa el proceso completo y los argumentos de las decisiones, no solo el resultado.'},
       {'p': ['Diseñar, construir, probar, mejorar.', 'Proyectos transversales.', 'Evaluar el proceso.'],
        'narra': 'Para recordar: diseñar, construir, probar y mejorar; proyectos transversales; y evaluar el proceso. Ahora, haga '
                 'el reto del tema.'}),

    {
        'seccion': 'orientacion', 'tema': 'El orientador en la convivencia escolar', 'titulo': 'El orientador y la Ley 1620',
        'guia': 'orientadora',
        'escenas': [
            ('portada', {'sub': 'Integrante del comité y tareas del artículo 32',
                         'narra': 'Bienvenido. La Ley 1620 de 2013 le dio al orientador un papel propio en la convivencia escolar. '
                                  'Veamos qué hace y qué no.'}),
            ('ideas', {'t': 'En el comité de convivencia', 'icono': 'banco-c-soc-balanza',
                       'p': ['El comité lo preside el rector.', 'El docente con función de orientación es integrante.',
                             'Aporta criterio técnico, documenta y acompaña; no decide solo.'],
                       'narra': 'El artículo 12 de la Ley 1620 dice quiénes conforman el comité escolar de convivencia. Lo preside el '
                                'rector, y el docente con función de orientación es integrante. El orientador aporta criterio '
                                'técnico, documenta y acompaña, pero no preside ni decide solo.'}),
            ('ejemplo', {'t': 'Tareas del artículo 32',
                         'p': ['Identificar factores de riesgo y documentar los casos en el sistema de información.',
                               'Acompañar, apoyar la remisión y participar en los planes de intervención.'],
                         'res': 'También el manual, los proyectos pedagógicos y la escuela de familias.',
                         'narra': 'El artículo 32 le asigna tareas como identificar factores de riesgo, documentar y registrar los '
                                  'casos, acompañar, servir de enlace para la remisión a otras entidades, participar en los planes '
                                  'de intervención, aportar al manual de convivencia y vincular a las familias.'}),
            ('pregunta', {'q': '¿Quién preside el comité escolar de convivencia según la Ley 1620?',
                          'o': ['El docente orientador.', 'El rector.', 'El personero estudiantil.', 'El coordinador.'],
                          'r': 1,
                          'e': 'El rector preside el comité. El orientador es integrante, con voz técnica.'}),
            ('situacion', {'lugar': 'comité de convivencia',
                           'ctx': 'Se reporta un caso de acoso escolar entre estudiantes de séptimo.',
                           'd': [('coordinadora-preocupa', '¿Usted decide la sanción, que conoce el caso?'),
                                 ('orientadora-explica', 'Yo documento, acompaño y propongo; el comité decide según el manual.')],
                           'narra': 'Veamos un caso en el comité.'}),
            ('pregunta', {'q': 'Ante un caso de acoso, ¿qué le corresponde al orientador?',
                          'o': ['Decidir la sanción del agresor.', 'Documentar el caso, acompañar a los involucrados y apoyar la remisión si hace falta.',
                                'Investigar como un juez.', 'Llamar directamente a la policía en todos los casos.'],
                          'r': 1,
                          'e': 'El artículo 32 le asigna documentar, acompañar y apoyar la remisión; las decisiones disciplinarias '
                               'siguen el manual y los órganos del colegio.'}),
            ('cierre', {'p': ['Integrante del comité, no lo preside.', 'Documenta, acompaña y remite.',
                              'Aporta al manual y a las familias.'],
                        'narra': 'Para recordar: el orientador integra el comité pero no lo preside; documenta, acompaña y apoya la '
                                 'remisión; y aporta al manual y al trabajo con las familias. Ahora, haga el reto del tema.'}),
        ],
    },
]
