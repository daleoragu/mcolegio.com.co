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


# --- PowerPoint: el mapa como figuras nativas y editables ------------------------------------------------------
# El navegador arma la geometría ya ajustada a la diapositiva (nucleo.js → Mappo.aPptx) y aquí se limpia y se dibuja
# con formas, textos y conectores de PowerPoint, todo dentro de un grupo: el mapa se mueve entero y, con clic dentro
# del grupo, se edita cada idea, su texto, su color o su línea.
MAX_PUNTOS = 300
_CONECTABLES = ('rect', 'redondeado', 'rombo')     # sus puntos de conexión 0-3 son arriba, izquierda, abajo, derecha


def _caja(d):
    d = d if isinstance(d, dict) else {}
    return {'x': _num(d.get('x'), -20000, 20000, 0), 'y': _num(d.get('y'), -20000, 20000, 0),
            'w': _num(d.get('w'), 0, 20000, 0), 'h': _num(d.get('h'), 0, 20000, 0)}


def _punto(p):
    if isinstance(p, (list, tuple)) and len(p) >= 2:
        return [_num(p[0], -20000, 20000, 0), _num(p[1], -20000, 20000, 0)]
    return None


def limpiar_pptx(geo):
    """La geometría que manda el navegador (Mappo.aPptx) con solo claves, números, textos y colores válidos."""
    geo = geo if isinstance(geo, dict) else {}
    tinta, fondo = _color(geo.get('tinta'), '#1f2937'), _color(geo.get('fondo'), '#ffffff')
    nodos, ids = [], set()
    for n in (geo.get('nodos') if isinstance(geo.get('nodos'), list) else [])[:MAX_NODOS]:
        if not isinstance(n, dict):
            continue
        nid = n.get('id') if isinstance(n.get('id'), str) and _ID.match(n.get('id')) else ''
        if nid:
            ids.add(nid)
        t = n.get('titulo') if isinstance(n.get('titulo'), dict) else {}
        nodos.append({
            'id': nid, 'forma': _opcion(n.get('forma'), FORMAS, 'redondeado'), **_caja(n),
            'radio': _num(n.get('radio'), 0, 0.5, 0.16),
            'relleno': _color(n.get('relleno')), 'opacidad': _num(n.get('opacidad'), 0.05, 1, 1),
            'borde': _color(n.get('borde'), tinta), 'grosor': _num(n.get('grosor'), 0, 40, 0),
            'discontinuo': bool(n.get('discontinuo')), 'texto': _texto(n.get('texto'), MAX_TEXTO_NODO),
            'tam': _num(n.get('tam'), 1, 300, 24), 'negrita': bool(n.get('negrita')),
            'alinear': _opcion(n.get('alinear'), ALINEAR, 'center'), 'va': _opcion(n.get('va'), VA, 'centro'),
            'color': _color(n.get('color'), tinta),
            'caja': _caja(n.get('caja')) if isinstance(n.get('caja'), dict) else None,
            'titulo': {**_caja(t), 'texto': _texto(t.get('texto'), MAX_TITULO), 'tam': _num(t.get('tam'), 1, 300, 24),
                       'color': _color(t.get('color'), tinta), 'banda': _color(t.get('banda'))} if _texto(t.get('texto'), MAX_TITULO) else None,
        })
    lineas = []
    for e in (geo.get('lineas') if isinstance(geo.get('lineas'), list) else [])[:MAX_ENLACES]:
        if not isinstance(e, dict) or not isinstance(e.get('puntos'), list):
            continue
        puntos = [q for q in map(_punto, e['puntos'][:MAX_PUNTOS]) if q]
        if len(puntos) < 2:
            continue
        bez = [q for q in map(_punto, e['bez'])] if isinstance(e.get('bez'), list) and len(e['bez']) in (3, 4) else None
        g = e.get('etiqueta') if isinstance(e.get('etiqueta'), dict) else {}
        texto = _texto(g.get('texto'), MAX_TEXTO_ENLACE)
        lineas.append({
            'estilo': _opcion(e.get('estilo'), ESTILOS, 'recta'),
            'de': e.get('de') if e.get('de') in ids else '', 'a': e.get('a') if e.get('a') in ids else '',
            'flecha': _opcion(e.get('flecha'), FLECHAS, 'ninguna'), 'color': _color(e.get('color'), tinta),
            'grosor': _num(e.get('grosor'), 0.1, 40, 2), 'discontinuo': bool(e.get('discontinuo')),
            'puntos': puntos, 'bez': bez if bez and all(bez) else None,
            'etiqueta': {'texto': texto, 'cx': _num(g.get('cx'), -20000, 20000, 0), 'cy': _num(g.get('cy'), -20000, 20000, 0),
                         'w': _num(g.get('w'), 1, 4000, 60), 'h': _num(g.get('h'), 1, 4000, 24),
                         'tam': _num(g.get('tam'), 1, 200, 19)} if texto else None,
        })
    return {'tinta': tinta, 'fondo': fondo, 'nodos': nodos, 'lineas': lineas}


def _lados(A, B):
    """Por qué lados se unen dos cajas con una línea recta: (punto de A, punto de B), o None si se tocan."""
    dx = (B['x'] + B['w'] / 2) - (A['x'] + A['w'] / 2)
    dy = (B['y'] + B['h'] / 2) - (A['y'] + A['h'] / 2)
    sep_v = B['y'] >= A['y'] + A['h'] or B['y'] + B['h'] <= A['y']
    sep_h = B['x'] >= A['x'] + A['w'] or B['x'] + B['w'] <= A['x']
    if not sep_v and not sep_h:
        return None
    if sep_v and (not sep_h or abs(dy) / (A['h'] + B['h']) >= abs(dx) / (A['w'] + B['w'])):
        return (2, 0) if dy > 0 else (0, 2)
    return (3, 1) if dx > 0 else (1, 3)


def _sitio(n, i):
    return {0: [n['x'] + n['w'] / 2, n['y']], 1: [n['x'], n['y'] + n['h'] / 2],
            2: [n['x'] + n['w'] / 2, n['y'] + n['h']], 3: [n['x'] + n['w'], n['y'] + n['h'] / 2]}[i]


def organizador_a_pptx(shapes, geo, px, a_pt, fuente='Nunito', nombre='Mapa'):
    """Dibuja el mapa en una diapositiva con figuras nativas de PowerPoint (formas con su texto, títulos, conectores
    pegados a las cajas y líneas editables). shapes: slide.shapes; px: EMU por unidad de la escena (1600 × 900);
    a_pt: puntos por unidad. Devuelve el grupo con todo el mapa."""
    from lxml import etree
    from pptx.dml.color import RGBColor
    from pptx.enum.dml import MSO_LINE_DASH_STYLE
    from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Emu, Pt

    geo = limpiar_pptx(geo)
    grupo = shapes.add_group_shape()
    grupo.name = (nombre or 'Mapa')[:80]
    gs = grupo.shapes
    E = lambda v: Emu(int(round(v * px)))
    rgb = lambda c: RGBColor.from_string(c[1:])
    figuras = {'rect': MSO_SHAPE.RECTANGLE, 'redondeado': MSO_SHAPE.ROUNDED_RECTANGLE, 'elipse': MSO_SHAPE.OVAL,
               'punto': MSO_SHAPE.OVAL, 'rombo': MSO_SHAPE.DIAMOND, 'hexagono': MSO_SHAPE.HEXAGON,
               'paralelogramo': MSO_SHAPE.PARALLELOGRAM, 'nube': MSO_SHAPE.CLOUD, 'nota': MSO_SHAPE.FOLDED_CORNER}
    alinear = {'left': PP_ALIGN.LEFT, 'center': PP_ALIGN.CENTER, 'right': PP_ALIGN.RIGHT}

    def linea(sh, color, grosor, discontinuo):
        if grosor <= 0:
            sh.line.fill.background()
            return
        sh.line.color.rgb = rgb(color)
        sh.line.width = Pt(max(0.25, grosor * a_pt))
        if discontinuo:
            sh.line.dash_style = MSO_LINE_DASH_STYLE.DASH

    def relleno(sh, color, opacidad=1):
        if not color:
            sh.fill.background()
            return
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(color)
        if opacidad < 1:
            clr = sh._element.spPr.find(qn('a:solidFill')).find(qn('a:srgbClr'))
            etree.SubElement(clr, qn('a:alpha')).set('val', str(int(opacidad * 100000)))

    def puntas(sh, flecha, grosor):
        if flecha == 'ninguna':
            return
        ln = sh.line._get_or_add_ln()
        tam = 'lg' if grosor * a_pt <= 3 else 'med'
        for lado, quiere in (('a:headEnd', flecha in ('inicio', 'ambas')), ('a:tailEnd', flecha in ('fin', 'ambas'))):
            if quiere:
                p = etree.SubElement(ln, qn(lado))
                p.set('type', 'triangle'), p.set('w', tam), p.set('len', tam)

    def escribir(sh, texto, tam, negrita, color, alin='center', va='centro', margen=(0, 0, 0, 0), partir=True):
        tf = sh.text_frame
        tf.word_wrap = partir
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.margin_left, tf.margin_top, tf.margin_right, tf.margin_bottom = (E(max(0, m)) for m in margen)
        tf.vertical_anchor = MSO_ANCHOR.TOP if va == 'arriba' else MSO_ANCHOR.MIDDLE
        for k, renglon in enumerate(texto.split('\n')):
            p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
            p.alignment = alinear.get(alin, PP_ALIGN.CENTER)
            r = p.add_run()
            r.text = renglon
            r.font.size = Pt(max(4, round(tam * a_pt, 1)))
            r.font.name = fuente
            r.font.bold = negrita
            r.font.color.rgb = rgb(color)

    def trazo(pts, bez):
        """Línea abierta editable (custGeom): curva de Bézier si la hay, si no la polilínea."""
        P = [(int(round(x * px)), int(round(y * px))) for x, y in (bez or pts)]
        x0, y0 = min(p[0] for p in P), min(p[1] for p in P)
        w, h = max(p[0] for p in P) - x0, max(p[1] for p in P) - y0
        sp = gs._spTree.add_freeform_sp(x0, y0, w, h)
        camino = etree.SubElement(sp.spPr.find(qn('a:custGeom')).find(qn('a:pathLst')), qn('a:path'))
        camino.set('w', str(max(1, w))), camino.set('h', str(max(1, h)))

        def paso(tag, puntos):
            el = etree.SubElement(camino, qn(tag))
            for x, y in puntos:
                q = etree.SubElement(el, qn('a:pt'))
                q.set('x', str(x - x0)), q.set('y', str(y - y0))
        paso('a:moveTo', P[:1])
        if bez:
            paso('a:cubicBezTo' if len(P) == 4 else 'a:quadBezTo', P[1:])
        else:
            for p in P[1:]:
                paso('a:lnTo', [p])
        sh = gs._shape_factory(sp)
        sh.fill.background()
        return sh

    formas, por_id, de_lineas, etiquetas = {}, {}, [], []
    for k, n in enumerate(geo['nodos']):
        x, y, w, h, f = n['x'], n['y'], max(1, n['w']), max(1, n['h']), n['forma']
        ss = min(w, h)
        if f in ('subrayado', 'ninguna'):
            sh = gs.add_textbox(E(x), E(y), E(w), E(h))
            if f == 'subrayado' and n['grosor'] > 0:
                raya = gs.add_connector(MSO_CONNECTOR.STRAIGHT, E(x), E(y + h), E(x + w), E(y + h))
                linea(raya, n['borde'], n['grosor'], n['discontinuo'])
                raya.shadow.inherit = False
        else:
            sh = gs.add_shape(figuras[f], E(x), E(y), E(w), E(h))
            if f == 'redondeado':
                sh.adjustments[0] = n['radio']
            elif f == 'hexagono':
                sh.adjustments[0] = min(w * 0.18, h * 0.5) / ss
            elif f == 'paralelogramo':
                sh.adjustments[0] = min(w * 0.18, h * 0.6) / ss
            elif f == 'nota':
                sh.adjustments[0] = 0.18
            relleno(sh, n['relleno'], n['opacidad'])
            linea(sh, n['borde'], n['grosor'], n['discontinuo'])
        sh.shadow.inherit = False
        sh.name = f'Idea {k + 1}'
        t, c = n['titulo'], n['caja']
        if n['texto'] or f not in ('subrayado', 'ninguna'):
            if f in ('rect', 'redondeado', 'nota', 'subrayado', 'ninguna') and c:
                margen = (c['x'] - x, c['y'] - y, x + w - c['x'] - c['w'], y + h - c['y'] - c['h'])
            else:
                margen = (ss * 0.03,) * 4      # las demás formas ya traen su zona de texto (dentro de la elipse, el rombo…)
            escribir(sh, n['texto'], n['tam'], n['negrita'], n['color'], n['alinear'], n['va'], margen)
        if t and t['banda']:
            hb = min(h, 2 * (t['y'] - y) + t['h'])
            banda = gs.add_shape(MSO_SHAPE.ROUND_2_SAME_RECTANGLE if f == 'redondeado' else MSO_SHAPE.RECTANGLE,
                                 E(x), E(y), E(w), E(hb))
            if f == 'redondeado':
                banda.adjustments[0] = min(0.5, n['radio'] * ss / max(1, min(w, hb)))
                banda.adjustments[1] = 0
            relleno(banda, t['banda'])
            linea(banda, n['borde'], n['grosor'], False)
            banda.shadow.inherit = False
            banda.name = f'Título {k + 1}'
            escribir(banda, t['texto'], t['tam'], True, t['color'], margen=(t['x'] - x, 0, t['x'] - x, 0))
        elif t:
            tt = gs.add_textbox(E(t['x']), E(t['y']), E(max(1, t['w'])), E(max(1, t['h'])))
            tt.name = f'Título {k + 1}'
            escribir(tt, t['texto'], t['tam'], True, t['color'])
        if n['id']:
            formas[n['id']], por_id[n['id']] = sh, n

    for L in geo['lineas']:
        A, B, pts, g = por_id.get(L['de']), por_id.get(L['a']), L['puntos'], L['etiqueta']
        if L['estilo'] == 'recta':
            p0, p1 = pts[0], pts[-1]
            lados = _lados(A, B) if A and B else None
            pega_a = bool(lados) and A['forma'] in _CONECTABLES
            pega_b = bool(lados) and B['forma'] in _CONECTABLES
            if pega_a:
                p0 = _sitio(A, lados[0])
            if pega_b:
                p1 = _sitio(B, lados[1])
            sh = gs.add_connector(MSO_CONNECTOR.STRAIGHT, E(p0[0]), E(p0[1]), E(p1[0]), E(p1[1]))
            if pega_a:
                sh.begin_connect(formas[A['id']], lados[0])
            if pega_b:
                sh.end_connect(formas[B['id']], lados[1])
            if g and (pega_a or pega_b):
                g = {**g, 'cx': (p0[0] + p1[0]) / 2, 'cy': (p0[1] + p1[1]) / 2}
        else:
            sh = trazo(pts, L['bez'])
        linea(sh, L['color'], L['grosor'], L['discontinuo'])
        puntas(sh, L['flecha'], L['grosor'])
        sh.shadow.inherit = False
        sh.name = 'Llave' if L['estilo'] == 'llave' else 'Conector'
        de_lineas.append(sh._element)
        if g:
            etiquetas.append(g)

    for g in etiquetas:                     # las palabras de enlace, encima de la línea y con el color del papel
        tb = gs.add_textbox(E(g['cx'] - g['w'] / 2), E(g['cy'] - g['h'] / 2), E(g['w']), E(g['h']))
        relleno(tb, geo['fondo'])
        tb.name = 'Palabra de enlace'
        escribir(tb, g['texto'], g['tam'], False, geo['tinta'], partir=False)

    # Sin el estilo del tema (sombras y colores por defecto): todo lleva su color y su línea explícitos.
    arbol = grupo._element
    for estilo in list(arbol.iter(qn('p:style'))):
        estilo.getparent().remove(estilo)
    # Las líneas van debajo de las formas (las puntas de flecha llegan justo al borde).
    pos = list(arbol).index(arbol.find(qn('p:grpSpPr'))) + 1
    for el in de_lineas:
        arbol.remove(el)
        arbol.insert(pos, el)
        pos += 1
    gs._recalculate_extents()
    return grupo
