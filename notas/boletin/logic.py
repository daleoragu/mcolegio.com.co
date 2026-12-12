# notas/boletin/logic.py
# Este módulo contiene la lógica de negocio para calcular los datos de los boletines.

from ..anos import con_carga_del_ano
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from ..models import (
    Estudiante, Calificacion, IndicadorLogroPeriodo, Asistencia, InasistenciasManualesPeriodo,
    AsignacionDocente, AreaConocimiento, Materia, ConfiguracionSistema,
    PeriodoAcademico, FichaEstudiante, PonderacionAreaMateria, EscalaValoracion
)
from .ponderacion import ajustes as ajustes_colegio, calculo_en_lote, definitiva_anual, recordar
from .. import componentes as _comp
from .. import escalas
from ..pesos_area import pesos_areas
from django.db.models import Prefetch



def _coma(valor, decimales=1):
    """4.80 -> «4,8» (como el filtro coma_decimal de los boletines)."""
    try:
        return f"{Decimal(valor):.{decimales}f}".replace('.', ',')
    except Exception:
        return str(valor)

def estudiantes_del_curso_en(colegio, curso, ano_lectivo):
    """Los estudiantes que estuvieron en `curso` el año `ano_lectivo`.

    Mientras el año no se ha promovido son los que hoy están en el curso,
    como siempre. Después de la promoción, esos ya pasaron a otro curso (o se
    graduaron), así que se toman del historial que la promoción dejó escrito.
    Sin esto, el boletín de un año pasado saldría con los estudiantes de hoy.
    """
    from django.db.models import Q

    from ..models import HistorialMatricula

    # Los que terminaron el año ahí (también los que se graduaron o ya no siguen: ese año sí lo cursaron)
    # MÁS los que todavía están en el curso con ese año: un curso que aún no se promueve, o un estudiante
    # que no se promovió con los demás. Los que llegaron de otro curso por la promoción traen el año
    # siguiente (Estudiante.ano_curso) y no entran.
    promovidos = HistorialMatricula.objects.filter(colegio=colegio, curso=curso, ano_lectivo=ano_lectivo)
    ya_en_historial = HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo=ano_lectivo)
    hoy = (Q(curso=curso, is_active=True) & (Q(ano_curso=ano_lectivo) | Q(ano_curso__isnull=True))
           & ~Q(id__in=ya_en_historial.values('estudiante_id')))
    return Estudiante.objects.filter(
        Q(id__in=promovidos.values('estudiante_id')) | hoy, colegio=colegio,
    ).select_related('user').order_by('user__last_name', 'user__first_name')


def _get_valoracion(colegio, nota, materia_id=None, grado=None, niveles=None):
    """
    Devuelve la valoración cualitativa según la escala que rige: la de la materia
    en ese grado si tiene una escala especial, si no la del colegio (notas/escalas.py).
    """
    return escalas.de(colegio).desempeno(nota, materia_id, grado, niveles=niveles)


def _umbral(colegio, materia_id, grado):
    """Por debajo de esta nota la materia se pierde: 3.0 de siempre, o el piso de su escala especial."""
    esc = escalas.de(colegio)
    return esc.aprobacion(materia_id, grado) if esc.es_especial(materia_id, grado) else Decimal('3.0')


def _area_en_bajo(colegio, desempeno, nota, niveles):
    esc = escalas.de(colegio)
    if niveles is esc.general:
        return desempeno == 'BAJO'
    return esc.pierde(nota, niveles=niveles)

@calculo_en_lote
@con_carga_del_ano
def get_datos_boletin_curso(colegio, curso, periodo, estudiante_especifico=None):
    """
    Calcula los datos de los boletines para un curso y periodo, incluyendo
    el promedio acumulado por materia y por área.
    """
    codigos_boletin = _comp.codigos(colegio)   # los componentes del colegio, en su orden
    if estudiante_especifico:
        estudiantes = [estudiante_especifico]
    else:
        estudiantes = estudiantes_del_curso_en(colegio, curso, periodo.ano_lectivo)

    materias_del_curso_ids = AsignacionDocente.objects.filter(curso=curso, colegio=colegio).values_list('materia_id', flat=True).distinct()
    materias_del_curso = Materia.objects.filter(id__in=materias_del_curso_ids, colegio=colegio)
    asignaciones_map = {a.materia_id: a for a in AsignacionDocente.objects.filter(curso=curso, colegio=colegio)}

    areas = AreaConocimiento.objects.filter(colegio=colegio, materias__in=materias_del_curso).distinct().prefetch_related(
        Prefetch('materias', queryset=materias_del_curso.order_by('nombre'), to_attr='materias_del_area_ordenadas')
    ).order_by('nombre')

    # Pesos de cada materia en su área: los del grado del curso, si los tiene; si no, los generales.
    ponderaciones_map = pesos_areas(colegio, curso.grado, materias_del_curso)

    periodos_transcurridos = PeriodoAcademico.objects.filter(
        colegio=colegio, ano_lectivo=periodo.ano_lectivo, orden__lte=periodo.orden
    ).order_by('orden')

    # Traemos las calificaciones completas para obtener el valor_nota y la observacion_inclusion
    calificaciones_acumuladas = Calificacion.objects.filter(
        colegio=colegio, estudiante__in=estudiantes, materia_id__in=materias_del_curso_ids,
        periodo__in=periodos_transcurridos, tipo_nota__in=['PROM_PERIODO', 'NIVELACION']
    )

    calificaciones_pivot_acum = defaultdict(lambda: defaultdict(dict))
    for cal in calificaciones_acumuladas:
        key = (cal.estudiante_id, cal.materia_id, cal.periodo_id)
        if cal.tipo_nota == 'PROM_PERIODO':
            calificaciones_pivot_acum[key]['prom'] = cal.valor_nota
        elif cal.tipo_nota == 'NIVELACION':
            calificaciones_pivot_acum[key]['niv'] = cal.valor_nota
    
    datos_completos_estudiantes = []
    UMBRAL_APROBACION = Decimal('3.0')

    # Indicadores del PIAR: si al estudiante de inclusión no le escribieron indicadores propios en la planilla,
    # el boletín usa los objetivos de aprendizaje de su PIAR en esa asignatura y periodo (no los del curso).
    objetivos_piar = {}
    try:
        from piar.models import AjustePiar
        for aj in AjustePiar.objects.filter(piar__colegio=colegio, periodo=periodo, no_requiere=False,
                                            piar__estudiante__in=[e for e in estudiantes if getattr(e, 'es_inclusion', False)]
                                            ).exclude(objetivos='').values('piar__estudiante_id', 'materia_id', 'objetivos'):
            objetivos_piar[(aj['piar__estudiante_id'], aj['materia_id'])] = aj['objetivos']
    except Exception:
        objetivos_piar = {}

    for estudiante in estudiantes:
        datos_estudiante = {
            'estudiante': estudiante, 'promedio_general': Decimal('0.0'), 'total_ih': 0,
            'areas': [], 'contador_rendimiento_areas': defaultdict(int), 'detalle_areas_reprobadas': {}
        }
        suma_ponderada_periodo = Decimal('0.0')

        for area in areas:
            datos_area = { 'nombre': area.nombre, 'materias': [], 'nota_final_area': None, 'desempeno_area': '', 'estado_color_css_class': '', 'nota_final_area_acumulada': None }
            suma_ponderada_area_periodo, suma_pesos_area_periodo = Decimal('0.0'), Decimal('0.0')
            suma_ponderada_area_acum, suma_pesos_area_acum = Decimal('0.0'), Decimal('0.0')
            materias_reprobadas_en_area = []

            for materia in area.materias_del_area_ordenadas:
                asignacion = asignaciones_map.get(materia.id)
                if not asignacion: continue

                promedia_boletin = getattr(materia, 'promedia_en_boletin', True)

                # Lógica para el periodo actual
                notas_materia_periodo = Calificacion.objects.filter(estudiante=estudiante, materia=materia, periodo=periodo, colegio=colegio)
                definitiva_obj = notas_materia_periodo.filter(tipo_nota='PROM_PERIODO').first()
                definitiva_valor_periodo = definitiva_obj.valor_nota if definitiva_obj else None
                
                # EXTRAYENDO LA OBSERVACIÓN DE INCLUSIÓN Y CONVIRTIENDOLA EN LISTA
                observacion_inclusion_actual = (definitiva_obj.observacion_inclusion if definitiva_obj else "") or ""  # puede venir NULL (Excel, registros viejos)
                lista_obs_inclusion = [obs.strip() for obs in observacion_inclusion_actual.split('\n') if obs.strip()]
                if not lista_obs_inclusion and getattr(estudiante, 'es_inclusion', False):
                    from ..inclusion_piar import lineas
                    lista_obs_inclusion = lineas(objetivos_piar.get((estudiante.id, materia.id), ''))

                if definitiva_valor_periodo is not None and definitiva_valor_periodo < _umbral(colegio, materia.id, curso.grado):
                    materias_reprobadas_en_area.append(materia.nombre)

                peso = ponderaciones_map.get((area.id, materia.id))
                
                # SÓLO PONDERA SI ESTÁ MARCADA PARA PROMEDIAR
                if promedia_boletin and definitiva_valor_periodo is not None and peso is not None:
                    suma_ponderada_area_periodo += (Decimal(definitiva_valor_periodo) * peso)
                    suma_pesos_area_periodo += peso
                
                # Lógica para el acumulado de la materia
                notas_materia_acum = []
                for p_acum in periodos_transcurridos:
                    cal_data = calificaciones_pivot_acum.get((estudiante.id, materia.id, p_acum.id), {})
                    nota_final = cal_data.get('niv') or cal_data.get('prom')
                    if nota_final is not None:
                        notas_materia_acum.append(Decimal(nota_final))
                
                definitiva_acumulada = (sum(notas_materia_acum) / len(notas_materia_acum)) if notas_materia_acum else None
                if definitiva_acumulada is not None:
                    definitiva_acumulada = definitiva_acumulada.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
                    if promedia_boletin and peso is not None:
                        suma_ponderada_area_acum += (definitiva_acumulada * peso)
                        suma_pesos_area_acum += peso

                valoracion_cualitativa = _get_valoracion(colegio, definitiva_valor_periodo, materia.id, curso.grado)
                fallas = Asistencia.objects.filter(estudiante=estudiante, asignacion=asignacion, estado='A', fecha__range=(periodo.fecha_inicio, periodo.fecha_fin), colegio=colegio)
                inasistencias = fallas.count()
                inasistencias_excusa = fallas.filter(justificada=True).count() if inasistencias else 0
                # Las que el docente escribió en la planilla (columna «Inasistencias»): antes el boletín solo contaba
                # la asistencia tomada día a día y salía 0. Se toma la mayor de las dos (la planilla crea el registro
                # en 0 al abrirse: ese 0 no debe tapar las fallas tomadas en Asistencia).
                manual = InasistenciasManualesPeriodo.objects.filter(
                    estudiante=estudiante, asignacion=asignacion, periodo=periodo, colegio=colegio).values_list('cantidad', flat=True).first()
                if manual is not None and manual > inasistencias:
                    inasistencias = manual
                inasistencias_excusa = min(inasistencias_excusa, inasistencias)

                datos_materia = {
                    'nombre': materia.nombre, 'ih': asignacion.intensidad_horaria_semanal, 'docente': asignacion.docente,
                    'materia': materia,
                    'ser': notas_materia_periodo.filter(tipo_nota='SER').first(), 'sab': notas_materia_periodo.filter(tipo_nota='SABER').first(),
                    'hac': notas_materia_periodo.filter(tipo_nota='HACER').first(), 'def': definitiva_valor_periodo,
                    # Una nota por cada componente del colegio, en el orden del encabezado.
                    'comps': [notas_materia_periodo.filter(tipo_nota=c).first() for c in codigos_boletin],
                    'def_acumulada': definitiva_acumulada,
                    'v_n': valoracion_cualitativa, 'inasistencias': inasistencias,
                    'inasistencias_excusa': inasistencias_excusa,
                    'logros': IndicadorLogroPeriodo.objects.filter(asignacion=asignacion, periodo=periodo, colegio=colegio),
                    'promedia': promedia_boletin,
                    # LA VARIABLE CLAVE QUE LE FALTABA AL BOLETÍN:
                    'observacion_inclusion': lista_obs_inclusion,
                    'observacion': (definitiva_obj.observacion if definitiva_obj else '') or '',
                }
                datos_area['materias'].append(datos_materia)

                # LÓGICA DE PROMEDIO GENERAL CON IHS=0 (Y RESPETANDO SI PROMEDIA O NO)
                if promedia_boletin and definitiva_valor_periodo is not None:
                    ih_efectiva = asignacion.intensidad_horaria_semanal if asignacion.intensidad_horaria_semanal > 0 else 1
                    suma_ponderada_periodo += (Decimal(definitiva_valor_periodo) * ih_efectiva)
                    datos_estudiante['total_ih'] += ih_efectiva

            if suma_pesos_area_periodo > 0:
                nota_area = (suma_ponderada_area_periodo / suma_pesos_area_periodo).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
                niveles_area = escalas.de(colegio).niveles_area(
                    [m.id for m in area.materias_del_area_ordenadas if m.id in asignaciones_map], curso.grado)
                desempeno_nombre = _get_valoracion(colegio, nota_area, niveles=niveles_area)
                datos_area.update({'nota_final_area': nota_area, 'desempeno_area': desempeno_nombre})

                if desempeno_nombre:
                    datos_estudiante['contador_rendimiento_areas'][desempeno_nombre] += 1
                    if _area_en_bajo(colegio, desempeno_nombre, nota_area, niveles_area):
                        datos_area['estado_color_css_class'] = 'desempeno-reprobado'
                        datos_estudiante['detalle_areas_reprobadas'][area.nombre] = materias_reprobadas_en_area
                    else:
                        datos_area['estado_color_css_class'] = 'desempeno-aprobado'
            
            if suma_pesos_area_acum > 0:
                nota_area_acum = (suma_ponderada_area_acum / suma_pesos_area_acum).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
                datos_area['nota_final_area_acumulada'] = nota_area_acum

            if datos_area['materias']:
                # Ordenar materias: las que SÍ promedian primero, las informativas al final
                datos_area['materias'].sort(key=lambda m: (not m['promedia'], m['nombre']))
                # Marcar si toda el área es informativa
                datos_area['es_informativa'] = all(not m['promedia'] for m in datos_area['materias'])
                datos_area['colapsada'] = (ajustes_colegio(colegio).colapsar_area_unica
                                           and len(datos_area.get('materias', [])) == 1)
                datos_estudiante['areas'].append(datos_area)

        # Ordenar áreas: primero las académicas, de últimas las informativas
        datos_estudiante['areas'].sort(key=lambda a: (a.get('es_informativa', False), a['nombre']))

        if datos_estudiante['total_ih'] > 0:
            promedio = suma_ponderada_periodo / datos_estudiante['total_ih']
            datos_estudiante['promedio_general'] = promedio.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        
        datos_completos_estudiantes.append(datos_estudiante)

    if not estudiante_especifico:
        from ..inclusion import asignar_puestos
        asignar_puestos(datos_completos_estudiantes, colegio, lambda e: e['promedio_general'],
                        lambda e: e['estudiante'], 'puesto')
        datos_completos_estudiantes.sort(key=lambda e: (e['estudiante'].user.last_name, e['estudiante'].user.first_name))

    return datos_completos_estudiantes

@calculo_en_lote
@con_carga_del_ano
def get_datos_boletin_final(colegio, curso, ano_lectivo, estudiante_especifico=None):
    promedio_minimo = None
    try:
        config = ConfiguracionSistema.objects.get(colegio=colegio)
        max_areas_reprobadas = config.max_areas_reprobadas
        promedio_minimo = config.promedio_minimo_promocion
    except ConfiguracionSistema.DoesNotExist:
        max_areas_reprobadas = 2

    UMBRAL_APROBACION = Decimal('3.0')

    if estudiante_especifico:
        estudiantes = [estudiante_especifico]
    else:
        estudiantes = estudiantes_del_curso_en(colegio, curso, ano_lectivo)

    asignaciones = AsignacionDocente.objects.filter(curso=curso, colegio=colegio).select_related('materia')
    materias_del_curso_ids = [a.materia_id for a in asignaciones]
    asignaciones_map = {a.materia_id: a for a in asignaciones}

    ponderaciones = PonderacionAreaMateria.objects.filter(colegio=colegio, materia_id__in=materias_del_curso_ids).select_related('area')
    pesos_del_grado = pesos_areas(colegio, curso.grado, materias_del_curso_ids)

    areas_data = defaultdict(lambda: {'nombre': '', 'materias': [], 'pesos': {}})
    for p in ponderaciones:
        if p.materia_id in materias_del_curso_ids:
            areas_data[p.area_id]['nombre'] = p.area.nombre
            areas_data[p.area_id]['materias'].append(p.materia_id)
            areas_data[p.area_id]['pesos'][p.materia_id] = pesos_del_grado.get((p.area_id, p.materia_id), p.peso_porcentual)

    sorted_area_ids = sorted(areas_data.keys(), key=lambda k: areas_data[k]['nombre'])

    periodos_del_ano = PeriodoAcademico.objects.filter(ano_lectivo=ano_lectivo, colegio=colegio).order_by('orden')
    nombres_periodos_ordenados = [p.get_nombre_display() for p in periodos_del_ano]

    calificaciones = Calificacion.objects.filter(
        colegio=colegio, estudiante__in=estudiantes, materia_id__in=materias_del_curso_ids,
        periodo__in=periodos_del_ano, tipo_nota__in=['PROM_PERIODO', 'NIVELACION']
    )

    calificaciones_pivot = defaultdict(lambda: defaultdict(dict))
    for cal in calificaciones:
        key = (cal.estudiante_id, cal.materia_id)
        period_key = cal.periodo_id
        if cal.tipo_nota == 'PROM_PERIODO':
            calificaciones_pivot[key][period_key]['prom'] = cal.valor_nota
            # Guardamos la observación de inclusión del último periodo que sí tenga un texto válido
            if getattr(cal, 'observacion_inclusion', None):
                calificaciones_pivot[key]['ultima_observacion_inclusion'] = cal.observacion_inclusion
        elif cal.tipo_nota == 'NIVELACION':
            calificaciones_pivot[key][period_key]['niv'] = cal.valor_nota

    # Notas que puso la comisión de evaluación y promoción: mandan sobre la definitiva del año.
    from ..models import NotaComision
    notas_comision = {(n.estudiante_id, n.materia_id): n for n in NotaComision.objects.filter(
        colegio=colegio, ano_lectivo=ano_lectivo, estudiante__in=estudiantes, materia_id__in=materias_del_curso_ids)}

    boletines_finales = []
    for estudiante in estudiantes:
        datos_estudiante = {
            'estudiante': estudiante, 'areas': [],
            'rendimiento_final_areas': defaultdict(int),
            'areas_reprobadas': 0,
            'detalle_areas_reprobadas': {},
            'promedio_general_final': Decimal('0.0')
        }
        suma_ponderada_final = Decimal('0.0')
        total_ih_anual = 0

        for area_id in sorted_area_ids:
            area_info = areas_data[area_id]
            datos_area_actual = {'nombre': area_info['nombre'], 'materias': [], 'nota_final_area': None, 'desempeno_area': '', 'estado_color_css_class': ''}
            suma_ponderada_area = Decimal('0.0')
            suma_pesos_area = Decimal('0.0')
            materias_reprobadas_en_area = []

            for materia_id in area_info['materias']:
                asignacion = asignaciones_map.get(materia_id)
                if not asignacion: continue

                ih = asignacion.intensidad_horaria_semanal
                promedia_boletin = getattr(asignacion.materia, 'promedia_en_boletin', True)
                
                notas_periodos_display = {}
                
                # Obtenemos la observación consolidada de la materia
                materia_cal_data = calificaciones_pivot.get((estudiante.id, materia_id), {})
                observacion_final_materia = materia_cal_data.get('ultima_observacion_inclusion', "")
                lista_obs_inclusion_final = [obs.strip() for obs in observacion_final_materia.split('\n') if obs.strip()]

                # Las notas se guardan por periodo para poder ponderarlas.
                notas_orig_por_periodo = {}
                notas_rec_por_periodo = {}

                for p in periodos_del_ano:
                    cal_data = materia_cal_data.get(p.id, {})
                    nota_orig = cal_data.get('prom')
                    nota_rec = cal_data.get('niv')

                    # Con coma y un decimal, igual que la definitiva (antes salía «4.80» al lado de «4,8»)
                    display_str = _coma(nota_orig) if nota_orig is not None else "-"
                    if nota_rec is not None:
                        display_str += f" ({_coma(nota_rec)})"
                    notas_periodos_display[p.get_nombre_display()] = display_str

                    notas_orig_por_periodo[p.id] = Decimal(nota_orig) if nota_orig is not None else None
                    nota_final_periodo = nota_rec or nota_orig
                    notas_rec_por_periodo[p.id] = (
                        Decimal(nota_final_periodo) if nota_final_periodo is not None else None)

                definitiva_materia_orig, _ = definitiva_anual(
                    colegio, notas_orig_por_periodo, periodos_del_ano)
                definitiva_materia_rec, periodos_faltantes = definitiva_anual(
                    colegio, notas_rec_por_periodo, periodos_del_ano)
                
                comision = notas_comision.get((estudiante.id, materia_id))
                if comision is not None:
                    definitiva_materia_rec = comision.valor_nota
                    datos_estudiante['por_comision'] = True
                definitiva_para_calculo_area = definitiva_materia_rec
                promedia_boletin = getattr(asignacion.materia, 'promedia_en_boletin', True)

                if definitiva_para_calculo_area is not None and promedia_boletin:
                    # Aplicamos un peso matemático de 1 si la IHS es 0
                    ih_efectiva = ih if ih > 0 else 1
                    suma_ponderada_final += (definitiva_para_calculo_area * ih_efectiva)
                    total_ih_anual += ih_efectiva

                    if definitiva_para_calculo_area < _umbral(colegio, materia_id, curso.grado):
                        materias_reprobadas_en_area.append(asignacion.materia.nombre)

                    peso = area_info['pesos'].get(materia_id)
                    if peso is not None:
                        suma_ponderada_area += (definitiva_para_calculo_area * peso)
                        suma_pesos_area += peso

                valoracion = _get_valoracion(colegio, definitiva_para_calculo_area, materia_id, curso.grado)

                datos_area_actual['materias'].append({
                    'nombre': asignacion.materia.nombre,
                    'materia_id': materia_id,
                    'docente': asignacion.docente,
                    'ih': ih,
                    'notas_periodos': notas_periodos_display,
                    'comision': comision.valor_nota if comision is not None else None,
                    'definitiva_original': definitiva_materia_orig,
                    'definitiva_recuperada': definitiva_materia_rec if definitiva_materia_rec != definitiva_materia_orig else None,
                    'valoracion': valoracion,
                    'promedia': promedia_boletin,
                    'periodos_faltantes': [p.get_nombre_display() for p in periodos_faltantes],
                    # Variable clave para el boletín final
                    'observacion_inclusion': lista_obs_inclusion_final
                })

            if suma_pesos_area > 0:
                nota_area = (suma_ponderada_area / suma_pesos_area).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
                niveles_area = escalas.de(colegio).niveles_area(
                    [m for m in area_info['materias'] if m in asignaciones_map], curso.grado)
                desempeno_nombre = _get_valoracion(colegio, nota_area, niveles=niveles_area)
                datos_area_actual['nota_final_area'] = nota_area
                datos_area_actual['desempeno_area'] = desempeno_nombre

                if desempeno_nombre:
                    datos_estudiante['rendimiento_final_areas'][desempeno_nombre] += 1
                    if _area_en_bajo(colegio, desempeno_nombre, nota_area, niveles_area):
                        datos_area_actual['estado_color_css_class'] = 'desempeno-reprobado'
                        datos_estudiante['areas_reprobadas'] += 1
                        datos_estudiante['detalle_areas_reprobadas'][area_info['nombre']] = materias_reprobadas_en_area
                    else:
                        datos_area_actual['estado_color_css_class'] = 'desempeno-aprobado'

            if datos_area_actual['materias']:
                # Ordenar materias: las que SÍ promedian primero, las informativas al final
                datos_area_actual['materias'].sort(key=lambda m: (not m['promedia'], m['nombre']))
                # Marcar si toda el área es informativa
                datos_area_actual['es_informativa'] = all(not m['promedia'] for m in datos_area_actual['materias'])
                datos_area_actual['colapsada'] = (ajustes_colegio(colegio).colapsar_area_unica
                                                  and len(datos_area_actual.get('materias', [])) == 1)
                datos_estudiante['areas'].append(datos_area_actual)

        # Ordenar áreas: primero las académicas, de últimas las informativas
        datos_estudiante['areas'].sort(key=lambda a: (a.get('es_informativa', False), a['nombre']))

        promedio_general_final = (suma_ponderada_final / total_ih_anual).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP) if total_ih_anual > 0 else Decimal('0.0')

        estado_promocion = "PROMOVIDO" if datos_estudiante['areas_reprobadas'] <= max_areas_reprobadas else "NO PROMOVIDO"
        motivo = ''
        if estado_promocion == "NO PROMOVIDO":
            motivo = (f"Perdió {datos_estudiante['areas_reprobadas']} área(s); el máximo permitido es "
                      f"{max_areas_reprobadas}.")
        elif (promedio_minimo is not None and datos_estudiante['areas_reprobadas'] > 0
              and promedio_general_final < promedio_minimo):
            # Quien pierde áreas (sin pasar del máximo) necesita además el promedio general mínimo.
            estado_promocion = "NO PROMOVIDO"
            motivo = (f"Perdió {datos_estudiante['areas_reprobadas']} área(s) y su promedio general "
                      f"({_coma(promedio_general_final, 2)}) no alcanza el mínimo de {_coma(promedio_minimo, 2)}.")
        datos_estudiante['motivo_promocion'] = motivo

        datos_estudiante.update({
            'promedio_general_final': promedio_general_final,
            'estado_promocion': estado_promocion,
            'rendimiento_final_areas': dict(datos_estudiante['rendimiento_final_areas'])
        })
        boletines_finales.append(datos_estudiante)

    if not estudiante_especifico:
        from ..inclusion import asignar_puestos
        asignar_puestos(boletines_finales, colegio, lambda e: e['promedio_general_final'],
                        lambda e: e['estudiante'], 'puesto_final')
        boletines_finales.sort(key=lambda e: (e['estudiante'].user.last_name, e['estudiante'].user.first_name))

    return boletines_finales, nombres_periodos_ordenados