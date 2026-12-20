"""Videos de pizarra: saberes de matemáticas. Situaciones y preguntas propias."""

VIDEOS = [
    {
        'seccion': 'disciplinar', 'tema': 'Funciones', 'titulo': 'Funciones: lineal, cuadrática y exponencial',
        'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'Leer la pendiente, encontrar el máximo y distinguir sumar de multiplicar',
                         'narra': 'Hola. Las funciones son uno de los temas que más se evalúan en los saberes de matemáticas. '
                                  'Vamos a repasar la lineal, la cuadrática y la exponencial con ejemplos del aula.'}),
            ('ideas', {'t': 'Función lineal: f(x) = mx + b', 'icono': 'banco-c-mat-grafica',
                       'p': ['m es la pendiente: cuánto cambia y por cada unidad de x.',
                             'b es el corte con el eje y.',
                             'm = (y₂ − y₁) ÷ (x₂ − x₁): cambio en y sobre cambio en x.'],
                       'narra': 'En la función lineal, eme es la pendiente: cuánto cambia y por cada unidad que avanza x. Be '
                                'es el punto donde la recta corta el eje y. Y la pendiente se calcula como el cambio en y '
                                'dividido entre el cambio en x, no al revés.'}),
            ('pregunta', {'q': 'En f(x) = 3x − 2, ¿cuáles son la pendiente y el corte con el eje y?',
                          'o': ['Pendiente 3 y corte −2.', 'Pendiente −2 y corte 3.', 'Pendiente 3 y corte 2.',
                                'Pendiente 2/3 y corte −2.'],
                          'r': 0,
                          'e': 'En la forma mx + b, el número que multiplica a x es la pendiente (3) y el término '
                               'independiente es el corte (−2), con su signo.'}),
            ('situacion', {'lugar': 'clase de grado noveno',
                           'ctx': 'Un cultivo de bacterias empieza con 100 y se duplica cada hora.',
                           'd': [('estudiante-mujer-piensa', 'Si cada hora se duplica, a las 3 horas hay 100 + 100 + 100: son 300.'),
                                 ('docente-matematicas-explica', 'Duplicar es multiplicar, no sumar. Hagamos una tabla hora por hora.')],
                           'narra': 'Veamos una confusión muy frecuente en el aula.'}),
            ('ejemplo', {'t': 'Lineal suma, exponencial multiplica',
                         'p': ['Hora 0: 100', 'Hora 1: 100 × 2 = 200', 'Hora 2: 200 × 2 = 400', 'Hora 3: 400 × 2 = 800'],
                         'res': 'f(t) = 100 · 2ᵗ   →   f(3) = 800',
                         'narra': 'En la tabla se ve: cada hora el valor se multiplica por dos. Cien, doscientos, cuatrocientos, '
                                  'ochocientos. La función es cien por dos a la te. El crecimiento lineal suma siempre lo mismo; '
                                  'el exponencial multiplica siempre por lo mismo.'}),
            ('pregunta', {'q': 'Siguiendo el mismo patrón, ¿cuántas bacterias habrá a las 5 horas?',
                          'o': ['1 000', '1 600', '3 200', '500'],
                          'r': 2,
                          'e': '100 · 2⁵ = 100 · 32 = 3 200. Sumar 100 por hora (500) o seguir doblando solo hasta la hora '
                               '4 (1 600) son errores comunes.'}),
            ('ideas', {'t': 'Cuadrática: el vértice da el máximo', 'icono': 'banco-c-mat-regla',
                       'p': ['f(x) = ax² + bx + c: su gráfica es una parábola.',
                             'Vértice en x = −b ÷ (2a).',
                             'Si a < 0, el vértice es un máximo: sirve para optimizar.'],
                       'narra': 'La función cuadrática tiene por gráfica una parábola. Su vértice está en x igual a menos be '
                                'sobre dos a. Si a es negativa, la parábola abre hacia abajo y el vértice es un máximo: por '
                                'eso se usa en problemas de optimización, como encontrar el área más grande.'}),
            ('pregunta', {'q': 'Con 60 m de malla se cerca una huerta rectangular. ¿Qué medidas dan el área máxima?',
                          'o': ['20 m × 10 m', '15 m × 15 m', '25 m × 5 m', '30 m × 30 m'],
                          'r': 1,
                          'e': 'Si un lado es x, el otro es 30 − x y el área es A(x) = −x² + 30x. El vértice está en x = 15: '
                               'un cuadrado de 15 m × 15 m (225 m²). 30 × 30 necesitaría 120 m de malla.'}),
            ('cierre', {'p': ['Lineal: pendiente = cambio en y ÷ cambio en x.',
                              'Exponencial: multiplica siempre por lo mismo.',
                              'Cuadrática: el vértice, en x = −b ÷ 2a, da el máximo o el mínimo.'],
                        'narra': 'Para recordar: en la lineal, la pendiente es el cambio en y sobre el cambio en x; la '
                                 'exponencial multiplica siempre por lo mismo; y en la cuadrática, el vértice da el máximo o '
                                 'el mínimo. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'disciplinar', 'tema': 'Probabilidad', 'titulo': 'Probabilidad sin trampas', 'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'Laplace, conteo y la falacia del jugador',
                         'narra': 'Hola. En probabilidad, la intuición a veces engaña. Veamos tres herramientas y un error muy '
                                  'común que también aparece en el aula.'}),
            ('ideas', {'t': 'Regla de Laplace', 'icono': 'banco-c-mat-cubo',
                       'p': ['P(A) = casos favorables ÷ casos posibles.',
                             'Siempre entre 0 y 1.',
                             'P(no A) = 1 − P(A).'],
                       'narra': 'Si todos los resultados son igual de probables, la probabilidad de un evento es casos '
                                'favorables entre casos posibles. Siempre está entre cero y uno, y la probabilidad de que no '
                                'ocurra es uno menos la probabilidad de que ocurra.'}),
            ('situacion', {'lugar': 'aula de grado noveno',
                           'ctx': 'En clase, una moneda cayó cara cinco veces seguidas.',
                           'd': [('estudiante-hombre-explica', '¡Ahora tiene que salir sello! Ya le toca.'),
                                 ('docente-matematicas-piensa', 'La moneda no tiene memoria. ¿Qué probabilidad tiene el sexto lanzamiento?')],
                           'narra': 'Una escena muy común en clase.'}),
            ('pregunta', {'q': 'Tras cinco caras seguidas con una moneda equilibrada, ¿cuál es la probabilidad de que el sexto '
                               'lanzamiento sea sello?',
                          'o': ['Mayor que 1/2, porque ya le toca.', '1/2', '1/32', '5/6'],
                          'r': 1,
                          'e': 'Los lanzamientos son independientes: la probabilidad sigue siendo 1/2. Creer que «ya le toca» '
                               'es la falacia del jugador. 1/32 es la probabilidad de cinco caras seguidas.'}),
            ('ejemplo', {'t': 'Contar: ¿importa el orden?',
                         'p': ['Presidente, secretario y tesorero entre 8 docentes: 8 × 7 × 6 = 336',
                               'Comité de 3 entre 8 docentes: 336 ÷ (3 × 2 × 1) = 56',
                               'Cada comité aparece 6 veces en la lista ordenada.'],
                         'res': 'Importa el orden: permutación. No importa: combinación',
                         'narra': 'Si elegimos presidente, secretario y tesorero entre ocho docentes, el orden importa: ocho por '
                                  'siete por seis, trescientas treinta y seis formas. Si solo elegimos un comité de tres, el orden '
                                  'no importa: cada comité aparece seis veces en esa lista, así que hay cincuenta y seis.'}),
            ('pregunta', {'q': 'En una urna hay 3 balotas rojas, 5 azules y 2 verdes. Se saca una al azar. ¿Cuál es la '
                               'probabilidad de que NO sea azul?',
                          'o': ['1/2', '3/10', '2/5', '7/10'],
                          'r': 0,
                          'e': 'Hay 10 balotas y 5 no son azules (3 rojas y 2 verdes): 5/10 = 1/2. También sale de 1 − P(azul) '
                               '= 1 − 5/10.'}),
            ('ideas', {'t': 'Unión: no cuente dos veces', 'icono': 'banco-c-mat-grafica',
                       'p': ['P(A o B) = P(A) + P(B) − P(A y B).',
                             'Si son excluyentes, P(A y B) = 0.',
                             'Si son independientes, P(A y B) = P(A) × P(B).'],
                       'narra': 'Para la probabilidad de A o B, se suman las dos y se resta la intersección, para no contar dos '
                                'veces. Si los eventos son excluyentes, la intersección es cero. Y si son independientes, la '
                                'probabilidad de los dos es el producto.'}),
            ('pregunta', {'q': 'En un curso de 40 estudiantes, 18 juegan fútbol, 12 juegan baloncesto y 6 juegan ambos. Si se '
                               'elige uno al azar, ¿cuál es la probabilidad de que juegue al menos uno de los dos?',
                          'o': ['3/4', '1/2', '9/20', '3/5'],
                          'r': 3,
                          'e': 'Se resta la intersección: (18 + 12 − 6) ÷ 40 = 24/40 = 3/5. 3/4 sale de sumar sin restar a '
                               'quienes juegan ambos.'}),
            ('cierre', {'p': ['Laplace: favorables ÷ posibles.',
                              'Orden importa: permutación; no importa: combinación.',
                              'Unión: sume y reste la intersección.'],
                        'narra': 'Para recordar: Laplace es favorables entre posibles; si el orden importa, permutación, y si no, '
                                 'combinación; y en la unión se resta la intersección. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'disciplinar', 'tema': 'Geometría', 'titulo': 'Pitágoras, semejanza y áreas', 'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'Lo que pasa con el área cuando el lado cambia',
                         'narra': 'Hola. En geometría, tres herramientas resuelven buena parte de los problemas. Y hay un error '
                                  'que casi todos cometemos alguna vez con las áreas. Veámoslo.'}),
            ('ideas', {'t': 'Tres herramientas', 'icono': 'banco-c-mat-escuadra',
                       'p': ['Los ángulos internos de un triángulo suman 180°.',
                             'Pitágoras: a² + b² = c² (c es la hipotenusa).',
                             'Semejanza con razón k: áreas × k², volúmenes × k³.'],
                       'narra': 'Los ángulos internos de un triángulo suman ciento ochenta grados. En un triángulo rectángulo, '
                                'el teorema de Pitágoras dice que a al cuadrado más b al cuadrado es igual a c al cuadrado, donde '
                                'c es la hipotenusa. Y si dos figuras son semejantes con razón k, las áreas se multiplican por k '
                                'al cuadrado y los volúmenes por k al cubo.'}),
            ('situacion', {'lugar': 'cancha del colegio',
                           'ctx': 'Para el día deportivo hay que marcar la diagonal de una cancha de 30 m por 40 m.',
                           'd': [('estudiante-mujer-piensa', '¿La diagonal mide 70 metros, sumando los dos lados?'),
                                 ('docente-matematicas-explica', 'Es la hipotenusa de un triángulo rectángulo. Usemos Pitágoras.')],
                           'narra': 'Veamos este problema en la cancha del colegio.'}),
            ('ejemplo', {'t': 'La diagonal de la cancha',
                         'p': ['30² + 40² = 900 + 1 600 = 2 500',
                               '√2 500 = 50',
                               'Es el trío 3-4-5 multiplicado por 10.'],
                         'res': 'La diagonal mide 50 m, no 70 m',
                         'narra': 'Treinta al cuadrado más cuarenta al cuadrado da dos mil quinientos, y su raíz es cincuenta. La '
                                  'diagonal mide cincuenta metros. Es el trío tres, cuatro, cinco multiplicado por diez.'}),
            ('pregunta', {'q': 'Una escalera de 13 m se apoya en una pared y su base queda a 5 m de la pared. ¿A qué altura '
                               'toca la pared?',
                          'o': ['8 m', '18 m', '12 m', '√194 m'],
                          'r': 2,
                          'e': '13² − 5² = 169 − 25 = 144, y √144 = 12. Es el trío 5-12-13. √194 sale de tratar la escalera '
                               'como un cateto.'}),
            ('ideas', {'t': 'Si el lado se duplica…', 'icono': 'banco-c-mat-cubo',
                       'p': ['El perímetro se duplica (× 2).',
                             'El área se cuadruplica (× 4).',
                             'El volumen se multiplica por 8 (× 2³).'],
                       'narra': 'Si todas las longitudes se duplican, el perímetro se duplica, pero el área se multiplica por '
                                'cuatro y el volumen por ocho. Es el error más común: pensar que el área también se duplica.'}),
            ('pregunta', {'q': 'Un plano del colegio se amplía al triple de su tamaño. ¿Qué pasa con el área del patio en el plano?',
                          'o': ['Se triplica.', 'Se multiplica por 6.', 'Se multiplica por 27.', 'Se multiplica por 9.'],
                          'r': 3,
                          'e': 'Si las longitudes se multiplican por 3, las áreas se multiplican por 3² = 9. Por 27 cambiaría '
                               'un volumen.'}),
            ('pregunta', {'q': 'Un tanque cilíndrico mide 2 m de diámetro y 1 m de altura. ¿Cuántos litros caben, '
                               'aproximadamente? (π ≈ 3,14)',
                          'o': ['12 560 L', '3 140 L', '6 280 L', '314 L'],
                          'r': 1,
                          'e': 'El radio es 1 m: V = π × 1² × 1 ≈ 3,14 m³, y 1 m³ = 1 000 L, así que caben unos 3 140 L. '
                               '12 560 L sale de usar el diámetro en vez del radio.'}),
            ('cierre', {'p': ['Pitágoras: solo en triángulos rectángulos.',
                              'Longitudes × k: áreas × k², volúmenes × k³.',
                              'Use el radio, no el diámetro, y cuide las unidades.'],
                        'narra': 'Para recordar: Pitágoras solo vale en triángulos rectángulos; si las longitudes se multiplican '
                                 'por k, las áreas se multiplican por k al cuadrado y los volúmenes por k al cubo; y use el radio, '
                                 'no el diámetro. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'disciplinar', 'tema': 'Estadística', 'titulo': 'Media, mediana y dispersión', 'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'Cuándo usar cada medida y qué dice la dispersión',
                         'narra': 'Hola. Elegir la medida equivocada puede contar una historia falsa sobre los datos. Veamos '
                                  'cuándo conviene cada una.'}),
            ('ideas', {'t': 'Tendencia central', 'icono': 'banco-c-mat-grafica',
                       'p': ['Media: suma ÷ cantidad. La mueven los extremos.',
                             'Mediana: el dato del medio, con los datos ordenados.',
                             'Moda: el dato que más se repite.'],
                       'narra': 'La media es la suma entre la cantidad de datos, y la mueven mucho los valores extremos. La '
                                'mediana es el dato del medio cuando los datos están ordenados. Y la moda es el dato que más se '
                                'repite.'}),
            ('situacion', {'lugar': 'consejo académico',
                           'ctx': 'El colegio quiere describir el tiempo típico de viaje de los estudiantes.',
                           'd': [('rector-piensa', 'Saquemos el promedio y ya.'),
                                 ('docente-matematicas-explica', 'Ojo: un solo dato muy alto sube el promedio. Miremos la mediana.')],
                           'narra': 'Veamos esta conversación en el consejo académico.'}),
            ('ejemplo', {'t': 'Cuando un extremo engaña',
                         'p': ['Minutos de viaje: 10, 10, 15, 15, 15, 20, 90',
                               'Media: 175 ÷ 7 = 25 minutos',
                               'Mediana: 15 minutos. Moda: 15 minutos.'],
                         'res': 'Con datos extremos, la mediana describe mejor lo típico',
                         'narra': 'Con estos tiempos, la media da veinticinco minutos, porque un estudiante tarda noventa. Pero '
                                  'la mediana y la moda son quince: eso es lo típico. Con datos extremos, la mediana describe mejor.'}),
            ('pregunta', {'q': 'Notas de un grupo: 2,0; 4,5; 3,0; 4,0; 3,5; 5,0. ¿Cuál es la mediana?',
                          'o': ['3,5', '3,75', '3,67', '4,0'],
                          'r': 1,
                          'e': 'Ordenadas: 2,0 · 3,0 · 3,5 · 4,0 · 4,5 · 5,0. Con seis datos, la mediana es el promedio de los '
                               'dos centrales: (3,5 + 4,0) ÷ 2 = 3,75. 3,5 sale de no ordenar los datos.'}),
            ('ideas', {'t': 'Dispersión', 'icono': 'banco-c-mat-regla',
                       'p': ['Rango: máximo − mínimo.',
                             'Desviación estándar: qué tan lejos están los datos de la media.',
                             'Si todos los datos son iguales, la desviación es 0.'],
                       'narra': 'La dispersión dice qué tan separados están los datos. El rango es el máximo menos el mínimo. La '
                                'desviación estándar mide qué tan lejos están, en promedio, de la media, y está en las mismas '
                                'unidades. Si todos los datos son iguales, vale cero.'}),
            ('pregunta', {'q': 'Dos grupos tienen promedio 3,5 en matemáticas. En el grupo A la desviación estándar es 0,2 y en '
                               'el B es 1,1. ¿Qué se puede concluir?',
                          'o': ['El grupo B tiene mejores notas.', 'Los dos grupos son iguales.',
                                'Las notas del grupo A están más concentradas cerca de 3,5.', 'El grupo A tiene más estudiantes.'],
                          'r': 2,
                          'e': 'Con la misma media, una desviación menor significa datos más concentrados. En el grupo B hay '
                               'notas más altas y más bajas.'}),
            ('pregunta', {'q': '¿Qué gráfica es la más adecuada para mostrar cómo cambió la asistencia mes a mes durante el año?',
                          'o': ['Circular.', 'Barras de categorías sin orden.', 'Diagrama de caja.', 'Línea.'],
                          'r': 3,
                          'e': 'La gráfica de línea muestra cambios en el tiempo. La circular muestra partes de un todo.'}),
            ('cierre', {'p': ['Con datos extremos, prefiera la mediana.',
                              'Ordene los datos antes de buscar la mediana.',
                              'Misma media no es misma dispersión.'],
                        'narra': 'Para recordar: con datos extremos, prefiera la mediana; ordene antes de buscarla; y la misma '
                                 'media no significa la misma dispersión. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'disciplinar', 'tema': 'Didáctica de las matemáticas', 'titulo': 'Didáctica de las matemáticas',
        'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'Pensamientos, procesos y el error como información',
                         'narra': 'Hola. En el concurso, la didáctica aparece en situaciones: un estudiante se equivoca, un grupo '
                                  'no entiende, hay que diseñar una actividad. Veamos las ideas que ayudan a responder.'}),
            ('ideas', {'t': 'Cinco pensamientos (Estándares 2006)', 'ancho': True,
                       'p': ['Numérico y sistemas numéricos.',
                             'Espacial y sistemas geométricos.',
                             'Métrico y sistemas de medidas.',
                             'Aleatorio y sistemas de datos.',
                             'Variacional y sistemas algebraicos y analíticos.'],
                       'narra': 'Los Estándares Básicos de Competencias en Matemáticas organizan el área en cinco pensamientos: '
                                'numérico, espacial, métrico, aleatorio y variacional, cada uno con sus sistemas. Los Derechos '
                                'Básicos de Aprendizaje detallan los aprendizajes por grado.'}),
            ('situacion', {'lugar': 'aula de grado quinto',
                           'ctx': 'Un estudiante afirma que 0,25 es mayor que 0,3.',
                           'd': [('estudiante-hombre-explica', '¡Claro! 25 es mayor que 3.'),
                                 ('docente-matematicas-piensa', 'Interesante. Representemos los dos números en una cuadrícula de 100.')],
                           'narra': 'Un error muy frecuente en quinto grado.'}),
            ('ejemplo', {'t': 'El error es información',
                         'p': ['0,25 → 25 cuadritos de 100.',
                               '0,3 → 30 cuadritos de 100.',
                               'Al compararlos, el estudiante ve la contradicción.'],
                         'res': 'Indagar el razonamiento antes que repetir la regla',
                         'narra': 'El error muestra cómo está pensando el estudiante: compara las cifras como números enteros. En '
                                  'una cuadrícula de cien, cero coma veinticinco son veinticinco cuadritos y cero coma tres son '
                                  'treinta. Al verlo, él mismo descubre la contradicción.'}),
            ('pregunta', {'q': 'Un estudiante dice que 0,25 > 0,3 «porque 25 es mayor que 3». ¿Cuál es la intervención más '
                               'adecuada?',
                          'o': ['Dictarle la regla de igualar cifras decimales y ponerle diez ejercicios.',
                                'Decirle que está mal y pasar al siguiente tema.',
                                'Representar ambos números en una cuadrícula o en la recta numérica y compararlos.',
                                'Pedirle que memorice una tabla de decimales.'],
                          'r': 2, 'situacional': True,
                          'e': 'El problema es conceptual: la representación le muestra la contradicción y construye el '
                               'significado. Más ejercicios iguales no cambian su forma de pensar.'}),
            ('ideas', {'t': 'Cinco procesos generales', 'ancho': True,
                       'p': ['Formular y resolver problemas.',
                             'Modelar.',
                             'Comunicar.',
                             'Razonar.',
                             'Formular, comparar y ejercitar procedimientos.'],
                       'narra': 'Los Estándares también proponen cinco procesos generales: formular y resolver problemas; '
                                'modelar; comunicar; razonar; y formular, comparar y ejercitar procedimientos.'}),
            ('pregunta', {'q': 'Según los Estándares Básicos de Competencias en Matemáticas, ¿cuál de estos NO es uno de los cinco '
                               'pensamientos?',
                          'o': ['Pensamiento financiero.', 'Pensamiento variacional.', 'Pensamiento métrico.',
                                'Pensamiento aleatorio.'],
                          'r': 0,
                          'e': 'Los cinco pensamientos son numérico, espacial, métrico, aleatorio y variacional.'}),
            ('pregunta', {'q': 'Para introducir las fracciones en tercero, ¿qué secuencia es más adecuada?',
                          'o': ['Símbolos primero, luego dibujos y al final material concreto.',
                                'De lo concreto, repartiendo objetos, a lo gráfico y luego a lo simbólico.',
                                'Solo ejercicios escritos para automatizar.',
                                'Empezar por la definición formal de número racional.'],
                          'r': 1,
                          'e': 'Se va de lo concreto a lo abstracto: material manipulable y representaciones gráficas antes de '
                               'los símbolos.'}),
            ('cierre', {'p': ['Cinco pensamientos y cinco procesos.',
                              'De lo concreto a lo abstracto, con varias representaciones.',
                              'El error muestra cómo piensa el estudiante.'],
                        'narra': 'Para recordar: cinco pensamientos y cinco procesos; de lo concreto a lo abstracto, con varias '
                                 'representaciones; y el error como información. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'disciplinar', 'tema': 'Álgebra', 'titulo': 'Álgebra: ecuaciones y sistemas', 'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'Productos notables, ecuaciones cuadráticas y sistemas 2 × 2',
                         'narra': 'Hola. En álgebra, la prueba no pide fórmulas de memoria sino usarlas bien y detectar los '
                                  'errores típicos. Empecemos.'}),
            ('ideas', {'t': 'Productos notables', 'icono': 'banco-c-mat-cubo', 'tam': 54,
                       'p': ['(a + b)² = a² + 2ab + b²',
                             '(a − b)² = a² − 2ab + b²',
                             '(a + b)(a − b) = a² − b²'],
                       'narra': 'El cuadrado de una suma es el primero al cuadrado, más el doble del primero por el segundo, '
                                'más el segundo al cuadrado. Igual con la resta, cambiando el signo del doble producto. Y la '
                                'suma por la diferencia da una diferencia de cuadrados.'}),
            ('pregunta', {'q': '¿Cuál es el desarrollo de (x + 5)²?',
                          'o': ['x² + 25', 'x² + 10x + 25', 'x² + 5x + 25', '2x + 10'],
                          'r': 1,
                          'e': '(x + 5)² = x² + 2 × 5 × x + 25 = x² + 10x + 25. Escribir x² + 25 es el error más común: '
                               'falta el doble producto.'}),
            ('situacion', {'lugar': 'salón de clase',
                           'ctx': 'Un estudiante de noveno resuelve x² = 16.',
                           'd': [('estudiante-hombre-explica', 'Saco raíz y queda x = 4. ¡Listo!'),
                                 ('docente-matematicas-piensa', '¿Y qué pasa si reemplazas x por −4?')],
                           'narra': 'Veamos un error muy frecuente en noveno.'}),
            ('ejemplo', {'t': 'Ecuación cuadrática por factorización', 'tam': 48,
                         'p': ['x² − 5x + 6 = 0',
                               'Dos números que sumen 5 y multipliquen 6: 2 y 3.',
                               '(x − 2)(x − 3) = 0  →  x = 2  o  x = 3'],
                         'res': 'Verifique: 4 − 10 + 6 = 0',
                         'narra': 'Para x al cuadrado menos 5x más 6 igual a cero, buscamos dos números que sumen 5 y '
                                  'multipliquen 6: 2 y 3. Así, x menos 2 por x menos 3 es cero, y x vale 2 o 3. Siempre '
                                  'verifique reemplazando.'}),
            ('ideas', {'t': 'Sistemas de dos ecuaciones', 'icono': 'banco-c-mat-grafica',
                       'p': ['Sustitución: despeje una variable y reemplácela.',
                             'Reducción: sume para que una variable se cancele.',
                             'En la gráfica: rectas que se cortan, paralelas o iguales.'],
                       'narra': 'Un sistema de dos ecuaciones se resuelve por sustitución o por reducción. En la gráfica, si '
                                'las rectas se cortan hay una solución; si son paralelas, ninguna; y si son la misma recta, '
                                'infinitas.'}),
            ('pregunta', {'q': 'Resuelva el sistema: x + y = 10 y x − y = 4.',
                          'o': ['x = 7, y = 3', 'x = 6, y = 4', 'x = 3, y = 7', 'x = 14, y = −4'],
                          'r': 0,
                          'e': 'Sumando las dos ecuaciones: 2x = 14, así que x = 7. Luego y = 10 − 7 = 3. Verifique: '
                               '7 − 3 = 4.'}),
            ('ideas', {'t': 'Errores que la prueba busca', 'ancho': True, 'tam': 48,
                       'p': ['(a + b)² no es a² + b²: falta el doble producto 2ab.',
                             'x² = 16 tiene dos soluciones: x = 4 y x = −4.',
                             'Dividir entre x puede borrar la solución x = 0.'],
                       'narra': 'Tres errores que la prueba suele poner como opciones: olvidar el doble producto, olvidar la '
                                'solución negativa al sacar raíz y dividir entre x, perdiendo la solución cero.'}),
            ('pregunta', {'q': 'Un estudiante simplifica (x + 3)² como x² + 9. ¿Cuál es la intervención más adecuada?',
                          'o': ['Decirle la fórmula y pedirle que la copie diez veces.',
                                'Ponerle cero y pasar al siguiente ejercicio.',
                                'Pedirle que reemplace x por 1 en ambas expresiones y compare.',
                                'Decirle que así funciona solo con números pequeños.'],
                          'r': 2, 'situacional': True,
                          'e': 'Con x = 1: (1 + 3)² = 16, pero 1 + 9 = 10. El contraejemplo le muestra que algo falta, y '
                               'luego un modelo de áreas le explica el 6x.'}),
            ('cierre', {'p': ['Cuadrado de una suma: no olvide 2ab.',
                              'Al sacar raíz: la positiva y la negativa.',
                              'Verifique siempre reemplazando.'],
                        'narra': 'Para recordar: en el cuadrado de una suma no olvide el doble producto; al sacar raíz hay '
                                 'dos soluciones; y verifique siempre reemplazando. Ahora, haga el reto del tema.'}),
        ],
    },
]
