"""Mi camino al saber · Matemáticas de 1.° a 9.°: banco ampliado (lote b).

Preguntas propias de mcolegio. Siguen la estructura pública de las pruebas Saber 3.°, 5.°, 7.° y 9.° del Icfes
(competencias: comunicación y representación, razonamiento y argumentación, resolución de problemas; componentes:
numérico-variacional, geométrico-métrico y aleatorio), pero ninguna es copia ni adaptación de una pregunta oficial.

Igual que los ejercicios de Khan Academy, cada pregunta sale de una plantilla con datos que cambian: así cada etapa tiene
30 preguntas por competencia y 10 por componente, con dificultad de acuerdo con el grado. Los datos se generan con una
semilla fija, de modo que las preguntas son siempre las mismas (su clave no cambia). No se debe cambiar el orden de las
familias ni lo que generan: solo agregar familias nuevas al final de cada lista.
"""
import math
import random
from fractions import Fraction

C, R, P = 'Comunicación y representación', 'Razonamiento y argumentación', 'Resolución de problemas'
NUM, GEO, ALE = 'Numérico-variacional', 'Geométrico-métrico', 'Aleatorio'
ETAPAS = ['e12', 'e3', 'e5', 'e7', 'e9']

NOMBRES = ['Sofía', 'Mateo', 'Valentina', 'Samuel', 'Isabella', 'Juan José', 'Mariana', 'Santiago', 'Luciana', 'Emiliano',
           'Salomé', 'Tomás', 'Antonella', 'Martín', 'Gabriela', 'Jerónimo', 'Daniela', 'Simón', 'Valeria', 'Andrés']
FRUTAS = ['mangos', 'bananos', 'lulos', 'limones', 'mamoncillos', 'chontaduros']
ENCUESTAS = [('fruta favorita', ['Mango', 'Guayaba', 'Banano', 'Fresa']),
             ('mascota favorita', ['Perro', 'Gato', 'Conejo', 'Pez']),
             ('color favorito', ['Azul', 'Rojo', 'Verde', 'Amarillo']),
             ('deporte favorito', ['Fútbol', 'Baloncesto', 'Natación', 'Ciclismo']),
             ('juego favorito', ['Escondidas', 'Lleva', 'Rayuela', 'Trompo'])]
MESES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun']
DIAS = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes']


# ------------------------------------------------------------------ formatos
def art(tema):
    return ('la ' if tema.startswith(('fruta', 'mascota')) else 'el ') + tema


def pl(n, sing, plur=None):
    return f'{n} {sing if n == 1 else (plur or sing + "s")}'


def ent(x):
    return f'{int(round(x)):,}'.replace(',', '.')


def pesos(x):
    return '$' + ent(x)


def dec(x, d=2):
    """Número con coma decimal y sin ceros sobrantes: 2,5 · 0,375 · 12."""
    x = round(x, d)
    if abs(x - round(x)) < 1e-9:
        return ent(x)
    s = f'{x:.{d}f}'.rstrip('0').rstrip('.')
    entero, _, frac = s.partition('.')
    return ent(int(entero)) + ',' + frac if entero not in ('', '-0') else ('-' if x < 0 else '') + '0,' + frac


def neg(x):
    return ('−' + ent(-x)) if x < 0 else ent(x)


def fr(f):
    f = Fraction(f)
    return str(f.numerator) if f.denominator == 1 else f'{f.numerator}/{f.denominator}'


def sup(n):
    return str(n).translate(str.maketrans('0123456789-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻'))


def opciones(correcta, *otras, paso=1, fmt=str, negativos=False):
    """La correcta de primera y tres distractores distintos; si faltan, completa con vecinos de la correcta."""
    res = [correcta]
    for o in otras:
        if o is None or o in res or (isinstance(o, (int, float)) and o < 0 and not negativos):
            continue
        res.append(o)
        if len(res) == 4:
            break
    d = 1
    while len(res) < 4 and isinstance(correcta, (int, float)):
        for c in (correcta + d * paso, correcta - d * paso):
            if len(res) < 4 and c not in res and (c >= 0 or negativos):
                res.append(c)
        d += 1
    return [fmt(x) for x in res]


def Q(ctx, enun, ops, expl, pistas, graf=None):
    return {'ctx': ctx, 'enun': enun, 'ops': [str(o) for o in ops], 'expl': expl, 'pistas': pistas, 'graf': graf}


def barras(titulo, x, y, ejeY='', series=None):
    g = {'tipo': 'barras', 'titulo': titulo, 'x': x, 'ejeY': ejeY, 'valores': True, 'unidad': ''}
    if series:
        g['series'] = series
    else:
        g['y'] = y
    return g


def linea(titulo, x, y, ejeX='', ejeY=''):
    return {'tipo': 'linea', 'titulo': titulo, 'x': x, 'y': y, 'ejeX': ejeX, 'ejeY': ejeY, 'valores': True, 'unidad': ''}


def tabla(titulo, cols, filas):
    return {'tipo': 'tabla', 'titulo': titulo, 'cols': cols, 'filas': [[str(c) for c in f] for f in filas]}


def reparto(r, total, n, lo):
    """n números distintos, cada uno ≥ lo, que suman total."""
    while True:
        v = [r.randint(lo, total // 2) for _ in range(n - 1)]
        ult = total - sum(v)
        v.append(ult)
        if ult >= lo and len(set(v)) == n:
            return v


def pool(n, r, k, lista):
    """Una afirmación verdadera (según k) y tres falsas del nivel n."""
    verdaderas, falsas = lista[n]
    v, por_que = verdaderas[k % len(verdaderas)]
    return v, por_que, r.sample(falsas, 3)


# ================================================================== COMUNICACIÓN Y REPRESENTACIÓN · NUMÉRICO-VARIACIONAL
def c_num_valor(n, r, k):
    if n == 0:
        d, u = r.sample(range(1, 10), 2)
        v = d * 10 + u
        return Q(f'Mateo guarda palitos en atados de 10. Tiene {d} atados y {u} palitos sueltos.',
                 '¿Cuántos palitos tiene en total?', opciones(v, u * 10 + d, d + u, d * 10),
                 f'Cada atado es una decena: {d} atados son {d * 10} palitos. Con los {u} sueltos son {v}.',
                 ['Cada atado tiene 10 palitos: cuenta de 10 en 10.', f'Cuenta {d} veces 10 y luego suma los {u} sueltos.'])
    if n == 1:
        c, d, u = r.sample(range(1, 10), 3)
        v = 100 * c + 10 * d + u
        return Q(f'En la tienda escolar los lápices vienen en cajas de 100, paquetes de 10 y sueltos. Hay {pl(c, "caja")}, '
                 f'{pl(d, "paquete")} y {pl(u, "lápiz suelto", "lápices sueltos")}.', '¿Cuántos lápices hay en total?',
                 opciones(v, 100 * c + 10 * u + d, 100 * d + 10 * c + u, c + d + u),
                 f'{pl(c, "caja")} {"es" if c == 1 else "son"} {c * 100}, {pl(d, "paquete")} {"es" if d == 1 else "son"} {d * 10} y hay {u} suelto{"s" if u > 1 else ""}: {c * 100} + {d * 10} + {u} = {v}.',
                 ['Las cajas son centenas, los paquetes decenas y los sueltos unidades.',
                  'Escribe la cifra de las centenas, luego la de las decenas y al final la de las unidades.'])
    if n == 2:
        dig = r.sample(range(1, 10), 5)
        N = int(''.join(map(str, dig)))
        i = 1 if k == 0 else 0
        x = dig[i]
        val = x * 10 ** (4 - i)
        lugar = 'unidades de mil' if i == 1 else 'decenas de mil'
        return Q(f'En un municipio viven {ent(N)} personas.', f'¿Cuál es el valor del dígito {x} en ese número?',
                 opciones(val, val // 10, val * 10, x, fmt=ent),
                 f'El {x} está en el lugar de las {lugar}, así que vale {ent(val)}.',
                 ['Cuenta los lugares desde la derecha: unidades, decenas, centenas, unidades de mil…',
                  f'Reemplaza las cifras que están a la derecha del {x} por ceros.'])
    if n == 3:
        a, b = r.choice([(1, 4), (3, 4), (2, 5), (3, 8), (7, 20), (1, 8), (4, 5), (9, 20), (3, 5)])
        return Q(f'En una receta se usan {a}/{b} de litro de leche.', '¿Qué número decimal representa esa cantidad?',
                 opciones(dec(a / b, 3), f'{a},{b}', '0,' + str(a) + str(b), dec(b / a, 3)),
                 f'{a}/{b} es {a} ÷ {b} = {dec(a / b, 3)}.',
                 ['Una fracción es una división: el numerador entre el denominador.', f'Divide {a} entre {b}.'])
    m = r.choice([1.5, 2.4, 3.8, 4.6, 7.2, 5.9, 6.3])
    e = r.randint(5, 8)
    N = round(m * 10 ** e)
    nc = lambda mm, ee: f'{dec(mm)} × 10{sup(ee)}'
    return Q(f'Un estudio estimó que en un lago viven unos {ent(N)} microorganismos por metro cúbico.',
             '¿Cómo se escribe esa cantidad en notación científica?',
             opciones(nc(m, e), nc(m, e - 1), nc(m, e + 1), f'{int(m * 10)} × 10{sup(e)}'),
             f'Se corre la coma hasta dejar una sola cifra entera: {dec(m)}. La coma se movió {e} lugares, así que es '
             f'{nc(m, e)}.',
             ['En notación científica el primer número está entre 1 y 10.',
              'Cuenta cuántos lugares debes mover la coma hacia la izquierda: ese es el exponente de 10.'])


def c_num_recta(n, r, k):
    if n == 0:
        a = r.randint(2, 10)
        b = r.randint(3, min(9, 20 - a))
        return Q(f'Una ranita está en el número {a} de una recta numérica marcada de uno en uno, del 0 al 20. '
                 f'Da {b} saltos de un lugar hacia adelante.', '¿En qué número queda?',
                 opciones(a + b, a + b + 1, a + b - 1, abs(a - b)),
                 f'Desde el {a} se cuentan {b} lugares hacia adelante: {a} + {b} = {a + b}.',
                 ['Hacia adelante quiere decir hacia los números mayores.', f'Cuenta desde el {a}: {a + 1}, {a + 2}…'])
    if n == 1:
        A = r.choice(range(10, 90, 10))
        return Q('En una recta numérica están marcados el 0, 10, 20, 30… hasta el 100.',
                 f'Un punto está justo en la mitad entre {A} y {A + 10}. ¿Qué número representa?',
                 opciones(A + 5, A + 1, A + 10, A - 5),
                 f'Entre {A} y {A + 10} hay 10 unidades; la mitad son 5. El punto es {A} + 5 = {A + 5}.',
                 ['¿Cuántas unidades hay entre dos marcas seguidas?', 'La mitad de 10 es 5: súmalo a la marca menor.'])
    if n == 2:
        b = r.choice([3, 4, 5, 6, 8])
        a = r.randint(2, b - 1) if k else 1
        return Q(f'Una recta numérica va del 0 al 1 y está dividida en {b} partes iguales.',
                 f'Un punto está en la marca número {a}, contando desde el 0. ¿Qué fracción representa?',
                 opciones(f'{a}/{b}', f'{b}/{a}', f'{a}/{b + 1}', f'{a + 1}/{b}'),
                 f'Cada parte es 1/{b} de la unidad; {pl(a, "parte")} {"es" if a == 1 else "son"} {a}/{b}.',
                 ['El denominador dice en cuántas partes iguales se dividió la unidad.',
                  'El numerador dice cuántas partes se avanzaron desde el 0.'])
    if n == 3:
        t = r.randint(2, 9)
        d = r.randint(t + 2, t + 9)
        return Q(f'En un páramo la temperatura a las 6 p. m. era de {t} °C. Durante la noche bajó {d} grados.',
                 '¿Qué temperatura marcó el termómetro en la madrugada?',
                 opciones(t - d, d - t, -(t + d), t + d, fmt=lambda v: neg(v) + ' °C', negativos=True),
                 f'{t} − {d} = {neg(t - d)}: al bajar {t} grados se llega a 0 y quedan {d - t} grados por debajo de cero.',
                 ['Bajar la temperatura es restar.', f'Primero baja {t} grados hasta llegar a 0; ¿cuántos faltan por bajar?'])
    N = r.choice([v for v in range(11, 96) if int(math.isqrt(v)) ** 2 != v])
    f = math.isqrt(N)
    return Q('Valeria quiere ubicar raíces cuadradas en la recta numérica sin usar calculadora.',
             f'¿Entre qué par de números enteros consecutivos está √{N}?',
             opciones(f'Entre {f} y {f + 1}', f'Entre {f + 1} y {f + 2}', f'Entre {f - 1} y {f}', f'Entre {N // 2} y {N // 2 + 1}'),
             f'{f}² = {f * f} y {f + 1}² = {(f + 1) ** 2}; como {N} está entre los dos, √{N} está entre {f} y {f + 1}.',
             ['Busca los cuadrados perfectos más cercanos a ' + str(N) + '.', f'¿Qué número al cuadrado se acerca a {N} sin pasarse?'])


def c_num_patron(n, r, k):
    if n <= 1:
        st = r.choice([2, 5, 10]) if n == 0 else r.randint(3, 9)
        s = r.randint(1, 6) if n == 0 else r.randint(2, 20)
        p = 5 if n == 0 else 6
        v = lambda i: s + st * (i - 1)
        cosa = 'botones' if n == 0 else 'cuadritos'
        return Q(f'{r.choice(NOMBRES)} arma una fila de {cosa} siguiendo un patrón. La tabla muestra cuántos {cosa} hay en cada paso.',
                 f'Si sigue el mismo patrón, ¿cuántos {cosa} habrá en el paso {p}?',
                 opciones(v(p), v(p - 1), v(p) + st, v(p) + 1),
                 f'En cada paso se agregan {st}. Paso 4: {v(4)}' + ''.join(f', paso {i}: {v(i)}' for i in range(5, p + 1)) + '.',
                 ['Mira cuánto aumenta la cantidad de un paso al siguiente.', f'Sigue sumando {st} hasta llegar al paso {p}.'],
                 tabla(f'Patrón de {cosa}', ['Paso', 'Cantidad'], [[i, v(i)] for i in range(1, 5)]))
    if n == 2:
        m = r.choice([2, 3])
        s = r.randint(1, 3)
        v = lambda i: s * m ** (i - 1)
        return Q('En un experimento, una colonia de bacterias se mide cada hora. La tabla muestra los resultados.',
                 'Si el patrón continúa, ¿cuántas habrá en la hora 6?',
                 opciones(v(6), v(5), v(4) + 2 * (v(4) - v(3)), v(6) * m, fmt=ent),
                 f'Cada hora la cantidad se multiplica por {m}: {ent(v(4))} × {m} = {ent(v(5))} y {ent(v(5))} × {m} = {ent(v(6))}.',
                 ['¿Se suma siempre lo mismo o se multiplica por el mismo número?', f'Divide cada valor entre el anterior.'],
                 tabla('Bacterias (en miles)', ['Hora', 'Cantidad'], [[i, ent(v(i))] for i in range(1, 5)]))
    a = r.randint(2, 6)
    b = r.choice([x for x in range(1, 8) if x != a])
    v = lambda i: a * i + b
    graf = tabla('Baldosas por figura', ['Figura', 'Baldosas'], [[i, v(i)] for i in range(1, 5)])
    ctx = 'Con baldosas se arma una secuencia de figuras. La tabla muestra cuántas baldosas tiene cada figura.'
    if n == 3:
        return Q(ctx, '¿Cuántas baldosas tendrá la figura 10?', opciones(v(10), 10 * v(1), 10 * a, v(10) + a),
                 f'Cada figura tiene {a} baldosas más que la anterior y la figura 1 tiene {v(1)}: la figura n tiene {a}n + {b}. '
                 f'Para n = 10: {a} × 10 + {b} = {v(10)}.',
                 [f'¿Cuántas baldosas se agregan de una figura a la siguiente?',
                  'La cantidad no es proporcional: la figura 10 no tiene 10 veces lo que tiene la figura 1.'], graf)
    return Q(ctx, '¿Qué expresión permite calcular el número de baldosas de la figura n?',
             opciones(f'{a}n + {b}', f'n + {b}', f'{a + b}n', f'{b}n + {a}' if b > 1 else f'{a}n − {b}', f'{a}n'),
             f'De una figura a otra se agregan {a} baldosas (por eso {a}n) y la figura 1 tiene {v(1)} = {a} + {b}. '
             f'Comprueba: figura 3 → {a} × 3 + {b} = {v(3)}.',
             ['Prueba cada expresión con n = 1 y n = 2 y compárala con la tabla.',
              'El número que multiplica a n es lo que aumenta de una figura a la siguiente.'], graf)


def c_num_fraccion(n, r, k):
    if n == 0:
        b = r.choice([2, 3, 4])
        nombres = {2: 'La mitad', 3: 'La tercera parte', 4: 'La cuarta parte'}
        return Q(f'Una arepa se partió en {b} pedazos iguales. {r.choice(NOMBRES)} se comió 1 pedazo.',
                 '¿Qué parte de la arepa se comió?',
                 [nombres[b]] + [x for x in ['La mitad', 'La tercera parte', 'La cuarta parte', 'Toda la arepa'] if x != nombres[b]][:3],
                 f'Si la arepa tiene {b} pedazos iguales y se comió 1, se comió {nombres[b].lower()}.',
                 ['Cuenta en cuántos pedazos iguales se partió la arepa.', 'Un pedazo de 2 es la mitad; de 3, la tercera parte; de 4, la cuarta.'])
    if n == 1:
        b = r.randint(3, 8)
        a = r.choice([x for x in range(1, b) if 2 * x != b])
        return Q(f'Una barra de chocolate tiene {b} partes iguales. {r.choice(NOMBRES)} se comió {a}.',
                 '¿Qué fracción de la barra se comió?', opciones(f'{a}/{b}', f'{b}/{a}', f'{b - a}/{b}', f'{a}/{b - a}'),
                 f'La barra tiene {b} partes (denominador) y se comió {a} (numerador): {a}/{b}.',
                 ['El número de abajo dice en cuántas partes iguales está dividida la barra.', 'El número de arriba dice cuántas partes se tomaron.'])
    if n == 2:
        a, b = r.choice([(1, 3), (2, 3), (1, 4), (3, 4), (2, 5), (3, 5), (1, 6), (5, 6), (3, 7)])
        m = r.randint(2, 5)
        return Q('En la clase de matemáticas se trabaja con fracciones equivalentes.', f'¿Qué fracción es equivalente a {a}/{b}?',
                 opciones(f'{m * a}/{m * b}', f'{a + m}/{b + m}', f'{m * a}/{b}', f'{a}/{m * b}'),
                 f'Si se multiplican el numerador y el denominador por {m}: {a}/{b} = {m * a}/{m * b}. Sumar el mismo número arriba y abajo no da una fracción equivalente.',
                 ['Dos fracciones son equivalentes si representan la misma parte del entero.', 'Multiplica el numerador y el denominador por el mismo número.'])
    if n == 3:
        x = r.choice([v for v in range(3, 18) if v != 10])
        return Q('Una cuadrícula de 20 cuadritos iguales se usa para representar porcentajes.',
                 f'Si se pintan {x} cuadritos, ¿qué porcentaje de la cuadrícula está pintado?',
                 opciones(5 * x, x, 2 * x, 100 - 5 * x, fmt=lambda v: f'{v} %'),
                 f'{x}/20 = {5 * x}/100 = {5 * x} %. Cada cuadrito es el 5 % porque 100 ÷ 20 = 5.',
                 ['¿Qué porcentaje representa un solo cuadrito si 20 cuadritos son el 100 %?', f'Multiplica {x} por ese porcentaje.'])
    p = r.choice([8, 12, 15, 19, 25, 30])
    return Q(f'Un almacén sube en un {p} % el precio P de todos sus productos.', '¿Qué expresión da el nuevo precio?',
             opciones('P × ' + dec(1 + p / 100), 'P × ' + dec(p / 100), f'P + {p}', 'P × ' + dec(1 - p / 100)),
             f'El nuevo precio es el 100 % más el {p} %, es decir, el {100 + p} % de P: P × {dec(1 + p / 100)}.',
             ['El nuevo precio es el precio original más el aumento.', f'P + {dec(p / 100)}P = P × (1 + {dec(p / 100)}).'])


def c_num_expresion(n, r, k):
    if n == 0:
        g, c = r.sample(range(2, 6), 2)
        fruta = r.choice(FRUTAS)
        suma = lambda v, t: ' + '.join([str(v)] * t)
        return Q(f'Valentina tiene {g} bolsas con {c} {fruta} cada una.', f'¿Qué suma sirve para saber cuántos {fruta} tiene en total?',
                 [suma(c, g), f'{g} + {c}', suma(c, g - 1) if g > 2 else f'{c} + {g} + {c}', suma(c, g + 1)],
                 f'Hay {g} bolsas y cada una tiene {c}: se suma {c} tantas veces como bolsas hay ({g} veces). Total: {g * c}.',
                 ['Cada bolsa aporta la misma cantidad.', f'Escribe el {c} una vez por cada bolsa.'])
    if n == 1:
        g, c = r.sample(range(3, 10), 2)
        return Q(f'En un salón hay {g} filas de pupitres y en cada fila hay {c} pupitres.', '¿Qué operación da el número de pupitres del salón?',
                 [f'{g} × {c}', f'{g} + {c}', f'{g} × {c + 1}', f'{g} + {c} + {c}'],
                 f'Son {g} grupos iguales de {c}: {g} × {c} = {g * c}.',
                 ['Cuando se repite varias veces la misma cantidad se puede multiplicar.', '¿Cuántas filas hay y cuántos pupitres tiene cada una?'])
    if n == 2:
        a = r.randint(2, 6)
        pa = r.choice(range(2500, 5001, 500))
        pl = r.choice(range(800, 1501, 100))
        return Q(f'{r.choice(NOMBRES)} compró {a} cuadernos de {pesos(pa)} cada uno y un lápiz de {pesos(pl)}.',
                 '¿Qué expresión da lo que pagó?',
                 [f'{a} × {pesos(pa)} + {pesos(pl)}', f'{a} × ({pesos(pa)} + {pesos(pl)})', f'{pesos(pa)} + {pesos(pl)}', f'{a} + {pesos(pa)} + {pesos(pl)}'],
                 f'Los {a} cuadernos cuestan {a} × {pesos(pa)} y se suma un solo lápiz: total {pesos(a * pa + pl)}.',
                 ['Separa lo que se compró varias veces de lo que se compró una sola vez.', 'Solo los cuadernos se multiplican por la cantidad.'])
    if n == 3:
        base = r.choice(range(4000, 6501, 500))
        pk = r.choice(range(900, 1501, 100))
        return Q(f'Un taxi cobra {pesos(base)} por el arranque y {pesos(pk)} por cada kilómetro recorrido.',
                 '¿Qué expresión da el costo, en pesos, de un viaje de x kilómetros?',
                 [f'{ent(base)} + {ent(pk)}x', f'({ent(base)} + {ent(pk)})x', f'{ent(base)}x + {ent(pk)}', f'{ent(pk)} + x'],
                 f'El arranque se paga una vez ({ent(base)}) y cada kilómetro cuesta {ent(pk)}: {ent(pk)}x. Total: {ent(base)} + {ent(pk)}x.',
                 ['¿Qué parte del cobro cambia con los kilómetros y qué parte no?', 'Prueba con x = 1 y x = 2 para revisar cada expresión.'])
    if k == 0:
        m = r.randint(10, 40)
        S = 3 * m + 3
        return Q(f'Tres números enteros consecutivos suman {S}.', 'Si n es el menor de ellos, ¿qué ecuación representa la situación?',
                 [f'n + (n + 1) + (n + 2) = {S}', f'n + n + n = {S}', f'n · (n + 1) · (n + 2) = {S}', f'n + 1 + 2 = {S}'],
                 f'Los consecutivos de n son n + 1 y n + 2, y los tres suman {S}. Al resolver: 3n + 3 = {S}, n = {m}.',
                 ['Si un número es n, ¿cómo se escribe el siguiente?', 'La palabra «suman» indica que hay que sumar los tres.'])
    m = r.randint(6, 18)
    S = 4 * m
    return Q(f'La edad de un papá es el triple de la edad de su hija, y entre los dos suman {S} años.',
             'Si x es la edad de la hija, ¿qué ecuación representa la situación?',
             [f'x + 3x = {S}', f'3x = {S}', f'x + 3 = {S}', f'x + x + 3 = {S}'],
             f'La hija tiene x años y el papá 3x; juntos suman {S}: x + 3x = {S}, de donde x = {m}.',
             ['Escribe primero la edad del papá usando x.', '«El triple» es multiplicar por 3, no sumar 3.'])


# ================================================================== COMUNICACIÓN Y REPRESENTACIÓN · GEOMÉTRICO-MÉTRICO
_FIGURAS = [
    [('Tiene 3 lados y 3 esquinas.', 'Triángulo'), ('Tiene 4 lados iguales y 4 esquinas.', 'Cuadrado'),
     ('Es redonda y no tiene esquinas.', 'Círculo'), ('Tiene 4 lados: dos largos y dos cortos.', 'Rectángulo')],
    [('Tiene 6 caras cuadradas iguales.', 'Cubo'), ('Puede rodar y tiene dos caras planas redondas.', 'Cilindro'),
     ('Tiene una base redonda y termina en punta.', 'Cono'), ('Es redonda por todas partes, como un balón.', 'Esfera')],
    [('Tiene un solo par de lados paralelos.', 'Trapecio'), ('Tiene 4 lados iguales, pero sus ángulos no son rectos.', 'Rombo'),
     ('Es un polígono de 6 lados.', 'Hexágono'), ('Es un polígono de 5 lados.', 'Pentágono')],
    [('Tiene un ángulo de 90°.', 'Triángulo rectángulo'), ('Sus tres lados miden lo mismo.', 'Triángulo equilátero'),
     ('Tiene un ángulo de más de 90°.', 'Triángulo obtusángulo'), ('Tiene exactamente dos lados iguales.', 'Triángulo isósceles')],
    [('Tiene 2 bases triangulares y 3 caras rectangulares.', 'Prisma triangular'),
     ('Tiene una base cuadrada y 4 caras triangulares que se unen en un vértice.', 'Pirámide cuadrangular'),
     ('Tiene 6 caras rectangulares, 12 aristas y 8 vértices.', 'Prisma rectangular'),
     ('Tiene una base hexagonal y 6 caras triangulares.', 'Pirámide hexagonal')],
]


def c_geo_figura(n, r, k):
    lista = _FIGURAS[n]
    desc, nombre = lista[k * 2 + r.randint(0, 1)]
    return Q(f'La profesora describe una figura sin mostrarla: «{desc}»', '¿De qué figura se trata?',
             [nombre] + [f for _, f in lista if f != nombre],
             f'La única figura que cumple «{desc[0].lower() + desc[1:-1]}» es: {nombre.lower()}.',
             ['Fíjate en cuántos lados, caras o esquinas menciona la descripción.', 'Descarta una por una las figuras que no cumplen la descripción.'])


def c_geo_medida(n, r, k):
    if n <= 1:
        a = 0 if (k == 0 and n == 0) else r.randint(1, 3) if n == 0 else r.randint(2, 6)
        L = r.randint(3, 12) if n == 0 else r.randint(6, 18)
        b = a + L
        objeto, el = r.choice([('un lápiz', 'el lápiz'), ('un borrador', 'el borrador'), ('una cinta', 'la cinta'), ('un pincel', 'el pincel')])
        return Q(f'{r.choice(NOMBRES)} mide {objeto} con una regla: un extremo queda en la marca {a} y el otro en la marca {b} (en centímetros).',
                 f'¿Cuánto mide {el}?', opciones(L, b, a + b, L + 1, fmt=lambda v: f'{v} cm'),
                 f'Se cuenta desde la marca {a} hasta la {b}: {b} − {a} = {L} cm.' if a else f'Empieza en 0, así que mide lo que marca el otro extremo: {L} cm.',
                 ['Fíjate si el objeto empieza en el 0 de la regla.', f'Cuenta los centímetros que hay entre la marca {a} y la marca {b}.'])
    if n == 2:
        a = r.choice([1.5, 2, 2.5, 3])
        L = r.choice([3.5, 4.5, 5.5, 6.5, 7.5])
        b = a + L
        return Q(f'Una oruga está sobre una regla: la cabeza llega a la marca {dec(b)} cm y la cola está en la marca {dec(a)} cm.',
                 '¿Cuánto mide la oruga?', opciones(dec(L) + ' cm', dec(b) + ' cm', dec(a + b) + ' cm', dec(L + 1) + ' cm'),
                 f'{dec(b)} − {dec(a)} = {dec(L)} cm.', ['La medida es la distancia entre las dos marcas.', 'Resta la marca menor de la mayor.'])
    if n == 3:
        X = r.choice([v for v in range(35, 150, 5) if v != 90])
        return Q('Dos ángulos están uno al lado del otro y juntos forman una línea recta (un ángulo llano).',
                 f'Si uno mide {X}°, ¿cuánto mide el otro?',
                 opciones(180 - X, X, 360 - X, abs(90 - X), fmt=lambda v: f'{v}°'),
                 f'Un ángulo llano mide 180°: 180° − {X}° = {180 - X}°. Son ángulos suplementarios.',
                 ['¿Cuántos grados mide una línea recta vista como ángulo?', 'Resta el ángulo conocido de ese total.'])
    E = r.choice([50, 100, 200, 250])
    c = r.choice([3, 4, 6, 8, 12])
    m = c * E / 100
    return Q(f'En el plano de una casa a escala 1:{E}, una pared mide {c} cm.', '¿Cuánto mide la pared en la realidad?',
             opciones(dec(m) + ' m', dec(c * E) + ' m', dec(m / 10) + ' m', dec(m * 10) + ' m'),
             f'Cada centímetro del plano son {E} cm reales: {c} × {E} = {ent(c * E)} cm = {dec(m)} m.',
             ['La escala 1:' + str(E) + ' dice que 1 cm del plano son ' + str(E) + ' cm en la realidad.', 'Pasa los centímetros a metros dividiendo entre 100.'])


def c_geo_ubicacion(n, r, k):
    if n == 0:
        a, b = r.sample(NOMBRES, 2)
        p = r.randint(2, 6)
        d = r.randint(2, 4) if k == 0 else r.randint(1, p - 1)
        x = p + d if k == 0 else p - d
        donde = 'detrás' if k == 0 else 'delante'
        return Q(f'En la fila para entrar al salón, {a} está en el puesto {p}. {b} está {d} puestos {donde} de {a}.',
                 f'¿En qué puesto está {b}?', opciones(x, p - d if k == 0 else p + d, d, x + 1, fmt=lambda v: f'En el puesto {v}'),
                 f'{"Detrás" if k == 0 else "Delante"} quiere decir {"después" if k == 0 else "antes"}: {p} {"+" if k == 0 else "−"} {d} = {x}.',
                 ['Dibuja la fila con el número de cada puesto.', f'Cuenta {d} puestos desde el {p}.'])
    if n == 1:
        a = r.randint(3, 6)
        b = r.randint(1, 4)
        c = r.randint(1, a - 1)
        cu = lambda x: pl(x, 'cuadra')
        alt = f'{cu(a)} al norte y {b + c} al este' if b == a - c else f'{cu(b)} al norte y {a - c} al este'
        return Q(f'El parque queda {cu(a)} al norte y {cu(b)} al este de la escuela. La tienda queda {cu(c)} al sur del parque.',
                 '¿Dónde queda la tienda respecto a la escuela?',
                 [f'{cu(a - c)} al norte y {b} al este', f'{cu(a + c)} al norte y {b} al este', f'{cu(a - c)} al norte y {b} al oeste', alt],
                 f'Ir al sur es devolverse hacia la escuela: {a} − {c} = {cu(a - c)} al norte. Hacia el este no cambia: {cu(b)}.',
                 ['Dibuja la escuela, el parque y la tienda en una cuadrícula.', 'Norte y sur son direcciones opuestas: se restan.'])
    if n == 2:
        pts = []
        while len(pts) < 4:
            p = (r.randint(1, 8), r.randint(1, 8))
            if p[0] != p[1] and p not in pts and (p[1], p[0]) not in pts:
                pts.append(p)
        letras = 'ABCD'
        i = r.randint(0, 3)
        x, y = pts[i]
        otro = pts[(i + 1) % 4]
        return Q('En el plano cartesiano se marcaron cuatro lugares de un parque con las letras A, B, C y D.',
                 f'¿Cuáles son las coordenadas del punto {letras[i]}?',
                 opciones(f'({x}, {y})', f'({y}, {x})', f'({otro[0]}, {otro[1]})', f'({x}, {y + 1})'),
                 f'{letras[i]} está {x} unidades a la derecha (eje x) y {y} hacia arriba (eje y): ({x}, {y}). Primero se escribe x y luego y.',
                 ['La primera coordenada se lee en el eje horizontal (x).', 'Baja desde el punto hasta el eje x y luego ve hasta el eje y.'],
                 {'tipo': 'puntos', 'titulo': 'Plano del parque', 'pts': [[px, py, letras[j]] for j, (px, py) in enumerate(pts)],
                  'ejeX': 'x', 'ejeY': 'y', 'min': 0, 'max': 9, 'paso': 1})
    if n == 3:
        a, b = r.sample(range(1, 8), 2)
        eje = 'y' if k == 0 else 'x'
        correcta = f'({neg(-a)}, {b})' if k == 0 else f'({a}, {neg(-b)})'
        otra = f'({a}, {neg(-b)})' if k == 0 else f'({neg(-a)}, {b})'
        return Q(f'El punto P tiene coordenadas ({a}, {b}).', f'¿Cuáles son las coordenadas del punto simétrico de P respecto al eje {eje}?',
                 [correcta, otra, f'({neg(-a)}, {neg(-b)})', f'({b}, {a})'],
                 f'Al reflejar respecto al eje {eje} solo cambia de signo la coordenada {"x" if k == 0 else "y"}: {correcta}.',
                 [f'El reflejo queda al otro lado del eje {eje}, a la misma distancia.', f'¿Qué coordenada no cambia al reflejar sobre el eje {eje}?'])
    dx, dy, d = r.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 6, 10), (4, 3, 5), (12, 5, 13)])
    x1, y1 = r.randint(-3, 3), r.randint(-3, 3)
    x2, y2 = x1 + dx, y1 + dy
    pt = lambda a, b: f'({neg(a)}, {neg(b)})'
    return Q(f'En un mapa con coordenadas (en kilómetros), la casa de {r.choice(NOMBRES)} está en {pt(x1, y1)} y el colegio en {pt(x2, y2)}.',
             '¿Cuál es la distancia en línea recta entre la casa y el colegio?',
             opciones(d, dx + dy, max(dx, dy), d + 2, fmt=lambda v: f'{v} km'),
             f'Las diferencias son {dx} km en x y {dy} km en y. Por el teorema de Pitágoras: √({dx}² + {dy}²) = √{dx * dx + dy * dy} = {d} km.',
             ['La distancia en línea recta es la hipotenusa de un triángulo rectángulo.', 'Calcula cuánto cambia x y cuánto cambia y.'])


def c_geo_unidades(n, r, k):
    if n == 0:
        lista = [('el largo de un cuaderno', 'Centímetros'), ('el peso de una bolsa de arroz', 'Kilogramos'),
                 ('lo que dura el recreo', 'Minutos'), ('el agua de un balde', 'Litros')]
        cosa, u = lista[k * 2 + r.randint(0, 1)]
        return Q('En la clase de medidas, el profesor pregunta qué unidad conviene usar.', f'¿Con qué unidad conviene medir {cosa}?',
                 [u] + [x for _, x in lista if x != u],
                 f'Para medir {cosa} se usan {u.lower()}.',
                 ['Piensa si se mide un largo, un peso, un tiempo o una cantidad de líquido.', 'Los litros miden líquidos; los kilogramos, el peso.'])
    if n == 1:
        h = r.randint(1, 3)
        m = r.choice([10, 15, 20, 30, 40, 45])
        return Q(f'Una película dura {h} hora{"s" if h > 1 else ""} y {m} minutos.', '¿Cuántos minutos dura en total?',
                 opciones(h * 60 + m, h * 100 + m, h * 60, h + m),
                 f'Cada hora tiene 60 minutos: {h} × 60 = {h * 60}; más {m} son {h * 60 + m} minutos.',
                 ['¿Cuántos minutos tiene una hora?', 'Una hora no son 100 minutos.'])
    if n == 2:
        x = r.choice([125, 250, 340, 75, 480, 1200, 95])
        return Q(f'La estatura de un mueble es de {ent(x)} cm.', '¿Cuánto es esa medida en metros?',
                 opciones(dec(x / 100) + ' m', dec(x / 10) + ' m', dec(x / 1000, 3) + ' m', ent(x * 100) + ' m'),
                 f'1 m = 100 cm, así que {ent(x)} cm = {ent(x)} ÷ 100 = {dec(x / 100)} m.',
                 ['¿Cuántos centímetros tiene un metro?', 'Para pasar de una unidad pequeña a una grande se divide.'])
    if n == 3:
        a = r.randint(2, 9)
        return Q(f'Un mural tiene un área de {a} m².', '¿A cuántos centímetros cuadrados equivale?',
                 opciones(a * 10000, a * 100, a * 1000, a * 1000000, fmt=lambda v: ent(v) + ' cm²'),
                 f'1 m² es un cuadrado de 100 cm × 100 cm = 10.000 cm². Entonces {a} m² = {ent(a * 10000)} cm².',
                 ['Un metro cuadrado es un cuadrado de 1 m de lado.', 'Pasa cada lado a centímetros y multiplica.'])
    if k == 0:
        v = r.choice([2, 3, 5, 8, 12])
        return Q(f'Una botella tiene capacidad para {v} litros.', '¿Cuántos centímetros cúbicos (cm³) caben en ella?',
                 opciones(v * 1000, v * 100, v * 10, v * 1000000, fmt=lambda x: ent(x) + ' cm³'),
                 f'1 litro = 1 dm³ = 1.000 cm³. Entonces {v} L = {ent(v * 1000)} cm³.',
                 ['Un litro es lo que cabe en un cubo de 10 cm de lado.', '10 × 10 × 10 = 1.000.'])
    w = r.choice([2, 3, 4, 6, 9])
    return Q(f'Un tanque de agua tiene un volumen de {w} m³.', '¿Cuántos litros caben en el tanque?',
             opciones(w * 1000, w * 100, w * 1000000, w * 10, fmt=lambda x: ent(x) + ' L'),
             f'1 m³ = 1.000 dm³ = 1.000 litros. Entonces {w} m³ = {ent(w * 1000)} L.',
             ['1 m = 10 dm: ¿cuántos dm³ tiene un cubo de 1 m de lado?', 'Cada dm³ es un litro.'])


def c_geo_expresion(n, r, k):
    if n == 0:
        l = r.randint(2, 9)
        return Q(f'Un cuadrado tiene lados de {l} cm. {r.choice(NOMBRES)} quiere rodearlo con una cinta.',
                 '¿Qué suma da el largo de la cinta?',
                 [f'{l} + {l} + {l} + {l}', f'{l} + {l}', f'{l} + {l} + {l}', f'{l} + {l} + {l} + {l} + {l}'],
                 f'El cuadrado tiene 4 lados iguales de {l} cm: {l} + {l} + {l} + {l} = {4 * l} cm.',
                 ['¿Cuántos lados tiene un cuadrado?', 'La cinta pasa por todos los lados.'])
    if n == 1:
        l, a = r.sample(range(3, 12), 2)
        return Q(f'Una huerta rectangular mide {l} m de largo y {a} m de ancho. Se quiere poner una cerca alrededor.',
                 '¿Qué expresión da el largo de la cerca?',
                 [f'{l} + {a} + {l} + {a}', f'{l} + {a}', f'{l} × {a}', f'{l} + {a} + {a}'],
                 f'El rectángulo tiene dos lados de {l} m y dos de {a} m: {l} + {a} + {l} + {a} = {2 * (l + a)} m.',
                 ['La cerca rodea los cuatro lados.', 'Los lados opuestos de un rectángulo miden lo mismo.'])
    if n == 2:
        l, a = r.choice([(5, 3), (7, 4), (8, 3), (9, 2), (6, 5), (7, 3), (8, 5)])
        return Q(f'Un rectángulo de {l} cm de largo y {a} cm de ancho se cubre con cuadritos de 1 cm de lado.',
                 '¿Cuántos cuadritos caben?', opciones(l * a, 2 * (l + a), l + a, l * a + l),
                 f'Caben {a} filas de {l} cuadritos: {l} × {a} = {l * a}. Eso es el área: {l * a} cm².',
                 ['El área es la cantidad de cuadritos que cubren la figura.', 'Cuenta cuántos caben en una fila y cuántas filas hay.'])
    if n == 3:
        L, A = r.randint(8, 12), r.randint(6, 10)
        l, a = r.randint(2, 4), r.randint(2, 4)
        return Q(f'Un patio tiene forma de rectángulo de {L} m por {A} m, pero le falta una esquina rectangular de {l} m por {a} m donde hay un árbol.',
                 '¿Cuál es el área del patio?', opciones(L * A - l * a, L * A, L * A + l * a, 2 * (L + A), fmt=lambda v: f'{v} m²'),
                 f'Área del rectángulo completo: {L} × {A} = {L * A} m². Se quita la esquina: {l} × {a} = {l * a} m². Queda {L * A - l * a} m².',
                 ['Calcula el área como si el rectángulo estuviera completo.', 'Luego resta el área de la parte que falta.'])
    if k == 0:
        d = r.choice([6, 8, 10, 12, 14])
        return Q(f'Se va a pintar una mesa redonda de {d} dm de diámetro.', '¿Qué expresión da el área de la mesa?',
                 [f'π · {d // 2}²', f'π · {d}²', f'2 · π · {d}', f'π · {d}'],
                 f'El área del círculo es π · r². El radio es la mitad del diámetro: {d // 2} dm. Área = π · {d // 2}².',
                 ['El área del círculo usa el radio, no el diámetro.', 'π · d es el perímetro (la longitud del borde), no el área.'])
    b, h = r.choice([(12, 8), (10, 6), (14, 9), (16, 10), (9, 12)])
    return Q(f'Un banderín triangular tiene {b} cm de base y {h} cm de altura.', '¿Qué expresión da el área del banderín?',
             [f'{b} · {h} ÷ 2', f'{b} · {h}', f'{b} + {h}', f'2 · ({b} + {h})'],
             f'El área de un triángulo es base por altura sobre 2: {b} · {h} ÷ 2 = {b * h // 2} cm².',
             ['Un triángulo es la mitad de un rectángulo con la misma base y altura.', 'Multiplica base por altura y divide entre 2.'])


# ================================================================== COMUNICACIÓN Y REPRESENTACIÓN · ALEATORIO
_RANGOS = [(1, 9), (4, 25), (10, 60), (20, 120), (20, 120)]


def _encuesta(n, r):
    tema, cats = r.choice(ENCUESTAS)
    lo, hi = _RANGOS[n]
    return tema, cats, r.sample(range(lo, hi + 1), 4)


def c_ale_barra(n, r, k):
    if n >= 3:
        tema, cats = r.choice(ENCUESTAS)
        total = 50 if n == 3 else 40
        v = reparto(r, total, 4, 3)
    else:
        tema, cats, v = _encuesta(n, r)
    total = sum(v)
    ctx = f'Se preguntó a los estudiantes de un curso por su {tema}. La gráfica muestra los resultados.'
    graf = barras(tema.capitalize(), cats, v, 'Estudiantes')
    i, j = r.sample(range(4), 2)
    if n == 0:
        return Q(ctx, f'¿Cuántos estudiantes eligieron {cats[i]}?', opciones(v[i], *[v[x] for x in range(4) if x != i]),
                 f'La barra de {cats[i]} llega hasta {v[i]}.', [f'Busca la barra de {cats[i]}.', 'Lee el número que está encima de la barra.'], graf)
    if n == 1:
        if v[i] < v[j]:
            i, j = j, i
        d = v[i] - v[j]
        return Q(ctx, f'¿Cuántos estudiantes más eligieron {cats[i]} que {cats[j]}?', opciones(d, v[i] + v[j], v[i], d + 1),
                 f'{cats[i]} tiene {v[i]} y {cats[j]} tiene {v[j]}: {v[i]} − {v[j]} = {d}.',
                 ['«Cuántos más» se responde con una resta.', 'Resta el valor menor del mayor.'], graf)
    if n == 2:
        return Q(ctx, '¿Cuántos estudiantes respondieron la encuesta?', opciones(total, total + 10, total - 10, max(v) * 4),
                 f'Se suman todas las barras: {" + ".join(map(str, v))} = {total}.',
                 ['Cada estudiante eligió una sola opción.', 'Suma los valores de todas las barras.'], graf)
    if n == 3:
        p = v[i] * 2
        return Q(ctx, f'¿Qué porcentaje del curso eligió {cats[i]}?', opciones(p, v[i], 100 - p, p + 10, fmt=lambda x: f'{x} %'),
                 f'Respondieron {total} estudiantes y {v[i]} eligieron {cats[i]}: {v[i]}/{total} = {p}/100 = {p} %.',
                 [f'Primero suma todas las barras: ese es el total.', f'Como el total es 50, cada estudiante representa el 2 %.'], graf)
    f = Fraction(v[i], total)
    return Q(ctx, f'¿Qué fracción del curso eligió {cats[i]}? (simplificada)',
             opciones(fr(f), f'{v[i]}/100', fr(Fraction(v[i], v[j])), fr(1 - f), f'{v[i]}/{total - v[i]}', f'1/{v[i]}'),
             f'{v[i]} de {total} estudiantes: {v[i]}/{total}' + (f' = {fr(f)}.' if fr(f) != f'{v[i]}/{total}' else ', que ya no se puede simplificar.'),
             ['La fracción es la parte entre el total.', 'Suma las barras para hallar el total y luego simplifica.'], graf)


def c_ale_extremo(n, r, k):
    if n <= 1:
        tema, cats, v = _encuesta(n, r)
        i = v.index(min(v)) if k == 0 else v.index(max(v))
        que = 'menos' if k == 0 else 'más'
        return Q(f'En una votación del curso se eligió {art(tema)}. La gráfica muestra los votos.', f'¿Cuál fue la opción {que} votada?',
                 [cats[i]] + [c for c in cats if c != cats[i]],
                 f'La barra {"más baja" if k == 0 else "más alta"} es la de {cats[i]}, con {v[i]} votos.',
                 [f'Busca la barra {"más baja" if k == 0 else "más alta"}.', 'Compara los números que hay encima de cada barra.'],
                 barras(f'Votos por {tema}', cats, v, 'Votos'))
    if n == 2:
        tema, cats = r.choice(ENCUESTAS)
        while True:
            a, b, d = r.sample(range(5, 25), 3)
            X = a + b
            if len({a, b, d, X}) == 4 and d + a != X and d + b != X:
                break
        v = [X, a, b, d]
        return Q(f'Se preguntó a los estudiantes por su {tema}. La gráfica muestra los resultados.',
                 f'¿Qué dos opciones, juntas, tienen la misma cantidad de votos que {cats[0]}?',
                 [f'{cats[1]} y {cats[2]}', f'{cats[1]} y {cats[3]}', f'{cats[2]} y {cats[3]}', 'Ninguna pareja'],
                 f'{cats[1]} ({a}) + {cats[2]} ({b}) = {X}, igual que {cats[0]}.',
                 [f'{cats[0]} tiene {X} votos.', 'Suma las parejas de barras hasta encontrar ese valor.'],
                 barras(tema.capitalize(), cats, v, 'Estudiantes'))
    escala = 1 if n == 3 else 10
    while True:
        v = [r.randint(20, 90) * escala for _ in range(6)]
        dif = [v[i + 1] - v[i] for i in range(5)]
        obj = max(dif) if k == 0 else min(dif)
        if dif.count(obj) == 1 and (obj > 0 if k == 0 else obj < 0):
            break
    i = dif.index(obj)
    que = 'aumentaron más' if k == 0 else 'disminuyeron más'
    cosa = 'visitantes de la biblioteca' if n == 3 else 'pasajeros del cable aéreo (por día)'
    otros = [j for j in range(5) if j != i]
    r.shuffle(otros)
    return Q(f'La gráfica muestra los {cosa} durante seis meses.', f'¿Entre qué meses {que} los {cosa.split(" (")[0]}?',
             [f'Entre {MESES[i]} y {MESES[i + 1]}'] + [f'Entre {MESES[j]} y {MESES[j + 1]}' for j in otros[:3]],
             f'De {MESES[i]} a {MESES[i + 1]} el cambio fue de {neg(dif[i])}, el {"mayor aumento" if k == 0 else "mayor descenso"} de todos.',
             ['Calcula el cambio de cada mes al siguiente.', f'El tramo {"que más sube" if k == 0 else "que más baja"} es el de mayor cambio.'],
             linea(cosa.capitalize(), MESES, v, 'Mes', 'Cantidad'))


def c_ale_tabla(n, r, k):
    if n == 0:
        tema, cats = r.choice(ENCUESTAS)
        v = r.sample(range(1, 7), 4)
        t = sum(v)
        return Q(f'En el curso se hizo un conteo con palitos sobre {art(tema)}.', '¿Cuántos niños participaron en el conteo?',
                 opciones(t, t + 1, t - 1, t + 2),
                 f'Cada palito es un niño: {" + ".join(map(str, v))} = {t}.',
                 ['Cuenta los palitos de cada fila.', 'Suma lo de todas las filas.'],
                 tabla(f'Conteo: {tema}', ['Opción', 'Conteo'], [[c, '|' * x] for c, x in zip(cats, v)]))
    total = {1: None, 2: None, 3: 25, 4: 50}[n]
    if total:
        f = reparto(r, total, 5, 1)
    else:
        f = r.sample(range(1, 13) if n == 1 else range(3, 25), 5)
    graf = tabla('Número de hermanos', ['Hermanos', 'Estudiantes'], [[i, x] for i, x in enumerate(f)])
    ctx = f'Se preguntó a {sum(f)} estudiantes cuántos hermanos tienen. La tabla resume las respuestas.'
    if n in (1, 2):
        if k == 0:
            corte = 2 if n == 1 else 3
            v = sum(f[corte:])
            texto, expl = f'al menos {corte} hermanos', f'«Al menos {corte}» incluye {corte} o más: ' + ' + '.join(map(str, f[corte:]))
        else:
            corte = 2 if n == 1 else 1
            v = sum(f[:corte + (0 if n == 1 else 1)])
            texto = 'menos de 2 hermanos' if n == 1 else 'a lo sumo 1 hermano'
            expl = (f'«Menos de 2» es 0 o 1: {f[0]} + {f[1]}' if n == 1 else f'«A lo sumo 1» es 0 o 1: {f[0]} + {f[1]}')
        return Q(ctx, f'¿Cuántos estudiantes tienen {texto}?', opciones(v, sum(f) - v, f[corte] if corte < 5 else v + 1, v + 1),
                 f'{expl} = {v}.', ['Decide qué filas de la tabla cumplen la condición.', 'Suma solo esas filas.'], graf)
    unidad = 100 // total
    if n == 3:
        j = r.randint(0, 4)
        return Q(ctx, f'¿Qué porcentaje de los estudiantes tiene exactamente {j} hermano{"s" if j != 1 else ""}?',
                 opciones(f[j] * unidad, f[j], 100 - f[j] * unidad, f[j] * 2 if unidad != 2 else f[j] * 3, fmt=lambda x: f'{x} %'),
                 f'{f[j]} de {total} estudiantes: {f[j]}/{total} = {f[j] * unidad}/100 = {f[j] * unidad} %.',
                 [f'Son {total} estudiantes en total: ¿qué porcentaje es cada uno?', f'Multiplica la frecuencia por {unidad}.'], graf)
    v = sum(f[:3])
    return Q(ctx, '¿Qué porcentaje de los estudiantes tiene 2 hermanos o menos?',
             opciones(v * 2, f[2] * 2, (f[0] + f[1]) * 2, v, fmt=lambda x: f'{x} %'),
             f'«2 o menos» es 0, 1 o 2: {f[0]} + {f[1]} + {f[2]} = {v} de 50, es decir, {v * 2} %.',
             ['Suma las frecuencias acumuladas hasta 2 hermanos.', 'Con 50 estudiantes, cada uno es el 2 %.'], graf)


def c_ale_posible(n, r, k):
    ro, az = r.sample(range(2, 9), 2)
    if n <= 1:
        if n == 0:
            evento = 'verde' if k == 0 else 'roja o azul'
            ok = 'Imposible' if k == 0 else 'Seguro'
            expl = 'No hay bolas verdes en la bolsa: es imposible.' if k == 0 else 'Todas las bolas son rojas o azules: es seguro.'
        else:
            evento = 'roja' if k == 0 else 'amarilla'
            ok = 'Posible, pero no seguro' if k == 0 else 'Imposible'
            expl = 'Hay bolas rojas, pero también azules: puede salir roja o no.' if k == 0 else 'No hay bolas amarillas: es imposible.'
        todas = ['Seguro', 'Posible, pero no seguro', 'Imposible', 'Seguro, si se saca con los ojos cerrados']
        return Q(f'En una bolsa hay {ro} bolas rojas y {az} bolas azules. {r.choice(NOMBRES)} saca una sin mirar.',
                 f'Sacar una bola {evento} es…', [ok] + [x for x in todas if x != ok], expl,
                 ['Mira de qué colores son las bolas que hay en la bolsa.', 'Si el color no está en la bolsa, no puede salir.'])
    ve = r.randint(1, 6)
    t = ro + az + ve
    if n == 2:
        return Q(f'En una bolsa hay {ro} bolas rojas, {az} azules y {ve} verdes. Se saca una sin mirar.',
                 '¿Cuál es la probabilidad de sacar una bola roja?', opciones(f'{ro}/{t}', f'{ro}/{az + ve}', f'1/{ro}', f'{az}/{t}'),
                 f'Hay {ro} casos favorables de {t} posibles: {ro}/{t}.',
                 ['Cuenta todas las bolas: ese es el total de casos.', 'Los casos favorables son las bolas rojas.'])
    t = 20 if n == 3 else 25
    ro = r.randint(3, t - 6)
    if n == 3:
        p = ro * 100 // t
        return Q(f'En una urna hay {t} papeletas: {ro} tienen premio y las demás no.', '¿Qué probabilidad hay de sacar una papeleta con premio?',
                 opciones(p, ro, 100 - p, p // 2 if p // 2 != ro else p + 5, fmt=lambda x: f'{x} %'),
                 f'{ro}/{t} = {p}/100 = {p} %.', [f'Escribe la fracción {ro}/{t}.', f'Conviértela en una fracción con denominador 100.'])
    f = Fraction(t - ro, t)
    return Q(f'En una rifa se venden {t} boletas y {r.choice(NOMBRES)} compró {ro}.', '¿Cuál es la probabilidad de que NO gane?',
             opciones(fr(f), fr(Fraction(ro, t)), f'{t - ro}/100', f'1/{t}', f'1/{t - ro}'),
             f'Las boletas que no son suyas son {t} − {ro} = {t - ro}: P = {t - ro}/{t}' + (f' = {fr(f)}' if fr(f) != f'{t - ro}/{t}' else '') + f'. También es 1 − {ro}/{t}.',
             ['La probabilidad de que no ocurra es 1 menos la probabilidad de que ocurra.', 'Cuenta cuántas boletas no compró.'])


def c_ale_doble(n, r, k):
    if n <= 1:
        tema, cats = r.choice(ENCUESTAS)
        val = 2 if n == 0 else 5
        c = r.sample(range(1, 6), 4)
        i = r.randint(0, 3)
        return Q(f'El pictograma muestra {art(tema)} de los estudiantes. Cada ★ representa {val} estudiantes.',
                 f'¿Cuántos estudiantes eligieron {cats[i]}?', opciones(c[i] * val, c[i], c[i] * val + val, c[i] + val),
                 f'{cats[i]} tiene {pl(c[i], "estrella")} y cada una vale {val}: {c[i]} × {val} = {c[i] * val}.',
                 ['Fíjate cuánto vale cada estrella.', f'Cuenta las estrellas de {cats[i]} y suma {val} por cada una.'],
                 tabla(f'Pictograma: {tema}', ['Opción', f'Estudiantes (★ = {val})'], [[cc, '★' * x] for cc, x in zip(cats, c)]))
    f = 1 if n == 2 else 10
    while True:
        a = [r.randint(8, 20) * f for _ in range(4)]
        b = [r.randint(8, 20) * f for _ in range(4)]
        dif = [abs(x - y) for x, y in zip(a, b)]
        if dif.count(max(dif)) == 1 and len(set(dif)) == 4:
            break
    meses = MESES[:4]
    graf = barras('Unidades vendidas', meses, None, 'Unidades',
                  series=[{'nombre': 'Tienda A', 'v': a}, {'nombre': 'Tienda B', 'v': b}])
    if k == 0:
        i = dif.index(max(dif))
        return Q('Dos tiendas registraron cuántos cuadernos vendieron en cuatro meses.', '¿En qué mes fue mayor la diferencia entre las dos tiendas?',
                 [meses[i]] + [m for m in meses if m != meses[i]],
                 'Diferencias: ' + ', '.join(f'{m} {d}' for m, d in zip(meses, dif)) + f'. La mayor está en {meses[i]}.',
                 ['Para cada mes, resta las ventas de una tienda menos las de la otra.', 'Busca el mes en que las barras están más separadas.'], graf)
    c = sum(1 for x, y in zip(a, b) if x > y)
    return Q('Dos tiendas registraron cuántos cuadernos vendieron en cuatro meses.', '¿En cuántos meses vendió más la tienda A que la tienda B?',
             opciones(c, 4 - c, 4, c + 1 if c + 1 != 4 - c else c + 2 if c + 2 <= 4 else 0, fmt=str),
             f'La tienda A superó a la B en {c} de los 4 meses.', ['Compara las dos barras de cada mes.', 'Cuenta los meses en que la barra de A es más alta.'], graf)


# ================================================================== RAZONAMIENTO Y ARGUMENTACIÓN · NUMÉRICO-VARIACIONAL
def r_num_error(n, r, k):
    nom = r.choice(NOMBRES)
    if n == 0:
        while True:
            a, b = r.randint(15, 49), r.randint(15, 49)
            if a % 10 + b % 10 >= 10:
                break
        s = a + b
        return Q(f'{nom} sumó {a} + {b} y le dio {s - 10}.', '¿Tiene razón?',
                 [f'No: da {s}, porque al sumar las unidades se forma una decena más', 'Sí: la suma está bien hecha', f'No: da {s + 10}', f'No: da {abs(a - b)}'],
                 f'{a % 10} + {b % 10} = {a % 10 + b % 10}: se escribe {(a + b) % 10} y se lleva 1 decena. Resultado: {s}.',
                 ['Suma primero las unidades.', 'Si las unidades pasan de 9, se forma una decena que hay que llevar.'])
    if n == 1:
        while True:
            a, b = r.randint(300, 900), r.randint(100, 600)
            if b < a - 50 and a % 10 < b % 10:
                break
        mal = int(''.join(str(abs(int(x) - int(y))) for x, y in zip(f'{a:03d}', f'{b:03d}')))
        return Q(f'{nom} restó {a} − {b} y le dio {mal}.', '¿Tiene razón?',
                 opciones(f'No: da {a - b}, porque en las unidades hay que desagrupar una decena', 'Sí: la resta está bien hecha', f'No: da {a + b}', f'No: da {mal + 10}'),
                 f'En las unidades {a % 10} es menor que {b % 10}: se toma una decena prestada. Resultado correcto: {a - b}. '
                 f'{nom} restó el número menor del mayor en cada columna, y eso no es válido.',
                 ['Revisa la columna de las unidades: ¿se puede quitar el número de abajo al de arriba?', 'Comprueba sumando el resultado con el sustraendo.'])
    if n == 2:
        a, m = r.randint(13, 49), r.randint(3, 9)
        mal = (a // 10 * 10) * m + a % 10
        return Q(f'Para calcular {a} × {m}, {nom} hizo {a // 10 * 10} × {m} + {a % 10} y obtuvo {mal}.', '¿Su procedimiento es correcto?',
                 [f'No: también hay que multiplicar las unidades: {a // 10 * 10} × {m} + {a % 10} × {m} = {a * m}', 'Sí: el resultado es correcto',
                  f'No: el resultado es {a + m}', f'No: el resultado es {a * m + m}'],
                 f'{a} × {m} = ({a // 10 * 10} + {a % 10}) × {m} = {a // 10 * 10 * m} + {a % 10 * m} = {a * m}.',
                 ['Descompón el número en decenas y unidades.', 'Cada parte se multiplica por ' + str(m) + '.'])
    if n == 3:
        a, b, c, d = r.choice([(1, 2, 1, 3), (1, 4, 2, 3), (2, 5, 1, 2), (1, 3, 1, 6), (3, 4, 1, 8), (2, 3, 1, 4)])
        ok = Fraction(a, b) + Fraction(c, d)
        return Q(f'{nom} afirma que {a}/{b} + {c}/{d} = {a + c}/{b + d}.', '¿Es correcta la afirmación?',
                 opciones(f'No: da {fr(ok)}, porque hay que usar un denominador común', 'Sí: se suman los numeradores y los denominadores',
                          f'No: da {a + c}/{b * d}', f'No: da {a * c}/{b * d}'),
                 f'Con denominador común: {a}/{b} + {c}/{d} = {fr(ok)}. Además, {a + c}/{b + d} es menor que {a}/{b}, y al sumar una cantidad positiva el resultado no puede disminuir.',
                 ['Para sumar fracciones los pedazos deben ser del mismo tamaño.', 'Busca un denominador común y convierte las dos fracciones.'])
    a = r.randint(2, 9)
    return Q(f'{nom} afirma que (x + {a})² = x² + {a * a}.', '¿Es correcta la afirmación?',
             [f'No: (x + {a})² = x² + {2 * a}x + {a * a}', 'Sí: el cuadrado se reparte en cada término', f'No: (x + {a})² = x² + {a * a}x + {2 * a}', f'No: (x + {a})² = 2x + {2 * a}'],
             f'(x + {a})² = (x + {a})(x + {a}) = x² + {a}x + {a}x + {a * a} = x² + {2 * a}x + {a * a}. Con x = 1: ({1 + a})² = {(1 + a) ** 2}, pero 1 + {a * a} = {1 + a * a}.',
             ['Escribe el cuadrado como un producto: (x + ' + str(a) + ')(x + ' + str(a) + ').', 'Prueba la afirmación con x = 1.'])


def r_num_regla(n, r, k):
    if n <= 1:
        st = r.choice([2, 5, 10]) if n == 0 else r.randint(3, 9)
        if n == 1 and k == 1:
            s = r.randint(50, 90)
            seq = [s - st * i for i in range(5)]
            ok, otras = f'Restar {st}', [f'Sumar {st}', f'Restar {st + 1}', f'Restar {st * 2}']
        else:
            s = r.randint(1, 10)
            seq = [s + st * i for i in range(5)]
            ok, otras = f'Sumar {st}', [f'Sumar {st + 1}', f'Restar {st}', f'Sumar {st * 2}' if st * 2 != st + 1 else f'Sumar {st + 2}']
        return Q(f'Observa la secuencia: {", ".join(map(str, seq))}, …', '¿Cuál es la regla de la secuencia?', [ok] + otras,
                 f'Entre dos números seguidos siempre hay {st}: la regla es «{ok.lower()}».',
                 ['Compara cada número con el siguiente.', '¿La regla funciona para todos los números de la secuencia?'])
    if n == 2:
        m = r.choice([2, 3])
        s = r.randint(1, 4)
        seq = [s * m ** i for i in range(5)]
        return Q(f'Observa la secuencia: {", ".join(map(str, seq))}, …', '¿Cuál es la regla de la secuencia?',
                 [f'Multiplicar por {m}', f'Sumar {seq[1] - seq[0]}', f'Multiplicar por {m + 1}', f'Sumar {m}'],
                 f'Cada número es {m} veces el anterior: {seq[1]} = {seq[0]} × {m}, {seq[2]} = {seq[1]} × {m}…',
                 ['Sumar lo mismo no funciona: las diferencias van creciendo.', 'Divide cada número entre el anterior.'])
    if n == 3:
        a = r.randint(2, 7)
        b = r.choice([x for x in range(1, 9) if x != a])
        seq = [a * i + b for i in range(1, 6)]
        return Q(f'La secuencia {", ".join(map(str, seq))}, … empieza en la posición 1.', '¿Qué expresión da el término de la posición n?',
                 [f'{a}n + {b}', f'n + {a}', f'{a + b}n', f'{b}n + {a}' if b > 1 else f'{a}n − {b}'],
                 f'La diferencia constante es {a}, así que el término es {a}n + algo; para n = 1 da {seq[0]}, luego ese algo es {b}.',
                 ['Prueba cada expresión con n = 1, n = 2 y n = 3.', 'El número que multiplica a n es la diferencia entre términos seguidos.'])
    c = r.randint(1, 6)
    seq = [i * i + c for i in range(1, 6)]
    return Q(f'Observa la secuencia {", ".join(map(str, seq))}, …, que empieza en la posición 1.', '¿Qué expresión da el término de la posición n?',
             [f'n² + {c}', f'2n + {c - 1}' if c > 1 else '2n', f'3n + {c - 2}' if c > 2 else f'3n − {2 - c}' if c < 2 else '3n', f'(n + {c})²'],
             f'Las diferencias (3, 5, 7, 9) crecen de 2 en 2: es una expresión cuadrática. n² + {c} cumple para todos los términos; '
             f'las lineales solo coinciden con los primeros.',
             ['Una expresión debe funcionar para todos los términos, no solo para los dos primeros.', 'Calcula las diferencias entre términos seguidos: ¿son iguales?'])


_AFIRM_NUM = [
    ([('Al sumar dos números pares, el resultado es par.', 'Por ejemplo, 4 + 6 = 10 y 8 + 2 = 10: siempre da par.'),
      ('Si a 15 le sumo 10, obtengo un número mayor que 20.', '15 + 10 = 25, que es mayor que 20.')],
     ['Al sumar dos números impares, el resultado es impar.', 'El 10 es un número impar.', 'Si a un número le resto 0, el resultado cambia.',
      '9 + 6 da lo mismo que 9 + 7.']),
    ([('Al multiplicar cualquier número por 0, el resultado es 0.', 'Cero veces cualquier cantidad es cero.'),
      ('El doble de un número entero siempre es par.', 'El doble es sumar el número dos veces, y eso forma parejas: siempre da par.')],
     ['Al multiplicar por 1, el número se duplica.', 'El doble de 35 es 60.', 'Todo número que termina en 5 es par.',
      'Al sumar tres números impares el resultado es par.']),
    ([('Un número es divisible por 3 si la suma de sus cifras es divisible por 3.', 'Por ejemplo, 252: 2 + 5 + 2 = 9, y 252 ÷ 3 = 84.'),
      ('Dividir un número entre 0,5 da el doble del número.', 'Dividir entre 0,5 es preguntar cuántas mitades caben: 6 ÷ 0,5 = 12.')],
     ['Todo número que termina en 3 es divisible por 3.', 'Al multiplicar dos números, el resultado siempre es mayor que cada uno.',
      '0,7 es menor que 0,25 porque 7 es menor que 25.', 'La fracción 2/4 es mayor que 1/2.']),
    ([('El producto de dos números negativos es positivo.', 'Por ejemplo, (−3) × (−4) = 12.'),
      ('Todo número primo mayor que 2 es impar.', 'Si fuera par, sería divisible por 2 y no sería primo.')],
     ['La suma de dos números negativos puede ser positiva.', 'El número 1 es primo.', '−8 es mayor que −3 porque 8 es mayor que 3.',
      'Todos los números impares son primos.']),
    ([('La raíz cuadrada de un número entre 0 y 1 es mayor que el número.', 'Por ejemplo, √0,25 = 0,5, que es mayor que 0,25.'),
      ('Si a > b > 0, entonces 1/a < 1/b.', 'Por ejemplo, 4 > 2 y 1/4 < 1/2: al repartir entre más, cada parte es menor.')],
     ['√(9 + 16) = √9 + √16.', '(−2)⁴ es un número negativo.', 'Al elevar un número al cuadrado, el resultado siempre es mayor que el número.',
      'Si a > b, entonces a² > b² para cualquier par de números reales.']),
]


def r_num_afirmacion(n, r, k):
    v, por_que, falsas = pool(n, r, k, _AFIRM_NUM)
    return Q('En clase, varios estudiantes escribieron afirmaciones sobre los números.', '¿Cuál de las afirmaciones es verdadera?',
             [v] + falsas, f'«{v}» es verdadera. {por_que} Las demás se pueden desmentir con un ejemplo.',
             ['Prueba cada afirmación con un ejemplo sencillo.', 'Basta un solo ejemplo en contra para que una afirmación sea falsa.'])


_COMPARAR = [
    [('Samuel dice que 37 es mayor que 73 porque el 7 es más grande que el 3.', '¿Tiene razón?',
      ['No: 73 es mayor, porque tiene 7 decenas y 37 solo tiene 3', 'Sí: el 7 de 37 es mayor que el 3 de 73',
       'Sí: tienen las mismas cifras, así que son iguales', 'No: 37 y 73 valen lo mismo'],
      'Se comparan primero las decenas: 7 decenas (73) es más que 3 decenas (37).'),
     ('Sofía tiene 2 monedas de $200 y Mateo tiene 5 monedas de $50. Mateo dice que tiene más dinero porque tiene más monedas.', '¿Tiene razón?',
      ['No: Sofía tiene $400 y Mateo tiene $250', 'Sí: 5 monedas son más que 2', 'Sí: los dos tienen lo mismo', 'No: Sofía tiene $200 y Mateo $250'],
      'Importa el valor de las monedas: 200 + 200 = 400 y 50 + 50 + 50 + 50 + 50 = 250.')],
    [('Luciana dice que 1/4 de una pizza es más que 1/2 de la misma pizza, porque 4 es mayor que 2.', '¿Tiene razón?',
      ['No: si la pizza se parte en 4, cada parte es más pequeña que si se parte en 2', 'Sí: 4 es mayor que 2',
       'Sí: un cuarto y un medio son iguales', 'No: 1/4 es el doble de 1/2'],
      'Entre más partes iguales tiene la pizza, más pequeña es cada una: 1/2 es más que 1/4.'),
     ('Tomás dice que 405 es menor que 450 porque las centenas son iguales y 405 tiene 0 decenas.', '¿Tiene razón?',
      ['Sí: con las mismas centenas se comparan las decenas, y 0 es menos que 5', 'No: 405 es mayor porque termina en 5',
       'No: los dos números son iguales', 'No: para comparar se mira solo la última cifra'],
      'Los dos tienen 4 centenas; 405 tiene 0 decenas y 450 tiene 5: 405 < 450.')],
    [('Gabriela dice que 0,25 es mayor que 0,5 porque 25 es mayor que 5.', '¿Tiene razón?',
      ['No: 0,5 = 0,50, y 50 centésimas es más que 25 centésimas', 'Sí: 25 es mayor que 5', 'Sí: 0,25 tiene más cifras', 'No: los dos números son iguales'],
      'Para comparar decimales se igualan las cifras: 0,50 > 0,25.'),
     ('Simón dice que 3/5 es mayor que 2/3 porque 3 > 2 y 5 > 3.', '¿Tiene razón?',
      ['No: 3/5 = 9/15 y 2/3 = 10/15, así que 2/3 es mayor', 'Sí: sus dos números son mayores', 'No: son fracciones iguales', 'Sí: 3/5 = 0,7 y 2/3 = 0,6'],
      'Con denominador común 15: 3/5 = 9/15 y 2/3 = 10/15.')],
    [('Daniela dice que −8 es mayor que −3.', '¿Tiene razón?',
      ['No: en la recta numérica −8 está a la izquierda de −3, así que es menor', 'Sí: 8 es mayor que 3',
       'Sí: los negativos más lejanos del cero son mayores', 'No: −8 y −3 son iguales'],
      'En la recta numérica es mayor el que está más a la derecha: −3 > −8. Piensa en temperaturas: −8 °C es más frío.'),
     ('Andrés afirma que 2³ = 6 porque es 2 × 3.', '¿Tiene razón?',
      ['No: 2³ = 2 × 2 × 2 = 8', 'Sí: el exponente multiplica a la base', 'No: 2³ = 9', 'No: 2³ = 5'],
      'El exponente dice cuántas veces se multiplica la base por sí misma: 2 × 2 × 2 = 8.')],
    [('Valeria afirma que √(16 + 9) = √16 + √9 = 7.', '¿Tiene razón?',
      ['No: √(16 + 9) = √25 = 5', 'Sí: la raíz se reparte en la suma', 'No: el resultado es 25', 'No: el resultado es √7'],
      'Primero se resuelve lo de adentro: 16 + 9 = 25 y √25 = 5. La raíz no se reparte en una suma.'),
     ('Martín afirma que si 2x > 10, entonces −2x > −10.', '¿Tiene razón?',
      ['No: al multiplicar por un número negativo la desigualdad cambia de sentido: −2x < −10', 'Sí: se puede multiplicar por −1 sin cambiar nada',
       'Sí, pero solo si x es positivo', 'No: queda −2x = −10'],
      'Con x = 6: 2x = 12 > 10, pero −2x = −12, que es menor que −10.')],
]


def r_num_comparar(n, r, k):
    ctx, enun, ops, expl = _COMPARAR[n][k]
    return Q(ctx, enun, ops, expl, ['Prueba la afirmación con números concretos o con un dibujo.', 'Fíjate en qué representa cada cifra, no solo en su tamaño.'])


def r_num_estimar(n, r, k):
    nom = r.choice(NOMBRES)
    if n <= 1:
        u = 10 if n == 0 else 100
        lo, hi = (12, 88) if n == 0 else (120, 880)
        while True:
            a, b = r.randint(lo, hi), r.randint(lo, hi)
            if a % u not in (u // 2,) and b % u not in (u // 2,):
                break
        ra, rb = round(a / u) * u, round(b / u) * u
        est = ra + rb
        return Q(f'{nom} quiere saber, sin hacer la cuenta exacta, más o menos cuánto es {a} + {b}.', '¿Cuál es la mejor estimación?',
                 opciones(est, est + 2 * u, est - 2 * u, est + 4 * u),
                 f'Se redondea cada número a la {"decena" if n == 0 else "centena"} más cercana: {a} ≈ {ra} y {b} ≈ {rb}. {ra} + {rb} = {est}.',
                 [f'Redondea cada número a la {"decena" if n == 0 else "centena"} más cercana.', 'Suma los números redondeados.'])
    if n == 2:
        a, b = r.randint(21, 89), r.randint(21, 89)
        ra, rb = round(a, -1), round(b, -1)
        est = ra * rb
        return Q(f'Un auditorio tiene {a} filas con {b} sillas cada una.', '¿Cuál es la mejor estimación del número de sillas?',
                 opciones(est, est * 10, est // 10, ra + rb, fmt=ent),
                 f'{a} ≈ {ra} y {b} ≈ {rb}: {ra} × {rb} = {ent(est)}. El valor exacto es {ent(a * b)}, cercano a la estimación.',
                 ['Redondea los dos números a la decena más cercana.', 'Multiplica los números redondeados.'])
    if n == 3:
        pn = r.choice([10, 20, 25])
        p = pn + r.choice([-1, 1])
        Qx = r.choice([39800, 40200, 59700, 80300, 119800, 120400])
        Qr = round(Qx, -4) if Qx < 100000 else round(Qx, -4)
        est = Qr * pn // 100
        return Q(f'Un producto cuesta {pesos(Qx)} y tiene un descuento del {p} %.', '¿Cuál es la mejor estimación del descuento?',
                 opciones(est, est * 10, est // 10, est * 2, fmt=pesos),
                 f'{pesos(Qx)} ≈ {pesos(Qr)} y {p} % ≈ {pn} %. El {pn} % de {pesos(Qr)} es {pesos(est)}.',
                 [f'El {p} % está muy cerca del {pn} %.', f'Redondea el precio y calcula el {pn} %.'])
    N = r.choice([v for v in range(20, 99) if math.isqrt(v) ** 2 != v and abs(math.sqrt(v) - round(math.sqrt(v), 1)) < 0.03])
    s = round(math.sqrt(N), 1)
    return Q(f'{nom} quiere calcular √{N} sin calculadora.', f'¿Cuál es el valor más cercano a √{N}?',
             opciones(dec(s, 1), dec(N / 2, 1), dec(s + 1, 1), dec(N / 10, 1)),
             f'{math.isqrt(N)}² = {math.isqrt(N) ** 2} y {math.isqrt(N) + 1}² = {(math.isqrt(N) + 1) ** 2}: √{N} está entre {math.isqrt(N)} y {math.isqrt(N) + 1}. '
             f'Comprobación: {dec(s, 1)}² ≈ {dec(s * s, 1)}.',
             ['Busca los cuadrados perfectos más cercanos.', 'La raíz no es la mitad del número.'])


# ================================================================== RAZONAMIENTO Y ARGUMENTACIÓN · GEOMÉTRICO-MÉTRICO
_AFIRM_GEO = [
    ([('Un cuadrado tiene 4 lados iguales.', 'Esa es justamente la característica del cuadrado.'),
      ('Un triángulo tiene 3 esquinas.', 'Tiene 3 lados y 3 esquinas (vértices).')],
     ['Un círculo tiene 4 esquinas.', 'Un rectángulo tiene 3 lados.', 'Todos los triángulos tienen 4 lados.', 'Un cuadrado tiene 5 esquinas.']),
    ([('Un cubo tiene 6 caras.', 'Arriba, abajo, adelante, atrás, izquierda y derecha: 6 caras.'),
      ('Un cilindro puede rodar.', 'Su superficie curva le permite rodar, como una lata.')],
     ['Una esfera tiene caras planas.', 'Un cono tiene 4 caras planas.', 'Un cubo tiene 4 caras.', 'Una caja de zapatos tiene forma de esfera.']),
    ([('Todo cuadrado es también un rectángulo.', 'Un rectángulo tiene 4 ángulos rectos, y el cuadrado los tiene.'),
      ('Un rombo tiene sus cuatro lados iguales.', 'Esa es la característica del rombo.')],
     ['Todo rectángulo es un cuadrado.', 'Un trapecio tiene dos pares de lados paralelos.', 'Un hexágono tiene 8 lados.',
      'Dos figuras con el mismo perímetro siempre tienen la misma área.']),
    ([('Los ángulos interiores de un triángulo suman 180°.', 'Se cumple en todo triángulo.'),
      ('Un triángulo equilátero también es isósceles.', 'Tiene al menos dos lados iguales (de hecho tiene tres).')],
     ['Un triángulo puede tener dos ángulos rectos.', 'Los ángulos de un cuadrilátero suman 180°.',
      'Un triángulo obtusángulo tiene tres ángulos obtusos.', 'Dos ángulos suplementarios suman 90°.']),
    ([('En un triángulo rectángulo, la hipotenusa es el lado más largo.', 'Por Pitágoras, c² = a² + b² es mayor que a² y que b².'),
      ('Si se duplican todas las medidas de un cubo, su volumen se multiplica por 8.', '2 × 2 × 2 = 8.')],
     ['Si se duplica el radio de un círculo, su área se duplica.', 'Todos los rectángulos son semejantes entre sí.',
      'La diagonal de un cuadrado de lado 1 mide 2.', 'Existe un triángulo con lados de 2, 3 y 6 cm.']),
]


def r_geo_afirmacion(n, r, k):
    v, por_que, falsas = pool(n, r, k, _AFIRM_GEO)
    return Q('Un grupo escribió afirmaciones sobre figuras geométricas.', '¿Cuál de las afirmaciones es verdadera?',
             [v] + falsas, f'«{v}» es verdadera. {por_que}',
             ['Imagina o dibuja cada figura.', 'Busca un ejemplo que contradiga cada afirmación.'])


def r_geo_perimetro(n, r, k):
    nom = r.choice(NOMBRES)
    if n == 0:
        x, y = sorted(r.sample(range(2, 6), 2))
        return Q(f'El camino A tiene {y} tramos de {x} cm y el camino B tiene {x} tramos de {y} cm. {nom} dice que el camino A es más largo porque tiene más tramos.',
                 '¿Tiene razón?', [f'No: los dos caminos miden {x * y} cm', 'Sí: el camino A tiene más tramos', 'No: el camino B es más largo', f'Sí: el camino A mide {x * y + x} cm'],
                 f'A: {" + ".join([str(x)] * y)} = {x * y} cm. B: {" + ".join([str(y)] * x)} = {x * y} cm. Miden lo mismo.',
                 ['Suma el largo de los tramos de cada camino.', 'Más tramos no significa más largo si los tramos son más cortos.'])
    if n in (1, 2):
        s = r.randint(9, 15)
        l1, l2 = r.sample(range(2, s - 1), 2)
        a1, a2 = s - l1, s - l2
        if n == 1:
            return Q(f'Un rectángulo mide {l1} cm por {a1} cm y otro mide {l2} cm por {a2} cm. {nom} dice que el borde del segundo es más largo.',
                     '¿Tiene razón?', [f'No: los dos tienen un perímetro de {2 * s} cm', 'Sí: el segundo es más largo', 'No: el primero tiene más borde', f'Sí: el segundo mide {2 * s + 2} cm'],
                     f'Perímetro 1: 2 × ({l1} + {a1}) = {2 * s} cm. Perímetro 2: 2 × ({l2} + {a2}) = {2 * s} cm.',
                     ['El perímetro es la suma de los cuatro lados.', 'Calcula el perímetro de cada rectángulo.'])
        A1, A2 = l1 * a1, l2 * a2
        if A1 == A2:
            l2, a2 = (l2 + 1, a2 - 1) if a2 > 2 else (l2 - 1, a2 + 1)
            A2 = l2 * a2
        return Q(f'Un rectángulo mide {l1} cm por {a1} cm y otro {l2} cm por {a2} cm. Los dos tienen el mismo perímetro. {nom} dice que entonces tienen la misma área.',
                 '¿Tiene razón?', opciones(f'No: las áreas son {A1} cm² y {A2} cm²', 'Sí: si el perímetro es igual, el área también',
                                           f'Sí: los dos tienen {A1} cm²', 'No: sus perímetros son distintos'),
                 f'Área 1: {l1} × {a1} = {A1} cm². Área 2: {l2} × {a2} = {A2} cm². Mismo perímetro no implica misma área.',
                 ['Calcula el área de cada rectángulo.', 'El área es largo por ancho; el perímetro es la suma de los lados.'])
    if n == 3:
        A = r.choice([24, 36, 48, 60, 72])
        pares = [(d, A // d) for d in range(2, int(A ** .5) + 1) if A % d == 0]
        (l1, a1), (l2, a2) = r.sample(pares, 2)
        return Q(f'Dos terrenos rectangulares miden {l1} m × {a1} m y {l2} m × {a2} m. {nom} afirma que, como tienen la misma área, necesitan la misma cantidad de cerca.',
                 '¿Tiene razón?', [f'No: los perímetros son {2 * (l1 + a1)} m y {2 * (l2 + a2)} m', 'Sí: misma área implica mismo perímetro',
                                   f'Sí: los dos necesitan {2 * (l1 + a1)} m', 'No: sus áreas son distintas'],
                 f'Áreas: {l1 * a1} m² y {l2 * a2} m². Perímetros: {2 * (l1 + a1)} m y {2 * (l2 + a2)} m.',
                 ['Calcula el área y el perímetro de cada terreno.', 'Dos figuras pueden tener igual área y distinto perímetro.'])
    Pm = r.choice([24, 32, 40, 48])
    l = Pm // 4 + r.choice([2, 3, 4])
    a = Pm // 2 - l
    lado = Pm // 4
    return Q(f'Con una cuerda de {Pm} m se quiere encerrar un terreno rectangular con la mayor área posible. {nom} propone un rectángulo de {l} m × {a} m.',
             '¿Es la mejor opción?', [f'No: un cuadrado de {lado} m de lado encierra {lado * lado} m², más que {l * a} m²', 'Sí: el rectángulo más largo encierra más área',
                                       'Sí: todos los rectángulos con ese perímetro tienen la misma área', 'No: lo mejor es un rectángulo de 1 m de ancho'],
             f'Con perímetro fijo, el área es mayor cuanto más parecidos son los lados. El cuadrado de {lado} m da {lado * lado} m²; la propuesta da {l * a} m².',
             ['Prueba varios rectángulos con perímetro ' + str(Pm) + ' m y compara sus áreas.', '¿Qué pasa con el área cuando el largo y el ancho se parecen?'])


_CASOS_GEO = [
    [('Isabella dobla un cuadrado de papel uniendo dos esquinas opuestas y lo corta por el doblez.', '¿Qué figuras obtiene?',
      ['Dos triángulos', 'Dos cuadrados', 'Dos círculos', 'Cuatro rectángulos'], 'El doblez por la diagonal parte el cuadrado en dos triángulos iguales.'),
     ('Mateo pone dos cuadrados iguales uno al lado del otro, sin dejar espacio.', '¿Qué figura forman?',
      ['Un rectángulo', 'Un triángulo', 'Un círculo', 'Un cuadrado más pequeño'], 'Queda una figura de 4 lados, dos largos y dos cortos: un rectángulo.')],
    [('Una caja tiene forma de cubo. Salomé quiere pintar cada cara de un color distinto.', '¿Cuántos colores necesita?',
      ['6', '4', '8', '12'], 'El cubo tiene 6 caras: una por cada color.'),
     ('Juan dice que la hoja de su cuaderno es un cuadrado porque tiene 4 lados.', '¿Tiene razón?',
      ['No: tiene 4 lados, pero no todos miden lo mismo; es un rectángulo', 'Sí: toda figura de 4 lados es un cuadrado',
       'Sí: sus 4 esquinas son iguales', 'No: tiene 3 lados'], 'Un cuadrado necesita 4 lados iguales; la hoja es más larga que ancha.')],
    [('Tomás tiene palitos de 3 cm, 4 cm y 9 cm.', '¿Puede formar un triángulo con ellos?',
      ['No: 3 + 4 es menor que 9, así que los dos palitos cortos no alcanzan a unirse', 'Sí: con tres palitos siempre se forma un triángulo',
       'Sí, pero solo un triángulo equilátero', 'No: se necesitan cuatro palitos'],
      'En un triángulo, la suma de dos lados cualesquiera debe ser mayor que el tercero.'),
     ('Un rectángulo de 6 cm × 4 cm se corta por una de sus diagonales.', '¿Qué se obtiene?',
      ['Dos triángulos iguales de 12 cm² cada uno', 'Dos triángulos de 24 cm² cada uno', 'Dos rectángulos de 12 cm²', 'Un triángulo y un cuadrado'],
      'El rectángulo tiene 24 cm²; la diagonal lo parte en dos triángulos iguales de 12 cm².')],
    [('Emiliano afirma que en todo cuadrilátero los ángulos interiores suman 360°.', '¿Qué argumento lo justifica?',
      ['Una diagonal lo divide en dos triángulos, y los ángulos de cada uno suman 180°', 'Todos sus ángulos miden 90°',
       'Porque tiene 4 lados y cada lado vale 90°', 'Porque sus lados suman 360'],
      'Dos triángulos: 180° + 180° = 360°. Funciona para cualquier cuadrilátero, no solo para el cuadrado.'),
     ('Mariana dice que si se duplica el lado de un cuadrado, su área también se duplica.', '¿Tiene razón?',
      ['No: el área se multiplica por 4; por ejemplo, de 3 × 3 = 9 pasa a 6 × 6 = 36', 'Sí: todo se duplica', 'No: el área se triplica', 'No: el área no cambia'],
      'Los dos lados se duplican, así que el área se multiplica por 2 × 2 = 4.')],
    [('Una escalera de 5 m está apoyada en una pared, con el pie a 3 m de la pared. Jerónimo dice que llega a 4 m de altura.', '¿Tiene razón?',
      ['Sí: por el teorema de Pitágoras, 3² + 4² = 5²', 'No: llega a 2 m, porque 5 − 3 = 2', 'No: llega a 8 m, porque 5 + 3 = 8', 'No: llega a 5 m'],
      'La escalera es la hipotenusa: √(5² − 3²) = √16 = 4 m.'),
     ('Un cilindro y un cono tienen la misma base y la misma altura. Salomé dice que el cono tiene la mitad del volumen del cilindro.', '¿Tiene razón?',
      ['No: el cono tiene la tercera parte del volumen del cilindro', 'Sí: el cono es la mitad del cilindro', 'No: tienen el mismo volumen', 'No: el cono tiene el doble'],
      'V cono = (1/3) · área de la base · altura; V cilindro = área de la base · altura.')],
]


def r_geo_casos(n, r, k):
    ctx, enun, ops, expl = _CASOS_GEO[n][k]
    return Q(ctx, enun, ops, expl, ['Haz un dibujo de la situación.', 'Comprueba cada opción con el dibujo o con una cuenta.'])


def r_geo_escala(n, r, k):
    nom = r.choice(NOMBRES)
    if n == 0:
        c1 = r.randint(5, 9)
        c2 = r.randint(3, c1 - 1)
        return Q(f'{nom} mide el largo de una mesa con su cuarta (la mano abierta) y le da {c1} cuartas. Su papá mide la misma mesa y le da {c2} cuartas.',
                 '¿Por qué les dio distinto?', ['Porque la mano del papá es más grande', 'Porque la mesa se encogió', 'Porque el papá contó mal', 'Porque las mesas cambian de tamaño'],
                 'Con una unidad más grande se necesitan menos unidades para medir lo mismo.',
                 ['La mesa es la misma: ¿qué cambió?', '¿Quién tiene la mano más grande?'])
    if n == 1:
        x = r.randint(30, 50)
        y = r.randint(18, x - 8)
        return Q(f'{nom} recorre el patio en {x} pasos y su profesor recorre el mismo patio en {y} pasos.', '¿Quién da los pasos más largos?',
                 ['El profesor: necesita menos pasos para el mismo recorrido', f'{nom}: da más pasos', 'Los dos dan pasos iguales', 'No se puede saber'],
                 'Si el recorrido es el mismo, quien da menos pasos tiene pasos más largos.',
                 ['El largo del patio no cambia.', 'Entre más largo es el paso, menos pasos se necesitan.'])
    l, a = r.randint(3, 9), r.randint(2, 7)
    if n == 2:
        if k == 0:
            return Q(f'Un rectángulo mide {l} cm por {a} cm. {nom} dice que si se duplican el largo y el ancho, el área también se duplica.', '¿Tiene razón?',
                     [f'No: el área pasa de {l * a} cm² a {4 * l * a} cm²; se multiplica por 4', 'Sí: el área se duplica', f'No: el área pasa a {l * a + 4} cm²', 'No: el área no cambia'],
                     f'Nuevo rectángulo: {2 * l} × {2 * a} = {4 * l * a} cm², que es 4 veces {l * a}.',
                     ['Calcula el área antes y después.', 'Al duplicar los dos lados, ¿por cuánto se multiplica el producto?'])
        return Q(f'Un rectángulo mide {l} cm por {a} cm. {nom} dice que si se duplican el largo y el ancho, el perímetro se multiplica por 4.', '¿Tiene razón?',
                 [f'No: el perímetro pasa de {2 * (l + a)} cm a {4 * (l + a)} cm; se duplica', 'Sí: el perímetro se multiplica por 4', 'No: el perímetro no cambia', f'No: el perímetro aumenta {2} cm'],
                 f'Antes: 2 × ({l} + {a}) = {2 * (l + a)} cm. Después: 2 × ({2 * l} + {2 * a}) = {4 * (l + a)} cm.',
                 ['Calcula el perímetro antes y después.', 'El perímetro es una suma de lados: si cada lado se duplica, la suma también.'])
    if n == 3:
        f = r.choice([3, 4])
        return Q(f'Un mural rectangular de {l} m × {a} m se amplía {f} veces en cada dirección. {nom} dice que necesitará {f} veces más pintura.', '¿Tiene razón?',
                 [f'No: el área se multiplica por {f * f}, así que necesitará {f * f} veces más pintura', 'Sí: si se amplía ' + str(f) + ' veces, la pintura también',
                  f'No: necesitará {2 * f} veces más', 'No: necesitará la misma pintura'],
                 f'Área original: {l * a} m². Ampliada: {f * l} × {f * a} = {f * f * l * a} m², que es {f * f} veces la original.',
                 ['La pintura depende del área.', f'Si cada lado se multiplica por {f}, el área se multiplica por {f} × {f}.'])
    f = r.choice([2, 3])
    s = r.randint(2, 5)
    return Q(f'Una caja cúbica de {s} cm de arista se reemplaza por otra con aristas {f} veces más largas. {nom} afirma que le cabe {f} veces más.', '¿Tiene razón?',
             [f'No: el volumen se multiplica por {f ** 3}: pasa de {ent(s ** 3)} cm³ a {ent((f * s) ** 3)} cm³', 'Sí: el volumen se multiplica por ' + str(f),
              f'No: el volumen se multiplica por {f * f}', 'No: le cabe lo mismo'],
             f'El volumen depende de tres medidas, y cada una se multiplica por {f}: {f} × {f} × {f} = {f ** 3}.',
             ['Calcula el volumen de las dos cajas.', 'Largo, ancho y alto cambian a la vez.'])


def r_geo_angulos(n, r, k):
    nom = r.choice(NOMBRES)
    if n <= 1:
        t, c = r.randint(1, 4), r.randint(1, 4)
        if n == 0:
            tot = 3 * t + 4 * c
            return Q(f'{nom} dibujó {t} triángulo{"s" if t > 1 else ""} y {c} cuadrado{"s" if c > 1 else ""}. Dice que en total hay {tot - 1} esquinas.', '¿Tiene razón?',
                     opciones(f'No: hay {tot} esquinas', 'Sí, hay ' + str(tot - 1), f'No: hay {t + c}', f'No: hay {4 * (t + c)}'),
                     f'Cada triángulo tiene 3 esquinas y cada cuadrado 4: {3 * t} + {4 * c} = {tot}.',
                     ['¿Cuántas esquinas tiene un triángulo? ¿Y un cuadrado?', 'Cuenta las de cada tipo de figura y súmalas.'])
        tot = 4 * t + 5 * c
        return Q(f'{nom} armó con palitos {t} cuadrado{"s" if t > 1 else ""} y {c} pentágono{"s" if c > 1 else ""} separados. Dice que usó {4 * (t + c)} palitos.', '¿Tiene razón?',
                 opciones(f'No: usó {tot}, porque cada pentágono tiene 5 lados', 'Sí: cada figura usa 4 palitos', f'No: usó {t + c}', f'No: usó {5 * (t + c)}'),
                 f'{t} × 4 + {c} × 5 = {4 * t} + {5 * c} = {tot} palitos.',
                 ['¿Cuántos lados tiene un pentágono?', 'Un palito por cada lado.'])
    if n == 2:
        a = r.randint(35, 80)
        b = r.randint(30, 140 - a)
        c = 180 - a - b
        return Q(f'Un triángulo tiene dos ángulos de {a}° y {b}°. {nom} dice que el tercero mide {360 - a - b}°.', '¿Tiene razón?',
                 opciones(f'No: mide {c}°, porque los ángulos de un triángulo suman 180°', 'Sí: los ángulos suman 360°', f'No: mide {a + b}°', f'No: mide {abs(90 - c)}°'),
                 f'180° − {a}° − {b}° = {c}°.', ['¿Cuánto suman los ángulos de un triángulo?', 'Resta los dos ángulos conocidos de ese total.'])
    if n == 3:
        a = r.randint(25, 70)
        b = r.randint(20, 150 - a)
        c = 180 - a - b
        tipo = 'rectángulo' if c == 90 or max(a, b, c) == 90 else 'obtusángulo' if max(a, b, c) > 90 else 'acutángulo'
        todos = ['acutángulo', 'rectángulo', 'obtusángulo']
        return Q(f'Un triángulo tiene ángulos de {a}° y {b}°.', '¿Qué tipo de triángulo es según sus ángulos, y por qué?',
                 [f'{tipo.capitalize()}: el tercer ángulo mide {c}°'] + [f'{t.capitalize()}: el tercer ángulo mide {c}°' for t in todos if t != tipo]
                 + [f'Equilátero: todos sus ángulos miden 60°'][:4 - len(todos)],
                 f'El tercer ángulo mide 180° − {a}° − {b}° = {c}°. El mayor es {max(a, b, c)}°: el triángulo es {tipo}.',
                 ['Calcula primero el tercer ángulo.', 'Si hay un ángulo de más de 90°, es obtusángulo; si hay uno de 90°, rectángulo.'])
    lados = r.choice([5, 6, 8, 10, 12])
    ang = (lados - 2) * 180 // lados if (lados - 2) * 180 % lados == 0 else None
    nombre = {5: 'pentágono', 6: 'hexágono', 8: 'octágono', 10: 'decágono', 12: 'dodecágono'}[lados]
    mal = 360 // lados
    return Q(f'{nom} afirma que cada ángulo interior de un {nombre} regular mide {mal}°.', '¿Tiene razón?',
             opciones(f'No: mide {ang}°, porque ({lados} − 2) × 180° ÷ {lados} = {ang}°', 'Sí: 360° ÷ ' + str(lados) + ' = ' + str(mal) + '°',
                      'No: mide 180°', f'No: mide {(lados - 2) * 180}°'),
             f'Los ángulos interiores de un polígono de {lados} lados suman ({lados} − 2) × 180° = {(lados - 2) * 180}°; repartidos en {lados}: {ang}°. '
             f'Los {mal}° son el ángulo exterior.',
             ['Divide el polígono en triángulos desde un vértice: ¿cuántos salen?', 'Cada triángulo aporta 180°.'])


# ================================================================== RAZONAMIENTO Y ARGUMENTACIÓN · ALEATORIO
def r_ale_grafica(n, r, k):
    nom = r.choice(NOMBRES)
    tema, cats, v = _encuesta(min(n, 2), r)
    graf = barras(tema.capitalize(), cats, v, 'Estudiantes')
    ctx = f'La gráfica muestra {art(tema)} de los estudiantes de un curso. {nom} hace una afirmación sobre ella.'
    if n == 0:
        i, j = sorted(range(4), key=lambda x: -v[x])[:2]
        d = v[i] - v[j]
        return Q(ctx + f' Dice: «{cats[i]} tiene {d + 1} votos más que {cats[j]}».', '¿Tiene razón?',
                 opciones(f'No: {cats[i]} tiene {v[i]} y {cats[j]} tiene {v[j]}; la diferencia es {d}', f'Sí: la diferencia es {d + 1}',
                          f'No: la diferencia es {v[i] + v[j]}', f'No: {cats[j]} tiene más votos que {cats[i]}'),
                 f'{v[i]} − {v[j]} = {d}.', ['Lee el valor de las dos barras.', 'Resta para saber cuántos votos más tiene una que la otra.'], graf)
    if n == 1:
        a, b, c, d = v
        verdad = a + b > c + d
        return Q(ctx + f' Dice: «Entre {cats[0]} y {cats[1]} hay más votos que entre {cats[2]} y {cats[3]}».', '¿Tiene razón?',
                 [f'{"Sí" if verdad else "No"}: {a} + {b} = {a + b} y {c} + {d} = {c + d}', f'{"No" if verdad else "Sí"}: {a} + {b} = {a + b} y {c} + {d} = {c + d}',
                  f'Sí: {cats[0]} es la barra más alta', 'No se puede saber con la gráfica'],
                 f'{cats[0]} + {cats[1]} = {a + b}; {cats[2]} + {cats[3]} = {c + d}. La afirmación es {"verdadera" if verdad else "falsa"}.',
                 ['Suma las dos primeras barras y luego las dos últimas.', 'Compara las dos sumas.'], graf)
    tot = sum(v)
    i = v.index(max(v))
    frac, texto = {2: (Fraction(1, 2), 'más de la mitad'), 3: (Fraction(1, 4), 'más de la cuarta parte'), 4: (Fraction(1, 3), 'más de la tercera parte')}[n]
    j = i if k == 0 else v.index(min(v))
    verdad = Fraction(v[j], tot) > frac
    lim = tot * frac
    return Q(ctx + f' Dice: «{texto.capitalize()} del curso eligió {cats[j]}».', '¿Tiene razón?',
             [f'{"Sí" if verdad else "No"}: {v[j]} de {tot} {"supera" if verdad else "no supera"} {dec(float(lim), 1)}', f'{"No" if verdad else "Sí"}: {v[j]} de {tot} {"no supera" if verdad else "supera"} {dec(float(lim), 1)}',
              f'Sí: {cats[j]} tiene {v[j]} votos, que es más que cualquier otra opción' if j != i else f'No: {cats[j]} no es la opción más votada',
              'No se puede saber sin conocer el total'],
             f'El total es {tot}; {texto.split("de ")[1]} es {dec(float(lim), 1)}. {cats[j]} tiene {v[j]}, así que la afirmación es {"verdadera" if verdad else "falsa"}.',
             ['Suma todas las barras para conocer el total.', f'Calcula {texto.split("de ")[1]} del total y compárala.'], graf)


def r_ale_bolsa(n, r, k):
    nom = r.choice(NOMBRES)
    if n <= 1:
        c = r.sample(range(2, 10), 3)
        col = ['Roja', 'Azul', 'Verde']
        i = c.index(max(c))
        return Q(f'En una bolsa hay {c[0]} bolas rojas, {c[1]} azules y {c[2]} verdes. {nom} saca una sin mirar.', '¿De qué color es más probable que salga?',
                 [col[i]] + [x for x in col if x != col[i]] + ['Todos los colores son igual de probables'],
                 f'Hay más bolas {["rojas", "azules", "verdes"][i]} ({c[i]}), así que ese color tiene más posibilidades.',
                 ['¿De qué color hay más bolas?', 'Entre más bolas de un color, más fácil es sacarlo.'])
    if n == 2:
        ro = r.randint(3, 8)
        az = ro if k == 0 else ro + r.choice([-2, -1, 1, 2])
        justo = ro == az
        return Q(f'En una bolsa hay {ro} bolas rojas y {az} azules. Sofía gana si sale roja y Mateo gana si sale azul.', '¿Es justo el juego?',
                 [f'{"Sí" if justo else "No"}: hay {ro} rojas y {az} azules', f'{"No" if justo else "Sí"}: hay {ro} rojas y {az} azules',
                  'Sí: los dos tienen un color para ganar', 'No: siempre gana el que juega primero'],
                 f'El juego es justo solo si los dos tienen la misma probabilidad: {ro}/{ro + az} y {az}/{ro + az}.',
                 ['Compara cuántas bolas tiene cada jugador a su favor.', 'Que cada uno tenga un color no basta.'])
    while True:
        r1, t1, r2, t2 = r.randint(2, 6), r.randint(8, 15), r.randint(3, 9), r.randint(10, 30)
        p1, p2 = Fraction(r1, t1), Fraction(r2, t2)
        if r1 < t1 and r2 < t2 and p1 != p2 and r2 > r1 and p1 > p2:
            break
    return Q(f'La bolsa A tiene {t1} bolas, de las cuales {r1} son rojas. La bolsa B tiene {t2} bolas, de las cuales {r2} son rojas. {nom} quiere sacar una roja.',
             '¿Qué bolsa le conviene y por qué?',
             [f'La bolsa A: {r1}/{t1} es mayor que {r2}/{t2}', 'La bolsa B, porque tiene más bolas rojas', 'Las dos dan la misma probabilidad', 'La bolsa B, porque tiene más bolas en total'],
             f'P(A) = {r1}/{t1} ≈ {dec(r1 / t1)} y P(B) = {r2}/{t2} ≈ {dec(r2 / t2)}. Importa la proporción, no la cantidad de rojas.',
             ['Escribe la probabilidad de cada bolsa como fracción.', 'Convierte las fracciones a decimales para compararlas.'])


def r_ale_promedio(n, r, k):
    nom = r.choice(NOMBRES)
    if n <= 1:
        cursos = ['Primero A', 'Primero B'] if n == 0 else ['Tercero A', 'Tercero B', 'Tercero C']
        nin = [r.randint(8, 20) for _ in cursos]
        nis = [r.randint(8, 20) for _ in cursos]
        if sum(nin) == sum(nis):
            nis[0] += 1
        verdad = sum(nis) > sum(nin)
        return Q(f'La tabla muestra cuántas niñas y cuántos niños hay en cada curso. {nom} dice que en total hay más niños que niñas.', '¿Tiene razón?',
                 [f'{"Sí" if verdad else "No"}: hay {sum(nis)} niños y {sum(nin)} niñas', f'{"No" if verdad else "Sí"}: hay {sum(nis)} niños y {sum(nin)} niñas',
                  'Sí: en el primer curso hay más niños', 'No se puede saber con la tabla'],
                 f'Niñas: {" + ".join(map(str, nin))} = {sum(nin)}. Niños: {" + ".join(map(str, nis))} = {sum(nis)}.',
                 ['Suma la columna de las niñas y la de los niños.', 'Compara los dos totales.'],
                 tabla('Estudiantes por curso', ['Curso', 'Niñas', 'Niños'], [[c, a, b] for c, a, b in zip(cursos, nin, nis)]))
    if n in (2, 3):
        while True:
            v = [r.randint(3, 12) for _ in range(4)]
            nuevo = r.randint(6, 15)
            if sum(v) % 4 == 0 and (sum(v) + nuevo) % 5 == 0 and nuevo > sum(v) / 4:
                break
        m1, m2 = sum(v) // 4, (sum(v) + nuevo) // 5
        if n == 3 and k == 1:
            return Q(f'Los puntajes de un equipo fueron {", ".join(map(str, v))}. {nom} dice que si a cada puntaje se le suman 2 puntos, el promedio no cambia.', '¿Tiene razón?',
                     [f'No: el promedio pasa de {m1} a {m1 + 2}', 'Sí: el promedio no cambia', f'No: el promedio pasa a {m1 + 8}', f'No: el promedio pasa a {2 * m1}'],
                     f'Si todos aumentan 2, la suma aumenta 4 × 2 = 8 y el promedio aumenta 8 ÷ 4 = 2: de {m1} a {m1 + 2}.',
                     ['Calcula el promedio antes y después.', '¿Cuánto aumenta la suma si cada dato aumenta 2?'])
        return Q(f'Los puntajes de {nom} en cuatro juegos fueron {", ".join(map(str, v))}. En el quinto juego obtuvo {nuevo}. Dice que su promedio bajó.', '¿Tiene razón?',
                 opciones(f'No: el promedio subió de {m1} a {m2}', 'Sí: al agregar un dato el promedio siempre baja', f'No: el promedio sigue en {m1}', f'Sí: el promedio bajó a {m1 - 1}'),
                 f'Promedio inicial: {sum(v)} ÷ 4 = {m1}. Con el quinto: {sum(v) + nuevo} ÷ 5 = {m2}. Como {nuevo} es mayor que {m1}, el promedio sube.',
                 ['Compara el nuevo dato con el promedio que ya tenía.', 'Calcula el promedio de los cinco datos.'])
    while True:
        na, nb = r.choice([(10, 30), (20, 30), (15, 35), (10, 40), (20, 20)])
        ma, mb = r.randint(30, 45) / 10, r.randint(30, 45) / 10
        w = (na * ma + nb * mb) / (na + nb)
        if ma != mb and abs(w * 10 - round(w * 10)) < 1e-9 and (k == 1 or na != nb):
            break
    s = (ma + mb) / 2
    iguales = na == nb
    return Q(f'En el grupo A hay {na} estudiantes con promedio {dec(ma)} y en el grupo B hay {nb} estudiantes con promedio {dec(mb)}. {nom} dice que el promedio de todos es {dec(s)}.',
             '¿Tiene razón?',
             opciones((f'Sí: los grupos tienen igual número de estudiantes, así que el promedio total es {dec(w)}' if iguales else
                       f'No: el promedio total es {dec(w)}, porque los grupos tienen distinto número de estudiantes'),
                      ('No: el promedio total es ' + dec(s + 0.2) if iguales else 'Sí: siempre se promedian los dos promedios'),
                      f'No: el promedio total es {dec(ma + mb)}', 'No se puede calcular sin las notas de cada estudiante'),
             f'Suma de notas: {na} × {dec(ma)} + {nb} × {dec(mb)} = {dec(na * ma + nb * mb)}. Entre {na + nb} estudiantes: {dec(w)}.',
             ['Cada grupo pesa según su número de estudiantes.', 'Calcula la suma total de las notas y divídela entre el total de estudiantes.'])


def r_ale_conteo(n, r, k):
    nom = r.choice(NOMBRES)
    if n == 0:
        m = r.choice([3, 4])
        ok = m * (m - 1) // 2
        return Q(f'{m} amigos quieren jugar en parejas. {nom} dice que se pueden formar {m} parejas distintas.' if m == 4 else
                 f'{m} amigos quieren jugar en parejas. {nom} dice que se pueden formar 6 parejas distintas.', '¿Tiene razón?',
                 opciones(f'No: se pueden formar {ok} parejas', 'Sí, tiene razón', f'No: se pueden formar {m * m}', f'No: solo se puede formar 1'),
                 f'Si los amigos son A, B, C{", D" if m == 4 else ""}: AB, AC, BC{", AD, BD, CD" if m == 4 else ""}. Son {ok} parejas.',
                 ['Ponle una letra a cada amigo y escribe todas las parejas.', 'La pareja AB es la misma que BA.'])
    if n in (1, 2):
        a, b = r.choice([(x, y) for x in range(2, 6) for y in range(2, 6) if (x, y) != (2, 2)])
        c = r.randint(2, 4) if n == 2 else 1
        ok = a * b * c
        prendas = f'{a} camisetas y {b} pantalonetas' + (f' y {c} pares de tenis' if n == 2 else '')
        return Q(f'{nom} tiene {prendas}. Dice que puede vestirse de {a + b + c - (1 if n == 1 else 0)} maneras distintas.', '¿Tiene razón?',
                 opciones(f'No: puede vestirse de {ok} maneras', 'Sí: se suman las prendas', f'No: de {a * b} maneras' if n == 2 else f'No: de {a * b + 1} maneras', f'No: de {ok * 2} maneras'),
                 f'Cada camiseta se combina con cada pantaloneta{" y cada par de tenis" if n == 2 else ""}: {a} × {b}{f" × {c}" if n == 2 else ""} = {ok}.',
                 ['Haz un diagrama de árbol con las combinaciones.', 'Por cada camiseta hay varias opciones de lo demás: se multiplica.'])
    if n == 3:
        m = r.randint(5, 12)
        ok = m * (m - 1) // 2
        return Q(f'En una reunión hay {m} personas y cada una saluda de mano una vez a cada una de las demás. {nom} dice que hay {m * (m - 1)} saludos.', '¿Tiene razón?',
                 opciones(f'No: hay {ok} saludos, porque cada saludo se contó dos veces', 'Sí: cada persona da ' + str(m - 1) + ' saludos', f'No: hay {m * m}', f'No: hay {m}'),
                 f'Cada persona saluda a {m - 1}, pero el saludo de A con B es el mismo que el de B con A: {m} × {m - 1} ÷ 2 = {ok}.',
                 ['Prueba con 3 personas y cuenta los saludos.', '¿El saludo entre A y B se cuenta una o dos veces?'])
    m = r.randint(5, 10)
    ok = m * (m - 1) * (m - 2)
    return Q(f'En una carrera de {m} atletas se entregan medallas de oro, plata y bronce. {nom} dice que hay {m ** 3} formas distintas de repartirlas.', '¿Tiene razón?',
             opciones(f'No: hay {ok} formas, porque un atleta no puede ganar dos medallas', 'Sí: cada medalla tiene ' + str(m) + ' opciones',
                      f'No: hay {ok // 6} formas', f'No: hay {3 * m} formas'),
             f'Oro: {m} opciones; plata: {m - 1}; bronce: {m - 2}. Total: {m} × {m - 1} × {m - 2} = {ok}. El orden importa.',
             ['Después de entregar el oro, ¿cuántos atletas quedan para la plata?', 'Multiplica las opciones de cada medalla.'])


_MUESTRA = [
    [('Para saber qué fruta prefiere el curso, Simón le preguntó solo a su mejor amigo.', '¿Sirve esa respuesta para saber lo que prefiere todo el curso?',
      ['No: hay que preguntarles a todos o a muchos compañeros', 'Sí: el amigo sabe lo que piensan todos', 'Sí: con una respuesta basta', 'No: hay que preguntarle a la profesora'],
      'Una sola persona no representa a todo el curso.'),
     ('En una caja solo hay crayones rojos. Sara saca uno sin mirar.', '¿Qué pasará?',
      ['Seguro saldrá rojo', 'Puede salir azul', 'Es imposible que salga rojo', 'Saldrá verde'], 'Si todos son rojos, es seguro que sale rojo.')],
    [('Una encuesta sobre el juego favorito del colegio se hizo solo a los niños que estaban jugando fútbol en el recreo.', '¿Por qué los resultados pueden no representar a todo el colegio?',
      ['Porque se preguntó a un grupo al que ya le gusta el fútbol', 'Porque se hizo en el recreo y no en clase', 'Porque los resultados siempre representan a todos', 'Porque hay que preguntar solo a los profesores'],
      'La muestra está sesgada: favorece a quienes ya juegan fútbol.'),
     ('Al lanzar una moneda 4 veces salió cara las 4 veces. Pedro dice que la próxima vez seguro saldrá sello.', '¿Tiene razón?',
      ['No: cada lanzamiento es independiente; cara y sello siguen siendo igual de posibles', 'Sí: ya le toca a sello', 'Sí: la moneda no puede repetir 5 veces', 'No: seguro saldrá cara otra vez'],
      'La moneda no recuerda los resultados anteriores.')],
    [('En un curso, el promedio de estatura es 1,40 m.', '¿Qué se puede concluir?',
      ['Que no todos tienen que medir 1,40 m: puede haber estudiantes más altos y más bajos', 'Que todos miden exactamente 1,40 m', 'Que nadie mide 1,40 m', 'Que la mitad mide 1,40 m'],
      'El promedio resume los datos, pero no dice que todos sean iguales.'),
     ('En un juego se lanza un dado: Ana gana si sale un número par y Luis si sale 5 o 6.', '¿Es justo el juego?',
      ['No: Ana tiene 3 de 6 posibilidades y Luis solo 2 de 6', 'Sí: los dos tienen números para ganar', 'No: Luis tiene más posibilidades', 'Sí: el dado siempre es justo'],
      'Ana gana con 2, 4 o 6 (3 casos); Luis con 5 o 6 (2 casos). Además, el 6 sirve a los dos.')],
    [('Una encuesta en línea sobre el uso del transporte público solo la respondieron personas con internet en casa.', '¿Cuál es el principal problema?',
      ['La muestra puede no representar a quienes no tienen internet', 'La muestra es demasiado grande', 'Las encuestas en línea siempre son exactas', 'No hay ningún problema'],
      'Quedan por fuera las personas sin internet, que pueden usar el transporte de otra manera.'),
     ('En una gráfica de barras, el eje vertical empieza en 90 y no en 0. La barra A llega a 95 y la B a 100.', '¿Por qué la gráfica puede engañar?',
      ['Hace ver a B como el doble de A, aunque solo es un poco mayor', 'Porque las barras deberían ser horizontales', 'Porque A y B son iguales', 'No engaña: B es el doble de A'],
      'Desde 90, la barra B se ve el doble de alta (10 frente a 5), pero 100 es apenas un 5 % más que 95.')],
    [('Un estudio encontró que en los meses en que se venden más helados también hay más casos de quemaduras de sol.', '¿Qué conclusión es la más razonable?',
      ['Ambas cosas aumentan por una causa común: el calor y el sol', 'Comer helado causa quemaduras de sol', 'Las quemaduras hacen que la gente compre helados', 'Los datos no tienen ninguna relación'],
      'Que dos cosas cambien juntas (correlación) no significa que una cause la otra.'),
     ('Un medicamento se probó en 10 personas y 8 mejoraron. La empresa dice que funciona en el 80 % de la población.', '¿Por qué la afirmación es débil?',
      ['La muestra es muy pequeña y no hubo un grupo de comparación', 'Porque 8 de 10 no es el 80 %', 'Porque los medicamentos nunca funcionan', 'No es débil: 10 personas bastan'],
      'Con tan pocas personas y sin comparar con quienes no lo tomaron, no se puede generalizar.')],
]


def r_ale_muestra(n, r, k):
    ctx, enun, ops, expl = _MUESTRA[n][k]
    return Q(ctx, enun, ops, expl, ['Pregúntate si los datos representan a todos.', 'Busca una explicación distinta que también encaje con los datos.'])


# ================================================================== RESOLUCIÓN DE PROBLEMAS · NUMÉRICO-VARIACIONAL
def p_num_dinero(n, r, k):
    nom = r.choice(NOMBRES)
    if n == 0:
        a = r.choice([500, 1000])
        b = r.choice([x for x in (200, 300, 400, 600, 700) if x < a])
        return Q(f'{nom} tiene {pesos(a)} y compra un dulce de {pesos(b)}.', '¿Cuánto dinero le queda?',
                 opciones(a - b, a + b, b, a - b + 100, fmt=pesos), f'{pesos(a)} − {pesos(b)} = {pesos(a - b)}.',
                 ['Si gasta dinero, le queda menos: se resta.', 'Cuenta de 100 en 100 desde lo que costó hasta lo que tenía.'])
    if n == 1:
        a = r.choice([10000, 20000])
        p1, p2 = r.choice(range(1500, 6001, 500)), r.choice(range(1000, 4001, 500))
        return Q(f'{nom} paga con un billete de {pesos(a)} un cuaderno de {pesos(p1)} y una caja de colores de {pesos(p2)}.', '¿Cuánto le devuelven?',
                 opciones(a - p1 - p2, p1 + p2, a - p1, a - p2, fmt=pesos), f'Gasta {pesos(p1)} + {pesos(p2)} = {pesos(p1 + p2)}. Le devuelven {pesos(a)} − {pesos(p1 + p2)} = {pesos(a - p1 - p2)}.',
                 ['Primero suma lo que gastó.', 'Luego resta ese total del billete.'])
    if n == 2:
        q, p, s = r.randint(3, 6), r.choice(range(2500, 6001, 500)), r.choice(range(3000, 9001, 1000))
        tot = q * p + s
        return Q(f'{nom} compra {q} cuadernos de {pesos(p)} cada uno y una cartuchera de {pesos(s)}. Paga con un billete de $50.000.', '¿Cuánto le devuelven?',
                 opciones(50000 - tot, tot, 50000 - p - s, 50000 - q * p, fmt=pesos),
                 f'Cuadernos: {q} × {pesos(p)} = {pesos(q * p)}. Total: {pesos(q * p)} + {pesos(s)} = {pesos(tot)}. Vueltas: $50.000 − {pesos(tot)} = {pesos(50000 - tot)}.',
                 ['Calcula cuánto cuestan los cuadernos.', 'Suma la cartuchera y resta del billete.'])
    if n == 3:
        P = r.choice(range(40000, 160001, 10000))
        d = r.choice([10, 15, 20, 25, 30])
        f = P * (100 - d) // 100
        return Q(f'Unos tenis cuestan {pesos(P)} y tienen un descuento del {d} %.', '¿Cuánto se paga por los tenis?',
                 opciones(f, P * d // 100, P - d * 1000, P * (100 + d) // 100, fmt=pesos),
                 f'Descuento: {d} % de {pesos(P)} = {pesos(P * d // 100)}. Se paga {pesos(P)} − {pesos(P * d // 100)} = {pesos(f)}.',
                 [f'Calcula el {d} % del precio.', 'Réstalo del precio original.'])
    P = r.choice(range(100000, 500001, 50000))
    a = r.choice([10, 20, 25])
    f = P * (100 + a) * (100 - a) // 10000
    return Q(f'Un celular costaba {pesos(P)}. En enero subió un {a} % y en febrero bajó un {a} % sobre el nuevo precio.', '¿Cuánto cuesta en febrero?',
             opciones(f, P, P * (100 - a) // 100, P * (100 + a) // 100, fmt=pesos),
             f'Enero: {pesos(P)} × {dec(1 + a / 100)} = {pesos(P * (100 + a) // 100)}. Febrero: × {dec(1 - a / 100)} = {pesos(f)}. No vuelve al precio inicial porque el {a} % de febrero se calcula sobre un precio mayor.',
             ['Calcula el precio después de cada cambio, uno por uno.', 'El segundo porcentaje se aplica sobre el precio ya aumentado.'])


def p_num_reparto(n, r, k):
    nom = r.choice(NOMBRES)
    if n == 0:
        g, c = r.randint(2, 4), r.randint(2, 5)
        fruta = r.choice(FRUTAS)
        return Q(f'{nom} tiene {g * c} {fruta} y los reparte en partes iguales entre {g} amigos.', '¿Cuántos le tocan a cada amigo?',
                 opciones(c, c + 1, g, g * c - g), f'{g * c} repartidos entre {g}: a cada uno le tocan {c}, porque {g} × {c} = {g * c}.',
                 ['Reparte de a uno, como cuando se dan cartas.', f'¿Qué número sumado {g} veces da {g * c}?'])
    if n in (1, 2):
        cap = 40 if n == 1 else r.choice([12, 24, 36])
        N = r.choice([x for x in range(90 if n == 1 else 100, 171 if n == 1 else 500) if x % cap])
        if n == 1 or k == 0:
            cosa = ('niños van de paseo en buses de 40 puestos' if n == 1 else f'huevos se empacan en cajas de {cap}')
            return Q(f'{ent(N)} {cosa}.', '¿Cuántos buses se necesitan como mínimo?' if n == 1 else '¿Cuántas cajas se necesitan para empacarlos todos?',
                     opciones(N // cap + 1, N // cap, N // cap + 2, N % cap),
                     f'{ent(N)} ÷ {cap} = {N // cap} y sobran {N % cap}. Esos {N % cap} también necesitan {"bus" if n == 1 else "caja"}: {N // cap + 1}.',
                     ['Divide el total entre la capacidad.', 'Si sobra algo, hace falta uno más.'])
        return Q(f'Se empacan {ent(N)} huevos en cajas de {cap} y solo se llenan cajas completas.', '¿Cuántos huevos quedan sin empacar?',
                 opciones(N % cap, N // cap, cap - N % cap, N % cap + 1), f'{ent(N)} = {cap} × {N // cap} + {N % cap}. Quedan {N % cap}.',
                 ['Divide el total entre ' + str(cap) + '.', 'Lo que sobra es el residuo de la división.'])
    if n == 3:
        a, b = r.choice([(6, 8), (8, 12), (9, 12), (10, 15), (12, 18), (6, 10), (15, 20)])
        l = a * b // math.gcd(a, b)
        return Q(f'De una estación sale un bus cada {a} minutos y otro cada {b} minutos. A las 6:00 a. m. salieron juntos.', '¿Cuántos minutos después vuelven a salir juntos?',
                 opciones(l, a * b, a + b, math.gcd(a, b)), f'Se busca el mínimo común múltiplo de {a} y {b}: {l} minutos.',
                 [f'Escribe los múltiplos de {a} y de {b}.', 'Busca el primero que aparezca en las dos listas.'])
    L1, L2 = r.choice([(24, 36), (30, 45), (48, 72), (40, 60), (36, 54), (42, 56)])
    g = math.gcd(L1, L2)
    return Q(f'Se tienen dos cintas de {L1} cm y {L2} cm. Se quieren cortar en pedazos iguales, lo más largos posible, sin que sobre nada.', '¿Cuánto debe medir cada pedazo?',
             opciones(g, L1 * L2 // g, g // 2, L2 - L1, 2 * g, L1 // 2, fmt=lambda v: f'{v} cm'),
             f'El pedazo debe dividir a {L1} y a {L2}: es el máximo común divisor, {g} cm. Salen {L1 // g} + {L2 // g} = {L1 // g + L2 // g} pedazos.',
             [f'Busca los divisores comunes de {L1} y {L2}.', 'Escoge el mayor de ellos.'])


def p_num_proporcion(n, r, k):
    nom = r.choice(NOMBRES)
    if n == 0:
        q, b = r.randint(2, 5), r.randint(2, 4)
        return Q(f'Cada bolsa trae {q} galletas. {nom} compra {b} bolsas.', '¿Cuántas galletas tiene?',
                 opciones(b * q, b + q, q, b * q + q), f'{" + ".join([str(q)] * b)} = {b * q} galletas.',
                 ['Cada bolsa tiene la misma cantidad.', f'Suma {q} tantas veces como bolsas hay.'])
    if n == 1:
        p, x = r.choice([(2, 3), (4, 3), (3, 2), (2, 5), (4, 5)])
        m = r.randint(2, 4)
        return Q(f'Para {p} personas se usan {x} tazas de arroz.', f'¿Cuántas tazas se necesitan para {p * m} personas?',
                 opciones(x * m, x + p * m - p, p * m, x * m + 1), f'{p * m} personas son {m} veces {p}: se necesitan {m} × {x} = {x * m} tazas.',
                 [f'¿Cuántas veces cabe {p} en {p * m}?', 'Si las personas se multiplican, las tazas también.'])
    if n == 2:
        u = r.choice(range(1500, 4501, 500))
        c, q = r.sample(range(2, 9), 2)
        return Q(f'{c} cuadernos cuestan {pesos(c * u)}.', f'¿Cuánto cuestan {q} cuadernos iguales?',
                 opciones(q * u, c * u, (q + 1) * u, q * c * u, (q - 1) * u, fmt=pesos),
                 f'Un cuaderno cuesta {pesos(c * u)} ÷ {c} = {pesos(u)}. {q} cuadernos: {q} × {pesos(u)} = {pesos(q * u)}.',
                 ['Calcula primero el precio de un cuaderno.', 'Luego multiplícalo por la cantidad pedida.'])
    if n == 3:
        w, d, w2 = r.choice([(4, 6, 3), (6, 4, 8), (3, 8, 4), (5, 12, 6), (8, 3, 6), (6, 10, 5)])
        return Q(f'{w} pintores pintan un colegio en {d} días.', f'¿Cuántos días tardarán {w2} pintores, trabajando al mismo ritmo?',
                 opciones(w * d // w2, d * w2 // w if d * w2 % w == 0 else d + 1, d, d + w - w2),
                 f'El trabajo total es {w} × {d} = {w * d} días-pintor. Con {w2} pintores: {w * d} ÷ {w2} = {w * d // w2} días. Es una proporción inversa.',
                 ['Más pintores terminan en menos días.', 'Calcula cuántos días tardaría un solo pintor.'])
    a, b = r.choice([(3, 6), (4, 12), (6, 12), (10, 15), (2, 6), (6, 3), (12, 4)])
    t = Fraction(a * b, a + b)
    return Q(f'Una llave llena un tanque en {a} horas y otra lo llena en {b} horas.', '¿Cuánto tardan en llenarlo si se abren las dos a la vez?',
             opciones(dec(float(t)) + ' h', dec((a + b) / 2) + ' h', dec(a + b) + ' h', dec(abs(a - b)) + ' h' if a != b else '1 h'),
             f'En una hora llenan 1/{a} + 1/{b} = {fr(Fraction(1, a) + Fraction(1, b))} del tanque. Para llenar el tanque completo tardan 1 ÷ {fr(Fraction(1, a) + Fraction(1, b))} = {dec(float(t))} h.',
             ['Calcula qué parte del tanque llena cada llave en una hora.', 'Suma esas partes y halla cuántas horas se necesitan para llenar 1 tanque.'])


def p_num_dospasos(n, r, k):
    nom = r.choice(NOMBRES)
    if n == 0:
        a = r.randint(8, 15)
        b = r.randint(2, a - 3)
        c = r.randint(2, 6)
        return Q(f'{nom} tenía {a} canicas. Le regaló {b} a su hermano y después se encontró {c}.', '¿Cuántas canicas tiene ahora?',
                 opciones(a - b + c, a + b + c, a - b, a - b - c), f'{a} − {b} = {a - b}; luego {a - b} + {c} = {a - b + c}.',
                 ['Regalar es quitar y encontrar es agregar.', 'Haz las operaciones en el orden en que ocurren.'])
    if n == 1:
        q, p, e = r.randint(3, 8), r.randint(6, 12), r.randint(2, 9)
        return Q(f'En una tienda hay {q} paquetes de {p} lápices y {e} lápices sueltos.', '¿Cuántos lápices hay en total?',
                 opciones(q * p + e, q + p + e, q * p, q * (p + e)), f'{q} × {p} = {q * p}; más {e} sueltos: {q * p + e}.',
                 ['Calcula primero los lápices de los paquetes.', 'Luego suma los sueltos.'])
    if n == 2:
        T = r.choice(range(24000, 120001, 12000))
        a, b = T // 3, T // 4
        return Q(f'{nom} recibió {pesos(T)}. Gastó 1/3 en transporte y 1/4 en comida.', '¿Cuánto dinero le queda?',
                 opciones(T - a - b, a + b, T - a, T // 12, fmt=pesos),
                 f'1/3 de {pesos(T)} = {pesos(a)}; 1/4 = {pesos(b)}. Gastó {pesos(a + b)} y le quedan {pesos(T - a - b)}.',
                 ['Calcula cada fracción del dinero por separado.', 'Resta lo gastado del total.'])
    if n == 3:
        Pb = r.choice(range(12000, 48001, 4000))
        p = r.choice([5, 10, 15, 20, 25])
        return Q(f'Un municipio tenía {ent(Pb)} habitantes y su población creció un {p} % en cinco años.', '¿Cuántos habitantes tiene ahora?',
                 opciones(Pb * (100 + p) // 100, Pb * p // 100, Pb * (100 + 2 * p) // 100, Pb * (100 - p) // 100, fmt=ent),
                 f'Aumento: {p} % de {ent(Pb)} = {ent(Pb * p // 100)}. Ahora: {ent(Pb)} + {ent(Pb * p // 100)} = {ent(Pb * (100 + p) // 100)}.',
                 [f'Calcula el {p} % de la población inicial.', 'Súmalo a la población inicial.'])
    Pb = r.choice(range(100000, 400001, 50000))
    a, b = r.choice([(10, 20), (20, 10), (10, 10), (20, 20), (10, 30)])
    f = Pb * (100 + a) * (100 + b) // 10000
    return Q(f'Un arriendo de {pesos(Pb)} sube un {a} % el primer año y un {b} % el segundo año.', '¿Cuánto cuesta después de los dos aumentos?',
             opciones(f, Pb * (100 + a + b) // 100, Pb * (100 + a) // 100, Pb * (100 + b) // 100, Pb * (100 + a + b + 10) // 100, fmt=pesos),
             f'Primer año: {pesos(Pb)} × {dec(1 + a / 100)} = {pesos(Pb * (100 + a) // 100)}. Segundo: × {dec(1 + b / 100)} = {pesos(f)}. No es lo mismo que subir {a + b} % de una vez.',
             ['Aplica los aumentos uno por uno.', 'El segundo aumento se calcula sobre el precio ya aumentado.'])


def p_num_ecuacion(n, r, k):
    nom = r.choice(NOMBRES)
    if n == 0:
        c, x = r.randint(3, 8), r.randint(4, 12)
        return Q(f'{nom} tenía algunas láminas. Le regalaron {c} y ahora tiene {x + c}.', '¿Cuántas láminas tenía al principio?',
                 opciones(x, x + 2 * c, c, x + c), f'Si al sumar {c} quedaron {x + c}, al principio tenía {x + c} − {c} = {x}.',
                 ['Piensa al revés: quítale lo que le regalaron.', f'¿Qué número más {c} da {x + c}?'])
    if n == 1:
        m, x = r.choice([6, 10, 12, 30]), r.randint(3, 9)
        return Q(f'En una tienda se compraron cajas iguales de {m} huevos y en total llegaron {m * x} huevos.', '¿Cuántas cajas se compraron?',
                 opciones(x, m * x - m, m * x + m, m), f'{m * x} ÷ {m} = {x} cajas, porque {x} × {m} = {m * x}.',
                 [f'¿Qué número multiplicado por {m} da {m * x}?', 'Divide el total entre los huevos de cada caja.'])
    if n == 2:
        a = r.randint(7, 15)
        S = 4 * a
        return Q(f'La edad del papá de {nom} es el triple de la de {nom}. Juntos suman {S} años.', f'¿Cuántos años tiene {nom}?',
                 opciones(a, 3 * a, S // 3 if S % 3 == 0 else S // 2, S - 3), f'{nom} tiene x años y el papá 3x: x + 3x = 4x = {S}, x = {a}. El papá tiene {3 * a}.',
                 ['Si una edad es x, ¿cómo se escribe la otra?', 'Suma las dos edades e iguala al total.'])
    if n == 3:
        x = r.randint(4, 25)
        b = r.randint(3, 15)
        c = 2 * x + b
        return Q(f'{nom} pensó un número, lo multiplicó por 2 y le sumó {b}. Obtuvo {c}.', '¿Qué número pensó?',
                 opciones(x, (c + b) // 2 if (c + b) % 2 == 0 else x + b, c // 2 - b if c // 2 > b else x + 2, c - b),
                 f'2x + {b} = {c} → 2x = {c - b} → x = {x}.', ['Plantea una ecuación con x.', 'Deshaz las operaciones en orden inverso: primero resta, luego divide.'])
    C_, L = r.choice(range(3000, 6001, 500)), r.choice([500, 1000, 1500])
    T1, T2 = 3 * C_ + 2 * L, C_ + 2 * L
    pide = 'un cuaderno' if k == 0 else 'un lápiz'
    ok = C_ if k == 0 else L
    return Q(f'En una papelería, 3 cuadernos y 2 lápices cuestan {pesos(T1)}, y 1 cuaderno y 2 lápices cuestan {pesos(T2)}.', f'¿Cuánto cuesta {pide}?',
             opciones(ok, L if k == 0 else C_, T1 // 5, (T1 - T2), fmt=pesos),
             f'La diferencia entre las dos compras son 2 cuadernos: {pesos(T1)} − {pesos(T2)} = {pesos(T1 - T2)}, así que un cuaderno cuesta {pesos(C_)}. '
             f'Entonces 2 lápices cuestan {pesos(T2)} − {pesos(C_)} = {pesos(2 * L)} y uno cuesta {pesos(L)}.',
             ['Compara las dos compras: ¿en qué se diferencian?', 'Esa diferencia te da el precio de 2 cuadernos.'])


# ================================================================== RESOLUCIÓN DE PROBLEMAS · GEOMÉTRICO-MÉTRICO
def p_geo_cerca(n, r, k):
    nom = r.choice(NOMBRES)
    if n == 0:
        l = r.choice([2, 3, 5, 6, 7, 8, 9])
        return Q(f'Un corral cuadrado tiene {l} metros de lado.', '¿Cuántos metros de malla se necesitan para rodearlo?',
                 opciones(4 * l, l * l, 2 * l, l + 4, fmt=lambda v: f'{v} m'), f'{l} + {l} + {l} + {l} = {4 * l} m.',
                 ['La malla va por los 4 lados.', 'Todos los lados del cuadrado miden lo mismo.'])
    l, a = r.sample(range(4, 16), 2)
    Pm = 2 * (l + a)
    if n == 1:
        return Q(f'Una huerta rectangular mide {l} m de largo y {a} m de ancho.', '¿Cuántos metros de cerca se necesitan para rodearla?',
                 opciones(Pm, l * a, l + a, 2 * l + a, fmt=lambda v: f'{v} m'), f'2 × ({l} + {a}) = {Pm} m.',
                 ['Suma los cuatro lados.', 'Hay dos lados de ' + str(l) + ' m y dos de ' + str(a) + ' m.'])
    if n == 2:
        pm = r.choice(range(3000, 8001, 500))
        return Q(f'Se va a cercar un lote rectangular de {l} m por {a} m. Cada metro de cerca cuesta {pesos(pm)}.', '¿Cuánto cuesta cercar el lote?',
                 opciones(Pm * pm, l * a * pm, (l + a) * pm, (2 * l + a) * pm, fmt=pesos), f'Perímetro: {Pm} m. Costo: {Pm} × {pesos(pm)} = {pesos(Pm * pm)}.',
                 ['Primero calcula el perímetro.', 'Multiplica los metros por el precio de cada metro.'])
    if n == 3:
        d = r.choice([2, 3, 4])
        l, a = d * r.randint(3, 8), d * r.randint(2, 6)
        Pm = 2 * (l + a)
        return Q(f'Alrededor de una cancha rectangular de {l} m × {a} m se clavan postes cada {d} m, empezando en una esquina.', '¿Cuántos postes se necesitan?',
                 opciones(Pm // d, Pm // d + 1, Pm // d + 4, Pm, fmt=str),
                 f'El perímetro es {Pm} m. Como el recorrido es cerrado, el último tramo termina en el primer poste: {Pm} ÷ {d} = {Pm // d} postes.',
                 ['Calcula el perímetro.', 'En un recorrido cerrado hay tantos postes como tramos.'])
    d = r.choice([2, 3, 4, 5, 6])
    return Q(f'Una pista circular tiene {d} m de diámetro. {nom} le da 2 vueltas completas. (Usa π ≈ 3,14).', '¿Cuántos metros recorre?',
             opciones(dec(2 * 3.14 * d) + ' m', dec(3.14 * d) + ' m', dec(2 * 3.14 * (d / 2) ** 2) + ' m', dec(4 * 3.14 * d) + ' m', dec(3.14 * d / 2) + ' m'),
             f'Una vuelta: π × d = 3,14 × {d} = {dec(3.14 * d)} m. Dos vueltas: {dec(2 * 3.14 * d)} m.',
             ['La longitud de una circunferencia es π por el diámetro.', 'Multiplica por el número de vueltas.'])


def p_geo_baldosas(n, r, k):
    if n == 0:
        f, c = r.randint(2, 4), r.randint(3, 5)
        return Q(f'El piso de un baño tiene {f} filas de {c} baldosas cada una.', '¿Cuántas baldosas tiene el piso?',
                 opciones(f * c, f + c, f * c + c, f * c - c), f'{" + ".join([str(c)] * f)} = {f * c} baldosas.',
                 ['Cada fila tiene la misma cantidad.', f'Suma {c} tantas veces como filas hay.'])
    l, a = r.sample(range(3, 10), 2)
    if n == 1:
        puestas = r.randint(2, l * a - 3) if k == 1 else 0
        if k == 1:
            return Q(f'Un salón de {l} m × {a} m se cubre con baldosas de 1 m × 1 m. Ya se pusieron {puestas}.', '¿Cuántas baldosas faltan?',
                     opciones(l * a - puestas, l * a, puestas, 2 * (l + a) - puestas if 2 * (l + a) > puestas else l * a + 1),
                     f'Se necesitan {l} × {a} = {l * a}. Faltan {l * a} − {puestas} = {l * a - puestas}.',
                     ['Calcula cuántas baldosas caben en total.', 'Resta las que ya están puestas.'])
        return Q(f'Un salón de {l} m × {a} m se cubre con baldosas de 1 m × 1 m.', '¿Cuántas baldosas se necesitan?',
                 opciones(l * a, 2 * (l + a), l + a, l * a + l), f'Caben {a} filas de {l}: {l} × {a} = {l * a}.',
                 ['Cada baldosa cubre 1 m².', 'El área del salón es largo por ancho.'])
    if n == 2:
        return Q(f'Un patio de {l} m × {a} m se va a cubrir con baldosas cuadradas de 50 cm de lado.', '¿Cuántas baldosas se necesitan?',
                 opciones(4 * l * a, l * a, 2 * l * a, 4 * (l + a)),
                 f'En cada metro caben 2 baldosas a lo largo y 2 a lo ancho: 4 por cada m². Área: {l * a} m² → {4 * l * a} baldosas.',
                 ['¿Cuántas baldosas de 50 cm caben en 1 m de largo?', '¿Y cuántas en 1 m²?'])
    if n == 3:
        L, H = r.randint(5, 9), r.choice([2.5, 3])
        A = L * H - 2
        return Q(f'Se va a pintar una pared de {L} m de largo y {dec(H)} m de alto que tiene una puerta de 1 m × 2 m.', '¿Cuántos metros cuadrados se pintan?',
                 opciones(dec(A) + ' m²', dec(L * H) + ' m²', dec(L * H + 2) + ' m²', dec(2 * (L + H)) + ' m²'),
                 f'Pared: {L} × {dec(H)} = {dec(L * H)} m². Menos la puerta (2 m²): {dec(A)} m².',
                 ['Calcula el área de la pared completa.', 'Resta el área de la puerta, que no se pinta.'])
    B, b, h = r.choice([(10, 6, 4), (12, 8, 5), (9, 5, 6), (14, 10, 3), (16, 8, 5)])
    return Q(f'Un lote tiene forma de trapecio: sus lados paralelos miden {B} m y {b} m, y la distancia entre ellos es {h} m.', '¿Cuál es el área del lote?',
             opciones((B + b) * h // 2, (B + b) * h, B * b * h // 2, (B - b) * h // 2, fmt=lambda v: f'{v} m²'),
             f'Área del trapecio = (B + b) × h ÷ 2 = ({B} + {b}) × {h} ÷ 2 = {(B + b) * h // 2} m².',
             ['Un trapecio se puede partir en un rectángulo y triángulos.', 'Promedia las dos bases y multiplica por la altura.'])


def p_geo_tiempo(n, r, k):
    nom = r.choice(NOMBRES)
    hora = lambda h, m: f'{h}:{m:02d}'
    if n == 0:
        h, d = r.randint(7, 9), r.randint(1, 3)
        return Q(f'La clase de música empieza a las {h} en punto y dura {d} hora{"s" if d > 1 else ""}.', '¿A qué hora termina?',
                 opciones(f'A las {h + d}', f'A las {h + d + 1}', f'A las {h}', f'A las {h - 1}'), f'{h} + {d} = {h + d}: termina a las {h + d} en punto.',
                 ['Avanza en el reloj las horas que dura la clase.', f'Cuenta desde las {h}.'])
    if n == 1:
        h, m0 = r.randint(7, 10), r.choice([0, 15, 30])
        d = r.choice(range(20, 51, 5))
        t = h * 60 + m0 + d
        fin = hora(t // 60, t % 60)
        return Q(f'{nom} empezó a hacer la tarea a las {hora(h, m0)} y se demoró {d} minutos.', '¿A qué hora terminó?',
                 opciones(fin, hora(h, (m0 + d) % 100) if m0 + d < 100 and m0 + d >= 60 else hora(t // 60 + 1, t % 60), hora(h + 1, m0), hora((t - 10) // 60, (t - 10) % 60)),
                 f'{hora(h, m0)} + {d} min = {fin}' + (' (al pasar de 60 minutos se cambia de hora).' if m0 + d >= 60 else '.'),
                 ['Suma los minutos.', 'Si pasas de 60 minutos, avanza una hora y resta 60.'])
    if n == 2:
        h1, m1 = r.randint(7, 10), r.choice([35, 40, 45, 50])
        h2, m2 = h1 + r.randint(1, 2), r.choice([10, 15, 20, 25])
        tot = (h2 * 60 + m2) - (h1 * 60 + m1)
        txt = lambda mins: (f'{mins // 60} h' + (f' {mins % 60} min' if mins % 60 else '')) if mins >= 60 else f'{mins} min'
        mal = f'{h2 - h1} h {m1 - m2} min'
        return Q(f'Un bus sale a las {hora(h1, m1)} y llega a las {hora(h2, m2)}.', '¿Cuánto dura el viaje?',
                 opciones(txt(tot), mal, txt(tot + 60), txt(tot + 10), txt(tot + 30), txt(tot - 10)),
                 f'De {hora(h1, m1)} a {hora(h1 + 1, 0)} hay {60 - m1} min; de ahí a {hora(h2, m2)} hay {txt((h2 - h1 - 1) * 60 + m2)}. Total: {txt(tot)}.',
                 ['Cuenta primero los minutos que faltan para la hora siguiente.', 'Luego suma las horas y minutos restantes.'])
    if n == 3:
        l, a, h = r.randint(10, 30), r.randint(5, 20), r.randint(5, 15)
        return Q(f'Una caja tiene {l} cm de largo, {a} cm de ancho y {h} cm de alto.', '¿Cuál es su volumen?',
                 opciones(l * a * h, 2 * (l * a + l * h + a * h), l + a + h, l * a, fmt=lambda v: ent(v) + ' cm³'),
                 f'V = largo × ancho × alto = {l} × {a} × {h} = {ent(l * a * h)} cm³.',
                 ['El volumen dice cuántos cubitos de 1 cm³ caben.', 'Multiplica las tres medidas.'])
    rr, h = r.randint(1, 3), r.randint(4, 10)
    v = 3.14 * rr * rr * h
    return Q(f'Un tanque cilíndrico tiene {rr} dm de radio y {h} dm de altura. (Usa π ≈ 3,14 y recuerda que 1 dm³ = 1 litro).', '¿Cuántos litros le caben?',
             opciones(dec(v) + ' L', dec(2 * 3.14 * rr * h) + ' L', dec(3.14 * rr * h) + ' L', dec(3.14 * (2 * rr) ** 2 * h) + ' L', dec(3.14 * rr * rr) + ' L'),
             f'V = π × r² × h = 3,14 × {rr}² × {h} = {dec(v)} dm³ = {dec(v)} L.',
             ['El volumen del cilindro es el área de la base por la altura.', 'La base es un círculo: π × r².'])


def p_geo_escala(n, r, k):
    nom = r.choice(NOMBRES)
    if n == 0:
        v, c = r.randint(2, 4), r.choice([2, 3, 5, 10])
        return Q(f'Un tren de juguete tiene {v} vagones y cada vagón mide {c} cm.', '¿Cuánto mide el tren sin la locomotora?',
                 opciones(v * c, v + c, c, v * c + c, fmt=lambda x: f'{x} cm'), f'{" + ".join([str(c)] * v)} = {v * c} cm.',
                 ['Todos los vagones miden lo mismo.', f'Suma {c} tantas veces como vagones hay.'])
    if n == 1:
        s, q = r.choice([5, 10, 20, 50]), r.randint(3, 9)
        return Q(f'En un mapa del barrio, cada cuadrito equivale a {s} metros. Del colegio al parque hay {q} cuadritos en línea recta.', '¿A cuántos metros está el parque?',
                 opciones(q * s, q + s, q * s + s, s, fmt=lambda x: f'{x} m'), f'{q} × {s} = {q * s} m.',
                 ['Cada cuadrito representa la misma distancia.', 'Multiplica los cuadritos por los metros de cada uno.'])
    if n == 2:
        e = r.choice([2, 3, 5])
        d = r.choice([2.5, 3, 4, 4.5, 6, 7.5])
        return Q(f'En un mapa, 1 cm representa {e} km. Dos pueblos están a {dec(d)} cm en el mapa.', '¿Cuál es la distancia real?',
                 opciones(dec(d * e) + ' km', dec(d + e) + ' km', dec(d / e) + ' km', dec(d * e * 10) + ' km'),
                 f'{dec(d)} × {e} = {dec(d * e)} km.', ['Cada centímetro del mapa son ' + str(e) + ' km.', 'Multiplica la medida del mapa por la escala.'])
    if n == 3:
        E = r.choice([50000, 100000, 250000])
        d = r.choice([2, 3, 4, 6, 8])
        km = d * E / 100000
        return Q(f'Un mapa tiene escala 1:{ent(E)}. Dos municipios están a {d} cm en el mapa.', '¿Cuál es la distancia real?',
                 opciones(dec(km) + ' km', dec(km * 10) + ' km', dec(km / 10) + ' km', dec(d * E / 1000) + ' km'),
                 f'{d} cm × {ent(E)} = {ent(d * E)} cm reales = {dec(km)} km (1 km = 100.000 cm).',
                 ['La escala dice que 1 cm del mapa son ' + ent(E) + ' cm reales.', 'Para pasar de centímetros a kilómetros divide entre 100.000.'])
    p, s, S = r.choice([(1.6, 2, 10), (1.5, 2, 12), (1.8, 1.2, 6), (1.6, 0.8, 4), (1.5, 1, 5)])
    H = S * p / s
    return Q(f'A la misma hora, {nom}, que mide {dec(p)} m, proyecta una sombra de {dec(s)} m, y un poste proyecta una sombra de {dec(S)} m.', '¿Cuánto mide el poste?',
             opciones(dec(H) + ' m', dec(S * s / p) + ' m', dec(S - s + p) + ' m', dec(S) + ' m'),
             f'Los triángulos son semejantes: altura/sombra = {dec(p)}/{dec(s)}. Poste: {dec(S)} × {dec(p)} ÷ {dec(s)} = {dec(H)} m.',
             ['Los rayos del sol forman triángulos semejantes.', 'La razón altura/sombra es la misma para la persona y el poste.'])


def p_geo_angulo(n, r, k):
    if n == 0:
        t, c = r.randint(1, 3), r.randint(1, 3)
        tot = 3 * t + 4 * c
        return Q(f'Con palitos, Simón arma {t} triángulo{"s" if t > 1 else ""} y {c} cuadrado{"s" if c > 1 else ""}, todos separados.', '¿Cuántos palitos usa?',
                 opciones(tot, t + c, 4 * (t + c), tot + 1), f'Triángulos: {t} × 3 = {3 * t}. Cuadrados: {c} × 4 = {4 * c}. Total: {tot}.',
                 ['Cada lado es un palito.', 'Un triángulo tiene 3 lados y un cuadrado 4.'])
    if n == 1:
        l = r.randint(4, 12)
        lados, nombre = (3, 'triángulo equilátero') if k == 0 else (5, 'pentágono regular')
        return Q(f'Un {nombre} tiene lados de {l} cm.', '¿Cuál es su perímetro?',
                 opciones(lados * l, l * l, l + lados, (lados + 1) * l, fmt=lambda v: f'{v} cm'),
                 f'Tiene {lados} lados iguales: {lados} × {l} = {lados * l} cm.', [f'¿Cuántos lados tiene un {nombre.split()[0]}?', 'Todos sus lados miden lo mismo.'])
    if n == 2:
        a, b = r.randint(30, 80), r.randint(30, 80)
        return Q(f'En un triángulo, dos ángulos miden {a}° y {b}°.', '¿Cuánto mide el tercer ángulo?',
                 opciones(180 - a - b, 360 - a - b, a + b, abs(90 - abs(a - b)), fmt=lambda v: f'{v}°'),
                 f'180° − {a}° − {b}° = {180 - a - b}°.', ['Los ángulos de un triángulo suman 180°.', 'Resta los ángulos conocidos.'])
    if n == 3:
        a, b, c = r.randint(60, 110), r.randint(60, 110), r.randint(60, 110)
        d = 360 - a - b - c
        return Q(f'En un cuadrilátero, tres ángulos miden {a}°, {b}° y {c}°.', '¿Cuánto mide el cuarto ángulo?',
                 opciones(d, 180 - (a + b + c) % 180, abs(a + b + c - 180), 90, fmt=lambda v: f'{v}°'),
                 f'Los ángulos de un cuadrilátero suman 360°: 360° − {a}° − {b}° − {c}° = {d}°.',
                 ['¿Cuánto suman los ángulos de un cuadrilátero?', 'Un cuadrilátero se divide en dos triángulos.'])
    b, h, L = r.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17)])
    return Q(f'Una escalera de {L} m se apoya en una pared. Su pie queda a {b} m de la pared.', '¿A qué altura de la pared llega la escalera?',
             opciones(h, L - b, L + b, dec(math.sqrt(L * L + b * b), 1), fmt=lambda v: f'{v} m'),
             f'La escalera es la hipotenusa: h = √({L}² − {b}²) = √({L * L} − {b * b}) = √{h * h} = {h} m.',
             ['La pared, el piso y la escalera forman un triángulo rectángulo.', 'Usa el teorema de Pitágoras despejando un cateto.'])


# ================================================================== RESOLUCIÓN DE PROBLEMAS · ALEATORIO
def p_ale_promedio(n, r, k):
    nom = r.choice(NOMBRES)
    if n == 0:
        nombres = r.sample(NOMBRES, 3)
        v = [r.randint(2, 9) for _ in range(3)]
        return Q('La tabla muestra los puntos que hizo cada niño en un juego de bolos.', '¿Cuántos puntos hicieron entre los tres?',
                 opciones(sum(v), sum(v) + 1, sum(v) - 1, max(v) * 3 if max(v) * 3 != sum(v) else sum(v) + 2),
                 f'{" + ".join(map(str, v))} = {sum(v)}.', ['Suma los puntos de los tres niños.', 'Puedes sumar de dos en dos.'],
                 tabla('Puntos en bolos', ['Niño', 'Puntos'], [[a, b] for a, b in zip(nombres, v)]))
    if n == 1:
        while True:
            v = [r.randint(4, 20) for _ in range(3)]
            if sum(v) % 3 == 0 and len(set(v)) == 3:
                break
        return Q(f'Tres amigos recogieron {v[0]}, {v[1]} y {v[2]} mangos. Juntan todo y lo reparten en partes iguales.', '¿Cuántos mangos le tocan a cada uno?',
                 opciones(sum(v) // 3, sum(v), max(v), sum(v) // 3 + 1), f'Total: {sum(v)}. Repartido entre 3: {sum(v) // 3}. Ese es el promedio.',
                 ['Primero suma todos los mangos.', 'Luego divide entre 3.'])
    if n == 2:
        while True:
            v = [r.randint(2, 15) for _ in range(5)]
            if sum(v) % 5 == 0:
                break
        med = sorted(v)[2]
        return Q(f'En cinco partidos de baloncesto, el equipo de {nom} encestó estas canastas: {", ".join(map(str, v))}.', '¿Cuál es el promedio de canastas por partido?',
                 opciones(sum(v) // 5, med if med != sum(v) // 5 else sum(v) // 5 + 2, sum(v), max(v)),
                 f'Suma: {sum(v)}. Promedio: {sum(v)} ÷ 5 = {sum(v) // 5}.', ['Suma todos los datos.', 'Divide entre la cantidad de datos.'])
    if n == 3:
        while True:
            v = [r.randint(60, 95) for _ in range(3)]
            m = r.choice([75, 80, 85])
            x = 4 * m - sum(v)
            if 50 <= x <= 100:
                break
        return Q(f'En tres pruebas {nom} sacó {v[0]}, {v[1]} y {v[2]} puntos (de 100). Quiere que el promedio de las cuatro pruebas sea {m}.', '¿Cuántos puntos necesita en la cuarta?',
                 opciones(x, m, 4 * m, round(sum(v) / 3) if round(sum(v) / 3) not in (x, m) else x + 5),
                 f'Las cuatro deben sumar 4 × {m} = {4 * m}. Ya tiene {sum(v)}: le faltan {4 * m} − {sum(v)} = {x}.',
                 ['¿Cuánto deben sumar las cuatro notas para que el promedio sea ' + str(m) + '?', 'Resta lo que ya tiene.'])
    notas = [r.randint(30, 50) / 10 for _ in range(3)]
    pesos_ = r.choice([(40, 30, 30), (50, 30, 20), (20, 30, 50), (30, 30, 40)])
    w = sum(a * b for a, b in zip(notas, pesos_)) / 100
    simple = sum(notas) / 3
    return Q(f'En una materia, el seguimiento vale {pesos_[0]} %, el examen {pesos_[1]} % y el proyecto {pesos_[2]} %. {nom} sacó {dec(notas[0])}, {dec(notas[1])} y {dec(notas[2])}, respectivamente.',
             '¿Cuál es su nota definitiva?',
             opciones(dec(w), dec(simple) if abs(simple - w) > 0.005 else dec(w + 0.1), dec(w + 0.3), dec(max(notas))),
             f'{dec(notas[0])} × {dec(pesos_[0] / 100)} + {dec(notas[1])} × {dec(pesos_[1] / 100)} + {dec(notas[2])} × {dec(pesos_[2] / 100)} = {dec(w)}.',
             ['Cada nota pesa según su porcentaje.', 'Multiplica cada nota por su porcentaje (en decimal) y suma.'])


def p_ale_probabilidad(n, r, k):
    nom = r.choice(NOMBRES)
    if n <= 1:
        ro = r.randint(2, 6)
        az = ro + r.randint(2, 6)
        if n == 0:
            return Q(f'En una bolsa hay {ro} bolas rojas y {az} azules. {nom} quiere que haya más rojas que azules.', '¿Cuántas bolas rojas debe agregar como mínimo?',
                     opciones(az - ro + 1, az - ro, az, az + ro), f'Para igualar faltan {az} − {ro} = {az - ro}; para que haya más, una más: {az - ro + 1}.',
                     ['¿Cuántas rojas faltan para tener tantas como azules?', '«Más que» necesita al menos una de ventaja.'])
        return Q(f'En una bolsa hay {ro} bolas rojas y {az} azules. {nom} quiere que sacar roja o azul sea igual de probable.', '¿Cuántas bolas rojas debe agregar?',
                 opciones(az - ro, az - ro + 1, az + ro, az), f'Debe haber la misma cantidad de cada color: {az} − {ro} = {az - ro}.',
                 ['Igual de probable quiere decir la misma cantidad de bolas.', 'Calcula la diferencia entre azules y rojas.'])
    if n == 2:
        x = r.choice([1, 2, 4])
        f = Fraction(6 - x, 6)
        return Q(f'{nom} lanza un dado normal de seis caras.', f'¿Cuál es la probabilidad de obtener un número mayor que {x}?',
                 opciones(fr(f), fr(Fraction(x, 6)), f'{7 - x}/6', f'1/{6 - x}', '1/6'),
                 f'Los números mayores que {x} son {", ".join(str(i) for i in range(x + 1, 7))}: {6 - x} de 6 casos. P = {6 - x}/6' + (f' = {fr(f)}.' if fr(f) != f'{6 - x}/6' else '.'),
                 [f'Escribe los números del dado mayores que {x}.', 'Divide los casos favorables entre los 6 posibles.'])
    if n == 3:
        s = r.choice([5, 6, 8, 9, 10, 4])
        w = 6 - abs(7 - s)
        return Q(f'Se lanzan dos dados normales y se suman los puntos.', f'¿Cuál es la probabilidad de que la suma sea {s}?',
                 opciones(f'{w}/36', f'1/11', f'{w}/12', f'{w}/6'),
                 f'Hay 6 × 6 = 36 resultados igual de probables. Suman {s}: ' + ', '.join(f'({a},{s - a})' for a in range(1, 7) if 1 <= s - a <= 6) + f'. Son {w}: P = {w}/36.',
                 ['Haz una tabla de 6 × 6 con todas las sumas.', 'Las 11 sumas posibles (2 a 12) no son igual de probables.'])
    p1, p2 = r.choice([(30, 20), (40, 50), (60, 25), (20, 50), (10, 40), (80, 50)])
    return Q(f'La probabilidad de que llueva mañana es del {p1} % y la de que el bus llegue tarde es del {p2} %. Son sucesos independientes.',
             '¿Cuál es la probabilidad de que llueva y el bus llegue tarde?',
             opciones(p1 * p2 // 100, p1 + p2 if p1 + p2 <= 100 else (p1 + p2) // 2, abs(p1 - p2), (p1 + p2) // 2 + 5, fmt=lambda v: f'{v} %'),
             f'Para sucesos independientes se multiplican: {dec(p1 / 100)} × {dec(p2 / 100)} = {dec(p1 * p2 / 10000)} = {p1 * p2 // 100} %.',
             ['«Y» con sucesos independientes significa multiplicar.', 'Pasa los porcentajes a decimales antes de multiplicar.'])


def p_ale_combinaciones(n, r, k):
    nom = r.choice(NOMBRES)
    if n <= 2:
        if n == 0:
            a, b = r.choice([(2, 3), (3, 2), (2, 2), (3, 3)])
            ctx = f'Para las onces, {nom} puede escoger entre {a} jugos y {b} panes. Toma un jugo y un pan.'
            c = 1
        elif n == 1:
            a, b, c = r.randint(3, 5), r.randint(3, 6), 1
            ctx = f'Un restaurante escolar ofrece {a} sopas y {b} platos fuertes. Cada estudiante escoge una sopa y un plato fuerte.'
        else:
            a, b, c = r.randint(2, 5), r.randint(3, 5), r.randint(2, 4)
            ctx = f'Una heladería ofrece {a} sabores, {b} tipos de cono y {c} salsas. Cada helado lleva un sabor, un cono y una salsa.'
        tot = a * b * c
        return Q(ctx, '¿Cuántas combinaciones distintas se pueden armar?',
                 opciones(tot, a + b + c - (1 if c == 1 else 0), tot + 1 if n == 0 else a * b if c > 1 else tot * 2, max(a, b, c)),
                 f'Cada opción de un grupo se combina con todas las de los otros: {a} × {b}{f" × {c}" if c > 1 else ""} = {tot}.',
                 ['Haz un diagrama de árbol.', 'Por cada opción del primer grupo hay varias del segundo: se multiplica.'])
    m = r.randint(4, 8)
    if n == 3:
        return Q(f'Con las tarjetas numeradas del 1 al {m}, {nom} forma números de dos cifras distintas.', '¿Cuántos números puede formar?',
                 opciones(m * (m - 1), m * m, m * (m - 1) // 2, 2 * m), f'Primera cifra: {m} opciones; segunda: {m - 1} (no se repite). {m} × {m - 1} = {m * (m - 1)}.',
                 ['¿Cuántas opciones hay para la primera cifra?', 'Después de usarla, ¿cuántas quedan para la segunda?'])
    m = r.randint(6, 12)
    if k == 0:
        return Q(f'En un curso de {m} candidatos se eligen 2 representantes con el mismo cargo.', '¿De cuántas formas se pueden escoger?',
                 opciones(m * (m - 1) // 2, m * (m - 1), m * m, 2 * m), f'Si el orden no importa: {m} × {m - 1} ÷ 2 = {m * (m - 1) // 2}.',
                 ['Escoger a Ana y Luis es lo mismo que escoger a Luis y Ana.', 'Cuenta las parejas ordenadas y divide entre 2.'])
    return Q(f'Entre {m} candidatos se eligen un presidente y un secretario.', '¿De cuántas formas se pueden escoger?',
             opciones(m * (m - 1), m * (m - 1) // 2, m * m, 2 * m), f'Presidente: {m} opciones; secretario: {m - 1}. Como los cargos son distintos, el orden importa: {m * (m - 1)}.',
             ['¿Es lo mismo que Ana sea presidenta y Luis secretario que al revés?', 'Multiplica las opciones de cada cargo.'])


def p_ale_tabla(n, r, k):
    lo, hi = [(2, 9), (10, 40), (20, 90), (20, 90), (30, 120)][n]
    v = [r.randint(lo, hi) for _ in DIAS]
    if n == 3:
        v = reparto(r, 200, 5, 20)
    graf = tabla('Empanadas vendidas en la tienda escolar', ['Día', 'Empanadas'], [[d, x] for d, x in zip(DIAS, v)])
    ctx = 'La tabla muestra cuántas empanadas se vendieron en la tienda escolar durante una semana.'
    if n == 0:
        i = r.randint(0, 3)
        return Q(ctx, f'¿Cuántas empanadas se vendieron entre el {DIAS[i].lower()} y el {DIAS[i + 1].lower()}?',
                 opciones(v[i] + v[i + 1], abs(v[i] - v[i + 1]), v[i], v[i] + v[i + 1] + 1),
                 f'{v[i]} + {v[i + 1]} = {v[i] + v[i + 1]}.', ['Busca los dos días en la tabla.', 'Suma las dos cantidades.'], graf)
    if n == 1:
        return Q(ctx, '¿Cuántas empanadas más se vendieron el día de más ventas que el día de menos ventas?',
                 opciones(max(v) - min(v), max(v) + min(v), max(v), max(v) - min(v) + 1),
                 f'Mayor: {max(v)}. Menor: {min(v)}. Diferencia: {max(v) - min(v)}.', ['Encuentra el mayor y el menor valor.', 'Réstalos.'], graf)
    if n == 2:
        return Q(ctx, '¿Cuántas empanadas se vendieron en toda la semana?', opciones(sum(v), sum(v) - v[-1], sum(v) + 10, max(v) * 5),
                 f'{" + ".join(map(str, v))} = {sum(v)}.', ['Suma las ventas de los cinco días.', 'Revisa la suma agrupando de dos en dos.'], graf)
    if n == 3:
        i = r.randint(0, 4)
        return Q(ctx, f'¿Qué porcentaje de las ventas de la semana se hizo el {DIAS[i].lower()}?',
                 opciones(v[i] // 2 if v[i] % 2 == 0 else dec(v[i] / 2), v[i], dec(v[i] / 5), 100 - v[i] // 2, fmt=lambda x: f'{x} %'),
                 f'En total se vendieron 200. {v[i]}/200 = {dec(v[i] / 2)}/100 = {dec(v[i] / 2)} %.',
                 ['Suma todas las ventas: ese es el 100 %.', f'Divide {v[i]} entre el total y multiplica por 100.'], graf)
    p = r.choice([2500, 3000, 3500])
    return Q(ctx + f' Cada empanada se vende a {pesos(p)}.', '¿Cuánto dinero se recogió en la semana?',
             opciones(sum(v) * p, (sum(v) - v[-1]) * p, max(v) * 5 * p, sum(v) * p // 10, fmt=pesos),
             f'Total de empanadas: {sum(v)}. Dinero: {sum(v)} × {pesos(p)} = {pesos(sum(v) * p)}.',
             ['Primero suma las empanadas de la semana.', 'Multiplica por el precio de cada una.'], graf)


def p_ale_mediana(n, r, k):
    nom = r.choice(NOMBRES)
    if n == 0:
        v = r.sample(range(5, 30), 3)
        return Q(f'{nom} sembró tres matas de frijol. Después de un mes medían {v[0]} cm, {v[1]} cm y {v[2]} cm.', 'Si las ordenas de la más baja a la más alta, ¿cuánto mide la del medio?',
                 opciones(sorted(v)[1], max(v), min(v), sum(v), fmt=lambda x: f'{x} cm'),
                 f'Ordenadas: {", ".join(map(str, sorted(v)))}. La del medio mide {sorted(v)[1]} cm.',
                 ['Ordena las medidas de menor a mayor.', 'Busca la que queda en el centro.'])
    if n == 1:
        while True:
            v = [r.randint(0, 4) for _ in range(7)]
            c = sorted(set(v), key=lambda x: -v.count(x))
            if len(c) >= 3 and v.count(c[0]) > v.count(c[1]):
                break
        return Q(f'Los goles que hizo el equipo de {nom} en siete partidos fueron: {", ".join(map(str, v))}.', '¿Cuál fue la cantidad de goles más frecuente (la moda)?',
                 opciones(c[0], max(v) if max(v) != c[0] else c[1], c[1] if c[1] != max(v) else c[2], len(v)),
                 f'El {c[0]} aparece {v.count(c[0])} veces, más que cualquier otro valor.', ['Cuenta cuántas veces aparece cada número.', 'La moda es el que más se repite.'])
    if n in (2, 3):
        m = 7 if n == 2 else 6
        while True:
            v = r.sample(range(10, 60), m)
            s = sorted(v)
            med = s[m // 2] if m % 2 else (s[m // 2 - 1] + s[m // 2]) / 2
            if v[m // 2] != s[m // 2]:
                break
        return Q(f'Las edades de los asistentes a un taller son: {", ".join(map(str, v))}.', '¿Cuál es la mediana de las edades?',
                 opciones(dec(med, 1), str(v[m // 2]) if m % 2 else dec((v[m // 2 - 1] + v[m // 2]) / 2, 1), dec(sum(v) / m, 1),
                          str(s[m // 2 + 1]) if m % 2 else str(s[m // 2]), str(s[0]), str(s[-1])),
                 f'Ordenadas: {", ".join(map(str, s))}. ' + (f'La del centro es {s[m // 2]}.' if m % 2 else f'Las dos del centro son {s[2]} y {s[3]}: ({s[2]} + {s[3]}) ÷ 2 = {dec(med, 1)}.'),
                 ['Primero ordena los datos.', 'Con una cantidad par de datos, la mediana es el promedio de los dos del centro.' if m % 2 == 0 else 'La mediana es el dato del centro.'])
    v = r.sample(range(150, 190), 6)
    return Q(f'Las estaturas (en cm) de los jugadores de un equipo de voleibol son: {", ".join(map(str, v))}.', '¿Cuál es el rango de las estaturas?',
             opciones(max(v) - min(v), max(v), (max(v) + min(v)) // 2, sorted(v)[-2] - sorted(v)[1], fmt=lambda x: f'{x} cm'),
             f'Rango = mayor − menor = {max(v)} − {min(v)} = {max(v) - min(v)} cm.', ['El rango mide qué tan dispersos están los datos.', 'Resta el menor del mayor.'])


# ================================================================== ARMADO DEL BANCO
FAMILIAS = [
    (C, NUM, [c_num_valor, c_num_recta, c_num_patron, c_num_fraccion, c_num_expresion]),
    (C, GEO, [c_geo_figura, c_geo_medida, c_geo_ubicacion, c_geo_unidades, c_geo_expresion]),
    (C, ALE, [c_ale_barra, c_ale_extremo, c_ale_tabla, c_ale_posible, c_ale_doble]),
    (R, NUM, [r_num_error, r_num_regla, r_num_afirmacion, r_num_comparar, r_num_estimar]),
    (R, GEO, [r_geo_afirmacion, r_geo_perimetro, r_geo_casos, r_geo_escala, r_geo_angulos]),
    (R, ALE, [r_ale_grafica, r_ale_bolsa, r_ale_promedio, r_ale_conteo, r_ale_muestra]),
    (P, NUM, [p_num_dinero, p_num_reparto, p_num_proporcion, p_num_dospasos, p_num_ecuacion]),
    (P, GEO, [p_geo_cerca, p_geo_baldosas, p_geo_tiempo, p_geo_escala, p_geo_angulo]),
    (P, ALE, [p_ale_promedio, p_ale_probabilidad, p_ale_combinaciones, p_ale_tabla, p_ale_mediana]),
]


def generar():
    banco = {}
    for n, etapa in enumerate(ETAPAS):
        lista, vistas = [], set()
        for comp, tema, familias in FAMILIAS:
            for k in range(2):
                for f in familias:
                    # Si la plantilla repite una pregunta ya generada en la etapa, se prueba con otra semilla.
                    for intento in range(20):
                        semilla = f'{etapa}|{f.__name__}|{k}' + (f'|{intento}' if intento else '')
                        q = f(n, random.Random(semilla), k)
                        huella = (q['enun'], tuple(sorted(q['ops'])))
                        if huella not in vistas:
                            break
                    vistas.add(huella)
                    ops = q['ops']
                    pos = (len(lista) * 3 + 1) % 4
                    correcta = ops.pop(0)
                    ops.insert(pos, correcta)
                    lista.append({'comp': comp, 'tema': tema, 'ctx': q['ctx'], 'enun': q['enun'], 'ops': ops, 'ok': pos,
                                  'expl': q['expl'], 'pistas': q['pistas'], 'graf': q['graf']})
        banco[etapa] = {'matematicas': lista}
    return banco


PREGUNTAS = generar()
