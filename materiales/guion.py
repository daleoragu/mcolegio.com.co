"""El guion de una presentación, de ida y vuelta.

- De un documento (Word, PDF, texto pegado) a escenas: cada título del documento abre una escena; en pantalla
  quedan las ideas cortas y el texto completo queda como guion para leer en voz alta.
- De una hoja de Excel (la «plantilla de guion») a escenas: una fila por escena, con título, texto en pantalla,
  guion, quién lee, segundos extra y transición.
- De la presentación a Word (para revisar o imprimir el guion) y a Excel (para editarlo y volver a subirlo:
  las filas con ID actualizan su escena y las filas nuevas se agregan al final).
"""
import io
import math
import re

from . import presentaciones as P

ESTILOS_TXT = {'diapositivas': 'Diapositivas', 'pizarra': 'TrazoVivo', 'lienzo': 'Presentación Órbita',
               'escenaplay': 'EscenaPlay', 'mixta': 'Mixta'}
ROLES_TXT = {'auto': 'Según el personaje', 'narradora': 'Narradora', 'narrador': 'Narrador',
             'profesora': 'Profesora', 'profesor': 'Profesor'}
TRANS_TXT = {'fundido': 'Fundido', 'deslizar': 'Deslizar', 'zoom': 'Zoom', 'empujar': 'Empujar',
             'borrar': 'La mano borra la página', 'corte': 'Sin transición', 'subir': 'Subir', 'circulo': 'Círculo',
             'barrido': 'Barrido', 'persianas': 'Persianas', 'cortina': 'Telón', 'voltear': 'Voltear'}
COLUMNAS = ['N.°', 'Título de la escena', 'Texto en pantalla', 'Guion (lo que se lee en voz alta)', 'Quién lee',
            'Segundos extra', 'Transición', 'ID (no lo cambie)']
MAX_ESCENAS = 60
MAX_PUNTOS = 5            # ideas en pantalla por escena
MAX_PUNTO = 150           # largo de cada idea en pantalla


class ErrorGuion(Exception):
    pass


# ---------------------------------------------------------------------------------------------------------------
# Escenas
# ---------------------------------------------------------------------------------------------------------------
def ubicar(escenas, estilo, tema):
    """Dónde va cada escena: en TrazoVivo, una cuadrícula en el tablero infinito; en Órbita, la portada al centro y
    las demás alrededor."""
    if estilo == 'pizarra':
        for k, esc in enumerate(escenas):
            esc.update({'x': (k % 3) * 1900, 'y': (k // 3) * 1150, 'escala': 1, 'transicion': esc.get('transicion') or 'zoom'})
    elif estilo == 'lienzo' and len(escenas) > 1:
        tema.update({'papel': 'color', 'fondo': '#eef6ff'})
        escenas[0].update({'x': 0, 'y': 0, 'escala': 3})
        n = len(escenas) - 1
        for k, esc in enumerate(escenas[1:]):
            ang = -math.pi / 2 + 2 * math.pi * k / n
            esc.update({'x': round(2400 + math.cos(ang) * 3600 - 800), 'y': round(1350 + math.sin(ang) * 2600 - 450),
                        'escala': 1, 'giro': [-4, 3, -2, 4][k % 4], 'fondo': '#ffffff'})
        for esc in escenas:
            for el in esc['elementos']:
                el['entrada']['efecto'] = 'ninguno'


def tema_de(estilo):
    return {'fondo': '#ffffff', 'papel': 'blanco', 'fuente': 'Nunito',
            'fuente_titulo': 'Caveat' if estilo in ('pizarra', 'lienzo') else 'Fredoka', 'color': '#1f2937', 'acento': '#2563eb'}


def _tam(texto):
    n = len(texto)
    return 40 if n < 420 else 34 if n < 650 else 30 if n < 900 else 26


def escena(k, fila, estilo, portada=False):
    """Una fila del guion → escena con título arriba y las ideas debajo (o portada centrada)."""
    efecto = 'dibujar' if estilo == 'pizarra' else 'aparecer'
    ft = tema_de(estilo)['fuente_titulo']
    titulo, texto = (fila.get('titulo') or '').strip(), (fila.get('texto') or '').strip()
    if portada:
        els = [P._t(0, 150, 280, 1300, 200, titulo, 104, alinear='center', fuente=ft, negrita=True, efecto=efecto, dur=2.2)]
        if texto:
            els.append(P._t(1, 250, 520, 1100, 140, texto, 46, alinear='center', efecto=efecto))
    else:
        els = []
        if titulo:
            els.append(P._t(0, 90, 60, 1420, 120, titulo, 76, fuente=ft, negrita=True, efecto=efecto))
        if texto:
            els.append(P._t(1, 110, 210 if titulo else 90, 1380, 640 if titulo else 760, texto, _tam(texto), efecto=efecto, dur=2.4))
    return {'id': f's{k}', 'titulo': titulo[:120], 'transicion': fila.get('transicion') or 'deslizar',
            'espera': fila.get('espera') if fila.get('espera') is not None else 2,
            'narracion': (fila.get('guion') or '')[:P.MAX_NARRACION], 'voz_rol': fila.get('rol') or 'auto',
            'notas': '', 'elementos': els}


def contenido_desde_filas(filas, estilo):
    filas = [f for f in filas if any((f.get(k) or '').strip() for k in ('titulo', 'texto', 'guion'))][:MAX_ESCENAS]
    if not filas:
        raise ErrorGuion('No se encontró texto para armar escenas.')
    escenas = [escena(k, f, estilo, portada=(k == 0 and f.get('portada'))) for k, f in enumerate(filas)]
    tema = tema_de(estilo)
    if estilo in ('escenaplay', 'mixta'):
        from .plantillas_escena import vestir
        vestir(escenas, estilo)
    ubicar(escenas, estilo, tema)
    return P.limpiar({'estilo': estilo, 'tema': tema, 'mano': 'marcador', 'mano_img': 'realista-clara-marcador',
                      'escenas': escenas}, estilo)


# ---------------------------------------------------------------------------------------------------------------
# Documentos → bloques → filas
# ---------------------------------------------------------------------------------------------------------------
def _limpio(t):
    return re.sub(r'\s+', ' ', str(t or '')).strip()


def bloques_docx(datos):
    """[(tipo, texto)] con tipo 'titulo', 'punto' o 'parrafo'."""
    import docx
    try:
        doc = docx.Document(io.BytesIO(datos))
    except Exception:
        raise ErrorGuion('No se pudo abrir el Word. Guárdelo como .docx e intente de nuevo.')
    out = []
    for par in doc.paragraphs:
        texto = _limpio(par.text)
        if not texto:
            continue
        estilo = (par.style.name or '').lower() if par.style is not None else ''
        if estilo.startswith(('heading', 'título', 'titulo', 'title')):
            out.append(('titulo', texto))
        elif 'list' in estilo or 'lista' in estilo:
            out.append(('punto', texto))
        else:
            negrita = par.runs and all(r.bold for r in par.runs if r.text.strip())
            out.append(('titulo' if negrita and len(texto) < 90 and not texto.endswith('.') else 'parrafo', texto))
    return out


def bloques_texto(texto):
    out, actual = [], []

    def cerrar():
        if actual:
            out.append(('parrafo', _limpio(' '.join(actual))))
            actual.clear()
    for linea in str(texto or '').replace('\r', '').split('\n'):
        l = linea.strip()
        if not l:
            cerrar()
        elif re.match(r'^#{1,6}\s+', l):
            cerrar(); out.append(('titulo', _limpio(re.sub(r'^#{1,6}\s+', '', l))))
        elif re.match(r'^([-*•●▪]|\d{1,2}[.)])\s+', l):
            cerrar(); out.append(('punto', _limpio(re.sub(r'^([-*•●▪]|\d{1,2}[.)])\s+', '', l))))
        else:
            actual.append(l)
    cerrar()
    # Un párrafo corto, sin punto final y seguido de texto, se toma como título.
    for i, (tipo, t) in enumerate(out):
        if tipo == 'parrafo' and len(t) < 80 and not re.search(r'[.:;,]$', t) and i + 1 < len(out):
            out[i] = ('titulo', t)
    return out


def bloques_pdf(datos):
    from pypdf import PdfReader
    try:
        lector = PdfReader(io.BytesIO(datos))
        paginas = [(p.extract_text() or '') for p in lector.pages[:80]]
    except Exception:
        raise ErrorGuion('No se pudo leer el PDF.')
    texto = '\n\n'.join(paginas)
    if len(_limpio(texto)) < 20:
        raise ErrorGuion('Este PDF no tiene texto que se pueda leer (parece escaneado).')
    # El PDF llega renglón por renglón: un renglón corto sin punto, al empezar párrafo y antes de una mayúscula, es un
    # título; un renglón que termina en punto y es más corto que los demás cierra el párrafo.
    texto = re.sub(r'-\n(?=[a-záéíóúñ])', '', texto)
    lineas = [re.sub(r'\s+', ' ', l).strip() for l in texto.split('\n')]
    llenas = [len(l) for l in lineas if len(l) > 20]
    ancho = sorted(llenas)[int(len(llenas) * 0.8)] if llenas else 80
    out, actual = [], []

    def cerrar():
        if actual:
            out.append(('parrafo', ' '.join(actual)))
            actual.clear()
    for i, l in enumerate(lineas):
        if not l:
            cerrar()
            continue
        sig = next((x for x in lineas[i + 1:] if x), '')
        if re.match(r'^([-*•●▪]|\d{1,2}[.)])\s+', l):
            cerrar()
            out.append(('punto', re.sub(r'^([-*•●▪]|\d{1,2}[.)])\s+', '', l)))
        elif not actual and len(l) < 70 and not re.search(r'[.,;:]$', l) and (not sig or sig[:1].isupper() or sig[:1] in '¿¡«"'):
            out.append(('titulo', l))
        else:
            actual.append(l)
            if re.search(r'[.!?:]$', l) and len(l) < ancho * 0.85:
                cerrar()
    cerrar()
    return out


def _corto(t, largo=MAX_PUNTO):
    t = _limpio(t)
    frase = re.split(r'(?<=[.!?;:])\s', t, maxsplit=1)[0]
    if len(frase) <= largo:
        return frase
    return t[:largo].rsplit(' ', 1)[0].rstrip(',;:') + '…'


def filas_desde_bloques(bloques, titulo=''):
    """Cada título abre una escena; los párrafos y puntos que siguen son su guion (completo) y sus ideas en pantalla
    (cortas). Si una sección es muy larga, sigue en otra escena con el mismo título."""
    filas = [{'titulo': titulo, 'texto': '', 'guion': titulo, 'portada': True}] if titulo else []
    sec_titulo, partes = '', []

    def fila(n, trozo):
        nombre = sec_titulo + (f' ({n + 1})' if n else '')
        entrada = (sec_titulo.rstrip('.:') + '. ') if sec_titulo and n == 0 else ''
        return {'titulo': nombre, 'texto': '\n'.join('• ' + _corto(x) for x in trozo),
                'guion': (entrada + ' '.join(x if re.search(r'[.!?:;]$', x) else x + '.' for x in trozo)).strip()[:P.MAX_NARRACION]}

    def cerrar():
        nonlocal partes
        trozo, largo, n = [], 0, 0
        for _tipo, t in partes:
            if trozo and (len(trozo) >= MAX_PUNTOS or largo + len(t) > 1400):
                filas.append(fila(n, trozo))
                n += 1
                trozo, largo = [], 0
            trozo.append(t)
            largo += len(t) + 1
        if trozo or sec_titulo:
            filas.append(fila(n, trozo))
        partes = []
    for tipo, t in bloques:
        if tipo == 'titulo':
            if partes or sec_titulo:
                cerrar()
            sec_titulo = t[:120]
        else:
            partes.append((tipo, t))
    if partes or sec_titulo:
        cerrar()
    return filas


# ---------------------------------------------------------------------------------------------------------------
# Excel
# ---------------------------------------------------------------------------------------------------------------
def _clave_col(nombre):
    n = _limpio(nombre).lower()
    for clave, pistas in (('id', ('id',)), ('guion', ('guion', 'guión', 'narr', 'se lee')), ('titulo', ('título', 'titulo')),
                          ('texto', ('texto', 'pantalla')), ('rol', ('quién', 'quien', 'voz', 'lee')),
                          ('espera', ('segundo', 'tiempo', 'espera')), ('transicion', ('transici',)), ('n', ('n.°', 'n°', 'no.', '#'))):
        if any(n.startswith(p) or p in n for p in pistas):
            return clave
    return None


def _de_texto(valor, opciones, defecto):
    v = _limpio(valor).lower()
    if not v:
        return defecto
    for clave, nombre in opciones.items():
        if v in (clave, nombre.lower()):
            return clave
    for clave, nombre in opciones.items():
        if nombre.lower().startswith(v) or v.startswith(nombre.lower()):
            return clave
    return defecto


def leer_excel(datos):
    """→ (titulo, estilo, filas). Lee la hoja «Guion» (o la primera con encabezados reconocibles)."""
    from openpyxl import load_workbook
    try:
        libro = load_workbook(io.BytesIO(datos), read_only=True, data_only=True)
    except Exception:
        raise ErrorGuion('No se pudo abrir el Excel (.xlsx).')
    titulo, estilo = '', ''
    if 'Ajustes' in libro.sheetnames:
        for fila in libro['Ajustes'].iter_rows(max_row=20, values_only=True):
            if not fila or fila[0] is None:
                continue
            k, v = _limpio(fila[0]).lower(), _limpio(fila[1] if len(fila) > 1 else '')
            if k.startswith('título') or k.startswith('titulo'):
                titulo = v[:120]
            elif k.startswith('estilo'):
                estilo = _de_texto(v, ESTILOS_TXT, '')
    hojas = (['Guion'] if 'Guion' in libro.sheetnames else []) + [h for h in libro.sheetnames if h not in ('Guion', 'Ajustes', 'Cómo llenarlo')]
    for nombre in hojas:
        filas_hoja = list(libro[nombre].iter_rows(max_row=MAX_ESCENAS + 30, max_col=12, values_only=True))
        for i, enc in enumerate(filas_hoja[:10]):
            cols = {k: j for j, celda in enumerate(enc or ()) if celda is not None and (k := _clave_col(celda))}
            if 'guion' in cols or ('titulo' in cols and 'texto' in cols):
                filas = []
                for fila in filas_hoja[i + 1:]:
                    val = lambda k: fila[cols[k]] if k in cols and cols[k] < len(fila) and fila[cols[k]] is not None else ''
                    f = {'titulo': _limpio(val('titulo'))[:120],
                         'texto': str(val('texto') or '').replace('\r', '').strip()[:P.MAX_TEXTO],
                         'guion': _limpio(val('guion'))[:P.MAX_NARRACION],
                         'rol': _de_texto(val('rol'), ROLES_TXT, 'auto'),
                         'transicion': _de_texto(val('transicion'), TRANS_TXT, ''),
                         'id': _limpio(val('id'))[:24]}
                    try:
                        f['espera'] = max(0.0, min(120.0, float(val('espera')))) if val('espera') != '' else None
                    except (TypeError, ValueError):
                        f['espera'] = None
                    if f['titulo'] or f['texto'] or f['guion']:
                        filas.append(f)
                return titulo, estilo, filas
    raise ErrorGuion('No se encontró la hoja del guion (columnas «Título», «Texto en pantalla» y «Guion»).')


def _hoja_guion(libro, filas, titulo, estilo):
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.worksheet.datavalidation import DataValidation
    h = libro.active
    h.title = 'Guion'
    h.append(COLUMNAS)
    borde = Border(*(Side(style='thin', color='CBD5E1'),) * 4)
    for celda in h[1]:
        celda.font = Font(bold=True, color='FFFFFF')
        celda.fill = PatternFill('solid', fgColor='B91C1C')
        celda.alignment = Alignment(vertical='center', wrap_text=True)
    for k, f in enumerate(filas, 1):
        h.append([k, f.get('titulo', ''), f.get('texto', ''), f.get('guion', ''), ROLES_TXT.get(f.get('rol') or 'auto'),
                  f.get('espera'), TRANS_TXT.get(f.get('transicion') or '', ''), f.get('id', '')])
    for fila in h.iter_rows(min_row=2, max_row=max(2, len(filas) + 1)):
        for celda in fila:
            celda.alignment = Alignment(vertical='top', wrap_text=True)
            celda.border = borde
    for col, ancho in zip('ABCDEFGH', (6, 30, 45, 70, 20, 12, 22, 14)):
        h.column_dimensions[col].width = ancho
    h.row_dimensions[1].height = 32
    h.freeze_panes = 'C2'
    ultima = max(len(filas) + 40, 60)
    quien = DataValidation(type='list', formula1='"' + ','.join(ROLES_TXT.values()) + '"', allow_blank=True)
    trans = DataValidation(type='list', formula1='"' + ','.join(TRANS_TXT.values()) + '"', allow_blank=True)
    seg = DataValidation(type='decimal', operator='between', formula1='0', formula2='120', allow_blank=True)
    for dv, col in ((quien, 'E'), (trans, 'G'), (seg, 'F')):
        h.add_data_validation(dv)
        dv.add(f'{col}2:{col}{ultima}')
    a = libro.create_sheet('Ajustes')
    a.append(['Título', titulo])
    a.append(['Estilo', ESTILOS_TXT.get(estilo, 'Diapositivas')])
    a.column_dimensions['A'].width = 14
    a.column_dimensions['B'].width = 40
    est = DataValidation(type='list', formula1='"' + ','.join(ESTILOS_TXT.values()) + '"', allow_blank=False)
    a.add_data_validation(est)
    est.add('B2')
    c = libro.create_sheet('Cómo llenarlo')
    for linea in (
        'Una fila es una escena. Escriba de arriba hacia abajo, en el orden en que va la presentación.',
        'Título de la escena: sale grande arriba (la primera fila sin texto en pantalla se vuelve portada).',
        'Texto en pantalla: las ideas cortas que se ven; una por renglón (Alt+Enter para un renglón nuevo).',
        'Guion: lo que se lee en voz alta. Puede ser más largo que el texto en pantalla. Escriba los números de las normas como quiera: «Ley 1278» se lee «doce setenta y ocho».',
        'Quién lee: narradora, narrador, profesora o profesor (o «Según el personaje», si la escena tiene un personaje).',
        'Segundos extra: cuánto se queda la escena después de animarse y de hablar (vacío = 2).',
        'Transición: cómo se pasa a esta escena (en TrazoVivo con tablero infinito la cámara vuela, sin transición).',
        'ID: déjelo como está. Si baja el guion de una presentación, lo edita aquí y lo vuelve a subir, las filas con ID '
        'actualizan su escena y las filas nuevas (sin ID) se agregan al final.',
        'En la hoja «Ajustes» elija el título y el estilo: Diapositivas, TrazoVivo o Presentación Órbita.',
        'Al terminar, en Mis presentaciones → «Crear desde un documento», suba este archivo; luego use «Narrar» para que se lea solo.',
    ):
        c.append([linea])
    c.column_dimensions['A'].width = 130
    for fila in c.iter_rows():
        fila[0].alignment = Alignment(wrap_text=True, vertical='top')


def plantilla_excel():
    from openpyxl import Workbook
    libro = Workbook()
    ejemplo = [
        {'titulo': 'El ciclo del agua', 'texto': '', 'guion': 'Hoy vamos a conocer el ciclo del agua.', 'rol': 'narradora'},
        {'titulo': 'Evaporación', 'texto': 'El sol calienta el agua\nEl vapor sube al cielo',
         'guion': 'Cuando el sol calienta el agua de ríos y mares, una parte se vuelve vapor y sube al cielo.', 'rol': 'profesora'},
        {'titulo': 'Condensación', 'texto': 'El vapor se enfría\nSe forman las nubes',
         'guion': 'Arriba hace más frío: el vapor se enfría, se vuelve gotitas y así se forman las nubes.', 'rol': 'profesor'},
        {'titulo': 'Precipitación', 'texto': 'Llueve, graniza o nieva',
         'guion': 'Cuando las gotitas pesan mucho, caen como lluvia, granizo o nieve, y el ciclo empieza otra vez.', 'rol': 'narradora', 'espera': 3},
    ]
    _hoja_guion(libro, ejemplo, 'El ciclo del agua', 'pizarra')
    salida = io.BytesIO()
    libro.save(salida)
    return salida.getvalue()


def _textos(esc):
    """(título, texto en pantalla) de una escena: el primer texto es el título si no hay nombre de escena."""
    textos = [el for el in esc.get('elementos', []) if el.get('tipo') == 'texto' and el.get('texto')]
    titulo = esc.get('titulo') or (textos[0]['texto'].split('\n')[0] if textos else '')
    cuerpo = [el['texto'] for el in textos if el.get('id') != 't0' and not (not esc.get('titulo') and el is textos[0])]
    if textos and textos[0].get('id') == 't0' and textos[0]['texto'].strip() != titulo.strip():
        cuerpo.insert(0, textos[0]['texto'])
    return titulo, '\n'.join(cuerpo)


def filas_de(contenido):
    filas = []
    for esc in contenido.get('escenas', []):
        titulo, texto = _textos(esc)
        filas.append({'titulo': titulo, 'texto': texto, 'guion': esc.get('narracion', ''), 'rol': esc.get('voz_rol') or 'auto',
                      'espera': esc.get('espera'), 'transicion': esc.get('transicion'), 'id': esc.get('id')})
    return filas


def a_excel(presentacion):
    from openpyxl import Workbook
    libro = Workbook()
    _hoja_guion(libro, filas_de(presentacion.contenido), presentacion.titulo, presentacion.estilo)
    salida = io.BytesIO()
    libro.save(salida)
    return salida.getvalue()


def actualizar(contenido, filas, estilo):
    """Filas del Excel sobre una presentación que ya existe: las de ID cambian su escena; las demás se agregan."""
    contenido = dict(contenido)
    escenas = [dict(e) for e in contenido.get('escenas', [])]
    por_id = {e['id']: e for e in escenas}
    cambiadas, nuevas = 0, []
    for f in filas:
        esc = por_id.get(f.get('id'))
        if esc is None:
            nuevas.append(f)
            continue
        esc['narracion'] = f['guion']
        esc['voz_rol'] = f['rol']
        if f.get('espera') is not None:
            esc['espera'] = f['espera']
        if f.get('transicion'):
            esc['transicion'] = f['transicion']
        titulo_antes, texto_antes = _textos(esc)
        els = [dict(el) for el in esc.get('elementos', [])]
        for el in els:
            if el.get('tipo') == 'texto' and el.get('id') == 't0' and f['titulo'] and f['titulo'] != titulo_antes:
                el['texto'] = f['titulo']
            if el.get('tipo') == 'texto' and el.get('id') == 't1' and f['texto'] != texto_antes:
                el['texto'] = f['texto']
        esc['elementos'] = els
        if f['titulo']:
            esc['titulo'] = f['titulo']
        cambiadas += 1
    base = len(escenas)
    for k, f in enumerate(nuevas):
        e = escena(base + k, f, estilo)
        e['id'] = f'x{base + k}'
        if estilo == 'pizarra':
            e.update({'x': ((base + k) % 3) * 1900, 'y': ((base + k) // 3) * 1150, 'transicion': f.get('transicion') or 'zoom'})
        elif estilo == 'lienzo':
            e.update({'x': (base + k) * 1800, 'y': 3200})
        escenas.append(e)
    contenido['escenas'] = escenas[:P.MAX_ESCENAS]
    return P.limpiar(contenido, estilo), cambiadas, len(nuevas)


# ---------------------------------------------------------------------------------------------------------------
# Word
# ---------------------------------------------------------------------------------------------------------------
def a_word(presentacion, duraciones=None):
    import docx
    from docx.shared import Pt, RGBColor
    duraciones = duraciones or {}
    doc = docx.Document()
    estilo = doc.styles['Normal']
    estilo.font.name = 'Calibri'
    estilo.font.size = Pt(11)
    doc.add_heading(presentacion.titulo or 'Presentación', 0)
    escenas = presentacion.contenido.get('escenas', [])
    total = sum(duraciones.get(str(e.get('voz')), 0) or 0 for e in escenas)
    resumen = f'{ESTILOS_TXT.get(presentacion.estilo, "")} · {len(escenas)} escena{"s" if len(escenas) != 1 else ""}'
    if total:
        resumen += f' · {int(total // 60)} min {int(total % 60)} s de voz'
    p = doc.add_paragraph(resumen)
    p.runs[0].font.color.rgb = RGBColor(0x64, 0x74, 0x8B)
    for k, (esc, f) in enumerate(zip(escenas, filas_de(presentacion.contenido)), 1):
        doc.add_heading(f'{k}. {f["titulo"] or "Escena"}', level=2)
        if f['texto']:
            doc.add_paragraph().add_run('En pantalla').bold = True
            for linea in f['texto'].split('\n'):
                linea = linea.strip().lstrip('•').strip()
                if linea:
                    doc.add_paragraph(linea, style='List Bullet')
        for el in esc.get('elementos', []):
            if el.get('tipo') == 'organizador' and isinstance(el.get('mapa'), dict):
                from .mappo import NOMBRES_TIPO, proposiciones
                ideas = proposiciones(el['mapa'])
                if ideas:
                    doc.add_paragraph().add_run(NOMBRES_TIPO.get(el['mapa'].get('tipo'), 'Organizador gráfico')).bold = True
                    for idea in ideas:
                        doc.add_paragraph(idea, style='List Bullet')
        if f['guion']:
            par = doc.add_paragraph()
            par.add_run('Guion: ').bold = True
            r = par.add_run(f['guion'])
            r.italic = True
        datos = [f'Lee: {ROLES_TXT.get(f["rol"], "")}']
        if esc.get('voz') and duraciones.get(str(esc['voz'])):
            datos.append(f'voz de {duraciones[str(esc["voz"])]:.1f} s')
        par = doc.add_paragraph(' · '.join(datos))
        par.runs[0].font.size = Pt(9)
        par.runs[0].font.color.rgb = RGBColor(0x64, 0x74, 0x8B)
        if esc.get('notas'):
            par = doc.add_paragraph()
            par.add_run('Notas: ').bold = True
            par.add_run(esc['notas'])
    salida = io.BytesIO()
    doc.save(salida)
    return salida.getvalue()


def desde_archivo(nombre, datos, estilo, titulo=''):
    """Un archivo subido → (titulo, estilo, contenido)."""
    ext = (nombre or '').lower().rsplit('.', 1)[-1]
    if ext == 'xlsx':
        t, e, filas = leer_excel(datos)
        estilo = e or estilo
        titulo = titulo or t
        if filas and not filas[0]['texto'] and len(filas) > 1:
            filas[0]['portada'] = True
        return titulo, estilo, contenido_desde_filas(filas, estilo)
    if ext == 'docx':
        bloques = bloques_docx(datos)
    elif ext == 'pdf':
        bloques = bloques_pdf(datos)
    elif ext in ('txt', 'md'):
        try:
            texto = datos.decode('utf-8')
        except UnicodeDecodeError:
            texto = datos.decode('latin-1')
        bloques = bloques_texto(texto)
    else:
        raise ErrorGuion('Suba un Word (.docx), un PDF, un texto (.txt) o la plantilla de guion en Excel (.xlsx).')
    if not titulo:
        primero = next((t for tipo, t in bloques if tipo == 'titulo'), '') or (nombre or '').rsplit('.', 1)[0]
        titulo = primero[:120]
        if bloques and bloques[0] == ('titulo', primero):
            bloques = bloques[1:]
    return titulo, estilo, contenido_desde_filas(filas_desde_bloques(bloques, titulo), estilo)
