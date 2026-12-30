"""Mi camino al saber: ideas clave de cada temática (lo que conviene saber antes de practicar).

Texto propio de mcolegio, escrito para estudiantes. En matemáticas y ciencias hay una versión para primaria
(1.° a 5.°) y otra para secundaria (6.° a 9.°); 10.° y 11.° tienen temáticas propias.
"""

PRIMARIA = {'e12', 'e3', 'e5'}

TEMATICAS = {
    # ------------------------------------------------------------------ Lectura
    ('lectura', 'Textos narrativos'): {'todos': [
        'Cuentan una historia: personajes, lugar, tiempo y una serie de hechos.',
        'Casi siempre tienen inicio (se presenta la situación), nudo (aparece un problema) y desenlace (se resuelve).',
        'El narrador puede ser un personaje (yo) o alguien que cuenta desde afuera (él, ella).',
        'Fíjate en lo que sienten los personajes y por qué actúan como actúan.',
    ]},
    ('lectura', 'Textos informativos'): {'todos': [
        'Explican un tema con datos y hechos: noticias, artículos, textos de enciclopedia, infografías.',
        'Suelen tener un título, una idea general y párrafos con detalles o ejemplos.',
        'Los subtítulos, las imágenes y las tablas también dan información: léelos.',
        'Distingue los datos (se pueden comprobar) de las opiniones (lo que alguien piensa).',
    ]},
    ('lectura', 'Textos de la vida diaria'): {'todos': [
        'Avisos, recetas, instructivos, cartas, invitaciones, horarios, mensajes y etiquetas.',
        'Cada uno tiene un propósito práctico: informar, invitar, explicar cómo se hace algo, pedir.',
        'En un instructivo o una receta importa el orden de los pasos.',
        'Pregunta siempre quién lo escribió, para quién y para qué.',
    ]},
    ('lectura', 'Textos literarios'): {'todos': [
        'Cuentos, fábulas, mitos, leyendas, poemas, fragmentos de novela y obras de teatro.',
        'Usan el lenguaje con fines estéticos: comparaciones, metáforas, personificaciones.',
        'En un poema, fíjate en las imágenes y en lo que transmiten, no solo en lo literal.',
        'Una fábula deja una enseñanza (moraleja); un mito explica el origen de algo.',
    ]},
    ('lectura', 'Textos argumentativos'): {'todos': [
        'Defienden una opinión (tesis) con razones (argumentos): columnas, cartas de opinión, ensayos, debates.',
        'Los argumentos pueden ser datos, ejemplos, opiniones de expertos o comparaciones.',
        'Los conectores ayudan a seguir el razonamiento: porque, por tanto, sin embargo, aunque.',
        'A veces el autor presenta una opinión contraria para rebatirla: no la confundas con su tesis.',
    ]},
    # ------------------------------------------------------------------ Matemáticas (1.° a 9.°)
    ('matematicas', 'Numérico-variacional'): {
        'primaria': [
            'Números naturales: leer, escribir, comparar y ordenar; el valor de cada cifra según su posición.',
            'Suma, resta, multiplicación y división en problemas de la vida diaria; cuándo usar cada una.',
            'Fracciones sencillas: partes de un todo (1/2, 1/4, 3/4) y comparación de fracciones.',
            'Patrones y secuencias: descubrir la regla (sumar 3, multiplicar por 2) y continuarla.',
        ],
        'secundaria': [
            'Enteros, fracciones, decimales y porcentajes; operaciones y orden en la recta numérica.',
            'Proporcionalidad directa e inversa y regla de tres; razones y escalas.',
            'Expresiones algebraicas y ecuaciones de primer grado; despejar y comprobar.',
            'Variación: cómo cambia una cantidad cuando cambia otra (tablas y gráficas lineales).',
        ],
    },
    ('matematicas', 'Geométrico-métrico'): {
        'primaria': [
            'Figuras planas (triángulo, cuadrado, rectángulo, círculo) y cuerpos (cubo, cilindro, esfera, pirámide).',
            'Perímetro: el borde (se suma). Área: lo de adentro (se cuentan cuadritos o se multiplica largo × ancho).',
            'Medidas de longitud, peso, capacidad y tiempo; usar la unidad adecuada.',
            'Ubicación: arriba, abajo, izquierda, derecha; recorridos en una cuadrícula.',
        ],
        'secundaria': [
            'Ángulos y triángulos: los ángulos de un triángulo suman 180°; teorema de Pitágoras.',
            'Áreas de polígonos y círculos; volúmenes de prismas y cilindros.',
            'Conversión de unidades (m, cm, km; m², cm²) y escalas en mapas y planos.',
            'Transformaciones: traslación, rotación, reflexión y ampliación de figuras.',
        ],
    },
    ('matematicas', 'Aleatorio'): {
        'primaria': [
            'Organizar datos en tablas de conteo, pictogramas y gráficas de barras.',
            'Leer una gráfica: qué representa cada barra y comparar cuál es mayor o menor.',
            'La moda: el dato que más se repite.',
            'Posible, imposible y seguro: qué tan probable es que algo pase.',
        ],
        'secundaria': [
            'Media, mediana y moda; rango como medida de dispersión.',
            'Gráficas de barras, circulares, de línea e histogramas: cuál usar y cómo leerlas.',
            'Probabilidad: casos favorables entre casos posibles, cuando todos son igual de probables.',
            'Conteo con diagramas de árbol y principio de multiplicación.',
        ],
    },
    # ------------------------------------------------------------------ Matemáticas (10.° y 11.°)
    ('matematicas', 'Álgebra y cálculo'): {'todos': [
        'Funciones lineales (pendiente y corte), cuadráticas (vértice) y exponenciales (crecimiento por un factor).',
        'Ecuaciones y sistemas de ecuaciones; desigualdades.',
        'Interpretar tasas de cambio: cuánto cambia y por cada unidad de x.',
        'Porcentajes sucesivos, interés y crecimiento: se multiplican, no se suman.',
    ]},
    ('matematicas', 'Estadística'): {'todos': [
        'Medidas de tendencia central (media, mediana, moda) y de dispersión (rango, desviación).',
        'Lectura crítica de gráficas: escalas, ejes que no empiezan en cero, muestras pequeñas.',
        'Probabilidad simple y condicional; tablas de doble entrada.',
        'Conteo: permutaciones (importa el orden) y combinaciones (no importa).',
    ]},
    ('matematicas', 'Geometría'): {'todos': [
        'Semejanza y proporcionalidad; teorema de Pitágoras y razones trigonométricas.',
        'Áreas y volúmenes de figuras y cuerpos compuestos.',
        'Plano cartesiano: distancia, punto medio y rectas.',
        'Si el lado se multiplica por k, el área por k² y el volumen por k³.',
    ]},
    # ------------------------------------------------------------------ Ciencias (5.° a 9.°)
    ('ciencias', 'Entorno vivo'): {
        'primaria': [
            'Los seres vivos nacen, crecen, se reproducen y mueren; necesitan alimento, agua y aire.',
            'Las plantas fabrican su alimento con la luz del sol (fotosíntesis).',
            'Cadenas alimentarias: productores, consumidores y descomponedores.',
            'El cuerpo humano: sistemas digestivo, respiratorio y circulatorio, y hábitos saludables.',
        ],
        'secundaria': [
            'La célula como unidad de los seres vivos; diferencias entre célula animal y vegetal.',
            'Funciones vitales: nutrición, respiración, circulación, excreción y reproducción.',
            'Ecosistemas: relaciones entre organismos, flujo de energía y ciclos de la materia.',
            'Herencia y adaptación: los rasgos se heredan y las poblaciones cambian con el ambiente.',
        ],
    },
    ('ciencias', 'Entorno físico'): {
        'primaria': [
            'Estados de la materia (sólido, líquido, gaseoso) y cambios con el calor: fusión, evaporación.',
            'Mezclas y cómo separarlas (filtrar, tamizar, evaporar).',
            'Fuerzas que empujan o halan; la gravedad hace caer los objetos.',
            'La luz, el sonido y la electricidad en la vida diaria.',
        ],
        'secundaria': [
            'Propiedades de la materia: masa, volumen y densidad; sustancias puras y mezclas.',
            'Cambios físicos y químicos; reacciones sencillas y conservación de la masa.',
            'Movimiento, fuerza y energía: velocidad, rozamiento, transformaciones de la energía.',
            'Ondas, calor y electricidad: conducción, circuitos y temperatura.',
        ],
    },
    ('ciencias', 'Ciencia, tecnología y sociedad'): {
        'primaria': [
            'Los inventos y la tecnología cambian la forma de vivir: beneficios y riesgos.',
            'Cuidar el ambiente: ahorrar agua y energía, reciclar, no contaminar.',
            'La ciencia responde preguntas observando y haciendo experimentos.',
        ],
        'secundaria': [
            'Efectos de la tecnología en la salud, el ambiente y la sociedad.',
            'Recursos naturales renovables y no renovables; contaminación y cambio climático.',
            'Decisiones informadas: evaluar evidencias antes de aceptar una afirmación.',
        ],
    },
    # ------------------------------------------------------------------ Ciencias (10.° y 11.°)
    ('ciencias', 'Biología'): {'todos': [
        'Célula, genética (ADN, herencia) y evolución por selección natural.',
        'Fisiología humana y de otros organismos: sistemas y homeostasis.',
        'Ecología: poblaciones, comunidades, flujo de energía y ciclos biogeoquímicos.',
    ]},
    ('ciencias', 'Física'): {'todos': [
        'Cinemática y dinámica: velocidad, aceleración, leyes de Newton.',
        'Energía: cinética, potencial y su conservación; trabajo y potencia.',
        'Ondas, luz, calor y electricidad: circuitos y ley de Ohm.',
    ]},
    ('ciencias', 'Química'): {'todos': [
        'Estructura de la materia: átomos, tabla periódica y enlaces.',
        'Reacciones químicas, balanceo y conservación de la masa.',
        'Soluciones, concentración, ácidos y bases (pH) y propiedades de los gases.',
    ]},
    # ------------------------------------------------------------------ Competencias ciudadanas (5.° a 9.°)
    ('ciudadanas', 'Convivencia y paz'): {'todos': [
        'Los conflictos son normales; lo importante es resolverlos sin violencia, con diálogo.',
        'Mecanismos para resolver conflictos: diálogo, negociación, mediación, conciliación.',
        'Empatía: ponerse en el lugar del otro y reconocer sus emociones.',
        'El acoso escolar no es un juego: se informa y se pide ayuda.',
    ]},
    ('ciudadanas', 'Participación y democracia'): {'todos': [
        'En el colegio: gobierno escolar, personero, representante de curso y consejo estudiantil.',
        'En el país: Constitución de 1991, ramas del poder (legislativa, ejecutiva y judicial) y elecciones.',
        'Mecanismos de participación y protección: voto, derecho de petición, acción de tutela.',
        'Las decisiones colectivas se toman con reglas claras y respetando a las minorías.',
    ]},
    ('ciudadanas', 'Pluralidad e identidad'): {'todos': [
        'Colombia es un país diverso: pueblos indígenas, comunidades afrodescendientes, raizales, rom y campesinas.',
        'Todas las personas tienen la misma dignidad y los mismos derechos, sin discriminación.',
        'Reconocer los prejuicios y los estereotipos ayuda a evitarlos.',
        'La diferencia enriquece: cada cultura aporta formas de ver el mundo.',
    ]},
    # ------------------------------------------------------------------ Sociales y ciudadanas (10.° y 11.°)
    ('sociales', 'Historia y memoria'): {'todos': [
        'Procesos de la historia de Colombia y del mundo: causas, actores y consecuencias.',
        'Ubicar hechos en el tiempo (antes, después, simultáneo) y en el espacio.',
        'La memoria histórica reconoce a las víctimas y ayuda a no repetir la violencia.',
        'Una fuente histórica tiene autor, época y propósito: léela con eso en mente.',
    ]},
    ('sociales', 'Estado, Constitución y ciudadanía'): {'todos': [
        'La Constitución de 1991: Estado social de derecho, derechos fundamentales y su protección.',
        'Ramas del poder público, organismos de control y organización electoral.',
        'Mecanismos de participación ciudadana y de protección de derechos (tutela, acción popular).',
        'Separación de poderes y pesos y contrapesos: ninguna rama concentra todo el poder.',
    ]},
    ('sociales', 'Economía, ambiente y territorio'): {'todos': [
        'Conceptos básicos: oferta, demanda, precios, empleo, inflación, impuestos.',
        'Relación entre actividades económicas y ambiente: recursos, contaminación, conflictos por el uso del suelo.',
        'Regiones de Colombia: relieve, clima, recursos y formas de vida.',
        'Las decisiones económicas tienen efectos sociales y ambientales: piensa en quién gana y quién pierde.',
    ]},
}


def ideas(area, tema, etapa):
    """Las ideas clave de una temática para la etapa (primaria o secundaria cuando hay dos versiones)."""
    t = TEMATICAS.get((area, tema))
    if not t:
        return []
    if 'todos' in t:
        return t['todos']
    return t['primaria' if etapa in PRIMARIA else 'secundaria']
