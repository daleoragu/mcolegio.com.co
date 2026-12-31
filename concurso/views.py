"""Concurso docente: práctica por componentes, simulacros con tiempo y repaso de lo fallado.

Abierto para cualquier cuenta que no sea de estudiante (docentes, directivos y docentes de Mi Salón Virtual).
El banco de preguntas lo administra el superusuario de la plataforma.
"""
import datetime
import json
import re

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.views.decorators.http import require_POST

from . import banco as banco_mod
from .models import (CATALOGO, CATEGORIAS_DOC, COMPONENTES, EXT_DOC, MAX_DOC, MENU_RUTAS, RUTA_INICIAL, RUTAS, SECCIONES_GUIA,
                     Documento, Guia, fuentes,
                     Pregunta, ProgresoConcurso)
from .texto import a_html

MAX_CUERPO = 400_000
_FECHA = re.compile(r'^\d{4}-\d{2}-\d{2}$')


def puede_entrar(user):
    return bool(user.is_authenticated and user.is_active and getattr(user, 'estudiante', None) is None)


def _base(request):
    return 'notas/base.html' if getattr(request, 'colegio', None) is not None else 'aula/base_salon.html'


def _entero(v, lo, hi):
    try:
        return max(lo, min(hi, int(v)))
    except (TypeError, ValueError):
        return lo


def limpiar(d):
    """Deja solo lo que el progreso puede tener, con tamaños y valores acotados."""
    d = d if isinstance(d, dict) else {}
    salida = {'p': {}, 'sim': [], 'dias': {}, 'ruta': d.get('ruta') if d.get('ruta') in RUTAS else ''}
    # «Mis capacitaciones»: las que la persona guardó (o abrió), en el orden en que las fue escogiendo.
    mias = d.get('mias') if isinstance(d.get('mias'), list) else []
    salida['mias'] = list(dict.fromkeys(r for r in mias[:60] if isinstance(r, str) and r in RUTAS))[:30]
    for k, v in list((d.get('p') or {}).items())[:20000]:
        if not str(k).isdigit() or not isinstance(v, dict):
            continue
        n = v.get('n') if isinstance(v.get('n'), str) and _FECHA.match(v.get('n')) else ''
        i = _entero(v.get('i'), 0, 100000)
        salida['p'][str(k)] = {'c': _entero(v.get('c'), 0, 5), 'n': n, 'a': min(i, _entero(v.get('a'), 0, 100000)), 'i': i}
    for s in (d.get('sim') or [])[-60:]:
        if not isinstance(s, dict) or s.get('r') not in RUTAS:
            continue
        n = _entero(s.get('n'), 1, 500)
        comp = {}
        for c, par in (s.get('comp') or {}).items():
            if c in COMPONENTES and isinstance(par, list) and len(par) == 2:
                t = _entero(par[1], 0, 500)
                comp[c] = [min(t, _entero(par[0], 0, 500)), t]
        salida['sim'].append({'f': s.get('f') if isinstance(s.get('f'), str) and _FECHA.match(s.get('f')) else '',
                              'r': s['r'], 'n': n, 'a': min(n, _entero(s.get('a'), 0, 500)), 's': _entero(s.get('s'), 0, 86400),
                              'comp': comp})
    for f, n in sorted((d.get('dias') or {}).items())[-400:]:
        if isinstance(f, str) and _FECHA.match(f):
            salida['dias'][f] = _entero(n, 0, 5000)
    # Dominio por tema (como Khan Academy): últimos resultados de los retos del tema, en porcentaje.
    salida['t'] = {}
    for k, v in list((d.get('t') or {}).items())[:600]:
        if not isinstance(k, str) or '|' not in k or len(k) > 120 or not isinstance(v, dict):
            continue
        h = [_entero(x, 0, 100) for x in (v.get('h') or [])[-6:] if isinstance(x, (int, float))]
        f = v.get('f') if isinstance(v.get('f'), str) and _FECHA.match(v.get('f')) else ''
        salida['t'][k] = {'h': h, 'f': f}
    # Tiempo de estudio por día (segundos), meta diaria (minutos) y videos terminados.
    salida['seg'] = {f: _entero(n, 0, 86400) for f, n in sorted((d.get('seg') or {}).items())[-400:]
                     if isinstance(f, str) and _FECHA.match(f)}
    salida['meta'] = _entero(d.get('meta') or 20, 5, 240)
    salida['v'] = {str(k): 1 for k in list((d.get('v') or {}).keys())[:2000] if str(k).isdigit()}
    # Avance de las lecciones (página de unidad): guías leídas, textos oficiales leídos, mejor puntaje de cada
    # presentación y los últimos resultados de la prueba de cada unidad.
    from . import lecciones as L
    from . import normas as N
    salida['g'] = {str(k): 1 for k in list((d.get('g') or {}).keys())[:3000] if str(k).isdigit()}
    salida['x'] = {k: 1 for k in list((d.get('x') or {}).keys())[:500] if isinstance(k, str) and N.existe(k)}
    salida['pr'] = {k: _entero(v, 0, 100) for k, v in list((d.get('pr') or {}).items())[:500]
                    if isinstance(k, str) and len(k) < 80 and L.existe(k)}
    salida['u'] = {c: [_entero(x, 0, 100) for x in v[-6:] if isinstance(x, (int, float))]
                   for c, v in list((d.get('u') or {}).items())[:40] if c in COMPONENTES and isinstance(v, list)}
    # Nivel de complejidad elegido a mano por módulo (si no está, va en automático).
    salida['niv'] = {r: _entero(n, 1, 4) for r, n in list((d.get('niv') or {}).items())[:40] if r in RUTAS}
    # Plan de cuestionarios progresivo por módulo: fecha de inicio, preguntas diarias de las dos primeras semanas,
    # cuánto se multiplica cada dos semanas, tope opcional y el resultado de cada día ([correctas, preguntas]).
    salida['plan'] = {}
    for r, pl in list((d.get('plan') or {}).items())[:40]:
        if r not in RUTAS or not isinstance(pl, dict) or not (isinstance(pl.get('ini'), str) and _FECHA.match(pl['ini'])):
            continue
        try:
            factor = round(min(3.0, max(1.0, float(pl.get('f', 1.5)))), 2)
        except (TypeError, ValueError):
            factor = 1.5
        h = {}
        for fch, par in sorted((pl.get('h') or {}).items())[-400:]:
            if isinstance(fch, str) and _FECHA.match(fch) and isinstance(par, list) and len(par) == 2:
                n = _entero(par[1], 1, 500)
                h[fch] = [min(n, _entero(par[0], 0, 500)), n]
        # cada: semanas entre aumentos; dl: día del cuestionario largo (0 = ninguno); xl: cuántas veces más largo;
        # des: día de descanso (0 = ninguno); sl: segundos por pregunta en el largo (0 = sin tiempo).
        salida['plan'][r] = {'ini': pl['ini'], 'base': _entero(pl.get('base') or 10, 1, 100), 'f': factor,
                             'tope': _entero(pl.get('tope'), 0, 500), 'cada': _entero(pl.get('cada') or 2, 1, 8),
                             'dl': _entero(pl.get('dl', 6), 0, 7), 'xl': _entero(pl.get('xl') or 3, 2, 5),
                             'des': _entero(pl.get('des', 7), 0, 7), 'sl': _entero(pl.get('sl', 120), 0, 600), 'h': h}
    return salida


@login_required
def inicio(request):
    return _inicio(request)


@login_required
def unidad(request, ruta, comp):
    """Página de una unidad (componente de la prueba) con sus lecciones en orden, como en Khan Academy."""
    if ruta not in RUTAS or comp not in RUTAS[ruta]['componentes']:
        raise Http404
    return _inicio(request, ruta, comp)


@login_required
def curso(request, ruta):
    """Enlace propio de cada capacitación (p. ej. /concurso/curso/matematicas/): la abre y la deja como la elegida."""
    if ruta not in RUTAS or not puede_entrar(request.user):
        raise Http404
    progreso, _ = ProgresoConcurso.objects.get_or_create(usuario=request.user)
    datos = progreso.datos if isinstance(progreso.datos, dict) else {}
    mias = limpiar(datos)['mias']
    if datos.get('ruta') != ruta or ruta not in mias:
        datos['ruta'] = ruta
        datos['mias'] = mias + [ruta] if ruta not in mias else mias
        progreso.datos = datos
        progreso.save()
    return _inicio(request, ruta)


def _resumen_rutas():
    """Cada capacitación con sus unidades, los temas y preguntas activas de cada una (contando el material que
    comparte con su ruta de base) y si ya está completa o solo con las unidades comunes."""
    from .lecciones import ordenar_temas
    filas = [(set(rs.split()), c, t) for rs, c, t in Pregunta.objects.filter(activa=True).values_list('rutas', 'componente', 'tema')]
    salida = []
    for k, v in RUTAS.items():
        fu = {c: set(fuentes(k, c)) for c in v['componentes']}
        temas, cuenta = {c: set() for c in fu}, {c: 0 for c in fu}
        for rs, c, t in filas:
            if c in fu and rs & fu[c]:
                cuenta[c] += 1
                if t:
                    temas[c].add(t)
        comps = [{'id': c, 'nombre': COMPONENTES[c], 'temas': ordenar_temas(c, temas[c]), 'n': cuenta[c],
                  'nota': v.get('notas', {}).get(c, '')} for c in v['componentes']]
        listas = sum(1 for c in comps if c['n'])
        salida.append({'id': k, 'nombre': v['nombre'], 'corto': v.get('corto', v['nombre']), 'icono': v['icono'],
                       'personaje': v.get('personaje', ''), 'claves': v.get('claves', ''), 'componentes': comps,
                       'n': sum(cuenta.values()), 'listas': listas, 'completa': listas == len(comps)})
    return salida


def _catalogo(request, resumen):
    """El catálogo con cada capacitación resuelta (nombre, preguntas, estado y su enlace propio), en su orden."""
    por_id = {r['id']: r for r in _enlaces(request, resumen)}
    salida = []
    for g in CATALOGO:
        cursos = [dict(c, items=[por_id[m] for m in c['modulos'] if m in por_id]) for c in g['cursos']]
        salida.append(dict(g, cursos=cursos, n=sum(len(c['items']) for c in cursos)))
    return salida


@login_required
def escoger(request):
    """«Escoja qué capacitación quiere tomar»: el catálogo con el enlace de cada curso."""
    if not puede_entrar(request.user):
        raise Http404
    progreso = ProgresoConcurso.objects.filter(usuario=request.user).first()
    prog = limpiar(progreso.datos if progreso else {})
    resumen = _resumen_rutas()
    por_id = {r['id']: r for r in _enlaces(request, [dict(r) for r in resumen])}
    mias = []
    for r in prog['mias']:
        if r in por_id:
            simulacros = sum(1 for x in prog['sim'] if x['r'] == r)
            mias.append(dict(por_id[r], simulacros=simulacros, actual=r == prog['ruta']))
    return render(request, 'concurso/escoger.html', {
        'base': _base(request), 'catalogo': _catalogo(request, resumen), 'actual': prog['ruta'],
        'mias': mias, 'mias_ids': prog['mias'],
    })


@require_POST
@login_required
def mias(request):
    """Guarda o quita una capacitación de «Mis capacitaciones» y vuelve a la portada."""
    if not puede_entrar(request.user):
        raise Http404
    ruta, accion = request.POST.get('ruta', ''), request.POST.get('accion', '')
    if ruta not in RUTAS or accion not in ('guardar', 'quitar'):
        raise Http404
    progreso, _ = ProgresoConcurso.objects.get_or_create(usuario=request.user)
    datos = progreso.datos if isinstance(progreso.datos, dict) else {}
    lista = [r for r in limpiar(datos)['mias'] if r != ruta]
    if accion == 'guardar':
        lista.append(ruta)
    datos['mias'] = lista[-30:]
    progreso.datos = datos
    progreso.save()
    nombre = RUTAS[ruta]['nombre']
    messages.success(request, f'«{nombre}» quedó en Mis capacitaciones.' if accion == 'guardar'
                     else f'Quitamos «{nombre}» de Mis capacitaciones. Su avance se conserva.')
    return redirect(reverse('concurso:escoger') + ('#mias' if accion == 'guardar' else ''))


def _enlaces(request, lista):
    """Le pone a cada capacitación su enlace propio (relativo y completo, para copiarlo o compartirlo)."""
    for r in lista:
        r['url'] = reverse('concurso:curso', args=[r['id']])
        r['enlace'] = request.build_absolute_uri(r['url'])
    return lista


def _material():
    """El material que va al inicio del curso y de cada unidad: las guías de estudio de cada sección y los documentos
    de la convocatoria, cada uno con las capacitaciones a las que sirve (la página filtra por el curso abierto)."""
    guias = {}
    for g in Guia.objects.filter(activa=True).only('id', 'titulo', 'resumen', 'tema', 'seccion', 'rutas', 'orden').order_by('orden', 'pk'):
        rs = [k for k, v in RUTAS.items() if (g.seccion == 'general' or g.seccion in v['componentes']) and _sirve(g, k, g.seccion)]
        if rs:
            guias.setdefault(g.seccion, []).append({'id': g.pk, 'u': reverse('concurso:guia', args=[g.pk]), 't': g.titulo,
                                                    'r': g.resumen, 'tema': g.tema, 'rutas': rs})
    orden_cat = list(CATEGORIAS_DOC)
    docs = sorted(Documento.objects.filter(activo=True),
                  key=lambda d: (orden_cat.index(d.categoria) if d.categoria in orden_cat else 99, d.orden, d.titulo))
    url_docs = reverse('concurso:documentos')
    return {'guias': guias, 'docs': [{'id': d.pk, 't': d.titulo, 'cat': CATEGORIAS_DOC.get(d.categoria, ''),
                                      'u': f'{url_docs}?doc={d.pk}#doc-{d.pk}', 'rutas': d.lista_rutas()} for d in docs]}


def _inicio(request, ruta_ini='', unidad_ini=''):
    if not puede_entrar(request.user):
        raise Http404
    progreso = ProgresoConcurso.objects.filter(usuario=request.user).first()
    prog = limpiar(progreso.datos if progreso else {})
    rutas = _resumen_rutas()
    # Mapa «componente|tema» -> guía (enlace y si tiene video), para Guía · Video · Reto de cada tema.
    guias = {}
    # Un tema puede tener varias guías (la explicación y las fichas de repaso): va la que tenga video, si no la primera.
    # Los temas con guion de pizarra (concurso/guiones) tienen video aunque la guía no traiga enlace.
    from . import videos as VID
    con_pizarra = VID.temas_con_video()
    for g in Guia.objects.filter(activa=True).exclude(tema='').order_by('orden', 'pk'):
        k = f'{g.seccion}|{g.tema}'
        if k not in guias or (g.video and not guias[k]['link']):
            guias[k] = {'u': reverse('concurso:guia', args=[g.pk]), 'v': bool(g.video) or k in con_pizarra,
                        'link': bool(g.video), 'id': g.pk}
    for x in guias.values():
        del x['link']
    # Lecciones de normas de cada unidad: presentación y texto oficial.
    from . import normas as N
    normas_unidad = {c: [{'t': N.NORMAS[sl][0], 'n': N.NORMAS[sl][1],
                          'p': reverse('concurso:norma_presentacion', args=[sl]),
                          'x': reverse('concurso:norma', args=[sl])} for sl in lista]
                     for c, lista in N.por_componente().items()}
    from . import referentes as R
    from . import lecciones as L
    men_unidad = {c: [{'t': R.REFERENTES[sl]['titulo'], 'n': R.REFERENTES[sl]['nombre'],
                       'p': reverse('concurso:referente_presentacion', args=[sl]), 'x': R.REFERENTES[sl]['pdf']}
                      for sl in lista] for c, lista in R.por_componente().items()}
    # Sin curso elegido todavía (ni guardado ni en el enlace): primero «Escoja qué capacitación quiere tomar».
    elegida = bool(ruta_ini or request.GET or prog['ruta'])
    catalogo = _catalogo(request, [dict(r) for r in rutas])
    return render(request, 'concurso/inicio.html', {
        'base': _base(request), 'rutas': rutas, 'normas_unidad': normas_unidad, 'men_unidad': men_unidad, 'progreso': prog,
        'lecciones': L.para_inicio(), 'ruta_ini': ruta_ini, 'unidad_ini': unidad_ini,
        'hoy': datetime.date.today().isoformat(), 'es_admin': request.user.is_superuser, 'guias': guias,
        'catalogo': catalogo, 'pestana': 'practicar', 'ruta_elegida': elegida, 'actual': prog['ruta'], 'material': _material(),
        'ruta_nombre': RUTAS[ruta_ini or prog['ruta'] or RUTA_INICIAL]['nombre'],
    })


@login_required
def preguntas(request, ruta):
    if not puede_entrar(request.user) or ruta not in RUTAS:
        raise Http404
    filtro = Q()
    for c in RUTAS[ruta]['componentes']:
        for f in fuentes(ruta, c):
            filtro |= Q(componente=c, rutas__contains=f)
    qs = Pregunta.objects.filter(filtro, activa=True)
    # Comprobación exacta (rutas__contains también encontraría un id dentro de otro).
    return JsonResponse({'preguntas': [p.como_dict() for p in qs if set(p.lista_rutas()) & set(fuentes(ruta, p.componente))]})


@require_POST
@login_required
def guardar(request):
    if not puede_entrar(request.user):
        raise Http404
    if len(request.body or b'') > MAX_CUERPO:
        return JsonResponse({'ok': False, 'error': 'Demasiados datos.'}, status=400)
    try:
        datos = json.loads(request.body or b'{}')
    except ValueError:
        return JsonResponse({'ok': False, 'error': 'Los datos no llegaron bien.'}, status=400)
    progreso, _ = ProgresoConcurso.objects.get_or_create(usuario=request.user)
    nuevos = limpiar(datos)
    # El tiempo de estudio, los videos vistos, las guías y textos leídos y los puntajes de las presentaciones los lleva
    # solo el servidor (vista «tiempo»), para que una pestaña vieja no borre lo que sumó otra.
    viejos = limpiar(progreso.datos)
    for k in ('seg', 'v', 'g', 'x', 'pr', 'mias'):
        nuevos[k] = viejos[k]
    progreso.datos = nuevos
    progreso.save()
    return JsonResponse({'ok': True})


@require_POST
@login_required
def tiempo(request):
    """Suma segundos de estudio de hoy (máximo 120 por llamada) y marca lo terminado: videos, guías y textos
    leídos, y el puntaje de las presentaciones."""
    if not puede_entrar(request.user):
        raise Http404
    try:
        datos = json.loads(request.body or b'{}')
    except ValueError:
        return JsonResponse({'ok': False}, status=400)
    progreso, _ = ProgresoConcurso.objects.get_or_create(usuario=request.user)
    d = limpiar(progreso.datos)
    hoy = datetime.date.today().isoformat()
    seg = _entero(datos.get('seg'), 0, 120) if isinstance(datos, dict) else 0
    if seg:
        d['seg'][hoy] = min(86400, d['seg'].get(hoy, 0) + seg)
        d['dias'].setdefault(hoy, 0)
    datos = datos if isinstance(datos, dict) else {}
    video = str(datos.get('video', ''))
    if video.isdigit() and Guia.objects.filter(pk=int(video), activa=True).exists():
        d['v'][video] = 1
    guia_leida = str(datos.get('guia', ''))
    if guia_leida.isdigit() and Guia.objects.filter(pk=int(guia_leida), activa=True).exists():
        d['g'][guia_leida] = 1
    from . import lecciones as L
    from . import normas as N
    texto_leido = str(datos.get('texto', ''))
    if N.existe(texto_leido):
        d['x'][texto_leido] = 1
    pres = str(datos.get('pres', ''))
    if L.existe(pres):
        d['pr'][pres] = max(d['pr'].get(pres, 0), _entero(datos.get('pct'), 0, 100))
    progreso.datos = d
    progreso.save()
    return JsonResponse({'ok': True, 'hoy': d['seg'].get(hoy, 0), 'meta': d['meta']})


# --- Banco de preguntas (solo el administrador de la plataforma) -------------------------------------------------
def _solo_admin(request):
    if not (request.user.is_authenticated and request.user.is_superuser):
        raise Http404


@login_required
def banco(request):
    _solo_admin(request)
    qs = Pregunta.objects.all()
    ruta, comp, buscar = request.GET.get('ruta', ''), request.GET.get('componente', ''), request.GET.get('q', '').strip()
    if ruta in RUTAS:
        qs = qs.filter(rutas__contains=ruta)
    if comp in COMPONENTES:
        qs = qs.filter(componente=comp)
    if buscar:
        qs = qs.filter(enunciado__icontains=buscar)
    return render(request, 'concurso/banco.html', {
        'base': _base(request), 'preguntas': qs[:500], 'total': qs.count(), 'rutas': RUTAS, 'componentes': COMPONENTES,
        'f_ruta': ruta, 'f_comp': comp, 'f_q': buscar,
    })


@login_required
def editar(request, pk=None):
    _solo_admin(request)
    p = get_object_or_404(Pregunta, pk=pk) if pk else Pregunta(rutas='matematicas', componente='disciplinar', correcta='A')
    error = ''
    if request.method == 'POST':
        if request.POST.get('accion') == 'borrar' and p.pk:
            p.delete()
            messages.success(request, 'Pregunta borrada.')
            return redirect('concurso:banco')
        rutas = [r for r in request.POST.getlist('rutas') if r in RUTAS]
        datos = {k: request.POST.get(k, '').strip() for k in ('tema', 'contexto', 'enunciado', 'opcion_a', 'opcion_b',
                                                                'opcion_c', 'opcion_d', 'explicacion', 'pistas')}
        comp, correcta = request.POST.get('componente'), request.POST.get('correcta')
        if not rutas or comp not in COMPONENTES or correcta not in ('A', 'B', 'C', 'D') or \
                not all(datos[k] for k in ('enunciado', 'opcion_a', 'opcion_b', 'opcion_c', 'opcion_d')):
            error = 'Revise: al menos una ruta, el componente, el enunciado, las cuatro opciones y la respuesta correcta.'
        for k, v in datos.items():
            setattr(p, k, v[:80] if k == 'tema' else v)
        p.rutas, p.componente, p.correcta = ' '.join(rutas), comp if comp in COMPONENTES else p.componente, correcta or p.correcta
        p.dificultad = _entero(request.POST.get('dificultad'), 1, 4)
        pq = [request.POST.get(f'por_que_{x}', '').strip()[:1000] for x in 'abcd']
        p.por_que = pq if any(pq) else []
        p.activa = request.POST.get('activa') == '1'
        if not error:
            p.save()
            messages.success(request, 'Pregunta guardada.')
            return redirect('concurso:nueva' if request.POST.get('accion') == 'otra' else 'concurso:banco')
    return render(request, 'concurso/editar.html', {
        'base': _base(request), 'p': p, 'rutas': RUTAS, 'componentes': COMPONENTES, 'error': error,
        'mis_rutas': p.lista_rutas(), 'por_que': list(zip('ABCD', 'abcd', p.lista_por_que() or [''] * 4)),
    })


@login_required
def plantilla(request):
    _solo_admin(request)
    r = HttpResponse(banco_mod.plantilla_excel(),
                     content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    r['Content-Disposition'] = 'attachment; filename="plantilla-preguntas-concurso.xlsx"'
    return r


@require_POST
@login_required
def importar(request):
    _solo_admin(request)
    archivo = request.FILES.get('archivo')
    if not archivo or not archivo.name.lower().endswith('.xlsx') or archivo.size > 5 * 1024 * 1024:
        messages.error(request, 'Suba la plantilla en formato .xlsx (máximo 5 MB).')
        return redirect('concurso:banco')
    try:
        creadas, errores = banco_mod.importar_excel(archivo)
    except Exception:
        messages.error(request, 'No se pudo leer el archivo. Use la plantilla de Excel.')
        return redirect('concurso:banco')
    messages.success(request, f'{creadas} pregunta(s) agregadas.')
    for e in errores[:15]:
        messages.warning(request, e)
    return redirect('concurso:banco')


@require_POST
@login_required
def cargar_base_vista(request):
    _solo_admin(request)
    n = banco_mod.cargar_todo()
    messages.success(request, f'{n} pregunta(s) base agregadas.' if n else 'Ya estaban todas las preguntas base.')
    return redirect('concurso:banco')


# --- Guías de estudio ---------------------------------------------------------------------------------------------
def _sirve(obj, ruta, comp=None):
    """¿Esta guía o documento sirve para la ruta? Es suya o de la ruta con la que comparte ese componente."""
    return bool(set(obj.lista_rutas()) & set(fuentes(ruta, comp)))


def _ruta_pedida(request):
    r = request.GET.get('ruta', '')
    if r in RUTAS:
        return r
    progreso = ProgresoConcurso.objects.filter(usuario=request.user).first()
    r = (progreso.datos or {}).get('ruta') if progreso else None
    return r if r in RUTAS else RUTA_INICIAL


@login_required
def guias(request):
    if not puede_entrar(request.user):
        raise Http404
    ruta = _ruta_pedida(request)
    secciones = ['general'] + RUTAS[ruta]['componentes']
    todas = [g for g in Guia.objects.filter(activa=True, seccion__in=secciones) if _sirve(g, ruta, g.seccion)]
    leidas = _guias_leidas(request.user)
    libros = []
    for s in secciones:
        gs = [g for g in todas if g.seccion == s]
        if not gs:
            continue
        hechas = sum(1 for g in gs if str(g.pk) in leidas)
        k = len(libros)
        libros.append({'id': s, 'nombre': SECCIONES_GUIA[s], 'guias': gs, 'n': len(gs), 'leidas': hechas,
                       'pct': round(100 * hechas / len(gs)), 'capitulo': k + 1,
                       'color': COLORES_LIBRO[k % len(COLORES_LIBRO)], 'icono': ICONOS_LIBRO.get(s, 'fa-book'),
                       'abrir': next((g for g in gs if str(g.pk) not in leidas), gs[0])})
    return render(request, 'concurso/guias.html', {
        'base': _base(request), 'ruta': ruta, 'rutas': RUTAS, 'menu_rutas': MENU_RUTAS, 'libros': libros,
        'total': len(todas), 'total_leidas': sum(x['leidas'] for x in libros),
        'es_admin': request.user.is_superuser, 'pestana': 'guias',
    })


# El estante de guías: cada unidad es un libro con su color y su ícono.
COLORES_LIBRO = ['#4f46e5', '#0e7490', '#b45309', '#be185d', '#15803d', '#7c3aed', '#c2410c', '#0369a1', '#9f1239']
ICONOS_LIBRO = {
    'general': 'fa-compass', 'basicas': 'fa-calculator', 'lectura': 'fa-book-open-reader',
    'pedagogica': 'fa-chalkboard-user', 'disciplinar': 'fa-square-root-variable', 'gestion': 'fa-sitemap',
    'convivencia': 'fa-handshake', 'normativa': 'fa-scale-balanced', 'situacional': 'fa-people-arrows',
    'orientacion': 'fa-hands-holding-child', 'disc_preescolar': 'fa-shapes', 'disc_primaria': 'fa-pencil',
    'disc_lenguaje': 'fa-spell-check', 'disc_ingles': 'fa-language', 'disc_naturales': 'fa-leaf',
    'disc_fisica': 'fa-atom', 'disc_quimica': 'fa-flask', 'disc_sociales': 'fa-earth-americas',
    'disc_filosofia': 'fa-brain', 'disc_economia': 'fa-landmark', 'disc_deporte': 'fa-person-running',
    'disc_artistica': 'fa-palette', 'disc_tecnologia': 'fa-microchip', 'disc_etica': 'fa-hand-holding-heart',
    'disc_religion': 'fa-dove',
}


def _guias_leidas(usuario):
    p = ProgresoConcurso.objects.filter(usuario=usuario).only('datos').first()
    return set((p.datos.get('g') or {}).keys()) if p and isinstance(p.datos, dict) else set()


_H3 = re.compile(r'<h3>(.*?)</h3>')


def _con_apartados(html):
    """Pone un ancla a cada subtítulo de la guía y devuelve la lista para el índice del libro."""
    apartados = []

    def poner(m):
        apartados.append({'id': f'ap-{len(apartados) + 1}', 'titulo': re.sub(r'<[^>]+>', '', m.group(1))})
        return f'<h3 id="{apartados[-1]["id"]}">{m.group(1)}</h3>'
    return mark_safe(_H3.sub(poner, str(html))), apartados


def _normas_guia(g):
    from . import normas as N
    return [N.info(s) for s in N.menciones(f'{g.titulo}\n{g.resumen}\n{g.contenido}')]


def _guia_del_video(seccion, tema):
    """La guía que lleva el video del tema: la primera que tenga un enlace de video o, si ninguna, la primera."""
    gs = list(Guia.objects.filter(activa=True, seccion=seccion, tema=tema).order_by('orden', 'pk').only('pk', 'video'))
    return next((x for x in gs if x.video), gs[0] if gs else None)


def _video_pizarra(g):
    """El video de pizarra del tema (concurso/guiones), si lo tiene y si esta es la guía que lleva el video."""
    from . import videos as VID
    if not g.tema or g.video:
        return None
    principal = _guia_del_video(g.seccion, g.tema)
    if not principal or principal.pk != g.pk:
        return None
    cfg = VID.config(g.seccion, g.tema)
    return {'id': g.pk, **cfg} if cfg else None


@login_required
def guia(request, pk):
    if not puede_entrar(request.user):
        raise Http404
    g = get_object_or_404(Guia, pk=pk, activa=True)
    ruta = _ruta_pedida(request)
    if not _sirve(g, ruta, g.seccion):
        ruta = g.lista_rutas()[0]
    hermanas = [x for x in Guia.objects.filter(activa=True, seccion=g.seccion).only('id', 'titulo', 'rutas', 'tema', 'resumen')
                if _sirve(x, ruta, g.seccion)]
    mismo_tema = [x for x in hermanas if g.tema and x.tema == g.tema and x.pk != g.pk]
    i = next((k for k, x in enumerate(hermanas) if x.pk == g.pk), 0)
    n_preg = Pregunta.objects.filter(activa=True, componente=g.seccion, tema=g.tema).count() if g.tema else 0
    leidas = _guias_leidas(request.user)
    html, apartados = _con_apartados(a_html(g.contenido))
    secciones = ['general'] + RUTAS[ruta]['componentes']
    k = secciones.index(g.seccion) if g.seccion in secciones else 0
    return render(request, 'concurso/guia.html', {
        'base': _base(request), 'g': g, 'html': html, 'seccion': SECCIONES_GUIA.get(g.seccion, ''),
        'apartados': apartados, 'leida': str(g.pk) in leidas, 'pagina': i + 1, 'paginas': len(hermanas),
        'indice': [{'pk': x.pk, 'titulo': x.titulo, 'leida': str(x.pk) in leidas, 'actual': x.pk == g.pk} for x in hermanas],
        'libro_color': COLORES_LIBRO[k % len(COLORES_LIBRO)], 'libro_icono': ICONOS_LIBRO.get(g.seccion, 'fa-book'),
        'anterior': hermanas[i - 1] if i > 0 else None, 'siguiente': hermanas[i + 1] if i + 1 < len(hermanas) else None,
        'n_preg': n_preg, 'ruta': ruta, 'mismo_tema': mismo_tema,
        'unidad_url': reverse('concurso:unidad', args=[ruta, g.seccion]) if g.seccion in RUTAS[ruta]['componentes'] else '',
        'unidad_nombre': COMPONENTES.get(g.seccion, ''), 'normas_guia': _normas_guia(g), 'es_admin': request.user.is_superuser, 'pestana': 'guias',
        'video_cfg': {'id': g.pk, 'yt': g.video_youtube(), 'drive': g.video_drive(),
                      'src': '' if (g.video_youtube() or g.video_drive()) else g.video,
                      'preguntas': g.preguntas_video()} if g.video else _video_pizarra(g),
    })


@login_required
def guia_editar(request, pk=None):
    _solo_admin(request)
    g = get_object_or_404(Guia, pk=pk) if pk else Guia(seccion='general')
    error = ''
    if request.method == 'POST':
        if request.POST.get('accion') == 'borrar' and g.pk:
            g.delete()
            messages.success(request, 'Guía borrada.')
            return redirect('concurso:guias')
        g.titulo = request.POST.get('titulo', '').strip()[:160]
        g.resumen = request.POST.get('resumen', '').strip()[:300]
        g.tema = request.POST.get('tema', '').strip()[:80]
        g.contenido = request.POST.get('contenido', '').strip()
        video = request.POST.get('video', '').strip()[:200]
        g.video = video if video.startswith('https://') else ''
        g.video_preguntas = request.POST.get('video_preguntas', '').strip()[:20000]
        sec = request.POST.get('seccion')
        g.seccion = sec if sec in SECCIONES_GUIA else g.seccion
        g.rutas = ' '.join(r for r in request.POST.getlist('rutas') if r in RUTAS)
        g.orden = _entero(request.POST.get('orden'), 0, 999)
        g.activa = request.POST.get('activa') == '1'
        if not g.titulo or not g.contenido:
            error = 'La guía necesita título y contenido.'
        else:
            g.save()
            messages.success(request, 'Guía guardada.')
            return redirect('concurso:guia', g.pk)
    return render(request, 'concurso/guia_editar.html', {
        'base': _base(request), 'g': g, 'rutas': RUTAS, 'secciones': SECCIONES_GUIA, 'error': error,
        'mis_rutas': g.rutas.split(), 'pestana': 'guias',
    })


# --- Documentos de la convocatoria ---------------------------------------------------------------------------------
@login_required
def documentos(request):
    if not puede_entrar(request.user):
        raise Http404
    ruta = _ruta_pedida(request)
    docs = [d for d in Documento.objects.filter(activo=True) if _sirve(d, ruta)]
    for d in docs:
        d.html = a_html(d.explicacion)
    grupos = [{'id': k, 'nombre': v, 'docs': [d for d in docs if d.categoria == k]} for k, v in CATEGORIAS_DOC.items()]
    abierto = _entero(request.GET.get('doc'), 0, 10 ** 9)   # el que se pidió desde una unidad llega abierto
    return render(request, 'concurso/documentos.html', {
        'base': _base(request), 'ruta': ruta, 'rutas': RUTAS, 'menu_rutas': MENU_RUTAS, 'grupos': [g for g in grupos if g['docs']],
        'abierto': abierto if any(d.pk == abierto for d in docs) else 0,
        'es_admin': request.user.is_superuser, 'pestana': 'documentos',
    })


@login_required
def documento_archivo(request, pk):
    if not puede_entrar(request.user):
        raise Http404
    d = get_object_or_404(Documento, pk=pk, activo=True)
    if not d.archivo:
        raise Http404
    try:
        url = d.archivo.url
    except Exception:
        raise Http404
    if url.startswith('http'):
        return redirect(url)   # enlace firmado del Space privado, vence en unas horas
    from django.http import FileResponse
    return FileResponse(d.archivo.open('rb'), as_attachment=False, filename=d.nombre_archivo or 'documento')


@login_required
def documento_editar(request, pk=None):
    _solo_admin(request)
    d = get_object_or_404(Documento, pk=pk) if pk else Documento()
    error = ''
    if request.method == 'POST':
        if request.POST.get('accion') == 'borrar' and d.pk:
            if d.archivo:
                d.archivo.delete(save=False)
            d.delete()
            messages.success(request, 'Documento borrado.')
            return redirect('concurso:documentos')
        d.titulo = request.POST.get('titulo', '').strip()[:200]
        cat = request.POST.get('categoria')
        d.categoria = cat if cat in CATEGORIAS_DOC else d.categoria
        d.rutas = ' '.join(r for r in request.POST.getlist('rutas') if r in RUTAS)
        d.explicacion = request.POST.get('explicacion', '').strip()
        enlace = request.POST.get('enlace', '').strip()[:200]
        d.enlace = enlace if enlace.startswith('https://') or enlace.startswith('http://') else ''
        try:
            d.fecha = datetime.date.fromisoformat(request.POST.get('fecha', '')) if request.POST.get('fecha') else None
        except ValueError:
            d.fecha = None
        d.orden = _entero(request.POST.get('orden'), 0, 999)
        d.activo = request.POST.get('activo') == '1'
        archivo = request.FILES.get('archivo')
        if not d.titulo:
            error = 'El documento necesita un título.'
        elif archivo and (not archivo.name.lower().endswith(EXT_DOC) or archivo.size > MAX_DOC):
            error = 'El archivo debe ser PDF, Word, Excel o PowerPoint (.pdf, .docx, .xlsx, .pptx) de máximo 20 MB.'
        elif not archivo and not d.archivo and not d.enlace:
            error = 'Suba el archivo o escriba el enlace a la fuente oficial.'
        else:
            if archivo:
                if d.archivo:
                    d.archivo.delete(save=False)
                d.nombre_archivo = archivo.name[-200:]
                d.archivo = archivo
            elif request.POST.get('quitar_archivo') == '1' and d.archivo and d.enlace:
                d.archivo.delete(save=False)
                d.nombre_archivo = ''
            d.save()
            messages.success(request, 'Documento guardado.')
            return redirect('concurso:documentos')
    return render(request, 'concurso/documento_editar.html', {
        'base': _base(request), 'd': d, 'rutas': RUTAS, 'categorias': CATEGORIAS_DOC, 'error': error,
        'mis_rutas': d.rutas.split(), 'pestana': 'documentos',
    })


# --- Normas: texto oficial completo y presentación por norma ----------------------------------------------------------
def _norma_o_404(slug):
    from . import normas as N
    if not N.existe(slug):
        raise Http404
    return N


@login_required
def normas(request):
    if not puede_entrar(request.user):
        raise Http404
    from . import normas as N
    ruta = _ruta_pedida(request)
    por_comp = N.por_componente()
    unidades = [{'id': c, 'nombre': COMPONENTES[c], 'normas': [N.info(s) for s in por_comp.get(c, [])]}
                for c in RUTAS[ruta]['componentes'] if por_comp.get(c)]
    compilado = [N.info(s) for s, v in N.NORMAS.items() if v[2] == 'compilado']
    from . import referentes as R
    por_comp_men = R.por_componente()
    vistos = []
    for c in RUTAS[ruta]['componentes']:
        vistos += [s for s in por_comp_men.get(c, []) if s not in vistos]
    return render(request, 'concurso/normas.html', {
        'base': _base(request), 'ruta': ruta, 'rutas': RUTAS, 'menu_rutas': MENU_RUTAS, 'unidades': unidades, 'compilado': compilado,
        'referentes': [R.info(s) for s in vistos], 'otros_men': R.OTROS,
        'es_admin': request.user.is_superuser, 'pestana': 'normas',
    })


@login_required
def norma(request, slug):
    if not puede_entrar(request.user):
        raise Http404
    N = _norma_o_404(slug)
    datos = N.texto(slug)
    bl = N.bloques(slug)
    indice = [b for b in bl if b['tipo'] == 'a']
    return render(request, 'concurso/norma.html', {
        'base': _base(request), 'n': N.info(slug), 'bloques': bl, 'indice': indice, 'datos': datos,
        'ruta': _ruta_pedida(request), 'rutas': RUTAS, 'pestana': 'normas', 'es_admin': request.user.is_superuser,
    })


@login_required
def norma_presentacion(request, slug):
    if not puede_entrar(request.user):
        raise Http404
    N = _norma_o_404(slug)
    diapos = N.presentacion(slug)
    if diapos is None:
        raise Http404
    return render(request, 'concurso/norma_presentacion.html', {
        'n': N.info(slug), 'diapos': diapos, 'url_texto': reverse('concurso:norma', args=[slug]),
        'url_orbita': reverse('concurso:norma_orbita', args=[slug]),
        'texto_label': 'Texto oficial', 'que': 'la norma', 'url_copiar': reverse('concurso:norma_copiar', args=[slug]),
        'clave': f'n:{slug}',
    })


@login_required
def norma_orbita(request, slug):
    """La misma presentación como «Presentación Órbita» (estilo Prezi): el tema al centro y las ideas a su alrededor."""
    if not puede_entrar(request.user):
        raise Http404
    N = _norma_o_404(slug)
    diapos = N.presentacion(slug)
    if diapos is None:
        raise Http404
    return _orbita(request, N.info(slug)['titulo'], diapos, reverse('concurso:norma_presentacion', args=[slug]))


def _orbita(request, titulo, diapos, volver):
    """Se ve con el reproductor de «Mis presentaciones», sin copiarla: solo verla (sin editar ni grabar)."""
    from .normas_a_presentacion import contenido
    return render(request, 'materiales/presentacion_ver.html', {
        'p': {'titulo': titulo}, 'motor': {'contenido': contenido(diapos, 'lienzo'), 'base': volver, 'audios': {}},
        'es_docente': False, 'volver': volver, 'volver_txt': 'Volver', 'volver_titulo': 'Volver a la presentación',
    })


@require_POST
@login_required
def norma_copiar(request, slug):
    """Copia la presentación de la norma a «Mis presentaciones» para volverla TrazoVivo, video, etc."""
    if not puede_entrar(request.user):
        raise Http404
    N = _norma_o_404(slug)
    diapos = N.presentacion(slug)
    if diapos is None:
        raise Http404
    return _copiar_presentacion(request, N.info(slug)['titulo'], diapos,
                                reverse('concurso:norma_presentacion', args=[slug]))


def _copiar_presentacion(request, titulo, diapos, volver):
    from materiales.views import Acceso
    from materiales.models import Presentacion
    from .normas_a_presentacion import contenido
    a = Acceso(request)
    if not a.ok:
        messages.error(request, '«Mis presentaciones» es para docentes con cuenta de colegio o de Mi Salón.')
        return redirect(volver)
    estilo = request.POST.get('estilo')
    estilo = estilo if estilo in ('diapositivas', 'pizarra', 'lienzo') else 'pizarra'
    p = Presentacion.objects.create(propietario=request.user, colegio=a.colegio, titulo=titulo[:120],
                                    estilo=estilo, contenido=contenido(diapos, estilo))
    messages.success(request, f'Se copió «{titulo}» a Mis presentaciones. Ajústela, agregue personajes y voz.')
    return redirect('materiales:presentacion_editor', pk=p.pk)


def _referente_o_404(slug):
    from . import referentes as R
    if not R.existe(slug) or R.presentacion(slug) is None:
        raise Http404
    return R


@login_required
def referente_presentacion(request, slug):
    """Presentación propia de un documento del MEN (Estándares, Lineamientos, DBA…) con citas breves y el PDF oficial."""
    if not puede_entrar(request.user):
        raise Http404
    R = _referente_o_404(slug)
    return render(request, 'concurso/norma_presentacion.html', {
        'n': R.info(slug), 'diapos': R.presentacion(slug), 'url_texto': R.REFERENTES[slug]['pdf'],
        'texto_label': 'Documento oficial (PDF)', 'que': 'el documento', 'externo': True,
        'url_copiar': reverse('concurso:referente_copiar', args=[slug]), 'clave': f'm:{slug}',
        'url_orbita': reverse('concurso:referente_orbita', args=[slug]),
    })


@login_required
def referente_orbita(request, slug):
    if not puede_entrar(request.user):
        raise Http404
    R = _referente_o_404(slug)
    return _orbita(request, R.REFERENTES[slug]['titulo'], R.presentacion(slug),
                   reverse('concurso:referente_presentacion', args=[slug]))


@require_POST
@login_required
def referente_copiar(request, slug):
    if not puede_entrar(request.user):
        raise Http404
    R = _referente_o_404(slug)
    return _copiar_presentacion(request, R.REFERENTES[slug]['titulo'], R.presentacion(slug),
                                reverse('concurso:referente_presentacion', args=[slug]))
