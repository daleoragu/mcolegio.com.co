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
]
