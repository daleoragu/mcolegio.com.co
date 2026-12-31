"""Bancos de preguntas por grado y área para los juegos de la clase (práctica libre) y para el editor de juegos.

* aula/bancos/grados.json: preguntas propias de mcolegio, cortas y que se entienden solas, de 1.º a 11.º.
* Matemáticas (preescolar a 11.º) y el vocabulario de Inglés se generan al azar: no se repiten igual.
* «profe»: las preguntas del banco del docente para ese grado, si él lo permitió en «Personalizar la clase».

La clave de cada banco es «g7-naturales» (grado y área).
"""
import json
import random
import re
from functools import lru_cache
from math import gcd
from pathlib import Path

ARCHIVO = Path(__file__).resolve().parent / 'bancos' / 'grados.json'
AREAS = {'matematicas': 'Matemáticas', 'lenguaje': 'Lengua castellana', 'naturales': 'Ciencias naturales',
         'sociales': 'Ciencias sociales', 'ingles': 'Inglés'}
_CLAVE = re.compile(r'^g(-?\d{1,2})-([a-z]+)$')
PROFE = 'profe'


def nombre_grado(g):
    return {-2: 'Prejardín', -1: 'Jardín', 0: 'Transición'}.get(g, f'{g}.º')


def leer_clave(clave):
    """(grado, área) de «g7-naturales», o None si no es un banco por grado."""
    m = _CLAVE.match(clave or '')
    if not m:
        return None
    grado, area = int(m.group(1)), m.group(2)
    return (grado, area) if area in areas_de(grado) else None


def areas_de(grado):
    """Las áreas que tienen preguntas para ese grado."""
    if grado is None or not -2 <= grado <= 11:
        return []
    if grado <= 0:
        return ['matematicas', 'lenguaje', 'ingles']
    return list(AREAS)


def nombre(clave):
    grado, area = leer_clave(clave)
    return f'{AREAS[area]} {nombre_grado(grado)}'


def bancos_de(grado, area=''):
    """{clave: nombre} de un grado, con el área de la clase de primera."""
    areas = areas_de(grado)
    if area in areas:
        areas = [area] + [a for a in areas if a != area]
    return {f'g{grado}-{a}': f'{AREAS[a]} {nombre_grado(grado)}' for a in areas}


@lru_cache(maxsize=1)
def _archivo():
    por = {}
    for q in json.loads(ARCHIVO.read_text(encoding='utf-8')):
        por.setdefault((q['grado'], q['area']), []).append(q)
    return por


def fijas(grado, area):
    """Las preguntas escritas de ese grado y área: [{texto, opciones, tema}]."""
    salida = []
    for q in _archivo().get((grado, area), []):
        salida.append({'texto': q['texto'], 'tema': q['tema'],
                       'opciones': [{'texto': o, 'correcta': i == q['correcta']} for i, o in enumerate(q['opciones'])]})
    return salida


def _pregunta(texto, correcta, malas, tema=''):
    ops, vistos = [{'texto': str(correcta), 'correcta': True}], {str(correcta)}
    for m in malas:
        if str(m) not in vistos and len(ops) < 4:
            vistos.add(str(m))
            ops.append({'texto': str(m), 'correcta': False})
    random.shuffle(ops)
    return {'texto': texto, 'opciones': ops, 'tema': tema}


def preguntas(clave, n=10):
    """n preguntas al azar de «g7-naturales» (menos, si el banco es más corto)."""
    leida = leer_clave(clave)
    if not leida:
        return []
    grado, area = leida
    escritas = fijas(grado, area)
    random.shuffle(escritas)
    if area == 'matematicas':
        mitad = min(len(escritas), n // 2)
        lista = escritas[:mitad] + _generar(lambda: _operacion(grado), n - mitad)
    elif area == 'ingles':
        nuevas = _generar(lambda: _ingles(grado), n - min(len(escritas), n // 2))
        lista = nuevas + escritas[:n - len(nuevas)]
    elif area == 'lenguaje' and grado <= 0:
        lista = _generar(_vocal, n)
    else:
        lista = escritas[:n]
    for p in lista:
        random.shuffle(p['opciones'])
    random.shuffle(lista)
    return lista


def _generar(crear, n):
    """Hasta n preguntas distintas."""
    lista, vistas = [], set()
    for _ in range(n * 12):
        if len(lista) >= n:
            break
        p = crear()
        if p['texto'] not in vistas and len(p['opciones']) >= 2:
            vistas.add(p['texto'])
            lista.append(p)
    return lista


def del_docente(aula, n=300):
    """El banco del docente dueño de la clase para el grado de la clase (solo si él lo permitió)."""
    if not aula.usar_mi_banco:
        return []
    from django.db.models import Q

    from .models import PreguntaBanco
    dueno = aula.docente_usuario
    if dueno is None:
        return []
    qs = PreguntaBanco.objects.filter(propietario=dueno)
    grado = aula.grado_clase
    if grado is not None:
        qs = qs.filter(Q(grado=grado) | Q(grado__isnull=True))
    lista = []
    for p in qs.order_by('?')[:n]:
        ops = [{'texto': str(o.get('texto', '')), 'correcta': bool(o.get('correcta'))} for o in p.opciones or []]
        if 2 <= len(ops) <= 4 and sum(o['correcta'] for o in ops) == 1:
            random.shuffle(ops)
            lista.append({'texto': p.texto, 'opciones': ops, 'tema': p.tema})
    return lista


# ---------------------------------------------------------------------------
# Matemáticas: una operación al azar del nivel del grado
# ---------------------------------------------------------------------------
_r = random.randint


def _s(v):
    """Un número como se escribe en Colombia: −3 · 2,5."""
    if isinstance(v, float):
        v = round(v, 2)
        v = int(v) if v == int(v) else v
    return str(v).replace('.', ',').replace('-', '−')


def _numero(texto, r, tema, saltos=(1, 2, 3, 10), minimo=0, sufijo=''):
    """Pregunta con respuesta numérica: tres resultados cercanos como distractores."""
    malas = set()
    for _ in range(60):
        if len(malas) == 3:
            break
        d = round(r + random.choice([-1, 1]) * random.choice(saltos), 2)
        if d != r and (minimo is None or d >= minimo):
            malas.add(d)
    return _pregunta(texto, _s(r) + sufijo, [_s(m) + sufijo for m in malas], tema)


def _fr(a, b):
    k = gcd(a, b) or 1
    a, b = a // k, b // k
    return str(a) if b == 1 else f'{a}/{b}'


_COSAS = [('🍎', 'Cuántas manzanas'), ('⭐', 'Cuántas estrellas'), ('🐤', 'Cuántos pollitos'), ('🎈', 'Cuántos globos'),
          ('🌻', 'Cuántas flores'), ('🐟', 'Cuántos peces')]


def _preescolar(grado):
    tope = {-2: 4, -1: 6}.get(grado, 10)
    k = random.choice(['contar', 'contar', 'sigue'] + (['suma'] if grado == 0 else []))
    icono, cosa = random.choice(_COSAS)
    if k == 'contar':
        n = _r(1, tope)
        return _numero(f'{icono * n}\n¿{cosa} hay?', n, 'Contar', (1, 2, 3), 1)
    if k == 'suma':
        a, b = _r(1, 5), _r(1, 4)
        return _numero(f'{icono * a} + {icono * b}\n¿{cosa} hay en total?', a + b, 'Sumar', (1, 2, 3), 1)
    n = _r(1, tope - 1)
    return _numero(f'¿Qué número sigue después del {n}?', n + 1, 'Contar', (1, 2, 3), 0)


def _g1():
    k = _r(1, 4)
    if k == 1:
        a, b = _r(2, 12), _r(1, 8)
        return _numero(f'¿Cuánto es {a} + {b}?', a + b, 'Suma')
    if k == 2:
        a = _r(6, 20)
        b = _r(1, a - 1)
        return _numero(f'¿Cuánto es {a} − {b}?', a - b, 'Resta')
    if k == 3:
        d, u = _r(1, 9), _r(1, 9)
        return _pregunta(f'{d} decena{"s" if d > 1 else ""} y {u} unidad{"es" if u > 1 else ""} es…', d * 10 + u,
                         [u * 10 + d, d + u, d * 10 + u + 10, d * 10 + u + 1], 'Decenas')
    n = _r(10, 98)
    return _numero(f'¿Qué número está justo antes del {n}?', n - 1, 'Orden')


def _g2():
    k = _r(1, 4)
    if k == 1:
        a, b = _r(15, 60), _r(10, 39)
        return _numero(f'¿Cuánto es {a} + {b}?', a + b, 'Suma')
    if k == 2:
        a, b = _r(40, 99), _r(10, 38)
        return _numero(f'¿Cuánto es {a} − {b}?', a - b, 'Resta')
    if k == 3:
        a, b = random.choice([2, 3, 5, 10]), _r(2, 10)
        return _numero(f'¿Cuánto es {a} × {b}?', a * b, 'Multiplicación', (a, 1, 2 * a))
    a = _r(6, 50)
    return _numero(f'¿Cuál es el doble de {a}?', a * 2, 'Doble', (1, 2, 10))


def _g3():
    k = _r(1, 4)
    if k == 1:
        a, b = _r(3, 10), _r(3, 10)
        return _numero(f'¿Cuánto es {a} × {b}?', a * b, 'Tablas', (a, b, 1))
    if k == 2:
        b, r = _r(2, 9), _r(2, 10)
        return _numero(f'¿Cuánto es {b * r} ÷ {b}?', r, 'División', (1, 2, 3), 1)
    if k == 3:
        a, b = _r(120, 600), _r(110, 380)
        return _numero(f'¿Cuánto es {a} + {b}?', a + b, 'Suma', (1, 10, 100))
    a, b = _r(2, 9), _r(2, 6)
    return _numero(f'Hay {b} bolsas con {a} dulces cada una. ¿Cuántos dulces hay?', a * b, 'Problemas', (a, b, 1))


def _g4():
    k = _r(1, 4)
    if k == 1:
        a, b = _r(12, 48), _r(3, 9)
        return _numero(f'¿Cuánto es {a} × {b}?', a * b, 'Multiplicación', (b, 10, 1))
    if k == 2:
        b, r = _r(3, 9), _r(11, 30)
        return _numero(f'¿Cuánto es {b * r} ÷ {b}?', r, 'División', (1, 2, 10), 1)
    if k == 3:
        b, q = random.choice([2, 3, 4, 5]), _r(3, 12)
        return _numero(f'¿Cuánto es 1/{b} de {b * q}?', q, 'Fracciones', (1, 2, 3), 1)
    a, b = _r(5, 15), _r(2, 4)
    return _pregunta(f'Un rectángulo mide {a} cm de largo y {b} cm de ancho. ¿Cuál es su perímetro?', f'{2 * (a + b)} cm',
                     [f'{a + b} cm', f'{a * b} cm', f'{2 * a + b} cm', f'{2 * (a + b) + 2} cm'], 'Perímetro')


def _g5():
    k = _r(1, 5)
    if k == 1:
        a, b = _r(11, 89) / 10, _r(11, 59) / 10
        return _numero(f'¿Cuánto es {_s(a)} + {_s(b)}?', round(a + b, 1), 'Decimales', (0.1, 1, 0.5))
    if k == 2:
        d = random.choice([5, 7, 8, 9])
        a = _r(1, d - 3)
        b = _r(1, d - a - 1)
        return _pregunta(f'¿Cuánto es {a}/{d} + {b}/{d}?', f'{a + b}/{d}', [f'{a + b}/{2 * d}', f'{a * b}/{d}', f'{a + b + 1}/{d}', f'{a + b}/{d * d}'], 'Fracciones')
    if k == 3:
        p, q = random.choice([(10, 10), (25, 4), (50, 2), (20, 5)])
        n = q * _r(2, 20)
        return _numero(f'¿Cuánto es el {p} % de {n}?', n // q, 'Porcentajes', (1, 2, 5), 1)
    if k == 4:
        a, b = _r(4, 15), _r(3, 9)
        return _pregunta(f'¿Cuál es el área de un rectángulo de {a} m por {b} m?', f'{a * b} m²',
                         [f'{2 * (a + b)} m²', f'{a + b} m²', f'{a * b + a} m²'], 'Área')
    a, b, c = _r(2, 6), _r(2, 5), _r(2, 5)
    return _pregunta(f'Una caja mide {a} cm × {b} cm × {c} cm. ¿Cuál es su volumen?', f'{a * b * c} cm³',
                     [f'{a + b + c} cm³', f'{a * b + c} cm³', f'{a * b * c + a} cm³', f'{2 * a * b * c} cm³'], 'Volumen')


def _g6():
    k = _r(1, 4)
    if k == 1:
        b, e = random.choice([(2, 3), (2, 4), (2, 5), (3, 2), (3, 3), (4, 2), (4, 3), (5, 2), (5, 3), (6, 2), (7, 2), (9, 2), (10, 3), (3, 4)])
        return _pregunta(f'¿Cuánto es {b}{"⁰¹²³⁴⁵"[e]}?', b ** e, [b * e, b + e, b ** e + b, b ** (e - 1)], 'Potencias')
    if k in (2, 3):
        a, b = _r(2, 6) * _r(2, 5), _r(2, 6) * _r(2, 5)
        g = gcd(a, b)
        if a == b:
            b += 2
            g = gcd(a, b)
        if k == 2:
            return _pregunta(f'¿Cuál es el mínimo común múltiplo de {a} y {b}?', a * b // g, [g, a * b * 2 // g, a + b, a * b * 3 // g], 'MCM')
        return _pregunta(f'¿Cuál es el máximo común divisor de {a} y {b}?', g, [a * b // g, g + 1, g * 2, abs(a - b) + g], 'MCD')
    a, b, c = _r(2, 15), _r(2, 9), _r(2, 9)
    return _pregunta(f'¿Cuánto es {a} + {b} × {c}?', a + b * c, [(a + b) * c, a + b + c, a * b + c, a + b * c + b], 'Orden de las operaciones')


def _g7():
    k = _r(1, 5)
    if k == 1:
        a, b = _r(-15, 15), _r(-15, -1)
        r = a + b
        return _pregunta(f'¿Cuánto es {_s(a)} + ({_s(b)})?', _s(r), [_s(a - b), _s(-r), _s(r + 2), _s(r - 1)], 'Números enteros')
    if k == 2:
        a, b = random.choice([-1, 1]) * _r(2, 9), -_r(2, 9)
        return _pregunta(f'¿Cuánto es ({_s(a)}) × ({_s(b)})?', _s(a * b), [_s(-a * b), _s(a + b), _s(a * b + b)], 'Números enteros')
    if k == 3:
        p, n = random.choice([5, 10, 15, 20, 30, 40]), _r(2, 20) * 20
        return _numero(f'¿Cuánto es el {p} % de {n}?', p * n // 100, 'Porcentajes', (2, 5, 10), 1)
    if k == 4:
        u, a, b = _r(2, 9), _r(2, 6), _r(7, 12)
        return _pregunta(f'Si {a} cuadernos cuestan ${u * a} mil, ¿cuánto cuestan {b}?', f'${u * b} mil',
                         [f'${u * a + b} mil', f'${u * b + u} mil', f'${u * (b - 1)} mil', f'${a * b} mil'], 'Proporcionalidad')
    x, a = _r(-9, 12), _r(2, 15)
    return _pregunta(f'Si x + {a} = {_s(x + a)}, ¿cuánto vale x?', _s(x), [_s(x + 2 * a), _s(-x), _s(x + 1), _s(x - 2)], 'Ecuaciones')


def _g8():
    k = _r(1, 4)
    if k == 1:
        a, x, b = _r(2, 9), _r(-6, 10), _r(1, 15)
        return _pregunta(f'Resuelva: {a}x + {b} = {_s(a * x + b)}', f'x = {_s(x)}',
                         [f'x = {_s(-x)}', f'x = {_s(x + 1)}', f'x = {_s(x - 2)}', f'x = {_s(x + 3)}'], 'Ecuaciones')
    if k == 2:
        a = _r(2, 9)
        s = random.choice(['+', '−'])
        o = '−' if s == '+' else '+'
        return _pregunta(f'¿A qué es igual (x {s} {a})²?', f'x² {s} {2 * a}x + {a * a}',
                         [f'x² + {a * a}', f'x² {s} {a}x + {a * a}', f'x² {o} {2 * a}x + {a * a}', f'x² − {a * a}'], 'Productos notables')
    if k == 3:
        a, b, x = _r(2, 6), _r(1, 9), _r(2, 5)
        return _pregunta(f'¿Cuánto vale {a}x² − {b} si x = {x}?', _s(a * x * x - b),
                         [_s((a * x) ** 2 - b), _s(a * x * 2 - b if x != 2 else a * x * x + b), _s(a * x * x + b), _s(a * x - b)], 'Valor numérico')
    a, b, c = random.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (12, 16, 20)])
    return _pregunta(f'En un triángulo rectángulo los catetos miden {a} cm y {b} cm. ¿Cuánto mide la hipotenusa?', f'{c} cm',
                     [f'{a + b} cm', f'{c + 1} cm', f'{c - 1 if c - 1 > b else c + 3} cm', f'{a * b} cm'], 'Pitágoras')


def _lineal(m, b):
    return f'{"" if m == 1 else "−" if m == -1 else _s(m)}x {"+" if b >= 0 else "−"} {abs(b)}'


def _g9():
    k = _r(1, 4)
    if k == 1:
        m, b = random.choice([-5, -4, -3, -2, 2, 3, 4, 5]), random.choice([-7, -4, -1, 1, 3, 6, 8])
        return _pregunta(f'¿Cuál es la pendiente de la recta y = {_lineal(m, b)}?', _s(m), [_s(b), _s(-m), _s(m + b), _s(m + 1)], 'Función lineal')
    if k == 2:
        p, q = sorted(random.sample(range(1, 9), 2))
        return _pregunta(f'¿Cuáles son las soluciones de x² − {p + q}x + {p * q} = 0?', f'{p} y {q}',
                         [f'−{p} y −{q}', f'{p} y −{q}', f'{p + q} y {p * q}', f'1 y {p * q + 1}'], 'Ecuación cuadrática')
    if k == 3:
        b, e = random.choice([(2, 2), (2, 3), (3, 2), (5, 2), (10, 2), (4, 2), (2, 4)])
        return _pregunta(f'¿Cuánto es {b}⁻{"⁰¹²³⁴"[e]}?', f'1/{b ** e}', [f'−{b ** e}', f'−{b * e}', f'1/{b * e + 1}', f'{b ** e}'], 'Potencias')
    x, y = _r(1, 9), _r(1, 9)
    x, y = max(x, y) + 1, min(x, y)
    return _pregunta(f'Si x + y = {x + y} y x − y = {x - y}, ¿cuánto valen x y y?', f'x = {x}, y = {y}',
                     [f'x = {y}, y = {x}', f'x = {x + 1}, y = {y - 1}', f'x = {x - 1}, y = {y + 1}' if x - 1 != y else f'x = {x + 2}, y = {y}', f'x = {x + y}, y = {x - y}'], 'Sistemas')


def _g10():
    k = _r(1, 4)
    if k == 1:
        a, b, c = random.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)])
        f, v = random.choice([('sen', f'{a}/{c}'), ('cos', f'{b}/{c}'), ('tan', f'{a}/{b}')])
        return _pregunta(f'En un triángulo rectángulo, el cateto opuesto a θ mide {a}, el adyacente {b} y la hipotenusa {c}. ¿Cuánto vale {f} θ?',
                         v, [x for x in (f'{a}/{c}', f'{b}/{c}', f'{a}/{b}', f'{c}/{a}') if x != v], 'Razones trigonométricas')
    if k == 2:
        t, v = random.choice([('sen 30°', '1/2'), ('cos 60°', '1/2'), ('sen 90°', '1'), ('cos 0°', '1'), ('tan 45°', '1'), ('cos 90°', '0'),
                              ('sen 0°', '0'), ('sen 45°', '√2/2'), ('cos 30°', '√3/2'), ('sen 60°', '√3/2'), ('cos 45°', '√2/2'), ('cos 180°', '−1')])
        return _pregunta(f'¿Cuánto vale {t}?', v, random.sample([x for x in ('0', '1', '1/2', '√2/2', '√3/2', '−1') if x != v], 3), 'Ángulos notables')
    if k == 3:
        g, v = random.choice([(180, 'π'), (90, 'π/2'), (60, 'π/3'), (45, 'π/4'), (30, 'π/6'), (360, '2π'), (270, '3π/2'), (120, '2π/3')])
        return _pregunta(f'¿A cuántos radianes equivalen {g}°?', v, random.sample([x for x in ('π', 'π/2', 'π/3', 'π/4', 'π/6', '2π', '3π/2', '2π/3') if x != v], 3), 'Radianes')
    b, e = random.choice([(2, 3), (2, 5), (3, 2), (3, 4), (10, 2), (10, 3), (5, 2), (4, 3), (2, 6)])
    return _pregunta(f'¿Cuánto vale log{"₀₁₂₃₄₅" [b] if b < 6 else "₁₀"}({b ** e})?', e, [b, e + 1, e - 1, b ** e // b], 'Logaritmos')


def _g11():
    k = _r(1, 4)
    sup = '⁰¹²³⁴⁵⁶'
    if k == 1:
        a, n = _r(2, 9), _r(3, 6)
        return _pregunta(f'¿Cuál es la derivada de f(x) = {a}x{sup[n]}?', f'{a * n}x{sup[n - 1]}',
                         [f'{a}x{sup[n - 1]}', f'{a * n}x{sup[n]}', f'{a + n}x{sup[n - 1]}', f'{n}x{sup[n - 1]}'], 'Derivadas')
    if k == 2:
        a, b, x = _r(2, 6), _r(1, 9), _r(1, 5)
        return _pregunta(f'¿Cuál es el límite de {a}x + {b} cuando x tiende a {x}?', a * x + b, [a + b + x, a * x, a * x - b, a * x + b + a], 'Límites')
    if k == 3:
        c = _r(2, 9)
        return _pregunta(f'¿Cuál es el límite de (x² − {c * c})/(x − {c}) cuando x tiende a {c}?', 2 * c, [0, 'No existe', c, c * c], 'Límites')
    a, d, n = _r(1, 9), _r(2, 7), _r(6, 15)
    return _pregunta(f'En la sucesión {a}, {a + d}, {a + 2 * d}, {a + 3 * d}…, ¿cuál es el término {n}?', a + (n - 1) * d,
                     [a + n * d, n * d, a + (n - 2) * d, a * n], 'Sucesiones')


_POR_GRADO = {1: _g1, 2: _g2, 3: _g3, 4: _g4, 5: _g5, 6: _g6, 7: _g7, 8: _g8, 9: _g9, 10: _g10, 11: _g11}


def _operacion(grado):
    return _preescolar(grado) if grado <= 0 else _POR_GRADO[grado]()


# ---------------------------------------------------------------------------
# Preescolar: con qué vocal empieza
# ---------------------------------------------------------------------------
_VOCALES = [('🐝', 'abeja'), ('🌳', 'árbol'), ('✈️', 'avión'), ('🐘', 'elefante'), ('⭐', 'estrella'), ('🪜', 'escalera'), ('🧲', 'imán'),
            ('⛪', 'iglesia'), ('🦎', 'iguana'), ('🏝️', 'isla'), ('🐻', 'oso'), ('👁️', 'ojo'), ('🐑', 'oveja'), ('👂', 'oreja'), ('🍇', 'uva'),
            ('🦄', 'unicornio'), ('💍', 'anillo'), ('🕷️', 'araña'), ('🪞', 'espejo'), ('🌊', 'ola')]


def _vocal():
    icono, palabra = random.choice(_VOCALES)
    v = palabra[0].translate(str.maketrans('áéíóú', 'aeiou'))
    return _pregunta(f'{icono}\n¿Con qué vocal empieza «{palabra}»?', v, random.sample([x for x in 'aeiou' if x != v], 3), 'Vocales')


# ---------------------------------------------------------------------------
# Inglés: vocabulario por nivel (español, inglés) y frases para completar
# ---------------------------------------------------------------------------
_VOCAB = {
    'a': {'Colores': 'rojo red,azul blue,verde green,amarillo yellow,negro black,blanco white,rosado pink,morado purple,naranja orange,café brown',
          'Números': 'uno one,dos two,tres three,cuatro four,cinco five,seis six,siete seven,ocho eight,nueve nine,diez ten',
          'Animales': 'perro dog,gato cat,pájaro bird,pez fish,vaca cow,caballo horse,pato duck,conejo rabbit,oso bear,rana frog',
          'Familia': 'mamá mother,papá father,hermano brother,hermana sister,abuela grandmother,abuelo grandfather,bebé baby'},
    'b': {'Colegio': 'libro book,lápiz pencil,esfero pen,regla ruler,morral backpack,silla chair,profesora teacher,tablero board,cuaderno notebook,borrador eraser',
          'Comida': 'manzana apple,pan bread,leche milk,agua water,huevo egg,arroz rice,queso cheese,pollo chicken,sopa soup,jugo juice',
          'Cuerpo': 'cabeza head,mano hand,pie foot,ojo eye,nariz nose,boca mouth,oreja ear,pierna leg,brazo arm,diente tooth',
          'Días': 'lunes Monday,martes Tuesday,miércoles Wednesday,jueves Thursday,viernes Friday,sábado Saturday,domingo Sunday',
          'Casa': 'cocina kitchen,cama bed,puerta door,ventana window,mesa table,baño bathroom,jardín garden,casa house'},
    'c': {'Profesiones': 'médico doctor,enfermera nurse,granjero farmer,bombero firefighter,cocinero cook,conductor driver,abogado lawyer,cantante singer',
          'Lugares': 'hospital hospital,biblioteca library,parque park,mercado market,iglesia church,aeropuerto airport,playa beach,calle street,puente bridge',
          'Verbos': 'comer eat,dormir sleep,correr run,leer read,escribir write,nadar swim,cantar sing,caminar walk,jugar play,beber drink,hablar speak,escuchar listen',
          'Ropa': 'camisa shirt,zapatos shoes,sombrero hat,falda skirt,chaqueta jacket,medias socks,vestido dress,pantalón pants',
          'Clima': 'soleado sunny,lluvioso rainy,nublado cloudy,con viento windy,frío cold,caliente hot'},
    'd': {'Adjetivos': 'feliz happy,cansado tired,peligroso dangerous,barato cheap,caro expensive,fuerte strong,débil weak,rápido fast,lento slow,amable kind,aburrido bored,emocionado excited',
          'Naturaleza': 'bosque forest,río river,montaña mountain,desierto desert,lluvia rain,tormenta storm,isla island,selva jungle,tierra earth,basura garbage',
          'Verbos': 'comprar buy,vender sell,enseñar teach,aprender learn,olvidar forget,recordar remember,romper break,construir build,ganar win,perder lose',
          'Salud': 'fiebre fever,tos cough,dolor de cabeza headache,medicina medicine,saludable healthy,enfermo sick'},
    'e': {'Sociedad': 'gobierno government,derechos rights,ley law,paz peace,pobreza poverty,salud health,trabajo job,ambiente environment,ciudadano citizen,desarrollo development',
          'Verbos': 'lograr achieve,mejorar improve,evitar avoid,crecer grow,ahorrar save,proteger protect,desarrollar develop,apoyar support,elegir choose,reducir reduce',
          'Conectores': 'sin embargo however,por lo tanto therefore,aunque although,además besides,porque because,mientras while'},
}
_FRASES = {
    'b': ['She ___ my sister.|is|are,am', 'I ___ a student.|am|is,are', 'They ___ happy.|are|is,am', 'I have ___ apple.|an|a,two', 'He ___ a red car.|has|have,are',
          'This is ___ book. (de mí)|my|me,I'],
    'c': ['She ___ to school every day.|goes|go,going', 'They ___ soccer on Sundays.|play|plays,playing', '___ you like music?|Do|Does,Are', 'He ___ not like fish.|does|do,is',
          'There ___ two dogs in the park.|are|is,am', 'I am ___ a book now.|reading|read,reads', 'My birthday is ___ May.|in|on,at', 'The class is ___ Monday.|on|in,at',
          '___ is your name?|What|Who,Where', '___ do you live?|Where|What,Who'],
    'd': ['Yesterday I ___ to the beach.|went|go,goes', 'She ___ a letter last night.|wrote|write,writes', 'My house is ___ than yours.|bigger|big,the biggest',
          'He is the ___ student in the class.|tallest|taller,tall', 'We ___ watching TV when you called.|were|was,are', '___ you see the movie yesterday?|Did|Do,Does',
          'They will ___ tomorrow.|travel|travels,traveled', 'I didn’t ___ breakfast.|eat|ate,eats', 'You ___ wear a helmet. It is the law.|must|can’t,may', 'There isn’t ___ milk.|any|some,many'],
    'e': ['I have ___ here since 2020.|lived|live,living', 'If it rains, we ___ stay home.|will|would,did', 'If I were rich, I ___ travel the world.|would|will,can',
          'The book was ___ by a famous author.|written|wrote,writing', 'She has ___ finished her homework.|already|yet,ago', 'He said that he ___ tired.|was|is,be',
          'I look forward to ___ you.|seeing|see,saw', 'The house ___ built in 1990.|was|were,is', 'She is interested ___ science.|in|on,at', 'You should ___ more water.|drink|drinks,to drink',
          'Neither Ana ___ Luis came.|nor|or,and', 'I’ve known him ___ ten years.|for|since,ago'],
}


def _nivel_ingles(grado):
    return 'a' if grado <= 2 else 'b' if grado <= 5 else 'c' if grado <= 7 else 'd' if grado <= 9 else 'e'


def _ingles(grado):
    nivel = _nivel_ingles(grado)
    if nivel in _FRASES and random.random() < .4:
        frase, bien, mal = random.choice(_FRASES[nivel]).split('|')
        return _pregunta(f'Complete: {frase}', bien, mal.split(','), 'Gramática')
    tema = random.choice(list(_VOCAB[nivel]))
    pares = [p.rsplit(' ', 1) for p in _VOCAB[nivel][tema].split(',')]
    es, en = random.choice([p for p in pares if p[0] != p[1]])
    otros = random.sample([p for p in pares if p[1] != en], 3)
    if random.random() < .65 or grado <= 0:
        return _pregunta(f'¿Cómo se dice «{es}» en inglés?', en, [p[1] for p in otros], tema)
    return _pregunta(f'¿Qué significa «{en}»?', es, [p[0] for p in otros], tema)
