"""Mi camino al saber: los estudiantes se preparan desde 1.° hasta 11.° en las áreas de las pruebas Saber.

Práctica por área (con explicación de cada respuesta), simulacro con tiempo por etapa (puntaje 0 a 100 por área y,
en Saber 11, puntaje global de 0 a 500) e informe por curso para docentes y directivos del colegio.
Las preguntas son propias de mcolegio (concurso/datos/camino_preguntas.py).
"""
import json
import random

from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponseForbidden, JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from .models import AREAS_CAMINO, ETAPAS_CAMINO, PESOS_SABER11, IntentoCamino, PreguntaCamino, etapa_de_grado

MIN_POR_PREGUNTA = 90  # segundos por pregunta en el simulacro


def cargar_camino(modelo=None):
    """Agrega las preguntas base que falten (por su clave). Devuelve cuántas agregó."""
    from .datos.camino_preguntas import PREGUNTAS
    modelo = modelo or PreguntaCamino
    existentes = set(modelo.objects.values_list('clave', flat=True))
    nuevas = []
    for etapa, areas in PREGUNTAS.items():
        for area, lista in areas.items():
            for i, (comp, ctx, enun, ops, ok, expl) in enumerate(lista, 1):
                clave = f'{etapa}-{area[:3]}-{i:02d}'
                if clave not in existentes:
                    nuevas.append(modelo(clave=clave, etapa=etapa, area=area, competencia=comp, contexto=ctx,
                                         enunciado=enun, opciones=ops, correcta=ok, explicacion=expl))
    modelo.objects.bulk_create(nuevas)
    return len(nuevas)


def _grado(user):
    est = getattr(user, 'estudiante', None)
    curso = getattr(est, 'curso', None) if est else None
    return getattr(curso, 'grado', None)


def _puede_ver_informe(request):
    u = request.user
    if u.is_superuser:
        return True
    colegio = getattr(request, 'colegio', None)
    if colegio is None:
        return False
    if getattr(u, 'es_admin_colegio', False):
        return True
    doc = getattr(u, 'docente', None)
    return bool(doc and doc.colegio_id == colegio.id)


def _base(request):
    return 'notas/base.html' if getattr(request, 'colegio', None) is not None else 'aula/base_salon.html'


def _resumen(usuario, etapa):
    """Por área: el último y el mejor puntaje de práctica o simulacro."""
    res = {a: {'ultimo': None, 'mejor': None, 'veces': 0} for a in ETAPAS_CAMINO[etapa]['areas']}
    for it in IntentoCamino.objects.filter(usuario=usuario, etapa=etapa).order_by('creado')[:500]:
        for a, par in (it.areas or {}).items():
            if a in res and par[1]:
                p = round(100 * par[0] / par[1])
                r = res[a]
                r['ultimo'] = p
                r['mejor'] = p if r['mejor'] is None else max(r['mejor'], p)
                r['veces'] += 1
    return res


@login_required
def inicio(request):
    grado = _grado(request.user)
    propia = etapa_de_grado(grado) if grado is not None else ''
    etapa = request.GET.get('etapa') if request.GET.get('etapa') in ETAPAS_CAMINO else (propia or 'e11')
    e = ETAPAS_CAMINO[etapa]
    resumen = _resumen(request.user, etapa)
    areas = [{'id': a, **AREAS_CAMINO[a], **resumen[a],
              'n': PreguntaCamino.objects.filter(etapa=etapa, area=a, activa=True).count()} for a in e['areas']]
    n_sim = sum(x['n'] for x in areas)
    return render(request, 'concurso/camino.html', {
        'base': _base(request), 'etapas': ETAPAS_CAMINO, 'etapa': etapa, 'e': e, 'propia': propia, 'areas': areas,
        'n_sim': n_sim, 'min_sim': max(1, round(n_sim * MIN_POR_PREGUNTA / 60)),
        'historial': [{'fecha': it.creado, 'puntaje': it.puntaje, 'global': it.puntaje_global,
                       'que': AREAS_CAMINO[it.area]['nombre'] if it.area in AREAS_CAMINO else 'Simulacro completo',
                       'simulacro': it.modo == 'simulacro'}
                      for it in IntentoCamino.objects.filter(usuario=request.user, etapa=etapa)[:8]],
        'informe': _puede_ver_informe(request),
    })


@login_required
def preguntas(request, etapa):
    if etapa not in ETAPAS_CAMINO:
        raise Http404
    qs = PreguntaCamino.objects.filter(etapa=etapa, activa=True)
    datos = [{'id': p.id, 'area': p.area, 'comp': p.competencia, 'ctx': p.contexto, 'enun': p.enunciado,
              'ops': p.opciones, 'ok': p.correcta, 'expl': p.explicacion} for p in qs]
    random.shuffle(datos)
    return JsonResponse({'preguntas': datos, 'areas': {a: AREAS_CAMINO[a] for a in ETAPAS_CAMINO[etapa]['areas']},
                         'seg_por_pregunta': MIN_POR_PREGUNTA})


def calificar(etapa, modo, respuestas):
    """Califica en el servidor: {area: [correctas, total]}, puntaje 0-100 y, en el simulacro de Saber 11, el global."""
    ids = {}
    for r in respuestas[:200]:
        try:
            ids[int(r.get('id'))] = r.get('r')
        except (TypeError, ValueError, AttributeError):
            continue
    areas = {}
    for p in PreguntaCamino.objects.filter(etapa=etapa, id__in=ids):
        par = areas.setdefault(p.area, [0, 0])
        par[1] += 1
        if ids[p.id] == p.correcta:
            par[0] += 1
    total = sum(t for _, t in areas.values())
    puntaje = round(100 * sum(c for c, _ in areas.values()) / total) if total else 0
    glob = None
    if etapa == 'e11' and modo == 'simulacro' and set(areas) == set(PESOS_SABER11):
        suma = sum(PESOS_SABER11[a] * 100 * c / t for a, (c, t) in areas.items())
        glob = round(5 * suma / sum(PESOS_SABER11.values()))
        puntaje = round(glob / 5)
    return areas, puntaje, glob


@login_required
@require_POST
def guardar(request):
    try:
        d = json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'ok': False}, status=400)
    etapa, modo = d.get('etapa'), d.get('modo')
    if etapa not in ETAPAS_CAMINO or modo not in ('practica', 'simulacro') or not isinstance(d.get('respuestas'), list):
        return JsonResponse({'ok': False}, status=400)
    areas, puntaje, glob = calificar(etapa, modo, d['respuestas'])
    if not areas:
        return JsonResponse({'ok': False}, status=400)
    area = d.get('area') if modo == 'practica' and d.get('area') in areas else ''
    try:
        seg = max(0, min(36000, int(d.get('segundos') or 0)))
    except (TypeError, ValueError):
        seg = 0
    IntentoCamino.objects.create(usuario=request.user, etapa=etapa, modo=modo, area=area, areas=areas,
                                 puntaje=puntaje, puntaje_global=glob, segundos=seg)
    return JsonResponse({'ok': True, 'areas': {a: round(100 * c / t) for a, (c, t) in areas.items()},
                         'puntaje': puntaje, 'global': glob})


@login_required
def informe(request):
    """Por curso: cuántos estudiantes practican y el promedio por área (todas sus prácticas y simulacros)."""
    if not _puede_ver_informe(request):
        return HttpResponseForbidden('Solo para docentes y directivos del colegio.')
    colegio = getattr(request, 'colegio', None)
    filas = []
    if colegio is not None:
        from notas.models import Estudiante
        ests = (Estudiante.objects.filter(colegio=colegio, is_active=True, curso__isnull=False)
                .select_related('curso').order_by('curso__orden', 'curso__nombre'))
        por_curso = {}
        for est in ests:
            por_curso.setdefault(est.curso, []).append(est.user_id)
        for curso, usuarios in por_curso.items():
            etapa = etapa_de_grado(curso.grado) if curso.grado is not None else ''
            if not etapa:
                continue
            suma = {a: [0, 0] for a in ETAPAS_CAMINO[etapa]['areas']}
            activos = set()
            for it in IntentoCamino.objects.filter(usuario_id__in=usuarios, etapa=etapa).only('usuario_id', 'areas'):
                activos.add(it.usuario_id)
                for a, (c, t) in (it.areas or {}).items():
                    if a in suma:
                        suma[a][0] += c
                        suma[a][1] += t
            filas.append({'curso': curso, 'etapa': ETAPAS_CAMINO[etapa], 'total': len(usuarios), 'activos': len(activos),
                          'areas': [{'nombre': AREAS_CAMINO[a]['nombre'], 'color': AREAS_CAMINO[a]['color'],
                                     'p': round(100 * c / t) if t else None} for a, (c, t) in suma.items()]})
    return render(request, 'concurso/camino_informe.html', {'base': _base(request), 'filas': filas, 'colegio': colegio})
