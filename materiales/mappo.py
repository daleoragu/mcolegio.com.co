"""Mappo: mapas conceptuales y organizadores gráficos (cuadro sinóptico, red de ideas, matriz DOFA, flujo…).

El mismo mapa (JSON) se edita en el programa Mappo y se inserta como elemento «organizador» en las presentaciones
(diapositivas, TrazoVivo y Presentación Órbita). El dibujo lo hace el navegador (static/materiales/mappo/nucleo.js);
aquí solo se limpia lo que llega y se arma el texto de las proposiciones.

    {"v": 1, "tipo": <plantilla>, "fuente": "" | <letra>, "fondo": "#ffffff",
     "pref": {"forma", "estilo", "flecha"},
     "nodos": [{"id", "x", "y", "w", "h", "texto", "titulo", "forma", "relleno", "borde", "color", "grosor", "tam",
                "negrita", "alinear", "va", "discontinuo", "opacidad", "auto"}],
     "enlaces": [{"id", "de", "a", "texto", "estilo", "flecha", "discontinuo", "color", "grosor", "tam"}]}
"""
import re

TIPOS = ('conceptual', 'sinoptico', 'red', 'dofa', 'flujo', 'espina', 'tiempo', 'comparativo', 'venn', 'arbol', 'ciclo',
         'secuencia', 'sqa', 'libre')
NOMBRES_TIPO = {
    'conceptual': 'Mapa conceptual', 'sinoptico': 'Cuadro sinóptico', 'red': 'Red de ideas (mapa mental)',
    'dofa': 'Matriz DOFA', 'flujo': 'Diagrama de flujo', 'espina': 'Espina de pescado', 'tiempo': 'Línea de tiempo',
    'comparativo': 'Cuadro comparativo', 'venn': 'Diagrama de Venn', 'arbol': 'Organigrama / árbol', 'ciclo': 'Ciclo',
    'secuencia': 'Secuencia de pasos', 'sqa': 'Cuadro SQA', 'libre': 'Mapa libre',
}
FORMAS = ('redondeado', 'rect', 'elipse', 'rombo', 'hexagono', 'paralelogramo', 'nube', 'nota', 'subrayado', 'ninguna',
          'punto')
ESTILOS = ('recta', 'curva', 'arco', 'codo', 'llave')
FLECHAS = ('fin', 'inicio', 'ambas', 'ninguna')
ALINEAR = ('center', 'left', 'right')
VA = ('centro', 'arriba')
MAX_NODOS = 200
MAX_ENLACES = 400
MAX_TEXTO_NODO = 400
MAX_TITULO = 100
MAX_TEXTO_ENLACE = 120

_COLOR = re.compile(r'^#[0-9a-fA-F]{6}$')
_ID = re.compile(r'^[A-Za-z0-9_-]{1,24}$')


def _color(v, defecto=''):
    v = v.strip() if isinstance(v, str) else ''
    return v.lower() if _COLOR.match(v) else defecto


def _num(v, minimo, maximo, defecto):
    try:
        n = float(v)
    except (TypeError, ValueError):
        return defecto
    if n != n:
        return defecto
    return round(max(minimo, min(maximo, n)), 2)


def _texto(v, largo):
    return str(v)[:largo] if isinstance(v, (str, int, float)) and not isinstance(v, bool) else ''


def _opcion(v, opciones, defecto):
    return v if v in opciones else defecto


def limpiar(datos, fuentes=()):
    """El mapa con solo claves y valores conocidos (el texto se dibuja en canvas o como texto de SVG, nunca como
    HTML). Los enlaces que apuntan a nodos que no existen se quitan."""
    datos = datos if isinstance(datos, dict) else {}
    pref = datos.get('pref') if isinstance(datos.get('pref'), dict) else {}
    nodos, vistos = [], set()
    for k, n in enumerate((datos.get('nodos') or [])[:MAX_NODOS] if isinstance(datos.get('nodos'), list) else []):
        if not isinstance(n, dict):
            continue
        nid = n.get('id') if isinstance(n.get('id'), str) and _ID.match(n.get('id')) else f'n{k}'
        while nid in vistos:
            nid = (nid + 'x')[-24:]
        vistos.add(nid)
        nodos.append({
            'id': nid,
            'x': _num(n.get('x'), -20000, 20000, 0), 'y': _num(n.get('y'), -20000, 20000, 0),
            'w': _num(n.get('w'), 6, 4000, 200), 'h': _num(n.get('h'), 6, 4000, 64),
            'texto': _texto(n.get('texto'), MAX_TEXTO_NODO), 'titulo': _texto(n.get('titulo'), MAX_TITULO),
            'forma': _opcion(n.get('forma'), FORMAS, 'redondeado'),
            'relleno': _color(n.get('relleno')), 'borde': _color(n.get('borde'), '#2563eb'), 'color': _color(n.get('color')),
            'grosor': _num(n.get('grosor'), 0, 20, 3), 'tam': _num(n.get('tam'), 8, 140, 24),
            'negrita': bool(n.get('negrita')), 'alinear': _opcion(n.get('alinear'), ALINEAR, 'center'),
            'va': _opcion(n.get('va'), VA, 'centro'), 'discontinuo': bool(n.get('discontinuo')),
            'opacidad': _num(n.get('opacidad'), 0.05, 1, 1), 'auto': bool(n.get('auto')),
        })
    ids = {n['id'] for n in nodos}
    enlaces = []
    for k, e in enumerate((datos.get('enlaces') or [])[:MAX_ENLACES] if isinstance(datos.get('enlaces'), list) else []):
        if not isinstance(e, dict) or e.get('de') not in ids or e.get('a') not in ids or e.get('de') == e.get('a'):
            continue
        eid = e.get('id') if isinstance(e.get('id'), str) and _ID.match(e.get('id')) else f'l{k}'
        while eid in vistos:
            eid = (eid + 'x')[-24:]
        vistos.add(eid)
        enlaces.append({
            'id': eid, 'de': e['de'], 'a': e['a'], 'texto': _texto(e.get('texto'), MAX_TEXTO_ENLACE),
            'estilo': _opcion(e.get('estilo'), ESTILOS, 'recta'), 'flecha': _opcion(e.get('flecha'), FLECHAS, 'fin'),
            'discontinuo': bool(e.get('discontinuo')), 'color': _color(e.get('color')),
            'grosor': _num(e.get('grosor'), 0.5, 20, 3), 'tam': _num(e.get('tam'), 8, 80, 19),
        })
    return {
        'v': 1, 'tipo': _opcion(datos.get('tipo'), TIPOS, 'libre'),
        'fuente': datos.get('fuente') if datos.get('fuente') in fuentes else '',
        'fondo': _color(datos.get('fondo'), '#ffffff'),
        'pref': {'forma': _opcion(pref.get('forma'), FORMAS, 'redondeado'), 'estilo': _opcion(pref.get('estilo'), ESTILOS, 'recta'),
                 'flecha': _opcion(pref.get('flecha'), FLECHAS, 'fin')},
        'nodos': nodos, 'enlaces': enlaces,
    }


def _plano(n):
    return ' '.join(((n.get('titulo') + ': ' if n.get('titulo') else '') + (n.get('texto') or '')).split())


def proposiciones(mapa):
    """Las ideas del mapa en texto: «concepto → palabra de enlace → concepto» y los nodos sueltos."""
    mapa = mapa if isinstance(mapa, dict) else {}
    nodos = {n['id']: n for n in mapa.get('nodos', []) if isinstance(n, dict) and n.get('id')}
    usados, out = set(), []
    for e in mapa.get('enlaces', []):
        a, b = nodos.get(e.get('de')), nodos.get(e.get('a'))
        if not a or not b or not _plano(a) or not _plano(b):
            continue
        usados.update((a['id'], b['id']))
        enlace = ' '.join((e.get('texto') or '').split())
        out.append(f'{_plano(a)} → {enlace} → {_plano(b)}' if enlace else f'{_plano(a)} → {_plano(b)}')
    out.extend(_plano(n) for nid, n in nodos.items() if nid not in usados and _plano(n))
    return out
