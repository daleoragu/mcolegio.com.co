"""Texto para leer en voz alta (narración de las presentaciones con ElevenLabs).

Normas por pares, como se dicen en Colombia: «Ley 1278» → «doce setenta y ocho»; las de tres cifras quedan completas.
La misma regla está en static/materiales/presentaciones/voz_gratis.js para la voz gratis del navegador.
"""
import re

UNI = ('cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis '
       'diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis '
       'veintisiete veintiocho veintinueve').split()
DEC = {3: 'treinta', 4: 'cuarenta', 5: 'cincuenta', 6: 'sesenta', 7: 'setenta', 8: 'ochenta', 9: 'noventa'}
NORMA = re.compile(r'\b(Leyes|Ley|Decretos|Decreto|Resoluciones|Resolución|Acuerdo|Directiva|Circular|Estatuto)\s+'
                   r'(\d{4})\b((?:\s*(?:,|y|o)\s*\d{4}\b)*)')


def _dos(n):
    if n < 30:
        return UNI[n]
    d, u = divmod(n, 10)
    return DEC[d] + (' y ' + UNI[u] if u else '')


def por_pares(cifras):
    a, b = int(cifras[:2]), int(cifras[2:])
    return _dos(a) + ' ' + ('cien' if b == 0 else 'cero ' + UNI[b] if b < 10 else _dos(b))


_CAMBIOS = [
    (r'\barts\.\s?', 'artículos '), (r'\bart\.\s?', 'artículo '), (r'\bnum\.\s?', 'numeral '),
    (r'\bN\.?\s?°\s?', 'número '), (r'(\d)\s?%', r'\1 por ciento'), (r'°', ' grados'), (r'[«»“”"]', ''),
    (r'…', '.'), (r'\s*[()]\s*', ', '), (r'\s?[–—]\s?', ', '), (r'&', ' y '), (r'•', '. '),
]


def para_voz(texto):
    t = re.sub(r'\s+', ' ', str(texto or '').replace('\u00a0', ' ').replace('\u202f', ' ')).strip()
    t = re.sub(r'(\d)\.(?=\d{3}\b)', r'\1', t)
    t = NORMA.sub(lambda m: m.group(1) + ' ' + por_pares(m.group(2)) + re.sub(r'\d{4}', lambda x: por_pares(x.group(0)), m.group(3)), t)
    t = re.sub(r'\$\s?(\d[\d.,]*)', r'\1 pesos', t)
    for a, b in _CAMBIOS:
        t = re.sub(a, b, t, flags=re.I if a.startswith(r'\bart') or a.startswith(r'\bnum') else 0)
    t = re.sub(r',\s*([,.;:?!])', r'\1', t)
    t = re.sub(r'\s+([,.;:?!])', r'\1', t)
    return re.sub(r'\s{2,}', ' ', t).strip(' ,')
