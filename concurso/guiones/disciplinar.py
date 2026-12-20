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
]
