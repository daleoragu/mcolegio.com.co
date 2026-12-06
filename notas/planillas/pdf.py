# notas/planillas/pdf.py
"""La planilla de notas en PDF: la misma información del Excel y de la planilla
en línea (columnas con nombre, promedio por componente, final, desempeño y
fallas), lista para imprimir y firmar."""
from decimal import Decimal, ROUND_HALF_UP

from django.template.loader import render_to_string
from django.utils import timezone

from ..models.academicos import InasistenciasManualesPeriodo
from .columnas import configuracion, plan_completo, promedio_de_fila, tramos_de_nodos
from .excel import aprobacion_de, escala_de, estudiantes_de
from .guardar import CENTESIMA


def _desempeno(nota, escala):
    # Con el valor que se imprime (una décima): 4.54 sale «4,5» y debe decir ALTO,
    # aunque la escala salte de 4.5 a 4.6.
    nota = nota.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
    for desde, hasta, nombre in escala:
        if desde <= nota <= hasta:
            return nombre
    return ''


def datos_planilla(colegio, periodo, asignacion, config=None, escala=None):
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

    componentes = [{'codigo': c, 'nombre': d['nombre'], 'peso': pct(d['peso']), 'columnas': d['columnas'],
                    # Nodos del componente con las columnas que abarca cada uno (para el encabezado).
                    'nodos': [{'nombre': n, 'peso': pct(w), 'columnas': k2 - k1 + 1}
                              for n, w, k1, k2 in tramos_de_nodos(d)] if d.get('nodos') else []}
                   for c, d in plan.items()]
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
            celdas.append({'notas': valores, 'promedio': prom})
        final = total.quantize(CENTESIMA, rounding=ROUND_HALF_UP) if alguna else None
        filas.append({
            'n': i, 'nombre': f'{est.user.last_name} {est.user.first_name}'.strip().upper() or est.user.username,
            'componentes': celdas, 'final': final,
            'desempeno': _desempeno(final, escala) if final is not None else '',
            # En rojo lo que queda por debajo de la nota de aprobación del colegio, se llame como se llame.
            'pierde': final is not None and final.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP) < aprobacion,
            'fallas': fallas.get(est.id, ''), 'inclusion': getattr(est, 'es_inclusion', False),
        })
    total_columnas = sum(len(c['columnas']) + 1 for c in componentes)
    return {'asignacion': asignacion, 'componentes': componentes, 'filas': filas, 'hay_nodos': hay_nodos,
            'total_columnas': total_columnas, 'escala': escala,
            'docente': asignacion.docente.user.get_full_name() if asignacion.docente_id else ''}


def generar(request, colegio, periodo, asignaciones):
    """Bytes del PDF con una página (o más) por asignación."""
    from weasyprint import HTML
    config = configuracion(colegio)
    # Cada asignación con su escala (la especial de la materia, si tiene).
    planillas = [datos_planilla(colegio, periodo, a, config) for a in asignaciones]
    escala = planillas[0]['escala'] if planillas else []
    from .columnas import estilo_de
    html = render_to_string('notas/planillas/planilla_notas_pdf.html', {
        'colegio': colegio, 'periodo': periodo, 'planillas': planillas, 'escala': escala,
        'estilo': estilo_de(colegio, request.user, config)[0],
        'generado': timezone.localtime(),
    })
    return HTML(string=html, base_url=request.build_absolute_uri('/')).write_pdf()
