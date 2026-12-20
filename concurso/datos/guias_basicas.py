"""Guías de competencias básicas: razonamiento cuantitativo y lectura crítica (sirven a todas las rutas)."""

GUIAS = [
    # --- Razonamiento cuantitativo ---------------------------------------------------------------------------------
    {
        'clave': 'bas01', 'seccion': 'basicas', 'tema': 'Porcentajes',
        'titulo': 'Porcentajes: aumentos, descuentos y porcentajes sucesivos',
        'resumen': 'Calcular el p % de una cantidad, el porcentaje de cambio y los descuentos encadenados.',
        'contenido': """
## Lo esencial
- El **p %** de N es N · p/100. El 15 % de 80 es 80 · 0,15 = 12.
- **Aumentar** un p %: multiplicar por (1 + p/100). **Descontar** un p %: multiplicar por (1 − p/100).
- **Porcentaje de cambio** = (valor nuevo − valor inicial) / valor inicial × 100.

## Porcentajes sucesivos
Los porcentajes encadenados **se multiplican, no se suman**.

> **Ejemplo resuelto.** Un artículo sube 20 % y luego baja 20 %. ¿Queda igual? 1,20 · 0,80 = 0,96. Queda en el 96 % del precio inicial: **bajó 4 %**.

## Hallar el valor inicial
Si después de un descuento del 25 % se pagan $60 000, el precio era 60 000 / 0,75 = **$80 000** (no 60 000 + 25 %).

## Trampas frecuentes
- Sumar dos descuentos (10 % + 20 % no es 30 %: es 1 − 0,9·0,8 = 28 %).
- Calcular el porcentaje de cambio sobre el valor final en lugar del inicial.
- Confundir «puntos porcentuales» (de 40 % a 50 % son 10 puntos) con porcentaje de cambio (un 25 % más).
""",
    },
    {
        'clave': 'bas02', 'seccion': 'basicas', 'tema': 'Razones',
        'titulo': 'Razones: comparar cantidades',
        'resumen': 'Qué es una razón, cómo se simplifica y cómo se reparte una cantidad en una razón dada.',
        'contenido': """
Una **razón** a : b compara dos cantidades por cociente. «Hay 3 niñas por cada 2 niños» es la razón 3 : 2.

## Repartir en una razón
Para repartir N en la razón a : b, se divide N en (a + b) partes iguales.

> **Ejemplo resuelto.** Se reparten 450 libros entre dos sedes en razón 4 : 5. Partes: 4 + 5 = 9; cada parte = 450/9 = 50. Sede A: 4·50 = **200**; sede B: 5·50 = **250**.

## Razón parte-parte y parte-todo
Si niñas : niños = 3 : 2, entonces las niñas son 3/5 del curso (parte-todo), no 3/2.

## Escalas
Una escala 1 : 50 000 significa que 1 cm en el mapa son 50 000 cm = 500 m en la realidad.

## Trampas frecuentes
- Confundir la razón parte-parte con la fracción del total.
- Invertir el orden: 3 : 2 no es lo mismo que 2 : 3.
""",
    },
    {
        'clave': 'bas03', 'seccion': 'basicas', 'tema': 'Proporcionalidad',
        'titulo': 'Proporcionalidad directa e inversa',
        'resumen': 'Cómo reconocer cada tipo y resolver con regla de tres sin equivocarse.',
        'contenido': """
## Directa
Si una magnitud se duplica y la otra también, son **directamente proporcionales**: su **cociente** es constante (y = kx). Ejemplo: cantidad de cuadernos y precio total.

## Inversa
Si una se duplica y la otra se reduce a la mitad, son **inversamente proporcionales**: su **producto** es constante (x · y = k). Ejemplo: número de trabajadores y días para terminar una obra.

> **Ejemplo resuelto.** 6 docentes califican unas pruebas en 10 horas. ¿Cuánto tardan 4 docentes al mismo ritmo? Menos docentes → más tiempo: es inversa. 6 · 10 = 4 · t → t = **15 horas**.

## Antes de la regla de tres, pregúntese
*«Si una aumenta, ¿la otra aumenta o disminuye?»* La respuesta le dice si multiplica en cruz (directa) o en línea (inversa).

## Regla de tres compuesta
Analice cada magnitud frente a la incógnita por separado, manteniendo fijas las demás.

## Trampas frecuentes
- Aplicar regla de tres directa a todo.
- Suponer proporcionalidad donde no la hay: la edad y la estatura no son proporcionales.
""",
    },
    {
        'clave': 'bas04', 'seccion': 'basicas', 'tema': 'Promedios',
        'titulo': 'Promedios simples y ponderados',
        'resumen': 'Cómo calcular un promedio, qué pasa al agregar un dato y cómo funcionan los pesos.',
        'contenido': """
## Promedio simple
Suma de los datos entre la cantidad de datos. Si conoce el promedio y la cantidad, conoce la **suma**: suma = promedio × cantidad. Esta idea resuelve casi todos los problemas.

> **Ejemplo resuelto.** El promedio de 4 notas es 3,5. ¿Qué nota necesita en la quinta para quedar con 3,8? Suma actual = 14. Suma necesaria = 3,8 · 5 = 19. Necesita **5,0**.

## Promedio ponderado
Cada dato pesa distinto: Σ(dato × peso) / Σ(pesos).
Si una evaluación vale 60 % y la otra 40 %, con notas 3,0 y 4,5: 3,0·0,6 + 4,5·0,4 = 1,8 + 1,8 = **3,6**.

## Promedio de grupos
El promedio de dos grupos **no** es el promedio de sus promedios, salvo que tengan el mismo tamaño. Hay que ponderar por el número de personas.

## Trampas frecuentes
- Promediar promedios de grupos de distinto tamaño.
- Olvidar que los pesos deben sumar 100 %.
""",
    },
    {
        'clave': 'bas05', 'seccion': 'basicas', 'tema': 'Secuencias',
        'titulo': 'Secuencias y patrones',
        'resumen': 'Progresiones aritméticas y geométricas y cómo descubrir la regla de una sucesión.',
        'contenido': """
## Cómo atacar una secuencia
1. Mire las **diferencias** entre términos seguidos. Si son iguales, es aritmética.
2. Si no, mire los **cocientes**. Si son iguales, es geométrica.
3. Si no, mire las diferencias de las diferencias, o si alternan dos patrones.

## Progresión aritmética
Se suma siempre d: aₙ = a₁ + (n − 1)·d. Suma de los n primeros términos: n·(a₁ + aₙ)/2.

## Progresión geométrica
Se multiplica siempre por r: aₙ = a₁ · rⁿ⁻¹.

> **Ejemplo resuelto.** 3, 7, 11, 15… ¿Cuál es el término 20? d = 4. a₂₀ = 3 + 19·4 = **79**.

## Patrones figurales
Cuente cuántos elementos tiene cada figura y busque la regla numérica; dibujar la figura siguiente ayuda a comprobarla.

## Trampas frecuentes
- Usar n en lugar de (n − 1) en la fórmula del término general.
- Quedarse con la primera regla que funciona para dos términos sin comprobar el tercero.
""",
    },
    {
        'clave': 'bas06', 'seccion': 'basicas', 'tema': 'Lógica',
        'titulo': 'Razonamiento lógico',
        'resumen': 'Conectivos, condicionales, negaciones y deducciones a partir de premisas.',
        'contenido': """
## El condicional «si P, entonces Q»
- Solo es falso cuando P es verdadero y Q es falso.
- **Contrarrecíproco** (equivalente): «si no Q, entonces no P».
- **No** equivale a su recíproco («si Q, entonces P») ni a su inverso («si no P, entonces no Q»).

> **Ejemplo.** «Si llueve, el patio se moja.» El patio está seco → se concluye que **no llovió**. Pero si el patio está mojado, no se puede concluir que llovió (pudieron lavarlo).

## Negaciones
- La negación de «todos los estudiantes aprobaron» es «**al menos uno** no aprobó» (no «ninguno aprobó»).
- La negación de «P y Q» es «no P **o** no Q»; la de «P o Q» es «no P **y** no Q».

## Problemas de ordenar o asignar
Haga una tabla con las personas y las opciones, y marque con ✗ lo que cada pista descarta. Empiece por las pistas más restrictivas.

## Trampas frecuentes
- Concluir el recíproco (afirmar el consecuente).
- Negar «todos» con «ninguno».
""",
    },
    {
        'clave': 'bas07', 'seccion': 'basicas', 'tema': 'Problemas',
        'titulo': 'Resolver problemas en cuatro pasos',
        'resumen': 'Un método para no perderse en problemas con texto largo y varios datos.',
        'contenido': """
## Los cuatro pasos
1. **Entender.** ¿Qué me preguntan? ¿Qué datos tengo? ¿Sobra o falta alguno? Subraye la pregunta.
2. **Planear.** ¿Se parece a un problema que ya resolví? ¿Sirve una tabla, un dibujo o una ecuación?
3. **Ejecutar.** Haga las cuentas con cuidado y con unidades.
4. **Revisar.** ¿La respuesta tiene sentido? ¿Responde exactamente lo que se preguntó?

> **Ejemplo resuelto.** Un colegio compra 3 paquetes de hojas y 2 de marcadores por $54 000. Un paquete de marcadores cuesta $6000 más que uno de hojas. ¿Cuánto cuesta el de hojas? Sea h: 3h + 2(h + 6000) = 54 000 → 5h = 42 000 → h = **$8400**. Revisión: 3·8400 + 2·14 400 = 25 200 + 28 800 = 54 000 ✓.

## Estrategias útiles
- **Probar con las opciones**: reemplace cada una y vea cuál cumple.
- **Casos simples**: pruebe con números pequeños para descubrir la regla.
- **Trabajar hacia atrás** cuando conoce el resultado final.

## Trampas frecuentes
- Responder un dato intermedio (el precio de los marcadores en vez del de las hojas).
- Mezclar unidades (minutos y horas).
""",
    },
    # --- Lectura crítica -------------------------------------------------------------------------------------------
    {
        'clave': 'lec01', 'seccion': 'lectura', 'tema': 'Idea principal',
        'titulo': 'Encontrar la idea principal',
        'resumen': 'Cómo distinguir la idea que organiza el texto de los ejemplos y los detalles.',
        'contenido': """
La **idea principal** es la que el texto entero desarrolla; si se quita, lo demás pierde sentido. Los ejemplos, datos y anécdotas están para sostenerla.

## Cómo encontrarla
- Pregúntese: *¿de qué habla el texto?* (el tema) y *¿qué dice de eso?* (la idea).
- Mire el primer y el último párrafo: suelen plantearla y retomarla.
- Resuma cada párrafo en una frase y busque qué tienen en común.

## Cómo descartar opciones
- **Demasiado específica:** habla solo de un ejemplo o de un párrafo.
- **Demasiado general:** podría ser la idea de muchos textos distintos.
- **Dice algo que el texto no dice**, aunque sea cierto en la vida real.

> **Ejemplo.** Un texto cuenta tres experiencias de colegios que bajaron la deserción con tutorías entre estudiantes. La idea principal no es «un colegio de Boyacá hizo tutorías» (detalle) ni «la educación es importante» (muy general), sino «las tutorías entre pares pueden ayudar a reducir la deserción».

## Trampas frecuentes
- Elegir la opción con la frase más llamativa del texto.
- Confundir el tema (una palabra) con la idea (una afirmación).
""",
    },
    {
        'clave': 'lec02', 'seccion': 'lectura', 'tema': 'Tesis',
        'titulo': 'Identificar la tesis de un texto argumentativo',
        'resumen': 'La postura del autor y cómo diferenciarla de los argumentos y de las posturas que critica.',
        'contenido': """
En un texto argumentativo, la **tesis** es la **postura que el autor defiende**. Los **argumentos** son las razones que da para sostenerla.

## Señales que ayudan
- Expresiones como *considero que*, *es necesario*, *en realidad*, *lo que proponemos*, *por tanto*.
- Muchas veces el autor presenta primero una opinión ajena («se suele decir que…») y luego la contradice con su tesis («pero…»).

> **Ejemplo.** «Muchos creen que prohibir el celular en clase acaba con la distracción. Sin embargo, la distracción nace de clases sin desafío. Un aula con tareas retadoras compite mejor que cualquier prohibición.» La tesis **no** es prohibir el celular: es que **la clave está en el diseño de clases retadoras**.

## Cómo comprobar
Pregúntese: *¿todo lo demás del texto sirve para convencerme de esto?* Si la respuesta es sí, encontró la tesis.

## Trampas frecuentes
- Tomar como tesis la opinión que el autor cita para refutarla.
- Confundir un argumento con la tesis.
""",
    },
    {
        'clave': 'lec03', 'seccion': 'lectura', 'tema': 'Función de un enunciado',
        'titulo': 'Reconocer la función de un enunciado',
        'resumen': 'Para qué está una frase en el texto: ejemplificar, concluir, contrastar, definir…',
        'contenido': """
Además de qué dice una frase, las pruebas preguntan **para qué está** en el texto.

## Funciones frecuentes
- **Plantear** el problema o el tema.
- **Ejemplificar:** *por ejemplo*, *como ocurre en*, *es el caso de*.
- **Contrastar u objetar:** *sin embargo*, *pero*, *en cambio*, *no obstante*.
- **Explicar una causa:** *porque*, *ya que*, *debido a*.
- **Concluir:** *por tanto*, *en consecuencia*, *así*.
- **Definir** o **aclarar** un término.
- **Concesión:** reconocer algo de la postura contraria antes de rebatirla (*si bien…*, *aunque…*).

> **Ejemplo.** «Si bien las tareas en casa refuerzan hábitos, su exceso reduce el tiempo de juego y descanso.» La primera parte es una **concesión**: el autor admite una ventaja antes de presentar su objeción.

## Cómo responder
Lea la frase anterior y la siguiente: la función se ve en cómo se relaciona con ellas, no en la frase sola.

## Trampas frecuentes
- Responder qué dice la frase en vez de qué hace en el texto.
- Ignorar los conectores, que son la pista principal.
""",
    },
    {
        'clave': 'lec04', 'seccion': 'lectura', 'tema': 'Evaluar argumentos',
        'titulo': 'Evaluar argumentos y detectar falacias',
        'resumen': 'Qué hace fuerte o débil un argumento y cuáles son las falacias más comunes.',
        'contenido': """
## Un argumento es fuerte si…
- Sus premisas son **verdaderas o razonables**.
- Las premisas **sí llevan** a la conclusión (hay conexión lógica).
- Se apoya en **evidencia suficiente y pertinente**, no en un solo caso.

## Falacias frecuentes
- **Generalización apresurada:** «Dos estudiantes copiaron; los jóvenes de hoy no tienen valores».
- **Ataque a la persona (ad hominem):** descalificar al que habla en vez de su argumento.
- **Falsa causa:** suponer que, porque B vino después de A, A causó B.
- **Falso dilema:** presentar solo dos opciones cuando hay más.
- **Apelación a la autoridad irrelevante** o a la mayoría («todos lo hacen»).
- **Hombre de paja:** deformar la postura contraria para rebatirla con facilidad.

> **Ejemplo.** «Desde que el colegio instaló cámaras, subieron los resultados de las pruebas; las cámaras mejoran el aprendizaje.» Es una **falsa causa**: pudieron influir muchos otros factores.

## Preguntas típicas
- *¿Qué debilita el argumento?* Busque la opción que rompe la conexión entre premisas y conclusión.
- *¿Qué lo fortalece?* La que agrega evidencia o descarta otras explicaciones.
""",
    },
]
