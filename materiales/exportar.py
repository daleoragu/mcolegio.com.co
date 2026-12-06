"""PDF y Word de un documento de Mis materiales, con el encabezado del colegio o del docente."""
import io
import re
import tempfile
from contextlib import contextmanager
from html.parser import HTMLParser
from pathlib import Path

from django.template.loader import render_to_string
from django.utils import timezone

from . import bloques as B
from .models import Imagen

MODOS = {
    # letra (diferencia), margen en mm, interlineado, columnas forzadas, alto máximo de imagen (mm)
    'normal': {'dif': 0, 'margen': 16, 'linea': 1.4, 'columnas': None, 'img': 120, 'sep': 10},
    'compacto': {'dif': -0.5, 'margen': 11, 'linea': 1.25, 'columnas': None, 'img': 85, 'sep': 6},
    'maximo': {'dif': -1, 'margen': 8, 'linea': 1.15, 'columnas': 2, 'img': 60, 'sep': 4},
}


def _leer(archivo):
    if not archivo:
        return None
    try:
        with archivo.open('rb') as f:
            return f.read()
    except Exception:
        return None


TINTAS = ('', 'gris', 'colorear')


def tinta_imagen(datos, tinta, contorno=True):
    """La imagen para imprimir sin color: 'gris' la pasa a escala de grises; 'colorear' deja solo los
    contornos en negro sobre blanco, como una hoja para pintar (con contorno=False, los logos, solo gris).
    Devuelve los bytes de un PNG (con la transparencia de la original), o los mismos datos si no se puede."""
    if tinta not in ('gris', 'colorear'):
        return datos
    try:
        from PIL import Image, ImageChops, ImageFilter, ImageOps
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(datos)))
        im.thumbnail((1400, 1400))
        rgba = im.convert('RGBA')
        alfa = rgba.getchannel('A')
        fondo = Image.new('RGB', rgba.size, 'white')
        fondo.paste(rgba, mask=alfa)
        if tinta == 'gris' or not contorno:
            salida = ImageOps.grayscale(fondo).convert('LA')
            salida.putalpha(alfa)
        else:
            suave = fondo.filter(ImageFilter.GaussianBlur(0.8))
            # Un borde es donde cambia el color (en cualquiera de los tres canales) o donde termina la figura
            bordes = [c.filter(ImageFilter.FIND_EDGES) for c in suave.split()]
            borde = ImageChops.lighter(ImageChops.lighter(bordes[0], bordes[1]), bordes[2])
            borde = ImageChops.lighter(borde, alfa.filter(ImageFilter.FIND_EDGES))
            linea = borde.point(lambda v: 255 if v > 38 else 0)
            # El filtro marca un borde falso en el marco de la imagen: se borra
            marco = Image.new('L', linea.size, 0)
            marco.paste(255, (2, 2, linea.width - 2, linea.height - 2))
            linea = ImageChops.multiply(linea, marco).filter(ImageFilter.MaxFilter(3))
            # Los trazos oscuros y delgados del dibujo (contornos, letras) quedan llenos, no huecos;
            # las zonas oscuras grandes (cabello, pantalón) quedan en blanco para pintarlas
            oscuro = ImageOps.grayscale(fondo).point(lambda v: 255 if v < 90 else 0)
            grande = oscuro.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(9))
            linea = ImageChops.lighter(linea, ImageChops.subtract(oscuro, grande))
            # Por dentro de la figura, blanco para pintar; por fuera, transparente
            salida = Image.merge('LA', (ImageOps.invert(linea), ImageChops.lighter(alfa, linea)))
        out = io.BytesIO()
        salida.save(out, 'PNG', optimize=True)
        return out.getvalue()
    except Exception:
        return datos


@contextmanager
def imagenes_en_disco(doc, encabezado=None, tinta=''):
    """Escribe en una carpeta temporal las imágenes del documento (y el logo del docente) para que
    WeasyPrint las lea del disco y no tenga que pedirlas por internet. Devuelve {id: ruta}.
    Con tinta ('gris' o 'colorear') las imágenes salen sin color (ver tinta_imagen)."""
    usadas = B.imagenes_usadas(doc.contenido)
    with tempfile.TemporaryDirectory(prefix='material-') as carpeta:
        rutas = {}
        for img in Imagen.objects.filter(pk__in=usadas, propietario_id__in=doc.equipo_ids()):
            datos = _leer(img.archivo)
            if datos:
                sufijo = '.png' if tinta else (Path(img.archivo.name).suffix or '.jpg')
                ruta = Path(carpeta) / f'{img.pk}{sufijo}'
                ruta.write_bytes(tinta_imagen(datos, tinta))
                rutas[img.pk] = ruta
        for campo in ('logo', 'logo2'):
            archivo = getattr(encabezado, campo, None) if encabezado is not None else None
            if archivo:
                datos = _leer(archivo)
                if datos:
                    ruta = Path(carpeta) / f'{campo}{".png" if tinta else (Path(archivo.name).suffix or ".png")}'
                    ruta.write_bytes(tinta_imagen(datos, tinta, contorno=False))
                    rutas[campo] = ruta
        yield rutas


def _encabezado_docente_docx(w, e):
    """El encabezado del docente en Word: logos a la izquierda, a la derecha o arriba, y sus líneas."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt
    alinear = {'izquierda': WD_ALIGN_PARAGRAPH.LEFT, 'derecha': WD_ALIGN_PARAGRAPH.RIGHT}.get(e.alinear, WD_ALIGN_PARAGRAPH.CENTER)
    logos = [(campo, getattr(e, f'{campo}_pos')) for campo in ('logo', 'logo2') if getattr(e, campo)]
    lados = any(pos != 'arriba' for _, pos in logos)
    t = w.add_table(rows=1, cols=3 if lados else 1)
    centro = t.rows[0].cells[1 if lados else 0]

    def poner(celda, campo, nuevo=False):
        datos = _leer(getattr(e, campo))
        if not datos:
            return
        p = celda.add_paragraph() if nuevo else celda.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        try:
            p.add_run().add_picture(io.BytesIO(datos), height=Cm(1.8))
        except Exception:
            pass
    arriba = [c for c, pos in logos if pos == 'arriba']
    for i, campo in enumerate(arriba):
        poner(centro, campo, nuevo=i > 0)
    for campo, pos in logos:
        if pos in ('izquierda', 'derecha'):
            celda = t.rows[0].cells[0 if pos == 'izquierda' else 2]
            poner(celda, campo, nuevo=bool(celda.paragraphs[0].runs))
    for i, f in enumerate(e.filas):
        p = centro.paragraphs[0] if i == 0 and not arriba else centro.add_paragraph()
        p.alignment = alinear
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(f['texto'])
        r.bold = bool(f.get('negrilla'))
        r.font.size = Pt(f['pt'])
    if lados:
        for i, ancho in enumerate((Cm(3), Cm(13), Cm(3))):
            t.rows[0].cells[i].width = ancho


def _pie_docx(sec, e, marca=False):
    """El pie de página del docente en Word (sus líneas, el número de página y, en Gratis, «Hecho con mcolegio»)."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt
    pie = e.pie
    lineas = list(pie['lineas']) + (['Hecho con mcolegio · mcolegio.com.co'] if marca else [])
    if not lineas and not pie['numero']:
        return
    alinear = {'izquierda': WD_ALIGN_PARAGRAPH.LEFT, 'derecha': WD_ALIGN_PARAGRAPH.RIGHT}.get(pie['alinear'], WD_ALIGN_PARAGRAPH.CENTER)
    pf = sec.footer
    primero = True
    for texto in lineas:
        p = pf.paragraphs[0] if primero else pf.add_paragraph()
        primero = False
        p.alignment = alinear
        r = p.add_run(texto)
        r.font.size = Pt(8)
    if pie['numero']:
        p = pf.paragraphs[0] if primero else pf.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r = p.add_run('Página ')
        r.font.size = Pt(8)
        run = p.add_run()
        for tipo, texto in (('begin', None), (None, 'PAGE'), ('end', None)):
            if tipo:
                f = OxmlElement('w:fldChar'); f.set(qn('w:fldCharType'), tipo); run._r.append(f)
            else:
                it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = texto; run._r.append(it)
        run.font.size = Pt(8)


def _numerar(bloques):
    """Numera las preguntas y pone a cada contexto su rango: «Responde las preguntas 5 a 7»."""
    n = 0
    for b in bloques:
        if b['tipo'] == 'pregunta' and b.get('modo') != 'hoja':     # las hojas sobre un PDF no llevan número
            n += 1
            b['numero'] = n
    for i, b in enumerate(bloques):
        if b['tipo'] != 'contexto':
            continue
        numeros = []
        for siguiente in bloques[i + 1:]:
            if siguiente['tipo'] in ('contexto', 'seccion') or (b['cubre'] and len(numeros) >= b['cubre']):
                break
            if siguiente['tipo'] == 'pregunta' and siguiente.get('numero'):
                numeros.append(siguiente['numero'])
        b['desde'], b['hasta'] = (numeros[0], numeros[-1]) if numeros else (None, None)
    return bloques, n


def _css(texto):
    """Texto seguro para ir dentro de un content: "..." de CSS."""
    return re.sub(r'["\\<>\n\r{}]', '', str(texto or ''))


def _opciones_en_columnas(w, textos, n):
    """Opciones en una tabla sin bordes de n columnas (Word no tiene «inline-block»)."""
    from docx.shared import Pt
    filas = -(-len(textos) // n)
    t = w.add_table(rows=filas, cols=n)
    for i, x in enumerate(textos):
        celda = t.cell(i // n, i % n)
        celda.text = x
        for p in celda.paragraphs:
            p.paragraph_format.space_after = Pt(1)
    return t


def _preparar_pregunta(b, modo):
    """Lo que necesita la plantilla para imprimir cada tipo de pregunta."""
    from . import calificar as C
    m = b['modo']
    b['correcta_texto'] = C.respuesta_correcta_texto(b)
    if m in ('unica', 'varias'):
        b['disposicion'] = B.disposicion_opciones(b['opciones'], modo, b.get('columnas_op') or 0)
        b['n_cols'] = B.columnas_opciones(b['opciones'], b.get('columnas_op') or 0)
        b['ancho_op'] = f'{100 / b["n_cols"] - 1.5:.2f}%' if b['n_cols'] > 1 else ''
        correctas = {b.get('correcta')} if m == 'unica' else set(b.get('correctas') or [])
        b['letras'] = [(l, o, i in correctas) for i, (l, o) in enumerate(zip('ABCDEF', b['opciones']))]
    elif m == 'completar':
        partes, respuestas = B.huecos(b.get('texto'))
        b['trozos'] = [(p, respuestas[i][0] if i < len(respuestas) and respuestas[i] else None)
                       for i, p in enumerate(partes)]
    elif m == 'emparejar':
        derecha = C.mezclar(b['pares'], b['id'])
        b['izquierda'] = [(i + 1, p[0]) for i, p in enumerate(b['pares'])]
        b['derecha'] = [('abcdefghijkl'[k], b['pares'][j][1], j + 1) for k, j in enumerate(derecha)]
    elif m == 'ordenar':
        orden = C.mezclar(b['elementos'], b['id'])
        b['desordenados'] = [(b['elementos'][j], j + 1) for j in orden]
    elif m == 'clasificar':
        elementos = C.elementos_clasificar(b)
        orden = C.mezclar(elementos, b['id'])
        b['banco'] = [elementos[j][0] for j in orden]
    elif m == 'hoja':
        b['campos'] = [dict(c, respuesta=C.texto_campo(c), css=posicion(c)) for c in b.get('campos') or []]
    elif m == 'senalar':
        b['zonas'] = [dict(z, css=posicion(z)) for z in b.get('zonas') or []]
    elif m == 'sopa':
        from . import juegos
        marcadas = {cel for u in b.get('ubicaciones') or [] for cel in juegos.celdas_de(u)}
        b['cuadricula'] = [[(letra, (f, c) in marcadas) for c, letra in enumerate(fila)]
                           for f, fila in enumerate(b.get('filas') or [])]
        b['lista_palabras'] = [u['palabra'] for u in b.get('ubicaciones') or []]
    elif m == 'crucigrama':
        from . import juegos
        b['tablero'] = juegos.tablero_crucigrama(b)
        b['tablero_lleno'] = juegos.tablero_crucigrama(b, mostrar=True)
        b['horizontales'] = [p for p in b.get('palabras') or [] if p['dir'] == 'h']
        b['verticales'] = [p for p in b.get('palabras') or [] if p['dir'] == 'v']
    return b


def posicion(caja):
    """left/top/width/height en % sin la coma decimal del español (las plantillas localizan los números)."""
    return ';'.join(f'{k}:{float(caja[c]):.1f}%' for k, c in (('left', 'x'), ('top', 'y'), ('width', 'w'), ('height', 'h')))


def anotar(ruta, zonas=(), campos=()):
    """La imagen con las zonas de «señalar» o las respuestas de la hoja dibujadas encima (para el Word
    del docente). Devuelve bytes PNG o None."""
    from PIL import Image, ImageDraw
    try:
        im = Image.open(ruta).convert('RGB')
    except Exception:
        return None
    d = ImageDraw.Draw(im)
    ancho, alto = im.size
    verde = (25, 135, 84)
    grosor = max(2, ancho // 300)

    def caja(z):
        return (z['x'] * ancho / 100, z['y'] * alto / 100, (z['x'] + z['w']) * ancho / 100, (z['y'] + z['h']) * alto / 100)
    for z in zonas:
        d.rectangle(caja(z), outline=verde, width=grosor * 2)
    for c in campos:
        x0, y0, x1, y1 = caja(c)
        d.rectangle((x0, y0, x1, y1), outline=verde, width=grosor)
        texto = c.get('respuesta') or ''
        if texto:
            d.text((x0 + 3, y0 + 2), texto.replace('✔', 'X'), fill=verde, font=_fuente(max(12, int((y1 - y0) * 0.6))))
    salida = io.BytesIO()
    im.save(salida, 'PNG')
    return salida.getvalue()


def _fuente(tamano):
    from PIL import ImageFont
    for nombre in ('DejaVuSans-Bold.ttf', 'Arial.ttf', 'LiberationSans-Bold.ttf'):
        try:
            return ImageFont.truetype(nombre, tamano)
        except Exception:
            continue
    try:
        return ImageFont.load_default(size=tamano)
    except TypeError:
        return ImageFont.load_default()


def _css_celda(e):
    """El estilo de una celda (ya validado en bloques.limpiar): relleno y color de letra."""
    if not e:
        return ''
    return ';'.join(x for x in (e.get('f') and f'background:{e["f"]}', e.get('c') and f'color:{e["c"]}') if x)


def contexto(doc, modo=None, docente='', respuestas=False):
    contenido = B.limpiar(doc.contenido, B.imagenes_usadas(doc.contenido))
    opciones = contenido['opciones']
    modo = modo if modo in MODOS else opciones['modo']
    m = MODOS[modo]
    bloques, total = _numerar([dict(b) for b in contenido['bloques']])
    for b in bloques:
        if b['tipo'] == 'tabla':
            est = b.get('estilos') or {}
            b['filas_estilo'] = [[(c, _css_celda(est.get(f'{i}-{j}'))) for j, c in enumerate(fila)] for i, fila in enumerate(b['filas'])]
    hoja = opciones.get('papel') or B.papel(None)
    ancho_util = hoja['ancho_mm'] - 2 * m['margen']
    for b in bloques:
        if b['tipo'] == 'pregunta':
            _preparar_pregunta(b, modo)
        elif b['tipo'] == 'imagen':
            b['clase_img'], b['css_caja'], b['css_img'] = B.css_imagen(b, ancho_util)
    if opciones.get('marcas_pdf', True) and contenido.get('anotaciones'):
        # Marcas a mano alzada: van sobre cada bloque, a la escala del ancho útil de la hoja (o de la columna)
        columnas = m['columnas'] or opciones['columnas']
        ancho_px = (ancho_util / columnas - (3 if columnas == 2 else 0)) * 96 / 25.4
        por_bloque = {}
        for a in contenido['anotaciones']:
            por_bloque.setdefault(a['b'], []).append(a)
        for b in bloques:
            b['anot'] = B.marcas_svg(por_bloque.get(b['id']), ancho_px)
    areas = [b['titulo'] for b in bloques if b['tipo'] == 'seccion' and b['titulo']]
    derecha = ' · '.join(x for x in (doc.grado and f'Grado {doc.grado}', opciones.get('sesion')) if x)
    return {'css_izquierda': _css(doc.titulo)[:70], 'css_derecha': _css(derecha)[:70],'respuestas': respuestas, 'total_preguntas': total, 'areas': areas,
            'cuadernillo': doc.tipo == 'cuadernillo',
        'doc': doc, 'bloques': bloques, 'opciones': opciones, 'modo': modo,
        'letra': max(8.5, opciones['letra'] + m['dif']), 'margen': m['margen'], 'interlineado': m['linea'],
        'columnas': m['columnas'] or opciones['columnas'], 'alto_imagen': m['img'], 'separacion': m['sep'],
        'docente': docente, 'fecha': timezone.localdate(), 'papel': hoja,
        'color': B.color_valido(opciones.get('color')), 'color_claro': B.mezclar(opciones.get('color'), .93),
        'color_medio': B.mezclar(opciones.get('color'), .86),
    }


def _html(request, doc, modo, docente, colegio, encabezado, rutas, respuestas=False, tinta=''):
    ctx = contexto(doc, modo, docente, respuestas)
    if tinta in ('gris', 'colorear'):
        # Sin color: títulos y franjas en negro, sin fondos de color (se ahorra tinta y se puede pintar)
        ctx.update(tinta=tinta, color='#111111', color_claro='#ffffff', color_medio='#f1f1f1' if tinta == 'gris' else '#ffffff')
    from salon_digital.limites import marca_pdf
    pie_lineas = encabezado.pie['lineas'] if encabezado is not None and colegio is None else []
    ctx.update({'colegio': colegio, 'encabezado': encabezado, 'marca': marca_pdf(doc), 'pie_lineas': pie_lineas,
                'rutas': {k: v.as_uri() for k, v in rutas.items()}})
    return render_to_string('materiales/documento_pdf.html', ctx, request=request)


def pdf(request, doc, colegio=None, encabezado=None, docente='', modo=None, respuestas=False, tinta=''):
    from weasyprint import HTML
    tinta = tinta if tinta in TINTAS else ''
    with imagenes_en_disco(doc, encabezado, tinta) as rutas:
        html = _html(request, doc, modo, docente, colegio, encabezado, rutas, respuestas, tinta)
        return escribir_pdf(HTML(string=html, base_url=request.build_absolute_uri('/')))


def escribir_pdf(documento):
    """write_pdf a prueba de emojis: algunos emojis nuevos (🖼, 🫶…) hacen fallar el recorte de fuentes de
    fontTools («expected 0 <= int <= 122»); en ese caso se insertan las fuentes completas."""
    try:
        return documento.write_pdf()
    except ValueError as e:
        if 'expected 0 <= int <= 122' not in str(e):
            raise
        return documento.write_pdf(full_fonts=True)


def paginas(request, doc, colegio=None, encabezado=None, docente=''):
    """Cuántas páginas sale el documento en cada modo, para mostrar cuánto papel se ahorra."""
    from weasyprint import HTML
    salida = {}
    with imagenes_en_disco(doc, encabezado) as rutas:
        for modo in MODOS:
            html = _html(request, doc, modo, docente, colegio, encabezado, rutas)
            salida[modo] = len(HTML(string=html, base_url=request.build_absolute_uri('/')).render().pages)
    return salida


# ---------------------------------------------------------------------------
# Word
# ---------------------------------------------------------------------------
class _Parrafo(list):
    """Los trozos de un párrafo y su alineación ('left', 'center', 'right', 'justify' o '')."""
    alinear = ''


class _Trozos(HTMLParser):
    """Convierte el HTML limpio en párrafos de trozos con su formato: [[(texto, {'b','i'...}), ...], ...]."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parrafos = [_Parrafo()]
        self.formato = []
        self.alineaciones = []      # pila de la alineación de los <p>/<li> abiertos
        self.vinieta = []
        self.colores = []          # pila de los <span style>: [('c:#…', 'f:#…'), …]

    def _nuevo(self):
        if self.parrafos[-1]:
            self.parrafos.append(_Parrafo())
        self.parrafos[-1].alinear = self.alineaciones[-1] if self.alineaciones else ''

    def handle_starttag(self, tag, attrs):
        from .bloques import _alineacion, _estilo_span, fuente, tamano_pt
        if tag in ('p', 'li'):
            self.alineaciones.append(_alineacion(attrs))
        if tag in ('p', 'br'):
            self._nuevo()
        elif tag == 'li':
            self._nuevo()
            self.parrafos[-1].append(('• ', frozenset()))
        elif tag in ('b', 'i', 'u', 's', 'sub', 'sup'):
            self.formato.append(tag)
        elif tag == 'span':
            marcas = []
            for parte in _estilo_span(attrs).split(';'):
                if parte.startswith('color:'):
                    marcas.append('c:' + parte[6:])
                elif parte.startswith('background-color:'):
                    marcas.append('f:' + parte[17:])
                elif parte.startswith('font-family:'):
                    marcas.append('n:' + (fuente(parte[12:]) or 'Arial'))
                elif parte.startswith('font-size:'):
                    marcas.append('t:' + str(tamano_pt(parte[10:]) or 11))
                elif parte == 'text-decoration:line-through':
                    marcas.append('s')
            self.colores.append(tuple(marcas))

    def handle_endtag(self, tag):
        if tag in ('p', 'li'):
            if self.alineaciones:
                self.alineaciones.pop()
            self._nuevo()
        elif tag == 'span':
            if self.colores:
                self.colores.pop()
        elif tag in self.formato:
            self.formato.remove(tag)

    def handle_data(self, data):
        if data:
            self.parrafos[-1].append((data, frozenset(self.formato) | frozenset(m for grupo in self.colores for m in grupo)))


def _parrafos(html):
    p = _Trozos()
    p.feed(html or '')
    return [x for x in p.parrafos if any(t.strip() for t, _ in x)]


def _texto(parrafo, texto, tam=None):
    """Escribe un texto que puede traer ecuaciones \\( … \\): cada ecuación entra como imagen del tamaño de la letra."""
    return _escribir(parrafo, [(texto or '', frozenset())], tam)


def _parrafo(w, texto, tam=None):
    p = w.add_paragraph()
    _texto(p, texto, tam)
    return p


def _ecuacion(parrafo, tex, tam):
    from docx.shared import Pt
    from . import ecuaciones as E
    r = E.png(tex, tam or 11)
    if r is None:
        return parrafo.add_run(E.normalizar(tex))
    datos, alto = r
    run = parrafo.add_run()
    run.add_picture(io.BytesIO(datos), height=Pt(alto))
    return run


def _escribir(parrafo, trozos, tam=None):
    from . import ecuaciones as E
    alinear = getattr(trozos, 'alinear', '')
    if alinear:
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        parrafo.alignment = {'left': WD_ALIGN_PARAGRAPH.LEFT, 'center': WD_ALIGN_PARAGRAPH.CENTER,
                             'right': WD_ALIGN_PARAGRAPH.RIGHT, 'justify': WD_ALIGN_PARAGRAPH.JUSTIFY}[alinear]
    corridas = []
    for texto, f in trozos:
        for parte in E.partes(texto):
            if isinstance(parte, tuple):
                corridas.append(_ecuacion(parrafo, parte[1], tam))
            else:
                corridas.append(_run(parrafo, parte, f, tam))
    return corridas


def _run(parrafo, texto, f, tam):
    from docx.shared import Pt
    r = parrafo.add_run(texto)
    r.bold = 'b' in f or None
    r.italic = 'i' in f or None
    r.underline = 'u' in f or None
    if 's' in f:
        r.font.strike = True
    if 'sub' in f:
        r.font.subscript = True
    if 'sup' in f:
        r.font.superscript = True
    if tam:
        r.font.size = Pt(tam)
    for marca in sorted(x for x in f if x[:2] in ('n:', 't:')):      # tipo y tamaño de letra escogidos
        if marca.startswith('n:'):
            r.font.name = marca[2:]
        else:
            r.font.size = Pt(float(marca[2:]))
    for marca in sorted(x for x in f if x[:2] in ('c:', 'f:')):     # el último (el más interno) gana
        if marca.startswith('c:'):
            from docx.shared import RGBColor
            r.font.color.rgb = RGBColor.from_string(marca[3:].upper())
        else:
            _relleno_run(r, marca[3:].upper())
    return r


def _flotante(run, ajuste, alinear, x, y, opacidad=100):
    """Vuelve flotante la imagen recién puesta en el párrafo (como en Word): «cuadrado» = el texto la rodea a la
    izquierda o derecha; «detras» / «delante» = libre en (x, y) EMU desde el margen y el párrafo, detrás o encima del texto."""
    from docx.oxml import parse_xml
    from docx.oxml.ns import nsdecls, qn
    inline = run._r.find('.//' + qn('wp:inline'))
    if inline is None:
        return
    extent = inline.find(qn('wp:extent'))
    cx, cy = extent.get('cx'), extent.get('cy')
    if ajuste == 'cuadrado':
        # Pegada al margen de su lado (no se sale de la hoja) y arriba de su párrafo
        lado = 'right' if alinear == 'derecha' else 'left'
        pos = (f'<wp:positionH relativeFrom="margin"><wp:align>{lado}</wp:align></wp:positionH>'
               '<wp:positionV relativeFrom="paragraph"><wp:posOffset>0</wp:posOffset></wp:positionV>')
        envoltura, detras = '<wp:wrapSquare wrapText="bothSides"/>', '0'
    else:
        pos = (f'<wp:positionH relativeFrom="column"><wp:posOffset>{x}</wp:posOffset></wp:positionH>'
               f'<wp:positionV relativeFrom="paragraph"><wp:posOffset>{y}</wp:posOffset></wp:positionV>')
        envoltura, detras = '<wp:wrapNone/>', '1' if ajuste == 'detras' else '0'
    anchor = parse_xml(
        f'<wp:anchor {nsdecls("wp", "a", "pic", "r")} distT="0" distB="0" distL="114300" distR="114300" simplePos="0" '
        f'relativeHeight="{251658240 if detras == "1" else 251659264}" behindDoc="{detras}" locked="0" layoutInCell="1" allowOverlap="1">'
        f'<wp:simplePos x="0" y="0"/>{pos}<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>{envoltura}</wp:anchor>')
    for nombre in ('wp:docPr', 'wp:cNvGraphicFramePr', 'a:graphic'):
        hijo = inline.find(qn(nombre))
        if hijo is not None:
            anchor.append(hijo)
    if opacidad < 100:
        blip = anchor.find('.//' + qn('a:blip'))
        if blip is not None:
            blip.append(parse_xml(f'<a:alphaModFix {nsdecls("a")} amt="{int(opacidad * 1000)}"/>'))
    inline.getparent().replace(inline, anchor)


def _limpiar_flotantes(p):
    """Lo que sigue empieza debajo de las imágenes que van a un lado (en Word: salto que «limpia» el ajuste)."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    br = OxmlElement('w:br')
    br.set(qn('w:type'), 'textWrapping')
    br.set(qn('w:clear'), 'all')
    p.add_run()._r.append(br)


def _relleno_run(run, color):
    """Relleno (sombreado) detrás del texto de un trozo, como el resaltador de Word pero de cualquier color."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color)
    run._r.get_or_add_rPr().append(shd)


def _sombrear(celda, color):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    tc = celda._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color)
    tc.append(shd)


def _linea_respuesta(w, ctx):
    w.add_paragraph('_' * (45 if ctx['columnas'] == 2 else 90))


def _pregunta_docx(w, b, ctx, rutas, util, Cm, RGBColor):
    m = b['modo']
    if m in ('senalar', 'hoja'):
        if b.get('enunciado') or m == 'senalar':
            p = w.add_paragraph()
            if b.get('numero'):
                p.add_run(f'{b["numero"]}. ').bold = True
            _texto(p, b['enunciado'] or '')
        ruta = rutas.get(b.get('imagen'))
        if ruta:
            datos = None
            if ctx['respuestas']:
                datos = anotar(ruta, zonas=b.get('zonas') or [] if m == 'senalar' else [],
                               campos=b.get('campos') or [] if m == 'hoja' else [])
            ancho = int(util * (1 if m == 'hoja' else (b.get('ancho') or 70) / 100))
            try:
                from PIL import Image
                with Image.open(ruta) as im:
                    proporcion = im.size[1] / max(1, im.size[0])
                ancho = min(ancho, int(util * 1.25 / max(proporcion, 0.01)))     # que la página quepa en una hoja
            except Exception:
                pass
            try:
                w.add_paragraph().add_run().add_picture(io.BytesIO(datos) if datos else str(ruta), width=ancho)
            except Exception:
                pass
        return
    p = w.add_paragraph()
    r = p.add_run(f'{b["numero"]}. ')
    r.bold = True
    _texto(p, b['enunciado'])
    if b.get('imagen') in rutas:
        try:
            w.add_paragraph().add_run().add_picture(str(rutas[b['imagen']]), width=int(util * 0.4))
        except Exception:
            pass
    m = b['modo']
    marca = '○' if m == 'unica' else '□'
    if m in ('unica', 'varias'):
        textos = [f'{marca} {l}. {o}' for l, o, _ in b['letras']]
        if b['disposicion'] == 'fila':
            _parrafo(w, '     '.join(textos))
        elif b['disposicion'] == 'dos':
            for k in range(0, len(textos), 2):
                _parrafo(w, '\t'.join(textos[k:k + 2]))
        elif b['disposicion'] == 'cols':
            _opciones_en_columnas(w, textos, b['n_cols'])
        else:
            for x in textos:
                _parrafo(w, x).paragraph_format.left_indent = Cm(0.6)
    elif m == 'vf':
        w.add_paragraph('(   ) Verdadero     (   ) Falso')
    elif m == 'completar':
        _parrafo(w, ''.join(parte + ('__________' if resp is not None else '') for parte, resp in b['trozos']))
    elif m == 'numerica':
        w.add_paragraph('Respuesta: ______________ ' + (b.get('unidad') or ''))
    elif m == 'emparejar':
        tabla = w.add_table(rows=max(len(b['izquierda']), len(b['derecha'])), cols=2)
        for i, (n, texto) in enumerate(b['izquierda']):
            tabla.cell(i, 0).text = f'{n}. {texto}   •'
        for i, (letra, texto, _) in enumerate(b['derecha']):
            tabla.cell(i, 1).text = f'•   {letra}) {texto}'
    elif m == 'ordenar':
        for texto, _ in b['desordenados']:
            w.add_paragraph(f'[   ] {texto}')
    elif m == 'clasificar':
        w.add_paragraph('Palabras: ' + ' · '.join(b['banco']))
        grupos = b.get('grupos') or []
        if grupos:
            tabla = w.add_table(rows=2, cols=len(grupos))
            tabla.style = 'Table Grid'
            for j, g in enumerate(grupos):
                tabla.cell(0, j).text = g['nombre']
                tabla.cell(1, j).text = '\n\n\n'
    elif m == 'sopa':
        filas = b.get('cuadricula') or []
        if filas:
            tabla = w.add_table(rows=len(filas), cols=len(filas[0]))
            tabla.style = 'Table Grid'
            for f, fila in enumerate(filas):
                for c, (letra, en) in enumerate(fila):
                    celda = tabla.cell(f, c)
                    celda.text = letra
                    if ctx['respuestas'] and en:
                        _sombrear(celda, 'CDEFD9')
            w.add_paragraph('Palabras: ' + ' · '.join(b['lista_palabras']))
    elif m == 'crucigrama':
        tablero = b['tablero_lleno'] if ctx['respuestas'] else b['tablero']
        if tablero:
            tabla = w.add_table(rows=len(tablero), cols=len(tablero[0]))
            tabla.style = 'Table Grid'
            for f, fila in enumerate(tablero):
                for c, celda_d in enumerate(fila):
                    celda = tabla.cell(f, c)
                    if celda_d is None:
                        _sombrear(celda, '333333')
                    else:
                        celda.text = f"{celda_d['n']} {celda_d['letra']}".strip() if ctx['respuestas'] else str(celda_d['n'])
            for titulo, lista in (('Horizontales', b['horizontales']), ('Verticales', b['verticales'])):
                if lista:
                    w.add_paragraph().add_run(titulo).bold = True
                    for p in lista:
                        w.add_paragraph(f"{p['numero']}. {p['pista']}")
    elif m == 'archivo':
        w.add_paragraph('(Respuesta con ' + {'foto': 'una foto', 'audio': 'un audio'}.get(b.get('archivo'), 'una foto o un audio')
                        + ': se envía en el aula virtual)').runs[0].italic = True
    for _ in range(b['lineas'] if m in ('abierta', 'corta') or b['lineas'] else 0):
        _linea_respuesta(w, ctx)
    if m == 'corta' and not b['lineas']:
        _linea_respuesta(w, ctx)
    if ctx['respuestas'] and b.get('correcta_texto'):
        q = w.add_paragraph()
        rr = q.add_run('Respuesta: ' + b['correcta_texto'])
        rr.italic = True
        rr.font.color.rgb = RGBColor(0x19, 0x87, 0x54)


def docx(doc, colegio=None, encabezado=None, docente='', modo=None, respuestas=False):
    from docx import Document
    from docx.enum.section import WD_SECTION
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    ctx = contexto(doc, modo, docente, respuestas)
    letra = ctx['letra']
    w = Document()
    estilo = w.styles['Normal']
    estilo.font.name = 'Arial'
    estilo.font.size = Pt(letra)
    estilo.paragraph_format.space_after = Pt(2 if ctx['modo'] != 'normal' else 4)
    sec = w.sections[0]
    sec.page_width, sec.page_height = Cm(ctx['papel']['ancho_mm'] / 10), Cm(ctx['papel']['alto_mm'] / 10)
    margen = Cm(ctx['margen'] / 10)
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = margen
    util = sec.page_width - 2 * margen

    # Encabezado
    if colegio is not None:
        from puntoexacto.cuadernillo import encabezado_docx
        encabezado_docx(w, colegio, util)
    elif encabezado is not None and encabezado.tiene_algo:
        _encabezado_docente_docx(w, encabezado)
    if encabezado is not None and colegio is None:
        from salon_digital.limites import marca_pdf
        _pie_docx(sec, encabezado, marca=marca_pdf(doc))

    o = ctx['opciones']
    if ctx['cuadernillo'] and o['portada']:
        for texto, tam, negrilla in ((doc.titulo, 28, True), (doc.grado and f'Grado {doc.grado}', 22, True),
                                     (o['sesion'] and f'Cuadernillo de la {o["sesion"]}', 16, True),
                                     (' y '.join(ctx['areas']) if ctx['areas'] else (doc.asignatura or doc.area), 15, True),
                                     (' · '.join(x for x in (f'{ctx["total_preguntas"]} preguntas', o['duracion']) if x), 13, False),
                                     (o['horario'], 13, True)):
            if texto:
                p = w.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(texto)
                r.bold = negrilla
                r.font.size = Pt(tam)
        if o['aviso']:
            tabla = w.add_table(rows=1, cols=1)
            tabla.style = 'Table Grid'
            tabla.cell(0, 0).text = o['aviso']
        w.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    if ctx['cuadernillo']:
        pie = sec.footer.paragraphs[0]
        pie.text = 'Material de uso institucional · No escribas en este cuadernillo'
    titulo = w.add_paragraph()
    titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = titulo.add_run(doc.titulo)
    r.bold = True
    r.font.size = Pt(letra + 3)
    if ctx['opciones']['datos']:
        datos = [x for x in (doc.asignatura or doc.area, doc.grado and f'Grado {doc.grado}', doc.periodo, docente and f'Docente: {docente}') if x]
        if datos:
            p = w.add_paragraph(' · '.join(datos))
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if ctx['opciones']['nombre_estudiante']:
        w.add_paragraph('Nombre: ______________________________________   Curso: ________   Fecha: ____________')

    if ctx['columnas'] == 2:
        nueva = w.add_section(WD_SECTION.CONTINUOUS)
        cols = nueva._sectPr.xpath('./w:cols')
        col = cols[0] if cols else OxmlElement('w:cols')
        col.set(qn('w:num'), '2')
        col.set(qn('w:space'), '400')
        if not cols:
            nueva._sectPr.append(col)

    with imagenes_en_disco(doc) as rutas:
        flotante = False            # hay una imagen a un lado que el texto todavía puede estar rodeando
        for b in ctx['bloques']:
            t = b['tipo']
            # Una sección, un título u otra imagen (no libre) empiezan debajo de la imagen que va a un lado
            if flotante and (t in ('titulo', 'seccion') or (t == 'imagen' and (b.get('ajuste') or 'linea') in ('linea', 'cuadrado'))):
                flotante = False
                _limpiar_flotantes(w.add_paragraph())
            if t == 'titulo':
                p = w.add_paragraph()
                r = p.add_run(b['texto'])
                r.bold = True
                r.font.size = Pt(letra + (3 if b['nivel'] == 1 else 1.5))
            elif t == 'seccion':
                p = w.add_paragraph()
                r = p.add_run(b['titulo'])
                r.bold = True
                r.font.color.rgb = RGBColor.from_string(ctx["color"][1:].upper())
                r.font.size = Pt(letra + 1.5)
                if b['indicacion']:
                    q = w.add_paragraph()
                    rr = q.add_run(b['indicacion'])
                    rr.italic = True
            elif t == 'texto':
                for trozos in _parrafos(b['html']):
                    _escribir(w.add_paragraph(), trozos)
            elif t == 'imagen' and b['imagen'] in rutas:
                p = w.add_paragraph()
                alinear = {'izquierda': WD_ALIGN_PARAGRAPH.LEFT, 'derecha': WD_ALIGN_PARAGRAPH.RIGHT}.get(b.get('alinear'), WD_ALIGN_PARAGRAPH.CENTER)
                p.alignment = alinear
                ajuste = b.get('ajuste') or 'linea'
                if ajuste == 'cuadrado':
                    flotante = True
                try:
                    ancho = util * b['ancho'] / 100 / (2 if ctx['columnas'] == 2 else 1)
                    run = p.add_run()
                    run.add_picture(str(rutas[b['imagen']]), width=int(ancho))
                    if ajuste != 'linea':
                        _flotante(run, ajuste, b.get('alinear') or 'centro', int(util * (b.get('x') or 0) / 100),
                                  int(util * (b.get('y') or 0) / 100), (b.get('opacidad') or 100) if ajuste in ('detras', 'delante') else 100)
                except Exception:
                    pass
                if b['pie'] and ajuste in ('linea', 'cuadrado'):
                    q = w.add_paragraph(b['pie'])
                    q.alignment = alinear
            elif t == 'tabla':
                tabla = w.add_table(rows=len(b['filas']), cols=len(b['filas'][0]))
                tabla.style = 'Table Grid'
                for i, fila in enumerate(b['filas']):
                    for j, valor in enumerate(fila):
                        celda = tabla.cell(i, j)
                        _texto(celda.paragraphs[0], valor)
                        e = (b.get('estilos') or {}).get(f'{i}-{j}') or {}
                        if i == 0 and b['encabezado']:
                            for r in celda.paragraphs[0].runs:
                                r.bold = True
                            if not e.get('f'):
                                _sombrear(celda, 'E8EEF9')
                        if e.get('f'):
                            _sombrear(celda, e['f'][1:].upper())
                        if e.get('c'):
                            for r in celda.paragraphs[0].runs:
                                r.font.color.rgb = RGBColor.from_string(e['c'][1:].upper())
                w.add_paragraph()
            elif t == 'recuadro':
                tabla = w.add_table(rows=1, cols=1)
                tabla.style = 'Table Grid'
                celda = tabla.cell(0, 0)
                _sombrear(celda, {'recuerda': 'FFF6DF', 'reto': 'FDECEE', 'vocabulario': 'E6F4EA'}.get(b['estilo'], 'EEF2F8'))
                r = celda.paragraphs[0].add_run(b['titulo'])
                r.bold = True
                for trozos in _parrafos(b['html']):
                    _escribir(celda.add_paragraph(), trozos)
                w.add_paragraph()
            elif t == 'lineas':
                for _ in range(b['n']):
                    w.add_paragraph('_' * (45 if ctx['columnas'] == 2 else 90))
            elif t == 'contexto':
                if b.get('desde'):
                    rango = (f'Responde las preguntas {b["desde"]} a {b["hasta"]}' if b['hasta'] != b['desde']
                             else f'Responde la pregunta {b["desde"]}')
                    p = w.add_paragraph()
                    r = p.add_run(rango + ' de acuerdo con la siguiente información.')
                    r.bold = True
                    r.font.color.rgb = RGBColor.from_string(ctx["color"][1:].upper())
                if b['titulo']:
                    p = w.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.add_run(b['titulo']).bold = True
                if b.get('imagen') in rutas:
                    p = w.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    try:
                        ancho = util * b['ancho'] / 100 / (2 if ctx['columnas'] == 2 else 1)
                        p.add_run().add_picture(str(rutas[b['imagen']]), width=int(ancho))
                    except Exception:
                        pass
                for trozos in _parrafos(b['html']):
                    _escribir(w.add_paragraph(), trozos)
            elif t == 'pregunta':
                _pregunta_docx(w, b, ctx, rutas, util, Cm, RGBColor)
            elif t == 'separador':
                w.add_paragraph('—' * 30).alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif t == 'salto':
                w.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        if ctx['cuadernillo']:
            tabla = w.add_table(rows=1, cols=1)
            tabla.style = 'Table Grid'
            celda = tabla.cell(0, 0)
            _sombrear(celda, ctx['color'][1:].upper())
            r = celda.paragraphs[0].add_run(o['fin'] or 'FIN. Revisa que hayas marcado todas las respuestas en la hoja de respuestas.')
            r.bold = True
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    salida = io.BytesIO()
    w.save(salida)
    return salida.getvalue()


def nombre_archivo(doc, ext):
    base = re.sub(r'[^\w\s-]', '', doc.titulo).strip()[:60] or 'material'
    return f'{base}.{ext}'
