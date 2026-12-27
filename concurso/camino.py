"""Mi camino al saber: los estudiantes se preparan desde 1.° hasta 11.° en las áreas de las pruebas Saber.

Práctica por área (con explicación de cada respuesta), simulacro con tiempo por etapa (puntaje 0 a 100 por área y,
en Saber 11, puntaje global de 0 a 500) e informe por curso para docentes y directivos del colegio.
Las preguntas son propias de mcolegio (concurso/datos/camino_preguntas.py).
"""
import json
import random
from functools import lru_cache

from django.contrib.auth.decorators import login_required
from django.contrib.staticfiles import finders
from django.db.models import Q
from django.http import Http404, HttpResponseForbidden, JsonResponse
from django.shortcuts import redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.views.decorators.http import require_POST

from . import zonas
from .models import (AREAS_CAMINO, ETAPAS_CAMINO, PESOS_SABER11, IntentoCamino, PreguntaCamino, ZonaCamino,
                     etapa_de_grado)
from .texto import a_html

MIN_POR_PREGUNTA = 90  # segundos por pregunta en el simulacro
POR_PRACTICA = 5       # preguntas en cada práctica de un área
DE_CONTEXTO = 2        # de ellas, cuántas de la zona del estudiante (si hay)
POR_AREA_SIM = 10      # preguntas por área en el simulacro


def cargar_camino(modelo=None):
    """Agrega las preguntas base que falten (por su clave) y les pone su ilustración. Devuelve cuántas agregó.

    Cada pregunta del archivo es una tupla (competencia, contexto, enunciado, opciones, correcta, explicación) o un
    diccionario con esas llaves en inglés corto (comp, ctx, enun, ops, ok, expl) y, si quiere, clave, tema, alcance y zona.
    """
    from .datos.camino_imagenes import asignar_imagenes
    from .datos.camino_preguntas import PREGUNTAS
    modelo = modelo or PreguntaCamino
    existentes = set(modelo.objects.values_list('clave', flat=True))
    nuevas = []
    for etapa, areas in PREGUNTAS.items():
        for area, lista in areas.items():
            for i, p in enumerate(lista, 1):
                if not isinstance(p, dict):
                    p = dict(zip(('comp', 'ctx', 'enun', 'ops', 'ok', 'expl'), p))
                clave = p.get('clave') or f'{etapa}-{area[:3]}-{i:02d}'
                if clave not in existentes:
                    existentes.add(clave)
                    nuevas.append(modelo(clave=clave, etapa=etapa, area=area, competencia=p['comp'], contexto=p['ctx'],
                                         enunciado=p['enun'], opciones=p['ops'], correcta=p['ok'], explicacion=p['expl'],
                                         tema=p.get('tema', ''), alcance=p.get('alcance', 'general'),
                                         zona=p.get('zona', '')))
    modelo.objects.bulk_create(nuevas)
    asignar_imagenes(modelo)
    return len(nuevas)


@lru_cache(maxsize=512)
def url_imagen(nombre):
    """URL de la ilustración si el archivo existe (webp, png o jpg); '' si todavía no se ha subido."""
    if not nombre:
        return ''
    for ext in ('webp', 'png', 'jpg'):
        ruta = f'concurso/camino/img/{nombre}.{ext}'
        if finders.find(ruta):
            return static(ruta)
    return ''


def zona_de(request):
    """(departamento, municipio, fuente): del colegio si su ficha lo tiene; si no, la que escogió la persona."""
    colegio = getattr(request, 'colegio', None)
    if colegio is not None:
        dep = zonas.departamento_de(colegio.departamento) or zonas.departamento_de_ciudad(colegio.ciudad)
        if dep:
            return dep, (colegio.ciudad or '').strip(), 'colegio'
    z = ZonaCamino.objects.filter(usuario=request.user).first()
    if z and z.departamento in zonas.DEPARTAMENTOS:
        return z.departamento, z.municipio, 'propia'
    return '', '', ''


def filtro_zona(dep, mun):
    """Preguntas que le sirven a quien está en esa zona: generales, de Colombia y las de su región, departamento y municipio."""
    q = Q(alcance__in=['general', 'nacional'])
    if dep in zonas.DEPARTAMENTOS:
        q |= Q(alcance='region', zona=zonas.DEPARTAMENTOS[dep][1]) | Q(alcance='departamento', zona=dep)
        if mun:
            q |= Q(alcance='municipio', zona=f'{dep}:{zonas.slug(mun)}')
    return q


def etiqueta_contexto(p):
    if p.alcance == 'nacional':
        return 'Colombia'
    if p.alcance == 'region':
        return zonas.REGIONES.get(p.zona, '')
    if p.alcance == 'departamento':
        return zonas.DEPARTAMENTOS.get(p.zona, ('',))[0]
    if p.alcance == 'municipio':
        return p.zona.split(':', 1)[-1].replace('-', ' ').title()
    return ''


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


def _cuantas(etapa, area, q):
    return PreguntaCamino.objects.filter(q, etapa=etapa, area=area, activa=True).count()


@login_required
def inicio(request):
    grado = _grado(request.user)
    propia = etapa_de_grado(grado) if grado is not None else ''
    etapa = request.GET.get('etapa') if request.GET.get('etapa') in ETAPAS_CAMINO else (propia or 'e11')
    e = ETAPAS_CAMINO[etapa]
    dep, mun, fuente = zona_de(request)
    q = filtro_zona(dep, mun)
    resumen = _resumen(request.user, etapa)
    areas = [{'id': a, **AREAS_CAMINO[a], **resumen[a], 'n': _cuantas(etapa, a, q),
              'n_ctx': PreguntaCamino.objects.filter(q, etapa=etapa, area=a, activa=True).exclude(alcance='general').count()}
             for a in e['areas']]
    n_sim = sum(min(POR_AREA_SIM, x['n']) for x in areas)
    return render(request, 'concurso/camino.html', {
        'base': _base(request), 'etapas': ETAPAS_CAMINO, 'etapa': etapa, 'e': e, 'propia': propia, 'areas': areas,
        'n_sim': n_sim, 'min_sim': max(1, round(n_sim * MIN_POR_PREGUNTA / 60)),
        'historial': [{'fecha': it.creado, 'puntaje': it.puntaje, 'global': it.puntaje_global,
                       'que': AREAS_CAMINO[it.area]['nombre'] if it.area in AREAS_CAMINO else 'Simulacro completo',
                       'simulacro': it.modo == 'simulacro'}
                      for it in IntentoCamino.objects.filter(usuario=request.user, etapa=etapa)[:8]],
        'informe': _puede_ver_informe(request),
        'zona': {'dep': dep, 'mun': mun, 'fuente': fuente, 'texto': zonas.describir(dep, mun)},
        'departamentos': sorted(((k, v[0]) for k, v in zonas.DEPARTAMENTOS.items()), key=lambda x: zonas.slug(x[1])),
    })


@login_required
@require_POST
def guardar_zona(request):
    """Quien no tiene la zona por su colegio escoge departamento y municipio."""
    dep = request.POST.get('departamento', '')
    dep = dep if dep in zonas.DEPARTAMENTOS else ''
    mun = ' '.join((request.POST.get('municipio') or '').split())[:80] if dep else ''
    ZonaCamino.objects.update_or_create(usuario=request.user, defaults={'departamento': dep, 'municipio': mun})
    etapa = request.POST.get('etapa')
    return redirect(reverse('concurso:camino') + (f'?etapa={etapa}' if etapa in ETAPAS_CAMINO else ''))


def _dato(p):
    return {'id': p.id, 'area': p.area, 'comp': p.competencia, 'ctxh': str(a_html(p.contexto)) if p.contexto else '',
            'enun': p.enunciado, 'ops': p.opciones, 'ok': p.correcta, 'expl': p.explicacion,
            'img': url_imagen(p.imagen), 'alt': p.imagen_alt, 'lugar': etiqueta_contexto(p)}


def _muestra(qs, n, de_contexto):
    """n preguntas al azar; si hay de la zona (o de Colombia), hasta de_contexto salen de ellas."""
    lista = list(qs)
    random.shuffle(lista)
    ctx = [p for p in lista if p.alcance != 'general'][:de_contexto]
    resto = [p for p in lista if p not in ctx]
    elegidas = (ctx + resto)[:n]
    random.shuffle(elegidas)
    return elegidas


@login_required
def preguntas(request, etapa):
    """Práctica (?area=) o simulacro: la muestra la escoge el servidor, según la zona del estudiante."""
    if etapa not in ETAPAS_CAMINO:
        raise Http404
    dep, mun, _ = zona_de(request)
    base = PreguntaCamino.objects.filter(filtro_zona(dep, mun), etapa=etapa, activa=True)
    area = request.GET.get('area')
    if area in ETAPAS_CAMINO[etapa]['areas']:
        elegidas = _muestra(base.filter(area=area), POR_PRACTICA, DE_CONTEXTO)
    else:
        elegidas = []
        for a in ETAPAS_CAMINO[etapa]['areas']:
            elegidas += _muestra(base.filter(area=a), POR_AREA_SIM, POR_AREA_SIM // 3)
    return JsonResponse({'preguntas': [_dato(p) for p in elegidas],
                         'areas': {a: AREAS_CAMINO[a] for a in ETAPAS_CAMINO[etapa]['areas']},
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
