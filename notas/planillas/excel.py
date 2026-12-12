# notas/planillas/excel.py
"""La planilla en Excel: se descarga con el diseño del colegio y se vuelve a subir.

Diseño (basado en la planilla que usaba el docente):
  fila 1   escudo + nombre del colegio, en el color del colegio
  fila 2   docente · asignatura · curso · periodo
  fila 3   N. | Estudiante | COMPONENTE (peso %) … | Final | Desempeño | Fallas
  fila 4   N1, N2, … (una por nota) | Def
  fila 5+  un estudiante por fila
  abajo    Convenciones: N1 = nombre de la nota (se puede cambiar ahí)

Cada componente va con su propio color y una línea gruesa a cada lado.

Si algún componente está partido en nodos (Tareas 40 % + Evaluaciones 30 %),
se agrega una fila: la 4 lleva el nombre de cada nodo con su porcentaje sobre
sus columnas, la 5 los N1, N2… y los estudiantes empiezan en la 6.
La «Def» de ese componente promedia cada nodo y lo pondera, como en línea.

La definitiva de cada componente, la final y el desempeño son fórmulas que
siguen la misma regla de la plataforma (notas/planillas/guardar.py), así el
docente ve en Excel el mismo número que verá en línea.

Cada hoja lleva, en una columna oculta, de qué asignación y periodo es y
dónde está cada cosa. Con eso se sube de vuelta sin depender del nombre de la
hoja ni de que el docente no mueva nada más.
"""
import io
import json
import re
from decimal import Decimal, ROUND_HALF_UP

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Protection, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from ..models.academicos import (AsignacionDocente, EscalaValoracion, IndicadorLogroPeriodo,
                                  InasistenciasManualesPeriodo, PeriodoAcademico)
from ..models.perfiles import Estudiante
from .columnas import (columnas_del_plan, componentes_activos, configuracion, limpiar_columnas,
                       nodos_de_columnas, notas_guardadas, plan_completo, tramos_de_nodos, valores_por_nodo)
from .. import componentes as _comp
from .guardar import CENTESIMA, a_decimal, rango
from ..permisos import es_admin_usuario

MARCA = 'mcolegio-planilla'
VERSION = 1
FILA_DATOS = 5
FUENTE = 'Arial'

# Colores por puesto en la escala, de la más baja a la más alta: los mismos
# tonos que usa la planilla en línea (rojo, amarillo, verde, azul).
# Un color por componente (encabezado, su «Def» y un tinte suave en sus notas), para
# distinguirlos de un vistazo. Lo usan el Excel y el PDF.
COLORES_COMPONENTE = ['2F6DB5', '2E8B57', 'C2611F', '7B4FA0', '1F8A8A', 'B03A48', '8A6D1F', '4B5563']
TONOS_ESCALA = [('F8D7DA', '842029'), ('FFF3CD', '664D03'), ('D1E7DD', '0F5132'), ('CFE2FF', '084298')]
ESCALA_POR_DEFECTO = [(Decimal('1.0'), Decimal('2.9'), 'BAJO'), (Decimal('3.0'), Decimal('3.9'), 'BÁSICO'),
                      (Decimal('4.0'), Decimal('4.5'), 'ALTO'), (Decimal('4.6'), Decimal('5.0'), 'SUPERIOR')]


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

def _hex(color, por_defecto='0D6EFD'):
    c = (color or '').strip().lstrip('#')
    if len(c) == 3:
        c = ''.join(ch * 2 for ch in c)
    return c.upper() if re.fullmatch(r'[0-9A-Fa-f]{6}', c or '') else por_defecto


def _mezclar(color, con_blanco):
    """El color aclarado: con_blanco=0.85 deja un 15 % del color."""
    r, g, b = (int(color[i:i + 2], 16) for i in (0, 2, 4))
    r, g, b = (round(v + (255 - v) * con_blanco) for v in (r, g, b))
    return f'{r:02X}{g:02X}{b:02X}'


def _tono(k, total):
    """Color del nivel k de la escala: el más bajo rojo y el más alto azul."""
    if total <= 1:
        return TONOS_ESCALA[-1]
    return TONOS_ESCALA[round(k * (len(TONOS_ESCALA) - 1) / (total - 1))]


def color_componente(k):
    return COLORES_COMPONENTE[k % len(COLORES_COMPONENTE)]


def codigos_de_notas(plan):
    """{código del componente: ['N1', 'N2', …]}: numeradas de corrido, como en la convención de abajo."""
    codigos, n = {}, 1
    for codigo, datos in plan.items():
        codigos[codigo] = [f'N{n + k}' for k in range(len(datos['columnas']))]
        n += len(datos['columnas'])
    return codigos


def _relleno(color):
    return PatternFill('solid', start_color=color, end_color=color)


def _nombre_hoja(texto, usados):
    base = re.sub(r'[\[\]\:\*\?\/\\]', '', texto).strip()[:31] or 'Planilla'
    nombre, k = base, 2
    while nombre.lower() in usados:
        sufijo = f' ({k})'
        nombre = base[:31 - len(sufijo)] + sufijo
        k += 1
    usados.add(nombre.lower())
    return nombre


def _num(peso):
    """Peso en % a fracción para la fórmula: 33.33 -> '0.3333'."""
    return format((Decimal(peso) / 100).quantize(Decimal('0.0001')).normalize(), 'f')


def escala_del_colegio(colegio):
    filas = list(EscalaValoracion.objects.filter(colegio=colegio).order_by('valor_minimo')
                 .values_list('valor_minimo', 'valor_maximo', 'nombre_desempeno'))
    return [(Decimal(a), Decimal(b), n) for a, b, n in filas] or ESCALA_POR_DEFECTO


def escala_de(colegio, asignacion):
    """La escala de esa materia en el grado del curso: la especial si la tiene, si no la del colegio."""
    from .. import escalas
    esc = escalas.de(colegio)
    if not esc.es_especial(asignacion.materia_id, asignacion.curso.grado):
        return escala_del_colegio(colegio)
    return [(Decimal(n.valor_minimo), Decimal(n.valor_maximo), n.nombre_desempeno.upper())
            for n in esc.niveles(asignacion.materia_id, asignacion.curso.grado)]


def aprobacion_de(colegio, asignacion):
    """Nota mínima para no perder esa materia en ese grado."""
    from .. import escalas
    from ..boletin.ponderacion import nota_aprobacion
    esc = escalas.de(colegio)
    if esc.es_especial(asignacion.materia_id, asignacion.curso.grado):
        return esc.aprobacion(asignacion.materia_id, asignacion.curso.grado)
    return nota_aprobacion(colegio)


def _recortar_bordes(img):
    """Quita el margen blanco o transparente que traen muchos escudos."""
    from PIL import ImageChops
    try:
        if img.mode == 'RGBA':
            caja = img.getchannel('A').point(lambda a: 255 if a > 10 else 0).getbbox()
        else:
            from PIL import Image
            blanco = Image.new('RGB', img.size, (255, 255, 255))
            dif = ImageChops.difference(img.convert('RGB'), blanco).convert('L')
            caja = dif.point(lambda v: 255 if v > 18 else 0).getbbox()
        if caja and (caja[2] - caja[0]) > 8 and (caja[3] - caja[1]) > 8:
            return img.crop(caja)
    except Exception:
        pass
    return img


def _imagen_escudo(colegio, alto=62):
    """El escudo listo para el Excel, o None. Funciona en local y con Spaces."""
    from openpyxl.drawing.image import Image as ImagenExcel
    for campo in ('escudo', 'logo_izquierdo'):
        archivo = getattr(colegio, campo, None)
        if not archivo:
            continue
        try:
            from PIL import Image
            archivo.open('rb')
            try:
                datos = archivo.read()
            finally:
                archivo.close()
            img = Image.open(io.BytesIO(datos))
            img.load()
            if img.mode not in ('RGB', 'RGBA'):
                img = img.convert('RGBA')
            img = _recortar_bordes(img)
            ancho = max(1, round(img.width * alto / img.height))
            img = img.resize((ancho, alto))
            salida = io.BytesIO()
            img.save(salida, format='PNG')
            salida.seek(0)
            return ImagenExcel(salida)
        except Exception:
            continue
    return None


def estudiantes_de(asignacion, periodo):
    """Los estudiantes de esa asignación en ese año (respeta el historial de promoción)."""
    from ..boletin.logic import estudiantes_del_curso_en
    return list(estudiantes_del_curso_en(asignacion.colegio, asignacion.curso, periodo.ano_lectivo))


# ---------------------------------------------------------------------------
# Descargar
# ---------------------------------------------------------------------------

def generar_libro(colegio, periodo, asignaciones, estilo='junto'):
    """Bytes del .xlsx con una hoja por asignación. estilo: 'junto' (el «Def» de cada componente después de sus
    notas) o 'final' (todas las notas y al final los «Def»). Se sube igual con cualquiera de los dos."""
    config = configuracion(colegio)
    primario = _hex(getattr(colegio, 'color_primario', ''))
    texto_primario = _hex(getattr(colegio, 'color_texto_primario', ''), 'FFFFFF')
    secundario = _hex(getattr(colegio, 'color_secundario', ''), '6C757D')

    libro = Workbook()
    libro.remove(libro.active)

    # Hojas ocultas con la escala de valoración: las usa la fórmula de desempeño.
    # Una por cada escala distinta (la del colegio y las especiales de algunas materias).
    hojas_escala = {}

    from ..boletin import dimensiones
    dz = dimensiones.diseno(colegio)

    def hoja_de_escala(escala):
        clave = tuple(escala)
        if clave not in hojas_escala:
            nombre_esc = 'Escala' if not hojas_escala else f'Escala{len(hojas_escala) + 1}'
            hoja_esc = libro.create_sheet(nombre_esc)
            # Columna D: cómo sale ese desempeño en el boletín de preescolar (carita o letra del colegio).
            hoja_esc.append(['Desde', 'Hasta', 'Desempeño', 'En el boletín'])
            for a, b, n in escala:
                hoja_esc.append([float(a), float(b), n, dimensiones.en_boletin(n, dz)])
            hoja_esc.sheet_state = 'hidden'
            hojas_escala[clave] = (nombre_esc, len(escala) + 1)
        return hojas_escala[clave]

    usados = {'escala'} | {f'escala{k}' for k in range(2, 30)}
    for asignacion in asignaciones:
        escala = escala_de(colegio, asignacion)
        nombre_esc, fin_escala = hoja_de_escala(escala)
        nombre = _nombre_hoja(f'{asignacion.curso.nombre} {asignacion.materia.nombre}', usados)
        hoja = libro.create_sheet(nombre)
        _dibujar_hoja(hoja, colegio, periodo, asignacion, config, escala, fin_escala,
                      primario, texto_primario, secundario, hoja_escala=nombre_esc, estilo=estilo)
    if not asignaciones:
        libro.create_sheet('Sin asignaciones')['A1'] = 'No hay asignaturas para este docente.'
    # La primera hoja visible queda activa al abrir.
    for i, h in enumerate(libro.worksheets):
        if h.sheet_state == 'visible':
            libro.active = i
            break

    # Que Excel recalcule todo al abrir (el archivo no trae resultados guardados).
    from openpyxl.workbook.properties import CalcProperties
    libro.calculation = CalcProperties(fullCalcOnLoad=True)

    salida = io.BytesIO()
    libro.save(salida)
    return salida.getvalue()


def _dibujar_hoja(ws, colegio, periodo, asignacion, config, escala, fin_escala,
                  primario, texto_primario, secundario, hoja_escala='Escala', estilo='junto'):
    # La escala que declaró el colegio manda: de dónde a dónde van las notas.
    MINIMA, MAXIMA = escala[0][0], max(b for _, b, _ in escala)
    # Preescolar: la columna de desempeño muestra cómo sale en el boletín (carita o letra del colegio).
    es_pre = asignacion.curso.nivel == 'PRE'
    col_desemp = 'D' if es_pre else 'C'
    estudiantes = estudiantes_de(asignacion, periodo)
    plan = plan_completo(asignacion, periodo, estudiantes, config)
    # Con nodos hay una fila más de títulos: 4 = nodos, 5 = nombres de las notas.
    hay_nodos = any(d['nodos'] for d in plan.values())
    fn = 5 if hay_nodos else 4          # fila de los nombres de las notas
    fd = fn + 1                          # primera fila de estudiantes
    fallas = dict(InasistenciasManualesPeriodo.objects.filter(
        asignacion=asignacion, periodo=periodo, estudiante__in=estudiantes)
        .values_list('estudiante_id', 'cantidad'))

    fino = Side(style='thin', color=_mezclar(primario, 0.55))
    borde = Border(left=fino, right=fino, top=fino, bottom=fino)
    centro = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cabecera = Font(name=FUENTE, bold=True, color=texto_primario, size=10)
    relleno_cab = _relleno(primario)
    relleno_final = _relleno(_mezclar(primario, 0.72))
    desbloqueada = Protection(locked=False)

    # --- Columnas -----------------------------------------------------------
    al_final = estilo == 'final'
    col = 3
    mapa = {}
    for codigo, datos in plan.items():
        ini = col
        fin = col + len(datos['columnas']) - 1
        mapa[codigo] = [ini, fin, None if al_final else fin + 1]
        col = fin + 1 if al_final else fin + 2
    if al_final:                       # los «Def» de todos los componentes, juntos al final
        for codigo in plan:
            mapa[codigo][2] = col
            col += 1
    c_final, c_desemp, c_fallas, c_id = col, col + 1, col + 2, col + 3
    ultima = c_fallas
    L = get_column_letter
    color_de = {codigo: color_componente(k) for k, codigo in enumerate(plan)}
    codigos = codigos_de_notas(plan)

    n_est = len(estudiantes)
    fila_fin = fd + max(n_est, 1) - 1

    # --- Filas 1 y 2: encabezado institucional -------------------------------
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ultima)
    t = ws.cell(1, 1, (colegio.nombre or '').upper())
    t.font = Font(name=FUENTE, bold=True, italic=True, size=16, color=primario)
    t.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 46

    docente = asignacion.docente.user.get_full_name() if asignacion.docente_id else ''
    linea = (f'Docente: {docente}   ·   Asignatura: {asignacion.materia.nombre}   ·   '
             f'Curso: {asignacion.curso.nombre}   ·   {periodo.get_nombre_display()} {periodo.ano_lectivo}')
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ultima)
    s = ws.cell(2, 1, linea)
    s.font = Font(name=FUENTE, size=10, color=secundario)
    s.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[2].height = 20

    escudo = _imagen_escudo(colegio)
    if escudo is not None:
        ws.add_image(escudo, 'A1')

    # --- Filas 3 y 4: títulos -----------------------------------------------
    def titulo(fila, columna, texto):
        celda = ws.cell(fila, columna, texto)
        celda.font, celda.fill, celda.alignment, celda.border = cabecera, relleno_cab, centro, borde
        return celda

    for columna, texto in ((1, 'N.'), (2, 'Estudiante'), (c_final, 'Final'),
                           (c_desemp, 'En el boletín' if es_pre else 'Desempeño'), (c_fallas, 'Fallas')):
        titulo(3, columna, texto)
        for fila_t in range(4, fn + 1):
            titulo(fila_t, columna, None)
        ws.merge_cells(start_row=3, start_column=columna, end_row=fn, end_column=columna)

    largo = 6
    for codigo, datos in plan.items():
        ini, fin, cdef = mapa[codigo]
        peso = format(Decimal(datos['peso']).normalize(), 'f')
        color = color_de[codigo]
        titulo(3, ini, f"{datos['nombre']} ({peso}%)")
        hasta = fin if al_final else cdef
        for c in range(ini + 1, hasta + 1):
            titulo(3, c, None)
        for c in range(ini, hasta + 1):
            for fila_t in range(3, fn):
                ws.cell(fila_t, c).fill = _relleno(color)
                ws.cell(fila_t, c).font = Font(name=FUENTE, bold=True, color='FFFFFF', size=10)
        if hasta > ini:
            ws.merge_cells(start_row=3, start_column=ini, end_row=3, end_column=hasta)
        if hay_nodos:
            # Fila 4: el nombre de cada nodo sobre sus columnas, debajo del nombre del componente.
            tramos = tramos_de_nodos(datos) if datos.get('nodos') else []
            for c in range(ini, (fin if al_final else cdef) + 1):
                titulo(4, c, None)
            if tramos:
                for nombre_nodo, peso_nodo, k1, k2 in tramos:
                    for c in range(ini + k1, ini + k2 + 1):
                        ws.cell(4, c).fill = _relleno(_mezclar(color, 0.6))
                        ws.cell(4, c).font = Font(name=FUENTE, bold=True, color='1F2937', size=9)
                    ws.cell(4, ini + k1).value = f"{nombre_nodo} ({format(Decimal(peso_nodo).normalize(), 'f')}%)"
                    ws.cell(4, ini + k1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                    if k2 > k1:
                        ws.merge_cells(start_row=4, start_column=ini + k1, end_row=4, end_column=ini + k2)
            else:
                # Sin nodos: el título del componente ocupa las dos filas sobre sus notas.
                if hasta > ini:
                    ws.unmerge_cells(start_row=3, start_column=ini, end_row=3, end_column=hasta)
                ws.merge_cells(start_row=3, start_column=ini, end_row=4, end_column=hasta)
        # N1, N2…: el nombre de cada nota va abajo, en Convenciones (ahí se puede cambiar).
        for k in range(len(datos['columnas'])):
            celda = titulo(fn, ini + k, codigos[codigo][k])
            celda.fill = _relleno(_mezclar(color, 0.55))
            celda.font = Font(name=FUENTE, bold=True, color='1F2937', size=9)
        cab_def = titulo(fn, cdef, datos['nombre'] if al_final else 'Def')
        cab_def.fill = _relleno(color)
        cab_def.font = Font(name=FUENTE, bold=True, color='FFFFFF', size=9 if al_final else 10)
        if al_final:
            # El nombre del componente en vertical: cabe completo sin ensanchar la columna.
            cab_def.alignment = Alignment(horizontal='center', vertical='center', text_rotation=90, wrap_text=False)
            largo = max(largo, len(datos['nombre']))
        if hay_nodos and not al_final and datos.get('nodos'):
            # Con nodos, el «Def» del componente baja desde la fila de los nodos.
            ws.cell(fn, cdef).value = None
            d4 = titulo(4, cdef, 'Def')
            d4.alignment = Alignment(horizontal='center', vertical='center')
            d4.fill, d4.font = _relleno(color), Font(name=FUENTE, bold=True, color='FFFFFF', size=10)
            ws.merge_cells(start_row=4, start_column=cdef, end_row=fn, end_column=cdef)
    if al_final and plan:
        primera_def = min(m[2] for m in mapa.values())
        ultima_def = max(m[2] for m in mapa.values())
        titulo(3, primera_def, 'Promedios')
        for c in range(primera_def + 1, ultima_def + 1):
            titulo(3, c, None)
        if ultima_def > primera_def:
            ws.merge_cells(start_row=3, start_column=primera_def, end_row=3, end_column=ultima_def)
        for codigo in plan:
            if hay_nodos:
                t4 = titulo(4, mapa[codigo][2], None)
                t4.fill = _relleno(color_de[codigo])
    ws.row_dimensions[3].height = 30
    if hay_nodos:
        ws.row_dimensions[4].height = 30
    # En la fila de títulos solo van N1, N2… (y con los «Def» al final, el nombre de cada componente, en vertical).
    ws.row_dimensions[fn].height = min(140, max(30, largo * 6.2 + 8)) if al_final else 20

    # --- Datos ---------------------------------------------------------------
    letras_final = []
    for i, est in enumerate(estudiantes):
        f = fd + i
        ws.cell(f, 1, i + 1).alignment = Alignment(horizontal='center')
        nombre_est = f'{est.user.last_name} {est.user.first_name}'.strip().upper() or est.user.username
        ws.cell(f, 2, nombre_est).alignment = Alignment(vertical='center', shrink_to_fit=True)
        for codigo, datos in plan.items():
            ini, fin, cdef = mapa[codigo]
            valores = datos['valores'].get(est.id, [None] * len(datos['columnas']))
            for k in range(len(datos['columnas'])):
                v = valores[k] if k < len(valores) else None
                celda = ws.cell(f, ini + k, float(v) if v is not None else None)
                celda.number_format = '0.0#'
                celda.alignment = Alignment(horizontal='center')
                celda.protection = desbloqueada
                celda.fill = _relleno(_mezclar(color_de[codigo], 0.93))
            rango = f'{L(ini)}{f}:{L(fin)}{f}'
            # Solo cuentan las notas dentro de la escala, como en la plataforma: una
            # pegada fuera de rango (la validación no frena lo pegado) no cambia la definitiva.
            # El límite va como número unido al texto (">="&1.0) y no dentro de las
            # comillas (">=1.0"): Excel lee el texto con el idioma del equipo y, con
            # coma decimal (español), «1.0» no es un número y la definitiva salía vacía.
            validas = f'{rango},">="&{MINIMA},{rango},"<="&{MAXIMA}'
            if datos['nodos']:
                # Cada nodo: su promedio (2 decimales; sin notas, 0) por su peso; todo sobre la suma de pesos.
                partes, total_pesos = [], Decimal('0')
                for _, peso_nodo, k1, k2 in tramos_de_nodos(datos):
                    r = f'{L(ini + k1)}{f}:{L(ini + k2)}{f}'
                    v = f'{r},">="&{MINIMA},{r},"<="&{MAXIMA}'
                    partes.append(f'IF(COUNTIFS({v})=0,0,ROUND(AVERAGEIFS({r},{v}),2))*{_num(peso_nodo)}')
                    total_pesos += Decimal(peso_nodo)
                # Los pesos de todos los nodos, también los que no tienen columna (cuentan 0).
                total_pesos = sum((p for _, p in datos['nodos']), Decimal('0')) or total_pesos
                dfx = ws.cell(f, cdef, f'=IF(COUNTIFS({validas})=0,"",'
                                       f'ROUND(({"+".join(partes)})/{_num(total_pesos)},2))')
            else:
                dfx = ws.cell(f, cdef, f'=IF(COUNTIFS({validas})=0,"",'
                                       f'ROUND(AVERAGEIFS({rango},{validas}),2))')
            dfx.number_format, dfx.fill = '0.00', _relleno(_mezclar(color_de[codigo], 0.8))
            dfx.font = Font(name=FUENTE, bold=True, size=10)
            dfx.alignment = Alignment(horizontal='center')
        defs = [f'{L(mapa[c][2])}{f}' for c in plan]
        if defs:
            suma = '+'.join(f'N({d})*{_num(plan[c]["peso"])}' for d, c in zip(defs, plan))
            formula = f'=IF(COUNT({",".join(defs)})=0,"",ROUND({suma},2))'
        else:
            formula = ''
        fin_c = ws.cell(f, c_final, formula or None)
        fin_c.number_format, fin_c.fill = '0.00', relleno_final
        fin_c.font = Font(name=FUENTE, bold=True, size=11)
        fin_c.alignment = Alignment(horizontal='center')
        letra_final = f'{L(c_final)}{f}'
        desempeno = ws.cell(f, c_desemp,
                            f'=IF({letra_final}="","",IFERROR(LOOKUP(ROUND({letra_final},1),{hoja_escala}!$A$2:$A${fin_escala},'
                            f'{hoja_escala}!${col_desemp}$2:${col_desemp}${fin_escala}),""))')
        desempeno.alignment = Alignment(horizontal='center')
        desempeno.font = Font(name=FUENTE, bold=True, size=9)
        fa = ws.cell(f, c_fallas, fallas.get(est.id) or None)
        fa.alignment = Alignment(horizontal='center')
        fa.protection = desbloqueada
        ws.cell(f, c_id, est.id)

    # Bordes y fuente en toda la tabla
    for fila in ws.iter_rows(min_row=fd, max_row=fila_fin, min_col=1, max_col=ultima):
        for celda in fila:
            celda.border = borde
            if celda.font is None or celda.font.name != FUENTE:
                celda.font = Font(name=FUENTE, size=10, bold=celda.font.b if celda.font else False)

    # Línea gruesa a cada lado de cada componente (sus notas y, en el estilo «junto», su «Def»).
    grueso = Side(style='medium', color='374151')

    def lado(columna, cual):
        for fila_b in range(3, fila_fin + 1):
            c = ws.cell(fila_b, columna)
            b = c.border
            c.border = Border(left=grueso if cual == 'izq' else b.left, right=grueso if cual == 'der' else b.right,
                              top=b.top, bottom=b.bottom)
    for codigo in plan:
        ini, fin, cdef = mapa[codigo]
        lado(ini, 'izq')
        lado(fin if al_final else cdef, 'der')
    if al_final and plan:
        lado(min(m[2] for m in mapa.values()), 'izq')
        lado(max(m[2] for m in mapa.values()), 'der')

    # --- Validación: solo notas dentro de la escala y fallas enteras ---------
    if n_est:
        dv = DataValidation(type='decimal', operator='between', formula1=str(MINIMA), formula2=str(MAXIMA),
                            allow_blank=True, showErrorMessage=True, errorTitle='Nota fuera de rango',
                            error=f'Las notas van de {MINIMA} a {MAXIMA}. Use coma o punto para los decimales.')
        for codigo in plan:
            ini, fin, _ = mapa[codigo]
            dv.add(f'{L(ini)}{fd}:{L(fin)}{fila_fin}')
        ws.add_data_validation(dv)
        dvf = DataValidation(type='whole', operator='between', formula1='0', formula2='999', allow_blank=True,
                             showErrorMessage=True, errorTitle='Fallas', error='Escriba un número entero de fallas.')
        dvf.add(f'{L(c_fallas)}{fd}:{L(c_fallas)}{fila_fin}')
        ws.add_data_validation(dvf)

        # --- Colores del desempeño, con la escala del colegio -----------------
        rango_final = f'{L(c_final)}{fd}:{L(c_desemp)}{fila_fin}'
        ref = f'${L(c_final)}{fd}'
        # Con la nota a una décima, como se lee: 2,95 se ve «3,0» y va con el desempeño del 3,0.
        # Así no quedan huecos entre un rango y el siguiente (2,9 → 3,0).
        for k, (a, b, _) in enumerate(escala):
            fondo, letra = _tono(k, len(escala))
            condiciones = [f'ISNUMBER({ref})']
            if k > 0:
                condiciones.append(f'ROUND({ref},1)>={a}')
            if k < len(escala) - 1:
                condiciones.append(f'ROUND({ref},1)<{escala[k + 1][0]}')
            ws.conditional_formatting.add(rango_final, FormulaRule(
                formula=[f'AND({",".join(condiciones)})'],
                fill=_relleno(fondo), font=Font(color=letra, bold=True)))
        # Casillas de nota que la plataforma no va a aceptar: en rojo.
        for codigo in plan:
            ini, fin, _ = mapa[codigo]
            primera = f'{L(ini)}{fd}'
            ws.conditional_formatting.add(f'{L(ini)}{fd}:{L(fin)}{fila_fin}', FormulaRule(
                formula=[f'AND({primera}<>"",OR(NOT(ISNUMBER({primera})),{primera}<{MINIMA},{primera}>{MAXIMA}))'],
                fill=_relleno('F8D7DA'), font=Font(color='842029', bold=True)))
        aprobar = aprobacion_de(colegio, asignacion)
        for codigo in plan:
            cdef = mapa[codigo][2]
            ws.conditional_formatting.add(f'{L(cdef)}{fd}:{L(cdef)}{fila_fin}', CellIsRule(
                operator='lessThan', formula=[str(aprobar)], font=Font(color='C00000', bold=True)))

    # --- Convenciones: qué es cada N1, N2… (el nombre se puede cambiar aquí) -----
    fila_conv = fila_fin + 2
    tc = ws.cell(fila_conv, 1, 'Convenciones')
    tc.font = Font(name=FUENTE, bold=True, size=10, color='1F2937')
    ws.merge_cells(start_row=fila_conv, start_column=1, end_row=fila_conv, end_column=2)
    conv = {}
    f_c = fila_conv + 1
    for codigo, datos in plan.items():
        color = color_de[codigo]
        peso = format(Decimal(datos['peso']).normalize(), 'f')
        nodos_col = datos.get('nodos_columnas') or [None] * len(datos['columnas'])
        conv[codigo] = []
        for k, nombre_nota in enumerate(datos['columnas']):
            a = ws.cell(f_c, 1, codigos[codigo][k])
            a.font = Font(name=FUENTE, bold=True, size=9, color='FFFFFF')
            a.fill, a.alignment, a.border = _relleno(color), Alignment(horizontal='center'), borde
            b = ws.cell(f_c, 2, nombre_nota)
            b.font = Font(name=FUENTE, size=10)
            b.fill, b.border = _relleno(_mezclar(color, 0.93)), borde
            b.alignment = Alignment(vertical='center', shrink_to_fit=True)
            b.protection = desbloqueada          # el docente puede renombrar la nota
            nodo = nodos_col[k] if k < len(nodos_col) else None
            d = ws.cell(f_c, 3, f"{datos['nombre']} ({peso}%)" + (f' › {nodo}' if nodo else ''))
            d.font = Font(name=FUENTE, italic=True, size=9, color=color)
            conv[codigo].append(f_c)
            f_c += 1

    fila_ley = f_c + 1
    ws.merge_cells(start_row=fila_ley, start_column=1, end_row=fila_ley, end_column=ultima)
    ley = ws.cell(fila_ley, 1,
                  f'Escriba notas de {MINIMA} a {MAXIMA} en las casillas de cada componente. «Def», «Final» y '
                  f'«{"En el boletín" if es_pre else "Desempeño"}» se calculan solos, igual que en la plataforma. El nombre de cada nota (N1, N2…) se '
                  f'cambia en Convenciones. Para guardarlo en la plataforma: Mis planillas › Subir Excel.'
                  + (' «En el boletín» es el desempeño (carita o letra) con que saldrá cada estudiante en el '
                     'boletín de preescolar, según su nota final.' if es_pre else ''))
    ley.font = Font(name=FUENTE, italic=True, size=9, color=secundario)
    ley.alignment = Alignment(wrap_text=True, vertical='top')
    ws.row_dimensions[fila_ley].height = 44 if es_pre else 30

    # --- Datos ocultos para subirla de vuelta --------------------------------
    meta = {'marca': MARCA, 'v': VERSION, 'asignacion': asignacion.id, 'periodo': periodo.id,
            'fila': fd, 'nombres': fn, 'comp': mapa, 'fallas': c_fallas, 'id': c_id,
            'conv': conv, 'conv_col': 2}
    if hay_nodos:
        meta['nodos'] = {c: d['nodos_columnas'] for c, d in plan.items() if d['nodos']}
    ws.cell(3, c_id, 'ID')
    ws.cell(4, c_id, json.dumps(meta))
    ws.column_dimensions[L(c_id)].hidden = True

    # --- Medidas, impresión y protección --------------------------------------
    ws.column_dimensions['A'].width = 5
    # El nombre más largo cabe; si es muy largo, la letra se achica sola (shrink_to_fit).
    nombres_largos = [len(f'{e.user.last_name} {e.user.first_name}') for e in estudiantes] + \
        [len(n) for d in plan.values() for n in d['columnas']]
    ws.column_dimensions['B'].width = max(30, min(44, max(nombres_largos, default=30) * 1.05 + 2))
    for codigo, datos in plan.items():
        ini, fin, cdef = mapa[codigo]
        ancho_nota, ancho_def = 5.6, 6.6
        # Que el título «COMPONENTE (peso %)» quepa en una línea sobre sus columnas.
        titulo_c = len(datos['nombre']) + len(format(Decimal(datos['peso']).normalize(), 'f')) + 4
        n_cols = fin - ini + 1 + (0 if al_final else 1)
        actual = (fin - ini + 1) * ancho_nota + (0 if al_final else ancho_def)
        necesita = titulo_c * 1.25 + 1
        if actual < necesita:
            extra = (necesita - actual) / n_cols
            ancho_nota, ancho_def = ancho_nota + extra, ancho_def + (0 if al_final else extra)
        anchos = {c: ancho_nota for c in range(ini, fin + 1)}
        # Y que el nombre de cada nodo («Evaluaciones (30%)») quepa sobre sus columnas.
        for nombre_nodo, peso_nodo, k1, k2 in (tramos_de_nodos(datos) if datos.get('nodos') else []):
            texto = len(nombre_nodo) + len(format(Decimal(peso_nodo).normalize(), 'f')) + 3
            cols = range(ini + k1, ini + k2 + 1)
            falta = texto * 1.05 + 1 - sum(anchos[c] for c in cols)
            if falta > 0:
                for c in cols:
                    anchos[c] += falta / len(cols)
        for c, ancho in anchos.items():
            ws.column_dimensions[L(c)].width = round(ancho, 1)
        ws.column_dimensions[L(cdef)].width = 6.6 if al_final else round(ancho_def, 1)
    ws.column_dimensions[L(c_final)].width = 7.4
    ws.column_dimensions[L(c_desemp)].width = 15 if es_pre else 12
    ws.column_dimensions[L(c_fallas)].width = 7
    ws.freeze_panes = f'C{fd}'
    ws.sheet_properties.tabColor = primario
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = f'3:{fn}'
    ws.print_options.horizontalCentered = True
    ws.page_margins.left = ws.page_margins.right = 0.4
    # Protegida sin clave: evita borrar una fórmula por accidente, pero el
    # docente puede quitarla (Revisar › Desproteger hoja) si lo necesita.
    ws.protection.sheet = True
    ws.protection.formatColumns = False
    ws.protection.formatRows = False
    ws.protection.formatCells = False


# ---------------------------------------------------------------------------
# Subir
# ---------------------------------------------------------------------------

class ErrorDeArchivo(Exception):
    pass


def _meta_de(ws):
    """Busca la marca de mColegio en la fila 4 (la columna oculta)."""
    for celda in ws[4]:
        v = celda.value
        if isinstance(v, str) and MARCA in v:
            try:
                meta = json.loads(v)
            except ValueError:
                return None
            if meta.get('marca') == MARCA:
                return meta
    return None


def _a_nota(valor, limites=None):
    """(Decimal|None, error|None) para lo que haya en una casilla.

    Una nota escrita como texto («4,5» pegado desde otro lado) no se acepta:
    el Excel tampoco la cuenta en su definitiva, y lo que el docente ve en el
    Excel tiene que ser lo que se guarda.
    """
    if valor is None or (isinstance(valor, str) and not valor.strip()):
        return None, None
    if isinstance(valor, str):
        if a_decimal(valor) is not None:
            return None, f'«{valor}» está guardado como texto y el Excel no lo cuenta; escríbalo de nuevo'
        return None, f'«{valor}» no es un número'
    v = a_decimal(valor)
    if v is None:
        return None, f'«{valor}» no es un número'
    minima, maxima = limites or rango(None)
    if not (minima <= v <= maxima):
        return None, (f'«{format(v.normalize(), "f")}» no está entre {format(minima.normalize(), "f")} y '
                      f'{format(maxima.normalize(), "f")}, la escala del colegio')
    return v.quantize(CENTESIMA, rounding=ROUND_HALF_UP), None


def _definitiva(promedios, pesos):
    """La misma cuenta de guardar.py, sin tocar la base: para la vista previa.
    promedios: {código: promedio del componente} (ya con sus nodos, si los tiene)."""
    total = Decimal('0')
    for codigo, peso in pesos.items():
        prom = promedios.get(codigo, Decimal('0'))
        total += prom * Decimal(peso) / 100
    return total.quantize(CENTESIMA, rounding=ROUND_HALF_UP)


def leer_libro(archivo, colegio, usuario):
    """Lee el Excel subido y devuelve lo que pasaría al guardarlo. No guarda nada.

    Devuelve {'hojas': [...], 'ignoradas': [...]}. Cada hoja trae sus columnas,
    los estudiantes con sus notas válidas, los errores por casilla y si algo
    cambia frente a lo que hay en la plataforma.
    """
    try:
        libro = load_workbook(archivo, data_only=True, read_only=False)
    except Exception:
        raise ErrorDeArchivo('El archivo no se pudo abrir como Excel (.xlsx).')

    hojas, ignoradas = [], []
    for ws in libro.worksheets:
        if ws.sheet_state != 'visible':
            continue
        meta = _meta_de(ws)
        if meta is None:
            ignoradas.append(ws.title)
            continue
        hojas.append(_leer_hoja(ws, meta, colegio, usuario))
    if not hojas:
        raise ErrorDeArchivo('El archivo no tiene planillas de mColegio. Descárguelo desde «Mis planillas» '
                             'y súbalo con la misma estructura.')
    return {'hojas': hojas, 'ignoradas': ignoradas}


def _leer_hoja(ws, meta, colegio, usuario):
    hoja = {'titulo': ws.title, 'asignacion': meta.get('asignacion'), 'periodo': meta.get('periodo'),
            'estado': 'ok', 'error': '', 'estudiantes': [], 'columnas': {}, 'errores': [],
            'cambian': 0, 'notas': 0}
    asignacion = AsignacionDocente.objects.filter(id=meta.get('asignacion'), colegio=colegio) \
        .select_related('materia', 'curso', 'docente__user').first()
    periodo = PeriodoAcademico.objects.filter(id=meta.get('periodo'), colegio=colegio).first()
    limites = rango(colegio)
    if asignacion is None or periodo is None:
        hoja.update(estado='error', error='Esta hoja es de otro colegio o de una asignatura que ya no existe.')
        return hoja
    hoja['nombre'] = f'{asignacion.curso.nombre} · {asignacion.materia.nombre}'
    hoja['periodo_nombre'] = f'{periodo.get_nombre_display()} {periodo.ano_lectivo}'
    if not (es_admin_usuario(usuario) or (asignacion.docente_id and asignacion.docente.user_id == usuario.id)):
        hoja.update(estado='error', error='Esta asignatura no es suya.')
        return hoja
    if not periodo.esta_activo:
        hoja.update(estado='error', error=f'El {hoja["periodo_nombre"]} está cerrado para notas.')
        return hoja
    if not IndicadorLogroPeriodo.objects.filter(asignacion=asignacion, periodo=periodo).exists():
        hoja.update(estado='error', error='Faltan los indicadores de logro de este periodo. Defínalos en '
                                          '«Ingresar notas» y vuelva a subir el archivo.')
        return hoja

    activos = {c: p for c, _, p in componentes_activos(asignacion)}
    mapa = {c: v for c, v in (meta.get('comp') or {}).items() if c in activos}
    fila_nombres = meta.get('nombres', 4)
    nodos_meta = meta.get('nodos') or {}
    hoja['nodos'] = {}
    nodos_vigentes = {}
    # Los nombres de las notas: en Convenciones (desde que los títulos dicen N1, N2…) o,
    # en los archivos de antes, en la fila de títulos.
    conv, conv_col = meta.get('conv') or {}, meta.get('conv_col', 2)
    for codigo, (ini, fin, _) in mapa.items():
        filas_conv = conv.get(codigo)
        if isinstance(filas_conv, list) and len(filas_conv) == fin - ini + 1:
            nombres = [ws.cell(r, conv_col).value for r in filas_conv]
        else:
            nombres = [ws.cell(fila_nombres, c).value for c in range(ini, fin + 1)]
        hoja['columnas'][codigo] = limpiar_columnas(nombres)
        nodos_vigentes[codigo] = _comp.nodos_de(asignacion, codigo)
        lista = nodos_meta.get(codigo)
        if nodos_vigentes[codigo] or lista:
            validos_n = [n for n, _ in nodos_vigentes[codigo]]
            if not (isinstance(lista, list) and len(lista) == len(nombres) and set(lista) <= set(validos_n)):
                hoja.update(estado='error', error='Los nodos de la asignatura cambiaron desde que se descargó '
                                                  'este Excel. Descárguelo de nuevo.')
                return hoja
            hoja['nodos'][codigo] = lista
    faltan = [c for c in activos if c not in mapa]
    if faltan:
        hoja.update(estado='error', error='Los componentes de la asignatura cambiaron desde que se descargó '
                                          'este Excel. Descárguelo de nuevo.')
        return hoja

    validos = {e.id: e for e in estudiantes_de(asignacion, periodo)}
    actuales = {c: notas_guardadas(asignacion, periodo, c, list(validos.values())) for c in mapa}
    fallas_actuales = dict(InasistenciasManualesPeriodo.objects.filter(
        asignacion=asignacion, periodo=periodo).values_list('estudiante_id', 'cantidad'))
    from ..models.academicos import Calificacion
    def_actual = dict(Calificacion.objects.filter(
        materia=asignacion.materia, periodo=periodo, tipo_nota='PROM_PERIODO', colegio=colegio,
        estudiante_id__in=list(validos)).values_list('estudiante_id', 'valor_nota'))

    c_id, c_fallas = meta.get('id'), meta.get('fallas')
    fila = meta.get('fila', FILA_DATOS)
    vistos = set()
    while True:
        id_celda = ws.cell(fila, c_id).value
        nombre = ws.cell(fila, 2).value
        if id_celda in (None, '') and not nombre:
            break
        try:
            est_id = int(id_celda)
        except (TypeError, ValueError):
            fila += 1
            continue
        if est_id not in validos or est_id in vistos:
            hoja['errores'].append(f'Fila {fila}: {nombre or "estudiante"} ya no está en este curso; se omite.')
            fila += 1
            continue
        vistos.add(est_id)
        est = {'id': est_id, 'nombre': nombre or str(validos[est_id]), 'notas': {}, 'fallas': None}
        promedios = {}
        for codigo, (ini, fin, _) in mapa.items():
            lista = []
            por_columna = []
            for k, c in enumerate(range(ini, fin + 1)):
                v, error = _a_nota(ws.cell(fila, c).value, limites)
                if error:
                    hoja['errores'].append(f'{ws.cell(fila, c).coordinate} ({est["nombre"]}): {error}; '
                                           f'no se guarda.')
                elif v is not None:
                    lista.append((hoja['columnas'][codigo][k], v))
                por_columna.append(v if not error else None)
            est['notas'][codigo] = lista
            promedios[codigo] = _comp.promedio_componente(
                valores_por_nodo(por_columna, hoja['nodos'].get(codigo)), nodos_vigentes[codigo])
            hoja['notas'] += len(lista)
        if c_fallas:
            crudo = ws.cell(fila, c_fallas).value
            v = a_decimal(crudo)
            est['fallas'] = int(v) if v is not None and v >= 0 else 0
        # ¿Cambia algo frente a la plataforma?
        cambia = est['fallas'] != (fallas_actuales.get(est_id) or 0)
        for codigo in mapa:
            antes = sorted((d, Decimal(v)) for d, v in actuales[codigo].get(est_id, []))
            despues = sorted(est['notas'][codigo])
            cambia = cambia or antes != despues
        est['cambia'] = cambia
        est['definitiva'] = _definitiva(promedios, activos)
        est['definitiva_antes'] = def_actual.get(est_id)
        hoja['cambian'] += 1 if cambia else 0
        hoja['estudiantes'].append(est)
        fila += 1
    # Estudiantes que están hoy en el curso y no en este Excel: llegaron
    # después de descargarlo. No se toca lo suyo, pero se avisa.
    faltan = [f'{e.user.last_name} {e.user.first_name}'.strip().upper() or e.user.username
              for eid, e in validos.items() if eid not in vistos]
    hoja['faltan'] = faltan
    # Columnas renombradas o agregadas también son un cambio.
    for codigo in mapa:
        actuales_col = columnas_del_plan(asignacion, periodo, codigo)
        if hoja['columnas'][codigo] != actuales_col:
            hoja['plan_cambia'] = True
        elif codigo in hoja['nodos'] and hoja['nodos'][codigo] != nodos_de_columnas(
                asignacion, periodo, codigo, actuales_col, nodos_vigentes[codigo]):
            hoja['plan_cambia'] = True
    return hoja


def a_sesion(resultado):
    """Lo leído, en algo que cabe en la sesión (sin Decimal)."""
    def conv(x):
        if isinstance(x, Decimal):
            return str(x)
        if isinstance(x, dict):
            return {k: conv(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [conv(v) for v in x]
        return x
    return conv(resultado)


def aplicar(resultado, colegio, usuario):
    """Guarda lo leído. Vuelve a verificar permisos: la sesión no es fuente de verdad."""
    from .columnas import guardar_plan
    from .guardar import guardar_estudiante
    from django.db import transaction

    resumen = []
    for hoja in resultado.get('hojas', []):
        if hoja.get('estado') != 'ok':
            continue
        asignacion = AsignacionDocente.objects.filter(id=hoja['asignacion'], colegio=colegio).first()
        periodo = PeriodoAcademico.objects.filter(id=hoja['periodo'], colegio=colegio).first()
        if asignacion is None or periodo is None or not periodo.esta_activo:
            continue
        if not (es_admin_usuario(usuario) or (asignacion.docente_id and asignacion.docente.user_id == usuario.id)):
            continue
        validos = {e.id: e for e in estudiantes_de(asignacion, periodo)}
        guardados = 0
        with transaction.atomic():
            for codigo, columnas in hoja.get('columnas', {}).items():
                guardar_plan(asignacion, periodo, codigo, columnas, (hoja.get('nodos') or {}).get(codigo))
            for est in hoja.get('estudiantes', []):
                e = validos.get(est['id'])
                if e is None or not est.get('cambia'):
                    continue
                notas = {c: [{'descripcion': d, 'valor': v} for d, v in lista]
                         for c, lista in est.get('notas', {}).items()}
                guardar_estudiante(colegio, asignacion, periodo, e, notas, inasistencias=est.get('fallas'))
                guardados += 1
            if hoja.get('plan_cambia'):
                # Columnas renombradas o de otro nodo: los promedios de todos se recalculan.
                from .guardar import recalcular_definitivas
                recalcular_definitivas(asignacion)
        resumen.append((hoja.get('nombre') or hoja.get('titulo'), guardados))
    return resumen
