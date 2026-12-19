"""Concurso docente: práctica por componentes, simulacros con tiempo y repaso de lo fallado.

Abierto para cualquier cuenta que no sea de estudiante (docentes, directivos y docentes de Mi Salón Virtual).
El banco de preguntas lo administra el superusuario de la plataforma.
"""
import datetime
import json
import re

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import banco as banco_mod
from .models import COMPONENTES, RUTAS, Pregunta, ProgresoConcurso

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
    return salida


@login_required
def inicio(request):
    if not puede_entrar(request.user):
        raise Http404
    progreso = ProgresoConcurso.objects.filter(usuario=request.user).first()
    cuenta = {r: Pregunta.objects.filter(activa=True, rutas__contains=r).count() for r in RUTAS}
    rutas = [{'id': k, 'nombre': v['nombre'], 'icono': v['icono'], 'n': cuenta[k],
              'componentes': [{'id': c, 'nombre': COMPONENTES[c]} for c in v['componentes']]} for k, v in RUTAS.items()]
    return render(request, 'concurso/inicio.html', {
        'base': _base(request), 'rutas': rutas, 'progreso': limpiar(progreso.datos if progreso else {}),
        'hoy': datetime.date.today().isoformat(), 'es_admin': request.user.is_superuser,
    })


@login_required
def preguntas(request, ruta):
    if not puede_entrar(request.user) or ruta not in RUTAS:
        raise Http404
    qs = Pregunta.objects.filter(activa=True, rutas__contains=ruta, componente__in=RUTAS[ruta]['componentes'])
    return JsonResponse({'preguntas': [p.como_dict() for p in qs if ruta in p.lista_rutas()]})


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
    progreso.datos = limpiar(datos)
    progreso.save()
    return JsonResponse({'ok': True})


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
                                                                'opcion_c', 'opcion_d', 'explicacion')}
        comp, correcta = request.POST.get('componente'), request.POST.get('correcta')
        if not rutas or comp not in COMPONENTES or correcta not in ('A', 'B', 'C', 'D') or \
                not all(datos[k] for k in ('enunciado', 'opcion_a', 'opcion_b', 'opcion_c', 'opcion_d')):
            error = 'Revise: al menos una ruta, el componente, el enunciado, las cuatro opciones y la respuesta correcta.'
        for k, v in datos.items():
            setattr(p, k, v[:80] if k == 'tema' else v)
        p.rutas, p.componente, p.correcta = ' '.join(rutas), comp if comp in COMPONENTES else p.componente, correcta or p.correcta
        p.dificultad = _entero(request.POST.get('dificultad'), 1, 3)
        p.activa = request.POST.get('activa') == '1'
        if not error:
            p.save()
            messages.success(request, 'Pregunta guardada.')
            return redirect('concurso:nueva' if request.POST.get('accion') == 'otra' else 'concurso:banco')
    return render(request, 'concurso/editar.html', {
        'base': _base(request), 'p': p, 'rutas': RUTAS, 'componentes': COMPONENTES, 'error': error,
        'mis_rutas': p.lista_rutas(),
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
    n = banco_mod.cargar_base()
    messages.success(request, f'{n} pregunta(s) base agregadas.' if n else 'Ya estaban todas las preguntas base.')
    return redirect('concurso:banco')
