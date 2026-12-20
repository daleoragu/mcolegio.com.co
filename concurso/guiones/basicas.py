"""Videos de pizarra: competencias básicas (razonamiento cuantitativo). Situaciones y preguntas propias."""

VIDEOS = [
    {
        'seccion': 'basicas', 'tema': 'Porcentajes', 'titulo': 'Porcentajes sin trampas', 'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'Aumentos, descuentos y porcentajes sucesivos',
                         'narra': 'Hola. Los porcentajes aparecen en casi todas las pruebas de razonamiento cuantitativo. '
                                  'Vamos a ver tres ideas y las trampas más comunes.'}),
            ('ideas', {'t': 'Tres ideas clave', 'icono': 'banco-c-mat-calculadora',
                       'p': ['El p % de N es N × p ÷ 100.',
                             'Aumentar p %: multiplicar por (1 + p/100).',
                             'Descontar p %: multiplicar por (1 − p/100).'],
                       'narra': 'Primero, el p por ciento de un número es ese número por p, dividido entre cien. Segundo, '
                                'para aumentar un porcentaje se multiplica por uno más el porcentaje. Y tercero, para '
                                'descontar se multiplica por uno menos el porcentaje. Por ejemplo, descontar el veinte por '
                                'ciento es multiplicar por cero coma ocho.'}),
            ('situacion', {'lugar': 'tienda escolar',
                           'ctx': 'La tienda del colegio anuncia: «10 % de descuento y, encima, otro 20 %».',
                           'd': [('estudiante-hombre-sorpresa', '¡Entonces el refrigerio sale con 30 % de descuento!'),
                                 ('docente-matematicas-piensa', 'Hagamos la cuenta antes de celebrar. ¿Los descuentos se suman?')],
                           'narra': 'Veamos qué pasa en la tienda escolar.'}),
            ('ejemplo', {'t': 'Descuentos sucesivos: se multiplican',
                         'p': ['Primer descuento del 10 %: × 0,90',
                               'Segundo descuento del 20 %: × 0,80',
                               '0,90 × 0,80 = 0,72 → se paga el 72 % del precio'],
                         'res': 'Descuento total: 100 % − 72 % = 28 % (no 30 %)',
                         'narra': 'Los descuentos encadenados no se suman: se multiplican. Diez por ciento es multiplicar por '
                                  'cero coma noventa, y veinte por ciento es multiplicar por cero coma ochenta. El resultado es '
                                  'cero coma setenta y dos: se paga el setenta y dos por ciento. El descuento total es del '
                                  'veintiocho por ciento, no del treinta.'}),
            ('pregunta', {'q': 'Un uniforme cuesta $120 000 y tiene 25 % de descuento. ¿Cuánto se paga?',
                          'o': ['$95 000', '$30 000', '$90 000', '$100 000'],
                          'r': 2,
                          'e': 'Descontar 25 % es multiplicar por 0,75: 120 000 × 0,75 = 90 000. $30 000 es el valor del '
                               'descuento, no lo que se paga.'}),
            ('pregunta', {'q': 'Un precio sube 10 % y luego baja 10 %. ¿Cómo queda frente al precio inicial?',
                          'o': ['Queda igual.', 'Baja 1 %.', 'Sube 1 %.', 'Baja 10 %.'],
                          'r': 1,
                          'e': '1,10 × 0,90 = 0,99: queda en el 99 % del precio inicial, es decir, baja 1 %. El segundo 10 % '
                               'se calcula sobre un valor mayor.'}),
            ('ideas', {'t': 'Hallar el valor inicial', 'icono': 'banco-c-tec-bombillo',
                       'p': ['Si tras un descuento del 25 % se pagan $60 000…',
                             '…el precio era 60 000 ÷ 0,75 = $80 000.',
                             'Error común: sumar el 25 % a lo pagado.'],
                       'narra': 'Cuando conocemos el valor final y queremos el inicial, se divide entre el factor. Si después '
                                'de un descuento del veinticinco por ciento se pagan sesenta mil pesos, el precio era sesenta '
                                'mil dividido entre cero coma setenta y cinco: ochenta mil. Sumarle el veinticinco por ciento '
                                'a lo pagado da un resultado equivocado.'}),
            ('pregunta', {'q': 'Después de un descuento del 20 %, una familia pagó $48 000 por un libro. ¿Cuál era el precio original?',
                          'o': ['$60 000', '$57 600', '$68 000', '$38 400'],
                          'r': 0,
                          'e': 'Se pagó el 80 % del precio: 48 000 ÷ 0,80 = 60 000. $57 600 sale de sumar el 20 % a lo '
                               'pagado, que es el error más frecuente.'}),
            ('cierre', {'p': ['Aumentar o descontar: multiplicar por un factor.',
                              'Porcentajes sucesivos: se multiplican, no se suman.',
                              'Valor inicial: dividir el valor final entre el factor.'],
                        'narra': 'Para recordar: aumentar o descontar es multiplicar por un factor; los porcentajes sucesivos '
                                 'se multiplican; y para hallar el valor inicial se divide entre el factor. Ahora, haga el reto '
                                 'del tema.'}),
        ],
    },
]
