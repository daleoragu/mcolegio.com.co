# notas/views/planillas_views.py
"""«Mis planillas»: el punto de entrada del docente a sus notas.

Desde aquí, por cada asignatura:
  * configura cuántas notas tiene cada componente y cómo se llama cada una;
  * abre la planilla en línea;
  * descarga el Excel (una asignatura o todas) para trabajar sin internet;
  * sube el Excel de vuelta, con vista previa antes de guardar.
"""
import json
import re

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseForbidden, HttpResponseNotFound
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from ..models import AsignacionDocente, Docente, PeriodoAcademico
from ..planillas import excel as excel_mod
from .. import componentes as _comp
from ..planillas.columnas import (TOPE_COLUMNAS, columnas_del_plan, componentes_activos, configuracion,
                                  guardar_plan, nodos_de_columnas, notas_guardadas)
from ..permisos import es_admin, es_admin_usuario

CLAVE_SESION = 'planilla_subida'


def _docente_actual(request):
    return Docente.objects.filter(user=request.user, colegio=request.colegio).select_related('user').first()


def _docente_y_asignaciones(request):
    """(docente, asignaciones) que puede ver este usuario.

    El docente ve las suyas; el administrador escoge un docente con ?docente=.
    """
    if es_admin(request):
        docente_id = request.GET.get('docente') or request.POST.get('docente')
        docente = Docente.objects.filter(id=docente_id, colegio=request.colegio).select_related('user').first() \
            if docente_id else None
    else:
        docente = _docente_actual(request)
    if docente is None:
        return None, AsignacionDocente.objects.none()
    asignaciones = (AsignacionDocente.objects.filter(docente=docente, colegio=request.colegio)
                    .select_related('materia', 'curso', 'docente__user')
                    .order_by('curso__orden', 'curso__nombre', 'materia__nombre'))
    return docente, asignaciones


def _periodo(request):
    """El periodo escogido, o el abierto más reciente, o el último."""
    periodos = PeriodoAcademico.objects.filter(colegio=request.colegio).order_by('-ano_lectivo', 'orden')
    pid = request.GET.get('periodo') or request.POST.get('periodo')
    if pid and str(pid).isdigit():
        p = periodos.filter(id=pid).first()
        if p:
            return p, periodos
    # Por defecto, el periodo abierto más reciente (o el último del año más reciente)
    recientes = periodos.order_by('-ano_lectivo', '-orden')
    return (recientes.filter(esta_activo=True).first() or recientes.first()), periodos


def _puede_editar(request, asignacion):
    return es_admin(request) or (asignacion.docente_id and asignacion.docente.user_id == request.user.id)


@login_required
def mis_planillas(request):
    if not request.colegio:
        return HttpResponseNotFound('<h1>Colegio no configurado</h1>')
    docente, asignaciones = _docente_y_asignaciones(request)
    periodo, periodos = _periodo(request)
    config = configuracion(request.colegio)

    filas = []
    con_nodos = bool(config.docente_puede_usar_nodos)
    if periodo is not None:
        for a in asignaciones:
            componentes = []
            for codigo, nombre, peso in componentes_activos(a, config):
                por_est = notas_guardadas(a, periodo, codigo)
                columnas = columnas_del_plan(a, periodo, codigo, por_est, config)
                # Columnas que ya tienen notas: no se pueden quitar desde aquí.
                con_notas = set()
                for notas in por_est.values():
                    con_notas.update(d for d, _ in notas)
                nodos = _comp.nodos_de(a, codigo, con_nodos)
                nodos_col = nodos_de_columnas(a, periodo, codigo, columnas, nodos) if nodos else []
                nombres_nodos = [n for n, _ in nodos]
                componentes.append({'codigo': codigo, 'nombre': nombre,
                                    'peso': format(peso.normalize(), 'f'), 'columnas': columnas,
                                    'con_notas': sorted(con_notas),
                                    # Nodos del componente y el de cada columna (por posición), para el editor.
                                    'nodos_json': json.dumps([{'nombre': n, 'peso': float(w)} for n, w in nodos]),
                                    'nodos_texto': ' + '.join(f"{n} {format(w.normalize(), 'f')}%" for n, w in nodos),
                                    'columnas_nodo': [{'nombre': col, 'nodo': nombres_nodos.index(nodos_col[i])}
                                                      if nodos else {'nombre': col, 'nodo': None}
                                                      for i, col in enumerate(columnas)]})
            filas.append({'a': a, 'componentes': componentes})

    from ..planillas.columnas import estilo_de
    estilo, estilo_fijo = estilo_de(request.colegio, request.user)
    return render(request, 'notas/docente/mis_planillas.html', {
        'estilo_planilla': estilo, 'estilo_fijo': estilo_fijo,
        'docente': docente, 'filas': filas, 'periodo': periodo, 'periodos': periodos,
        'docentes': (Docente.objects.filter(colegio=request.colegio).select_related('user')
                     .order_by('user__last_name') if es_admin(request) else None),
        'por_defecto': config.notas_por_componente, 'tope': TOPE_COLUMNAS,
        'colegio': request.colegio, 'con_nodos': con_nodos,
    })


def _nodos_pedidos(request, asignacion):
    """Lee del formulario los nodos de cada componente y el nodo de cada columna.

    Devuelve (nodos {código: [{nombre, peso}]} solo de los componentes que mandaron
    nodos, nodo de cada columna {código: [nombre]}, errores)."""
    if not _comp.nodos_habilitados(request.colegio):
        return {}, {}, []
    pesos = _comp.pesos(asignacion)
    nodos, por_columna, errores = {}, {}, []
    for codigo, nombre, _ in componentes_activos(asignacion):
        if not request.POST.get(f'nodos_{codigo}'):
            continue
        lista = _comp.limpiar_nodos([{'nombre': n, 'peso': (p or '').replace(',', '.')} for n, p in zip(
            request.POST.getlist(f'nodo_nombre_{codigo}'), request.POST.getlist(f'nodo_peso_{codigo}'))])
        e = _comp.validar_nodos(lista, pesos.get(codigo, 0), nombre)
        if e:
            errores.extend(e)
            continue
        nodos[codigo] = lista
        nombres = [n['nombre'] for n in lista]
        columna = []
        for v in request.POST.getlist(f'colnodo_{codigo}'):
            try:
                columna.append(nombres[int(v)])
            except (ValueError, IndexError):
                columna.append(None)          # guardar_plan le pone el de por defecto
        por_columna[codigo] = columna
    return nodos, por_columna, errores


@login_required
@require_POST
def guardar_columnas(request, asignacion_id, periodo_id):
    """Guarda cuántas notas tiene cada componente y cómo se llaman."""
    asignacion = get_object_or_404(AsignacionDocente, id=asignacion_id, colegio=request.colegio)
    periodo = get_object_or_404(PeriodoAcademico, id=periodo_id, colegio=request.colegio)
    if not _puede_editar(request, asignacion):
        return HttpResponseForbidden('Esta asignatura no es suya.')
    pedidas = {codigo: request.POST.getlist(f'col_{codigo}') for codigo, _, _ in componentes_activos(asignacion)}
    url = reverse('notas:mis_planillas') + f'?periodo={periodo.id}'
    if es_admin(request) and asignacion.docente_id:
        url += f'&docente={asignacion.docente_id}'
    url += f'#asig-{asignacion.id}'
    nodos, nodos_columnas, errores = _nodos_pedidos(request, asignacion)
    if errores:
        messages.error(request, 'No se guardó: ' + ' '.join(errores))
        return redirect(url)
    from django.db import transaction
    from ..planillas.guardar import cambiar_nodos, recalcular_definitivas
    with transaction.atomic():
        for codigo, lista in nodos.items():
            if lista != (asignacion.nodos or {}).get(codigo, []):
                cambiar_nodos(asignacion, codigo, lista)
        _aplicar_columnas(request, asignacion, periodo, pedidas, nodos_columnas)
        if nodos or _comp.todos_los_nodos(asignacion):
            recalcular_definitivas(asignacion)       # una columna pudo cambiar de nodo
    otras = []
    if request.POST.get('aplicar_todas') and asignacion.docente_id:
        # La misma cantidad y nombres de notas en todas las asignaturas del
        # docente en este periodo (cada una conserva las columnas con notas).
        otras = list(AsignacionDocente.objects.filter(docente_id=asignacion.docente_id, colegio=request.colegio)
                     .exclude(id=asignacion.id).select_related('materia', 'curso'))
        for otra in otras:
            _aplicar_columnas(request, otra, periodo, pedidas)
    if otras:
        messages.success(request, f'Columnas guardadas en {len(otras) + 1} asignaturas de este periodo. '
                                  f'Así salen en línea y en el Excel.')
    else:
        messages.success(request, f'Columnas de {asignacion.curso.nombre} · {asignacion.materia.nombre} guardadas. '
                                  f'Así salen en línea y en el Excel.')
    return redirect(url)


def _aplicar_columnas(request, asignacion, periodo, pedidas, nodos_columnas=None):
    """Guarda las columnas pedidas ({código: [nombres]}) en una asignatura."""
    for codigo, nombre, _ in componentes_activos(asignacion):
        nombres = pedidas.get(codigo) or []
        if not nombres:
            continue
        # Lo que ya tiene notas no se puede quitar: se conserva al final.
        con_notas = []
        for notas in notas_guardadas(asignacion, periodo, codigo).values():
            con_notas.extend(d for d, _ in notas)
        limpios = [' '.join(n.split()) for n in nombres]
        for d in dict.fromkeys(con_notas):
            if d not in limpios:
                limpios.append(d)
                messages.warning(request, f'«{d}» de {nombre} en {asignacion.curso.nombre} · '
                                          f'{asignacion.materia.nombre} ya tiene notas, así que se dejó. '
                                          f'Bórrele las notas en la planilla en línea si quiere quitarla.')
        guardar_plan(asignacion, periodo, codigo, limpios[:TOPE_COLUMNAS], (nodos_columnas or {}).get(codigo))


def _nombre_archivo(texto):
    limpio = re.sub(r'[^A-Za-z0-9ÁÉÍÓÚÑáéíóúñ _\-]', '', texto).strip()
    return re.sub(r'\s+', ' ', limpio)[:120] or 'Planilla'


@login_required
def descargar_excel(request, periodo_id, asignacion_id=None):
    if not request.colegio:
        return HttpResponseNotFound('<h1>Colegio no configurado</h1>')
    periodo = get_object_or_404(PeriodoAcademico, id=periodo_id, colegio=request.colegio)
    if asignacion_id:
        a = get_object_or_404(AsignacionDocente.objects.select_related('materia', 'curso', 'docente__user'),
                              id=asignacion_id, colegio=request.colegio)
        if not _puede_editar(request, a):
            return HttpResponseForbidden('Esta asignatura no es suya.')
        asignaciones = [a]
        nombre = f'Planilla {a.curso.nombre} {a.materia.nombre} {periodo.get_nombre_display()} {periodo.ano_lectivo}'
    else:
        docente, qs = _docente_y_asignaciones(request)
        if docente is None:
            return HttpResponseForbidden('Escoja un docente.')
        asignaciones = list(qs)
        nombre = f'Planillas {docente.user.get_full_name()} {periodo.get_nombre_display()} {periodo.ano_lectivo}'
    from ..planillas.columnas import estilo_de
    datos = excel_mod.generar_libro(request.colegio, periodo, asignaciones,
                                    estilo=estilo_de(request.colegio, request.user)[0])
    respuesta = HttpResponse(datos, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    respuesta['Content-Disposition'] = f'attachment; filename="{_nombre_archivo(nombre)}.xlsx"'
    return respuesta


def _asignaciones_a_descargar(request, periodo, asignacion_id):
    """(asignaciones, nombre de archivo) o (None, respuesta de error)."""
    if asignacion_id:
        a = get_object_or_404(AsignacionDocente.objects.select_related('materia', 'curso', 'docente__user'),
                              id=asignacion_id, colegio=request.colegio)
        if not _puede_editar(request, a):
            return None, HttpResponseForbidden('Esta asignatura no es suya.')
        return [a], f'Planilla {a.curso.nombre} {a.materia.nombre} {periodo.get_nombre_display()} {periodo.ano_lectivo}'
    docente, qs = _docente_y_asignaciones(request)
    if docente is None:
        return None, HttpResponseForbidden('Escoja un docente.')
    return list(qs), f'Planillas {docente.user.get_full_name()} {periodo.get_nombre_display()} {periodo.ano_lectivo}'


@login_required
def descargar_pdf(request, periodo_id, asignacion_id=None):
    """La planilla de notas en PDF (una asignatura o todas las del docente)."""
    from ..planillas import pdf as pdf_mod
    if not request.colegio:
        return HttpResponseNotFound('<h1>Colegio no configurado</h1>')
    periodo = get_object_or_404(PeriodoAcademico, id=periodo_id, colegio=request.colegio)
    asignaciones, nombre = _asignaciones_a_descargar(request, periodo, asignacion_id)
    if asignaciones is None:
        return nombre
    try:
        datos = pdf_mod.generar(request, request.colegio, periodo, asignaciones,
                                blanco_negro=request.GET.get('bn') == '1')
    except ImportError:
        return HttpResponse('El servidor no tiene instalada la librería para PDF (WeasyPrint).', status=500)
    respuesta = HttpResponse(datos, content_type='application/pdf')
    respuesta['Content-Disposition'] = f'inline; filename="{_nombre_archivo(nombre)}.pdf"'
    return respuesta


@login_required
def subir_excel(request):
    """Paso 1: subir y ver qué cambiaría. Paso 2: confirmar y guardar."""
    if not request.colegio:
        return HttpResponseNotFound('<h1>Colegio no configurado</h1>')
    volver = reverse('notas:mis_planillas')

    if request.method == 'POST' and request.POST.get('accion') == 'confirmar':
        resultado = request.session.pop(CLAVE_SESION, None)
        if not resultado:
            messages.error(request, 'La vista previa venció. Suba el archivo otra vez.')
            return redirect('notas:subir_planilla')
        resumen = excel_mod.aplicar(resultado, request.colegio, request.user)
        total = sum(n for _, n in resumen)
        if resumen:
            detalle = '; '.join(f'{nombre}: {n}' for nombre, n in resumen)
            messages.success(request, f'Se guardaron las notas de {total} estudiante(s). {detalle}.')
        else:
            messages.info(request, 'No había nada que guardar.')
        return redirect(volver)

    if request.method == 'POST' and request.POST.get('accion') == 'cancelar':
        request.session.pop(CLAVE_SESION, None)
        messages.info(request, 'No se guardó nada.')
        return redirect(volver)

    if request.method == 'POST':
        archivo = request.FILES.get('archivo')
        if not archivo:
            messages.error(request, 'Escoja el archivo de Excel.')
            return redirect('notas:subir_planilla')
        if archivo.size > 10 * 1024 * 1024:
            messages.error(request, 'El archivo pesa más de 10 MB. ¿Es la planilla descargada de mColegio?')
            return redirect('notas:subir_planilla')
        try:
            resultado = excel_mod.leer_libro(archivo, request.colegio, request.user)
        except excel_mod.ErrorDeArchivo as e:
            messages.error(request, str(e))
            return redirect('notas:subir_planilla')
        request.session[CLAVE_SESION] = excel_mod.a_sesion(resultado)
        hay_algo = any(h['estado'] == 'ok' and (h['cambian'] or h.get('plan_cambia')) for h in resultado['hojas'])
        return render(request, 'notas/docente/subir_planilla.html', {
            'resultado': resultado, 'hay_algo': hay_algo, 'colegio': request.colegio, 'paso': 'revisar'})

    return render(request, 'notas/docente/subir_planilla.html', {'colegio': request.colegio, 'paso': 'subir'})


@login_required
def estilo_planilla(request):
    """Guarda cómo prefiere ver el docente su planilla: promedios junto a cada componente o al final."""
    from django.http import JsonResponse
    from ..models import Docente
    if request.method != 'POST' or not request.colegio:
        return JsonResponse({'ok': False}, status=405)
    from ..planillas.columnas import estilo_de
    if estilo_de(request.colegio, request.user)[1]:
        return JsonResponse({'ok': False, 'error': 'El colegio definió el estilo de la planilla para todos.'}, status=403)
    estilo = 'final' if request.POST.get('estilo') == 'final' else 'junto'
    n = Docente.objects.filter(user=request.user, colegio=request.colegio).update(estilo_planilla=estilo)
    return JsonResponse({'ok': bool(n), 'estilo': estilo})
