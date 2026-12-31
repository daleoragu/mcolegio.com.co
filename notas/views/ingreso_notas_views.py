# notas/views/ingreso_notas_views.py

import json

from ..planillas.columnas import nombre_componente
from .. import componentes as _comp
from decimal import Decimal, ROUND_HALF_UP

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.http import JsonResponse, HttpResponseNotFound
from django.shortcuts import get_object_or_404, render
from django.views import View
from django.core.exceptions import ValidationError
from django.core.serializers.json import DjangoJSONEncoder 

from ..models.academicos import (
    AsignacionDocente, PeriodoAcademico, Estudiante, Calificacion,
    NotaDetallada, InasistenciasManualesPeriodo, Asistencia, IndicadorLogroPeriodo,
    ConfiguracionCalificaciones, EscalaValoracion 
)
from ..models.perfiles import Docente
from ..planillas.columnas import columnas_del_plan, componentes_activos, guardar_plan
from ..planillas.guardar import guardar_componente, guardar_estudiante
from ..permisos import MENSAJE_AJENA, es_admin, es_admin_usuario, es_su_asignacion

class IngresoNotasView(LoginRequiredMixin, View):
    template_name = 'notas/docente/ingresar_notas_periodo.html'
    login_url = '/login/'

    def get(self, request, *args, **kwargs):
        if not request.colegio:
            return HttpResponseNotFound("<h1>Colegio no configurado</h1>")

        config, _ = ConfiguracionCalificaciones.objects.get_or_create(colegio=request.colegio)
        
        asignaciones_a_mostrar = AsignacionDocente.objects.none()
        docente_seleccionado_id = request.GET.get('docente_id')
        
        context_admin = {'todos_los_docentes': None, 'docente_seleccionado_id': docente_seleccionado_id}

        if es_admin(request):
            context_admin['todos_los_docentes'] = Docente.objects.filter(colegio=request.colegio).select_related('user')
            if docente_seleccionado_id:
                asignaciones_a_mostrar = AsignacionDocente.objects.filter(docente_id=docente_seleccionado_id, colegio=request.colegio).select_related('materia', 'curso')
        else:
            try:
                docente = get_object_or_404(Docente, user=request.user, colegio=request.colegio)
                asignaciones_a_mostrar = AsignacionDocente.objects.filter(docente=docente, colegio=request.colegio).select_related('materia', 'curso')
            except Docente.DoesNotExist:
                return render(request, self.template_name, {'error_message': 'No tiene un perfil de docente asignado en este colegio.'})

        from ..anos import periodos_en_uso
        periodos = periodos_en_uso(request)
        asignacion_id = request.GET.get('asignacion_id')
        periodo_id = request.GET.get('periodo_id')
        
        context = {
            'colegio': request.colegio,
            'asignaciones': asignaciones_a_mostrar,
            'todos_los_periodos': periodos,
            'asignacion_seleccionada': None,
            'periodo_seleccionado': None,
            'asignacion_seleccionada_id': asignacion_id,
            'periodo_seleccionado_id': periodo_id,
            'estudiantes_data_json': '[]',
            'periodo_cerrado': False,
            'indicadores': [],
            'hay_indicadores': False,
            'permiso_modificar_porcentajes': config.docente_puede_modificar,
            'permiso_nodos': config.docente_puede_usar_nodos,
        }
        from ..planillas.columnas import estilo_de
        context['estilo_planilla'], context['estilo_fijo'] = estilo_de(request.colegio, request.user, config)
        context.update(context_admin)

        if asignacion_id and periodo_id:
            asignacion_seleccionada = get_object_or_404(AsignacionDocente, id=asignacion_id, colegio=request.colegio)
            periodo_seleccionado = get_object_or_404(PeriodoAcademico, id=periodo_id, colegio=request.colegio)
            
            # Cada docente ve solo las planillas de sus asignaciones (la administración, todas).
            if not es_su_asignacion(request, asignacion_seleccionada):
                context.update({'error_message': MENSAJE_AJENA, 'asignacion_seleccionada_id': None})
                return render(request, self.template_name, context, status=403)

            # Preescolar: la misma pantalla muestra las caritas o la planilla, según como se valore esa dimensión.
            if asignacion_seleccionada.curso.nivel == 'PRE':
                from . import preescolar_views as pre
                context['pre_modo'] = pre.modo_de(request, asignacion_seleccionada, periodo_seleccionado)
                context['pre_url_caritas'] = pre.url_ingresar(request, asignacion_seleccionada, periodo_seleccionado, 'caritas')
                context['pre_url_notas'] = pre.url_ingresar(request, asignacion_seleccionada, periodo_seleccionado, 'notas')
                if context['pre_modo'] == 'caritas':
                    indicadores = IndicadorLogroPeriodo.objects.filter(
                        asignacion=asignacion_seleccionada, periodo=periodo_seleccionado, colegio=request.colegio).order_by('id')
                    context.update({
                        'asignacion_seleccionada': asignacion_seleccionada, 'periodo_seleccionado': periodo_seleccionado,
                        'periodo_cerrado': not periodo_seleccionado.esta_activo, 'indicadores': indicadores,
                        'hay_indicadores': indicadores.exists(),
                    })
                    context.update(pre.contexto_valoracion(request, asignacion_seleccionada, periodo_seleccionado))
                    return render(request, self.template_name, context)

            # Recolectar configuración de la materia para enviarla al Frontend
            materia = asignacion_seleccionada.materia
            # Los componentes del colegio (pueden ser 1, 3, 5…), con su nombre y porcentaje.
            pesos_vigentes = _comp.pesos(asignacion_seleccionada)
            # Las casillas del panel van en enteros: 33,33 + 33,33 + 33,34 se muestra 33 + 33 + 34.
            total = sum(pesos_vigentes.values())
            enteros = (_comp._repartir(dict(pesos_vigentes), 100) if total == 100 and pesos_vigentes
                       else {c: int(round(p)) for c, p in pesos_vigentes.items()})
            lista_componentes = [
                {'tipo': codigo.lower(), 'codigo': codigo,
                 'nombre': nombre_componente(asignacion_seleccionada, codigo),
                 'peso': float(peso), 'peso_entero': enteros.get(codigo, 0)}
                for codigo, peso in pesos_vigentes.items()
            ]
            if config.docente_puede_usar_nodos:
                # Nodos: partes de un componente con su porcentaje (Tareas 40 + Evaluaciones 30 = 70).
                guardados = _comp.todos_los_nodos(asignacion_seleccionada, True)
                context['nodos_json'] = {c.lower(): [{'nombre': n, 'peso': float(p)} for n, p in lista]
                                         for c, lista in guardados.items()}
                context['nodos_activos'] = bool(guardados)
                context['componentes_nodos_json'] = [
                    {'codigo': c['codigo'], 'tipo': c['tipo'], 'nombre': c['nombre'], 'peso': c['peso']}
                    for c in lista_componentes if c['peso'] > 0]
            config_materia = {
                'promedia': getattr(materia, 'promedia_en_boletin', True),
                'componentes': lista_componentes,
            }
            # Compatibilidad: lbl_ser, lbl_saber… (el nombre de cada uno).
            for comp in lista_componentes:
                config_materia['lbl_' + comp['tipo']] = comp['nombre']
            context['componentes_tabla'] = lista_componentes
            context['config_materia_json'] = json.dumps(config_materia)

            estudiantes_del_curso = Estudiante.objects.filter(curso=asignacion_seleccionada.curso, colegio=request.colegio, is_active=True).select_related('user').order_by('user__last_name', 'user__first_name')
            
            estudiantes_data = []
            inclusion_data = {} 

            for estudiante in estudiantes_del_curso:
                nombre_completo = f"{estudiante.user.last_name}, {estudiante.user.first_name}".strip()
                data = {'id': estudiante.id, 'nombre_completo': nombre_completo, 'notas': {c['tipo']: [] for c in lista_componentes}, 'inasistencias': 0, 'observacion': ''}
                
                calificaciones = Calificacion.objects.filter(estudiante=estudiante, materia=asignacion_seleccionada.materia, periodo=periodo_seleccionado, colegio=request.colegio).prefetch_related('notas_detalladas')
                
                obs_inc = ""
                for cal in calificaciones:
                    if cal.tipo_nota in pesos_vigentes:
                        key = cal.tipo_nota.lower()
                        data['notas'][key] = [{'descripcion': n.descripcion, 'valor': str(n.valor_nota)} for n in cal.notas_detalladas.all()]
                    elif cal.tipo_nota == 'PROM_PERIODO':
                        obs_inc = getattr(cal, 'observacion_inclusion', "")
                        data['observacion'] = cal.observacion or ''
                
                inasistencia_manual, _ = InasistenciasManualesPeriodo.objects.get_or_create(estudiante=estudiante, asignacion=asignacion_seleccionada, periodo=periodo_seleccionado, colegio=request.colegio, defaults={'cantidad': 0})
                data['inasistencias'] = inasistencia_manual.cantidad
                estudiantes_data.append(data)

                # CORRECCIÓN DE CÁRGA: Asegura que se empaquete la información correctamente
                # para que JavaScript reciba la observación existente y arme la lista múltiple
                es_inclu = getattr(estudiante, 'es_inclusion', False)
                if es_inclu and not (obs_inc or '').strip():
                    # Si los indicadores se escribieron en el PIAR, la planilla los muestra
                    from ..inclusion_piar import objetivos_del_piar
                    obs_inc = objetivos_del_piar(request.colegio, estudiante, asignacion_seleccionada.materia_id,
                                                 periodo_seleccionado)
                inclusion_data[str(estudiante.id)] = {
                    'es_inclusion': es_inclu,
                    'obs': obs_inc if obs_inc else "",
                    'lista_obs': [s.strip() for s in (obs_inc or "").split('\n') if s.strip()]
                }
            
            # Las columnas de cada componente (el plan de notas): la tabla las
            # usa para ubicar cada nota por su nombre y no por su posición.
            # Con nodos, cada columna lleva además su nodo y salen agrupadas por nodo.
            from ..planillas.columnas import plan_completo
            completo = plan_completo(asignacion_seleccionada, periodo_seleccionado, config=config)
            plan_columnas, plan_nodos = {}, {}
            for codigo in pesos_vigentes:
                if codigo in completo:
                    plan_columnas[codigo.lower()] = completo[codigo]['columnas']
                    if completo[codigo]['nodos']:
                        plan_nodos[codigo.lower()] = completo[codigo]['nodos_columnas']
                else:
                    plan_columnas[codigo.lower()] = columnas_del_plan(asignacion_seleccionada, periodo_seleccionado, codigo, config=config)
            context['plan_notas'] = plan_columnas
            context['plan_nodos'] = plan_nodos

            indicadores = IndicadorLogroPeriodo.objects.filter(asignacion=asignacion_seleccionada, periodo=periodo_seleccionado, colegio=request.colegio).order_by('id')
            
            context.update({
                'asignacion_seleccionada': asignacion_seleccionada, 
                'periodo_seleccionado': periodo_seleccionado, 
                'estudiantes_data_json': json.dumps(estudiantes_data, cls=DjangoJSONEncoder), 
                'inclusion_data_json': json.dumps(inclusion_data, cls=DjangoJSONEncoder),
                'periodo_cerrado': not periodo_seleccionado.esta_activo, 
                'indicadores': indicadores, 
                'hay_indicadores': indicadores.exists()
            })

        # La escala de la materia en el grado del curso (la especial si tiene); si no, la del colegio.
        from .. import escalas
        _asig = context.get('asignacion_seleccionada')
        niveles = escalas.de(request.colegio).niveles(
            _asig.materia_id if _asig else None, _asig.curso.grado if _asig else None)
        escala_valoracion = [{'nombre_desempeno': n.nombre_desempeno, 'valor_minimo': n.valor_minimo,
                              'valor_maximo': n.valor_maximo} for n in niveles]

        context['escala_valoracion_json'] = json.dumps(escala_valoracion, cls=DjangoJSONEncoder)

        # Preescolar: junto a la definitiva se ve el desempeño tal como sale en el boletín (carita o letra).
        if _asig and _asig.curso.nivel == 'PRE':
            from ..boletin import dimensiones
            dz = dimensiones.diseno(request.colegio)
            context['pre_boletin'] = {
                'carita': dz['carita'],
                'niveles': {n.nombre_desempeno: {
                    'v': dimensiones.nivel_carita(n.nombre_desempeno),
                    'txt': dimensiones.en_boletin(n.nombre_desempeno, {**dz, 'carita': False}),
                } for n in niveles},
            }

        return render(request, self.template_name, context)

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        if not request.colegio:
            return JsonResponse({'status': 'error', 'message': 'Colegio no identificado'}, status=404)
        
        try:
            data = json.loads(request.body)
            asignacion_id = data.get('asignacion_id')
            periodo_id = data.get('periodo_id')
            estudiantes_data = data.get('estudiantes')
            porcentajes_nuevos = data.get('porcentajes')

            if not all([asignacion_id, periodo_id, isinstance(estudiantes_data, list)]):
                return JsonResponse({'status': 'error', 'message': 'Faltan datos críticos.'}, status=400)

            asignacion = get_object_or_404(AsignacionDocente, id=asignacion_id, colegio=request.colegio)
            periodo = get_object_or_404(PeriodoAcademico, id=periodo_id, colegio=request.colegio)

            if not es_admin(request) and asignacion.docente.user != request.user:
                return JsonResponse({'status': 'error', 'message': 'No tiene permiso.'}, status=403)

            if not periodo.esta_activo:
                return JsonResponse({'status': 'error', 'message': 'El periodo está cerrado.'}, status=403)

            if not IndicadorLogroPeriodo.objects.filter(asignacion=asignacion, periodo=periodo, colegio=request.colegio).exists():
                return JsonResponse({'status': 'error', 'message': 'No hay indicadores de logro definidos.'}, status=403)

            config, _ = ConfiguracionCalificaciones.objects.get_or_create(colegio=request.colegio)
            if config.docente_puede_modificar and porcentajes_nuevos:
                try:
                    valores = {}
                    for codigo in _comp.codigos(request.colegio):
                        valor = int(porcentajes_nuevos.get(codigo.lower(), 0) or 0)
                        if not 0 <= valor <= 100:
                            raise ValueError('cada porcentaje va de 0 a 100')
                        valores[codigo] = valor
                    _comp.fijar_pesos(asignacion, valores, equitativa=False)
                    asignacion.full_clean()
                    asignacion.save()
                except (ValidationError, ValueError, TypeError) as e:
                    mensaje_error = e.messages[0] if hasattr(e, 'messages') else str(e)
                    return JsonResponse({'status': 'error', 'message': f"Error en porcentajes: {mensaje_error}"}, status=400)
            
            # La planilla en línea manda también sus columnas (cuántas notas y
            # cómo se llama cada una): se guardan como el plan de notas, para que
            # el Excel y la próxima vez que se abra salgan iguales.
            plan_nuevo = data.get('plan') or {}
            plan_nodos = data.get('plan_nodos') or {}
            for codigo in _comp.codigos(request.colegio):
                columnas = plan_nuevo.get(codigo.lower())
                if isinstance(columnas, list) and columnas:
                    nodos_col = plan_nodos.get(codigo.lower())
                    guardar_plan(asignacion, periodo, codigo, columnas,
                                 nodos_col if isinstance(nodos_col, list) else None)

            # El cálculo vive en notas/planillas/guardar.py: es el mismo que usa
            # la subida del Excel, así las dos dan la misma definitiva.
            for est_data in estudiantes_data:
                estudiante = get_object_or_404(Estudiante, id=est_data['id'], colegio=request.colegio)
                guardar_estudiante(
                    request.colegio, asignacion, periodo, estudiante, est_data.get('notas', {}),
                    inasistencias=est_data.get('inasistencias', 0),
                    observacion_inclusion=est_data.get('observacion_inclusion') if 'observacion_inclusion' in est_data else None,
                    observacion=est_data.get('observacion') if 'observacion' in est_data else None,
                )

            return JsonResponse({'status': 'success', 'message': 'Calificaciones guardadas correctamente.'})
        
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': f'Ocurrió un error inesperado: {e}'}, status=500)

    def calcular_promedio_componente(self, colegio, estudiante, asignacion, periodo, tipo_componente, notas_data):
        """Se conserva por compatibilidad: ahora delega en notas/planillas/guardar.py."""
        return guardar_componente(colegio, estudiante, asignacion, periodo, tipo_componente, notas_data)

@login_required
def ajax_get_inasistencias_auto(request):
    if not request.colegio:
        return JsonResponse({'status': 'error', 'message': 'Colegio no identificado'}, status=404)
    try:
        asignacion_id = request.GET.get('asignacion_id')
        periodo_id = request.GET.get('periodo_id')
        estudiante_id = request.GET.get('estudiante_id')
        if not es_su_asignacion(request, get_object_or_404(AsignacionDocente, id=asignacion_id, colegio=request.colegio)):
            return JsonResponse({'status': 'error', 'message': 'No tiene permiso.'}, status=403)
        periodo = get_object_or_404(PeriodoAcademico, id=periodo_id, colegio=request.colegio)
        
        cantidad = Asistencia.objects.filter(
            colegio=request.colegio, estudiante_id=estudiante_id, asignacion_id=asignacion_id, estado='A', 
            fecha__range=[periodo.fecha_inicio, periodo.fecha_fin]
        ).count()
        
        return JsonResponse({'status': 'success', 'inasistencias_auto': cantidad})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

@login_required
def guardar_nodos(request):
    """Guarda los nodos de un componente en una asignación y recalcula las definitivas
    de los periodos abiertos.

    JSON: {asignacion_id, componente: "SABER", nodos: [{"nombre", "peso"}, …]}.
    Los pesos son de la definitiva y suman lo que pesa el componente
    (Tareas 40 + Evaluaciones 30 = Académico 70). nodos = [] quita los nodos.
    """
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Método no permitido.'}, status=405)
    try:
        data = json.loads(request.body or b'{}')
    except ValueError:
        return JsonResponse({'status': 'error', 'message': 'Datos no válidos.'}, status=400)
    asignacion = get_object_or_404(AsignacionDocente, id=data.get('asignacion_id'), colegio=request.colegio)
    if not es_admin(request) and asignacion.docente.user != request.user:
        return JsonResponse({'status': 'error', 'message': 'No tiene permiso.'}, status=403)
    if not _comp.nodos_habilitados(request.colegio):
        return JsonResponse({'status': 'error', 'message': 'El colegio no tiene habilitados los nodos.'}, status=403)
    codigo = str(data.get('componente') or '').upper()
    pesos = _comp.pesos(asignacion)
    if codigo not in pesos or pesos[codigo] <= 0:
        return JsonResponse({'status': 'error', 'message': 'Ese componente no cuenta en esta asignatura.'}, status=400)
    nodos = data.get('nodos') or []
    if not isinstance(nodos, list):
        return JsonResponse({'status': 'error', 'message': 'Datos no válidos.'}, status=400)
    nodos = _comp.limpiar_nodos(nodos)
    errores = _comp.validar_nodos(nodos, pesos[codigo], nombre_componente(asignacion, codigo))
    if errores:
        return JsonResponse({'status': 'error', 'message': ' '.join(errores)}, status=400)
    from ..planillas.guardar import cambiar_nodos, recalcular_definitivas
    with transaction.atomic():
        cambiar_nodos(asignacion, codigo, nodos)
        cambiadas = recalcular_definitivas(asignacion)
    return JsonResponse({'status': 'ok', 'definitivas': cambiadas, 'nodos': nodos})
