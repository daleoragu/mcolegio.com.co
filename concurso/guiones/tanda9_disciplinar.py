"""Videos de pizarra: saberes disciplinares de matemáticas que faltaban (tanda 9c). Ejemplos y preguntas propias."""


def _v(tema, titulo, guia, sub, intro, ideas1, ejemplo, preg1, ideas2, preg2, cierre):
    """Arma un guion con la estructura de siempre: portada, ideas, ejemplo, pregunta, ideas, pregunta y cierre."""
    return {
        'seccion': 'disciplinar', 'tema': tema, 'titulo': titulo, 'guia': guia,
        'escenas': [('portada', {'sub': sub, 'narra': intro}), ('ideas', ideas1), ('ejemplo', ejemplo),
                    ('pregunta', preg1), ('ideas', ideas2), ('pregunta', preg2), ('cierre', cierre)],
    }


VIDEOS = [
    _v('Números', 'Sistemas numéricos y sus propiedades', 'docente-matematicas',
       'Naturales, enteros, racionales y reales; divisibilidad',
       'Hola. Los sistemas numéricos son la base de muchas preguntas. Veamos cómo se amplían y qué propiedades conviene tener a la mano.',
       {'t': 'De un conjunto a otro', 'icono': 'banco-c-mat-cubo',
        'p': ['Naturales ⊂ enteros ⊂ racionales ⊂ reales.',
              'Los enteros permiten restar siempre; los racionales, dividir (excepto por cero).',
              'Los irracionales, como √2 o π, no son cociente de enteros.'],
        'narra': 'Los conjuntos se amplían para resolver nuevas operaciones: los enteros permiten restar siempre y los '
                 'racionales permiten dividir, salvo por cero. Los irracionales, como raíz de dos o pi, no se pueden escribir '
                 'como cociente de enteros; con ellos se completan los reales.'},
       {'t': 'MCD y MCM en la vida escolar',
        'p': ['Dos rutas de bus pasan cada 12 y cada 18 minutos.', 'MCM(12, 18) = 36.'],
        'res': 'Vuelven a coincidir a los 36 minutos.',
        'narra': 'Un ejemplo: dos rutas pasan cada doce y cada dieciocho minutos. ¿Cuándo vuelven a coincidir? En el mínimo '
                 'común múltiplo, treinta y seis minutos. Cuando se repite algo en ciclos, piense en el MCM; cuando se reparte en '
                 'partes iguales lo más grandes posible, piense en el MCD.'},
       {'q': 'Se quieren cortar dos cintas de 48 cm y 60 cm en trozos iguales, lo más largos posible, sin que sobre. ¿Cuánto mide cada trozo?',
        'o': ['240 cm, el mínimo común múltiplo.', '12 cm, el máximo común divisor.', '6 cm, para que salgan más trozos.', '108 cm, la suma de las dos.'],
        'r': 1,
        'e': 'Repartir en partes iguales lo más grandes posible es un problema de MCD: MCD(48, 60) = 12 cm.'},
       {'t': 'Ideas que causan errores', 'icono': 'banco-c-emo-pensando',
        'p': ['«Multiplicar siempre agranda»: falso con números entre 0 y 1.',
              '«Un decimal con más cifras es mayor»: 0,25 < 0,3.',
              'Todo número racional tiene expresión decimal finita o periódica.'],
        'narra': 'Hay ideas que causan errores frecuentes en los estudiantes: creer que multiplicar siempre agranda, lo que es '
                 'falso con números entre cero y uno; o creer que un decimal con más cifras es mayor, como pensar que cero coma '
                 'veinticinco es mayor que cero coma tres.'},
       {'q': '¿Cuál de estos números es irracional?',
        'o': ['0,333… (periódico)', '√16', '√5', '7/3'],
        'r': 2,
        'e': '√5 no es cociente de enteros: su decimal es infinito y no periódico. 0,333… = 1/3, √16 = 4 y 7/3 son racionales.'},
       {'p': ['Cada conjunto resuelve una operación nueva.', 'Ciclos: MCM. Repartos iguales: MCD.', 'Cuidado con las ideas intuitivas falsas.'],
        'narra': 'Para recordar: cada conjunto numérico resuelve una operación nueva; los ciclos se resuelven con el MCM y los '
                 'repartos con el MCD; y hay que estar atentos a las ideas intuitivas falsas. Ahora, haga el reto del tema.'}),

    _v('Proporcionalidad y porcentajes', 'Porcentajes encadenados y proporciones', 'docente-rural',
       'Aumentos, descuentos y regla de tres bien usada',
       'Bienvenido. Los porcentajes parecen fáciles, pero tienen trampas cuando se encadenan. Veamos cómo evitarlas.',
       {'t': 'El factor multiplicador', 'icono': 'banco-c-mat-calculadora',
        'p': ['Aumentar un 20 % es multiplicar por 1,20.', 'Descontar un 20 % es multiplicar por 0,80.',
              'Dos cambios seguidos se multiplican, no se suman.'],
        'narra': 'La herramienta clave es el factor multiplicador. Aumentar un veinte por ciento es multiplicar por uno coma '
                 'veinte; descontar un veinte por ciento es multiplicar por cero coma ochenta. Y cuando hay dos cambios seguidos, '
                 'los factores se multiplican; no se suman los porcentajes.'},
       {'t': 'Subir y bajar el 20 %',
        'p': ['Un producto de $50 000 sube 20 %: $60 000.', 'Luego baja 20 %: $48 000.'],
        'res': '1,20 × 0,80 = 0,96: queda 4 % por debajo del precio inicial.',
        'narra': 'Un producto de cincuenta mil pesos sube un veinte por ciento y queda en sesenta mil. Luego baja un veinte por '
                 'ciento y queda en cuarenta y ocho mil. No volvió al precio inicial: uno coma veinte por cero coma ochenta es cero '
                 'coma noventa y seis, cuatro por ciento menos.'},
       {'q': 'La matrícula de un colegio aumentó 10 % un año y 10 % el siguiente. ¿Cuánto aumentó en total?',
        'o': ['20 %, porque se suman los dos aumentos.', '21 %, porque 1,10 × 1,10 = 1,21.', '11 %, porque el segundo aumento es sobre el primero.', '10 %, porque los aumentos son iguales.'],
        'r': 1,
        'e': 'Los aumentos sucesivos se multiplican: 1,10 × 1,10 = 1,21, es decir, un aumento total del 21 %.'},
       {'t': '¿Directa o inversa?', 'icono': 'banco-c-soc-balanza',
        'p': ['Directa: si una se duplica, la otra también (cuadernos y costo).',
              'Inversa: si una se duplica, la otra se reduce a la mitad (trabajadores y tiempo).',
              'Revise la situación antes de aplicar la regla de tres.'],
        'narra': 'Antes de usar la regla de tres, decida si la proporción es directa o inversa. En la directa, si una cantidad se '
                 'duplica la otra también, como cuadernos y costo. En la inversa, si una se duplica la otra se reduce a la mitad, '
                 'como trabajadores y tiempo para una misma obra.'},
       {'q': '4 docentes califican unas pruebas en 6 horas. Con el mismo ritmo, ¿cuánto tardarían 8 docentes?',
        'o': ['12 horas.', '3 horas.', '6 horas.', '2 horas.'],
        'r': 1,
        'e': 'Es proporción inversa: el doble de docentes tarda la mitad del tiempo. 4 × 6 = 8 × t, entonces t = 3 horas.'},
       {'p': ['Use factores: 1 + % o 1 − %.', 'Cambios seguidos: se multiplican.', 'Decida si es directa o inversa.'],
        'narra': 'Para recordar: use factores multiplicadores, multiplíquelos cuando hay cambios seguidos y decida si la '
                 'proporción es directa o inversa. Ahora, haga el reto del tema.'}),

    _v('Medición: área y volumen', 'Área, volumen y escala', 'docente-matematicas',
       'Qué pasa con el área y el volumen cuando cambian las medidas',
       'Hola. En medición, la pregunta favorita es qué pasa con el área o el volumen cuando las medidas cambian. Veamos la regla.',
       {'t': 'Fórmulas básicas', 'icono': 'banco-c-mat-regla',
        'p': ['Rectángulo: base × altura. Triángulo: base × altura ÷ 2.', 'Círculo: π × r².',
              'Caja: largo × ancho × alto. Cilindro: π × r² × h.'],
        'narra': 'Recordemos las fórmulas básicas: el rectángulo es base por altura y el triángulo, base por altura sobre dos; el '
                 'círculo es pi por el radio al cuadrado. La caja es largo por ancho por alto, y el cilindro, pi por radio al '
                 'cuadrado por la altura.'},
       {'t': 'Duplicar las medidas',
        'p': ['Una caja de 2 × 3 × 4 cm tiene 24 cm³.', 'Si se duplican las tres medidas: 4 × 6 × 8 = 192 cm³.'],
        'res': 'Las longitudes ×2, el área ×4 y el volumen ×8.',
        'narra': 'Una caja de dos por tres por cuatro centímetros tiene veinticuatro centímetros cúbicos. Si se duplican las tres '
                 'medidas, el volumen es ciento noventa y dos: ocho veces más. La regla es: si las longitudes se multiplican por k, '
                 'el área se multiplica por k al cuadrado y el volumen por k al cubo.'},
       {'q': 'Se amplía una foto rectangular al triple de largo y al triple de ancho. ¿Cuántas veces aumenta su área?',
        'o': ['3 veces.', '6 veces.', '9 veces.', '27 veces.'],
        'r': 2,
        'e': 'Si las longitudes se multiplican por 3, el área se multiplica por 3² = 9. El 27 correspondería a un volumen.'},
       {'t': 'Unidades que confunden', 'icono': 'banco-c-mat-escuadra',
        'p': ['1 m = 100 cm, pero 1 m² = 10 000 cm².', '1 m³ = 1 000 000 cm³ = 1000 litros.', '1 litro = 1 dm³.'],
        'narra': 'Cuidado con las unidades. Un metro son cien centímetros, pero un metro cuadrado son diez mil centímetros '
                 'cuadrados. Un metro cúbico son mil litros, y un litro es un decímetro cúbico.'},
       {'q': 'Un tanque tiene forma de caja de 2 m × 1 m × 0,5 m. ¿Cuántos litros caben?',
        'o': ['1 litro.', '100 litros.', '1000 litros.', '10 000 litros.'],
        'r': 2,
        'e': 'Volumen = 2 × 1 × 0,5 = 1 m³, y 1 m³ = 1000 litros.'},
       {'p': ['Longitud ×k: área ×k², volumen ×k³.', 'Las unidades cuadradas y cúbicas cambian distinto.', '1 m³ = 1000 litros.'],
        'narra': 'Para recordar: si las longitudes se multiplican por k, el área por k al cuadrado y el volumen por k al cubo; las '
                 'unidades cuadradas y cúbicas se convierten distinto; y un metro cúbico son mil litros. Ahora, haga el reto del tema.'}),

    _v('Geometría analítica', 'Puntos, distancias y rectas en el plano', 'coordinador',
       'Distancia, punto medio, pendiente y ecuación de la recta',
       'Bienvenido. La geometría analítica une el álgebra con las figuras. Cuatro herramientas resuelven casi todo.',
       {'t': 'Las herramientas', 'icono': 'banco-c-mat-grafica',
        'p': ['Distancia: √((x₂ − x₁)² + (y₂ − y₁)²).', 'Punto medio: promedio de las coordenadas.',
              'Pendiente: m = (y₂ − y₁) ÷ (x₂ − x₁).', 'Recta: y = m·x + b.'],
        'narra': 'Las herramientas son cuatro: la distancia entre dos puntos, que sale del teorema de Pitágoras; el punto medio, '
                 'que es el promedio de las coordenadas; la pendiente, que es el cambio en y sobre el cambio en x; y la ecuación de '
                 'la recta, y igual a m equis más b.'},
       {'t': 'De (1, 2) a (4, 6)',
        'p': ['Δx = 3, Δy = 4.', 'Distancia = √(9 + 16) = 5.', 'Pendiente = 4/3.'],
        'res': 'Distancia 5 y pendiente 4/3.',
        'narra': 'Entre los puntos uno, dos y cuatro, seis, el cambio en x es tres y el cambio en y es cuatro. La distancia es la '
                 'raíz de nueve más dieciséis, que es cinco. Y la pendiente es cuatro tercios.'},
       {'q': '¿Cuál es el punto medio del segmento que une A(−2, 3) y B(6, 7)?',
        'o': ['(4, 10)', '(2, 5)', '(8, 4)', '(−4, −2)'],
        'r': 1,
        'e': 'Punto medio = ((−2 + 6) ÷ 2, (3 + 7) ÷ 2) = (2, 5).'},
       {'t': 'Rectas paralelas y perpendiculares', 'icono': 'banco-c-mat-escuadra',
        'p': ['Paralelas: misma pendiente.', 'Perpendiculares: pendientes cuyo producto es −1.',
              'Ejemplo: m = 2 y m = −1/2 son perpendiculares.'],
        'narra': 'Dos rectas son paralelas si tienen la misma pendiente, y perpendiculares si el producto de sus pendientes es '
                 'menos uno. Por ejemplo, pendiente dos y pendiente menos un medio.'},
       {'q': 'Una recta tiene ecuación y = 3x − 1. ¿Cuál es la pendiente de una recta perpendicular a ella?',
        'o': ['3', '−3', '1/3', '−1/3'],
        'r': 3,
        'e': 'El producto de las pendientes debe ser −1: 3 × (−1/3) = −1.'},
       {'p': ['Distancia con Pitágoras.', 'Pendiente: Δy ÷ Δx.', 'Perpendiculares: producto −1.'],
        'narra': 'Para recordar: la distancia sale de Pitágoras, la pendiente es delta y sobre delta x, y las rectas '
                 'perpendiculares tienen pendientes con producto menos uno. Ahora, haga el reto del tema.'}),

    _v('Trigonometría', 'Razones trigonométricas en problemas reales', 'docente-rural',
       'Seno, coseno y tangente en el triángulo rectángulo',
       'Hola. La trigonometría permite medir lo que no se alcanza: la altura de un árbol o de un edificio. Veamos cómo.',
       {'t': 'Las tres razones', 'icono': 'banco-c-mat-escuadra',
        'p': ['seno = cateto opuesto ÷ hipotenusa.', 'coseno = cateto adyacente ÷ hipotenusa.',
              'tangente = cateto opuesto ÷ cateto adyacente.'],
        'narra': 'En un triángulo rectángulo, el seno de un ángulo es el cateto opuesto sobre la hipotenusa; el coseno, el cateto '
                 'adyacente sobre la hipotenusa; y la tangente, el cateto opuesto sobre el adyacente.'},
       {'t': 'La escalera',
        'p': ['Una escalera de 6 m forma 30° con el suelo.', 'Altura = 6 × sen 30° = 6 × 0,5.'],
        'res': 'Alcanza 3 m de altura en la pared.',
        'narra': 'Una escalera de seis metros forma un ángulo de treinta grados con el suelo. ¿A qué altura llega? La altura es '
                 'el cateto opuesto: seis por seno de treinta, que es cero coma cinco. Llega a tres metros.'},
       {'q': 'Desde 20 m de la base de un edificio se ve su parte más alta con un ángulo de 45°. ¿Qué altura tiene?',
        'o': ['10 m', '20 m', '28,3 m', '40 m'],
        'r': 1,
        'e': 'tan 45° = altura ÷ 20 y tan 45° = 1, así que la altura es 20 m.'},
       {'t': 'Valores que conviene saber', 'icono': 'banco-c-mat-calculadora',
        'p': ['sen 30° = cos 60° = 1/2.', 'sen 45° = cos 45° = √2/2.', 'tan 45° = 1. Identidad: sen² + cos² = 1.'],
        'narra': 'Conviene saber algunos valores: seno de treinta y coseno de sesenta valen un medio; seno y coseno de cuarenta y '
                 'cinco valen raíz de dos sobre dos; tangente de cuarenta y cinco vale uno. Y la identidad fundamental: seno al '
                 'cuadrado más coseno al cuadrado es igual a uno.'},
       {'q': 'Si sen α = 3/5 y α es agudo, ¿cuánto vale cos α?',
        'o': ['3/5', '4/5', '5/3', '2/5'],
        'r': 1,
        'e': 'sen² + cos² = 1: cos² = 1 − 9/25 = 16/25, así que cos α = 4/5 (positivo por ser agudo).'},
       {'p': ['Identifique opuesto, adyacente e hipotenusa.', 'Elija la razón que une lo que sabe con lo que busca.', 'sen² + cos² = 1.'],
        'narra': 'Para recordar: identifique los catetos y la hipotenusa respecto al ángulo, elija la razón que une lo que sabe con '
                 'lo que busca, y use la identidad fundamental. Ahora, haga el reto del tema.'}),

    _v('Cálculo', 'Razón de cambio y derivada', 'docente-matematicas',
       'De la pendiente de una recta a la rapidez de cambio',
       'Bienvenido. En la media aparece el cálculo. Para el concurso, lo esencial es entender la derivada como razón de cambio.',
       {'t': 'La idea central', 'icono': 'banco-c-mat-grafica',
        'p': ['Razón de cambio promedio: Δy ÷ Δx entre dos puntos.',
              'Derivada: la razón de cambio en un instante.',
              'Geométricamente, la pendiente de la recta tangente.'],
        'narra': 'La razón de cambio promedio es delta y sobre delta x entre dos puntos. La derivada es esa misma razón, pero en un '
                 'instante, cuando los puntos se acercan. Geométricamente, es la pendiente de la recta tangente a la curva.'},
       {'t': 'Derivadas sencillas',
        'p': ['Si f(x) = x², entonces f′(x) = 2x.', 'En x = 3, la pendiente de la tangente es 6.'],
        'res': 'Regla de la potencia: (xⁿ)′ = n·xⁿ⁻¹.',
        'narra': 'Con la regla de la potencia, la derivada de equis a la ene es ene por equis a la ene menos uno. Así, la derivada '
                 'de equis al cuadrado es dos equis, y en equis igual a tres la tangente tiene pendiente seis.'},
       {'q': 'La posición de un objeto es s(t) = 5t² metros. ¿Cuál es su velocidad en t = 2 s?',
        'o': ['10 m/s', '20 m/s', '5 m/s', '40 m/s'],
        'r': 1,
        'e': 'La velocidad es la derivada de la posición: s′(t) = 10t, y en t = 2 vale 20 m/s.'},
       {'t': 'Para qué sirve', 'icono': 'banco-c-tec-bombillo',
        'p': ['Donde f′ = 0 puede haber un máximo o un mínimo.', 'Si f′ > 0, la función crece; si f′ < 0, decrece.',
              'Se usa para optimizar: áreas, costos, tiempos.'],
        'narra': 'La derivada sirve para analizar funciones: donde vale cero puede haber un máximo o un mínimo; si es positiva la '
                 'función crece y si es negativa decrece. Por eso se usa para optimizar áreas, costos o tiempos.'},
       {'q': 'La función f(x) = −x² + 6x representa una ganancia. ¿Para qué valor de x es máxima?',
        'o': ['x = 0', 'x = 6', 'x = 3', 'x = −3'],
        'r': 2,
        'e': 'f′(x) = −2x + 6 = 0 cuando x = 3. Como la parábola abre hacia abajo, allí está el máximo.'},
       {'p': ['Derivada = razón de cambio instantánea.', 'Pendiente de la tangente.', 'f′ = 0: posibles máximos o mínimos.'],
        'narra': 'Para recordar: la derivada es la razón de cambio en un instante, es la pendiente de la tangente, y donde vale '
                 'cero puede haber máximos o mínimos. Ahora, haga el reto del tema.'}),

    _v('Procesos generales', 'Los cinco procesos generales de la actividad matemática', 'coordinadora',
       'Resolver, modelar, comunicar, razonar y ejercitar procedimientos',
       'Hola. Los Lineamientos y los Estándares de matemáticas proponen cinco procesos generales. Reconocerlos ayuda en muchas preguntas de didáctica.',
       {'t': 'Los cinco procesos', 'icono': 'banco-c-tec-engranajes',
        'p': ['Formular y resolver problemas.', 'Modelar procesos y fenómenos de la realidad.', 'Comunicar.',
              'Razonar.', 'Formular, comparar y ejercitar procedimientos.'],
        'narra': 'Los cinco procesos generales son: formular y resolver problemas; modelar procesos y fenómenos de la realidad; '
                 'comunicar; razonar; y formular, comparar y ejercitar procedimientos.'},
       {'t': 'Una misma actividad, varios procesos',
        'p': ['Los estudiantes miden la huerta, hacen una tabla y proponen cómo repartir las semillas.',
              'Explican su propuesta al grupo y defienden por qué funciona.'],
        'res': 'Modelan, resuelven, comunican y razonan.',
        'narra': 'En una actividad bien diseñada se mezclan varios procesos. Si los estudiantes miden la huerta, hacen una tabla, '
                 'proponen cómo repartir las semillas y luego explican y defienden su propuesta, están modelando, resolviendo, '
                 'comunicando y razonando.'},
       {'q': 'Un docente pide a los estudiantes justificar por qué la suma de dos números impares siempre es par. ¿Qué proceso trabaja principalmente?',
        'o': ['Ejercitar procedimientos.', 'Razonar.', 'Modelar.', 'Comunicar.'],
        'r': 1,
        'e': 'Justificar una afirmación general es razonar: argumentar por qué algo se cumple siempre.'},
       {'t': 'Señales de cada proceso', 'icono': 'banco-c-len-lapiz',
        'p': ['Modelar: pasar de una situación real a una expresión matemática.',
              'Comunicar: explicar, representar y usar lenguaje matemático.',
              'Ejercitar: practicar algoritmos con comprensión.'],
        'narra': 'Algunas señales: modelar es pasar de una situación real a una expresión, tabla o gráfica; comunicar es explicar y '
                 'representar con lenguaje matemático; y ejercitar procedimientos es practicar algoritmos, pero con comprensión.'},
       {'q': 'Los estudiantes escriben una expresión para el costo de un viaje según el número de pasajeros. ¿Qué proceso desarrollan?',
        'o': ['Modelar.', 'Ejercitar procedimientos.', 'Comunicar.', 'Ninguno de los procesos generales.'],
        'r': 0,
        'e': 'Representar una situación real con una expresión matemática es modelar.'},
       {'p': ['Cinco procesos que se trabajan juntos.', 'Justificar: razonar. Representar la realidad: modelar.',
              'Practicar con comprensión.'],
        'narra': 'Para recordar: son cinco procesos que se trabajan juntos; justificar es razonar y representar la realidad es '
                 'modelar; y los procedimientos se practican con comprensión. Ahora, haga el reto del tema.'}),

    _v('Problemas de matemáticas', 'Enseñar a resolver problemas', 'docente-rural',
       'El método de Pólya y los problemas abiertos',
       'Bienvenido. Resolver problemas es el corazón de las matemáticas escolares. Veamos cómo enseñarlo y no solo cómo hacerlo.',
       {'t': 'Las cuatro fases de Pólya', 'icono': 'banco-c-tec-bombillo',
        'p': ['Comprender el problema.', 'Concebir un plan.', 'Ejecutar el plan.', 'Examinar la solución obtenida.'],
        'narra': 'George Pólya propuso cuatro fases: comprender el problema, concebir un plan, ejecutar el plan y examinar la '
                 'solución. La última es la que más se olvida en clase.'},
       {'t': 'Problemas abiertos',
        'p': ['¿De cuántas formas se pueden pagar $5000 con monedas de $500 y $1000?',
              'Hay varias respuestas y varias estrategias.'],
        'res': 'Invitan a explorar, organizar casos y argumentar.',
        'narra': 'Los problemas abiertos tienen varias respuestas o varias estrategias, como contar de cuántas formas se pueden '
                 'pagar cinco mil pesos con monedas de quinientos y de mil. Invitan a explorar, organizar casos y argumentar.'},
       {'q': 'Un estudiante obtiene que se necesitan 3,4 buses para una salida y lo escribe como respuesta. ¿Qué fase de Pólya faltó?',
        'o': ['Comprender el problema.', 'Concebir un plan.', 'Ejecutar el plan.', 'Examinar la solución.'],
        'r': 3,
        'e': 'Al examinar la solución se ve que no tiene sentido hablar de 3,4 buses: hacen falta 4.'},
       {'t': 'El papel del docente', 'icono': 'banco-c-len-globo-dialogo',
        'p': ['Hacer preguntas en vez de dar el procedimiento.', 'Dejar que prueben estrategias distintas.',
              'Socializar y comparar soluciones.'],
        'narra': 'El docente hace preguntas en lugar de dar el procedimiento, deja que los estudiantes prueben estrategias '
                 'distintas y luego socializa y compara las soluciones con todo el grupo.'},
       {'q': 'Un grupo está atascado en un problema. ¿Qué intervención del docente es más adecuada?',
        'o': ['Resolverlo en el tablero para que avancen.',
              'Preguntar qué saben, qué buscan y si conocen un problema parecido.',
              'Darles la respuesta para que comprueben su procedimiento.',
              'Cambiarles el problema por uno más fácil.'],
        'r': 1,
        'e': 'Las preguntas orientadoras ayudan a comprender y a planear sin quitarles el razonamiento a los estudiantes.'},
       {'p': ['Comprender, planear, ejecutar, examinar.', 'Problemas abiertos para explorar.', 'Preguntar antes que explicar.'],
        'narra': 'Para recordar: comprender, planear, ejecutar y examinar; usar problemas abiertos para explorar; y preguntar antes '
                 'que explicar. Ahora, haga el reto del tema.'}),

    _v('Errores y obstáculos', 'Aprender de los errores en matemáticas', 'docente-matematicas',
       'Errores frecuentes, obstáculos y cómo intervenir',
       'Hola. Los errores de los estudiantes dan información valiosa. En el concurso se pregunta cómo interpretarlos y cómo intervenir.',
       {'t': 'Error y obstáculo', 'icono': 'banco-c-emo-pensando',
        'p': ['Un error puede ser un descuido o una idea que el estudiante cree correcta.',
              'Un obstáculo es un conocimiento que sirvió antes y ahora estorba.',
              'Ejemplo: «multiplicar agranda» sirve en naturales, falla con decimales.'],
        'narra': 'Un error puede ser un descuido, pero muchas veces es una idea que el estudiante cree correcta. Un obstáculo es '
                 'un conocimiento que funcionó antes y ahora estorba, como pensar que multiplicar siempre agranda: sirve con '
                 'naturales, pero falla con decimales menores que uno.'},
       {'t': 'Un error típico',
        'p': ['El estudiante escribe: (a + b)² = a² + b².', 'Generaliza una propiedad que no aplica.'],
        'res': 'Mostrar con números: (2 + 3)² = 25, pero 2² + 3² = 13.',
        'narra': 'Un error típico: escribir que a más b al cuadrado es a al cuadrado más b al cuadrado. Una buena intervención es '
                 'probar con números: dos más tres al cuadrado es veinticinco, pero dos al cuadrado más tres al cuadrado es '
                 'trece. El contraejemplo hace visible el error.'},
       {'q': 'Un estudiante afirma que 0,25 es mayor que 0,3 «porque 25 es mayor que 3». ¿Qué intervención es más adecuada?',
        'o': ['Explicarle de nuevo la regla y ponerle diez ejercicios.',
              'Representar ambos números en una cuadrícula de 100 o en la recta numérica.',
              'Decirle que la respuesta es incorrecta y seguir con el tema.',
              'Dejar el tema para el siguiente grado.'],
        'r': 1,
        'e': 'Representar los números permite que el estudiante vea su valor y reconstruya la idea, en lugar de solo '
             'memorizar una regla.'},
       {'t': 'Cómo intervenir', 'icono': 'banco-c-tec-bombillo',
        'p': ['Preguntar cómo llegó al resultado.', 'Usar contraejemplos y representaciones.',
              'Volver a la tarea para que el estudiante corrija.'],
        'narra': 'Para intervenir: pregunte cómo llegó al resultado, use contraejemplos y representaciones, y devuelva la tarea '
                 'para que el propio estudiante corrija.'},
       {'q': 'Muchos estudiantes simplifican (x + 4)/4 como x. ¿Qué revela este error?',
        'o': ['Un descuido aislado sin importancia.',
              'Que cancelan términos de una suma como si fueran factores.',
              'Que no saben dividir números naturales.',
              'Que el ejercicio estaba mal planteado.'],
        'r': 1,
        'e': 'Solo se cancelan factores comunes. En (x + 4)/4 el 4 del numerador es un sumando, no un factor.'},
       {'p': ['El error da información.', 'Contraejemplos y representaciones.', 'El estudiante corrige.'],
        'narra': 'Para recordar: el error da información sobre cómo piensa el estudiante; use contraejemplos y representaciones; y '
                 'deje que el estudiante corrija. Ahora, haga el reto del tema.'}),

    _v('Didáctica del pensamiento numérico', 'Enseñar el pensamiento numérico', 'docente-rural',
       'Valor posicional, sentido numérico y material concreto',
       'Bienvenido. El pensamiento numérico va más allá de hacer cuentas: es comprender los números y sus relaciones.',
       {'t': 'Qué desarrollar', 'icono': 'banco-c-mat-cubo',
        'p': ['Comprender el valor posicional.', 'Sentido numérico: estimar y calcular mentalmente.',
              'Entender el significado de las operaciones.'],
        'narra': 'En el pensamiento numérico se desarrolla la comprensión del valor posicional, el sentido numérico, es decir, '
                 'estimar y calcular mentalmente, y el significado de las operaciones, no solo sus algoritmos.'},
       {'t': 'Del concreto al símbolo',
        'p': ['Agrupar palitos de diez en diez.', 'Representar con bloques de base diez.', 'Luego escribir con cifras.'],
        'res': 'Concreto → gráfico → simbólico.',
        'narra': 'Una secuencia muy usada es ir de lo concreto a lo simbólico: agrupar objetos de diez en diez, representar con '
                 'bloques de base diez o dibujos, y después escribir con cifras.'},
       {'q': 'Un estudiante de segundo suma 27 + 15 y escribe 312. ¿Qué actividad ayuda más?',
        'o': ['Repetir la suma varias veces en el cuaderno.',
              'Representar la suma con material de base diez y hacer el canje de diez unidades por una decena.',
              'Enseñarle a usar la calculadora.',
              'Pasar a la resta porque la suma ya se vio.'],
        'r': 1,
        'e': 'El error muestra que suma columnas por separado sin entender el valor posicional; el material concreto hace '
             'visible el canje.'},
       {'t': 'Cálculo mental y estimación', 'icono': 'banco-c-mat-calculadora',
        'p': ['Descomponer: 48 + 25 = 48 + 2 + 23.', 'Redondear para estimar y verificar.',
              'Compartir estrategias distintas en clase.'],
        'narra': 'El cálculo mental se trabaja descomponiendo números, redondeando para estimar y compartiendo en clase las '
                 'estrategias distintas que usan los estudiantes.'},
       {'q': '¿Qué actividad desarrolla mejor el sentido numérico?',
        'o': ['Memorizar las tablas de multiplicar sin contexto.',
              'Estimar el resultado antes de calcular y comparar estrategias de cálculo mental.',
              'Copiar los algoritmos del tablero.',
              'Resolver sumas cada vez más largas.'],
        'r': 1,
        'e': 'Estimar y comparar estrategias desarrolla la comprensión de los números y sus relaciones.'},
       {'p': ['Valor posicional con material concreto.', 'Del concreto al símbolo.', 'Estimar y calcular mentalmente.'],
        'narra': 'Para recordar: trabaje el valor posicional con material concreto, vaya del concreto al símbolo y fomente la '
                 'estimación y el cálculo mental. Ahora, haga el reto del tema.'}),

    _v('Didáctica del pensamiento espacial', 'Enseñar geometría y pensamiento espacial', 'docente-matematicas',
       'Manipular, visualizar y razonar con figuras',
       'Hola. El pensamiento espacial se desarrolla manipulando, observando y razonando con las figuras, no solo memorizando nombres.',
       {'t': 'Niveles de Van Hiele', 'icono': 'banco-c-mat-escuadra',
        'p': ['Visualización: reconoce figuras por su aspecto.', 'Análisis: identifica propiedades.',
              'Deducción informal: relaciona propiedades.', 'Luego deducción formal y rigor.'],
        'narra': 'El modelo de Van Hiele propone niveles: primero se reconocen las figuras por su aspecto; luego se analizan sus '
                 'propiedades; después se relacionan esas propiedades; y más adelante se llega a la deducción formal.'},
       {'t': 'El cuadrado «girado»',
        'p': ['Un estudiante dice que un cuadrado girado 45° «es un rombo, no un cuadrado».',
              'Está en el nivel de visualización.'],
        'res': 'Se trabajan las propiedades: lados iguales y ángulos rectos.',
        'narra': 'Si un estudiante dice que un cuadrado girado ya no es cuadrado sino rombo, está en el nivel de visualización. '
                 'Hay que llevarlo a analizar propiedades: cuatro lados iguales y cuatro ángulos rectos, sin importar la posición.'},
       {'q': '¿Qué actividad ayuda a un estudiante a pasar del nivel de visualización al de análisis?',
        'o': ['Memorizar los nombres de los polígonos.',
              'Doblar, medir y comparar figuras para descubrir sus propiedades.',
              'Copiar las definiciones del libro.',
              'Colorear figuras en una ficha.'],
        'r': 1,
        'e': 'Manipular y medir permite descubrir propiedades, que es lo propio del nivel de análisis.'},
       {'t': 'Recursos útiles', 'icono': 'banco-c-mat-regla',
        'p': ['Geoplano, tangram y plegado de papel.', 'Software de geometría dinámica.', 'Transformaciones: traslación, rotación, reflexión.'],
        'narra': 'Algunos recursos útiles son el geoplano, el tangram, el plegado de papel y el software de geometría dinámica, que '
                 'permite mover figuras y ver qué propiedades se mantienen. También las transformaciones: traslación, rotación y reflexión.'},
       {'q': 'Con un software de geometría dinámica, los estudiantes mueven los vértices de un triángulo y observan que sus ángulos siempre suman 180°. ¿Qué favorece la actividad?',
        'o': ['Memorizar una fórmula.', 'Conjeturar una propiedad a partir de muchos casos.',
              'Practicar el uso del transportador.', 'Dibujar triángulos más rápido.'],
        'r': 1,
        'e': 'Ver que la propiedad se mantiene en muchos casos lleva a formular una conjetura, que luego se puede justificar.'},
       {'p': ['Niveles de Van Hiele.', 'Manipular y medir para descubrir propiedades.', 'Geometría dinámica para conjeturar.'],
        'narra': 'Para recordar: tenga en cuenta los niveles de Van Hiele, haga que los estudiantes manipulen y midan, y use la '
                 'geometría dinámica para conjeturar. Ahora, haga el reto del tema.'}),

    _v('Didáctica del pensamiento métrico', 'Enseñar a medir', 'docente-rural',
       'Unidades no convencionales, convencionales y estimación',
       'Bienvenido. Medir es comparar con una unidad. Enseñarlo bien requiere un recorrido que empieza mucho antes del metro.',
       {'t': 'El recorrido', 'icono': 'banco-c-mat-regla',
        'p': ['Comparar directamente: más largo, más corto.', 'Medir con unidades no convencionales: pasos, cuartas.',
              'Llegar a la necesidad de una unidad común: el metro.'],
        'narra': 'El recorrido comienza comparando directamente qué es más largo o más corto; luego se mide con unidades no '
                 'convencionales, como pasos o cuartas; y de ahí surge la necesidad de una unidad común, como el metro.'},
       {'t': '¿Por qué una unidad común?',
        'p': ['Dos estudiantes miden el salón: uno da 12 pasos y otro 15.', 'El salón es el mismo.'],
        'res': 'Las unidades distintas dan resultados distintos: se necesita una unidad estándar.',
        'narra': 'Dos estudiantes miden el mismo salón con sus pasos: uno da doce y el otro quince. El salón no cambió. Esa '
                 'diferencia muestra por qué se necesita una unidad estándar.'},
       {'q': 'Antes de introducir el metro, un docente pide medir la mesa con lápices, cuartas y clips. ¿Qué busca?',
        'o': ['Perder tiempo antes del tema principal.',
              'Que comprendan qué es medir y la necesidad de una unidad común.',
              'Que memoricen las equivalencias.',
              'Evitar el uso de la regla.'],
        'r': 1,
        'e': 'Medir con unidades no convencionales construye el sentido de la medida y muestra por qué se necesita una unidad estándar.'},
       {'t': 'Estimar y conservar', 'icono': 'banco-c-mat-calculadora',
        'p': ['Estimar antes de medir y comparar.', 'Conservación: la cantidad no cambia si cambia la forma.',
              'Diferenciar perímetro y área.'],
        'narra': 'También se trabaja la estimación, antes de medir; la conservación, es decir, entender que la cantidad no cambia '
                 'aunque cambie la forma; y la diferencia entre perímetro y área.'},
       {'q': 'Un estudiante cree que dos figuras con el mismo perímetro tienen la misma área. ¿Qué actividad ayuda?',
        'o': ['Explicarle la definición de área.',
              'Armar con una cuerda de 24 cm rectángulos distintos y comparar sus áreas en papel cuadriculado.',
              'Ponerle ejercicios de fórmulas.',
              'Decirle que eso solo pasa con los cuadrados.'],
        'r': 1,
        'e': 'Con el mismo perímetro se forman rectángulos de 1 × 11, 3 × 9 o 6 × 6, con áreas de 11, 27 y 36. La experiencia '
             'muestra la diferencia.'},
       {'p': ['De lo no convencional a lo estándar.', 'Estimar antes de medir.', 'Perímetro y área no son lo mismo.'],
        'narra': 'Para recordar: vaya de las unidades no convencionales a las estándar, estime antes de medir y diferencie perímetro '
                 'y área. Ahora, haga el reto del tema.'}),

    _v('Didáctica del pensamiento aleatorio', 'Enseñar estadística y probabilidad', 'coordinador',
       'Preguntas, datos reales y experimentos',
       'Hola. El pensamiento aleatorio se aprende investigando: haciendo preguntas, recogiendo datos y sacando conclusiones.',
       {'t': 'El ciclo investigativo', 'icono': 'banco-c-mat-grafica',
        'p': ['Plantear una pregunta.', 'Planear y recoger los datos.', 'Organizar y representar.',
              'Analizar y concluir.'],
        'narra': 'Una forma de enseñarlo es con el ciclo investigativo: plantear una pregunta, planear y recoger los datos, '
                 'organizarlos y representarlos, y finalmente analizarlos y sacar conclusiones.'},
       {'t': 'Una pregunta del curso',
        'p': ['¿Cuánto tiempo tardamos en llegar al colegio?', 'Cada uno registra su tiempo una semana.',
              'Se hace una tabla, un gráfico y se calcula la mediana.'],
        'res': 'Los datos tienen sentido para los estudiantes.',
        'narra': 'Por ejemplo: ¿cuánto tardamos en llegar al colegio? Cada estudiante registra su tiempo durante una semana; luego '
                 'se hace una tabla, un gráfico y se calcula la mediana. Los datos tienen sentido porque son suyos.'},
       {'q': '¿Qué actividad es más coherente con el desarrollo del pensamiento aleatorio?',
        'o': ['Copiar la definición de media, mediana y moda.',
              'Que los estudiantes formulen una pregunta, recojan datos reales y los analicen.',
              'Resolver ejercicios del libro con datos inventados.',
              'Memorizar los tipos de gráficos.'],
        'r': 1,
        'e': 'Trabajar con preguntas y datos propios da sentido a la estadística y desarrolla todo el ciclo investigativo.'},
       {'t': 'Probabilidad con experimentos', 'icono': 'banco-c-mat-cubo',
        'p': ['Lanzar dados o monedas muchas veces.', 'Comparar la frecuencia observada con la esperada.',
              'Con más repeticiones, se acercan.'],
        'narra': 'En probabilidad, los experimentos ayudan mucho: lanzar dados o monedas muchas veces y comparar la frecuencia '
                 'observada con la esperada. Con más repeticiones, las dos se acercan.'},
       {'q': 'Un grupo lanza una moneda 10 veces y obtiene 7 caras. Un estudiante concluye que la moneda está cargada. ¿Qué hace el docente?',
        'o': ['Darle la razón, porque 7 es mucho más que 5.',
              'Proponer repetir el experimento muchas más veces y comparar los resultados del grupo.',
              'Explicar que la probabilidad no sirve para nada.',
              'Cambiar la moneda y no discutir el tema.'],
        'r': 1,
        'e': 'Con pocas repeticiones hay mucha variación. Aumentar las repeticiones muestra cómo la frecuencia se acerca a la probabilidad.'},
       {'p': ['Pregunta, datos, representación, conclusión.', 'Datos reales y cercanos.', 'Experimentos con muchas repeticiones.'],
        'narra': 'Para recordar: pregunta, datos, representación y conclusión; datos reales y cercanos; y experimentos con muchas '
                 'repeticiones. Ahora, haga el reto del tema.'}),

    _v('Didáctica del pensamiento variacional', 'Enseñar patrones, variación y álgebra', 'docente-matematicas',
       'De los patrones a la generalización',
       'Bienvenido. El pensamiento variacional prepara el álgebra: reconocer cómo cambia una cantidad respecto a otra.',
       {'t': 'Un camino hacia el álgebra', 'icono': 'banco-c-mat-grafica',
        'p': ['Reconocer y continuar patrones.', 'Organizar en tablas y gráficas.',
              'Generalizar con palabras y luego con símbolos.'],
        'narra': 'Un camino hacia el álgebra es: reconocer y continuar patrones, organizarlos en tablas y gráficas, y luego '
                 'generalizar, primero con palabras y después con símbolos.'},
       {'t': 'Figuras con palillos',
        'p': ['1 cuadrado: 4 palillos. 2 cuadrados en fila: 7. 3 cuadrados: 10.', '¿Y con 50 cuadrados?'],
        'res': 'Palillos = 3n + 1. Con 50 cuadrados: 151.',
        'narra': 'Un ejemplo clásico: con palillos, un cuadrado necesita cuatro, dos cuadrados en fila siete, y tres cuadrados '
                 'diez. ¿Cuántos para cincuenta? Los estudiantes descubren que cada cuadrado nuevo agrega tres: tres ene más uno. '
                 'Para cincuenta, ciento cincuenta y uno.'},
       {'q': 'En la secuencia 5, 9, 13, 17, …, ¿qué expresión da el término n?',
        'o': ['n + 4', '4n + 1', '5n', '4n + 5'],
        'r': 1,
        'e': 'La diferencia es 4, así que el término es 4n + algo. Con n = 1 debe dar 5: 4 × 1 + 1 = 5.'},
       {'t': 'Varias representaciones', 'icono': 'banco-c-len-cuaderno',
        'p': ['Situación, tabla, gráfica y expresión dicen lo mismo.', 'Pasar de una a otra profundiza la comprensión.',
              'Evitar empezar por las reglas de manipulación simbólica.'],
        'narra': 'Una misma relación se puede ver como situación, tabla, gráfica o expresión. Pasar de una a otra profundiza la '
                 'comprensión. Por eso conviene no empezar el álgebra por las reglas para manipular símbolos.'},
       {'q': '¿Qué actividad desarrolla mejor el pensamiento variacional en grado sexto?',
        'o': ['Simplificar expresiones algebraicas sin contexto.',
              'Analizar cómo cambia el costo de un paseo según el número de estudiantes con tabla y gráfica.',
              'Memorizar los productos notables.',
              'Resolver ecuaciones de segundo grado.'],
        'r': 1,
        'e': 'Analizar cómo una cantidad cambia con otra en una situación real, con varias representaciones, es la esencia del '
             'pensamiento variacional.'},
       {'p': ['Patrones, tablas y gráficas.', 'Generalizar con palabras y luego con símbolos.', 'Varias representaciones.'],
        'narra': 'Para recordar: patrones, tablas y gráficas; generalizar primero con palabras y luego con símbolos; y trabajar '
                 'varias representaciones. Ahora, haga el reto del tema.'}),
]
