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
    {
        'seccion': 'basicas', 'tema': 'Proporcionalidad', 'titulo': 'Proporcionalidad directa e inversa', 'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'La pregunta que evita la regla de tres equivocada',
                         'narra': 'Hola. La regla de tres sirve mucho, pero solo si primero sabemos qué tipo de proporcionalidad '
                                  'tenemos. Veamos cómo reconocerla.'}),
            ('ideas', {'t': 'Dos tipos de proporcionalidad', 'icono': 'banco-c-mat-grafica',
                       'p': ['Directa: si una se duplica, la otra también (cociente constante).',
                             'Inversa: si una se duplica, la otra se reduce a la mitad (producto constante).',
                             'Antes de calcular: ¿aumenta o disminuye?'],
                       'narra': 'En la proporcionalidad directa, si una magnitud se duplica, la otra también: su cociente es '
                                'constante. En la inversa, si una se duplica, la otra se reduce a la mitad: su producto es '
                                'constante. Antes de calcular, pregúntese: si una aumenta, ¿la otra aumenta o disminuye?'}),
            ('situacion', {'lugar': 'sala de profesores',
                           'ctx': 'Seis docentes califican las pruebas del grado en 10 horas. Hoy solo hay cuatro.',
                           'd': [('coordinador-piensa', 'Si seis tardan 10 horas, cuatro terminarán más rápido, ¿cierto?'),
                                 ('docente-matematicas-explica', 'Al revés: con menos manos el trabajo dura más. Es inversa.')],
                           'narra': 'Veamos esta conversación en la sala de profesores.'}),
            ('ejemplo', {'t': 'Inversa: el producto se mantiene',
                         'p': ['6 docentes × 10 horas = 60 horas de trabajo',
                               '4 docentes × t horas = 60 horas de trabajo',
                               't = 60 ÷ 4 = 15 horas'],
                         'res': 'Con cuatro docentes tardan 15 horas',
                         'narra': 'El trabajo total no cambia: seis docentes por diez horas son sesenta horas de trabajo. Con '
                                  'cuatro docentes, cuatro por t debe dar sesenta. Entonces t es sesenta entre cuatro: quince horas.'}),
            ('pregunta', {'q': 'Si 4 cuadernos iguales cuestan $14 000, ¿cuánto cuestan 10 cuadernos?',
                          'o': ['$5 600', '$35 000', '$24 000', '$40 000'],
                          'r': 1,
                          'e': 'Es directa: cada cuaderno vale 14 000 ÷ 4 = 3 500, y 10 × 3 500 = 35 000. $5 600 sale de '
                               'aplicar la regla de tres inversa.'}),
            ('pregunta', {'q': 'El bus escolar hace la ruta en 40 minutos a 30 km/h. ¿Cuánto tarda en la misma ruta a 40 km/h?',
                          'o': ['53 minutos y 20 segundos', '50 minutos', '30 minutos', '35 minutos'],
                          'r': 2,
                          'e': 'Más velocidad, menos tiempo: es inversa. 40 × 30 = 1 200 y 1 200 ÷ 40 = 30 minutos. '
                               '53 minutos y 20 segundos sale de aplicar la regla de tres directa.'}),
            ('ideas', {'t': 'Cuidado: no todo es proporcional', 'icono': 'banco-c-emo-pensando',
                       'p': ['La edad y la estatura crecen, pero no en proporción.',
                             'Un cobro fijo más un valor por unidad no es proporcional.',
                             'Compruebe: ¿el cociente o el producto es constante?'],
                       'narra': 'Ojo: no todo lo que crece junto es proporcional. La edad y la estatura crecen, pero no en '
                                'proporción. Y si hay un cobro fijo más un valor por unidad, tampoco: hay que plantear la cuenta.'}),
            ('pregunta', {'q': 'Una salida pedagógica cuesta $50 000 fijos de transporte más $2 000 por estudiante. Con 30 '
                               'estudiantes se pagan $110 000. ¿Cuánto se paga con 60?',
                          'o': ['$220 000', '$190 000', '$120 000', '$170 000'],
                          'r': 3,
                          'e': 'No es proporcional por el valor fijo: 50 000 + 60 × 2 000 = 170 000. $220 000 sale de '
                               'duplicar los $110 000 como si fuera directa.'}),
            ('cierre', {'p': ['Directa: cociente constante.',
                              'Inversa: producto constante.',
                              'Con un valor fijo no es proporcional: plantee la cuenta.'],
                        'narra': 'Para recordar: en la directa el cociente es constante; en la inversa, el producto. Y si hay '
                                 'un valor fijo, no es proporcional. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'basicas', 'tema': 'Promedios', 'titulo': 'Promedios simples y ponderados', 'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'La suma escondida y los pesos de cada nota',
                         'narra': 'Hola. Los promedios parecen fáciles, pero esconden trampas. Con una sola idea se resuelven '
                                  'casi todos los problemas. Veámosla.'}),
            ('ideas', {'t': 'La idea que resuelve casi todo', 'icono': 'banco-c-mat-calculadora',
                       'p': ['Promedio = suma ÷ cantidad de datos.',
                             'Si conoce el promedio, conoce la suma: promedio × cantidad.',
                             'Ponderado: cada dato pesa distinto.'],
                       'narra': 'El promedio es la suma de los datos entre la cantidad de datos. Por eso, si conoce el promedio '
                                'y la cantidad, conoce la suma: promedio por cantidad. Y en el promedio ponderado, cada dato '
                                'pesa distinto.'}),
            ('situacion', {'lugar': 'salón de clase',
                           'ctx': 'Un estudiante tiene 3,5 de promedio en cuatro notas y le falta una.',
                           'd': [('estudiante-hombre-piensa', 'Profe, ¿qué necesito en la última para quedar con 3,8?'),
                                 ('docente-matematicas-explica', 'Pensemos en la suma, no en el promedio. Hagamos la cuenta.')],
                           'narra': 'Una pregunta que todo docente ha escuchado.'}),
            ('ejemplo', {'t': 'La suma escondida',
                         'p': ['Suma actual: 3,5 × 4 = 14',
                               'Suma necesaria: 3,8 × 5 = 19',
                               'Nota que falta: 19 − 14 = 5,0'],
                         'res': 'Necesita 5,0 en la quinta nota',
                         'narra': 'Con cuatro notas y promedio tres coma cinco, la suma es catorce. Para quedar con tres coma '
                                  'ocho en cinco notas, la suma debe ser diecinueve. Le faltan cinco: necesita cinco coma cero.'}),
            ('pregunta', {'q': 'El promedio de 5 datos es 12. Si se agrega un sexto dato igual a 18, ¿cuál es el nuevo promedio?',
                          'o': ['15', '13', '12,5', '14'],
                          'r': 1,
                          'e': 'Suma inicial: 12 × 5 = 60. Nueva suma: 60 + 18 = 78, y 78 ÷ 6 = 13. 15 sale de promediar 12 '
                               'y 18 como si pesaran igual.'}),
            ('ideas', {'t': 'Promedio ponderado', 'icono': 'banco-c-mat-grafica',
                       'p': ['Suma de (dato × peso) ÷ suma de los pesos.',
                             '3,0 con 60 % y 4,5 con 40 %: 1,8 + 1,8 = 3,6.',
                             'Los pesos deben sumar 100 %.'],
                       'narra': 'En el ponderado, cada dato se multiplica por su peso. Si una evaluación vale el sesenta por '
                                'ciento y otra el cuarenta, con notas tres y cuatro coma cinco, la nota es uno coma ocho más uno '
                                'coma ocho: tres coma seis. Los pesos deben sumar cien por ciento.'}),
            ('pregunta', {'q': 'En un periodo, las tareas valen 40 % y la evaluación 60 %. Una estudiante saca 4,0 en tareas y '
                               '3,0 en la evaluación. ¿Cuál es su nota del periodo?',
                          'o': ['3,5', '3,6', '3,0', '3,4'],
                          'r': 3,
                          'e': 'Ponderado: 4,0 × 0,4 + 3,0 × 0,6 = 1,6 + 1,8 = 3,4. 3,5 es el promedio simple, que ignora los '
                               'pesos.'}),
            ('pregunta', {'q': 'El grado 10A tiene 20 estudiantes con promedio 3,0 y el 10B tiene 30 con promedio 4,0. ¿Cuál es '
                               'el promedio de todo el grado?',
                          'o': ['3,6', '3,5', '3,4', '3,8'],
                          'r': 0,
                          'e': 'Se pondera por el número de estudiantes: (20 × 3,0 + 30 × 4,0) ÷ 50 = 180 ÷ 50 = 3,6. 3,5 es '
                               'promediar los promedios, que solo sirve si los grupos tienen el mismo tamaño.'}),
            ('cierre', {'p': ['Suma = promedio × cantidad.',
                              'Ponderado: multiplique cada dato por su peso.',
                              'Grupos de distinto tamaño: no promedie promedios.'],
                        'narra': 'Para recordar: la suma es promedio por cantidad; en el ponderado se multiplica por los pesos; '
                                 'y con grupos de distinto tamaño no se promedian los promedios. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'basicas', 'tema': 'Razones', 'titulo': 'Razones y repartos', 'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'Repartir en una razón, parte y todo, y escalas',
                         'narra': 'Hola. Las razones aparecen en repartos, en mapas y en la composición de un curso. Veamos '
                                  'cómo usarlas sin confundirnos.'}),
            ('ideas', {'t': 'Qué es una razón', 'icono': 'banco-c-mat-fracciones',
                       'p': ['a : b compara dos cantidades por cociente.',
                             '«3 niñas por cada 2 niños» es la razón 3 : 2.',
                             'El orden importa: 3 : 2 no es 2 : 3.'],
                       'narra': 'Una razón compara dos cantidades por cociente. «Tres niñas por cada dos niños» es la razón tres '
                                'a dos. Y el orden importa: tres a dos no es lo mismo que dos a tres.'}),
            ('situacion', {'lugar': 'biblioteca',
                           'ctx': 'Llegaron 450 libros para repartir entre dos sedes en razón 4 : 5.',
                           'd': [('secretaria-piensa', '¿Le doy 4 libros a una sede y 5 a la otra, hasta que se acaben?'),
                                 ('docente-matematicas-explica', 'Más rápido: dividimos en 9 partes iguales y repartimos.')],
                           'narra': 'Veamos este reparto en la biblioteca.'}),
            ('ejemplo', {'t': 'Repartir en la razón 4 : 5',
                         'p': ['Partes: 4 + 5 = 9',
                               'Cada parte: 450 ÷ 9 = 50 libros',
                               'Sede A: 4 × 50 = 200. Sede B: 5 × 50 = 250.'],
                         'res': 'Compruebe: 200 + 250 = 450',
                         'narra': 'Se suman las partes: cuatro más cinco, nueve. Cada parte vale cuatrocientos cincuenta entre '
                                  'nueve: cincuenta libros. La sede A recibe doscientos y la sede B, doscientos cincuenta. Y se '
                                  'comprueba que sumen el total.'}),
            ('pregunta', {'q': 'En un curso, la razón entre niñas y niños es 3 : 2. ¿Qué fracción del curso son niñas?',
                          'o': ['3/2', '2/3', '3/5', '2/5'],
                          'r': 2,
                          'e': 'Por cada 5 estudiantes, 3 son niñas: 3/5. 3/2 compara niñas con niños (parte con parte), no '
                               'con el total.'}),
            ('ideas', {'t': 'Parte-parte y parte-todo', 'icono': 'banco-c-emo-pensando',
                       'p': ['Niñas : niños = 3 : 2 (parte con parte).',
                             'Niñas : total = 3 : 5 (parte con todo).',
                             'Para pasar de una a otra, sume las partes.'],
                       'narra': 'Niñas a niños, tres a dos, compara parte con parte. Niñas al total, tres a cinco, compara parte '
                                'con todo. Para pasar de una a otra, se suman las partes.'}),
            ('pregunta', {'q': 'Un premio de $1 200 000 se reparte entre tres grupos en razón 2 : 3 : 5. ¿Cuánto recibe el '
                               'grupo que más recibe?',
                          'o': ['$400 000', '$500 000', '$240 000', '$600 000'],
                          'r': 3,
                          'e': 'Partes: 2 + 3 + 5 = 10; cada parte vale 120 000. El grupo mayor recibe 5 × 120 000 = 600 000. '
                               '$400 000 sería repartir en partes iguales.'}),
            ('pregunta', {'q': 'En un mapa a escala 1 : 50 000, el colegio y el puesto de salud están a 6 cm. ¿Cuál es la '
                               'distancia real?',
                          'o': ['3 km', '30 km', '300 m', '0,3 km'],
                          'r': 0,
                          'e': '6 × 50 000 = 300 000 cm. Como 100 000 cm son 1 km, la distancia es 3 km.'}),
            ('cierre', {'p': ['Repartir en a : b: divida entre a + b partes.',
                              'Parte con parte no es parte con todo.',
                              'Escala 1 : n: multiplique por n y convierta unidades.'],
                        'narra': 'Para recordar: para repartir, divida entre la suma de las partes; parte con parte no es parte '
                                 'con todo; y en una escala, multiplique y convierta unidades. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'basicas', 'tema': 'Lógica', 'titulo': 'Razonamiento lógico', 'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'Condicionales, negaciones y tablas de pistas',
                         'narra': 'Hola. Las preguntas de lógica premian a quien lee con cuidado. Veamos los errores más '
                                  'comunes y cómo evitarlos.'}),
            ('ideas', {'t': 'El condicional «si P, entonces Q»', 'icono': 'banco-c-tec-engranajes',
                       'p': ['Solo es falso si P es verdadero y Q es falso.',
                             'Equivale a «si no Q, entonces no P».',
                             'No equivale a «si Q, entonces P».'],
                       'narra': 'Un condicional, si P entonces Q, solo es falso cuando P es verdadero y Q es falso. Equivale a su '
                                'contrarrecíproco: si no Q, entonces no P. Pero no equivale a su recíproco: si Q, entonces P.'}),
            ('situacion', {'lugar': 'patio',
                           'ctx': 'Regla del colegio: «Si llueve, el descanso es en el salón».',
                           'd': [('estudiante-hombre-explica', 'Hoy el descanso fue en el salón, así que llovió.'),
                                 ('docente-matematicas-piensa', '¿Seguro? Pudo haber otra razón, como una reunión en el patio.')],
                           'narra': 'Veamos este razonamiento en el patio.'}),
            ('ejemplo', {'t': 'Qué se puede concluir',
                         'p': ['Regla: si llueve, el patio se moja.',
                               'El patio está seco → no llovió.',
                               'El patio está mojado → no se sabe: pudieron lavarlo.'],
                         'res': 'Concluir el recíproco es un error',
                         'narra': 'Si llueve, el patio se moja. Si el patio está seco, podemos concluir que no llovió. Pero si '
                                  'está mojado, no sabemos: pudieron lavarlo. Concluir el recíproco es un error muy frecuente.'}),
            ('pregunta', {'q': 'Regla: «Si un estudiante tiene todas las tareas al día, puede presentar la recuperación». Pedro '
                               'no puede presentar la recuperación. ¿Qué se concluye?',
                          'o': ['Pedro tiene todas las tareas al día.', 'Pedro no tiene todas las tareas al día.',
                                'Pedro no estudió.', 'No se puede concluir nada.'],
                          'r': 1,
                          'e': 'Es el contrarrecíproco: si no puede presentar la recuperación, no tiene todas las tareas al día.'}),
            ('ideas', {'t': 'Negar bien', 'icono': 'banco-c-emo-pensando',
                       'p': ['«Todos aprobaron» se niega con «al menos uno no aprobó».',
                             '«P y Q» se niega con «no P o no Q».',
                             '«P o Q» se niega con «no P y no Q».'],
                       'narra': 'La negación de «todos aprobaron» no es «ninguno aprobó», sino «al menos uno no aprobó». La '
                                'negación de «P y Q» es «no P o no Q». Y la de «P o Q» es «no P y no Q».'}),
            ('pregunta', {'q': '¿Cuál es la negación de «Todos los docentes entregaron la planilla»?',
                          'o': ['Ningún docente entregó la planilla.', 'Algunos docentes entregaron la planilla.',
                                'Todos los docentes dejaron de entregar la planilla.',
                                'Al menos un docente no entregó la planilla.'],
                          'r': 3,
                          'e': 'Basta con que uno no la haya entregado para que «todos la entregaron» sea falso.'}),
            ('pregunta', {'q': 'Ana, Beto y Carla dictan matemáticas, ciencias y artes, una materia cada uno. Ana no dicta artes. '
                               'Beto no dicta matemáticas ni artes. ¿Qué dicta Carla?',
                          'o': ['Artes', 'Matemáticas', 'Ciencias', 'No se puede saber.'],
                          'r': 0,
                          'e': 'Beto dicta ciencias. Ana no dicta artes y ciencias ya es de Beto: dicta matemáticas. A Carla le '
                               'queda artes. Empiece por la pista que más descarta.'}),
            ('cierre', {'p': ['«Si P, entonces Q» equivale a «si no Q, entonces no P».',
                              '«Todos» se niega con «al menos uno no».',
                              'Con pistas: tabla y empezar por la que más descarta.'],
                        'narra': 'Para recordar: si P entonces Q equivale a si no Q entonces no P; «todos» se niega con «al menos '
                                 'uno no»; y con pistas, haga una tabla. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'basicas', 'tema': 'Secuencias', 'titulo': 'Secuencias y patrones', 'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'Aritméticas, geométricas y patrones con figuras',
                         'narra': 'Hola. En las preguntas de secuencias hay que descubrir la regla y comprobarla. Veamos un '
                                  'método en tres pasos.'}),
            ('ideas', {'t': 'Tres pasos para descubrir la regla', 'icono': 'banco-c-tec-bombillo',
                       'p': ['Mire las diferencias: si son iguales, es aritmética.',
                             'Si no, mire los cocientes: si son iguales, es geométrica.',
                             'Si no, mire diferencias de diferencias o patrones que alternan.'],
                       'narra': 'Primero, reste términos seguidos: si la diferencia es siempre la misma, la secuencia es '
                                'aritmética. Si no, divida: si el cociente es siempre el mismo, es geométrica. Y si tampoco, '
                                'mire las diferencias de las diferencias o si alternan dos patrones.'}),
            ('ejemplo', {'t': 'Progresión aritmética',
                         'p': ['3, 7, 11, 15, …  la diferencia es 4.',
                               'Término n = primero + (n − 1) × diferencia',
                               'Término 20 = 3 + 19 × 4 = 79'],
                         'res': 'El término 20 es 79',
                         'narra': 'En 3, 7, 11, 15, la diferencia es 4. El término n es el primero más n menos 1 veces la '
                                  'diferencia. Para el término 20: 3 más 19 por 4, que da 79. Ojo: se multiplica por 19, no '
                                  'por 20.'}),
            ('pregunta', {'q': '¿Cuál es el término 15 de la secuencia 5, 8, 11, 14, …?',
                          'o': ['50', '47', '45', '44'],
                          'r': 1,
                          'e': 'La diferencia es 3. Término 15 = 5 + 14 × 3 = 47. Si usó 15 × 3, obtuvo 50: es el error de '
                               'usar n en lugar de n − 1.'}),
            ('situacion', {'lugar': 'salón de clase',
                           'ctx': 'En el tablero: 2, 6, 18, 54, …',
                           'd': [('estudiante-mujer-piensa', 'Suma 4, luego 12, luego 36. ¿Cuál es la regla?'),
                                 ('docente-matematicas-explica', 'Mira los cocientes: cada término se multiplica por 3.')],
                           'narra': 'Veamos qué pasa cuando las diferencias no son iguales.'}),
            ('ideas', {'t': 'Progresión geométrica', 'icono': 'banco-c-mat-calculadora',
                       'p': ['Se multiplica siempre por la misma razón.',
                             '2, 6, 18, 54, … tiene razón 3.',
                             'Término n = primero × razón elevada a (n − 1).'],
                       'narra': 'En una progresión geométrica se multiplica siempre por el mismo número, la razón. En 2, 6, '
                                '18, 54, la razón es 3. El término n es el primero por la razón elevada a n menos 1.'}),
            ('pregunta', {'q': 'En la secuencia 2, 6, 18, 54, …, ¿cuál es el sexto término?',
                          'o': ['486', '162', '1458', '216'],
                          'r': 0,
                          'e': 'Es geométrica de razón 3: el quinto término es 162 y el sexto es 162 × 3 = 486. 1458 sería '
                               'el séptimo.'}),
            ('ejemplo', {'t': 'Patrones con figuras',
                         'p': ['Fila de triángulos con palillos: 3, 5, 7, …',
                               'Cada triángulo nuevo agrega 2 palillos.',
                               'Figura n: 3 + (n − 1) × 2 = 2n + 1'],
                         'res': 'Figura 10: 21 palillos',
                         'narra': 'Con palillos armamos una fila de triángulos: 3, 5, 7 palillos. Cada triángulo nuevo agrega '
                                  '2, porque comparte un lado. La regla es 2n más 1, y la figura 10 usa 21 palillos. Dibujar '
                                  'la figura siguiente ayuda a comprobarla.'}),
            ('pregunta', {'q': 'Con palillos se arma una fila de cuadrados: 1 cuadrado usa 4 palillos, 2 cuadrados usan 7 y 3 '
                               'cuadrados usan 10. ¿Cuántos palillos se usan para 25 cuadrados?',
                          'o': ['100', '75', '79', '76'],
                          'r': 3,
                          'e': 'Cada cuadrado nuevo agrega 3 palillos: 3n + 1. Con 25 cuadrados, 3 × 25 + 1 = 76. 100 sale '
                               'de contar 4 palillos por cuadrado sin ver los que se comparten.'}),
            ('cierre', {'p': ['Primero diferencias; luego cocientes.',
                              'Aritmética: primero + (n − 1) × diferencia.',
                              'Compruebe la regla con un tercer término.'],
                        'narra': 'Para recordar: primero mire las diferencias y luego los cocientes; en la aritmética, '
                                 'multiplique por n menos 1; y compruebe siempre la regla con un tercer término. Ahora, haga '
                                 'el reto del tema.'}),
        ],
    },
]
