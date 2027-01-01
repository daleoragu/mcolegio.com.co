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

from salon_digital import dibujos as D

from . import zonas
from .models import (AREAS_CAMINO, ETAPAS_CAMINO, PESOS_SABER11, IntentoCamino, PreguntaCamino, ZonaCamino,
                     etapa_de_grado)
from .texto import a_html

MIN_POR_PREGUNTA = 90  # segundos por pregunta en el simulacro
POR_PRACTICA = 7       # preguntas en cada reto de una habilidad
POR_UNIDAD = 10        # preguntas en el reto de la unidad (toda el área)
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
    from .datos.camino_preguntas_icfes import PREGUNTAS_ICFES
    for etapa, areas in PREGUNTAS_ICFES.items():
        for area, lista in areas.items():
            for i, p in enumerate(lista, 1):
                clave = f'{etapa}-{area[:3]}-i{i:02d}'
                if clave not in existentes:
                    existentes.add(clave)
                    nuevas.append(modelo(clave=clave, etapa=etapa, area=area, competencia=p['comp'], contexto=p['ctx'],
                                         enunciado=p['enun'], opciones=p['ops'], correcta=p['ok'], explicacion=p['expl'],
                                         tema=p.get('tema', '')))
    modelo.objects.bulk_create(nuevas)
    from .datos.camino_bancos import aplicar_ajustes, cargar_bancos
    n = cargar_bancos(modelo)
    aplicar_ajustes(modelo)
    asignar_imagenes(modelo)
    return len(nuevas) + n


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
    z = ZonaCamino.objects.filter(usuario=request.user).first() if request.user.is_authenticated else None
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


def integrante_de(request):
    """El estudiante del plan individual (Mi Salón Virtual) que entró con el código de su grupo; si no, None."""
    if getattr(request, 'user', None) is not None and request.user.is_authenticated:
        return None
    from salon_digital import identidad
    from salon_digital.models import Integrante
    datos = identidad.leer(request) or {}
    if not datos.get('integrante'):
        return None
    return Integrante.objects.filter(pk=datos.get('integrante'), activo=True, grupo__activo=True).select_related('grupo').first()


def quien(request):
    """A nombre de quién se guardan los intentos: el usuario o el integrante de un grupo del plan individual."""
    if request.user.is_authenticated:
        return {'usuario': request.user}
    integ = integrante_de(request)
    return {'integrante': integ} if integ else None


def _filtro(x):
    return x if isinstance(x, dict) else {'usuario': x}


def con_acceso(vista):
    """Como login_required, pero también deja entrar al estudiante de un grupo del plan individual."""
    from functools import wraps
    from django.contrib.auth.views import redirect_to_login

    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        if quien(request) is None:
            return redirect_to_login(request.get_full_path())
        return vista(request, *args, **kwargs)
    return envoltura


def _grado(user):
    est = getattr(user, 'estudiante', None)
    curso = getattr(est, 'curso', None) if est else None
    return getattr(curso, 'grado', None)


def _cuenta_individual(request):
    """La cuenta de Mi Salón Virtual del docente cuando entra por el plan individual (sin colegio); si no, None."""
    if getattr(request, 'colegio', None) is not None:
        return None
    try:
        return request.user.cuenta_salon
    except Exception:
        return None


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
    for it in IntentoCamino.objects.filter(**_filtro(usuario), etapa=etapa).order_by('creado')[:500]:
        for a, par in (it.areas or {}).items():
            if a in res and par[1]:
                p = round(100 * par[0] / par[1])
                r = res[a]
                r['ultimo'] = p
                r['mejor'] = p if r['mejor'] is None else max(r['mejor'], p)
                r['veces'] += 1
    return res


def _dom_etapa(lista):
    habs = [h for u in lista for h in u['habs']]
    return round(100 * sum(h['nivel']['id'] for h in habs) / (4 * len(habs))) if habs else 0


@con_acceso
def crear(request):
    """Crear simulacro (como los ensayos de los preuniversitarios): áreas, habilidades, cantidad, tiempo y cuándo ver las
    respuestas; además ensayos listos (completo tipo Icfes, por área y «refuerza lo que más te cuesta»)."""
    grado = _grado(request.user) if request.user.is_authenticated else None
    propia = etapa_de_grado(grado) if grado is not None else ''
    etapa = request.GET.get('etapa') if request.GET.get('etapa') in ETAPAS_CAMINO else (propia or 'e11')
    lista = unidades(request, etapa)
    debiles = [f"{u['id']}|{h['nombre']}" for u in lista for h in u['habs'] if h['nivel']['id'] <= 2 and h['n']]
    from .datos.camino_icfes import FORMATO
    fmt = FORMATO.get(etapa) or {}
    hechos = [{'fecha': it.creado, 'puntaje': it.puntaje, 'global': it.puntaje_global, 'n': sum(t for _, t in it.areas.values()),
               'areas': ', '.join(AREAS_CAMINO[a]['nombre'] for a in it.areas if a in AREAS_CAMINO)}
              for it in IntentoCamino.objects.filter(**quien(request), etapa=etapa, modo='armado', simulacro__isnull=True)[:12]]
    return render(request, 'concurso/camino_crear.html', {
        'base': _base(request), 'etapas': ETAPAS_CAMINO, 'etapa': etapa, 'e': ETAPAS_CAMINO[etapa], 'propia': propia,
        'areas': lista, 'unidades': lista, 'dom_etapa': _dom_etapa(lista), 'debiles': ','.join(debiles), 'n_debiles': len(debiles),
        'formato': fmt, 'hechos': hechos, 'pestana': 'crear', 'informe': _puede_ver_informe(request),
    })


def _cuantas(etapa, area, q):
    return PreguntaCamino.objects.filter(q, etapa=etapa, area=area, activa=True).count()


@con_acceso
def inicio(request):
    grado = _grado(request.user) if request.user.is_authenticated else None
    propia = etapa_de_grado(grado) if grado is not None else ''
    etapa = request.GET.get('etapa') if request.GET.get('etapa') in ETAPAS_CAMINO else (propia or 'e11')
    e = ETAPAS_CAMINO[etapa]
    dep, mun, fuente = zona_de(request)
    q = filtro_zona(dep, mun)
    yo = quien(request)
    areas = unidades(request, etapa)
    for x in areas:
        x['comps'] = [h['nombre'] for h in x['habs']]
    n_sim = sum(min(POR_AREA_SIM, x['n']) for x in areas)
    from .datos.camino_icfes import FORMATO, GUIAS
    fmt = FORMATO.get(etapa)
    formato = None
    if fmt:
        formato = dict(fmt, filas=[{'nombre': AREAS_CAMINO[a]['nombre'], 'n': n} for a, n in fmt['pruebas'].items()],
                       guias=GUIAS.get(etapa, []))
    return render(request, 'concurso/camino.html', {
        'formato': formato,
        'asignados': simulacros_de_estudiante(request), 'pestana': 'practicar',
        'base': _base(request), 'etapas': ETAPAS_CAMINO, 'etapa': etapa, 'e': e, 'propia': propia, 'areas': areas,
        'n_sim': n_sim, 'min_sim': max(1, round(n_sim * MIN_POR_PREGUNTA / 60)),
        'historial': [{'fecha': it.creado, 'puntaje': it.puntaje, 'global': it.puntaje_global,
                       'que': AREAS_CAMINO[it.area]['nombre'] if it.area in AREAS_CAMINO else 'Simulacro completo',
                       'simulacro': it.modo == 'simulacro'}
                      for it in IntentoCamino.objects.filter(**yo, etapa=etapa)[:8]],
        'informe': _puede_ver_informe(request), 'niveles': NIVELES, 'dom_etapa': _dom_etapa(areas), 'unidades': areas,
        'hay_fallas': bool(falladas_ids(yo, etapa)),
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


def pistas_de(p):
    """Las pistas de la pregunta (como en Khan Academy): las escritas para ella o, si no tiene, la estrategia de su
    competencia; siempre termina con la explicación, que muestra la respuesta."""
    from .datos.camino_estrategias import estrategia
    lista = []
    for x in (p.pistas or [])[:4]:
        if isinstance(x, str) and x.strip():
            lista.append({'t': x.strip()})
        elif isinstance(x, dict) and (x.get('t') or x.get('graf')):
            lista.append({'t': str(x.get('t') or ''), 'graf': x.get('graf') or None})
    if not lista:
        e = estrategia(p.area, p.competencia)
        if e:
            lista.append({'t': e})
    if p.explicacion:
        lista.append({'t': p.explicacion, 'final': True})
    return lista


def _dato(p, con_pistas=True):
    return {'id': p.id, 'area': p.area, 'comp': p.competencia, 'ctxh': str(a_html(p.contexto)) if p.contexto else '',
            'enun': p.enunciado, 'ops': p.opciones, 'ok': p.correcta, 'expl': p.explicacion,
            'img': url_imagen(p.imagen), 'alt': p.imagen_alt, 'lugar': etiqueta_contexto(p),
            'graf': p.grafica or None, 'pistas': pistas_de(p) if con_pistas else []}


def _muestra(qs, n, de_contexto):
    """n preguntas al azar; si hay de la zona (o de Colombia), hasta de_contexto salen de ellas."""
    lista = list(qs)
    random.shuffle(lista)
    ctx = [p for p in lista if p.alcance != 'general'][:de_contexto]
    resto = [p for p in lista if p not in ctx]
    elegidas = (ctx + resto)[:n]
    random.shuffle(elegidas)
    return elegidas


def reparto(n, pesos):
    """Reparte n preguntas según los porcentajes oficiales (método del mayor residuo)."""
    total = sum(pesos.values()) or 1
    exactos = {c: n * p / total for c, p in pesos.items()}
    cuantas = {c: int(x) for c, x in exactos.items()}
    for c in sorted(exactos, key=lambda c: exactos[c] - cuantas[c], reverse=True)[:n - sum(cuantas.values())]:
        cuantas[c] += 1
    return cuantas


def muestra_icfes(qs, n, etapa, area):
    """Como en la prueba del Icfes: n preguntas repartidas por competencia según los porcentajes oficiales.
    Si a una competencia le faltan preguntas, se completa con las de las demás."""
    from .datos.camino_icfes import pesos
    p = pesos(etapa, area)
    if not p:
        return _muestra(qs, n, n // 3)
    lista = list(qs)
    elegidas = []
    for comp, k in reparto(n, p).items():
        de_comp = [x for x in lista if x.competencia == comp]
        elegidas += _muestra(de_comp, k, 1) if k else []
    resto = [x for x in lista if x not in elegidas]
    random.shuffle(resto)
    elegidas += resto[:n - len(elegidas)]
    random.shuffle(elegidas)
    return elegidas


def _entero(v, lo, hi, defecto):
    try:
        return max(lo, min(hi, int(v)))
    except (TypeError, ValueError):
        return defecto


def armar(base, etapa, areas, comps, n):
    """Simulacro a la medida: n preguntas repartidas por igual entre las áreas (y habilidades) escogidas."""
    areas = [a for a in ETAPAS_CAMINO[etapa]['areas'] if a in areas] or ETAPAS_CAMINO[etapa]['areas']
    grupos = []
    for a in areas:
        qs = base.filter(area=a)
        de_area = [c.split('|', 1)[1] for c in comps if c.startswith(a + '|')]
        if de_area:
            qs = qs.filter(competencia__in=de_area)
        lista = list(qs)
        random.shuffle(lista)
        grupos.append(lista)
    elegidas, i = [], 0
    while len(elegidas) < n and any(grupos):
        g = grupos[i % len(grupos)]
        if g:
            elegidas.append(g.pop())
        i += 1
    return elegidas  # quedan agrupadas por área en el orden de las rondas; se ordenan abajo


@con_acceso
def preguntas(request, etapa):
    """Práctica (?area=, opcional &comp=), simulacro de la etapa, simulacro armado (?armar=1) o asignado (?sim=)."""
    if etapa not in ETAPAS_CAMINO:
        raise Http404
    orden = ETAPAS_CAMINO[etapa]['areas']
    if request.GET.get('sim'):
        sim = _simulacro_visible(request, request.GET['sim'])
        if sim is None or sim.etapa != etapa:
            raise Http404
        por_id = {p.id: p for p in PreguntaCamino.objects.filter(id__in=sim.preguntas)}
        elegidas = [por_id[i] for i in sim.preguntas if i in por_id]
        return JsonResponse({'preguntas': [_dato(p, False) for p in elegidas], 'areas': {a: {**AREAS_CAMINO[a], 'dib': D.url(AREAS_CAMINO[a]['dibujo'])} for a in orden},
                             'minutos': sim.minutos, 'titulo': sim.titulo, 'sim': sim.id})
    dep, mun, _ = zona_de(request)
    base = PreguntaCamino.objects.filter(filtro_zona(dep, mun), etapa=etapa, activa=True)
    area = request.GET.get('area')
    if request.GET.get('repaso'):
        ids = falladas_ids(quien(request), etapa)
        elegidas = list(PreguntaCamino.objects.filter(id__in=ids, activa=True))
        random.shuffle(elegidas)
        elegidas = elegidas[:10]
    elif request.GET.get('armar'):
        n = _entero(request.GET.get('n'), 5, 120, 20)
        elegidas = armar(base, etapa, request.GET.get('areas', '').split(','), request.GET.get('comps', '').split(','), n)
        elegidas.sort(key=lambda p: orden.index(p.area))
    elif area in orden:
        qs = base.filter(area=area)
        if request.GET.get('comp'):
            qs = qs.filter(competencia=request.GET['comp'])
            elegidas = _muestra(qs, POR_PRACTICA, DE_CONTEXTO)
        else:
            elegidas = _muestra(qs, POR_UNIDAD, DE_CONTEXTO)
    else:
        elegidas = []
        for a in orden:
            elegidas += muestra_icfes(base.filter(area=a), POR_AREA_SIM, etapa, a)
    # Pistas solo en la práctica y en los simulacros armados (con respuesta después de cada pregunta, lo decide el JS);
    # el simulacro de la etapa es como la prueba real: sin pistas.
    pistas = bool(area in orden or request.GET.get('repaso') or request.GET.get('armar'))
    return JsonResponse({'preguntas': [_dato(p, pistas) for p in elegidas],
                         'areas': {a: {**AREAS_CAMINO[a], 'dib': D.url(AREAS_CAMINO[a]['dibujo'])} for a in orden},
                         'seg_por_pregunta': MIN_POR_PREGUNTA})


def calificar(etapa, modo, respuestas):
    """Califica en el servidor: {area: [correctas, total]}, puntaje 0-100 y, en el simulacro de Saber 11, el global."""
    ids, pista = {}, set()
    for r in respuestas[:200]:
        try:
            ids[int(r.get('id'))] = r.get('r')
        except (TypeError, ValueError, AttributeError):
            continue
        if modo != 'simulacro' and r.get('p'):
            pista.add(int(r.get('id')))
    areas, detalle, marcadas = {}, {}, {}
    for p in PreguntaCamino.objects.filter(etapa=etapa, id__in=ids):
        par = areas.setdefault(p.area, [0, 0])
        par[1] += 1
        bien = ids[p.id] == p.correcta
        par[0] += bien
        detalle[str(p.id)] = int(bien)
        marcadas[str(p.id)] = ids[p.id] if isinstance(ids[p.id], int) and 0 <= ids[p.id] < len(p.opciones) else None
    total = sum(t for _, t in areas.values())
    puntaje = round(100 * sum(c for c, _ in areas.values()) / total) if total else 0
    glob = None
    if etapa == 'e11' and modo in ('simulacro', 'armado') and set(areas) == set(PESOS_SABER11):
        suma = sum(PESOS_SABER11[a] * 100 * c / t for a, (c, t) in areas.items())
        glob = round(5 * suma / sum(PESOS_SABER11.values()))
        puntaje = round(glob / 5)
    return areas, puntaje, glob, detalle, marcadas, sorted(i for i in pista if str(i) in detalle)


@con_acceso
@require_POST
def guardar(request):
    try:
        d = json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'ok': False}, status=400)
    etapa, modo = d.get('etapa'), d.get('modo')
    if etapa not in ETAPAS_CAMINO or modo not in ('practica', 'simulacro', 'armado') or not isinstance(d.get('respuestas'), list):
        return JsonResponse({'ok': False}, status=400)
    sim = None
    if d.get('sim'):
        sim = _simulacro_visible(request, d.get('sim'))
        if sim is None or sim.etapa != etapa:
            return JsonResponse({'ok': False}, status=403)
        modo = 'armado'
    areas, puntaje, glob, detalle, marcadas, con_pista = calificar(etapa, modo, d['respuestas'])
    if not areas:
        return JsonResponse({'ok': False}, status=400)
    area = d.get('area') if modo == 'practica' and d.get('area') in areas else ''
    try:
        seg = max(0, min(36000, int(d.get('segundos') or 0)))
    except (TypeError, ValueError):
        seg = 0
    IntentoCamino.objects.create(**quien(request), etapa=etapa, modo=modo, area=area, areas=areas, detalle=detalle,
                                 respuestas=marcadas, con_pista=con_pista,
                                 puntaje=puntaje, puntaje_global=glob, segundos=seg, simulacro=sim)
    return JsonResponse({'ok': True, 'areas': {a: round(100 * c / t) for a, (c, t) in areas.items()},
                         'puntaje': puntaje, 'global': glob,
                         'con_pista': sum(1 for i in con_pista if detalle.get(str(i)))})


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
    return render(request, 'concurso/camino_informe.html', {'base': _base(request), 'filas': filas, 'colegio': colegio,
                                                            'informe': True, 'pestana': 'informe'})


# ------------------------------------------------------------------------------------------------------------------------
# Dominio por habilidad (estilo Khan Academy): cada habilidad es una competencia del área.
NIVELES = [
    {'id': 0, 'nombre': 'Sin empezar', 'color': '#e2e8f0'},
    {'id': 1, 'nombre': 'Intentado', 'color': '#fbbf24'},
    {'id': 2, 'nombre': 'Familiar', 'color': '#fb923c'},
    {'id': 3, 'nombre': 'Competente', 'color': '#60a5fa'},
    {'id': 4, 'nombre': 'Dominado', 'color': '#4f46e5'},
]
ULTIMAS = 8  # respuestas recientes que cuentan para el nivel


def nivel_de(aciertos):
    if not aciertos:
        return 0
    pct = 100 * sum(aciertos) / len(aciertos)
    if pct >= 90 and len(aciertos) >= 4:
        return 4
    return 3 if pct >= 70 else 2 if pct >= 50 else 1


def dominio(usuario, etapa):
    """{(area, competencia): [aciertos recientes, del más viejo al más nuevo]}."""
    hist = {}
    intentos = IntentoCamino.objects.filter(**_filtro(usuario), etapa=etapa).order_by('creado').only('detalle', 'con_pista')[:1000]
    ids = set()
    lista = []
    for it in intentos:
        pista = set(it.con_pista or [])
        for k, v in (it.detalle or {}).items():
            if str(k).isdigit():
                ids.add(int(k))
                # Como en Khan Academy: acertar con pista no suma al dominio.
                lista.append((int(k), 0 if int(k) in pista else int(bool(v))))
    comp = dict(((p['id'], (p['area'], p['competencia'])) for p in
                 PreguntaCamino.objects.filter(id__in=ids).values('id', 'area', 'competencia')))
    for pid, v in lista:
        if pid in comp:
            hist.setdefault(comp[pid], []).append(v)
    return {k: v[-ULTIMAS:] for k, v in hist.items()}


def habilidades_de(etapa, area, q, dom):
    """Las habilidades del área en el orden oficial del Icfes, cada una con su nivel de dominio (cuadros estilo Khan)."""
    comps, temas = {}, {}
    for c, tm in PreguntaCamino.objects.filter(q, etapa=etapa, area=area, activa=True).values_list('competencia', 'tema'):
        comps[c] = comps.get(c, 0) + 1
        if tm:
            temas.setdefault(c, {})[tm] = temas.setdefault(c, {}).get(tm, 0) + 1
    from .datos.camino_icfes import COMPETENCIAS
    oficiales = COMPETENCIAS.get(etapa, {}).get(area, [])
    orden = {n: i for i, (n, _, _) in enumerate(oficiales)}
    info = {n: (pc, d) for n, pc, d in oficiales}
    habilidades = []
    for c, n in sorted(comps.items(), key=lambda x: (orden.get(x[0], 99), x[0])):
        ac = dom.get((area, c), [])
        nv = nivel_de(ac)
        habilidades.append({'nombre': c, 'n': n, 'nivel': NIVELES[nv], 'resp': len(ac),
                            'pct': round(100 * sum(ac) / len(ac)) if ac else None,
                            'peso': info.get(c, (None, ''))[0], 'desc': info.get(c, (None, ''))[1],
                            # Temáticas con 10 o más preguntas (las del banco ampliado); las sueltas no se listan.
                            'temas': sorted((tm, k) for tm, k in temas.get(c, {}).items() if k >= 10)})
    return habilidades


def unidades(request, etapa, dom=None):
    """Las áreas de la etapa como unidades del curso: habilidades con su nivel, dominio y último resultado de la unidad."""
    dep, mun, _ = zona_de(request)
    q = filtro_zona(dep, mun)
    yo = quien(request)
    dom = dominio(yo, etapa) if dom is None else dom
    resumen = _resumen(yo, etapa)
    salida = []
    for i, a in enumerate(ETAPAS_CAMINO[etapa]['areas'], 1):
        habs = habilidades_de(etapa, a, q, dom)
        total = 4 * len(habs)
        pct = round(100 * sum(h['nivel']['id'] for h in habs) / total) if total else 0
        salida.append({'id': a, 'i': i, **AREAS_CAMINO[a], **resumen[a], 'habs': habs, 'dominio': pct,
                       'n': sum(h['n'] for h in habs),
                       'n_ctx': PreguntaCamino.objects.filter(q, etapa=etapa, area=a, activa=True).exclude(alcance='general').count()})
    pend = [u for u in salida if u['n'] and u['dominio'] < 100]
    if pend:
        min(pend, key=lambda u: u['dominio'])['rec'] = True
    return salida


@con_acceso
def area(request, etapa, area):
    """La unidad del área: sus habilidades con el nivel de dominio de cada una, como en Khan Academy."""
    if etapa not in ETAPAS_CAMINO or area not in ETAPAS_CAMINO[etapa]['areas']:
        raise Http404
    lista = unidades(request, etapa)
    u = next(x for x in lista if x['id'] == area)
    habilidades = u['habs']
    puntos = sum(h['nivel']['id'] for h in habilidades)
    total = 4 * len(habilidades) or 1
    return render(request, 'concurso/camino_area.html', {
        'base': _base(request), 'etapa': etapa, 'e': ETAPAS_CAMINO[etapa], 'area': area, 'a': AREAS_CAMINO[area],
        'habilidades': habilidades, 'niveles': NIVELES, 'dominio_pct': round(100 * puntos / total), 'u': u,
        'unidades': lista, 'dom_etapa': _dom_etapa(lista), 'pestana': 'practicar', 'informe': _puede_ver_informe(request),
        'cuenta': {nv['id']: sum(1 for h in habilidades if h['nivel']['id'] == nv['id']) for nv in NIVELES},
    })


# ------------------------------------------------------------------------------------------------------------------------
# Simulacros que arma el docente para sus cursos (preguntas fijas: todos presentan el mismo).
def _simulacro_visible(request, sim_id):
    from .models import SimulacroCamino
    try:
        sim = SimulacroCamino.objects.get(pk=int(sim_id), activo=True)
    except (SimulacroCamino.DoesNotExist, TypeError, ValueError):
        return None
    if request.user.is_authenticated and sim.creador_id == request.user.id:
        return sim
    integ = integrante_de(request)
    if integ is not None:
        return sim if sim.grupos.filter(pk=integ.grupo_id).exists() else None
    colegio = getattr(request, 'colegio', None)
    if colegio is None or sim.colegio_id != colegio.id:
        return None
    if _puede_ver_informe(request):
        return sim
    est = getattr(request.user, 'estudiante', None)
    if est and est.curso_id and sim.cursos.filter(pk=est.curso_id).exists():
        return sim
    return None


def simulacros_de_estudiante(request):
    from .models import SimulacroCamino
    integ = integrante_de(request)
    if integ is not None:
        sims = list(SimulacroCamino.objects.filter(activo=True, grupos=integ.grupo_id).order_by('-creado')[:20])
        hechos = {i.simulacro_id: i for i in IntentoCamino.objects.filter(integrante=integ, simulacro__in=sims).order_by('creado')}
        return [{'s': s, 'n': len(s.preguntas), 'hecho': hechos.get(s.id), 'meta': ETAPAS_CAMINO.get(s.etapa, {}).get('meta', '')}
                for s in sims]
    est = getattr(request.user, 'estudiante', None)
    colegio = getattr(request, 'colegio', None)
    if not est or not est.curso_id or colegio is None:
        return []
    from .models import SimulacroCamino
    sims = list(SimulacroCamino.objects.filter(colegio=colegio, activo=True, cursos=est.curso_id).order_by('-creado')[:20])
    hechos = {i.simulacro_id: i for i in IntentoCamino.objects.filter(usuario=request.user, simulacro__in=sims).order_by('creado')}
    return [{'s': s, 'n': len(s.preguntas), 'hecho': hechos.get(s.id), 'meta': ETAPAS_CAMINO.get(s.etapa, {}).get('meta', '')}
            for s in sims]


@login_required
def simulacros(request):
    """El docente arma un simulacro (etapa, áreas, habilidades, cantidad, tiempo) y lo asigna a cursos de su colegio."""
    from .models import SimulacroCamino
    cuenta = _cuenta_individual(request)
    if not _puede_ver_informe(request) and cuenta is None:
        return HttpResponseForbidden('Solo para docentes y directivos del colegio.')
    colegio = getattr(request, 'colegio', None)
    grupos = list(cuenta.grupos.filter(activo=True).order_by('nombre')) if cuenta is not None else []
    etapa = request.POST.get('etapa') or request.GET.get('etapa') or 'e11'
    etapa = etapa if etapa in ETAPAS_CAMINO else 'e11'
    cursos = []
    if colegio is not None:
        from notas.models import Curso
        cursos = list(Curso.objects.filter(colegio=colegio, grado__in=ETAPAS_CAMINO[etapa]['grados']).order_by('orden', 'nombre'))
    error = ''
    if request.method == 'POST':
        titulo = ' '.join((request.POST.get('titulo') or '').split())[:120]
        n = _entero(request.POST.get('n'), 5, 120, 20)
        minutos = _entero(request.POST.get('minutos'), 0, 300, 0)
        base = PreguntaCamino.objects.filter(etapa=etapa, activa=True, alcance__in=['general', 'nacional'])
        if colegio is not None:
            dep, mun, _ = zona_de(request)
            base = PreguntaCamino.objects.filter(filtro_zona(dep, mun), etapa=etapa, activa=True)
        orden = ETAPAS_CAMINO[etapa]['areas']
        elegidas = armar(base, etapa, request.POST.getlist('areas'), request.POST.getlist('comps'), n)
        elegidas.sort(key=lambda p: orden.index(p.area))
        sel_cursos = [c for c in cursos if str(c.pk) in request.POST.getlist('cursos')]
        if not titulo:
            error = 'Escriba un título para el simulacro.'
        elif not elegidas:
            error = 'No hay preguntas con esas áreas y habilidades.'
        else:
            sim = SimulacroCamino.objects.create(colegio=colegio, creador=request.user, titulo=titulo, etapa=etapa,
                                                 preguntas=[p.id for p in elegidas], minutos=minutos)
            sim.cursos.set(sel_cursos)
            sim.grupos.set([g for g in grupos if str(g.pk) in request.POST.getlist('grupos')])
            return redirect(reverse('concurso:camino_simulacro', args=[sim.pk]))
    comps = {}
    for a, c in PreguntaCamino.objects.filter(etapa=etapa, activa=True).values_list('area', 'competencia').distinct():
        comps.setdefault(a, set()).add(c)
    mios = SimulacroCamino.objects.filter(creador=request.user).prefetch_related('cursos', 'grupos')[:30]
    return render(request, 'concurso/camino_simulacros.html', {
        'base': _base(request), 'etapas': ETAPAS_CAMINO, 'etapa': etapa, 'cursos': cursos, 'error': error,
        'grupos': grupos, 'individual': cuenta is not None,
        'informe': colegio is not None or request.user.is_superuser, 'pestana': 'simulacros',
        'areas': [{'id': a, **AREAS_CAMINO[a], 'comps': sorted(comps.get(a, []))} for a in ETAPAS_CAMINO[etapa]['areas']],
        'mios': [{'s': s, 'n': len(s.preguntas), 'hechos': s.intentos.values('usuario').distinct().count(),
                  'meta': ETAPAS_CAMINO.get(s.etapa, {}).get('nombre', '')} for s in mios],
    })


@login_required
def simulacro(request, pk):
    """Resultados de un simulacro asignado: por estudiante, su puntaje y por área; y el porcentaje de acierto de cada pregunta."""
    from .camino_informes import _cursos_de, simulacro_de
    sim = simulacro_de(request, pk)
    if request.method == 'POST' and request.POST.get('accion') == 'cerrar':
        sim.activo = not sim.activo
        sim.save(update_fields=['activo'])
        return redirect(request.path)
    primeros = {}
    for it in sim.intentos.select_related('usuario', 'integrante__grupo').order_by('creado'):
        # cuenta el primer intento de cada estudiante (usuario del colegio o integrante de un grupo)
        primeros.setdefault(it.usuario_id or f'i{it.integrante_id}', it)
    orden = ETAPAS_CAMINO[sim.etapa]['areas']
    cursos = _cursos_de([k for k in primeros if isinstance(k, int)])
    filas = [{'nombre': (it.usuario.get_full_name() or it.usuario.username) if it.usuario_id else it.integrante.completo,
              'puntaje': it.puntaje, 'global': it.puntaje_global,
              'clave': f'u{uid}', 'curso': cursos[uid].nombre if cursos.get(uid) else (
                  it.integrante.grupo.nombre if it.integrante_id else '—'),
              'areas': [round(100 * it.areas[a][0] / it.areas[a][1]) if a in it.areas and it.areas[a][1] else None for a in orden]}
             for uid, it in primeros.items()]
    filas.sort(key=lambda f: (f['curso'], f['nombre'].lower()))
    por_id = {p.id: p for p in PreguntaCamino.objects.filter(id__in=sim.preguntas)}
    preguntas = []
    for i, pid in enumerate(sim.preguntas, 1):
        p = por_id.get(pid)
        if not p:
            continue
        r = [it.detalle.get(str(pid)) for it in primeros.values() if str(pid) in (it.detalle or {})]
        preguntas.append({'n': i, 'p': p, 'area': AREAS_CAMINO[p.area]['nombre'],
                          'pct': round(100 * sum(r) / len(r)) if r else None})
    return render(request, 'concurso/camino_simulacro.html', {
        'base': _base(request), 'sim': sim, 'filas': filas, 'preguntas': preguntas,
        'areas': [AREAS_CAMINO[a]['nombre'] for a in orden], 'meta': ETAPAS_CAMINO[sim.etapa]['meta'],
        'cursos_sim': list(sim.cursos.all()), 'hay_colegio': getattr(request, 'colegio', None) is not None,
        'en_papel': getattr(request, 'colegio', None) is not None or _cuenta_individual(request) is not None,
        'enlace': request.build_absolute_uri(reverse('concurso:camino') + f'?etapa={sim.etapa}'),
    })


# ------------------------------------------------------------------------------------------------------------------------
# Mi avance: estadísticas, qué estudiar, en qué falla y cómo ha evolucionado.
def _racha(fechas):
    """Días seguidos con práctica, contando hasta hoy (o ayer, si hoy aún no ha practicado)."""
    import datetime
    dias = set(fechas)
    d = datetime.date.today()
    if d not in dias:
        d -= datetime.timedelta(days=1)
    n = 0
    while d in dias:
        n += 1
        d -= datetime.timedelta(days=1)
    return n


def puntos_linea(valores, ancho=640, alto=180, maximo=100):
    """Coordenadas de una línea simple (para la gráfica de evolución en SVG)."""
    if not valores:
        return []
    paso = (ancho - 40) / max(1, len(valores) - 1)
    # Como texto con punto decimal: con el idioma en español, Django escribiría «20,5» y el SVG se dañaría.
    return [{'x': f'{20 + i * paso:.1f}', 'y': f'{alto - 20 - (alto - 40) * v / maximo:.1f}', 'v': v}
            for i, v in enumerate(valores)]


def analisis(usuario, etapa):
    from django.utils import timezone
    intentos = list(IntentoCamino.objects.filter(**_filtro(usuario), etapa=etapa).order_by('creado')[:2000])
    resp = []  # (id, acierto) en orden
    for it in intentos:
        resp += [(int(k), int(bool(v))) for k, v in (it.detalle or {}).items() if str(k).isdigit()]
    preg = {p.id: p for p in PreguntaCamino.objects.filter(id__in={i for i, _ in resp})}
    por_area, por_hab, ultima, fallos = {}, {}, {}, {}
    for pid, v in resp:
        p = preg.get(pid)
        if not p:
            continue
        por_area.setdefault(p.area, []).append(v)
        por_hab.setdefault((p.area, p.competencia), []).append(v)
        ultima[pid] = v
        if not v:
            fallos[pid] = fallos.get(pid, 0) + 1
    orden = ETAPAS_CAMINO[etapa]['areas']
    areas = []
    for a in orden:
        r = por_area.get(a, [])
        reciente, antes = r[-20:], r[-40:-20]
        tend = None
        if len(reciente) >= 5 and len(antes) >= 5:
            tend = round(100 * sum(reciente) / len(reciente) - 100 * sum(antes) / len(antes))
        areas.append({'id': a, **AREAS_CAMINO[a], 'n': len(r), 'pct': round(100 * sum(r) / len(r)) if r else None, 'tend': tend})
    habs = []
    for (a, c), r in por_hab.items():
        rec = r[-ULTIMAS:]
        habs.append({'area': a, 'area_nombre': AREAS_CAMINO[a]['nombre'], 'color': AREAS_CAMINO[a]['color'], 'nombre': c,
                     'n': len(r), 'pct': round(100 * sum(rec) / len(rec)), 'nivel': NIVELES[nivel_de(rec)]})
    # Habilidades sin empezar (hay preguntas, pero nunca las ha respondido).
    hechas = set(por_hab)
    sin_empezar = [{'area': a, 'area_nombre': AREAS_CAMINO[a]['nombre'], 'color': AREAS_CAMINO[a]['color'], 'nombre': c}
                   for a, c in PreguntaCamino.objects.filter(etapa=etapa, activa=True).values_list('area', 'competencia').distinct()
                   if (a, c) not in hechas]
    estudiar = sorted([h for h in habs if h['nivel']['id'] < 3], key=lambda h: (h['pct'], -h['n']))[:5]
    fuertes = sorted([h for h in habs if h['nivel']['id'] >= 3], key=lambda h: -h['pct'])[:5]
    falladas = [{'p': preg[pid], 'veces': fallos[pid], 'area': AREAS_CAMINO[preg[pid].area]['nombre']}
                for pid in sorted(fallos, key=lambda i: -fallos[i]) if ultima.get(pid) == 0][:8]
    sims = [it for it in intentos if it.modo in ('simulacro', 'armado')]
    fechas = [timezone.localtime(it.creado).date() for it in intentos]
    total = len(resp)
    return {
        'total': total, 'aciertos': sum(v for _, v in resp), 'pct': round(100 * sum(v for _, v in resp) / total) if total else None,
        'minutos': round(sum(it.segundos for it in intentos) / 60), 'dias': len(set(fechas)), 'racha': _racha(fechas),
        'n_sim': len(sims), 'areas': areas, 'estudiar': estudiar, 'sin_empezar': sin_empezar[:6], 'fuertes': fuertes,
        'falladas': falladas, 'n_falladas': sum(1 for pid, v in ultima.items() if v == 0),
        'evolucion': puntos_linea([it.puntaje for it in sims[-12:]]),
        'evolucion_tabla': [{'fecha': it.creado, 'puntaje': it.puntaje, 'global': it.puntaje_global,
                             'que': it.simulacro.titulo if it.simulacro_id else ('Simulacro de la etapa' if it.modo == 'simulacro' else 'Simulacro armado')}
                            for it in sims[-12:]][::-1],
    }


@con_acceso
def avance(request):
    """Mi avance del estudiante. Un docente o directivo del colegio puede ver el de uno de sus estudiantes (?est=)."""
    usuario, ajeno = quien(request), None
    if request.GET.get('est'):
        if not _puede_ver_informe(request):
            return HttpResponseForbidden('Solo para docentes y directivos del colegio.')
        from notas.models import Estudiante
        q = Estudiante.objects.select_related('user', 'curso').filter(user_id=_entero(request.GET['est'], 0, 10**9, 0))
        if not request.user.is_superuser:
            q = q.filter(colegio=getattr(request, 'colegio', None))
        ajeno = q.first()
        if ajeno is None:
            raise Http404
        usuario = ajeno.user
    grado = _grado(usuario.get('usuario') if isinstance(usuario, dict) else usuario)
    propia = etapa_de_grado(grado) if grado is not None else ''
    etapa = request.GET.get('etapa') if request.GET.get('etapa') in ETAPAS_CAMINO else (propia or 'e11')
    return render(request, 'concurso/camino_avance.html', {
        'base': _base(request), 'etapas': ETAPAS_CAMINO, 'etapa': etapa, 'e': ETAPAS_CAMINO[etapa], 'propia': propia,
        'x': analisis(usuario, etapa), 'informe': _puede_ver_informe(request), 'pestana': 'avance', 'ajeno': ajeno,
    })


def falladas_ids(usuario, etapa):
    """Preguntas cuya última respuesta fue incorrecta o con pista (para «Repasar mis errores»)."""
    ultima = {}
    for it in IntentoCamino.objects.filter(**_filtro(usuario), etapa=etapa).order_by('creado')[:2000]:
        pista = set(it.con_pista or [])
        for k, v in (it.detalle or {}).items():
            if str(k).isdigit():
                ultima[int(k)] = 0 if int(k) in pista else int(bool(v))
    return [i for i, v in ultima.items() if v == 0]


@login_required
def informe_curso(request, curso):
    """Informe de un curso: en qué falla el grupo, qué preguntas cuestan más y cómo va cada estudiante."""
    import datetime
    from django.utils import timezone
    if not _puede_ver_informe(request):
        return HttpResponseForbidden('Solo para docentes y directivos del colegio.')
    colegio = getattr(request, 'colegio', None)
    if colegio is None:
        raise Http404
    from notas.models import Curso, Estudiante
    c = Curso.objects.filter(pk=curso, colegio=colegio).first()
    etapa = etapa_de_grado(c.grado) if c and c.grado is not None else ''
    if not etapa:
        raise Http404
    ests = list(Estudiante.objects.filter(colegio=colegio, curso=c, is_active=True).select_related('user'))
    uid = {e.user_id: e for e in ests}
    intentos = list(IntentoCamino.objects.filter(usuario_id__in=uid, etapa=etapa).order_by('creado'))
    ids = set()
    for it in intentos:
        ids |= {int(k) for k in (it.detalle or {}) if str(k).isdigit()}
    preg = {p.id: p for p in PreguntaCamino.objects.filter(id__in=ids)}
    por_area, por_hab, por_preg, por_est = {}, {}, {}, {}
    for it in intentos:
        st = por_est.setdefault(it.usuario_id, {'r': [], 'ult': None, 'sim': None})
        st['ult'] = it.creado
        if it.modo in ('simulacro', 'armado'):
            st['sim'] = it
        for k, v in (it.detalle or {}).items():
            p = preg.get(int(k)) if str(k).isdigit() else None
            if not p:
                continue
            v = int(bool(v))
            st['r'].append(v)
            por_area.setdefault(p.area, []).append(v)
            por_hab.setdefault((p.area, p.competencia), []).append(v)
            por_preg.setdefault(p.id, []).append(v)
    pct = lambda r: round(100 * sum(r) / len(r)) if r else None  # noqa: E731
    orden = ETAPAS_CAMINO[etapa]['areas']
    areas = [{'nombre': AREAS_CAMINO[a]['nombre'], 'color': AREAS_CAMINO[a]['color'], 'pct': pct(por_area.get(a, [])),
              'n': len(por_area.get(a, []))} for a in orden]
    habs = sorted([{'area': AREAS_CAMINO[a]['nombre'], 'color': AREAS_CAMINO[a]['color'], 'nombre': h, 'pct': pct(r), 'n': len(r)}
                   for (a, h), r in por_hab.items() if len(r) >= 3], key=lambda x: x['pct'])
    dificiles = sorted([{'p': preg[i], 'pct': pct(r), 'n': len(r), 'area': AREAS_CAMINO[preg[i].area]['nombre']}
                        for i, r in por_preg.items() if len(r) >= 3], key=lambda x: x['pct'])[:10]
    hace = timezone.now() - datetime.timedelta(days=14)
    filas = []
    for e in sorted(ests, key=lambda e: (e.user.last_name or e.user.username).lower()):
        st = por_est.get(e.user_id)
        filas.append({'nombre': e.user.get_full_name() or e.user.username, 'uid': e.user_id, 'n': len(st['r']) if st else 0,
                      'pct': pct(st['r']) if st else None, 'ult': st['ult'] if st else None,
                      'sim': st['sim'] if st else None, 'alerta': not st or st['ult'] < hace})
    return render(request, 'concurso/camino_informe_curso.html', {
        'base': _base(request), 'curso': c, 'e': ETAPAS_CAMINO[etapa], 'etapa': etapa, 'areas': areas, 'debiles': habs[:6],
        'dificiles': dificiles, 'filas': filas, 'activos': sum(1 for f in filas if f['n']),
        'sin_practica': sum(1 for f in filas if f['alerta']), 'pct': pct([v for st in por_est.values() for v in st['r']]),
    })
