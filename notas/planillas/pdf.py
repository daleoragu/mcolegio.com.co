# notas/planillas/pdf.py
"""La planilla de notas en PDF: la misma información del Excel y de la planilla
en línea (columnas con nombre, promedio por componente, final, desempeño y
fallas), lista para imprimir y firmar."""
from decimal import Decimal, ROUND_HALF_UP

from django.template.loader import render_to_string
from django.utils import timezone

from ..models.academicos import InasistenciasManualesPeriodo
from .columnas import configuracion, plan_completo, promedio_de_fila, tramos_de_nodos
from .excel import _mezclar, aprobacion_de, codigos_de_notas, color_componente, escala_de, estudiantes_de
from .guardar import CENTESIMA


def _desempeno(nota, escala):
    # Con el valor que se imprime (una décima): 4.54 sale «4,5» y debe decir ALTO,
    # aunque la escala salte de 4.5 a 4.6.
    nota = nota.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
    for desde, hasta, nombre in escala:
        if desde <= nota <= hasta:
            return nombre
    return ''


# Ancho de la columna del estudiante en el PDF (px) y letra normal (pt): un nombre más
# largo se imprime con letra más pequeña para que quepa completo, sin cortarlo.
ANCHO_NOMBRE, LETRA = 210, 8.0


def _tam_nombre(nombre, ancho=ANCHO_NOMBRE):
    # Mayúsculas en Arial: ~0,68 em por letra; 1 pt = 1,333 px; 6 px de relleno.
    cabe = (ancho - 6) / (max(len(nombre), 1) * 0.68 * 1.333)
    return f'{max(5.0, min(LETRA, cabe)):.1f}'


# Anchos (px) de las celdas: la nota «4,5» cabe en 24 px; el «Def» y cada promedio, en 28.
ANCHO_NOTA, ANCHO_DEF = 24, 28


def _necesita(texto, px_letra):
    """Ancho para un título que puede partirse en dos renglones (sin cortar palabras)."""
    palabra = max((len(p) for p in texto.split()), default=0)
    return max(palabra * px_letra, len(texto) * px_letra / 2) + 6


def _repartir(anchos, desde, hasta, falta):
    if falta > 0:
        for k in range(desde, hasta + 1):
            anchos[k] += falta / (hasta - desde + 1)


def anchos_columnas(componente, al_final=False):
    """El ancho de cada columna de nota: lo justo para la nota, salvo que el título del
    componente o de un nodo necesite más (se reparte entre sus columnas)."""
    n = len(componente['columnas'])
    anchos = [ANCHO_NOTA] * n
    k = 0
    for nodo in componente['nodos']:
        _repartir(anchos, k, k + nodo['columnas'] - 1,
                  _necesita(f"{nodo['nombre']} ({nodo['peso']}%)", 4.6) - ANCHO_NOTA * nodo['columnas'])
        k += nodo['columnas']
    if n:
        hay = sum(anchos) + (0 if al_final else ANCHO_DEF)
        _repartir(anchos, 0, n - 1, _necesita(f"{componente['nombre']} ({componente['peso']}%)", 5.4) - hay)
    return [round(a) for a in anchos]


def a_la_hoja(anchos, disponible, minimo):
    """Reparte el ancho de la hoja entre las columnas de notas, en proporción a lo que cada una
    necesita: con pocas notas se ensanchan hasta llenar la hoja; con muchas se angostan (sin bajar
    de `minimo`) para que quepan. Así la tabla ocupa siempre todo el ancho."""
    total = sum(anchos)
    if not total or disponible <= 0:
        return list(anchos)
    salida = [a * disponible / total for a in anchos]
    if min(salida) < minimo:
        # Las que quedarían muy angostas se quedan en el mínimo; el resto se reparte entre las demás.
        fijas = [a * disponible / total < minimo for a in anchos]
        libre = disponible - minimo * sum(fijas)
        resto = sum(a for a, f in zip(anchos, fijas) if not f)
        salida = [minimo if f else (a * libre / resto if resto and libre > 0 else minimo)
                  for a, f in zip(anchos, fijas)]
    return salida


# Ancho útil de la hoja carta horizontal (279,4 − 20 mm de márgenes) en px, y lo que ocupan
# las columnas fijas: N.º, estudiante, final, desempeño y fallas.
ANCHO_HOJA, ANCHO_FIJAS, ANCHO_MINIMO = 975, 20 + 210 + 30 + 60 + 34, 18
# Con muchas notas, la columna del estudiante cede espacio hasta aquí (y el nombre va en letra
# más pequeña) y cada nota puede bajar hasta ANCHO_APRETADO (con letra más pequeña).
NOMBRE_MINIMO, ANCHO_APRETADO = 140, 14


def ajustar_a_hoja(componentes):
    """Pone en cada componente `anchos` (sus notas) y `ancho_prom` (su promedio) en px, de modo
    que entre todas llenen la hoja. Devuelve el ancho de la columna del estudiante y si las
    celdas quedaron apretadas (para usar letra más pequeña)."""
    if not componentes:
        return ANCHO_NOMBRE, False
    base = []
    for c in componentes:
        base += list(c['anchos']) + [ANCHO_DEF]
    nombre, minimo = ANCHO_NOMBRE, ANCHO_MINIMO
    disponible = ANCHO_HOJA - ANCHO_FIJAS
    falta = len(base) * minimo - disponible
    if falta > 0:
        # Primero cede la columna del nombre; si aún no cabe, las notas bajan del mínimo normal.
        cede = min(falta, ANCHO_NOMBRE - NOMBRE_MINIMO)
        nombre -= cede
        disponible += cede
        minimo = max(ANCHO_APRETADO, min(minimo, disponible / len(base)))
    nuevos = a_la_hoja(base, disponible, minimo)
    k = 0
    for c in componentes:
        n = len(c['anchos'])
        c['anchos'] = [round(a, 1) for a in nuevos[k:k + n]]
        c['ancho_prom'] = round(nuevos[k + n], 1)
        k += n + 1
    return nombre, min(nuevos) < 20


def datos_planilla(colegio, periodo, asignacion, config=None, escala=None, al_final=False):
    """Todo lo de una asignación, listo para dibujar."""
    config = config or configuracion(colegio)
    escala = escala or escala_de(colegio, asignacion)
    aprobacion = aprobacion_de(colegio, asignacion)
    estudiantes = estudiantes_de(asignacion, periodo)
    plan = plan_completo(asignacion, periodo, estudiantes, config)
    fallas = dict(InasistenciasManualesPeriodo.objects.filter(
        asignacion=asignacion, periodo=periodo, estudiante__in=estudiantes)
        .values_list('estudiante_id', 'cantidad'))

    def pct(v):
        return format(Decimal(v).normalize(), 'f')

    codigos = codigos_de_notas(plan)
    componentes = [{'codigo': c, 'nombre': d['nombre'], 'peso': pct(d['peso']), 'columnas': d['columnas'],
                    # N1, N2…: en el encabezado va el código; el nombre, en las convenciones de abajo.
                    'codigos': codigos[c],
                    # Un color por componente (el mismo del Excel) y sus tintes.
                    'color': '#' + color_componente(k), 'claro': '#' + _mezclar(color_componente(k), 0.55),
                    'tinte': '#' + _mezclar(color_componente(k), 0.93), 'def': '#' + _mezclar(color_componente(k), 0.8),
                    # Nodos del componente con las columnas que abarca cada uno (para el encabezado).
                    'nodos': [{'nombre': n, 'peso': pct(w), 'columnas': k2 - k1 + 1}
                              for n, w, k1, k2 in tramos_de_nodos(d)] if d.get('nodos') else []}
                   for k, (c, d) in enumerate(plan.items())]
    for comp in componentes:
        comp['anchos'] = anchos_columnas(comp, al_final)
    ancho_nombre, apretada = ajustar_a_hoja(componentes)
    convenciones = []
    for comp, (c, d) in zip(componentes, plan.items()):
        nodos_col = d.get('nodos_columnas') or []
        for k, nombre in enumerate(d['columnas']):
            nodo = nodos_col[k] if k < len(nodos_col) else None
            convenciones.append({'codigo': comp['codigos'][k], 'nombre': nombre, 'color': comp['color'],
                                 'de': comp['nombre'] + (f' · {nodo}' if nodo else '')})
    hay_nodos = any(c['nodos'] for c in componentes)
    filas = []
    for i, est in enumerate(estudiantes, start=1):
        celdas, total, alguna = [], Decimal('0'), False
        for codigo, d in plan.items():
            valores = d['valores'].get(est.id, [None] * len(d['columnas']))
            valores = list(valores) + [None] * (len(d['columnas']) - len(valores))
            validas = [v for v in valores if v is not None]
            # Mismo cálculo que la planilla en línea: con nodos, promedio ponderado de los nodos.
            prom = promedio_de_fila(d, valores) if validas else None
            if validas:
                alguna = True
                total += prom * Decimal(d['peso']) / 100
            celdas.append({'notas': valores, 'promedio': prom,
                           # En rojo, como la final, con el valor que se imprime (una décima).
                           'bajo': prom is not None and prom.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP) < aprobacion})
        final = total.quantize(CENTESIMA, rounding=ROUND_HALF_UP) if alguna else None
        nombre = f'{est.user.last_name} {est.user.first_name}'.strip().upper() or est.user.username
        filas.append({
            'n': i, 'nombre': nombre, 'tam': _tam_nombre(nombre, ancho_nombre),
            'componentes': celdas, 'final': final,
            'desempeno': _desempeno(final, escala) if final is not None else '',
            # En rojo lo que queda por debajo de la nota de aprobación del colegio, se llame como se llame.
            'pierde': final is not None and final.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP) < aprobacion,
            'fallas': fallas.get(est.id, ''), 'inclusion': getattr(est, 'es_inclusion', False),
        })
    total_columnas = sum(len(c['columnas']) + 1 for c in componentes)
    return {'asignacion': asignacion, 'componentes': componentes, 'filas': filas, 'hay_nodos': hay_nodos,
            'ancho_nombre': ancho_nombre, 'apretada': apretada,
            'convenciones': convenciones,
            'total_columnas': total_columnas, 'escala': escala,
            'docente': asignacion.docente.user.get_full_name() if asignacion.docente_id else ''}


def generar(request, colegio, periodo, asignaciones, blanco_negro=False):
    """Bytes del PDF con una página (o más) por asignación. blanco_negro: sin colores de relleno."""
    from weasyprint import HTML
    config = configuracion(colegio)
    # Cada asignación con su escala (la especial de la materia, si tiene).
    from .columnas import estilo_de
    estilo = estilo_de(colegio, request.user, config)[0]
    planillas = [datos_planilla(colegio, periodo, a, config, al_final=estilo == 'final') for a in asignaciones]
    escala = planillas[0]['escala'] if planillas else []
    html = render_to_string('notas/planillas/planilla_notas_pdf.html', {
        'colegio': colegio, 'periodo': periodo, 'planillas': planillas, 'escala': escala,
        'estilo': estilo,
        'generado': timezone.localtime(), 'bn': blanco_negro,
    })
    return HTML(string=html, base_url=request.build_absolute_uri('/')).write_pdf()
