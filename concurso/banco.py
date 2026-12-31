"""Banco de preguntas del concurso: carga de las preguntas base, plantilla de Excel e importación."""
import io
import json
import re
from pathlib import Path

from .models import COMPONENTES, RUTAS, Pregunta

BASE = Path(__file__).resolve().parent / 'datos' / 'preguntas_base.json'
COLUMNAS = ['Rutas', 'Componente', 'Tema', 'Contexto', 'Enunciado', 'A', 'B', 'C', 'D', 'Correcta', 'Explicación', 'Dificultad',
            'Pista 1', 'Pista 2', 'Pista 3', 'Por qué A', 'Por qué B', 'Por qué C', 'Por qué D']
# Banco ampliado (lotes nuevos con pistas, explicación por opción y nivel experto).
AMPLIACION = BASE.parent / 'preguntas_ampliacion.json'
# Unidad «Saberes de orientación escolar» del docente orientador (preguntas propias).
ORIENTACION = BASE.parent / 'preguntas_orientacion.json'
LENGUAJE = BASE.parent / 'preguntas_lenguaje.json'
PREESCOLAR = BASE.parent / 'preguntas_preescolar.json'
PRIMARIA = BASE.parent / 'preguntas_primaria.json'
INGLES = BASE.parent / 'preguntas_ingles.json'
NATURALES = BASE.parent / 'preguntas_naturales.json'
FISICA = BASE.parent / 'preguntas_fisica.json'
QUIMICA = BASE.parent / 'preguntas_quimica.json'
SOCIALES = BASE.parent / 'preguntas_sociales.json'
FILOSOFIA = BASE.parent / 'preguntas_filosofia.json'
ECONOMIA = BASE.parent / 'preguntas_economia.json'
DEPORTE = BASE.parent / 'preguntas_deporte.json'
ARTISTICA = BASE.parent / 'preguntas_artistica.json'
TECNOLOGIA = BASE.parent / 'preguntas_tecnologia.json'
ETICA = BASE.parent / 'preguntas_etica.json'
RELIGION = BASE.parent / 'preguntas_religion.json'
# Unidades comunes a todos los cursos (básicas, lectura crítica, juicio situacional y convivencia): segundo lote.
COMUNES = BASE.parent / 'preguntas_comunes.json'
# Unidades propias de cada área: segundo lote (primaria, preescolar, lenguaje, inglés, naturales y sociales).
AREAS_2 = BASE.parent / 'preguntas_areas_2.json'
# Tercer lote: física, química, filosofía, economía, educación física, artística, tecnología, ética, religión y orientación.
AREAS_3 = BASE.parent / 'preguntas_areas_3.json'
# Saberes pedagógicos: segundo lote (modelos, cooperativo, motivación, familias, convivencia en el aula, TIC…).
PEDAGOGICA_2 = BASE.parent / 'preguntas_pedagogica_2.json'
# Cuarto lote: los temas generales con menos preguntas (normas, convivencia, gestión, matemáticas, pedagogía).
BANCO_4 = BASE.parent / 'preguntas_banco_4.json'
# Quinto lote: cuatro preguntas más de didáctica y evaluación en cada unidad por área y en orientación.
BANCO_5 = BASE.parent / 'preguntas_banco_5.json'
# Sexto lote: dos preguntas más en dos temas de cada unidad por área y de orientación.
BANCO_6 = BASE.parent / 'preguntas_banco_6.json'


def separar_por_que(explicacion, opciones):
    """Las preguntas de estudio traen «Por qué no las otras:» dentro de la explicación, con una línea por opción
    («- «texto de la opción»: razón»). Devuelve (explicación sin esa parte, [razón A, B, C, D]) o (explicación, [])."""
    ex = explicacion or ''
    m = re.search(r'\n*Por qué no las otras:\s*\n', ex)
    if not m:
        return ex, []
    cab, resto, fuente = ex[:m.start()].strip(), ex[m.end():], ''
    mf = re.search(r'\n\s*\n(Fuente:.*)$', resto, re.S)
    if mf:
        fuente, resto = mf.group(1).strip(), resto[:mf.start()]
    pq = [''] * 4
    for txt, razon in re.findall(r'^- «(.+?)»: (.+)$', resto, re.M):
        txt = txt.strip()
        idx = [i for i, o in enumerate(opciones) if o.strip() == txt or (txt.endswith('…') and o.strip().startswith(txt[:-1].rstrip()))]
        if len(idx) != 1:
            return ex, []
        pq[idx[0]] = razon.strip()
    if not any(pq):
        return ex, []
    return cab + ('\n\n' + fuente if fuente else ''), pq


GUIAS_BASE = BASE.parent / 'guias_base.json'


def cargar_guias(modelo=None, actualizar=False, solo=None, archivo=None):
    """Agrega las guías base que falten (por su clave). Con actualizar=True también reescribe las guías base que ya
    existen con el texto del archivo (se pierden los cambios hechos a mano en esas guías)."""
    if modelo is None:
        from .models import Guia as modelo
    datos = json.loads((archivo or GUIAS_BASE).read_text(encoding='utf-8'))
    existentes = {g.clave: g for g in modelo.objects.exclude(clave=None)}
    nuevas = 0
    for i, g in enumerate(datos):
        campos = dict(rutas=' '.join(g.get('rutas', [])), seccion=g['seccion'], tema=g.get('tema', ''),
                      titulo=g['titulo'], resumen=g.get('resumen', ''), contenido=g['contenido'], orden=g.get('orden', i))
        if solo and g['clave'] not in solo:
            continue
        if g['clave'] in existentes:
            if actualizar:
                modelo.objects.filter(pk=existentes[g['clave']].pk).update(**campos)
            continue
        modelo.objects.create(clave=g['clave'], **campos)
        nuevas += 1
    return nuevas


DOCS_BASE = BASE.parent / 'documentos_base.json'
# Preguntas y fichas de los planes de estudio diarios (matemáticas y coordinador), con su explicación por opción.
ESTUDIO_PREGUNTAS = BASE.parent / 'preguntas_estudio.json'
ESTUDIO_GUIAS = BASE.parent / 'guias_estudio.json'


def cargar_documentos(modelo=None):
    """Agrega los documentos base (enlaces oficiales con su explicación) que falten, por su clave."""
    import datetime
    if modelo is None:
        from .models import Documento as modelo
    existentes = set(modelo.objects.exclude(clave=None).values_list('clave', flat=True))
    n = 0
    for d in json.loads(DOCS_BASE.read_text(encoding='utf-8')):
        if d['clave'] in existentes:
            continue
        modelo.objects.create(clave=d['clave'], titulo=d['titulo'], categoria=d['categoria'], rutas=' '.join(d.get('rutas', [])),
                              explicacion=d['explicacion'], enlace=d.get('enlace', ''), orden=d.get('orden', 50),
                              fecha=datetime.date.fromisoformat(d['fecha']) if d.get('fecha') else None)
        n += 1
    return n


def cargar_base(modelo=Pregunta, archivo=None):
    """Agrega las preguntas base que falten (por su clave). No toca las que ya existen ni las editadas."""
    datos = json.loads((archivo or BASE).read_text(encoding='utf-8'))
    existentes = set(modelo.objects.exclude(clave=None).values_list('clave', flat=True))
    # Las migraciones viejas usan el modelo de su época, sin pistas ni explicación por opción.
    nuevo = {f.name for f in modelo._meta.get_fields()} >= {'por_que', 'pistas'}
    nuevas = []
    for p in datos:
        if p['clave'] in existentes:
            continue
        o = p['opciones']
        ex, extra = p.get('explicacion', ''), {}
        if nuevo:
            pq = p.get('por_que') or []
            if not pq:
                ex, pq = separar_por_que(ex, o)
            extra = {'por_que': pq, 'pistas': '\n'.join(p.get('pistas') or [])}
        nuevas.append(modelo(clave=p['clave'], rutas=' '.join(p['rutas']), componente=p['componente'], tema=p['tema'],
                             contexto=p.get('contexto', ''), enunciado=p['enunciado'], opcion_a=o[0], opcion_b=o[1],
                             opcion_c=o[2], opcion_d=o[3], correcta='ABCD'[p['correcta']],
                             explicacion=ex, dificultad=p.get('dificultad', 2), **extra))
    modelo.objects.bulk_create(nuevas)
    return len(nuevas)


def cargar_todo(modelo=Pregunta):
    """Todas las preguntas que trae la plataforma (base, planes de estudio, banco ampliado y unidades por cargo) que falten."""
    return sum(cargar_base(modelo, archivo=a) for a in (BASE, ESTUDIO_PREGUNTAS, AMPLIACION, ORIENTACION, LENGUAJE,
                                                         PREESCOLAR, PRIMARIA, INGLES, NATURALES, FISICA,
                                                         QUIMICA, SOCIALES, FILOSOFIA, ECONOMIA, DEPORTE, ARTISTICA, TECNOLOGIA,
                                                         ETICA, RELIGION, COMUNES, AREAS_2, AREAS_3, PEDAGOGICA_2,
                                                         BANCO_4, BANCO_5, BANCO_6)
               if a.exists())


def _codigo(valor, opciones):
    """Acepta el código ('gestion') o el nombre ('Gestión escolar'), sin importar mayúsculas."""
    v = str(valor or '').strip().lower()
    for k, nombre in opciones.items():
        if v in (k, nombre.lower()):
            return k
    return None


def plantilla_excel():
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = Workbook()
    ws = wb.active
    ws.title = 'Preguntas'
    ws.append(COLUMNAS)
    ws.append(['matematicas', 'disciplinar', 'Geometría', '', '¿Cuánto suman los ángulos interiores de un triángulo?',
               '90°', '180°', '270°', '360°', 'B', 'En todo triángulo los ángulos interiores suman 180°.', 1,
               'Piense en lo que pasa si recorta las tres esquinas y las junta.', 'Las tres esquinas juntas forman una línea recta.', '',
               '90° es un solo ángulo recto, no la suma de los tres.', '', '270° son tres ángulos rectos: ningún triángulo los tiene.',
               '360° es la suma de los ángulos de un cuadrilátero.'])
    for c in ws[1]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor='1E3A8A')
        c.alignment = Alignment(wrap_text=True, vertical='center')
    for col, ancho in zip('ABCDEFGHIJKLMNOPQRS', [22, 16, 18, 40, 50, 24, 24, 24, 24, 10, 50, 10, 36, 36, 36, 36, 36, 36, 36]):
        ws.column_dimensions[col].width = ancho
    ayuda = wb.create_sheet('Instrucciones')
    filas = [['Cómo llenar la plantilla'], [''],
             ['Rutas', 'Una o varias, separadas por espacio: ' + ', '.join(RUTAS)],
             ['Componente', 'Uno de: ' + ', '.join(f'{k} ({v})' for k, v in COMPONENTES.items())],
             ['Tema', 'Opcional, por ejemplo «Funciones» o «Evaluación».'],
             ['Contexto', 'Opcional: un texto o situación que va antes del enunciado.'],
             ['A, B, C, D', 'Las cuatro opciones de respuesta.'],
             ['Correcta', 'La letra de la opción correcta: A, B, C o D.'],
             ['Explicación', 'Por qué esa es la respuesta (se muestra al practicar).'],
             ['Dificultad', '1 fácil, 2 media, 3 difícil, 4 experto (las opciones se parecen y cambia una palabra clave).'],
             ['Pista 1 a 3', 'Opcionales. Ayudas que se ven al estudiar, una por una, sin revelar la respuesta.'],
             ['Por qué A a D', 'Opcionales. Por qué cada opción es o no es la correcta (se muestra después de responder).'], [''],
             ['Escriba preguntas propias. No copie preguntas de pruebas oficiales ni de libros con derechos de autor.']]
    for f in filas:
        ayuda.append(f)
    ayuda['A1'].font = Font(bold=True, size=13)
    ayuda.column_dimensions['A'].width = 16
    ayuda.column_dimensions['B'].width = 110
    salida = io.BytesIO()
    wb.save(salida)
    return salida.getvalue()


def importar_excel(archivo):
    """Crea las preguntas de cada fila válida. Devuelve (creadas, errores) con el número de fila de cada error."""
    from openpyxl import load_workbook
    wb = load_workbook(archivo, read_only=True, data_only=True)
    ws = wb['Preguntas'] if 'Preguntas' in wb.sheetnames else wb.worksheets[0]
    creadas, errores = 0, []
    for n, fila in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if n > 2001:
            errores.append('Se leen máximo 2000 filas por archivo.')
            break
        v = [('' if x is None else str(x).strip()) for x in (list(fila) + [None] * 19)[:19]]
        if not any(v):
            continue
        rutas = [r for r in v[0].lower().replace(',', ' ').split() if r in RUTAS]
        comp = _codigo(v[1], COMPONENTES)
        correcta = v[9].upper()[:1]
        falta = [nombre for nombre, ok in (('Rutas', rutas), ('Componente', comp), ('Enunciado', v[4]),
                                            ('A', v[5]), ('B', v[6]), ('C', v[7]), ('D', v[8]),
                                            ('Correcta', correcta in ('A', 'B', 'C', 'D'))) if not ok]
        if falta:
            errores.append(f'Fila {n}: revise {", ".join(falta)}.')
            continue
        try:
            dif = min(4, max(1, int(float(v[11] or 2))))
        except ValueError:
            dif = 2
        Pregunta.objects.create(rutas=' '.join(dict.fromkeys(rutas)), componente=comp, tema=v[2][:80], contexto=v[3][:4000],
                                enunciado=v[4][:4000], opcion_a=v[5][:1000], opcion_b=v[6][:1000], opcion_c=v[7][:1000],
                                opcion_d=v[8][:1000], correcta=correcta, explicacion=v[10][:4000], dificultad=dif,
                                pistas='\n'.join(x[:500] for x in v[12:15] if x),
                                por_que=[x[:1000] for x in v[15:19]] if any(v[15:19]) else [])
        creadas += 1
    wb.close()
    return creadas, errores
