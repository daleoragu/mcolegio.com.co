"""Videos de pizarra: temas generales que faltaban (tanda 9). Situaciones y preguntas propias, datos ficticios."""

VIDEOS = [
    {
        'seccion': 'basicas', 'tema': 'Conteo y probabilidad', 'titulo': 'Contar casos y calcular probabilidades',
        'guia': 'docente-matematicas',
        'escenas': [
            ('portada', {'sub': 'Principio multiplicativo, casos favorables y casos posibles',
                         'narra': 'Hola. En las preguntas de razonamiento cuantitativo aparecen problemas de contar casos y de '
                                  'probabilidad. Con dos ideas sencillas se resuelve la mayoría.'}),
            ('ideas', {'t': 'Contar sin hacer la lista', 'icono': 'banco-c-mat-calculadora',
                       'p': ['Si una decisión tiene 3 opciones y otra 4, hay 3 × 4 = 12 combinaciones.',
                             'Se multiplica cuando las decisiones se toman una después de otra.',
                             'Se suma cuando se escoge una cosa u otra, no las dos.'],
                       'narra': 'La primera idea es el principio multiplicativo. Si una decisión tiene tres opciones y otra '
                                'tiene cuatro, hay tres por cuatro, doce combinaciones. Se multiplica cuando las decisiones se '
                                'toman una después de otra; y se suma cuando se escoge una cosa o la otra, pero no ambas.'}),
            ('ejemplo', {'t': 'El uniforme de educación física',
                         'p': ['2 sudaderas, 3 camisetas y 2 pares de tenis.',
                               '2 × 3 × 2 = 12 formas distintas de vestirse.'],
                         'res': '12 combinaciones',
                         'narra': 'Un estudiante tiene dos sudaderas, tres camisetas y dos pares de tenis. ¿De cuántas formas '
                                  'distintas puede vestirse? Dos por tres por dos: doce formas.'}),
            ('pregunta', {'q': 'Un colegio ofrece 3 electivas en la mañana y 5 en la tarde. Cada estudiante toma una de cada jornada. ¿Cuántas combinaciones hay?',
                          'o': ['8 combinaciones.', '15 combinaciones.', '3 combinaciones.', '35 combinaciones.'],
                          'r': 1,
                          'e': 'Son dos decisiones seguidas: 3 × 5 = 15. Sumar (3 + 5 = 8) sería correcto solo si se escogiera '
                               'una electiva de la mañana o una de la tarde, no las dos.'}),
            ('ideas', {'t': 'Probabilidad clásica', 'icono': 'banco-c-mat-grafica',
                       'p': ['Probabilidad = casos favorables ÷ casos posibles.',
                             'Siempre da un valor entre 0 y 1 (o entre 0 % y 100 %).',
                             'Solo vale si todos los casos son igual de probables.'],
                       'narra': 'La segunda idea es la probabilidad clásica: casos favorables sobre casos posibles. El resultado '
                                'siempre está entre cero y uno. Y ojo: esta fórmula solo vale si todos los casos tienen la misma '
                                'posibilidad de ocurrir.'}),
            ('pregunta', {'q': 'En una bolsa hay 4 balotas rojas, 5 azules y 1 verde. Se saca una al azar. ¿Cuál es la probabilidad de que no sea azul?',
                          'o': ['5/10, porque hay 5 azules.', '4/10, porque solo cuenta las rojas.',
                                '5/10, porque hay 4 rojas y 1 verde.', '1/10, porque hay una sola verde.'],
                          'r': 2,
                          'e': 'Los casos favorables son las balotas que no son azules: 4 rojas + 1 verde = 5, de 10 posibles. '
                               'La probabilidad es 5/10 = 1/2. La primera opción llega al mismo número con una razón equivocada.'}),
            ('cierre', {'p': ['Decisiones seguidas: se multiplica.', 'Una u otra: se suma.',
                              'Probabilidad: favorables ÷ posibles.'],
                        'narra': 'Para recordar: decisiones seguidas, se multiplica; una u otra, se suma; y la probabilidad es '
                                 'casos favorables sobre casos posibles. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'basicas', 'tema': 'Interpretación de tablas', 'titulo': 'Leer una tabla sin caer en trampas',
        'guia': 'coordinador',
        'escenas': [
            ('portada', {'sub': 'Títulos, unidades, totales y comparaciones justas',
                         'narra': 'Bienvenido. Las tablas de datos son muy comunes en la prueba. El error más frecuente no es de '
                                  'cálculo, sino de lectura. Veamos cómo leerlas con cuidado.'}),
            ('ideas', {'t': 'Antes de calcular', 'icono': 'banco-c-len-cuaderno',
                       'p': ['Leer el título: qué se midió, dónde y cuándo.',
                             'Revisar unidades: personas, porcentajes, miles.',
                             'Ubicar filas, columnas y totales.'],
                       'narra': 'Antes de hacer cualquier cuenta, lea el título: qué se midió, dónde y cuándo. Revise las '
                                'unidades, porque no es lo mismo personas que porcentajes o miles. Y ubique bien las filas, las '
                                'columnas y los totales.'}),
            ('ejemplo', {'t': 'Reprobación por grado (colegio ficticio)',
                         'p': ['Sexto: 12 de 120 estudiantes reprobaron.',
                               'Noveno: 9 de 60 estudiantes reprobaron.'],
                         'res': 'Sexto 10 % y noveno 15 %: noveno está peor, aunque tenga menos casos.',
                         'narra': 'Mire este ejemplo. En sexto reprobaron doce de ciento veinte estudiantes, y en noveno nueve de '
                                  'sesenta. Parece que sexto está peor porque tiene más casos, pero en porcentaje sexto tiene el '
                                  'diez por ciento y noveno el quince. Para comparar grupos de distinto tamaño, use porcentajes.'}),
            ('pregunta', {'q': 'En la sede A faltaron 30 de 300 estudiantes y en la sede B, 24 de 160. ¿Qué afirmación es correcta?',
                          'o': ['La sede A tiene más ausentismo porque faltaron más estudiantes.',
                                'Las dos sedes tienen el mismo ausentismo.',
                                'La sede B tiene más ausentismo: 15 % frente a 10 %.',
                                'No se puede comparar porque las sedes son distintas.'],
                          'r': 2,
                          'e': 'A: 30/300 = 10 %. B: 24/160 = 15 %. Con grupos de distinto tamaño se comparan proporciones, '
                               'no cantidades absolutas.'}),
            ('ideas', {'t': 'Trampas frecuentes', 'icono': 'banco-c-emo-pensando',
                       'p': ['Comparar cantidades de grupos de distinto tamaño.',
                             'Sumar porcentajes de grupos diferentes.',
                             'Concluir causas a partir de una sola tabla.'],
                       'narra': 'Tres trampas frecuentes: comparar cantidades de grupos de distinto tamaño, sumar porcentajes '
                                'de grupos diferentes como si fueran del mismo total, y sacar conclusiones de causa a partir de '
                                'una sola tabla. Una tabla muestra qué pasó, no siempre por qué.'}),
            ('pregunta', {'q': 'Una tabla muestra que los cursos con más horas de lectura tienen mejores resultados. ¿Qué conclusión es más prudente?',
                          'o': ['Hay una relación entre las dos cosas que vale la pena analizar.',
                                'Las horas de lectura son la única causa de los buenos resultados.',
                                'Los resultados no tienen nada que ver con la lectura.',
                                'Hay que duplicar las horas de lectura en todos los cursos.'],
                          'r': 0,
                          'e': 'Los datos muestran una asociación, no prueban la causa: pueden influir otros factores. La '
                               'conclusión prudente es que hay una relación que merece análisis.'}),
            ('cierre', {'p': ['Título y unidades primero.', 'Grupos distintos: porcentajes.',
                              'Relación no es lo mismo que causa.'],
                        'narra': 'Para recordar: título y unidades primero; para grupos de distinto tamaño, porcentajes; y una '
                                 'relación en los datos no es lo mismo que una causa. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'basicas', 'tema': 'Problemas', 'titulo': 'Un método para resolver problemas',
        'guia': 'docente-rural',
        'escenas': [
            ('portada', {'sub': 'Comprender, planear, resolver y verificar',
                         'narra': 'Hola. Muchos problemas de la prueba no son difíciles por las cuentas, sino por la forma de '
                                  'leerlos. Un método de cuatro pasos ayuda a no equivocarse.'}),
            ('ideas', {'t': 'Cuatro pasos', 'icono': 'banco-c-tec-bombillo',
                       'p': ['Comprender: qué preguntan y qué datos hay.',
                             'Planear: qué operación o estrategia sirve.',
                             'Resolver con cuidado.', 'Verificar: ¿la respuesta tiene sentido?'],
                       'narra': 'El método tiene cuatro pasos. Comprender: qué me preguntan y qué datos tengo. Planear: qué '
                                'operación o estrategia sirve. Resolver con cuidado. Y verificar: preguntarse si la respuesta '
                                'tiene sentido en la situación.'}),
            ('ejemplo', {'t': 'Los refrigerios',
                         'p': ['Hay 245 estudiantes y cada caja trae 20 refrigerios.',
                               '245 ÷ 20 = 12,25.'],
                         'res': 'Se necesitan 13 cajas: no se puede comprar un cuarto de caja.',
                         'narra': 'Un ejemplo: hay doscientos cuarenta y cinco estudiantes y cada caja trae veinte refrigerios. '
                                  'Al dividir da doce coma veinticinco. Pero no se compra un cuarto de caja: se necesitan trece. '
                                  'Ese es el paso de verificar.'}),
            ('pregunta', {'q': 'Un bus lleva 42 pasajeros. ¿Cuántos buses se necesitan para 170 estudiantes?',
                          'o': ['4 buses, porque 170 ÷ 42 da 4,05.', '5 buses, porque no puede quedar nadie sin cupo.',
                                '4 buses y un carro para el estudiante que sobra.', '3 buses, si se apretan un poco.'],
                          'r': 1,
                          'e': '170 ÷ 42 ≈ 4,05: con 4 buses quedan 2 estudiantes sin cupo. Se necesitan 5 buses. El resultado '
                               'de la división hay que interpretarlo en la situación.'}),
            ('ideas', {'t': 'Señales de alerta', 'icono': 'banco-c-esc-reloj',
                       'p': ['Datos que sobran y no se usan.',
                             'Palabras como «cada», «en total», «más que».',
                             'Unidades distintas: horas y minutos, metros y centímetros.'],
                       'narra': 'Esté atento a tres señales: datos que sobran y no hay que usar; palabras clave como cada, en '
                                'total o más que; y unidades distintas, como horas y minutos, que hay que igualar antes de operar.'}),
            ('pregunta', {'q': 'Una reunión empieza a las 2:40 p. m. y dura 95 minutos. ¿A qué hora termina?',
                          'o': ['A las 3:35 p. m.', 'A las 4:15 p. m.', 'A las 3:95 p. m.', 'A las 4:35 p. m.'],
                          'r': 1,
                          'e': '95 minutos = 1 hora y 35 minutos. 2:40 + 1:35 = 4:15 p. m. Escribir 3:95 es sumar minutos como si '
                               'fueran números comunes, sin convertir.'}),
            ('cierre', {'p': ['Comprender y planear antes de calcular.', 'Interpretar el resultado en la situación.',
                              'Igualar unidades.'],
                        'narra': 'Para recordar: comprenda y planee antes de calcular, interprete el resultado en la situación e '
                                 'iguale las unidades. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'situacional', 'tema': 'Decisiones en el aula y el colegio', 'titulo': 'Decidir bien en situaciones del día a día',
        'guia': 'coordinadora',
        'escenas': [
            ('portada', {'sub': 'Prioridades, norma institucional y bienestar de los estudiantes',
                         'narra': 'Bienvenido. En el juicio situacional muchas preguntas son decisiones del día a día: un '
                                  'imprevisto en clase, un cambio de plan, un recurso que falla. Hay un criterio que ayuda a elegir.'}),
            ('situacion', {'lugar': 'salón de clase',
                           'ctx': 'Se va la luz a mitad de una clase planeada con video y presentación.',
                           'd': [('estudiante-hombre-explica', 'Profe, ¿entonces hoy no hay clase?'),
                                 ('docente-rural-explica', 'Sí hay. Vamos a trabajar el mismo tema con el tablero y en grupos.')],
                           'narra': 'Imagine esta situación en cualquier colegio.'}),
            ('ideas', {'t': 'El criterio', 'icono': 'banco-c-soc-brujula',
                       'p': ['Primero: seguridad y bienestar de los estudiantes.',
                             'Segundo: que el aprendizaje continúe.',
                             'Tercero: actuar según las normas y acuerdos del colegio.'],
                       'narra': 'El criterio tiene tres prioridades, en este orden. Primero, la seguridad y el bienestar de los '
                                'estudiantes. Segundo, que el aprendizaje continúe aunque cambie el plan. Y tercero, actuar según '
                                'las normas y los acuerdos de la institución.'}),
            ('pregunta', {'q': 'El recurso que planeó para la clase no funciona. ¿Cuál es la mejor decisión?',
                          'o': ['Dar la hora libre y reprogramar el tema.',
                                'Adaptar la actividad para trabajar el mismo propósito con otros medios.',
                                'Pedir a los estudiantes que lean el libro en silencio.',
                                'Enviar al grupo a la biblioteca sin acompañamiento.'],
                          'r': 1,
                          'e': 'Adaptar la actividad mantiene el propósito de aprendizaje. Dar la hora libre o dejar al grupo sin '
                               'acompañamiento pierde el tiempo de clase y puede afectar la seguridad.'}),
            ('ideas', {'t': 'Cómo descartar opciones', 'icono': 'banco-c-emo-pensando',
                       'p': ['Las que dejan a los estudiantes sin acompañamiento.',
                             'Las que deciden solo, saltándose la norma.',
                             'Las que aplazan el problema sin resolverlo.'],
                       'narra': 'Para descartar opciones, desconfíe de las que dejan a los estudiantes sin acompañamiento, de las '
                                'que toman decisiones por cuenta propia saltándose la norma, y de las que solo aplazan el problema.'}),
            ('pregunta', {'q': 'Un estudiante se siente mal durante la clase y pide ir a su casa. ¿Qué hace el docente?',
                          'o': ['Lo deja salir solo, porque ya es grande.',
                                'Le pide que espere hasta el final de la jornada.',
                                'Lo envía a la enfermería o coordinación según el protocolo y avisa a la familia.',
                                'Llama a un compañero para que lo acompañe hasta su casa.'],
                          'r': 2,
                          'e': 'El protocolo del colegio protege al estudiante: atención inicial, aviso a la familia y salida con '
                               'un acudiente autorizado. Dejarlo salir solo o con un compañero lo pone en riesgo.'}),
            ('cierre', {'p': ['Primero la seguridad.', 'Que el aprendizaje continúe.', 'Según la norma del colegio.'],
                        'narra': 'Para recordar: primero la seguridad, luego que el aprendizaje continúe, y siempre según la '
                                 'norma del colegio. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'situacional', 'tema': 'Inclusión en situaciones reales', 'titulo': 'La inclusión en el aula, caso por caso',
        'guia': 'orientadora',
        'escenas': [
            ('portada', {'sub': 'Ajustes razonables, PIAR y trabajo con la familia',
                         'narra': 'Hola. Las preguntas de inclusión ponen al docente frente a un estudiante con necesidades '
                                  'particulares. La mejor respuesta casi siempre incluye al estudiante con apoyos, no lo aparta.'}),
            ('situacion', {'lugar': 'reunión de docentes',
                           'ctx': 'Llega a séptimo una estudiante con baja visión y el docente no sabe cómo empezar.',
                           'd': [('docente-matematicas-preocupa', 'No tengo formación en esto. ¿Qué hago con ella?'),
                                 ('orientadora-explica', 'Empecemos por conocerla y armar juntos su PIAR con los ajustes.')],
                           'narra': 'Veamos un caso frecuente.'}),
            ('ideas', {'t': 'Lo que dice la norma', 'icono': 'banco-c-soc-balanza',
                       'p': ['El Decreto 1421 de 2017 garantiza la educación inclusiva.',
                             'El PIAR registra los ajustes razonables de cada estudiante.',
                             'Se construye con docentes, familia y estudiante.'],
                       'narra': 'El Decreto 1421 de 2017 reglamenta la atención educativa a la población con discapacidad. El '
                                'plan individual de ajustes razonables, el PIAR, registra los apoyos de cada estudiante y se '
                                'construye entre los docentes, la familia y el propio estudiante.'}),
            ('pregunta', {'q': 'Un estudiante con discapacidad llega a su curso a mitad de año. ¿Cuál es la primera acción más adecuada?',
                          'o': ['Esperar a que la familia traiga un diagnóstico para empezar cualquier ajuste.',
                                'Conocer al estudiante y su contexto e iniciar con el equipo la construcción del PIAR.',
                                'Pedir a coordinación que lo cambie a un curso con menos estudiantes.',
                                'Ponerle las mismas actividades y evaluaciones del grupo sin cambios.'],
                          'r': 1,
                          'e': 'La valoración pedagógica y el PIAR parten de conocer al estudiante. No es necesario esperar un '
                               'diagnóstico para hacer ajustes, ni trasladarlo, ni ignorar sus necesidades.'}),
            ('ideas', {'t': 'Ajustes que suelen ser correctos', 'icono': 'banco-c-tec-bombillo',
                       'p': ['Cambiar la forma de presentar o de responder, no el propósito.',
                             'Dar más tiempo o apoyos visuales, táctiles o auditivos.',
                             'Ubicación en el aula y trabajo con pares.'],
                       'narra': 'Los ajustes razonables cambian la forma, no el propósito: cómo se presenta la información o '
                                'cómo responde el estudiante. Por ejemplo, más tiempo, apoyos visuales, táctiles o auditivos, la '
                                'ubicación en el aula o el trabajo con compañeros.'}),
            ('pregunta', {'q': 'Algunos compañeros se quejan de que un estudiante con TDAH tiene más tiempo en las evaluaciones. ¿Qué hace el docente?',
                          'o': ['Explicar al grupo, sin exponer al estudiante, que cada uno recibe los apoyos que necesita.',
                                'Quitarle el tiempo adicional para evitar conflictos en el grupo.',
                                'Dar tiempo adicional a todo el grupo para que nadie se queje.',
                                'Contar al grupo el diagnóstico del estudiante para que entiendan.'],
                          'r': 0,
                          'e': 'Equidad no es dar lo mismo a todos sino lo que cada uno necesita. Se explica al grupo sin revelar '
                               'datos personales del estudiante, que son reservados.'}),
            ('cierre', {'p': ['Incluir con apoyos, no apartar.', 'PIAR con docentes, familia y estudiante.',
                              'Ajustar la forma, no el propósito.'],
                        'narra': 'Para recordar: incluir con apoyos, construir el PIAR entre todos y ajustar la forma, no el '
                                 'propósito. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'situacional', 'tema': 'Recursos y gratuidad', 'titulo': 'Recursos del colegio y gratuidad educativa',
        'guia': 'rector',
        'escenas': [
            ('portada', {'sub': 'Qué no se puede cobrar y cómo se deciden los gastos',
                         'narra': 'Bienvenido. Algunas situaciones del concurso tratan sobre cobros a las familias y el uso de los '
                                  'recursos del colegio. Hay reglas claras que conviene conocer.'}),
            ('situacion', {'lugar': 'consejo de padres',
                           'ctx': 'Los padres de un curso proponen cobrar una cuota para comprar materiales de laboratorio.',
                           'd': [('padre-explica', 'Si cada familia pone un poco, compramos lo que falta.'),
                                 ('rector-explica', 'En un colegio oficial no podemos cobrar por la educación. Busquemos otras vías.')],
                           'narra': 'Imagine esta propuesta en una reunión.'}),
            ('ideas', {'t': 'Las reglas básicas', 'icono': 'banco-c-soc-balanza',
                       'p': ['En los colegios oficiales la educación es gratuita: no se cobran derechos académicos.',
                             'Los recursos llegan al Fondo de Servicios Educativos.',
                             'El consejo directivo aprueba el presupuesto y el rector lo ejecuta.'],
                       'narra': 'Las reglas básicas son tres. En los colegios oficiales la educación es gratuita y no se cobran '
                                'derechos académicos ni servicios complementarios. Los recursos llegan al Fondo de Servicios '
                                'Educativos. Y el consejo directivo aprueba el presupuesto, que el rector ejecuta como ordenador '
                                'del gasto.'}),
            ('pregunta', {'q': 'Un docente quiere pedir a cada estudiante una cuota para fotocopias del curso. ¿Qué es lo correcto?',
                          'o': ['Pedirla solo a las familias que puedan pagar.',
                                'Pedirla, porque las fotocopias no son derechos académicos.',
                                'No cobrar y gestionar los materiales por los recursos institucionales.',
                                'Cobrarla a través de la asociación de padres para no hacerlo directamente.'],
                          'r': 2,
                          'e': 'En los colegios oficiales no se pueden hacer cobros a los estudiantes por la prestación del '
                               'servicio. Las necesidades de material se gestionan con los recursos del Fondo de Servicios '
                               'Educativos y por los canales institucionales.'}),
            ('ideas', {'t': 'Donaciones y aportes', 'icono': 'banco-c-esc-colegio',
                       'p': ['Las donaciones deben ser voluntarias.',
                             'Se reciben formalmente y entran al inventario del colegio.',
                             'Nunca condicionan la matrícula ni las notas.'],
                       'narra': 'Las donaciones son posibles, pero deben ser voluntarias, recibirse formalmente e ingresar al '
                                'inventario del colegio. Y nunca pueden condicionar la matrícula, las notas ni la participación '
                                'del estudiante.'}),
            ('pregunta', {'q': 'Una empresa ofrece donar computadores al colegio. ¿Cuál es el trámite adecuado?',
                          'o': ['Repartirlos de inmediato entre los docentes que los pidan.',
                                'Recibirlos formalmente, con aprobación del consejo directivo, e ingresarlos al inventario.',
                                'Venderlos y comprar otros equipos con el dinero.',
                                'Guardarlos en la rectoría hasta que se decida qué hacer.'],
                          'r': 1,
                          'e': 'Los bienes donados pasan a ser del colegio: se aceptan formalmente y se registran en el '
                               'inventario. Repartirlos, venderlos o guardarlos sin trámite afecta el control de los bienes.'}),
            ('cierre', {'p': ['Educación oficial: gratuita.', 'Recursos al Fondo de Servicios Educativos.',
                              'Donaciones voluntarias y registradas.'],
                        'narra': 'Para recordar: la educación oficial es gratuita, los recursos se manejan en el Fondo de '
                                 'Servicios Educativos, y las donaciones son voluntarias y se registran. Ahora, haga el reto del tema.'}),
        ],
    },
    {
        'seccion': 'normativa', 'tema': 'Mapa normativo', 'titulo': 'El mapa de las normas educativas',
        'guia': 'coordinador',
        'escenas': [
            ('portada', {'sub': 'Constitución, leyes y decretos: quién manda sobre quién',
                         'narra': 'Hola. Antes de estudiar cada norma, conviene tener el mapa completo: cuáles son, de qué '
                                  'tratan y cómo se ordenan. Así es más fácil ubicar cada pregunta.'}),
            ('ideas', {'t': 'La pirámide', 'icono': 'banco-c-soc-balanza',
                       'p': ['Arriba, la Constitución de 1991 (art. 67: la educación como derecho).',
                             'Luego las leyes del Congreso: 115, 715, 1620…',
                             'Después los decretos que las reglamentan, reunidos en el Decreto 1075 de 2015.'],
                       'narra': 'Piense en una pirámide. Arriba está la Constitución de 1991, que en su artículo 67 define la '
                                'educación como un derecho y un servicio público. Debajo, las leyes del Congreso, como la 115, la '
                                '715 o la 1620. Y luego los decretos que las reglamentan, casi todos reunidos en el Decreto Único '
                                'Reglamentario del sector, el 1075 de 2015.'}),
            ('ejemplo', {'t': 'Normas clave y su tema',
                         'p': ['Ley 115 de 1994: ley general de educación.',
                               'Ley 715 de 2001: competencias y recursos.',
                               'Ley 1620 de 2013: convivencia escolar.',
                               'Decreto 1290 de 2009: evaluación y promoción.'],
                         'res': 'Cada pregunta se ubica primero en su norma.',
                         'narra': 'Algunas normas clave: la Ley 115 de 1994 es la ley general de educación; la 715 de 2001 reparte '
                                  'competencias y recursos; la 1620 de 2013 crea el sistema de convivencia escolar; y el Decreto '
                                  '1290 de 2009 regula la evaluación y la promoción de los estudiantes.'}),
            ('pregunta', {'q': '¿Qué norma reúne en un solo texto la mayoría de los decretos reglamentarios del sector educativo?',
                          'o': ['La Ley 115 de 1994.', 'El Decreto 1075 de 2015.', 'La Ley 715 de 2001.', 'El Decreto 1290 de 2009.'],
                          'r': 1,
                          'e': 'El Decreto 1075 de 2015 es el Decreto Único Reglamentario del Sector Educación: compila los '
                               'decretos reglamentarios vigentes. La Ley 115 y la 715 son leyes, no decretos compilatorios.'}),
            ('ideas', {'t': 'Más normas que aparecen', 'icono': 'banco-c-len-pergamino',
                       'p': ['Decretos 2277 de 1979 y 1278 de 2002: estatutos docentes.',
                             'Ley 1098 de 2006: infancia y adolescencia.',
                             'Decreto 1421 de 2017: educación inclusiva.',
                             'Ley 1755 de 2015: derecho de petición.'],
                       'narra': 'Otras normas que aparecen con frecuencia: los decretos 2277 de 1979 y 1278 de 2002, que son los '
                                'estatutos docentes; la Ley 1098 de 2006, código de infancia y adolescencia; el Decreto 1421 de '
                                '2017, sobre educación inclusiva; y la Ley 1755 de 2015, que regula el derecho de petición.'}),
            ('pregunta', {'q': 'Una familia pregunta qué norma regula los criterios de promoción de los estudiantes. ¿Cuál es?',
                          'o': ['La Ley 1620 de 2013.', 'El Decreto 1421 de 2017.', 'El Decreto 1290 de 2009.', 'La Ley 1098 de 2006.'],
                          'r': 2,
                          'e': 'El Decreto 1290 de 2009 regula la evaluación del aprendizaje y la promoción, y ordena a cada '
                               'colegio definir su sistema institucional de evaluación (SIEE).'}),
            ('cierre', {'p': ['Constitución, luego leyes, luego decretos.', 'Decreto 1075: el compilado del sector.',
                              'Ubique cada pregunta en su norma.'],
                        'narra': 'Para recordar: primero la Constitución, luego las leyes y después los decretos; el 1075 reúne la '
                                 'reglamentación del sector; y cada pregunta se ubica primero en su norma. Ahora, haga el reto del tema.'}),
        ],
    },
]
