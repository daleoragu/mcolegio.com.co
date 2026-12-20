"""Guías del componente disciplinar de matemáticas. Texto y ejemplos propios de mcolegio."""

R = ['matematicas']

GUIAS = [
    {
        'clave': 'mat01', 'seccion': 'disciplinar', 'tema': 'Números', 'rutas': R,
        'titulo': 'Números: conjuntos, divisibilidad y operaciones',
        'resumen': 'Naturales, enteros, racionales e irracionales; MCD y MCM; potencias y raíces.',
        'contenido': """
## Los conjuntos numéricos
- **Naturales (ℕ):** 0, 1, 2, 3… sirven para contar.
- **Enteros (ℤ):** agregan los negativos. Restar siempre es posible.
- **Racionales (ℚ):** se escriben como a/b con b ≠ 0. Su expresión decimal es finita o periódica (1/3 = 0,333…).
- **Irracionales:** decimales infinitos no periódicos: √2, π, e.
- **Reales (ℝ):** racionales e irracionales juntos; llenan la recta numérica.

## Divisibilidad
- Un número es **primo** si tiene exactamente dos divisores: 1 y él mismo. El 1 **no** es primo.
- **MCD** (máximo común divisor): primos comunes con el menor exponente. Sirve para *repartir en partes iguales lo más grandes posible*.
- **MCM** (mínimo común múltiplo): primos comunes y no comunes con el mayor exponente. Sirve para *encontrar cuándo vuelven a coincidir* dos ciclos.
- Siempre se cumple: MCD(a, b) · MCM(a, b) = a · b.

> **Ejemplo resuelto.** Dos buses salen juntos; uno pasa cada 12 minutos y otro cada 18. ¿Cuándo vuelven a coincidir? 12 = 2²·3 y 18 = 2·3². MCM = 2²·3² = 36. Coinciden a los **36 minutos**.

## Potencias y raíces
- aᵐ · aⁿ = aᵐ⁺ⁿ ; aᵐ / aⁿ = aᵐ⁻ⁿ ; (aᵐ)ⁿ = aᵐⁿ ; a⁰ = 1 (a ≠ 0) ; a⁻ⁿ = 1/aⁿ.
- a^(1/n) = ⁿ√a. Por ejemplo, 8^(2/3) = (∛8)² = 4.
- √(a·b) = √a·√b, pero **√(a + b) ≠ √a + √b**.

## Errores comunes
- Creer que todo decimal infinito es irracional (0,1666… es 1/6).
- Confundir cuándo usar MCD y cuándo MCM: *repartir* → MCD; *coincidir* → MCM.
- Escribir (−3)² = −9. En realidad (−3)² = 9 y −3² = −9.
""",
    },
    {
        'clave': 'mat02', 'seccion': 'disciplinar', 'tema': 'Álgebra', 'rutas': R,
        'titulo': 'Álgebra: expresiones, ecuaciones y sistemas',
        'resumen': 'Productos notables, factorización, ecuaciones lineales y cuadráticas, sistemas 2×2.',
        'contenido': """
## Productos notables y factorización
- (a + b)² = a² + 2ab + b²
- (a − b)² = a² − 2ab + b²
- (a + b)(a − b) = a² − b² (diferencia de cuadrados)
- Factorizar es hacer el camino de vuelta: x² − 9 = (x + 3)(x − 3); x² + 5x + 6 = (x + 2)(x + 3).

## Ecuaciones lineales
Se despeja haciendo la misma operación a ambos lados. Siempre verifique reemplazando.

## Ecuaciones cuadráticas ax² + bx + c = 0
- Fórmula general: **x = (−b ± √(b² − 4ac)) / 2a**.
- El **discriminante** Δ = b² − 4ac dice cuántas soluciones reales hay: Δ > 0 dos, Δ = 0 una, Δ < 0 ninguna.
- Suma de raíces = −b/a; producto = c/a.

> **Ejemplo resuelto.** x² − 5x + 6 = 0. Buscamos dos números que sumen 5 y multipliquen 6: 2 y 3. Entonces (x − 2)(x − 3) = 0, y **x = 2 o x = 3**. Verificación: 4 − 10 + 6 = 0 ✓.

## Sistemas de dos ecuaciones
- **Sustitución:** despeje una variable y reemplácela en la otra ecuación.
- **Reducción:** multiplique para que una variable se cancele al sumar.
- Interpretación gráfica: dos rectas que se cortan (una solución), paralelas (ninguna) o la misma recta (infinitas).

## Errores comunes
- (a + b)² = a² + b² ✗ (falta 2ab).
- Dividir ambos lados por x y perder la solución x = 0.
- Olvidar el ± al sacar raíz cuadrada: x² = 16 da x = 4 **o** x = −4.
""",
    },
    {
        'clave': 'mat03', 'seccion': 'disciplinar', 'tema': 'Funciones', 'rutas': R,
        'titulo': 'Funciones: lineal, cuadrática, exponencial y logarítmica',
        'resumen': 'Dominio y rango, pendiente, vértice, crecimiento exponencial y logaritmos.',
        'contenido': """
Una **función** asigna a cada valor de entrada x **un único** valor de salida f(x). Prueba de la recta vertical: si una recta vertical corta la gráfica en dos puntos, no es función.

## Función lineal f(x) = mx + b
- **m** es la pendiente: cuánto cambia y por cada unidad de x. m = (y₂ − y₁)/(x₂ − x₁).
- **b** es el corte con el eje y.
- Rectas paralelas tienen igual pendiente; perpendiculares, pendientes que multiplican −1.

## Función cuadrática f(x) = ax² + bx + c
- Su gráfica es una parábola; abre hacia arriba si a > 0.
- **Vértice:** x = −b/(2a). Ahí está el máximo o el mínimo: muy útil en problemas de optimización.

> **Ejemplo resuelto.** Con 40 m de malla se cerca un terreno rectangular. ¿Qué medidas dan el área máxima? Si un lado es x, el otro es 20 − x. A(x) = x(20 − x) = −x² + 20x. Vértice: x = −20/(2·(−1)) = 10. El terreno de mayor área es un **cuadrado de 10 m × 10 m** (100 m²).

## Exponencial y logarítmica
- f(x) = a·bˣ: crece si b > 1 y decrece si 0 < b < 1. Modela poblaciones, intereses y desintegración.
- El logaritmo es la inversa: log_b(y) = x significa bˣ = y.
- Propiedades: log(ab) = log a + log b ; log(a/b) = log a − log b ; log(aⁿ) = n·log a.

## Dominio y rango
- Raíz cuadrada: lo de adentro ≥ 0. Fracción: denominador ≠ 0. Logaritmo: argumento > 0.

## Errores comunes
- Confundir crecimiento lineal (suma lo mismo) con exponencial (multiplica por lo mismo).
- Leer la pendiente al revés: es Δy/Δx, no Δx/Δy.
""",
    },
    {
        'clave': 'mat04', 'seccion': 'disciplinar', 'tema': 'Geometría', 'rutas': R,
        'titulo': 'Geometría: ángulos, triángulos, áreas y volúmenes',
        'resumen': 'Teorema de Pitágoras, semejanza, fórmulas de áreas y volúmenes y transformaciones.',
        'contenido': """
## Ángulos y triángulos
- Los ángulos internos de un triángulo suman **180°**; los de un polígono de n lados, **(n − 2)·180°**.
- **Teorema de Pitágoras** (triángulo rectángulo): a² + b² = c², donde c es la hipotenusa. Tríos útiles: 3-4-5, 5-12-13, 8-15-17.
- **Semejanza:** si dos triángulos tienen los mismos ángulos, sus lados son proporcionales. Si la razón de semejanza es k, las áreas están en razón k² y los volúmenes en k³.

## Áreas
- Rectángulo b·h ; triángulo b·h/2 ; trapecio (B + b)·h/2 ; círculo πr² ; longitud de la circunferencia 2πr.

## Volúmenes
- Prisma y cilindro: área de la base × altura (cilindro: πr²h).
- Pirámide y cono: un tercio de base × altura (cono: πr²h/3).
- Esfera: 4πr³/3.

> **Ejemplo resuelto.** Un tanque cilíndrico mide 2 m de diámetro y 3 m de altura. ¿Cuántos litros caben? r = 1 m. V = π·1²·3 ≈ 9,42 m³. Como 1 m³ = 1000 L, caben unos **9420 litros**.

## Transformaciones en el plano
- Traslación, rotación y reflexión conservan forma y tamaño (isometrías).
- La homotecia cambia el tamaño y conserva la forma.

## Errores comunes
- Usar el diámetro en lugar del radio.
- Pensar que si el lado se duplica el área también se duplica (se multiplica por 4).
- Mezclar unidades: cm con m, o cm² con cm³.
""",
    },
    {
        'clave': 'mat05', 'seccion': 'disciplinar', 'tema': 'Trigonometría', 'rutas': R,
        'titulo': 'Trigonometría: razones, identidades y ley de senos',
        'resumen': 'Seno, coseno y tangente en el triángulo rectángulo y en cualquier triángulo.',
        'contenido': """
## Razones en el triángulo rectángulo
Para un ángulo agudo θ:
- **sen θ** = cateto opuesto / hipotenusa
- **cos θ** = cateto adyacente / hipotenusa
- **tan θ** = cateto opuesto / cateto adyacente

Regla para recordar: *SOH-CAH-TOA*.

## Valores que conviene saber
- sen 30° = 1/2 ; cos 30° = √3/2 ; tan 30° = √3/3
- sen 45° = cos 45° = √2/2 ; tan 45° = 1
- sen 60° = √3/2 ; cos 60° = 1/2 ; tan 60° = √3

## Identidad fundamental
**sen²θ + cos²θ = 1**, para cualquier ángulo. Sale directo de Pitágoras.

> **Ejemplo resuelto.** Una escalera de 6 m se apoya en una pared formando 60° con el piso. ¿A qué altura llega? altura = 6 · sen 60° = 6 · √3/2 = 3√3 ≈ **5,2 m**.

## Cualquier triángulo
- **Ley de senos:** a/sen A = b/sen B = c/sen C. Útil si conoce dos ángulos y un lado.
- **Ley de cosenos:** c² = a² + b² − 2ab·cos C. Útil si conoce dos lados y el ángulo entre ellos (es un Pitágoras generalizado).

## Radianes
- 180° = π rad. Para pasar de grados a radianes multiplique por π/180.

## Errores comunes
- Tomar como opuesto el cateto que es adyacente al ángulo.
- Calcular con la calculadora en radianes cuando el problema está en grados.
""",
    },
    {
        'clave': 'mat06', 'seccion': 'disciplinar', 'tema': 'Estadística', 'rutas': R,
        'titulo': 'Estadística: medidas de tendencia central y dispersión',
        'resumen': 'Media, mediana, moda, rango, desviación estándar y lectura de gráficas.',
        'contenido': """
## Medidas de tendencia central
- **Media:** suma de los datos dividida entre cuántos son. Sensible a valores extremos.
- **Mediana:** el dato del medio cuando se ordenan. Si hay un número par de datos, el promedio de los dos centrales. **No** la mueven los extremos.
- **Moda:** el dato que más se repite. Puede haber varias o ninguna.

> **Ejemplo resuelto.** Salarios (millones): 2, 2, 3, 3, 3, 4, 15. Media = 32/7 ≈ 4,6. Mediana = 3. Moda = 3. La media queda arriba por el 15: para describir el salario típico es mejor la **mediana**.

## Medidas de dispersión
- **Rango:** máximo menos mínimo.
- **Varianza:** promedio de los cuadrados de las distancias a la media.
- **Desviación estándar:** raíz de la varianza; está en las mismas unidades de los datos. Si todos los datos son iguales, vale 0.

## Media ponderada
Cuando cada dato pesa distinto: suma de (dato × peso) dividida entre la suma de los pesos. Así se calcula una nota con porcentajes.

## Gráficas
- **Barras:** comparar categorías. **Histograma:** distribución de datos continuos por intervalos.
- **Circular:** partes de un todo (los porcentajes suman 100).
- **Línea:** cambios en el tiempo.
- **Diagrama de caja:** mediana, cuartiles y datos atípicos de un vistazo.

## Errores comunes
- Olvidar ordenar los datos antes de buscar la mediana.
- Promediar porcentajes de grupos de distinto tamaño sin ponderar.
- Leer un eje que no empieza en cero como si empezara.
""",
    },
    {
        'clave': 'mat07', 'seccion': 'disciplinar', 'tema': 'Probabilidad', 'rutas': R,
        'titulo': 'Probabilidad: conteo, eventos y probabilidad condicional',
        'resumen': 'Regla de Laplace, principio multiplicativo, permutaciones, combinaciones y eventos independientes.',
        'contenido': """
## Regla de Laplace
Si todos los resultados son igual de probables: **P(A) = casos favorables / casos posibles**. Siempre 0 ≤ P ≤ 1, y P(no A) = 1 − P(A).

## Técnicas de conteo
- **Principio multiplicativo:** si algo se hace en m formas y otra cosa en n, las dos juntas se hacen en m·n formas.
- **Permutaciones** (importa el orden): nPr = n!/(n − r)!
- **Combinaciones** (no importa el orden): nCr = n!/(r!(n − r)!)

> **Ejemplo resuelto.** De 8 docentes se elige un comité de 3. ¿Cuántos comités hay? El orden no importa: 8C3 = 8·7·6/(3·2·1) = **56**. Si en cambio se eligen presidente, secretario y tesorero, sí importa: 8P3 = 8·7·6 = 336.

## Unión e intersección
- P(A o B) = P(A) + P(B) − P(A y B). Si son excluyentes, P(A y B) = 0.
- Si A y B son **independientes**: P(A y B) = P(A)·P(B).

## Probabilidad condicional
P(A | B) = P(A y B) / P(B): la probabilidad de A sabiendo que ocurrió B. Las tablas de doble entrada facilitan mucho estos cálculos.

## Errores comunes
- La *falacia del jugador*: creer que, tras cinco caras, es más probable sello. Cada lanzamiento es independiente.
- Sumar probabilidades de eventos que no son excluyentes sin restar la intersección.
- Usar permutaciones cuando el orden no importa.
""",
    },
    {
        'clave': 'mat08', 'seccion': 'disciplinar', 'tema': 'Cálculo', 'rutas': R,
        'titulo': 'Cálculo: límites, derivadas e integrales',
        'resumen': 'Idea de límite, reglas de derivación, razón de cambio, optimización y área bajo la curva.',
        'contenido': """
## Límites
El límite describe a qué valor se acerca f(x) cuando x se acerca a un número. Si al reemplazar sale 0/0, factorice y simplifique.

> **Ejemplo.** lím (x² − 4)/(x − 2) cuando x → 2. Factorizando: (x + 2)(x − 2)/(x − 2) = x + 2 → **4**.

## Derivadas
La derivada f′(x) es la **razón de cambio instantánea** y la **pendiente de la recta tangente**.
- (xⁿ)′ = n·xⁿ⁻¹ ; (constante)′ = 0 ; (k·f)′ = k·f′
- Producto: (fg)′ = f′g + fg′ ; cociente: (f/g)′ = (f′g − fg′)/g²
- Cadena: (f(g(x)))′ = f′(g(x))·g′(x)
- (eˣ)′ = eˣ ; (ln x)′ = 1/x ; (sen x)′ = cos x ; (cos x)′ = −sen x

## Usos
- f′ > 0: la función crece; f′ < 0: decrece; f′ = 0: posible máximo o mínimo.
- Si s(t) es la posición, s′(t) es la velocidad y s″(t) la aceleración.

> **Ejemplo resuelto.** s(t) = 5t² (metros, segundos). Velocidad: s′(t) = 10t. A los 3 s la velocidad es **30 m/s**.

## Integrales
- La integral indefinida es la antiderivada: ∫xⁿ dx = xⁿ⁺¹/(n + 1) + C (n ≠ −1).
- La integral definida de a a b da el **área con signo bajo la curva**: ∫ₐᵇ f(x) dx = F(b) − F(a) (teorema fundamental del cálculo).

## Errores comunes
- Derivar un producto multiplicando las derivadas.
- Olvidar la constante C en la integral indefinida.
- Concluir que hay un máximo solo porque f′ = 0, sin revisar el signo antes y después.
""",
    },
    {
        'clave': 'mat09', 'seccion': 'disciplinar', 'tema': 'Didáctica de las matemáticas', 'rutas': R,
        'titulo': 'Didáctica de las matemáticas',
        'resumen': 'Pensamientos y procesos de los estándares, situaciones problema, errores como oportunidad y representaciones.',
        'contenido': """
La didáctica responde a **cómo se aprende y se enseña** cada contenido. En las pruebas aparece en preguntas de situación: un estudiante comete un error, un grupo no entiende, hay que diseñar una actividad.

## El referente colombiano
Los **Estándares Básicos de Competencias en Matemáticas** (MEN, 2006) organizan el área en cinco **pensamientos**:
- numérico y sistemas numéricos;
- espacial y sistemas geométricos;
- métrico y sistemas de medidas;
- aleatorio y sistemas de datos;
- variacional y sistemas algebraicos y analíticos.

Y en cinco **procesos generales**: formular y resolver problemas; modelar; comunicar; razonar; y formular, comparar y ejercitar procedimientos. Los **Derechos Básicos de Aprendizaje (DBA)** detallan aprendizajes por grado.

## Ideas clave para responder
- **De lo concreto a lo abstracto:** material manipulable y representaciones gráficas antes de los símbolos.
- **Varias representaciones:** una fracción puede ser un área, un punto en la recta, un decimal y una razón. Pasar de una a otra muestra comprensión.
- **Situación problema:** partir de un contexto con sentido para que el concepto aparezca como herramienta.
- **El error es información:** revela cómo está pensando el estudiante. La mejor respuesta suele ser indagar su razonamiento y proponer una situación que le muestre la contradicción, no solo repetir el procedimiento.
- **Comunicar y argumentar:** pedir que expliquen *por qué* funciona un procedimiento.

> **Ejemplo.** Un estudiante dice que 0,25 > 0,3 «porque 25 es mayor que 3». Una intervención adecuada: representar ambos números en una cuadrícula de 100 o en la recta numérica y comparar, en lugar de solo dictar la regla de igualar cifras decimales.

## Errores comunes en las respuestas
- Elegir la opción que propone *más ejercicios iguales* cuando el problema es conceptual.
- Escoger la que adelanta la fórmula sin construir el significado.
""",
    },
]
