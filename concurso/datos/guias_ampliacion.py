"""Ampliación de las guías base más cortas: otro ejemplo resuelto o caso, práctica con respuesta desplegable
(?? pregunta || respuesta) y un cierre «Para recordar». Se agrega al final del contenido de cada guía en generar_guias.py.
Contenido propio de mcolegio (ejemplos y casos inventados)."""

AMPLIA = {
    # ------------------------------------------------------------------ Razonamiento cuantitativo
    'bas01': """
## Otro ejemplo resuelto
> Un computador cuesta $59 500 con IVA del 19 %. ¿Cuál es el precio sin IVA? El precio con IVA es el 119 % del precio base: 59 500 / 1,19 = **$50 000**. No se resta el 19 % de 59 500 (daría $48 195, que es incorrecto).

## Practique
?? Un cuaderno de $12 000 tiene 15 % de descuento. ¿Cuánto se paga? || 12 000 · 0,85 = **$10 200**.
?? La matrícula pasó de 400 a 460 estudiantes. ¿En qué porcentaje aumentó? || (460 − 400) / 400 = 0,15 → **15 %**.
?? Dos descuentos sucesivos de 20 % y 10 %, ¿a qué descuento único equivalen? || 0,80 · 0,90 = 0,72 → se paga el 72 %: descuento de **28 %**.

## Para recordar
- Aumento: × (1 + p/100). Descuento: × (1 − p/100). Encadenados: se multiplican.
- Para volver al valor inicial se **divide** entre el factor, no se resta el porcentaje.
""",
    'bas02': """
## Otro ejemplo resuelto
> Una pintura se mezcla en razón blanca : azul = 2 : 3. ¿Cuántos litros de cada una hay en 20 L de mezcla? Partes: 2 + 3 = 5; cada parte = 4 L. Blanca: **8 L**; azul: **12 L**.

## Practique
?? Un curso de 36 estudiantes tiene niñas y niños en razón 5 : 4. ¿Cuántas niñas hay? || 36 / 9 = 4 por parte; niñas = 5 · 4 = **20**.
?? En un mapa a escala 1 : 25 000, dos puntos están a 4 cm. ¿Qué distancia real hay? || 4 · 25 000 = 100 000 cm = **1 km**.
?? Si a : b = 3 : 4 y b = 28, ¿cuánto vale a? || a = 28 · 3/4 = **21**.

## Para recordar
- Parte-parte (3 : 2) no es lo mismo que parte-todo (3/5).
- Repartir en razón: sume las partes, divida el total y multiplique.
""",
    'bas03': """
## Otro ejemplo resuelto (regla de tres compuesta)
> 5 impresoras imprimen 1000 hojas en 4 horas. ¿Cuánto tardan 8 impresoras en imprimir 2400 hojas? Más hojas → más tiempo (directa): × 2400/1000. Más impresoras → menos tiempo (inversa): × 5/8. Tiempo = 4 · 2,4 · 0,625 = **6 horas**.

## Practique
?? 3 kg de arroz cuestan $7500. ¿Cuánto cuestan 5 kg? || Directa: 7500 / 3 · 5 = **$12 500**.
?? A 60 km/h un viaje dura 3 horas. ¿Cuánto dura a 90 km/h? || Inversa: 60 · 3 = 90 · t → t = **2 horas**.
?? Un refrigerio alcanza 5 días para 12 estudiantes. Si llegan 3 estudiantes más, ¿para cuántos días alcanza? || Inversa: 12 · 5 = 15 · d → d = **4 días**.

## Para recordar
- Directa: cociente constante. Inversa: producto constante.
- En la compuesta, compare cada magnitud con la incógnita por separado.
""",
    'bas04': """
## Otro ejemplo resuelto
> El curso A tiene 20 estudiantes con promedio 3,2 y el curso B, 30 estudiantes con promedio 3,7. Promedio de los dos cursos: (20 · 3,2 + 30 · 3,7) / 50 = (64 + 111) / 50 = **3,5**. No es 3,45 (el promedio de los promedios).

## Practique
?? Notas 3,0; 4,0 y 4,5 con pesos de 30 %, 30 % y 40 %. ¿Cuál es la definitiva? || 0,9 + 1,2 + 1,8 = **3,9**.
?? El promedio de 5 datos es 8. Se agrega el dato 14. ¿Cuál es el nuevo promedio? || (40 + 14) / 6 = **9**.
?? El promedio de 10 estudiantes es 70. Se retira uno que tenía 52. ¿Cuál es el promedio de los 9 que quedan? || (700 − 52) / 9 = **72**.

## Para recordar
- Suma = promedio × cantidad: casi todos los problemas salen de ahí.
- Grupos de distinto tamaño: siempre se pondera.
""",
    'bas05': """
## Otros ejemplos resueltos
> **Geométrica.** 2, 6, 18, 54… La razón es 3. El término 7 es 2 · 3⁶ = **1458**.

> **Figural.** Una fila de cuadrados hechos con palillos: 1 cuadrado usa 4 palillos, 2 usan 7, 3 usan 10. Cada cuadrado nuevo agrega 3: palillos = 3n + 1. Con 15 cuadrados: **46 palillos**.

## Practique
?? ¿Cuál es el término 30 de 5, 9, 13, 17…? || d = 4: a₃₀ = 5 + 29 · 4 = **121**.
?? ¿Cuánto suman los 20 primeros términos de 3, 7, 11…? || a₂₀ = 79; S = 20 · (3 + 79) / 2 = **820**.
?? ¿Qué número sigue en 1, 4, 9, 16…? || Son los cuadrados 1², 2², 3², 4²: sigue **25**.

## Para recordar
- Diferencias iguales: aritmética. Cocientes iguales: geométrica.
- Compruebe la regla con al menos tres términos.
""",
    'bas06': """
## Otro ejemplo resuelto (tabla de descarte)
> Ana, Beto y Carla practican fútbol, natación y tenis, uno cada uno. Ana no nada ni juega fútbol; Beto no nada. Ana solo puede jugar **tenis**; entonces Beto, que no nada, juega **fútbol**, y Carla **nada**.

## Practique
?? ¿Cuál es la negación de «algunos docentes usan el tablero digital»? || «**Ningún** docente usa el tablero digital».
?? «Si un estudiante aprueba el examen, se gradúa.» Juan no se graduó. ¿Qué se concluye? || Por el contrarrecíproco: Juan **no aprobó** el examen.
?? «Todos los rectores son docentes.» ¿Se puede concluir que todos los docentes son rectores? || **No**: eso sería el recíproco, que no es equivalente.

## Para recordar
- Si P, entonces Q ≡ si no Q, entonces no P.
- «Todos» se niega con «al menos uno no»; «algunos» se niega con «ninguno».
""",
    'bas07': """
## Otro ejemplo resuelto (trabajar hacia atrás)
> Un docente gastó la mitad de su dinero en libros y después $10 000 en transporte; le quedaron $25 000. ¿Cuánto tenía? Hacia atrás: 25 000 + 10 000 = 35 000 (antes del transporte); 35 000 · 2 = **$70 000**.

## Practique
?? La suma de las edades de una madre y su hija es 48 y la madre tiene el triple de la edad de la hija. ¿Qué edad tiene la hija? || h + 3h = 48 → h = **12 años**.
?? Un bus lleva 40 pasajeros. ¿Cuántos buses se necesitan para 230 estudiantes? || 230 / 40 = 5,75 → se redondea hacia arriba: **6 buses**.
?? Un rectángulo tiene 30 m de perímetro y el largo es el doble del ancho. ¿Cuál es su área? || 2(2a + a) = 30 → a = 5, largo 10: área **50 m²**.

## Para recordar
- Subraye la pregunta: responda eso y no un dato intermedio.
- Verifique reemplazando el resultado en el enunciado.
""",
    # ------------------------------------------------------------------ Lectura crítica
    'lec01': """
## Practique con un texto
> «En muchas veredas, el huerto escolar empezó como una actividad de ciencias. Hoy los estudiantes miden el crecimiento de las plantas, calculan el costo de las semillas y escriben recetas con lo que cosechan. Algunas familias incluso aprendieron técnicas nuevas a partir de lo que sus hijos llevaron a casa.»

?? ¿Cuál es la idea principal? || Que el huerto escolar pasó de ser una actividad de ciencias a un espacio de aprendizaje que **integra varias áreas y llega a las familias**.
?? ¿Por qué «calculan el costo de las semillas» no es la idea principal? || Es un **ejemplo** (un detalle) de cómo el huerto integra las matemáticas; sostiene la idea, no la reemplaza.
?? ¿Cuál es el tema y cuál la idea? || Tema: **el huerto escolar**. Idea: lo que el texto afirma de él (que integra áreas y llega a las familias).

## Para recordar
- Tema = de qué habla (una frase corta). Idea principal = qué dice de eso (una afirmación).
- Descarte lo demasiado específico, lo demasiado general y lo que el texto no dice.
""",
    'lec02': """
## Practique con un texto
> «Hay quienes piensan que las tareas largas forman disciplina. No obstante, la experiencia de muchos docentes muestra que los estudiantes de primaria abandonan las tareas extensas o las hacen sin entenderlas. Lo que forma disciplina es una rutina breve y constante. Por eso propongo tareas cortas y diarias en lugar de tareas largas de fin de semana.»

?? ¿Cuál es la tesis? || Que conviene dejar **tareas cortas y diarias** en lugar de tareas largas de fin de semana.
?? ¿Qué función cumple la primera oración? || Presenta la **postura contraria**, que el autor luego rebate con «No obstante».
?? ¿Qué argumentos da el autor? || Que las tareas extensas se abandonan o se hacen sin entender, y que la disciplina se forma con una **rutina breve y constante**.

## Para recordar
- La tesis es la postura del autor, no la opinión que cita para refutar.
- Pruebe: si todo el texto sirve para convencerle de algo, eso es la tesis.
""",
    'lec03': """
## Practique
?? «Por ejemplo, en Cartagena varias bibliotecas abren los domingos.» ¿Qué función cumple? || **Ejemplificar**: ilustra una idea general dicha antes.
?? «Aunque la tecnología facilita el acceso a la información, no garantiza que se comprenda.» ¿Qué hace la primera parte? || Es una **concesión**: reconoce una ventaja antes de presentar la objeción.
?? «En consecuencia, el colegio decidió ampliar la jornada de lectura.» ¿Qué función cumple? || **Concluir**: presenta el resultado de lo dicho antes (el conector «en consecuencia» lo indica).

## Para recordar
- Pregunte *para qué está* la frase, no solo *qué dice*.
- Los conectores son la pista principal; lea siempre la frase anterior y la siguiente.
""",
    'lec04': """
## Una falacia más
- **Pendiente resbaladiza:** suponer, sin pruebas, que un primer paso llevará a una cadena de consecuencias cada vez peores.

## Practique
?? «Si dejamos usar el celular en el descanso, luego lo pedirán en clase y al final nadie estudiará.» ¿Qué falacia es? || **Pendiente resbaladiza**: encadena consecuencias sin mostrar que vayan a ocurrir.
?? «Ese estudio sobre lectura no vale: lo hizo un profesor que reprobó a mi hijo.» ¿Qué falacia es? || **Ataque a la persona** (ad hominem): descalifica al autor, no el estudio.
?? «O sancionamos con dureza o el colegio será un caos.» ¿Qué falacia es? || **Falso dilema**: hay más opciones (prevención, medidas pedagógicas, acuerdos).

## Para recordar
- Para debilitar un argumento, rompa la conexión entre premisas y conclusión.
- Para fortalecerlo, agregue evidencia o descarte otras explicaciones.
""",
    # ------------------------------------------------------------------ Saberes de matemáticas
    'mat01': """
## Otro ejemplo resuelto (MCD)
> Hay 48 lápices y 36 borradores para armar kits iguales, sin que sobre nada, con el mayor número de kits posible. MCD(48, 36) = 12: se arman **12 kits**, cada uno con 4 lápices y 3 borradores.

## Practique
?? ¿0,2525… es racional o irracional? || **Racional**: es periódico; equivale a 25/99.
?? ¿Cuál es el MCM de 8 y 12? || 8 = 2³, 12 = 2²·3 → MCM = 2³·3 = **24**.
?? ¿Cuánto es 2³ · 2⁻⁵? || 2³⁺⁽⁻⁵⁾ = 2⁻² = **1/4**.

## Para recordar
- Repartir en partes iguales lo más grandes posible → MCD. Volver a coincidir → MCM.
- Decimal finito o periódico → racional.
""",
    'mat02': """
## Otro ejemplo resuelto (sistema)
> 3 boletas de adulto y 2 de niño cuestan $26 000; una de adulto y una de niño cuestan $10 000. Con a + n = 10 000 → a = 10 000 − n. Reemplazando: 3(10 000 − n) + 2n = 26 000 → 30 000 − n = 26 000 → n = **$4000** y a = **$6000**.

## Practique
?? Factorice x² − 7x + 12. || Dos números que suman −7 y multiplican 12: −3 y −4 → **(x − 3)(x − 4)**.
?? ¿Cuántas soluciones reales tiene x² + 2x + 5 = 0? || Δ = 4 − 20 = −16 < 0: **ninguna**.
?? Resuelva 3(x − 2) = 2x + 5. || 3x − 6 = 2x + 5 → **x = 11**.

## Para recordar
- Siempre verifique reemplazando en la ecuación original.
- El discriminante dice cuántas soluciones hay antes de calcularlas.
""",
    'mat03': """
## Otro ejemplo resuelto (exponencial)
> Un cultivo empieza con 500 bacterias y se duplica cada hora: N(t) = 500 · 2ᵗ. A las 4 horas hay 500 · 16 = **8000** bacterias. En un modelo lineal se sumaría lo mismo cada hora; aquí se **multiplica** por 2.

## Practique
?? ¿Cuál es la pendiente de la recta que pasa por (1, 3) y (4, 9)? || (9 − 3)/(4 − 1) = **2**.
?? ¿Cuál es el vértice de f(x) = x² − 6x + 5? || x = 6/2 = 3; f(3) = 9 − 18 + 5 = −4 → **(3, −4)**, un mínimo.
?? ¿Cuánto vale log₂ 32? || 2⁵ = 32 → **5**.
?? ¿Cuál es el dominio de f(x) = √(x − 4)? || x − 4 ≥ 0 → **x ≥ 4**.

## Para recordar
- Lineal suma lo mismo; exponencial multiplica por lo mismo.
- Optimizar una cuadrática: el máximo o el mínimo está en el vértice.
""",
    'mat04': """
## Otro ejemplo resuelto (semejanza)
> Un poste de 2 m proyecta una sombra de 1,5 m y, a la misma hora, un árbol proyecta una sombra de 6 m. Los triángulos son semejantes: h / 6 = 2 / 1,5 → h = **8 m**.

## Practique
?? ¿Cuánto suman los ángulos internos de un hexágono? || (6 − 2) · 180° = **720°**.
?? Un triángulo rectángulo tiene catetos de 6 y 8. ¿Cuánto mide la hipotenusa? || √(36 + 64) = **10**.
?? Si el radio de un círculo se triplica, ¿qué pasa con el área? || Se multiplica por 3² = **9**.
?? ¿Cuál es el volumen de un cono de radio 3 cm y altura 4 cm? || π · 9 · 4 / 3 = **12π ≈ 37,7 cm³**.

## Para recordar
- Razón de semejanza k: longitudes × k, áreas × k², volúmenes × k³.
- Cono y pirámide: un tercio del cilindro o del prisma.
""",
    'mat05': """
## Otro ejemplo resuelto (ley de cosenos)
> Dos lados de un terreno miden 5 m y 8 m y forman un ángulo de 60°. El tercer lado: c² = 25 + 64 − 2 · 5 · 8 · cos 60° = 89 − 40 = 49 → c = **7 m**.

## Practique
?? Si sen θ = 3/5 y θ es agudo, ¿cuánto vale cos θ? || sen² + cos² = 1 → cos θ = √(1 − 9/25) = **4/5**.
?? ¿Cuánto son 90° en radianes? || 90 · π/180 = **π/2**.
?? Desde 10 m de la base de un edificio, se ve la parte alta con un ángulo de elevación de 45°. ¿Qué altura tiene? || altura = 10 · tan 45° = **10 m**.

## Para recordar
- SOH-CAH-TOA en el triángulo rectángulo; ley de senos o de cosenos en cualquier triángulo.
- Revise si la calculadora está en grados o en radianes.
""",
    'mat06': """
## Otro ejemplo resuelto (dispersión)
> Datos: 2, 4, 6. Media = 4. Distancias al cuadrado: 4, 0, 4. Varianza (poblacional) = 8/3 ≈ 2,67; desviación estándar ≈ **1,63**. Si los datos fueran 4, 4, 4, la desviación sería 0: no hay dispersión. (Con una muestra se divide entre n − 1.)

## Practique
?? ¿Cuál es la mediana de 7, 3, 9, 5? || Ordenados: 3, 5, 7, 9 → (5 + 7)/2 = **6**.
?? Si a todos los datos se les suma 5, ¿qué pasa con la media y con la desviación estándar? || La media **sube 5**; la desviación **no cambia**.
?? ¿Cuál es el rango de 12, 18, 7, 25? || 25 − 7 = **18**.

## Para recordar
- Con datos extremos, la mediana describe mejor lo típico que la media.
- Desviación estándar: en las mismas unidades de los datos.
""",
    'mat07': """
## Otro ejemplo resuelto (tabla de doble entrada)
> De 100 estudiantes, 60 hacen deporte y de ellos 45 aprobaron; de los 40 que no hacen deporte, 20 aprobaron. P(aprobó | hace deporte) = 45/60 = **0,75**. P(hace deporte | aprobó) = 45/65 ≈ **0,69**. No son lo mismo: cambia el grupo de referencia.

## Practique
?? Se lanzan dos dados. ¿Cuál es la probabilidad de que sumen 7? || 6 casos de 36 → **1/6**.
?? ¿Cuántas claves de 3 dígitos distintos se forman con los dígitos 0 a 9? || 10 · 9 · 8 = **720**.
?? P(A) = 0,5; P(B) = 0,4 y P(A y B) = 0,2. ¿Cuánto es P(A o B)? ¿Son independientes? || P(A o B) = 0,5 + 0,4 − 0,2 = **0,7**. Sí son independientes: 0,5 · 0,4 = 0,2.

## Para recordar
- P(A | B): el denominador es el grupo B.
- Independientes: P(A y B) = P(A) · P(B).
""",
    'mat08': """
## Otros ejemplos resueltos
> **Máximos y mínimos.** f(x) = x³ − 3x. f′(x) = 3x² − 3 = 0 → x = ±1. Con f″(x) = 6x: en x = 1, f″ > 0 → **mínimo** (f = −2); en x = −1, f″ < 0 → **máximo** (f = 2).

> **Integral definida.** ∫₀² 3x² dx = [x³]₀² = 8 − 0 = **8**.

## Practique
?? Derive f(x) = 4x³ − 2x + 7. || f′(x) = **12x² − 2**.
?? ¿Cuánto vale lím (3x + 1)/(x − 2) cuando x → ∞? || Se comparan los términos de mayor grado: **3**.
?? Calcule ∫₁³ 2x dx. || [x²]₁³ = 9 − 1 = **8**.

## Para recordar
- Derivada = razón de cambio instantánea = pendiente de la tangente.
- Integral definida = F(b) − F(a).
""",
    # ------------------------------------------------------------------ Competencias pedagógicas
    'ped01': """
## Practique: ¿qué enfoque es?
?? La docente da pistas y va retirando la ayuda a medida que el estudiante avanza. || **Andamiaje** dentro de la zona de desarrollo próximo (enfoque sociocultural).
?? Se dan puntos por cada respuesta correcta para fijar las tablas de multiplicar. || **Conductismo**: refuerzo de una conducta con práctica y recompensa.
?? El docente plantea un experimento cuyo resultado contradice lo que los estudiantes creían y lo discuten. || **Constructivismo**: un conflicto cognitivo que desequilibra sus ideas para reconstruirlas.

## Caso para analizar
> En una clase de ciencias, los estudiantes creen que los objetos pesados caen más rápido. La docente no da la respuesta: deja que predigan, prueben con dos objetos y expliquen lo que vieron. Parte de sus ideas previas y las pone a prueba: es aprendizaje significativo y constructivista.

## Para recordar
- La respuesta correcta suele partir de lo que el estudiante sabe y lo pone a hacer y explicar.
""",
    'ped02': """
## Practique
?? «Los estudiantes resumen en un mapa conceptual lo aprendido en la unidad.» ¿A qué momento de la secuencia corresponde? || Al **cierre**: síntesis de lo aprendido.
?? ¿Está bien escrito el objetivo «que los estudiantes conozcan la célula»? || No: «conocer» no es observable. Mejor: «**describir** la función de las partes de la célula a partir de un modelo».
?? Según el diseño inverso, ¿qué se define antes de las actividades? || La **evidencia de aprendizaje**: cómo sabré que lo lograron.

## Caso para analizar
> Un grupo de grado 6 tiene estudiantes que leen con fluidez y otros que apenas comienzan. La mejor planeación mantiene el mismo objetivo para todos y prevé apoyos distintos: textos de diferente extensión, trabajo en parejas y preguntas de nivel creciente.

## Para recordar
- Objetivo, evidencia y actividades deben ser coherentes entre sí.
""",
    'ped03': """
## Practique
?? Una prueba corta al iniciar la unidad para saber qué recuerdan del año anterior. ¿Qué tipo de evaluación es? || **Diagnóstica**.
?? ¿Cuál es mejor retroalimentación: «Mal» o «En el paso 3 cambiaste el signo; revisa la propiedad distributiva»? || La segunda: es **específica** y dice **cómo mejorar**.
?? Según el Decreto 1290 de 2009, ¿quién aprueba el SIEE? || El **consejo directivo**.
?? ¿Cuántos desempeños tiene la escala nacional? || Cuatro: **Superior, Alto, Básico y Bajo**.

## Para recordar
- Evaluar sirve para ajustar la enseñanza, no solo para poner una nota.
- La autoevaluación y la coevaluación necesitan criterios claros.
""",
    'ped04': """
## Practique
?? Entregar en audio un texto a un estudiante con dislexia, con la misma meta de comprensión. ¿Es un ajuste razonable? || **Sí**: cambia el acceso, no la meta.
?? Evaluar a un estudiante con discapacidad solo con la mitad de los temas, sin PIAR ni análisis. ¿Es correcto? || **No**: los ajustes se definen en el PIAR y no consisten en bajar la meta.
?? Permitir que expliquen lo aprendido con un video, un dibujo o un texto. ¿Qué principio del DUA aplica? || **Varias formas de expresión**.

## Caso para analizar
> Llega a grado 4 un estudiante sordo que usa lengua de señas. Lo inclusivo es planear con apoyos visuales, coordinar con los apoyos que disponga la entidad territorial y construir el PIAR con la familia; no enviarlo a otra institución.

## Para recordar
- La escuela se ajusta al estudiante, no al revés.
""",
    'ped05': """
## Practique
?? «Estudia para el examen porque le prometieron un premio.» ¿Qué tipo de motivación es? || **Extrínseca**.
?? ¿Qué elogio favorece más la motivación: «eres muy inteligente» o «probaste otra estrategia y funcionó»? || El segundo: reconoce el **esfuerzo y la estrategia**.
?? Una tarea que casi nadie logra ni con ayuda, ¿motiva? || No: un reto **alcanzable** motiva; uno imposible frustra.

## Caso para analizar
> Un curso de grado 10 dice que la química «no sirve para nada». El docente propone analizar las etiquetas de los productos de aseo de sus casas para decidir cuáles no deben mezclarse. Da sentido y autonomía a la misma temática.

## Para recordar
- Sentido, reto adecuado, autonomía y sentirse capaz.
""",
    'ped06': """
## Practique
?? Cada integrante estudia un tipo de ecosistema, se reúne con los «expertos» de otros grupos y luego lo enseña en su grupo. ¿Qué estrategia es? || **Rompecabezas**.
?? En un grupo, una estudiante hace todo y los demás copian. ¿Qué elemento falta? || **Interdependencia positiva** y **responsabilidad individual**.
?? ¿Cómo evaluar un trabajo cooperativo de forma justa? || Combinar evidencia **individual** (una pregunta, una explicación) con el producto del grupo.

## Para recordar
- Trabajar en grupo no es lo mismo que aprender en cooperación: se diseña y se enseña.
""",
    'ped07': """
## Practique
?? Dos estudiantes se empujan una vez por un turno en la fila, sin lesiones. ¿Qué se hace? || Se maneja en el aula: diálogo, acuerdo de reparación y registro, según el manual (suele ser una **situación tipo I**).
?? Un estudiante recibe mensajes ofensivos todos los días en un grupo del curso. ¿Qué se hace? || Es posible **ciberacoso**: se protege al estudiante, se informa a coordinación y se **activa la ruta** del manual.
?? Ante una pelea en el salón, ¿cuál es la primera acción? || **Separar y garantizar la seguridad**; luego escuchar a cada parte.

## Para recordar
- Prevenir con acuerdos y buenas clases; corregir la conducta sin humillar a la persona.
- Lo repetido, grave o posible delito no se resuelve solo en el aula.
""",
    'ped08': """
## Practique
?? En la reunión con la familia de un estudiante con bajo rendimiento, ¿por dónde empezar? || Por **escuchar** y reconocer las **fortalezas** del estudiante; luego las evidencias.
?? Un estudiante llega con marcas de golpes y dice que fue en casa. ¿Basta con citar a la familia? || **No**: hay indicios de vulneración de derechos; se **activa la ruta** y se reporta a la autoridad competente.
?? ¿Cuándo avisar a la familia de que algo va mal? || **Oportunamente**, en cuanto se detecta, no al final del periodo.

## Para recordar
- Acuerdos escritos con responsables y fecha de revisión.
""",
    'ped09': """
## Practique
?? Los resultados muestran muchos estudiantes en el nivel más bajo de una competencia. ¿Qué se hace primero? || **Analizar en equipo** qué aprendizajes fallan y por qué, antes de decidir acciones.
?? ¿Con quién conviene comparar los resultados del colegio? || Con sus **años anteriores** y con **colegios de contexto similar**.
?? ¿Es buena estrategia dedicar el año a hacer solo simulacros? || **No**: entrenar para la prueba no reemplaza enseñar los aprendizajes que se evalúan.

## Caso para analizar
> En lectura crítica los estudiantes fallan al identificar la tesis. El área de lenguaje acuerda trabajar textos de opinión reales en todos los grados, con una rúbrica común, y revisar el avance cada periodo. Decisión basada en datos, con seguimiento.
""",
    # ------------------------------------------------------------------ Gestión escolar
    'ges01': """
## Practique: ¿a qué área de gestión corresponde?
?? Infraestructura y mantenimiento de la planta física. || **Administrativa y financiera**.
?? Escuela de familias. || **De la comunidad** (proyección a la comunidad).
?? Plan de estudios y criterios de evaluación. || **Académica** (diseño pedagógico).
?? Clima escolar y gobierno escolar. || **Directiva**.

## Caso para analizar
> La autoevaluación muestra que las familias no conocen el SIEE. El plan de mejoramiento define una meta («80 % de las familias informadas al terminar el primer periodo»), acciones (talleres y resumen impreso), responsables, recursos y una fecha de revisión.

## Para recordar
- Primero la autoevaluación con evidencias; después el plan; siempre el seguimiento.
""",
    'ges03': """
## Practique
?? ¿Qué hace formativa una observación de clase? || Que se **acuerda** con el docente, tiene un **propósito** claro y termina en una **retroalimentación** respetuosa con compromisos.
?? ¿Para qué sirven las comisiones de evaluación y promoción? || Para analizar los casos de estudiantes con dificultades y **recomendar planes de apoyo**, según el SIEE.
?? Un área tiene alta reprobación. ¿Qué hace el coordinador primero? || Analizar con el equipo **causas pedagógicas** (evaluaciones, planeación, prácticas) antes de decidir.

## Para recordar
- El centro es que los estudiantes aprendan: currículo, prácticas, aula y seguimiento.
""",
    'ges04': """
## Practique: ¿qué estilo es?
?? El rector anuncia el nuevo horario sin consultar y exige cumplirlo desde mañana. || **Autoritario**.
?? El coordinador deja que cada docente haga lo que quiera y no hace seguimiento. || **Laissez-faire**.
?? La directiva forma a los jefes de área para que lideren el análisis de resultados en sus equipos. || **Liderazgo distribuido** (transformacional).

## Caso para analizar
> Los docentes desconfían de las observaciones de clase. El coordinador empieza por invitar a que lo observen a él en una clase, acuerda los criterios con el equipo y comparte lo que aprendió. Construye confianza antes de exigir.

## Para recordar
- Liderar es poner el aprendizaje en el centro y decidir con datos.
""",
    'ges05': """
## Practique
?? Llega una docente nueva a mitad de año. ¿Qué proceso corresponde? || **Inducción**: PEI, manual de convivencia, SIEE y rutas del colegio.
?? La evaluación de desempeño muestra que varios docentes tienen dificultades con la evaluación formativa. ¿Qué se hace? || Incluirlo en el **plan de formación** a partir de esa necesidad.
?? Un docente incumple acuerdos varias veces. ¿Cuál es el primer paso? || **Diálogo privado** con hechos concretos y un compromiso escrito; lo formal, solo si persiste.

## Para recordar
- La evaluación de desempeño es para mejorar, con evidencias y retroalimentación.
""",
    'ges06': """
## Practique: ¿qué proceso de la gestión de la comunidad es?
?? El plan escolar de gestión del riesgo ante sismos e inundaciones. || **Prevención de riesgos** (físicos).
?? El servicio social estudiantil en la biblioteca del barrio. || **Proyección a la comunidad**.
?? La atención a estudiantes migrantes y a víctimas del conflicto. || **Inclusión**.

## Caso para analizar
> Llega una familia migrante sin todos sus documentos. Lo adecuado es garantizar el derecho a la educación del estudiante, orientar a la familia sobre los trámites y articular con las entidades competentes, en lugar de negar el cupo.

## Para recordar
- Articular con las entidades según su competencia; el colegio no actúa solo.
""",
    'ges07': """
## Practique
?? ¿Cuál de estas es una alerta temprana de deserción: buenas notas o ausencias repetidas? || **Ausencias repetidas**, junto con bajas notas en varias áreas y cambios bruscos de conducta.
?? Un estudiante de 15 años está en grado 5. ¿Qué estrategia ayuda? || Un **modelo educativo flexible** para estudiantes en extraedad, con acompañamiento.
?? ¿Para qué sirve el SIMPADE? || Para **registrar y analizar** el riesgo de deserción y hacer seguimiento.

## Para recordar
- Actuar de inmediato: contacto con la familia ante las primeras ausencias.
""",
    # ------------------------------------------------------------------ Convivencia escolar
    'con02': """
## Practique: ¿acoso o conflicto?
?? Dos estudiantes de la misma edad discuten un día por quién usa el computador. || **Conflicto** ocasional entre iguales.
?? Un grupo aísla y se burla de una compañera todos los días y ella no logra defenderse. || **Acoso**: intencional, repetido y con desequilibrio de poder.
?? ¿Cuál es el primer paso ante un caso de acoso? || **Proteger** a quien es víctima y creerle.
?? ¿Por qué se trabaja con todo el grupo? || Porque los **espectadores** sostienen o frenan el acoso.

## Para recordar
- No se resuelve con «dense la mano»: hay protocolo, familias, comité y seguimiento.
""",
    'con03': """
## Practique
?? Se sanciona a un estudiante sin escucharlo. ¿Qué garantía falta? || La oportunidad de presentar **descargos** y pruebas.
?? Por llegar tarde una vez se suspende a un estudiante una semana. ¿Qué principio se vulnera? || La **proporcionalidad**.
?? ¿Qué artículo de la Constitución consagra el debido proceso? || El **artículo 29**.

## Caso para analizar
> Se acusa a un estudiante de dañar un equipo. El coordinador le comunica los hechos a él y a su familia, escucha sus descargos, revisa pruebas, decide de forma motivada según el manual y le informa cómo puede recurrir. Así se respeta el debido proceso.
""",
    'con04': """
## Practique
?? Después de un daño, ¿qué pregunta es restaurativa: «¿qué norma violaste?» o «¿a quién afectó lo que hiciste?» || La segunda: pone el foco en el **daño y la reparación**.
?? ¿Se debe poner a negociar a la víctima de acoso con el agresor? || **No**: hay desequilibrio de poder; primero se protege y se aplica el protocolo.
?? ¿Qué debe tener un acuerdo de reparación? || Ser **concreto, verificable** y con **seguimiento**.

## Caso para analizar
> En un círculo, el curso habla de las burlas por la forma de hablar de un compañero que llegó de otra región. Escuchan cómo se siente, acuerdan normas de respeto y revisan en dos semanas cómo va. Es una práctica restaurativa preventiva.
""",
    'con05': """
## Practique
?? ¿Quién adopta el manual de convivencia? || El **consejo directivo**, tras una construcción participativa.
?? ¿Puede el manual sancionar a un estudiante por su corte de cabello? || En general **no**: la Corte Constitucional ha protegido el libre desarrollo de la personalidad frente a esas normas.
?? ¿Qué situaciones debe clasificar el manual según la Ley 1620? || Situaciones **tipo I, II y III**, con su protocolo.

## Para recordar
- El manual está por debajo de la Constitución y la ley, y se revisa periódicamente.
""",
    # ------------------------------------------------------------------ Comunes
    'cmn01': """
## Practique
?? ¿Cuántas placas hay con 2 letras (de 26) seguidas de 3 dígitos? || 26 · 26 · 10 · 10 · 10 = **676 000**.
?? En una bolsa con 3 rojas y 2 azules se sacan dos sin reposición. ¿Probabilidad de dos azules? || 2/5 · 1/4 = **1/10**.
?? ¿Cuántos comités de 2 personas se forman entre 5? || 5 · 4 / 2 = **10**.

## Para recordar
- Primero decida si importa el orden; después cuente.
""",
    'cmn02': """
## Practique
?? Un indicador pasó de 50 % a 60 %. ¿Cuántos puntos porcentuales subió y cuánto en términos relativos? || **10 puntos**; relativo: 10/50 = **20 %**.
?? Un grupo de 40 estudiantes tiene promedio 70 y otro de 10, promedio 80. ¿Promedio de los 50? || (2800 + 800) / 50 = **72**.
?? De 80 estudiantes, 50 juegan fútbol, 40 baloncesto y 15 ambos. ¿Cuántos no juegan ninguno? || 50 + 40 − 15 = 75 → **5**.

## Para recordar
- Lea qué representa cada número antes de operar.
- Descarte conclusiones que van más allá de los datos.
""",
    'cmn03': """
## Practique
?? ¿Cuántas botellas de 250 mL se llenan con 2,5 L? || 2500 / 250 = **10**.
?? ¿Cuántos m/s son 72 km/h? || 72 000 m / 3600 s = **20 m/s**.
?? ¿Cuántos buses de 30 puestos se necesitan para 130 estudiantes? || 130 / 30 ≈ 4,33 → hacia arriba: **5 buses**.
?? ¿Cuántos cm² son 3 m²? || 3 · 10 000 = **30 000 cm²**.

## Para recordar
- Unifique unidades antes de calcular; en áreas, el factor va al cuadrado.
""",
    'cmn08': """
## Practique
?? Una madre exige cambiar la nota de su hijo «porque él sí estudió». ¿Qué hace el docente? || Escucha, muestra las **evidencias y los criterios del SIEE**, propone un plan de apoyo y, si no hay acuerdo, explica el **conducto regular**.
?? ¿Se puede comentar con otra familia el caso de un estudiante? || **No**: se protegen los datos y la intimidad del estudiante.
?? ¿Qué deja por escrito una reunión con la familia? || Los **compromisos** de la familia, del estudiante y del docente, y la fecha de revisión.

## Para recordar
- Escuchar, informar con evidencias, acordar y hacer seguimiento.
""",
    'cmn09': """
## Practique
?? Un estudiante reclama su nota directamente ante el consejo directivo. ¿Qué se le orienta? || Que siga el **conducto regular**: primero el docente, luego las instancias del SIEE.
?? ¿Puede el coordinador cambiar una nota por su cuenta? || **No**: se revisa con el docente y por las instancias del SIEE.
?? ¿Qué debe hacer el docente cuando el reclamo es formal? || **Responder por escrito**, con los criterios y la evidencia.

## Para recordar
- Criterios conocidos desde el inicio previenen la mayoría de los reclamos.
""",
    'cmn11': """
## Practique
?? Un colega deja de asistir a las reuniones de área. ¿Cuál es el primer paso? || **Hablar directamente** con él, en privado y con respeto.
?? Usted no está de acuerdo con la forma de evaluar de un colega del mismo grado. ¿Dónde se resuelve? || En la **reunión de área**, acordando criterios comunes.
?? Un estudiante pide su opinión sobre otro docente. ¿Qué hace? || Escucha **sin desautorizar** al colega y lo orienta a dialogar con él o con su director de grupo.

## Para recordar
- Primero el diálogo directo, luego el área, después la coordinación.
""",
    'coo00': """
## Practique
?? Un docente reporta que un grupo no avanza. ¿Qué respuesta refleja mejor el rol del coordinador? || Revisar con el docente **datos y evidencias**, observar con acuerdo previo y construir juntos un plan de apoyo con seguimiento.
?? Hay una agresión repetida entre estudiantes. ¿Qué hace el coordinador? || Aplica el **manual de convivencia**, activa la **ruta** y lleva el caso al comité escolar de convivencia si corresponde.
?? ¿Qué opción suele ser incorrecta en las preguntas de directivos? || La que **sanciona de inmediato**, ignora el problema o lo pasa a otro sin acompañar.

## Para recordar
- Institucional, participativo, con causas y datos, y respetando derechos y debido proceso.
""",
}
