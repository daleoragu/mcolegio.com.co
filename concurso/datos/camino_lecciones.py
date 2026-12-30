"""Mi camino al saber: la lección explicativa de cada habilidad (competencia), para la presentación y el cuadernillo.

Texto propio de mcolegio, escrito para estudiantes (de tú). Usa los nombres públicos de las competencias que evalúa el
Icfes, pero no reproduce ni adapta textos de sus guías. Cada lección tiene:
  idea     qué vas a aprender (una frase)
  que      qué evalúa la habilidad, en palabras sencillas
  senales  cómo reconocer una pregunta de esta habilidad
  pasos    estrategia paso a paso
  trampas  errores frecuentes
  consejo  una idea para llevarse
"""

LECCIONES = {
    # ------------------------------------------------------------------ Lectura (1.° a 9.°)
    ('lectura', 'Literal'): {
        'idea': 'Encontrar en el texto la información que está escrita, sin inventar nada.',
        'que': 'Comprobar que entiendes lo que el texto dice de forma directa: quién hace qué, cuándo, dónde, cómo, en qué orden pasan las cosas y qué significan algunas palabras.',
        'senales': ['Preguntas con quién, qué, dónde, cuándo o cuántos.', '«Según el texto…», «De acuerdo con la lectura…».', 'Preguntas sobre el orden de los hechos: qué pasó primero o después.'],
        'pasos': ['Lee la pregunta antes de volver al texto: así sabes qué buscar.', 'Ubica la parte del texto que habla de eso.', 'Lee esa parte otra vez, despacio.', 'Escoge la opción que dice lo mismo que el texto, aunque use otras palabras.'],
        'trampas': ['Escoger una opción que es cierta en la vida real pero que el texto no dice.', 'Confundir el orden de los hechos.', 'Quedarse con una palabra que aparece en el texto y en la opción, aunque la idea sea distinta.'],
        'consejo': 'En lo literal, la prueba está en el texto: si no la puedes señalar con el dedo, desconfía.',
    },
    ('lectura', 'Inferencial'): {
        'idea': 'Sacar conclusiones juntando pistas del texto.',
        'que': 'Entender lo que el texto da a entender sin decirlo: por qué un personaje actúa así, qué siente, qué pasará después, qué relación hay entre dos ideas o cuál es la idea principal.',
        'senales': ['«Se puede concluir que…», «Se infiere que…».', '«¿Por qué crees que…?», «¿Qué siente…?».', '«¿Cuál es la idea principal?», «¿De qué trata el texto?».'],
        'pasos': ['Busca las pistas: acciones, palabras, detalles y conectores (porque, pero, entonces).', 'Junta esas pistas y pregúntate qué se puede concluir de ellas.', 'Comprueba que tu conclusión no contradice ninguna parte del texto.', 'Descarta las opciones que van más allá de lo que las pistas permiten.'],
        'trampas': ['Escoger lo que tú opinas en lugar de lo que el texto sugiere.', 'Quedarse con un detalle cuando preguntan por la idea de todo el texto.', 'Concluir algo exagerado («siempre», «nunca», «todos») que el texto no sostiene.'],
        'consejo': 'Inferir es como ser detective: la conclusión es tuya, pero las pruebas son del texto.',
    },
    ('lectura', 'Crítica'): {
        'idea': 'Pensar sobre el texto: para qué se escribió, cómo está hecho y qué tan bien argumenta.',
        'que': 'Reconocer la intención del autor (informar, convencer, entretener, enseñar), el tipo de texto, para quién se escribió, y valorar si sus razones son buenas.',
        'senales': ['«El propósito del texto es…», «El autor escribió esto para…».', '«¿Qué tipo de texto es?», «¿A quién va dirigido?».', '«¿Qué opinión defiende el autor?», «¿Qué razón la apoya mejor?».'],
        'pasos': ['Mira la forma: ¿es un cuento, una noticia, un aviso, una receta, una carta, una opinión?', 'Pregúntate para qué existe ese texto y a quién le habla.', 'Si el texto opina, separa la opinión de las razones que da.', 'Evalúa: ¿las razones son ciertas, suficientes y relacionadas con la opinión?'],
        'trampas': ['Confundir el tema con el propósito.', 'Creer que una opinión dicha con seguridad es un hecho.', 'Escoger la opción con la que estás de acuerdo en lugar de la que mejor describe el texto.'],
        'consejo': 'Todo texto tiene un para qué. Encontrarlo te ayuda a responder casi todas las preguntas críticas.',
    },
    # ------------------------------------------------------------------ Lectura crítica (10.° y 11.°)
    ('lectura', 'Contenidos locales'): {
        'idea': 'Entender qué dice y qué significa una parte concreta del texto.',
        'que': 'Comprender el sentido de palabras, expresiones, oraciones o párrafos dentro de su contexto, y quién dice qué en el texto.',
        'senales': ['«En el párrafo 2, la expresión… significa…».', '«La palabra… puede reemplazarse por…».', '«¿Quién afirma que…?», «Según el texto, …».'],
        'pasos': ['Ve a la parte exacta que señala la pregunta.', 'Lee la oración anterior y la siguiente: el contexto da el sentido.', 'Reemplaza la expresión por cada opción y mira cuál conserva el sentido.', 'Verifica quién habla: el autor, un personaje o una persona citada.'],
        'trampas': ['Dar el significado de diccionario cuando el texto usa la palabra con otro sentido.', 'Atribuirle al autor lo que dice una persona citada.', 'Leer solo la oración señalada sin su contexto.'],
        'consejo': 'Una palabra cambia de sentido según el texto: el contexto manda.',
    },
    ('lectura', 'Sentido global'): {
        'idea': 'Ver el texto completo: cómo se organizan y conectan sus partes.',
        'que': 'Identificar la estructura del texto, la función de cada párrafo o enunciado, la idea central y cómo se relacionan varios textos entre sí.',
        'senales': ['«La función del párrafo 3 es…», «El segundo enunciado cumple la función de…».', '«¿Cuál es la idea central?», «¿Cómo está organizado el texto?».', '«¿Qué tienen en común los textos 1 y 2?».'],
        'pasos': ['Resume cada párrafo en una frase corta.', 'Mira los conectores: indican causa, contraste, ejemplo o conclusión.', 'Pregunta para qué está cada parte: plantea, explica, ejemplifica, objeta o concluye.', 'Busca la idea que une todos los párrafos.'],
        'trampas': ['Responder qué dice un párrafo cuando preguntan qué función cumple.', 'Escoger una idea demasiado específica como idea central.', 'Ignorar el contraste que introduce un «sin embargo».'],
        'consejo': 'Piensa en el texto como un edificio: cada párrafo es una pieza con una función.',
    },
    ('lectura', 'Reflexión y evaluación'): {
        'idea': 'Evaluar el texto: sus supuestos, sus argumentos y su validez.',
        'que': 'Reconocer la tesis, los argumentos y las estrategias del autor, detectar supuestos y falacias, y valorar qué fortalece o debilita una postura.',
        'senales': ['«¿Cuál es la tesis del autor?».', '«¿Qué enunciado debilita (o fortalece) el argumento?».', '«¿Qué supone el autor cuando afirma…?», «¿Qué falacia comete…?».'],
        'pasos': ['Identifica la tesis: la postura que defiende el autor.', 'Señala las razones que da para sostenerla.', 'Pregunta qué tendría que ser cierto para que el argumento funcione (el supuesto).', 'Para debilitar, busca lo que rompe la conexión razón-conclusión; para fortalecer, lo que la apoya con evidencia.'],
        'trampas': ['Tomar como tesis la opinión que el autor cita para criticarla.', 'Escoger una opción que habla del tema pero no afecta al argumento.', 'Confundir hechos con opiniones.'],
        'consejo': 'Evaluar no es estar de acuerdo o no: es revisar si las razones sostienen la conclusión.',
    },
    # ------------------------------------------------------------------ Matemáticas (1.° a 9.°)
    ('matematicas', 'Comunicación y representación'): {
        'idea': 'Leer y pasar información entre tablas, gráficas, dibujos, números y palabras.',
        'que': 'Entender qué representa cada dato de una tabla, una gráfica o una figura, y escoger la representación que muestra correctamente una situación.',
        'senales': ['Hay una tabla, una gráfica o un dibujo.', '«¿Qué gráfica representa…?», «Según la tabla…».', '«¿Qué expresión muestra…?».'],
        'pasos': ['Lee el título, los ejes, las unidades y los encabezados.', 'Pregúntate qué representa cada número.', 'Ubica el dato que pide la pregunta.', 'Compara cada opción con los datos: debe coincidir en todo, no solo en una parte.'],
        'trampas': ['Leer una barra o una fila equivocada.', 'No fijarse en la escala de la gráfica.', 'Escoger una gráfica que tiene los valores correctos pero en otro orden.'],
        'consejo': 'Antes de calcular, entiende qué dice cada número.',
    },
    ('matematicas', 'Razonamiento y argumentación'): {
        'idea': 'Decidir si una afirmación es verdadera y explicar por qué.',
        'que': 'Justificar procedimientos, encontrar patrones, reconocer cuándo una afirmación es siempre cierta y cuándo no, y dar la razón correcta.',
        'senales': ['«¿Cuál afirmación es verdadera?», «¿Quién tiene la razón?».', '«¿Por qué…?», «La razón es que…».', '«¿Qué número sigue en la secuencia?».'],
        'pasos': ['Lee cada afirmación con calma.', 'Pruébala con los datos o con un ejemplo.', 'Si encuentras un caso en el que falla, no es verdadera.', 'Escoge la razón que explica de verdad el resultado, no solo la que repite el dato.'],
        'trampas': ['Creer que algo es verdadero porque se cumple en un solo ejemplo.', 'Escoger una explicación que es cierta pero no responde la pregunta.', 'No comprobar el patrón con varios términos.'],
        'consejo': 'Un ejemplo no demuestra; un contraejemplo sí descarta.',
    },
    ('matematicas', 'Resolución de problemas'): {
        'idea': 'Resolver situaciones con números, medidas y datos, paso a paso.',
        'que': 'Escoger las operaciones y los procedimientos que resuelven un problema de la vida diaria y comprobar que la respuesta tenga sentido.',
        'senales': ['Una situación con datos y una pregunta: «¿cuánto…?», «¿cuántos…?».', 'Compras, repartos, medidas, tiempos o recorridos.', 'Problemas de más de un paso.'],
        'pasos': ['Subraya la pregunta y anota los datos con sus unidades.', 'Decide qué operación o qué plan los relaciona.', 'Resuelve con orden, paso a paso.', 'Revisa: ¿el resultado tiene sentido? ¿responde lo que preguntaron?'],
        'trampas': ['Responder un resultado intermedio.', 'Mezclar unidades (minutos y horas, centímetros y metros).', 'Usar todos los números del enunciado aunque alguno sobre.'],
        'consejo': 'Entender, planear, resolver y revisar: cuatro pasos que sirven para cualquier problema.',
    },
    # ------------------------------------------------------------------ Matemáticas (10.° y 11.°)
    ('matematicas', 'Interpretación y representación'): {
        'idea': 'Comprender y transformar información en tablas, gráficas, expresiones y diagramas.',
        'que': 'Extraer información de distintas representaciones, compararlas y pasar de una a otra sin cambiar lo que significan.',
        'senales': ['«¿Qué gráfica corresponde a la tabla?».', '«Según la información, es correcto afirmar que…».', '«¿Qué expresión representa…?».'],
        'pasos': ['Identifica variables, unidades y escala.', 'Localiza los valores que pide la pregunta.', 'Si hay que cambiar de representación, compara punto a punto.', 'Verifica cada afirmación contra los datos.'],
        'trampas': ['Confundir porcentaje con cantidad.', 'Leer la tendencia sin fijarse en que el eje no empieza en cero.', 'Aceptar una afirmación que es cierta solo para una parte de los datos.'],
        'consejo': 'Una buena lectura de la gráfica resuelve la mitad de la pregunta.',
    },
    ('matematicas', 'Formulación y ejecución'): {
        'idea': 'Plantear un modelo (ecuación, operación, procedimiento) y ejecutarlo bien.',
        'que': 'Proponer y llevar a cabo el procedimiento que resuelve un problema, escoger el modelo adecuado y calcular con precisión.',
        'senales': ['«¿Cuál es el procedimiento correcto para…?».', '«¿Qué ecuación permite calcular…?».', 'Problemas con varias etapas y datos en tabla o gráfica.'],
        'pasos': ['Define qué buscas y ponle nombre (una variable).', 'Escribe la relación entre los datos: proporción, ecuación, fórmula.', 'Resuelve con orden y conserva las unidades.', 'Reemplaza el resultado en el enunciado para comprobarlo.'],
        'trampas': ['Plantear una regla de tres directa cuando la relación es inversa.', 'Olvidar un paso del procedimiento.', 'Errores de signo o de unidades.'],
        'consejo': 'Plantear bien es la mitad del trabajo; comprobar es la otra mitad.',
    },
    ('matematicas', 'Argumentación'): {
        'idea': 'Validar o refutar afirmaciones y procedimientos con razones matemáticas.',
        'que': 'Decidir si un razonamiento es correcto, encontrar el error de un procedimiento y escoger la justificación válida.',
        'senales': ['«¿Es correcta la afirmación? ¿Por qué?».', '«¿En qué paso se equivocó…?».', '«¿Cuál argumento justifica…?».'],
        'pasos': ['Separa la afirmación de su justificación.', 'Prueba con casos, incluidos los extremos (0, negativos, valores grandes).', 'Revisa cada paso de un procedimiento hasta encontrar el error.', 'Escoge la razón que vale siempre, no solo en un caso.'],
        'trampas': ['Aceptar una justificación que es cierta pero no explica la conclusión.', 'Generalizar desde un solo ejemplo.', 'No revisar los pasos intermedios.'],
        'consejo': 'Argumentar en matemáticas es mostrar por qué algo vale siempre, o encontrar el caso en que falla.',
    },
    # ------------------------------------------------------------------ Ciencias naturales
    ('ciencias', 'Uso comprensivo del conocimiento'): {
        'idea': 'Usar los conceptos de ciencias para entender una situación.',
        'que': 'Reconocer y aplicar conceptos, teorías y modelos científicos (de los seres vivos, la materia y la energía) a situaciones concretas.',
        'senales': ['«¿Qué concepto explica…?», «¿Cuál es la función de…?».', '«¿Qué ocurre si…?».', 'Situaciones con organismos, mezclas, fuerzas o energía.'],
        'pasos': ['Identifica de qué tema de ciencias se trata.', 'Recuerda el concepto clave (por ejemplo, fotosíntesis, densidad, fuerza).', 'Aplícalo a los datos de la situación.', 'Descarta las opciones que usan el concepto al revés o en otro contexto.'],
        'trampas': ['Confundir conceptos parecidos (masa y peso, calor y temperatura).', 'Responder con una idea de sentido común que la ciencia contradice.', 'Usar un término correcto en una explicación equivocada.'],
        'consejo': 'Los conceptos son herramientas: escoge la que sirve para la situación.',
    },
    ('ciencias', 'Explicación de fenómenos'): {
        'idea': 'Explicar por qué ocurre algo, con causas y argumentos científicos.',
        'que': 'Construir y escoger explicaciones de fenómenos naturales y cotidianos, y reconocer cuál explicación es más consistente con la evidencia.',
        'senales': ['«¿Por qué ocurre…?», «¿Cuál es la mejor explicación?».', '«Esto se debe a que…».', 'Relaciones de causa y efecto en un fenómeno.'],
        'pasos': ['Describe con tus palabras qué está pasando.', 'Busca la causa: ¿qué proceso o qué propiedad lo produce?', 'Comprueba que la explicación sea coherente con todos los datos.', 'Escoge la opción que explica, no la que solo describe.'],
        'trampas': ['Escoger una descripción cuando piden una explicación.', 'Confundir la causa con la consecuencia.', 'Aceptar explicaciones que solo valen para una parte del fenómeno.'],
        'consejo': 'Explicar es responder «¿por qué?», no solo «¿qué pasa?».',
    },
    ('ciencias', 'Indagación'): {
        'idea': 'Pensar como científico: preguntas, experimentos, datos y conclusiones.',
        'que': 'Plantear preguntas que se pueden investigar, diseñar experimentos, identificar variables, interpretar datos y sacar conclusiones que salen de ellos.',
        'senales': ['«¿Qué pregunta quería responder el estudiante?».', '«¿Qué variable se mantiene constante?», «¿Qué se debe medir?».', '«A partir de los resultados se concluye que…».'],
        'pasos': ['Identifica qué se cambia (variable independiente) y qué se mide (dependiente).', 'Fíjate qué se mantiene igual para que la comparación sea justa.', 'Lee los datos: busca tendencias y relaciones.', 'Escoge la conclusión que los datos permiten, sin ir más allá.'],
        'trampas': ['Sacar conclusiones que el experimento no puede probar.', 'Confundir la variable que se cambia con la que se mide.', 'Generalizar con pocos datos.'],
        'consejo': 'La conclusión debe salir de los datos, no de lo que ya creías.',
    },
    # ------------------------------------------------------------------ Competencias ciudadanas (5.° a 9.°)
    ('ciudadanas', 'Conocimientos'): {
        'idea': 'Conocer los derechos, los deberes y cómo funciona la democracia.',
        'que': 'Saber qué dice la Constitución sobre los derechos y deberes, cómo se organiza el Estado y para qué sirven los mecanismos de participación y protección.',
        'senales': ['«Según la Constitución…», «¿Qué derecho se vulnera?».', '«¿Qué mecanismo puede usar…?».', 'Preguntas sobre el gobierno escolar o las ramas del poder.'],
        'pasos': ['Identifica qué derecho, deber o institución está en juego.', 'Recuerda para qué sirve ese mecanismo o esa institución.', 'Relaciónalo con la situación concreta.', 'Escoge la opción que corresponde a la norma, no a una opinión.'],
        'trampas': ['Confundir mecanismos (tutela, derecho de petición, voto).', 'Creer que un derecho no tiene límites.', 'Escoger lo que parece justo pero no corresponde a lo que dice la norma.'],
        'consejo': 'Cada mecanismo tiene un para qué: conocerlo te dice cuándo usarlo.',
    },
    ('ciudadanas', 'Multiperspectivismo'): {
        'idea': 'Entender los distintos puntos de vista en una situación.',
        'que': 'Reconocer qué piensa, siente y necesita cada persona o grupo en un conflicto, y comprender por qué tienen posiciones diferentes.',
        'senales': ['«¿Qué opinaría…?», «¿Por qué… piensa así?».', '«¿Qué perspectiva tiene cada parte?».', 'Situaciones con dos o más personas en desacuerdo.'],
        'pasos': ['Identifica a todos los involucrados.', 'Ponte en el lugar de cada uno: ¿qué le interesa?, ¿qué le preocupa?', 'Distingue lo que cada uno dice de lo que necesita.', 'Escoge la opción que describe la perspectiva pedida, aunque no sea la tuya.'],
        'trampas': ['Responder con tu propia opinión.', 'Atribuir a una persona la posición de otra.', 'Ver solo dos lados cuando hay más involucrados.'],
        'consejo': 'Entender una postura no es estar de acuerdo con ella.',
    },
    ('ciudadanas', 'Pensamiento sistémico'): {
        'idea': 'Ver cómo se relacionan las causas, los actores y las consecuencias de un problema.',
        'que': 'Comprender que los problemas sociales tienen varias causas y dimensiones (económica, ambiental, cultural, política) y que una decisión tiene efectos en varias partes.',
        'senales': ['«¿Qué consecuencia tendría…?», «¿Qué factor influye en…?».', '«¿Qué dimensiones tiene el problema?».', 'Problemas de la comunidad con varios actores.'],
        'pasos': ['Identifica el problema central.', 'Haz una lista de causas y de actores.', 'Piensa en efectos a corto y a largo plazo, y en quién los recibe.', 'Escoge la opción que tiene en cuenta más relaciones.'],
        'trampas': ['Pensar que un problema tiene una sola causa.', 'Ignorar efectos no deseados de una solución.', 'Olvidar a algún actor afectado.'],
        'consejo': 'Todo está conectado: mira el problema completo antes de proponer una solución.',
    },
    ('ciudadanas', 'Argumentación'): {
        'idea': 'Evaluar razones y proponer soluciones justas a un conflicto.',
        'que': 'Valorar si un argumento es sólido, distinguir razones de prejuicios y reconocer soluciones que respetan los derechos de todos.',
        'senales': ['«¿Cuál es el mejor argumento para…?».', '«¿Qué problema tiene el argumento de…?».', '«¿Qué solución es más adecuada?».'],
        'pasos': ['Identifica la conclusión que se defiende.', 'Revisa las razones: ¿son ciertas?, ¿se relacionan con la conclusión?', 'Detecta prejuicios o generalizaciones.', 'Prefiere las soluciones que respetan los derechos y buscan el diálogo.'],
        'trampas': ['Aceptar un argumento porque lo dice alguien con poder.', 'Confundir una generalización con una razón.', 'Escoger soluciones que castigan sin escuchar.'],
        'consejo': 'Un buen argumento convence con razones, no con fuerza ni con prejuicios.',
    },
    # ------------------------------------------------------------------ Sociales y ciudadanas (10.° y 11.°)
    ('sociales', 'Pensamiento social'): {
        'idea': 'Usar conceptos de historia, geografía, economía y ciudadanía para entender la sociedad.',
        'que': 'Comprender conceptos de las ciencias sociales, el funcionamiento del Estado y la Constitución, y ubicar hechos en el tiempo y el espacio.',
        'senales': ['«¿Qué institución…?», «Según la Constitución…».', '«¿En qué época…?», «¿Qué proceso histórico…?».', 'Preguntas sobre conceptos: Estado, democracia, mercado, territorio.'],
        'pasos': ['Identifica el concepto o la institución central.', 'Recuerda su definición y su función.', 'Ubica la situación en su contexto (época, lugar, actores).', 'Escoge la opción que usa el concepto con precisión.'],
        'trampas': ['Confundir funciones de las ramas del poder o de los organismos de control.', 'Usar un concepto de otra época.', 'Escoger opiniones cuando piden conocimiento.'],
        'consejo': 'Los conceptos sociales tienen definición precisa: úsalos con cuidado.',
    },
    ('sociales', 'Interpretación y análisis de perspectivas'): {
        'idea': 'Analizar fuentes y puntos de vista sobre un problema social.',
        'que': 'Reconocer los intereses y argumentos de distintos actores, evaluar fuentes y distinguir hechos de opiniones.',
        'senales': ['«¿Qué opinión expresa…?», «¿Qué interés tiene…?».', '«¿Qué fuente es más confiable?».', 'Dos o más fragmentos con posturas distintas.'],
        'pasos': ['Identifica quién habla y desde qué lugar.', 'Separa los hechos de las opiniones.', 'Pregunta qué intereses podrían influir en cada postura.', 'Compara las perspectivas y escoge la que responde la pregunta.'],
        'trampas': ['Tomar una opinión como un hecho.', 'Ignorar quién produjo una fuente y para qué.', 'Responder con la postura propia.'],
        'consejo': 'Toda fuente tiene un autor y un propósito: tenlos en cuenta.',
    },
    ('sociales', 'Pensamiento reflexivo y sistémico'): {
        'idea': 'Ver los problemas sociales como sistemas con causas, dimensiones y consecuencias.',
        'que': 'Comprender que los problemas sociales y ambientales tienen varias dimensiones, evaluar soluciones y anticipar sus efectos.',
        'senales': ['«¿Qué dimensión del problema…?», «¿Qué efecto tendría la medida…?».', '«¿Qué supuesto tiene la propuesta…?».', 'Políticas públicas, conflictos ambientales o económicos.'],
        'pasos': ['Describe el problema y sus actores.', 'Identifica dimensiones: económica, política, ambiental, cultural.', 'Evalúa la solución: ¿qué resuelve?, ¿qué efectos no deseados puede tener?', 'Escoge la opción que considera el sistema completo.'],
        'trampas': ['Reducir el problema a una sola dimensión.', 'Ignorar efectos no buscados de una medida.', 'Confundir causa con consecuencia.'],
        'consejo': 'Antes de opinar sobre una solución, pregunta a quién beneficia y a quién afecta.',
    },
    # ------------------------------------------------------------------ Inglés (Saber 11)
    ('ingles', 'Parte 1: vocabulario'): {
        'idea': 'Relacionar descripciones cortas con la palabra que describen.',
        'que': 'Reconocer el significado de palabras de uso frecuente a partir de una definición sencilla en inglés.',
        'senales': ['Una descripción corta y varias palabras para escoger.', 'Temas de la vida diaria: lugares, objetos, profesiones, comida.'],
        'pasos': ['Lee la descripción completa y subraya la palabra clave (who, where, what for).', 'Piensa en la palabra antes de mirar las opciones.', 'Descarta las palabras de otra categoría.', 'Escoge la que encaja en todos los detalles.'],
        'trampas': ['Escoger una palabra relacionada pero no exacta.', 'Ignorar un detalle de la descripción.'],
        'consejo': 'Aprende vocabulario por temas: casa, escuela, ciudad, salud, trabajo.',
    },
    ('ingles', 'Parte 2: avisos'): {
        'idea': 'Entender avisos y letreros cortos y saber dónde se encuentran o qué indican.',
        'que': 'Comprender mensajes breves de la vida diaria (letreros, notas, carteles) y su propósito.',
        'senales': ['Un aviso corto y la pregunta «Where can you see this sign?» o «What does it mean?».'],
        'pasos': ['Lee el aviso completo, incluidas las palabras pequeñas (no, only, after).', 'Pregúntate quién lo escribió y para quién.', 'Imagina el lugar donde tendría sentido.', 'Escoge la opción que dice lo mismo con otras palabras.'],
        'trampas': ['Fijarse solo en una palabra conocida.', 'Pasar por alto una negación o una condición.'],
        'consejo': 'Los avisos son cortos: cada palabra cuenta.',
    },
    ('ingles', 'Parte 3: conversaciones'): {
        'idea': 'Escoger la respuesta adecuada en una conversación corta.',
        'que': 'Reconocer expresiones de uso social (saludar, agradecer, pedir, disculparse, ofrecer) y responder de forma natural.',
        'senales': ['Una frase de alguien y tres o cuatro posibles respuestas.'],
        'pasos': ['Identifica la función de la frase: ¿pregunta, ofrece, pide, agradece?', 'Piensa qué respondería una persona en esa situación.', 'Revisa el tiempo verbal de la pregunta.', 'Descarta las respuestas que son gramaticalmente correctas pero no responden.'],
        'trampas': ['Escoger una respuesta que repite palabras de la pregunta pero no tiene sentido.', 'Confundir «How are you?» con «How old are you?» y otras preguntas parecidas.'],
        'consejo': 'Aprende las respuestas típicas: «You\'re welcome», «Never mind», «Sure, here you are».',
    },
    ('ingles', 'Parte 4: gramática en texto'): {
        'idea': 'Completar un texto con la palabra gramaticalmente correcta.',
        'que': 'Usar bien artículos, preposiciones, pronombres, tiempos verbales y conectores dentro de un texto corto.',
        'senales': ['Un texto con espacios y opciones para cada espacio.'],
        'pasos': ['Lee la oración completa, no solo la palabra que falta.', 'Pregunta qué tipo de palabra falta: verbo, preposición, pronombre.', 'Revisa el tiempo del texto y el sujeto (he/she: -s en presente).', 'Lee la oración con tu opción para comprobar.'],
        'trampas': ['Olvidar la -s de la tercera persona.', 'Mezclar pasado y presente en el mismo texto.', 'Escoger la preposición por traducción literal del español.'],
        'consejo': 'La gramática se ve en la oración completa: lee antes y después del espacio.',
    },
    ('ingles', 'Parte 5: lectura literal'): {
        'idea': 'Encontrar información explícita en un texto en inglés.',
        'que': 'Comprender lo que el texto dice directamente: datos, hechos, opiniones expresadas por el autor.',
        'senales': ['Un texto de un párrafo o más y preguntas de qué, quién, cuándo, dónde.'],
        'pasos': ['Lee primero las preguntas.', 'Busca en el texto las palabras clave o sus sinónimos.', 'Lee con cuidado la oración donde está la respuesta.', 'Escoge la opción que dice lo mismo, aunque con otras palabras.'],
        'trampas': ['Escoger la opción que copia palabras del texto pero cambia el sentido.', 'No reconocer sinónimos (big / large, start / begin).'],
        'consejo': 'Las respuestas suelen estar parafraseadas: busca el mismo sentido, no las mismas palabras.',
    },
    ('ingles', 'Parte 6: lectura inferencial'): {
        'idea': 'Comprender la intención, la opinión y lo implícito de un texto en inglés.',
        'que': 'Inferir el propósito del autor, sus opiniones, el significado de expresiones por contexto y la idea general del texto.',
        'senales': ['«What is the writer trying to do?», «What does the writer think about…?».', '«The word … in line … means…».'],
        'pasos': ['Lee el texto completo para entender la idea general.', 'Busca palabras que muestran actitud (fortunately, unfortunately, I believe).', 'Deduce el significado de palabras nuevas por el contexto.', 'Escoge la opción que el texto sostiene en conjunto.'],
        'trampas': ['Quedarse con un detalle cuando preguntan por el propósito.', 'Dar la opinión propia en lugar de la del autor.'],
        'consejo': 'Pregúntate siempre: ¿para qué escribió esto el autor?',
    },
    ('ingles', 'Parte 7: vocabulario y gramática'): {
        'idea': 'Completar un texto escogiendo la palabra con el significado y la forma correctos.',
        'que': 'Usar vocabulario y estructuras gramaticales en contexto: colocaciones, verbos con preposición, comparativos, conectores.',
        'senales': ['Un texto más largo con espacios y opciones de palabras parecidas.'],
        'pasos': ['Lee el párrafo para entender el tema.', 'Mira las palabras alrededor del espacio: ¿qué combina con ellas?', 'Descarta las opciones con forma incorrecta (verbo en el tiempo equivocado).', 'Lee la oración completa con tu opción.'],
        'trampas': ['Escoger una palabra con buen significado pero mala combinación (make / do homework).', 'No revisar si el conector expresa contraste, causa o adición.'],
        'consejo': 'Aprende combinaciones frecuentes: do homework, make a mistake, take a photo.',
    },
}


def leccion(area, competencia):
    return LECCIONES.get((area, competencia))
