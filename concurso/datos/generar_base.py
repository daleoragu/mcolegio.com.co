"""Genera preguntas_base.json: preguntas de práctica escritas para mcolegio (no son preguntas oficiales).

Uso: python concurso/datos/generar_base.py  (escribe concurso/datos/preguntas_base.json)
Cada pregunta: clave única, rutas, componente, tema, contexto (opcional), enunciado, opciones (4), correcta (0-3),
explicación y dificultad (1 fácil, 2 media, 3 difícil).
"""
import json
from pathlib import Path

M, C = 'matematicas', 'coordinador'
AMBAS = [M, C]
P = []


def q(clave, rutas, comp, tema, enunciado, opciones, correcta, explicacion, dif=2, contexto=''):
    assert len(opciones) == 4 and 0 <= correcta < 4 and len(set(opciones)) == 4, clave
    P.append({'clave': clave, 'rutas': rutas, 'componente': comp, 'tema': tema, 'contexto': contexto,
              'enunciado': enunciado, 'opciones': opciones, 'correcta': correcta, 'explicacion': explicacion,
              'dificultad': dif})


# --- Saberes de matemáticas (docente de matemáticas) ---------------------------------------------------------------
D = 'disciplinar'
q('m01', [M], D, 'Números', '¿Cuál de los siguientes números es irracional?',
  ['√49', '22/7', '√18 / √2', '√2 + 1'], 3,
  '√49 = 7, 22/7 es una fracción y √18/√2 = √9 = 3. En cambio √2 es irracional, y sumarle un racional (1) da otro irracional.', 1)
q('m02', [M], D, 'Números', 'Dos luces se encienden al mismo tiempo. Una parpadea cada 12 segundos y la otra cada 18 segundos. ¿Después de cuántos segundos vuelven a parpadear juntas?',
  ['6', '30', '36', '216'], 2,
  'Se busca el mínimo común múltiplo: 12 = 2²·3 y 18 = 2·3², así que mcm = 2²·3² = 36.', 1)
q('m03', [M], D, 'Números', 'Un artículo sube de precio 20 % y luego baja 20 %. Comparado con el precio inicial, el precio final:',
  ['es igual', 'bajó 4 %', 'subió 4 %', 'bajó 2 %'], 1,
  'El precio se multiplica por 1,2 y luego por 0,8: 1,2 × 0,8 = 0,96. Queda en el 96 %, es decir, bajó 4 %. Los porcentajes sucesivos no se suman.', 2)
q('m04', [M], D, 'Números', 'Seis obreros terminan una obra en 10 días. Trabajando al mismo ritmo, ¿cuántos días tardarían 15 obreros?',
  ['4', '25', '5', '6'], 0,
  'Es proporcionalidad inversa: obreros × días es constante. 6 × 10 = 60 jornadas, y 60 ÷ 15 = 4 días.', 1)
q('m05', [M], D, 'Álgebra', '¿Cuál es la solución de 3(x − 2) = 2x + 5?',
  ['x = 11', 'x = 1', 'x = −1', 'x = 7/5'], 0,
  '3x − 6 = 2x + 5, entonces 3x − 2x = 5 + 6 y x = 11. Comprobación: 3(9) = 27 y 2(11) + 5 = 27.', 1)
q('m06', [M], D, 'Álgebra', 'Si x + y = 10 y x − y = 4, ¿cuánto vale x·y?',
  ['21', '24', '16', '28'], 0,
  'Sumando las ecuaciones: 2x = 14, x = 7; entonces y = 3 y x·y = 21.', 1)
q('m07', [M], D, 'Álgebra', '¿Cuál es la factorización de x² − 5x + 6?',
  ['(x − 2)(x − 3)', '(x + 2)(x + 3)', '(x − 1)(x − 6)', '(x + 1)(x − 6)'], 0,
  'Se buscan dos números que sumen −5 y multipliquen 6: −2 y −3. Así x² − 5x + 6 = (x − 2)(x − 3).', 1)
q('m08', [M], D, 'Álgebra', '¿Para qué valor de k la ecuación x² + 4x + k = 0 tiene exactamente una solución real?',
  ['k = 4', 'k = −4', 'k = 2', 'k = 16'], 0,
  'Hay una sola solución cuando el discriminante es cero: 4² − 4·1·k = 0, es decir 16 − 4k = 0 y k = 4.', 2)
q('m09', [M], D, 'Funciones', '¿Cuál es la pendiente de la recta que pasa por los puntos (1, 2) y (3, 8)?',
  ['3', '1/3', '2', '6'], 0,
  'm = (8 − 2) / (3 − 1) = 6 / 2 = 3.', 1)
q('m10', [M], D, 'Funciones', 'Si f(x) = 2x² − 3, ¿cuánto vale f(−2)?',
  ['5', '−11', '11', '1'], 0,
  'f(−2) = 2·(−2)² − 3 = 2·4 − 3 = 5. El cuadrado de un negativo es positivo.', 1)
q('m11', [M], D, 'Funciones', 'Una población de bacterias se duplica cada 3 horas. Si hay 500 al comienzo, ¿cuántas habrá a las 9 horas?',
  ['1500', '2000', '4000', '13 500'], 2,
  'En 9 horas hay 3 duplicaciones: 500 · 2³ = 4000. El crecimiento es exponencial, no lineal.', 2)
q('m12', [M], D, 'Funciones', 'Si log_b(8) = 3, ¿cuál es el valor de b?',
  ['2', '8/3', '24', '3/8'], 0,
  'log_b(8) = 3 significa b³ = 8, así que b = 2.', 2)
q('m13', [M], D, 'Geometría', 'Un triángulo rectángulo tiene catetos de 6 cm y 8 cm. ¿Cuánto mide la hipotenusa?',
  ['10 cm', '14 cm', '48 cm', '√28 cm'], 0,
  'Por el teorema de Pitágoras: h² = 6² + 8² = 36 + 64 = 100, así que h = 10 cm.', 1)
q('m14', [M], D, 'Geometría', 'Si el radio de un círculo se duplica, su área:',
  ['se duplica', 'se triplica', 'se cuadruplica', 'no cambia'], 2,
  'A = πr². Con radio 2r: π(2r)² = 4πr². El área queda multiplicada por 4.', 1)
q('m15', [M], D, 'Geometría', '¿Cuál es el volumen de un cilindro de radio 3 cm y altura 10 cm?',
  ['90π cm³', '30π cm³', '60π cm³', '900π cm³'], 0,
  'V = πr²h = π · 9 · 10 = 90π cm³.', 1)
q('m16', [M], D, 'Geometría', '¿Cuánto suman los ángulos interiores de un hexágono?',
  ['540°', '720°', '900°', '1080°'], 1,
  'La suma de los ángulos interiores de un polígono de n lados es (n − 2)·180°. Para n = 6: 4·180° = 720°.', 1)
q('m17', [M], D, 'Geometría', 'A la misma hora, un poste da una sombra de 6 m y una persona de 1,5 m de estatura da una sombra de 2 m. ¿Cuánto mide el poste?',
  ['4,5 m', '8 m', '3 m', '9 m'], 0,
  'Los triángulos son semejantes: altura/sombra es igual. 1,5/2 = h/6, entonces h = 6 · 0,75 = 4,5 m.', 2)
q('m18', [M], D, 'Trigonometría', 'Una escalera de 10 m se apoya en una pared y forma un ángulo de 30° con el suelo. ¿A qué altura de la pared llega?',
  ['5 m', '5√3 m', '10√3 m', '20 m'], 0,
  'La altura es el cateto opuesto al ángulo de 30°: h = 10 · sen 30° = 10 · 1/2 = 5 m.', 2)
q('m19', [M], D, 'Trigonometría', '¿Cuál de las siguientes igualdades se cumple para todo ángulo x?',
  ['sen²x + cos²x = 1', 'sen x + cos x = 1', 'tan x = cos x / sen x', 'sen 2x = 2 sen x'], 0,
  'Es la identidad pitagórica. Las demás fallan: por ejemplo, con x = 0°, sen x + cos x = 1 pero con x = 45° da √2; tan x = sen x / cos x; sen 2x = 2 sen x cos x.', 1)
q('m20', [M], D, 'Estadística', 'Para los datos 2, 4, 4, 5, 10, ¿cuál afirmación es verdadera?',
  ['La media es igual a la mediana', 'La mediana es 5', 'La moda es 5', 'La media es mayor que la mediana'], 3,
  'Media = 25/5 = 5; mediana (dato central) = 4; moda = 4. El valor 10 jala la media hacia arriba, por eso queda mayor que la mediana.', 2)
q('m21', [M], D, 'Estadística', 'Si a cada dato de un conjunto se le suma 3, ¿qué pasa con la media y la desviación estándar?',
  ['Ambas aumentan 3', 'La media aumenta 3 y la desviación no cambia', 'La media no cambia y la desviación aumenta 3', 'Ninguna cambia'], 1,
  'Sumar una constante desplaza todos los datos: la media se mueve 3, pero la distancia de cada dato a la media es la misma, así que la desviación no cambia.', 2)
q('m22', [M], D, 'Probabilidad', 'Se lanzan dos dados normales. ¿Cuál es la probabilidad de que la suma sea 7?',
  ['1/6', '7/36', '1/12', '1/36'], 0,
  'Hay 36 resultados igualmente probables y 6 dan suma 7: (1,6), (2,5), (3,4), (4,3), (5,2), (6,1). 6/36 = 1/6.', 2)
q('m23', [M], D, 'Probabilidad', 'En una bolsa hay 3 bolas rojas y 2 azules. Se sacan dos bolas sin devolverlas. ¿Cuál es la probabilidad de que ambas sean rojas?',
  ['3/10', '9/25', '6/25', '1/2'], 0,
  'P = 3/5 · 2/4 = 6/20 = 3/10. Al no devolver la primera, cambian los casos de la segunda extracción.', 2)
q('m24', [M], D, 'Probabilidad', '¿Cuántos comités distintos de 3 personas se pueden formar con 7 personas?',
  ['35', '210', '21', '343'], 0,
  'No importa el orden, así que son combinaciones: C(7,3) = 7·6·5 / (3·2·1) = 35.', 2)
q('m25', [M], D, 'Cálculo', '¿Cuál es la derivada de f(x) = x³ − 2x?',
  ["f'(x) = 3x² − 2", "f'(x) = 3x² − 2x", "f'(x) = x² − 2", "f'(x) = 3x − 2"], 0,
  'La derivada de xⁿ es n·xⁿ⁻¹: (x³)′ = 3x² y (2x)′ = 2.', 2)
q('m26', [M], D, 'Cálculo', '¿Cuánto vale el límite de (x² − 4)/(x − 2) cuando x tiende a 2?',
  ['4', '0', '2', 'No existe'], 0,
  'Se factoriza: (x − 2)(x + 2)/(x − 2) = x + 2 para x ≠ 2. Cuando x tiende a 2 el límite es 4.', 2)
q('m27', [M], D, 'Cálculo', '¿Cuál es el valor de la integral de 3x² entre 0 y 2?',
  ['8', '12', '6', '24'], 0,
  'Una antiderivada de 3x² es x³. Evaluando: 2³ − 0³ = 8.', 3)
q('m28', [M], D, 'Álgebra', 'En una progresión aritmética el primer término es 5 y la diferencia es 3. ¿Cuál es el término 20?',
  ['62', '65', '60', '57'], 0,
  'aₙ = a₁ + (n − 1)d = 5 + 19·3 = 62.', 1)
q('m29', [M], D, 'Didáctica de las matemáticas', 'Un estudiante afirma que 0,25 es mayor que 0,3 «porque 25 es mayor que 3». ¿Cuál es la intervención más adecuada?',
  ['Explicarle de nuevo la regla de comparar cifra por cifra y ponerle una plana de ejercicios',
   'Pedirle que represente ambos números en una cuadrícula de 100 o en la recta numérica y que compare',
   'Decirle que agregue ceros sin explicar por qué',
   'Corregir la respuesta y pasar al siguiente tema'], 1,
  'El error muestra que trata la parte decimal como un número entero. Las representaciones (cuadrícula, recta, dinero) le permiten ver que 0,3 = 0,30 y construir el sentido del valor posicional, en lugar de memorizar una regla.', 2)
q('m30', [M], D, 'Didáctica de las matemáticas', 'Varios estudiantes escriben (a + b)² = a² + b². ¿Qué recurso ayuda más a superar este error?',
  ['Un modelo de áreas: un cuadrado de lado a + b dividido en dos cuadrados y dos rectángulos',
   'Repetir la fórmula correcta en voz alta',
   'Prohibir el uso de la calculadora',
   'Restar puntos cada vez que se cometa el error'], 0,
  'El modelo de áreas muestra que el cuadrado de lado a + b contiene a², b² y dos rectángulos ab: (a + b)² = a² + 2ab + b². Ver de dónde sale el término 2ab da sentido a la fórmula.', 2)
q('m31', [M], D, 'Didáctica de las matemáticas', '¿Cuál de estas actividades promueve mejor el razonamiento matemático?',
  ['Resolver veinte ejercicios iguales al del ejemplo',
   'Copiar del tablero el procedimiento del docente',
   'Plantear un problema con varias formas de solución y pedir que comparen y justifiquen sus estrategias',
   'Memorizar las tablas de multiplicar con un cronómetro'], 2,
  'Comparar y justificar estrategias obliga a argumentar, a ver relaciones y a evaluar procedimientos. Los ejercicios repetitivos sirven para practicar, pero por sí solos no desarrollan el razonamiento.', 1)
q('m32', [M], D, 'Didáctica de las matemáticas', 'En un taller de fracciones, la mayoría falla al sumar 1/2 + 1/3. ¿Qué uso de la evaluación es más formativo?',
  ['Registrar la nota y continuar con el plan del periodo',
   'Analizar los errores más frecuentes, retomar la idea de unidad común con material concreto y proponer una nueva tarea',
   'Repetir el mismo taller hasta que todos lo aprueben',
   'Enviar el taller a la casa para que lo corrijan las familias'], 1,
  'La evaluación formativa usa la información para ajustar la enseñanza: identificar el error (sumar numeradores y denominadores), volver al concepto con otra representación y verificar con una nueva tarea.', 2)

# --- Competencias básicas: razonamiento cuantitativo (las dos rutas) ---------------------------------------------
B = 'basicas'
q('b01', AMBAS, B, 'Porcentajes', 'Un colegio tenía 800 estudiantes en 2025 y 920 en 2026. ¿En qué porcentaje aumentó la matrícula?',
  ['12 %', '15 %', '120 %', '13 %'], 1,
  'Aumento = 920 − 800 = 120. 120 / 800 = 0,15, es decir 15 %. El porcentaje se calcula sobre el valor inicial.', 1)
q('b02', AMBAS, B, 'Promedios', 'Una nota se calcula así: tareas 40 %, evaluaciones 30 % y actitud 30 %. Un estudiante tiene 3,5 en tareas, 4,0 en evaluaciones y 4,5 en actitud. ¿Cuál es su nota?',
  ['3,95', '4,0', '3,9', '4,05'], 0,
  'Promedio ponderado: 0,4·3,5 + 0,3·4,0 + 0,3·4,5 = 1,40 + 1,20 + 1,35 = 3,95.', 2)
q('b03', AMBAS, B, 'Razones', 'En un curso de 36 estudiantes la razón entre niñas y niños es 5 : 4. ¿Cuántas niñas hay?',
  ['20', '16', '25', '18'], 0,
  'Hay 5 + 4 = 9 partes; cada parte es 36 / 9 = 4 estudiantes. Niñas: 5 · 4 = 20.', 1)
q('b04', AMBAS, B, 'Problemas', 'Un docente tiene 22 horas de clase a la semana. Si cada grupo necesita 4 horas semanales de su asignatura, ¿cuántos grupos completos puede atender?',
  ['5', '6', '4', '5,5'], 0,
  '22 / 4 = 5,5, pero solo cuentan los grupos completos: 5 grupos (20 horas) y le sobran 2 horas.', 1)
q('b05', AMBAS, B, 'Lógica', '«Todos los docentes del área de matemáticas asistieron a la reunión. Laura no asistió a la reunión.» ¿Qué se concluye con certeza?',
  ['Laura es docente de matemáticas', 'Laura no es docente del área de matemáticas', 'Ningún docente faltó a la reunión', 'Laura es coordinadora'], 1,
  'Si fuera del área, habría asistido. Como no asistió, no puede ser del área (contrarrecíproco). Lo demás no se puede asegurar con la información dada.', 2)
q('b06', AMBAS, B, 'Proporcionalidad', 'Para una salida pedagógica de 30 estudiantes se presupuestan $450 000. Con el mismo costo por estudiante, ¿cuánto se necesita para 42 estudiantes?',
  ['$630 000', '$600 000', '$540 000', '$660 000'], 0,
  'Costo por estudiante: 450 000 / 30 = 15 000. Para 42: 42 · 15 000 = 630 000.', 1)
q('b07', AMBAS, B, 'Porcentajes', 'En un curso de 45 estudiantes aprobó el 60 %. ¿Cuántos estudiantes no aprobaron?',
  ['18', '27', '15', '20'], 0,
  'Aprobaron 0,6 · 45 = 27; no aprobaron 45 − 27 = 18 (el 40 %).', 1)
q('b08', AMBAS, B, 'Secuencias', '¿Qué número sigue en la secuencia 3, 6, 12, 24, …?',
  ['48', '36', '30', '42'], 0,
  'Cada término es el doble del anterior: 24 · 2 = 48.', 1)

# --- Competencias básicas: lectura crítica (las dos rutas) --------------------------------------------------------
L = 'lectura'
T1 = ('En muchas aulas la evaluación se reduce a una nota al final del periodo. Sin embargo, cuando el docente devuelve '
      'comentarios concretos mientras el estudiante todavía está aprendiendo, el error deja de ser una sanción y se '
      'convierte en información. Esto no significa eliminar las calificaciones, sino cambiar su lugar: la nota resume, '
      'pero la retroalimentación enseña.')
q('l01', AMBAS, L, 'Idea principal', '¿Cuál es la idea principal del texto?',
  ['Las calificaciones deben eliminarse de las aulas',
   'La retroalimentación durante el proceso convierte el error en una oportunidad de aprender, sin que desaparezcan las notas',
   'Los estudiantes aprenden más cuando reciben muchas notas',
   'El error siempre debe sancionarse para que no se repita'], 1,
  'El texto contrasta la nota final con la retroalimentación durante el proceso y aclara que no propone eliminar las calificaciones, sino darles otro lugar.', 1, T1)
q('l02', AMBAS, L, 'Función de un enunciado', 'En el texto, la oración «Esto no significa eliminar las calificaciones» cumple la función de:',
  ['dar un ejemplo de retroalimentación', 'anticipar y aclarar una posible mala interpretación', 'presentar la conclusión de una investigación', 'contradecir la idea principal'], 1,
  'El autor prevé que el lector podría pensar que propone quitar las notas y lo aclara antes de que surja la objeción.', 2, T1)
T2 = ('Prohibir los celulares en el colegio parece una solución sencilla al problema de la distracción. Pero la distracción '
      'no nace del aparato: nace de clases en las que el estudiante no tiene nada que hacer con lo que aprende. Un aula con '
      'tareas retadoras compite mejor contra la pantalla que cualquier reglamento.')
q('l03', AMBAS, L, 'Tesis', '¿Cuál es la tesis que defiende el autor?',
  ['Los celulares deben prohibirse en todos los colegios',
   'La distracción depende más del diseño de la clase que del celular',
   'Los reglamentos escolares no sirven para nada',
   'Los estudiantes prefieren las pantallas a las clases'], 1,
  'El autor reconoce que prohibir parece sencillo, pero sostiene que la causa de la distracción está en clases sin tareas significativas.', 1, T2)
q('l04', AMBAS, L, 'Evaluar argumentos', '¿Cuál de los siguientes hechos debilitaría más el argumento del texto?',
  ['Muchos colegios ya prohibieron los celulares',
   'Los estudiantes usan el celular para comunicarse con sus familias',
   'Un estudio muestra que, aun en clases muy participativas, quienes tienen el celular a mano rinden menos que quienes lo dejan guardado',
   'Algunos docentes usan el celular como herramienta en clase'], 2,
  'El argumento afirma que la distracción no viene del aparato sino de la clase. Si incluso en clases retadoras el celular baja el rendimiento, el aparato sí sería una causa.', 3, T2)

# --- Competencias pedagógicas (docente) --------------------------------------------------------------------------
PE = 'pedagogica'
q('p01', [M], PE, 'Evaluación', '¿Cuál es el propósito principal de la evaluación formativa?',
  ['Clasificar a los estudiantes según su rendimiento', 'Obtener la nota definitiva del periodo',
   'Recoger información durante el proceso para ajustar la enseñanza y orientar el aprendizaje', 'Cumplir con un requisito administrativo'], 2,
  'La evaluación formativa ocurre durante el proceso y su valor está en usar la información para retroalimentar al estudiante y ajustar lo que hace el docente.', 1)
q('p02', [M], PE, 'Inclusión', 'En su curso hay estudiantes con ritmos y formas de aprender muy distintas. ¿Qué enfoque de planeación responde mejor a esta diversidad?',
  ['Planear una sola actividad y hacer excepciones cuando alguien no pueda',
   'Planear desde el inicio varias formas de presentar el contenido, de participar y de demostrar lo aprendido',
   'Separar a los estudiantes con dificultades en un grupo aparte',
   'Bajar el nivel de exigencia para todo el curso'], 1,
  'Es la idea del Diseño Universal para el Aprendizaje: anticipar la diversidad en la planeación (múltiples formas de representación, expresión y compromiso) en lugar de adaptar después.', 2)
q('p03', [M], PE, 'Planeación', '¿Qué caracteriza a una planeación de clase coherente?',
  ['Que tenga muchas actividades distintas', 'Que los objetivos, las actividades y la evaluación estén alineados entre sí',
   'Que siga al pie de la letra el libro de texto', 'Que dure exactamente el tiempo de la clase'], 1,
  'La coherencia está en la alineación: lo que se quiere que aprendan, lo que hacen para aprenderlo y cómo se verifica que lo lograron.', 1)
q('p04', [M], PE, 'Aprendizaje', 'Antes de introducir el concepto de función, una docente pregunta a sus estudiantes por situaciones en las que una cantidad depende de otra. Esta estrategia se basa en:',
  ['activar los saberes previos para dar sentido al nuevo conocimiento', 'evaluar sumativamente el tema anterior',
   'reemplazar la explicación del docente', 'llenar el tiempo de la clase'], 0,
  'Partir de lo que el estudiante ya sabe y de situaciones cercanas favorece un aprendizaje significativo: el concepto nuevo se conecta con experiencias previas.', 1)
q('p05', [M], PE, 'Trabajo cooperativo', '¿Qué hace que un trabajo en grupo sea realmente cooperativo?',
  ['Que se sienten juntos', 'Que el estudiante más aventajado haga el trabajo',
   'Que cada integrante tenga un rol y que el éxito del grupo dependa del aporte de todos', 'Que entreguen un solo trabajo para ahorrar tiempo'], 2,
  'La interdependencia positiva y la responsabilidad individual (roles, tareas que necesitan a todos) distinguen el trabajo cooperativo de simplemente trabajar juntos.', 2)
q('p06', [M], PE, 'Evaluación', '¿Cuál de estos comentarios es una retroalimentación más efectiva?',
  ['«Muy bien, sigue así»', '«Debes esforzarte más»',
   '«Planteaste bien la ecuación; revisa el paso 3: al pasar el 4 a restar cambiaste el signo de todo el lado derecho»', '«3,2»'], 2,
  'La retroalimentación efectiva es específica, señala lo logrado y lo que debe mejorar, y orienta el siguiente paso.', 1)
q('p07', [M], PE, 'Motivación', 'Un grupo muestra poco interés en estadística. ¿Qué estrategia tiene más probabilidad de mejorar su compromiso?',
  ['Aumentar el número de evaluaciones', 'Proponer un proyecto para recoger y analizar datos reales del colegio o de su barrio',
   'Dictar la teoría más despacio', 'Dejar más tareas para la casa'], 1,
  'Trabajar con datos reales y cercanos da sentido al contenido y conecta la estadística con preguntas que a los estudiantes les importan.', 1)
q('p08', [M], PE, 'Resultados', 'Los resultados de una prueba externa muestran debilidades en resolución de problemas. ¿Cuál es el uso más adecuado de esa información?',
  ['Entrenar a los estudiantes solo con preguntas del mismo formato', 'Analizar los resultados por competencia con el área y ajustar el plan de estudios y las prácticas de aula',
   'Archivar el informe', 'Atribuir los resultados al nivel de los estudiantes'], 1,
  'Los resultados sirven como diagnóstico: analizarlos por competencias permite decisiones pedagógicas en el área y metas de mejoramiento.', 2)
q('p09', [M], PE, 'Familias', 'Un estudiante baja su rendimiento de forma notoria. ¿Cuál es la acción más adecuada con su familia?',
  ['Esperar al informe de final de periodo', 'Enviar una nota diciendo que el estudiante va perdiendo',
   'Citar a la familia, compartir evidencias concretas, escuchar posibles causas y acordar compromisos con seguimiento', 'Remitirlo de inmediato a coordinación'], 2,
  'La corresponsabilidad con la familia funciona mejor con comunicación oportuna, evidencias, escucha y acuerdos que se revisan después.', 1)
q('p10', [M], PE, 'Convivencia en el aula', 'Durante la clase dos estudiantes discuten fuertemente. ¿Qué debe hacer primero el docente?',
  ['Sacar a ambos del salón sin escucharlos', 'Detener la situación, calmar los ánimos y luego escuchar a las partes con calma',
   'Ignorar la discusión para no interrumpir la clase', 'Bajar la nota a los dos'], 1,
  'Primero se protege a las personas y se baja la tensión; después se escucha a las partes y, si hace falta, se sigue el protocolo del manual de convivencia.', 1)

# --- Gestión escolar (coordinador) -------------------------------------------------------------------------------
G = 'gestion'
q('g01', [C], G, 'Gestión académica', 'Los resultados en matemáticas de grado noveno bajaron dos años seguidos. Como coordinador, ¿qué acción es más pertinente?',
  ['Llamar la atención por escrito a los docentes del área', 'Liderar con el área el análisis de resultados y construir un plan de mejoramiento con metas, responsables y seguimiento',
   'Aumentar la intensidad horaria sin analizar causas', 'Esperar los resultados del próximo año'], 1,
  'El liderazgo pedagógico parte del análisis conjunto de las causas y convierte el diagnóstico en un plan con metas, responsables y seguimiento.', 2)
q('g02', [C], G, 'Mejoramiento institucional', '¿Cuál es el principal uso de la autoevaluación institucional?',
  ['Cumplir con un informe para la secretaría de educación', 'Servir de base para el plan de mejoramiento institucional, con participación de la comunidad educativa',
   'Evaluar el desempeño individual de cada docente', 'Definir el presupuesto del año'], 1,
  'La autoevaluación identifica fortalezas y oportunidades de mejora en cada gestión y es el insumo para formular el plan de mejoramiento.', 1)
q('g03', [C], G, 'Talento humano', 'Un docente llega tarde a sus clases de forma repetida. ¿Cuál es la primera actuación adecuada del coordinador?',
  ['Informar de inmediato a la secretaría de educación', 'Hablar con el docente, escuchar sus razones, dejar registro y establecer acuerdos',
   'Comentarlo en la reunión general de docentes', 'Descontarle el tiempo sin informarle'], 1,
  'Un manejo adecuado empieza por el diálogo, la escucha y acuerdos registrados; si el incumplimiento sigue, se actúa según el procedimiento que corresponda, respetando el debido proceso.', 1)
q('g04', [C], G, 'Gestión académica', 'Al distribuir la asignación académica, ¿qué criterio es más adecuado?',
  ['La antigüedad del docente en el colegio', 'El perfil y la formación de cada docente, las necesidades de los grupos y la equidad en la carga',
   'Las preferencias de horario de cada docente', 'Mantener siempre la misma distribución del año anterior'], 1,
  'La asignación debe responder al perfil profesional, a lo que necesitan los estudiantes y a una carga equitativa.', 1)
q('g05', [C], G, 'Gestión comunitaria', 'El colegio quiere fortalecer la participación de las familias. ¿Qué estrategia es más efectiva?',
  ['Hacer más reuniones informativas obligatorias', 'Diseñar encuentros a partir de las necesidades e intereses que expresen las familias, en horarios accesibles',
   'Enviar circulares con más frecuencia', 'Sancionar a las familias que no asistan'], 1,
  'La participación crece cuando las propuestas responden a necesidades reales y facilitan el acceso (horarios, formatos).', 1)
q('g06', [C], G, 'Permanencia', 'Un grupo de estudiantes acumula inasistencias crecientes desde hace un mes. ¿Qué acción corresponde?',
  ['Esperar al final del periodo para reportarlo', 'Activar una alerta temprana: contactar a las familias, identificar causas y acordar acciones para evitar la deserción',
   'Retirarlos de las listas', 'Bajarles la nota de comportamiento'], 1,
  'Los datos de asistencia sirven para detectar a tiempo el riesgo de deserción y actuar con las familias antes de que el estudiante abandone.', 1)
q('g07', [C], G, 'Gobierno escolar', '¿Qué instancia del gobierno escolar orienta principalmente los asuntos pedagógicos, como el currículo y la evaluación?',
  ['El consejo directivo', 'El consejo académico', 'El consejo de padres', 'El personero estudiantil'], 1,
  'El consejo académico, integrado por directivos y docentes, es la instancia que orienta lo pedagógico de la institución.', 1)
q('g08', [C], G, 'Liderazgo pedagógico', '¿Cuál es el sentido principal del acompañamiento de aula que hace el coordinador?',
  ['Vigilar que los docentes cumplan el horario', 'Observar la práctica, dialogar con el docente y retroalimentar para mejorar los aprendizajes',
   'Calificar al docente frente a sus estudiantes', 'Revisar únicamente los cuadernos de los estudiantes'], 1,
  'El acompañamiento es formativo: observación, diálogo y retroalimentación para mejorar la práctica, no una fiscalización.', 1)

# --- Convivencia (coordinador) -----------------------------------------------------------------------------------
CV = 'convivencia'
q('c01', [C], CV, 'Acoso escolar', 'Una familia informa que su hijo es intimidado de forma repetida por compañeros. ¿Cuál es la actuación adecuada?',
  ['Pedir a la familia que lo resuelva con las otras familias', 'Activar la ruta de atención del manual de convivencia: proteger al estudiante, escuchar a las partes, informar a las familias, registrar y hacer seguimiento',
   'Cambiar de curso al estudiante afectado de inmediato', 'Esperar a que la situación se repita para tener pruebas'], 1,
  'Ante una posible situación de acoso se activa el protocolo institucional: protección, escucha, comunicación con las familias, registro y seguimiento.', 2)
q('c02', [C], CV, 'Manual de convivencia', '¿Cómo debe construirse o actualizarse el manual de convivencia?',
  ['Lo redacta solo el rector', 'Con participación de la comunidad educativa: estudiantes, familias, docentes y directivos',
   'Se copia el de otro colegio', 'Lo define la secretaría de educación para todos'], 1,
  'El manual es un acuerdo de la comunidad; su legitimidad viene de la participación de todos los estamentos.', 1)
q('c03', [C], CV, 'Enfoque restaurativo', 'Un estudiante dañó el trabajo de un compañero. ¿Qué medida tiene un enfoque más formativo?',
  ['Suspenderlo tres días', 'Que reconozca el daño, escuche al afectado y repare lo que dañó, con seguimiento',
   'Bajarle la nota en todas las asignaturas', 'Exponerlo frente al curso'], 1,
  'El enfoque restaurativo busca que quien causó el daño lo reconozca y lo repare, y que se restablezca la relación.', 1)
q('c04', [C], CV, 'Debido proceso', 'Antes de imponer una sanción a un estudiante, ¿qué garantiza el debido proceso?',
  ['Que el coordinador decida rápido', 'Que el estudiante conozca los hechos, pueda dar su versión y presentar pruebas, y que la decisión sea motivada y se pueda recurrir',
   'Que la familia firme la sanción', 'Que la sanción sea igual para todos los casos'], 1,
  'El debido proceso asegura conocer los cargos, defenderse, una decisión fundamentada y la posibilidad de recurrirla.', 2)
q('c05', [C], CV, 'Prevención', '¿Qué acción corresponde a la promoción y prevención de la convivencia?',
  ['Sancionar con firmeza cada falta', 'Desarrollar con los cursos programas de habilidades socioemocionales y resolución pacífica de conflictos',
   'Instalar más cámaras', 'Reunir a los estudiantes solo cuando hay problemas'], 1,
  'La prevención actúa antes del conflicto: fortalecer habilidades socioemocionales y formas pacíficas de resolver diferencias.', 1)

# Lo de directivos (gestión, convivencia) y las competencias básicas sirven también para el rector.
for p in P:
    if 'coordinador' in p['rutas'] and 'rector' not in p['rutas']:
        p['rutas'] = p['rutas'] + ['rector']

if __name__ == '__main__':
    claves = [p['clave'] for p in P]
    assert len(claves) == len(set(claves))
    destino = Path(__file__).with_name('preguntas_base.json')
    destino.write_text(json.dumps(P, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(P), 'preguntas ->', destino)
