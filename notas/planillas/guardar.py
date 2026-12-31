# notas/planillas/guardar.py
"""Guardar las notas de un estudiante y calcular su definitiva del periodo.

Es la regla que usaba la planilla en línea, sacada aquí para que la subida
del Excel la use tal cual. Si mañana cambia la forma de calcular, cambia en
un solo lugar y la planilla en línea y el Excel siguen dando lo mismo.

La regla:
  * Una nota vale si está dentro de la escala de valoración del colegio (de 1 a
    5 si no ha declarado ninguna). Las demás (vacías, fuera de rango, texto) no se
    guardan.
  * El promedio de cada componente es el de sus notas válidas, a 2 decimales;
    sin notas, 0. Si el docente partió el componente en nodos, es el promedio
    de cada nodo por su peso (notas/componentes.py · promedio_componente).
  * La definitiva es la suma de cada promedio por su porcentaje, a 2 decimales.
  * Un componente con 0 % no se toca.
"""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from ..models.academicos import Calificacion, InasistenciasManualesPeriodo, NotaDetallada
from .. import componentes as _comp

# Solo para cuando no hay colegio a mano; lo normal es rango(colegio).
MINIMA = Decimal('1')
MAXIMA = Decimal('5')


def rango(colegio):
    """(mínima, máxima) de la escala que declaró el colegio."""
    if colegio is None:
        return MINIMA, MAXIMA
    from ..boletin.ponderacion import rango_notas
    return rango_notas(colegio)
CENTESIMA = Decimal('0.01')


def a_decimal(valor):
    """'4,5' -> Decimal('4.5'); lo que no sea número -> None."""
    if valor is None:
        return None
    if isinstance(valor, (int, float, Decimal)) and not isinstance(valor, bool):
        try:
            return Decimal(str(valor))
        except InvalidOperation:
            return None
    texto = str(valor).strip().replace(',', '.')
    if not texto:
        return None
    try:
        return Decimal(texto)
    except InvalidOperation:
        return None


LARGO_OBSERVACION = 600


def limpiar_observacion(texto):
    """Sin espacios de sobra y con un tope razonable para el boletín."""
    return ' '.join(str(texto or '').split())[:LARGO_OBSERVACION]


def es_nota_valida(valor, limites=None):
    minima, maxima = limites or (MINIMA, MAXIMA)
    v = a_decimal(valor)
    return v is not None and minima <= v <= maxima


def guardar_componente(colegio, estudiante, asignacion, periodo, codigo, notas, limites=None):
    """Reemplaza las notas de un componente y devuelve su promedio.

    notas: [{'descripcion': 'Taller 1', 'valor': '4,5'}, …] o [(desc, valor), …]
    """
    cal, _ = Calificacion.objects.get_or_create(
        colegio=colegio, estudiante=estudiante, materia=asignacion.materia, periodo=periodo,
        tipo_nota=codigo, defaults={'valor_nota': Decimal('0.0'), 'docente': asignacion.docente})
    cal.notas_detalladas.all().delete()
    minima, maxima = limites or rango(colegio)

    nuevas = []
    for n in notas:
        desc, valor = (n.get('descripcion'), n.get('valor')) if isinstance(n, dict) else n
        v = a_decimal(valor)
        if v is None or not (minima <= v <= maxima):
            continue
        nuevas.append(NotaDetallada(colegio=colegio, calificacion_promedio=cal,
                                    descripcion=(str(desc or '').strip() or f'Nota {len(nuevas) + 1}')[:100],
                                    valor_nota=v))
    if nuevas:
        NotaDetallada.objects.bulk_create(nuevas)
    # Media simple, o por nodos si el docente partió el componente (columnas.promedio_notas).
    from .columnas import promedio_notas
    promedio = promedio_notas(asignacion, periodo, codigo, [(n.descripcion, n.valor_nota) for n in nuevas],
                              estudiante.id)
    cal.valor_nota = promedio.quantize(CENTESIMA, rounding=ROUND_HALF_UP)
    cal.save()
    return cal.valor_nota


def _valoracion_directa(colegio, asignacion, periodo, estudiante, por_codigo, limites):
    """En preescolar, la definitiva de un estudiante valorado con caritas (sin notas en la planilla) cuando la
    planilla llega vacía para él: guardarla no le borra la valoración. None en los demás casos."""
    if asignacion.curso.nivel != 'PRE':
        return None
    for notas in por_codigo.values():
        if any(es_nota_valida(n.get('valor') if isinstance(n, dict) else n[1], limites) for n in notas or []):
            return None
    suyas = Calificacion.objects.filter(colegio=colegio, estudiante=estudiante, materia=asignacion.materia, periodo=periodo)
    if suyas.filter(notas_detalladas__isnull=False).exists():
        return None                     # tenía notas y el docente las quitó: se recalcula como siempre
    prom = suyas.filter(tipo_nota='PROM_PERIODO').first()
    return prom.valor_nota if prom and prom.valor_nota else None


def guardar_estudiante(colegio, asignacion, periodo, estudiante, notas_por_componente,
                       inasistencias=None, observacion_inclusion=None, observacion=None):
    """Guarda todo lo de un estudiante y devuelve su definitiva del periodo.

    notas_por_componente: {código: [...]} con los componentes del colegio (las
    claves también pueden venir en minúscula, como las manda la planilla en línea).
    observacion: texto libre de la asignatura; None = no se toca (el Excel no la trae).
    """
    por_codigo = {k.upper(): v for k, v in (notas_por_componente or {}).items()}
    definitiva = Decimal('0')
    limites = rango(colegio)
    directa = _valoracion_directa(colegio, asignacion, periodo, estudiante, por_codigo, limites)
    for codigo, porcentaje in _comp.pesos(asignacion).items() if directa is None else ():
        peso = Decimal(porcentaje) / Decimal(100)
        if peso <= 0:
            continue
        promedio = guardar_componente(colegio, estudiante, asignacion, periodo, codigo,
                                      por_codigo.get(codigo, []), limites)
        definitiva += promedio * peso

    defaults = {'valor_nota': definitiva.quantize(CENTESIMA, rounding=ROUND_HALF_UP) if directa is None else directa,
                'docente': asignacion.docente}
    if observacion_inclusion is not None:
        defaults['observacion_inclusion'] = observacion_inclusion
    if observacion is not None:
        defaults['observacion'] = limpiar_observacion(observacion)
    definitiva_obj, _ = Calificacion.objects.update_or_create(
        colegio=colegio, estudiante=estudiante, materia=asignacion.materia, periodo=periodo,
        tipo_nota='PROM_PERIODO', defaults=defaults)
    if definitiva_obj.observacion_inclusion is None:      # el boletín espera texto, no NULL
        Calificacion.objects.filter(pk=definitiva_obj.pk).update(observacion_inclusion='')
    if observacion_inclusion:
        # Lo mismo queda en el PIAR del estudiante (objetivos de la asignatura en el periodo)
        from ..inclusion_piar import planilla_a_piar
        planilla_a_piar(colegio, estudiante, asignacion.materia, periodo, observacion_inclusion, asignacion.docente)

    if inasistencias is not None:
        try:
            cantidad = max(0, int(Decimal(str(inasistencias).strip() or '0')))
        except (InvalidOperation, ValueError):
            cantidad = 0
        InasistenciasManualesPeriodo.objects.update_or_create(
            colegio=colegio, estudiante=estudiante, asignacion=asignacion, periodo=periodo,
            defaults={'cantidad': cantidad})
    return defaults['valor_nota']


def recalcular_definitivas(asignacion):
    """Vuelve a calcular, en los periodos abiertos, el promedio de cada componente
    (con sus nodos, si los tiene) y la definitiva, sin tocar las notas. Sirve después
    de cambiar los nodos. Un componente sin notas detalladas (traído de otro sistema)
    se deja como está. Solo cambia definitivas que ya existían. Devuelve cuántas cambió."""
    from ..models.academicos import PeriodoAcademico
    from .columnas import promedio_notas
    colegio = asignacion.colegio
    pesos = {c: Decimal(p) / Decimal(100) for c, p in _comp.pesos(asignacion).items() if p > 0}
    nodos = {c: _comp.nodos_de(asignacion, c) for c in pesos}
    periodos = PeriodoAcademico.objects.filter(colegio=colegio, esta_activo=True)
    base = Calificacion.objects.filter(colegio=colegio, materia=asignacion.materia, periodo__in=periodos,
                                       estudiante__curso=asignacion.curso)
    componentes = {}
    for cal in base.filter(tipo_nota__in=list(pesos)).prefetch_related('notas_detalladas').select_related('periodo'):
        detalle = [(n.descripcion, n.valor_nota) for n in cal.notas_detalladas.all()]
        valor = cal.valor_nota or Decimal('0')
        if detalle:
            nuevo = promedio_notas(asignacion, cal.periodo, cal.tipo_nota, detalle, cal.estudiante_id,
                                   nodos[cal.tipo_nota])
            if nuevo != valor:
                Calificacion.objects.filter(pk=cal.pk).update(valor_nota=nuevo)
                valor = nuevo
        componentes.setdefault((cal.estudiante_id, cal.periodo_id), {})[cal.tipo_nota] = valor
    cambiadas = 0
    for cal in base.filter(tipo_nota='PROM_PERIODO'):
        notas = componentes.get((cal.estudiante_id, cal.periodo_id))
        if not notas:
            continue        # sin componentes (valoración directa de preescolar, Excel viejo): se deja como está
        nueva = sum((notas.get(c, Decimal('0')) * p for c, p in pesos.items()), Decimal('0'))
        nueva = nueva.quantize(CENTESIMA, rounding=ROUND_HALF_UP)
        if cal.valor_nota != nueva:
            Calificacion.objects.filter(pk=cal.pk).update(valor_nota=nueva)
            cambiadas += 1
    return cambiadas


def cambiar_nodos(asignacion, codigo, nodos):
    """Guarda los nodos (ya validados) de un componente y acomoda los planes de los
    periodos abiertos: las columnas de un nodo que se renombró o quitó toman el reparto
    por defecto. nodos = [] quita los nodos. No recalcula: llame recalcular_definitivas."""
    from ..models.academicos import PlanNotas
    from .columnas import guardar_plan
    todos = dict(asignacion.nodos) if isinstance(asignacion.nodos, dict) else {}
    if nodos:
        todos[codigo] = nodos
    else:
        todos.pop(codigo, None)
    asignacion.nodos = todos
    asignacion.save(update_fields=['nodos'])
    for plan in PlanNotas.objects.filter(asignacion=asignacion, componente=codigo, periodo__esta_activo=True):
        guardar_plan(asignacion, plan.periodo, codigo, plan.columnas, plan.nodos)
