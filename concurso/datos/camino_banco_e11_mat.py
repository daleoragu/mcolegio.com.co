"""Mi camino al saber · Saber 11 · Matemáticas: banco ampliado (lote b).

Preguntas propias de mcolegio. Siguen la estructura pública de la guía del Icfes (competencias: interpretación y
representación, formulación y ejecución, argumentación; contenidos: estadística, geometría, álgebra y cálculo), pero
ninguna es copia ni adaptación de una pregunta oficial.

Cada competencia tiene 30 preguntas: 10 por temática. Cada pregunta trae pistas (como en Khan Academy) y, cuando la
situación lo pide, una gráfica o una tabla que se dibuja en el navegador.
Las opciones se escriben con la correcta de primera; `_q` la ubica en una posición distinta en cada pregunta.
"""

I, F, A = 'Interpretación y representación', 'Formulación y ejecución', 'Argumentación'
EST, ALG, GEO = 'Estadística', 'Álgebra y cálculo', 'Geometría'

_LISTA = []


def _q(comp, tema, ctx, enun, ops, expl, pistas, graf=None):
    pos = (len(_LISTA) * 3 + 1) % 4
    ops = list(ops)
    correcta = ops.pop(0)
    ops.insert(pos, correcta)
    _LISTA.append({'comp': comp, 'tema': tema, 'ctx': ctx, 'enun': enun, 'ops': ops, 'ok': pos, 'expl': expl,
                   'pistas': pistas, 'graf': graf})


def _barras(titulo, x, y, ejeY='', valores=False, unidad='', series=None):
    g = {'tipo': 'barras', 'titulo': titulo, 'x': x, 'ejeY': ejeY, 'valores': valores, 'unidad': unidad}
    if series:
        g['series'] = series
    else:
        g['y'] = y
    return g


def _linea(titulo, x, y, ejeX='', ejeY='', valores=False, unidad=''):
    return {'tipo': 'linea', 'titulo': titulo, 'x': x, 'y': y, 'ejeX': ejeX, 'ejeY': ejeY, 'valores': valores, 'unidad': unidad}


def _tabla(titulo, cols, filas):
    return {'tipo': 'tabla', 'titulo': titulo, 'cols': cols, 'filas': filas}


def _puntos(titulo, pts, ejeX='', ejeY=''):
    return {'tipo': 'puntos', 'titulo': titulo, 'pts': pts, 'ejeX': ejeX, 'ejeY': ejeY}


# ------------------------------------------------------------------ Interpretación y representación · Estadística
_q(I, EST, 'Se preguntó a los 40 estudiantes de un curso cuál es su deporte favorito. La gráfica muestra los resultados.',
   '¿Qué porcentaje del curso prefiere el fútbol?', ['45 %', '18 %', '40 %', '55 %'],
   'El fútbol tiene 18 de 40 estudiantes: 18 ÷ 40 = 0,45, es decir, 45 %.',
   ['Lee la altura de la barra del fútbol y compárala con el total del curso.', 'Divide los de fútbol entre 40 y multiplica por 100.'],
   _barras('Deporte favorito', ['Fútbol', 'Baloncesto', 'Voleibol', 'Natación'], [18, 9, 6, 7], 'Estudiantes', True))
_q(I, EST, 'La gráfica muestra la temperatura en un municipio a distintas horas de un día.',
   '¿Entre qué horas aumentó más la temperatura?',
   ['Entre las 9 y las 12', 'Entre las 6 y las 9', 'Entre las 12 y las 15', 'Entre las 15 y las 18'],
   'De 9 a 12 h subió de 13 °C a 19 °C (6 grados); de 6 a 9 h subió 5 grados y después bajó.',
   ['Calcula cuánto cambia la temperatura en cada intervalo de tres horas.', 'El tramo más inclinado hacia arriba es el de mayor aumento.'],
   _linea('Temperatura durante el día', ['6 h', '9 h', '12 h', '15 h', '18 h', '21 h'], [8, 13, 19, 18, 14, 10], 'Hora', '°C', True))
_q(I, EST, 'La tabla muestra las notas de Camila en las cinco evaluaciones del periodo.',
   '¿Cuál es la mediana de sus notas?', ['4,0', '3,8', '3,5', '4,5'],
   'Ordenadas: 3,0; 3,5; 4,0; 4,0; 4,5. La del centro es 4,0. (3,8 es el promedio, no la mediana).',
   ['La mediana es el dato que queda en el centro cuando los datos están ordenados.', 'Ordena de menor a mayor: 3,0; 3,5; … ¿cuál queda en la posición 3?'],
   _tabla('Notas de Camila', ['Evaluación', 'Nota'], [['1', '3,5'], ['2', '4,0'], ['3', '4,5'], ['4', '3,0'], ['5', '4,0']]))
_q(I, EST, 'Una familia tiene ingresos de $2.000.000 al mes. La gráfica muestra qué porcentaje de ese dinero va a cada gasto.',
   '¿Cuánto dinero gasta la familia en transporte?', ['$300.000', '$150.000', '$600.000', '$200.000'],
   'Transporte es el 15 %: 0,15 × 2.000.000 = 300.000.',
   ['Busca el porcentaje del transporte en la gráfica.', 'El 10 % de $2.000.000 es $200.000; el 5 % es la mitad de eso.'],
   _barras('Distribución del gasto mensual', ['Alimentos', 'Arriendo', 'Transporte', 'Otros'], [40, 30, 15, 15], 'Porcentaje', True, ' %'))
_q(I, EST, 'Dos heladerías, A y B, registraron cuántos helados vendieron en cuatro meses.',
   '¿En qué mes fue mayor la diferencia entre las ventas de las dos heladerías?', ['Abril', 'Enero', 'Febrero', 'Marzo'],
   'Diferencias: enero 20, febrero 10, marzo 10 y abril 40. La mayor está en abril.',
   ['Para cada mes, resta las ventas de una heladería menos las de la otra.', 'Mira en qué mes las dos barras están más separadas.'],
   _barras('Helados vendidos', ['Enero', 'Febrero', 'Marzo', 'Abril'], None, 'Unidades', True,
           series=[{'nombre': 'Heladería A', 'v': [120, 140, 160, 150]}, {'nombre': 'Heladería B', 'v': [100, 150, 170, 190]}]))
_q(I, EST, 'Se preguntó a 30 estudiantes cuántos hermanos tienen. La tabla resume las respuestas.',
   '¿Cuántos estudiantes tienen al menos 2 hermanos?', ['13', '8', '5', '25'],
   '«Al menos 2» incluye 2, 3 y 4 hermanos: 8 + 4 + 1 = 13.',
   ['«Al menos 2» quiere decir 2 o más.', 'Suma las frecuencias de 2, 3 y 4 hermanos.'],
   _tabla('Número de hermanos', ['Hermanos', 'Estudiantes'], [['0', '5'], ['1', '12'], ['2', '8'], ['3', '4'], ['4', '1']]))
_q(I, EST, 'La gráfica relaciona las horas que estudiaron seis estudiantes para un examen con el puntaje que obtuvieron.',
   '¿Qué describe mejor la relación entre las dos variables?',
   ['A más horas de estudio, mayor puntaje', 'A más horas de estudio, menor puntaje', 'No hay ninguna relación', 'El puntaje no cambia'],
   'Los puntos suben de izquierda a derecha: cuando aumentan las horas, aumenta el puntaje (relación positiva).',
   ['Mira hacia dónde van los puntos cuando avanzas a la derecha.', 'Si los puntos suben, las dos variables aumentan juntas.'],
   _puntos('Horas de estudio y puntaje', [[1, 45], [2, 52], [3, 58], [4, 66], [5, 71], [6, 79]], 'Horas de estudio', 'Puntaje'))
_q(I, EST, 'La gráfica muestra la población de un municipio, en miles de habitantes, cada cinco años.',
   '¿En qué periodo creció más la población?', ['2005-2010', '2000-2005', '2010-2015', '2015-2020'],
   'Aumentos: 4, 5, 4 y 3 mil habitantes. El mayor (5 mil) fue entre 2005 y 2010.',
   ['Resta la población de cada año menos la del año anterior de la gráfica.', 'El tramo de la línea con más pendiente es el de mayor crecimiento.'],
   _linea('Población (miles de habitantes)', ['2000', '2005', '2010', '2015', '2020'], [20, 24, 29, 33, 36], 'Año', 'Miles', True))
_q(I, EST, 'En una encuesta, 300 personas dijeron cómo llegan a su trabajo.',
   '¿Qué fracción del total usa la bicicleta?', ['3/20', '1/4', '45/100', '1/5'],
   '45 de 300 = 45/300; al simplificar entre 15 queda 3/20.',
   ['La fracción es: personas en bicicleta sobre el total de encuestados.', 'Simplifica 45/300 dividiendo arriba y abajo por el mismo número.'],
   _barras('Medio de transporte', ['Bus', 'Bicicleta', 'A pie', 'Moto'], [120, 45, 75, 60], 'Personas', True))
_q(I, EST, 'Se lanzó un dado 60 veces y se anotó cuántas veces salió cada cara.',
   '¿Cuál es la frecuencia relativa de la cara 4?', ['0,2', '0,12', '0,4', '1/6'],
   'La cara 4 salió 12 de 60 veces: 12 ÷ 60 = 0,2. (1/6 es la probabilidad teórica, no lo observado).',
   ['Frecuencia relativa = veces que ocurrió ÷ total de lanzamientos.', 'Divide 12 entre 60.'],
   _tabla('Resultados de 60 lanzamientos', ['Cara', '1', '2', '3', '4', '5', '6'], [['Veces', '8', '10', '9', '12', '11', '10']]))

# ------------------------------------------------------------------ Interpretación y representación · Álgebra y cálculo
_q(I, ALG, 'La gráfica muestra la distancia que recorre un ciclista que va siempre a la misma velocidad.',
   '¿A qué velocidad va el ciclista?', ['15 km/h', '60 km/h', '30 km/h', '4 km/h'],
   'Cada hora avanza 15 km (por ejemplo, en 2 h recorre 30 km): su velocidad es 15 km/h.',
   ['La velocidad es la distancia que recorre en una hora.', 'Mira cuántos kilómetros lleva cuando pasa 1 hora.'],
   _linea('Distancia recorrida', ['0', '1', '2', '3', '4'], [0, 15, 30, 45, 60], 'Tiempo (h)', 'Distancia (km)', True))
_q(I, ALG, 'La tabla muestra algunos valores de x y de y.',
   '¿Qué expresión relaciona y con x?', ['y = 2x + 3', 'y = 3x + 2', 'y = x + 3', 'y = 2x'],
   'Cuando x = 0, y = 3, y cada vez que x aumenta 1, y aumenta 2: y = 2x + 3.',
   ['Fíjate cuánto vale y cuando x = 0.', 'Fíjate cuánto aumenta y cada vez que x aumenta 1.'],
   _tabla('Valores', ['x', '0', '1', '2', '3'], [['y', '3', '5', '7', '9']]))
_q(I, ALG, 'La gráfica muestra el costo mensual de un plan de celular según las gigas (GB) de datos que se usen.',
   '¿Qué representa el valor $20.000 en la gráfica?',
   ['El cargo fijo, aunque no use datos', 'El costo de cada GB', 'El costo de usar 4 GB', 'El ahorro del mes'],
   'Es el costo cuando se usan 0 GB: lo que se paga aunque no se usen datos. Cada GB suma $5.000.',
   ['Mira cuánto cuesta el plan cuando el uso de datos es 0.', 'El punto donde empieza la línea es lo que se paga sin usar nada.'],
   _linea('Costo del plan', ['0', '1', '2', '3', '4'], [20000, 25000, 30000, 35000, 40000], 'Datos usados (GB)', 'Costo ($)'))
_q(I, ALG, 'En un laboratorio se contaron las bacterias de un cultivo cada hora.',
   'Si el patrón continúa, ¿cuántas bacterias habrá a las 5 horas?', ['3.200', '1.600', '1.200', '6.400'],
   'Cada hora la cantidad se duplica: 800 → 1.600 (4 h) → 3.200 (5 h).',
   ['Compara cada valor con el anterior: ¿se suma lo mismo o se multiplica por lo mismo?', 'Cada hora se multiplica por 2. Continúa desde 800.'],
   _tabla('Bacterias en el cultivo', ['Hora', '0', '1', '2', '3'], [['Bacterias', '100', '200', '400', '800']]))
_q(I, ALG, 'La gráfica muestra la altura de un balón lanzado hacia arriba en cada segundo.',
   '¿En qué instante alcanza el balón su altura máxima?', ['2 s', '1 s', '4 s', '20 s'],
   'El punto más alto de la curva está en t = 2 s, cuando el balón llega a 20 m.',
   ['Busca el punto más alto de la gráfica.', 'La pregunta es por el tiempo (eje horizontal), no por la altura.'],
   _linea('Altura del balón', ['0', '1', '2', '3', '4'], [0, 15, 20, 15, 0], 'Tiempo (s)', 'Altura (m)', True))
_q(I, ALG, 'La tabla muestra cuántos días tardan distintos grupos de obreros, todos al mismo ritmo, en hacer una obra.',
   '¿Qué relación hay entre el número de obreros y los días?',
   ['Inversamente proporcional: el producto siempre es 24', 'Directamente proporcional', 'No hay ninguna relación', 'La suma siempre es 14'],
   '2 × 12 = 3 × 8 = 4 × 6 = 6 × 4 = 24: a más obreros, menos días, y el producto es constante.',
   ['Cuando aumentan los obreros, ¿los días aumentan o disminuyen?', 'Multiplica obreros por días en cada fila.'],
   _tabla('Obreros y días', ['Obreros', '2', '3', '4', '6'], [['Días', '12', '8', '6', '4']]))
_q(I, ALG, 'La gráfica muestra el agua que queda en un tanque que se vacía al mismo ritmo.',
   'Si sigue igual, ¿cuántos minutos tarda en vaciarse por completo desde el inicio?',
   ['6,25 minutos', '5 minutos', '8 minutos', '6 minutos'],
   'Pierde 80 L por minuto (500 → 420 → 340…). Para 500 L: 500 ÷ 80 = 6,25 minutos.',
   ['Calcula cuántos litros pierde en cada minuto.', 'Divide los litros iniciales entre los litros que pierde por minuto.'],
   _linea('Agua en el tanque', ['0', '1', '2', '3', '4', '5'], [500, 420, 340, 260, 180, 100], 'Tiempo (min)', 'Litros', True))
_q(I, ALG, 'Un taller calcula el costo de fabricar n camisetas con la expresión C(n) = 1.500n + 20.000.',
   '¿Qué representa el número 1.500?',
   ['El costo de cada camiseta adicional', 'El costo fijo del taller', 'El precio de venta', 'La ganancia por camiseta'],
   'Va multiplicado por n: cada camiseta más suma $1.500. Los $20.000 son el costo fijo.',
   ['¿Cuál de los dos números cambia el costo cuando cambia n?', 'El número que multiplica a n es lo que cuesta cada unidad.'])
_q(I, ALG, 'La gráfica muestra el precio de un producto en tres años.',
   '¿En qué porcentaje subió el precio de 2024 a 2025?', ['10 %', '4,6 %', '26,5 %', '15 %'],
   'Subió 4.600 sobre 46.000: 4.600 ÷ 46.000 = 0,10, es decir, 10 %. (De 2023 a 2024 subió 15 %).',
   ['Calcula cuánto subió en pesos entre 2024 y 2025.', 'Divide ese aumento entre el precio de 2024 (el anterior).'],
   _barras('Precio del producto', ['2023', '2024', '2025'], [40000, 46000, 50600], 'Pesos', True))
_q(I, ALG, 'En una casa de cambio, 1 dólar se vende a $4.000. La gráfica de pesos contra dólares es una recta que pasa por el origen.',
   '¿Cuántos dólares se reciben por $250.000?', ['62,5', '625', '100', '6,25'],
   'Cada dólar cuesta 4.000 pesos: 250.000 ÷ 4.000 = 62,5 dólares.',
   ['Si 1 dólar cuesta $4.000, ¿cuántas veces cabe $4.000 en $250.000?', 'Divide 250.000 entre 4.000.'])

# ------------------------------------------------------------------ Interpretación y representación · Geometría
_q(I, GEO, 'Un mapa tiene escala 1:50.000. Dos pueblos están a 3 cm en el mapa.',
   '¿A qué distancia real están?', ['1,5 km', '15 km', '150 m', '0,15 km'],
   '3 cm × 50.000 = 150.000 cm = 1.500 m = 1,5 km.',
   ['La escala dice que 1 cm del mapa equivale a 50.000 cm reales.', 'Multiplica y luego convierte: 100.000 cm = 1 km.'])
_q(I, GEO, 'En el plano cartesiano están los vértices de un triángulo: A(1, 2), B(5, 2) y C(5, 5).',
   '¿Cuál es el área del triángulo?', ['6 unidades²', '12 unidades²', '7 unidades²', '10 unidades²'],
   'Es un triángulo rectángulo en B: base AB = 4 y altura BC = 3. Área = 4 × 3 ÷ 2 = 6.',
   ['Mira las coordenadas: A y B tienen la misma y; B y C, la misma x.', 'Base = 5 − 1 y altura = 5 − 2. No olvides dividir entre 2.'],
   _puntos('Vértices del triángulo', [[1, 2], [5, 2], [5, 5]], 'x', 'y'))
_q(I, GEO, 'Un cubo de 3 cm de arista se pinta por fuera y luego se corta en cubitos de 1 cm de arista.',
   '¿Cuántos cubitos tienen exactamente dos caras pintadas?', ['12', '8', '6', '1'],
   'Los de dos caras están en las aristas, sin las esquinas: 1 por arista y el cubo tiene 12 aristas.',
   ['Las esquinas tienen tres caras pintadas; los del centro de cada cara, solo una.', '¿Cuántas aristas tiene un cubo y cuántos cubitos sin esquina hay en cada una?'])
_q(I, GEO, 'La tabla muestra las medidas de tres rectángulos semejantes.',
   'Si otro rectángulo semejante tiene 10 cm de ancho, ¿cuánto mide de largo?', ['15 cm', '14 cm', '12 cm', '20 cm'],
   'En todos, el largo es 1,5 veces el ancho (6/4 = 9/6 = 12/8). 10 × 1,5 = 15 cm.',
   ['Divide el largo entre el ancho en cada rectángulo.', 'Usa esa misma razón con un ancho de 10 cm.'],
   _tabla('Rectángulos semejantes', ['Ancho (cm)', 'Largo (cm)'], [['4', '6'], ['6', '9'], ['8', '12']]))
_q(I, GEO, 'En un reloj de manecillas, a las 3:00 las agujas forman un ángulo de 90°.',
   '¿Qué ángulo forman a las 4:00?', ['120°', '90°', '100°', '150°'],
   'Cada hora del reloj son 360° ÷ 12 = 30°. A las 4:00 hay 4 horas de separación: 4 × 30° = 120°.',
   ['¿Cuántos grados hay entre dos números seguidos del reloj?', 'Una vuelta completa son 360° y el reloj tiene 12 números.'])
_q(I, GEO, 'Un rectángulo tiene sus vértices en (0, 0), (6, 0), (6, 4) y (0, 4).',
   '¿Cuál es su perímetro?', ['20 unidades', '24 unidades', '10 unidades', '16 unidades'],
   'Mide 6 de largo y 4 de alto: 2 × 6 + 2 × 4 = 20. (24 es el área).',
   ['Calcula el largo y el alto con las coordenadas.', 'El perímetro es la suma de los cuatro lados.'],
   _puntos('Vértices del rectángulo', [[0, 0], [6, 0], [6, 4], [0, 4]], 'x', 'y'))
_q(I, GEO, 'Una escalera de 5 m está apoyada en una pared. Su base está a 3 m de la pared.',
   '¿A qué altura de la pared llega la escalera?', ['4 m', '2 m', '8 m', '√34 m'],
   'Pared, piso y escalera forman un triángulo rectángulo: altura² = 5² − 3² = 16, altura = 4 m.',
   ['La escalera es la hipotenusa del triángulo rectángulo.', 'Usa el teorema de Pitágoras: 5² = 3² + h².'])
_q(I, GEO, 'La caja A mide 10 cm × 10 cm × 10 cm y la caja B mide 20 cm × 10 cm × 5 cm.',
   '¿Cuál tiene mayor volumen?', ['Tienen el mismo volumen', 'La caja A', 'La caja B', 'No se puede saber'],
   'A: 10 × 10 × 10 = 1.000 cm³. B: 20 × 10 × 5 = 1.000 cm³. Son iguales.',
   ['El volumen de una caja es largo × ancho × alto.', 'Calcula los dos volúmenes antes de decidir.'])
_q(I, GEO, 'En un plano a escala 1:100, una habitación mide 4 cm por 3 cm.',
   '¿Cuál es el área real de la habitación?', ['12 m²', '1.200 m²', '0,12 m²', '120 m²'],
   'Cada cm del plano son 100 cm = 1 m: la habitación mide 4 m × 3 m = 12 m².',
   ['Primero convierte cada lado a su medida real.', 'Con 1:100, 1 cm del plano es 1 m real.'])
_q(I, GEO, 'Una rampa sube 1 m de altura por cada 12 m de recorrido horizontal.',
   '¿Cuál es su pendiente aproximada en porcentaje?', ['8,3 %', '12 %', '1,2 %', '83 %'],
   'Pendiente = subida ÷ recorrido = 1 ÷ 12 ≈ 0,083, es decir, cerca de 8,3 %.',
   ['La pendiente es lo que sube dividido entre lo que avanza horizontalmente.', 'Divide 1 entre 12 y multiplica por 100.'])

# ------------------------------------------------------------------ Formulación y ejecución · Estadística
_q(F, EST, 'Las notas de Mateo en cuatro evaluaciones son 3,2; 4,0; 4,6 y 3,8.',
   '¿Cuál es su promedio?', ['3,9', '4,0', '3,8', '15,6'],
   'Suma: 3,2 + 4,0 + 4,6 + 3,8 = 15,6. Promedio: 15,6 ÷ 4 = 3,9.',
   ['Suma las cuatro notas.', 'Divide la suma entre la cantidad de notas.'])
_q(F, EST, 'Mateo tiene notas de 3,2; 4,0; 4,6 y 3,8. Le falta una evaluación.',
   '¿Qué nota necesita en la quinta evaluación para que su promedio sea 4,0?', ['4,4', '4,0', '4,6', '3,9'],
   'Para promediar 4,0 en 5 notas, deben sumar 20. Ya tiene 15,6: le faltan 20 − 15,6 = 4,4.',
   ['Si el promedio de 5 notas es 4,0, ¿cuánto deben sumar las 5?', 'Resta lo que ya tiene (15,6) de ese total.'])
_q(F, EST, 'En una bolsa hay 5 balotas rojas, 3 azules y 2 verdes. Se saca una sin mirar.',
   '¿Cuál es la probabilidad de que sea azul?', ['3/10', '3/7', '1/3', '3/5'],
   'Hay 3 azules de 10 balotas en total: 3/10.',
   ['Cuenta todas las balotas de la bolsa.', 'Probabilidad = casos favorables ÷ casos posibles.'])
_q(F, EST, 'Se lanzan dos dados normales al mismo tiempo.',
   '¿Cuál es la probabilidad de que la suma sea 7?', ['1/6', '1/12', '7/36', '1/7'],
   'Hay 36 resultados posibles y 6 suman 7: (1,6), (2,5), (3,4), (4,3), (5,2), (6,1). 6/36 = 1/6.',
   ['Con dos dados hay 6 × 6 = 36 resultados posibles.', 'Escribe las parejas que suman 7, en los dos órdenes.'],
   _tabla('Sumas con dos dados (dado 1 en filas, dado 2 en columnas)', ['+', '1', '2', '3', '4', '5', '6'],
          [[str(a)] + [str(a + b) for b in range(1, 7)] for a in range(1, 7)]))
_q(F, EST, 'Juana quiere ordenar 4 libros distintos en un estante.',
   '¿De cuántas formas diferentes puede ordenarlos?', ['24', '16', '12', '4'],
   'Primer lugar: 4 opciones; segundo: 3; tercero: 2; cuarto: 1. 4 × 3 × 2 × 1 = 24.',
   ['Piensa cuántos libros puede poner en el primer lugar, luego en el segundo…', 'Multiplica 4 × 3 × 2 × 1.'])
_q(F, EST, 'Un profesor debe escoger 3 estudiantes de 6 para un comité. El orden no importa.',
   '¿Cuántos comités distintos puede formar?', ['20', '120', '18', '6'],
   'Combinaciones de 6 en 3: (6 × 5 × 4) ÷ (3 × 2 × 1) = 120 ÷ 6 = 20.',
   ['Si el orden importara serían 6 × 5 × 4 = 120.', 'Como el orden no importa, divide entre las 3 × 2 × 1 formas de ordenar a los 3.'])
_q(F, EST, 'En una encuesta a 250 personas, el 36 % dijo que prefiere ver noticias por internet.',
   '¿Cuántas personas prefieren las noticias por internet?', ['90', '36', '86', '214'],
   '36 % de 250 = 0,36 × 250 = 90.',
   ['El 10 % de 250 es 25.', 'Multiplica 250 por 0,36.'])
_q(F, EST, 'En un curso la nota final se calcula así: talleres 30 %, parcial 30 % y examen final 40 %. Sara sacó 4,0 en talleres, 3,0 en el parcial y 4,5 en el examen final.',
   '¿Cuál es su nota final?', ['3,9', '3,8', '4,0', '3,7'],
   '0,3 × 4,0 + 0,3 × 3,0 + 0,4 × 4,5 = 1,2 + 0,9 + 1,8 = 3,9.',
   ['Cada nota se multiplica por su porcentaje (escrito como decimal).', 'Suma los tres resultados: no se divide entre 3.'],
   _tabla('Nota final de Sara', ['Componente', 'Peso', 'Nota'], [['Talleres', '30 %', '4,0'], ['Parcial', '30 %', '3,0'], ['Examen final', '40 %', '4,5']]))
_q(F, EST, 'En una urna hay 3 balotas rojas y 2 blancas. Se sacan dos, una después de otra, sin devolver la primera.',
   '¿Cuál es la probabilidad de que las dos sean rojas?', ['3/10', '9/25', '3/5', '1/5'],
   'Primera roja: 3/5. Segunda roja (quedan 2 rojas de 4): 2/4. 3/5 × 2/4 = 6/20 = 3/10.',
   ['Después de sacar una roja, ¿cuántas rojas y cuántas balotas quedan?', 'Multiplica la probabilidad de la primera por la de la segunda.'])
_q(F, EST, 'La tabla muestra la temperatura máxima en un municipio durante cinco días.',
   '¿Cuál es el rango de las temperaturas?', ['9 °C', '20 °C', '16 °C', '6 °C'],
   'Rango = mayor − menor = 20 − 11 = 9 °C.',
   ['El rango mide qué tan separados están los datos.', 'Resta la temperatura menor de la mayor.'],
   _tabla('Temperatura máxima', ['Día', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie'], [['°C', '14', '18', '11', '20', '17']]))

# ------------------------------------------------------------------ Formulación y ejecución · Álgebra y cálculo
_q(F, ALG, 'Un número aumentado en su tercera parte da 48.',
   '¿Cuál es el número?', ['36', '16', '12', '44'],
   'x + x/3 = 48 → 4x/3 = 48 → x = 36. Comprobación: 36 + 12 = 48.',
   ['Llama x al número y escribe la ecuación: x + x/3 = 48.', 'Junta los términos: x + x/3 = 4x/3.'])
_q(F, ALG, 'En un teatro, la entrada de adulto cuesta $8.000 y la de niño $5.000. Se vendieron 20 entradas por $139.000.',
   '¿Cuántas entradas de niño se vendieron?', ['7', '13', '10', '6'],
   'a + n = 20 y 8.000a + 5.000n = 139.000. Al reemplazar n = 20 − a: 3.000a = 39.000, a = 13 y n = 7.',
   ['Escribe dos ecuaciones: una con la cantidad de entradas y otra con el dinero.', 'Despeja n = 20 − a y reemplázalo en la ecuación del dinero.'])
_q(F, ALG, 'Se prestan $2.000.000 con un interés simple del 1 % mensual durante 6 meses.',
   '¿Cuánto se paga de intereses?', ['$120.000', '$12.000', '$1.200.000', '$20.000'],
   'Cada mes: 1 % de 2.000.000 = 20.000. En 6 meses: 6 × 20.000 = 120.000.',
   ['Calcula primero el interés de un mes.', 'En el interés simple, cada mes se paga lo mismo.'])
_q(F, ALG, 'Se ahorran $1.000.000 al 10 % anual de interés compuesto.',
   '¿Cuánto dinero habrá al cabo de 2 años?', ['$1.210.000', '$1.200.000', '$1.100.000', '$1.221.000'],
   'Año 1: 1.000.000 × 1,1 = 1.100.000. Año 2: 1.100.000 × 1,1 = 1.210.000.',
   ['En el interés compuesto, el segundo año se calcula sobre el dinero que ya se tiene.', 'Multiplica por 1,1 dos veces.'])
_q(F, ALG, 'Un televisor cuesta $100.000. Primero le hacen un descuento del 20 % y luego, sobre el nuevo precio, otro del 10 %.',
   '¿Cuál es el precio final?', ['$72.000', '$70.000', '$30.000', '$78.000'],
   '100.000 × 0,8 = 80.000; 80.000 × 0,9 = 72.000. No es lo mismo que un 30 % de descuento.',
   ['Aplica el primer descuento y halla el nuevo precio.', 'El segundo descuento se calcula sobre $80.000, no sobre $100.000.'])
_q(F, ALG, 'La fórmula F = (9/5)C + 32 convierte grados Celsius (C) en grados Fahrenheit (F).',
   '¿Cuántos grados Celsius son 77 °F?', ['25 °C', '45 °C', '35 °C', '81 °C'],
   '77 = (9/5)C + 32 → 45 = (9/5)C → C = 45 × 5/9 = 25 °C.',
   ['Reemplaza F por 77 y despeja C.', 'Primero resta 32 y después multiplica por 5/9.'])
_q(F, ALG, 'Un tanque tiene 800 litros de agua y pierde 25 litros cada hora.',
   '¿Después de cuántas horas tendrá 300 litros?', ['20', '12', '32', '28'],
   'Debe perder 800 − 300 = 500 litros. 500 ÷ 25 = 20 horas.',
   ['¿Cuántos litros debe perder para quedar con 300?', 'Divide esos litros entre lo que pierde por hora.'])
_q(F, ALG, 'Un lote rectangular tiene 48 m² de área y su largo mide 2 m más que su ancho.',
   '¿Cuánto mide el ancho?', ['6 m', '8 m', '4 m', '12 m'],
   'x(x + 2) = 48 → x² + 2x − 48 = 0 → (x + 8)(x − 6) = 0. El ancho es 6 m (el largo, 8 m).',
   ['Si el ancho es x, el largo es x + 2 y el área es x(x + 2).', 'Busca dos números seguidos de 2 en 2 cuyo producto sea 48.'])
_q(F, ALG, 'Un carro de $60.000.000 pierde el 20 % de su valor cada año.',
   '¿Cuánto vale después de 2 años?', ['$38.400.000', '$36.000.000', '$48.000.000', '$24.000.000'],
   'Cada año queda el 80 %: 60.000.000 × 0,8 × 0,8 = 38.400.000.',
   ['Si pierde el 20 %, conserva el 80 % de su valor.', 'Multiplica por 0,8 una vez por cada año.'])
_q(F, ALG, 'Tres kilogramos de café cuestan $54.000.',
   '¿Cuánto cuestan 5 kilogramos del mismo café?', ['$90.000', '$270.000', '$72.000', '$108.000'],
   'Un kilogramo cuesta 54.000 ÷ 3 = 18.000. Cinco kilogramos: 5 × 18.000 = 90.000.',
   ['Halla primero el precio de un kilogramo.', 'Multiplica ese precio por 5.'])

# ------------------------------------------------------------------ Formulación y ejecución · Geometría
_q(F, GEO, 'Un plato circular tiene 5 cm de radio. Use π ≈ 3,14.',
   '¿Cuál es el área del plato?', ['78,5 cm²', '31,4 cm²', '15,7 cm²', '157 cm²'],
   'A = π r² = 3,14 × 25 = 78,5 cm². (31,4 cm es la longitud de la circunferencia).',
   ['El área del círculo es π × r².', 'Primero eleva el radio al cuadrado: 5² = 25.'])
_q(F, GEO, 'Se quiere enchapar un piso de 4 m × 3 m con baldosas cuadradas de 50 cm de lado.',
   '¿Cuántas baldosas se necesitan?', ['48', '24', '12', '96'],
   'Por el largo caben 4 ÷ 0,5 = 8 y por el ancho 3 ÷ 0,5 = 6: 8 × 6 = 48 baldosas.',
   ['Convierte 50 cm a metros.', 'Cuenta cuántas baldosas caben a lo largo y cuántas a lo ancho.'])
_q(F, GEO, 'Un terreno rectangular mide 25 m por 18 m y se va a cercar con 3 vueltas de alambre.',
   '¿Cuántos metros de alambre se necesitan?', ['258 m', '86 m', '450 m', '172 m'],
   'Perímetro: 2 × 25 + 2 × 18 = 86 m. Tres vueltas: 3 × 86 = 258 m.',
   ['Calcula el perímetro del terreno.', 'Multiplica por el número de vueltas.'])
_q(F, GEO, 'Un tanque tiene forma de cubo de 2 m de arista. (1 m³ = 1.000 litros).',
   '¿Cuántos litros le caben?', ['8.000 L', '800 L', '6.000 L', '80.000 L'],
   'Volumen: 2 × 2 × 2 = 8 m³ = 8.000 litros.',
   ['El volumen de un cubo es arista × arista × arista.', 'Convierte los metros cúbicos a litros.'])
_q(F, GEO, 'Una pantalla rectangular mide 16 pulgadas de ancho y 12 de alto.',
   '¿Cuánto mide su diagonal?', ['20 pulgadas', '28 pulgadas', '24 pulgadas', '18 pulgadas'],
   'd² = 16² + 12² = 256 + 144 = 400, entonces d = 20 pulgadas.',
   ['La diagonal forma un triángulo rectángulo con el ancho y el alto.', 'Usa el teorema de Pitágoras.'])
_q(F, GEO, 'A la misma hora, un poste de 3 m proyecta una sombra de 2 m y un árbol proyecta una sombra de 10 m.',
   '¿Cuánto mide el árbol?', ['15 m', '6,7 m', '13 m', '20 m'],
   'Los triángulos son semejantes: altura/sombra = 3/2. Árbol: 10 × 3/2 = 15 m.',
   ['El sol forma triángulos semejantes con el poste y con el árbol.', 'La sombra del árbol es 5 veces la del poste.'])
_q(F, GEO, 'Se va a pintar una pared de 5 m de largo y 2,4 m de alto que tiene una ventana de 1,2 m por 1 m.',
   '¿Cuántos metros cuadrados hay que pintar?', ['10,8 m²', '12 m²', '13,2 m²', '9,6 m²'],
   'Pared: 5 × 2,4 = 12 m². Ventana: 1,2 × 1 = 1,2 m². Se pinta 12 − 1,2 = 10,8 m².',
   ['Calcula el área de la pared completa.', 'Resta el área de la ventana, que no se pinta.'])
_q(F, GEO, 'Una lata cilíndrica tiene 3 cm de radio y 10 cm de altura. Use π ≈ 3,14.',
   '¿Cuál es su volumen?', ['282,6 cm³', '94,2 cm³', '188,4 cm³', '90 cm³'],
   'V = π r² h = 3,14 × 9 × 10 = 282,6 cm³.',
   ['El volumen del cilindro es área de la base × altura.', 'La base es un círculo de radio 3: π × 3².'])
_q(F, GEO, 'Las baldosas de un piso tienen forma de hexágono regular.',
   '¿Cuánto mide cada ángulo interior del hexágono?', ['120°', '108°', '135°', '60°'],
   'Los ángulos interiores de un hexágono suman (6 − 2) × 180° = 720°. Cada uno: 720° ÷ 6 = 120°.',
   ['La suma de los ángulos interiores de un polígono de n lados es (n − 2) × 180°.', 'Divide esa suma entre los 6 ángulos iguales.'])
_q(F, GEO, 'Una rampa de 10 m de largo forma un ángulo de 30° con el piso. (sen 30° = 0,5).',
   '¿A qué altura llega la rampa?', ['5 m', '8,66 m', '10 m', '3 m'],
   'La rampa es la hipotenusa: altura = 10 × sen 30° = 10 × 0,5 = 5 m.',
   ['La altura es el cateto opuesto al ángulo de 30°.', 'sen(ángulo) = cateto opuesto ÷ hipotenusa.'])

# ------------------------------------------------------------------ Argumentación · Estadística
_q(A, EST, 'En un noticiero mostraron esta información con una gráfica cuyo eje vertical empezaba en 38, y dijeron: «los accidentes se duplicaron».',
   '¿Es correcta la afirmación?',
   ['No: pasaron de 40 a 44, un aumento del 10 %', 'Sí, porque en esa gráfica una barra se ve el doble de alta', 'Sí, porque 44 es mayor que 40', 'No, porque los accidentes disminuyeron'],
   'Duplicarse sería llegar a 80. De 40 a 44 hay un aumento de 4, que es el 10 %. Un eje que no empieza en 0 exagera las diferencias.',
   ['Compara los números, no el tamaño de las barras.', '¿Cuánto tendría que ser el valor de 2023 para que fuera el doble de 40?'],
   _barras('Accidentes de tránsito', ['2022', '2023'], [40, 44], 'Accidentes', True))
_q(A, EST, 'En una empresa, 9 empleados ganan $1.500.000 y el gerente gana $15.000.000. Se dice: «el salario típico de la empresa es $2.850.000», que es el promedio.',
   '¿Por qué esa afirmación no es adecuada?',
   ['Un dato extremo sube el promedio; la mediana ($1.500.000) representa mejor', 'El promedio está mal calculado', 'Hay que contar dos veces el salario del gerente', 'La moda es $15.000.000'],
   'El promedio sí es 28.500.000 ÷ 10 = 2.850.000, pero 9 de 10 personas ganan mucho menos. Con datos extremos, la mediana describe mejor lo típico.',
   ['¿Cuántos empleados ganan cerca de $2.850.000?', 'Piensa qué medida no se deja afectar por un solo dato muy grande.'])
_q(A, EST, 'Para saber si los habitantes de una ciudad hacen ejercicio, se encuestó a 200 personas a la salida de un gimnasio. El 95 % dijo que sí.',
   '¿Por qué la conclusión «el 95 % de la ciudad hace ejercicio» no es válida?',
   ['La muestra no representa a la ciudad: en un gimnasio casi todos hacen ejercicio', 'La muestra es demasiado grande', 'Las encuestas nunca sirven', 'Debió preguntarse solo a jóvenes'],
   'Una muestra debe parecerse a la población. Quienes salen de un gimnasio no representan a todos los habitantes: es una muestra sesgada.',
   ['¿Quiénes son las personas que salen de un gimnasio?', 'Una buena muestra se escoge de modo que cualquier habitante pueda quedar en ella.'])
_q(A, EST, 'Al lanzar una moneda salió cara cinco veces seguidas. Felipe dice: «La próxima seguro sale sello».',
   '¿Es correcta su afirmación?',
   ['No: cada lanzamiento es independiente y la probabilidad de sello sigue siendo 1/2', 'Sí, porque los resultados deben compensarse', 'Sí, porque ahora la probabilidad de sello es 5/6', 'No, porque ahora es más probable que salga cara'],
   'La moneda no recuerda los lanzamientos anteriores: en cada uno, cara y sello tienen probabilidad 1/2.',
   ['¿Cambia la moneda por lo que salió antes?', 'Piensa en la probabilidad de un solo lanzamiento.'])
_q(A, EST, 'Un estudio encontró que, en los meses en que se venden más helados, también hay más personas que se ahogan en piscinas.',
   '¿Se puede concluir que comer helado causa ahogamientos?',
   ['No: los dos aumentan con el calor; que dos cosas cambien juntas no prueba que una cause la otra', 'Sí, porque los datos suben al mismo tiempo', 'Sí, porque la relación es muy fuerte', 'No, porque no hay datos suficientes de helados'],
   'Una tercera variable (el calor) hace que aumenten las dos. Correlación no es lo mismo que causalidad.',
   ['¿Hay algo que haga que aumenten a la vez los helados y las idas a la piscina?', 'Que dos cosas cambien juntas no significa que una produzca la otra.'],
   _puntos('Helados vendidos y ahogamientos por mes', [[200, 2], [260, 3], [320, 3], [400, 5], [480, 6], [520, 7]], 'Helados vendidos (miles)', 'Ahogamientos'))
_q(A, EST, 'Un almacén subió el precio de un artículo un 50 % y después lo rebajó un 50 %. Un cliente dice: «quedó con el mismo precio».',
   '¿Es correcta la afirmación?',
   ['No: queda en el 75 % del precio inicial', 'Sí: subió 50 y bajó 50', 'No: queda en el 50 % del precio inicial', 'Sí, si el precio es mayor que $100'],
   'Si costaba 100: sube a 150 y la rebaja es el 50 % de 150 = 75. Queda en 75, el 75 % del inicial.',
   ['Prueba con un precio inicial de $100.', 'La rebaja del 50 % se calcula sobre el precio ya aumentado.'])
_q(A, EST, 'En el colegio A aprobaron 45 de 60 estudiantes y en el colegio B aprobaron 70 de 100. Alguien dice: «a B le fue mejor porque aprobaron más estudiantes».',
   '¿Es válido el argumento?',
   ['No: en proporción, en A aprobó el 75 % y en B el 70 %', 'Sí: 70 es mayor que 45', 'Sí: B tiene más estudiantes', 'No: dos colegios nunca se pueden comparar'],
   'Con grupos de distinto tamaño se comparan porcentajes: A 45/60 = 75 % y B 70/100 = 70 %.',
   ['Los colegios tienen distinto número de estudiantes.', 'Calcula qué porcentaje aprobó en cada colegio.'],
   _barras('Estudiantes que aprobaron', ['Colegio A', 'Colegio B'], None, 'Estudiantes', True,
           series=[{'nombre': 'Aprobaron', 'v': [45, 70]}, {'nombre': 'Total', 'v': [60, 100]}]))
_q(A, EST, 'La tabla muestra los tiempos, en segundos, de Ana y Luis en tres carreras de 100 m. Luis dice: «yo soy más constante que Ana».',
   '¿Es correcta la afirmación de Luis?',
   ['No: los tiempos de Ana varían menos (rango 0,3 s contra 1,1 s de Luis)', 'Sí: Luis tiene el mejor tiempo de todos', 'Sí: el promedio de Luis es menor', 'No: Ana tiene el peor tiempo'],
   'Ser constante es variar poco. Ana: 12,3 − 12,0 = 0,3 s. Luis: 12,9 − 11,8 = 1,1 s. Ana es más constante.',
   ['«Constante» significa que los resultados cambian poco de una carrera a otra.', 'Calcula el rango (mayor − menor) de cada uno.'],
   _tabla('Tiempos en 100 m (segundos)', ['Atleta', 'Carrera 1', 'Carrera 2', 'Carrera 3'], [['Ana', '12,1', '12,3', '12,0'], ['Luis', '11,8', '12,9', '12,5']]))
_q(A, EST, 'Carlos dice: «En la lotería solo hay dos resultados, ganar o perder; por eso tengo 50 % de probabilidad de ganar».',
   '¿Es válido su razonamiento?',
   ['No: los dos resultados no son igualmente probables', 'Sí: son dos casos posibles', 'Sí, si compra un solo billete', 'No: la probabilidad de ganar es 0'],
   'La regla «favorables ÷ posibles» solo sirve si todos los casos son igual de probables. Hay muchos números y solo uno gana.',
   ['¿Es igual de fácil ganar que perder?', 'Piensa en cuántos números tiene la lotería y cuántos ganan.'])
_q(A, EST, 'La gráfica muestra las ventas de una empresa entre 2021 y 2024. El gerente afirma: «en 2040 venderemos 86 millones», siguiendo la misma tendencia.',
   '¿Qué tan confiable es esa predicción?',
   ['Poco: supone que la tendencia seguirá igual durante 16 años más', 'Totalmente: los datos forman una recta', 'Es imposible porque 86 no está en la gráfica', 'Totalmente, porque las ventas nunca bajan'],
   'Las ventas crecen 4 millones por año (22 + 4 × 16 = 86), pero extender una tendencia tan lejos de los datos es arriesgado: muchas cosas pueden cambiar.',
   ['¿Cuántos años de datos hay y hasta qué año se quiere predecir?', 'Una tendencia de 4 años no garantiza lo que pase en 16 años.'],
   _linea('Ventas (millones de pesos)', ['2021', '2022', '2023', '2024'], [10, 14, 18, 22], 'Año', 'Millones', True))

# ------------------------------------------------------------------ Argumentación · Álgebra y cálculo
_q(A, ALG, 'Pedro afirma que, para cualquier par de números, (a + b)² = a² + b².',
   '¿Es verdadera su afirmación?',
   ['No: con a = 1 y b = 1, el lado izquierdo da 4 y el derecho 2', 'Sí, para cualquier par de números', 'Sí, porque el cuadrado se reparte en la suma', 'Solo es falsa si a y b son negativos'],
   'Para refutar basta un contraejemplo: (1 + 1)² = 4 pero 1² + 1² = 2. En realidad (a + b)² = a² + 2ab + b².',
   ['Prueba la afirmación con números sencillos.', 'Un solo ejemplo que no cumpla basta para mostrar que es falsa.'])
_q(A, ALG, 'Sofía dice: «La suma de dos números impares siempre es impar».',
   '¿Es verdadera?', ['No: por ejemplo, 3 + 5 = 8, que es par', 'Sí: impar más impar da impar', 'Solo si los números son primos', 'No: la suma siempre es cero'],
   'Dos impares son 2m + 1 y 2n + 1; su suma 2(m + n + 1) es siempre par.',
   ['Prueba con dos impares pequeños.', 'Un número impar es un par más 1. ¿Qué pasa al juntar los dos «1»?'])
_q(A, ALG, 'Ana resolvió la ecuación 2x + 6 = 14 así: «divido entre 2: x + 6 = 7, entonces x = 1».',
   '¿Cuál fue su error?',
   ['Dividió entre 2 solo el término 2x y no el 6; la solución es x = 4', 'No hay error', 'Debió restar 14 a ambos lados', 'Debió multiplicar por 2; la solución es 10'],
   'Al dividir entre 2 hay que dividir todos los términos: x + 3 = 7, x = 4. Comprobación: 2(4) + 6 = 14.',
   ['Comprueba si x = 1 cumple la ecuación original.', 'Al dividir un lado entre 2, ¿qué pasa con el 6?'])
_q(A, ALG, 'Julián dice: «Si duplico el lado de un cuadrado, su área también se duplica».',
   '¿Es correcta la afirmación?', ['No: el área se multiplica por 4', 'Sí, siempre', 'No: el área se triplica', 'Solo si el lado es un número entero'],
   'Con lado L el área es L². Con lado 2L el área es (2L)² = 4L².',
   ['Prueba con un cuadrado de lado 1 y otro de lado 2.', 'El área depende del lado al cuadrado.'])
_q(A, ALG, 'El precio de un producto sube 10 % en enero y otro 10 % en febrero. Se dice: «en total subió 20 %».',
   '¿Es correcta la afirmación?', ['No: subió 21 %, porque 1,1 × 1,1 = 1,21', 'Sí: 10 % + 10 % = 20 %', 'No: subió 11 %', 'No: subió 100 %'],
   'El segundo aumento se calcula sobre el precio ya aumentado: 100 → 110 → 121. Aumento total: 21 %.',
   ['Prueba con un precio inicial de $100.', 'El segundo 10 % se calcula sobre $110.'])
_q(A, ALG, 'El plan A de celular cuesta $40.000 al mes. El plan B cuesta $15.000 más $500 por minuto. Un vendedor dice: «el plan B siempre es más barato».',
   '¿Es correcta la afirmación?',
   ['No: con más de 50 minutos al mes el plan B cuesta más', 'Sí, porque su cargo fijo es menor', 'Sí, para cualquier persona', 'No: el plan A siempre es más barato'],
   'B cuesta más que A cuando 15.000 + 500m > 40.000, es decir, m > 50 minutos.',
   ['Calcula cuánto cuesta el plan B con 60 minutos.', 'Plantea 15.000 + 500m = 40.000 y despeja m.'],
   _linea('Costo según los minutos', ['0', '25', '50', '75', '100'], [15000, 27500, 40000, 52500, 65000], 'Minutos', 'Costo plan B ($)'))
_q(A, ALG, 'Mariana dice: «Todo número divisible entre 4 también es divisible entre 8».',
   '¿Es verdadera?', ['No: 12 es divisible entre 4 pero no entre 8', 'Sí', 'Sí, porque 8 = 4 × 2', 'No: ningún número es divisible entre los dos'],
   'Basta un contraejemplo: 12 ÷ 4 = 3, pero 12 ÷ 8 no es exacto. Lo contrario sí es cierto: todo múltiplo de 8 es múltiplo de 4.',
   ['Escribe algunos múltiplos de 4 y revisa si todos son múltiplos de 8.', 'Busca un múltiplo de 4 que no sea múltiplo de 8.'])
_q(A, ALG, 'Opción 1: recibir $1.000 cada día durante 30 días. Opción 2: recibir $1 el primer día, $2 el segundo, $4 el tercero, y así duplicando hasta el día 30. Tomás dice: «la opción 1 es mejor porque empieza con más dinero».',
   '¿Es correcto el razonamiento de Tomás?',
   ['No: en la opción 2 el pago crece tan rápido que solo el día 30 recibe más de 500 millones', 'Sí: $1.000 es más que $1', 'Sí: duplicar es lo mismo que sumar', 'No: las dos opciones dan lo mismo'],
   'El pago del día 30 en la opción 2 es 2²⁹ = 536.870.912 pesos. La opción 1 da en total 30.000. El crecimiento exponencial supera al lineal.',
   ['Calcula el pago de la opción 2 en los días 10 y 20.', 'Duplicar cada día es multiplicar por 2: el día n se recibe 2 elevado a (n − 1).'])
_q(A, ALG, 'Lucía afirma que √(a + b) = √a + √b para cualquier par de números positivos.',
   '¿Es verdadera?', ['No: √(9 + 16) = 5, pero √9 + √16 = 7', 'Sí', 'Sí, si a y b son positivos', 'Solo es falsa si a = b'],
   'Un contraejemplo basta: √25 = 5 y 3 + 4 = 7. La raíz no se reparte en la suma.',
   ['Prueba con números que tengan raíz exacta, como 9 y 16.', 'Calcula los dos lados por separado.'])
_q(A, ALG, 'David resolvió x² = 25 y escribió: «la única solución es x = 5».',
   '¿Es correcta su respuesta?', ['No está completa: x también puede ser −5', 'Sí: la raíz de 25 es 5', 'No: x = 12,5', 'Sí, porque los números negativos no tienen cuadrado'],
   '(−5)² = 25 también. La ecuación tiene dos soluciones: 5 y −5.',
   ['Eleva −5 al cuadrado.', '¿Qué otro número, además de 5, multiplicado por sí mismo da 25?'])

# ------------------------------------------------------------------ Argumentación · Geometría
_q(A, GEO, 'Daniela dice: «Si dos rectángulos tienen el mismo perímetro, tienen la misma área».',
   '¿Es verdadera?', ['No: 1 × 5 y 3 × 3 tienen perímetro 12, pero áreas 5 y 9', 'Sí, siempre', 'Sí, si son cuadrados', 'No: el perímetro y el área son lo mismo'],
   'Un contraejemplo la refuta: los dos rectángulos tienen perímetro 12 y áreas distintas.',
   ['Dibuja rectángulos con perímetro 12.', 'Compara las áreas de un rectángulo de 1 × 5 y de uno de 3 × 3.'])
_q(A, GEO, 'Un estudiante afirma: «Todo cuadrado es un rectángulo».',
   '¿Es verdadera la afirmación?', ['Sí: tiene cuatro ángulos rectos, que es lo que define a un rectángulo', 'No: el cuadrado tiene los lados iguales', 'No: los rectángulos son más largos que anchos', 'Solo si mide más de 1 m'],
   'Un rectángulo es un cuadrilátero con cuatro ángulos rectos. El cuadrado los tiene: es un rectángulo especial.',
   ['¿Qué condición debe cumplir una figura para ser rectángulo?', 'Revisa si el cuadrado cumple esa condición.'])
_q(A, GEO, 'Se quiere construir un triángulo con palitos de 3 cm, 4 cm y 8 cm.',
   '¿Es posible?', ['No: 3 + 4 es menor que 8, así que los lados cortos no alcanzan a unirse', 'Sí, y es rectángulo', 'Sí, y es equilátero', 'Sí, porque todos los lados son positivos'],
   'En todo triángulo, la suma de dos lados debe ser mayor que el tercero. 3 + 4 = 7 < 8.',
   ['Imagina el lado de 8 cm en el piso: ¿alcanzan los otros dos a tocarse arriba?', 'Compara la suma de los dos lados cortos con el lado largo.'])
_q(A, GEO, 'Un vendedor dice: «La pizza de 40 cm de diámetro rinde el doble que la de 20 cm».',
   '¿Es correcta la afirmación?', ['No: rinde 4 veces más, porque el área depende del cuadrado del radio', 'Sí', 'No: rinden lo mismo', 'No: rinde 3 veces más'],
   'Radios 20 y 10: áreas π·400 y π·100. La grande tiene 4 veces el área.',
   ['Compara las áreas, no los diámetros.', 'Si el radio se duplica, el área se multiplica por 2².'])
_q(A, GEO, 'Camilo dice: «Si duplico el largo, el ancho y el alto de una caja, su volumen se duplica».',
   '¿Es correcta?', ['No: el volumen se multiplica por 8', 'Sí', 'No: se multiplica por 4', 'No: se multiplica por 6'],
   '(2l)(2a)(2h) = 8 · l · a · h: el volumen se multiplica por 2 × 2 × 2 = 8.',
   ['Prueba con una caja de 1 × 1 × 1.', 'Cada una de las tres medidas se multiplica por 2.'])
_q(A, GEO, 'Laura afirma que un triángulo puede tener dos ángulos rectos.',
   '¿Es posible?', ['No: los tres ángulos suman 180° y dos rectos ya suman 180°', 'Sí', 'Sí, si es isósceles', 'No: ningún triángulo tiene ángulos rectos'],
   'Con dos ángulos de 90°, al tercero le quedarían 0°: no habría triángulo.',
   ['¿Cuánto suman los ángulos interiores de un triángulo?', 'Calcula cuánto le quedaría al tercer ángulo.'])
_q(A, GEO, 'Un estudiante afirma que el triángulo de lados 5, 12 y 13 es rectángulo.',
   '¿Es verdadera la afirmación?', ['Sí: 5² + 12² = 13²', 'No: 5 + 12 ≠ 13', 'Sí, porque 13 es primo', 'No: ningún triángulo con un lado de 13 es rectángulo'],
   '25 + 144 = 169 = 13². Por el recíproco del teorema de Pitágoras, el triángulo es rectángulo.',
   ['¿Qué relación cumplen los lados de un triángulo rectángulo?', 'Compara 5² + 12² con 13².'])
_q(A, GEO, 'Esteban dice: «Todos los triángulos rectángulos son semejantes entre sí».',
   '¿Es verdadera?', ['No: además del ángulo recto deben tener otro ángulo igual', 'Sí', 'Sí, si tienen el mismo perímetro', 'No: los triángulos nunca son semejantes'],
   'Un triángulo rectángulo con ángulos de 30° y 60° no es semejante a uno con dos ángulos de 45°.',
   ['¿Qué deben tener en común dos triángulos para ser semejantes?', 'Piensa en un triángulo rectángulo «flaco» y otro con dos lados iguales.'])
_q(A, GEO, 'Un arquitecto dice: «En un plano a escala 1:100, cada centímetro cuadrado del plano representa 100 cm² reales».',
   '¿Es correcta la afirmación?', ['No: representa 10.000 cm² (1 m²), porque la escala se aplica a cada lado', 'Sí', 'No: representa 1.000 cm²', 'No: representa 100 m²'],
   'Un cuadrado de 1 cm × 1 cm en el plano mide 100 cm × 100 cm en la realidad: 10.000 cm².',
   ['Piensa en un cuadrado de 1 cm × 1 cm en el plano: ¿cuánto mide cada lado en la realidad?', 'Multiplica los dos lados reales.'])
_q(A, GEO, 'Valentina dice: «La diagonal de un cuadrado de lado 1 mide 2, porque es la suma de dos lados».',
   '¿Es correcto su razonamiento?', ['No: mide √2 ≈ 1,41, por el teorema de Pitágoras', 'Sí', 'No: mide 1', 'No: mide 1,5'],
   'La diagonal es la hipotenusa: d² = 1² + 1² = 2, d = √2 ≈ 1,41. Ir en línea recta es más corto que recorrer dos lados.',
   ['La diagonal y dos lados forman un triángulo rectángulo.', 'El camino recto siempre es más corto que dar la vuelta por dos lados.'])

PREGUNTAS = {'e11': {'matematicas': _LISTA}}
