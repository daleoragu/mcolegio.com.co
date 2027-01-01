"""Concurso docente · Mi avance: estadísticas, qué estudiar, en qué falla y evolución en los simulacros.

Sale del progreso que ya guarda cada docente (ProgresoConcurso): por pregunta, cuántas veces la respondió y cuántas
acertó; los simulacros; y el tiempo de estudio por día.
"""
import datetime

from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render

from .camino import puntos_linea
from .models import COMPONENTES, DIBUJOS_UNIDAD, RUTAS, Pregunta, ProgresoConcurso, fuentes


def _preguntas_de(ruta):
    salida = []
    for p in Pregunta.objects.filter(activa=True).only('id', 'rutas', 'componente', 'tema', 'enunciado'):
        if set(p.lista_rutas()) & set(fuentes(ruta, p.componente)) and p.componente in RUTAS[ruta]['componentes']:
            salida.append(p)
    return salida


def _fecha(texto):
    try:
        return datetime.date.fromisoformat(texto)
    except (TypeError, ValueError):
        return None


def _racha(dias):
    d = datetime.date.today()
    if d.isoformat() not in dias:
        d -= datetime.timedelta(days=1)
    n = 0
    while d.isoformat() in dias:
        n += 1
        d -= datetime.timedelta(days=1)
    return n


def analisis(datos, ruta):
    p = datos.get('p') or {}
    qs = _preguntas_de(ruta)
    por_comp, por_tema = {}, {}
    vistas = intentos = aciertos = 0
    falladas = []
    temas_banco = {}
    for q in qs:
        temas_banco.setdefault((q.componente, q.tema or 'General'), 0)
        temas_banco[(q.componente, q.tema or 'General')] += 1
        s = p.get(str(q.id))
        if not s or not s.get('i'):
            continue
        i, a = int(s.get('i') or 0), int(s.get('a') or 0)
        vistas += 1
        intentos += i
        aciertos += a
        for d, k in ((por_comp, q.componente), (por_tema, (q.componente, q.tema or 'General'))):
            x = d.setdefault(k, [0, 0, 0])
            x[0] += a
            x[1] += i
            x[2] += 1
        if a < i and int(s.get('c') or 0) < 2:
            falladas.append({'q': q, 'fallos': i - a, 'comp': COMPONENTES.get(q.componente, '')})
    pct = lambda a, i: round(100 * a / i) if i else None  # noqa: E731
    total_comp = {}
    for q in qs:
        total_comp[q.componente] = total_comp.get(q.componente, 0) + 1
    comps = []
    for c in RUTAS[ruta]['componentes']:
        if not total_comp.get(c):
            continue
        a, i, n = por_comp.get(c, [0, 0, 0])
        comps.append({'id': c, 'nombre': COMPONENTES[c], 'pct': pct(a, i), 'vistas': n, 'banco': total_comp[c],
                      'cobertura': round(100 * n / total_comp[c]), 'dibujo': DIBUJOS_UNIDAD.get(c, 'len-libro')})
    temas = [{'comp': COMPONENTES.get(c, ''), 'tema': t, 'pct': pct(a, i), 'n': i}
             for (c, t), (a, i, _) in por_tema.items()]
    estudiar = sorted([x for x in temas if x['n'] >= 2 and x['pct'] < 70], key=lambda x: x['pct'])[:6]
    sin_empezar = [{'comp': COMPONENTES.get(c, ''), 'tema': t} for (c, t) in temas_banco if (c, t) not in por_tema][:6]
    fuertes = sorted([x for x in temas if x['n'] >= 3 and x['pct'] >= 80], key=lambda x: -x['pct'])[:6]
    sims = [s for s in (datos.get('sim') or []) if s.get('r') == ruta and s.get('n')]
    seg = datos.get('seg') or {}
    dias = {f for f, v in seg.items() if v} | {f for f, v in (datos.get('dias') or {}).items() if v}
    falladas.sort(key=lambda x: -x['fallos'])
    return {
        'vistas': vistas, 'banco': len(qs), 'intentos': intentos, 'pct': pct(aciertos, intentos),
        'minutos': round(sum(seg.values()) / 60), 'dias': len(dias), 'racha': _racha(dias), 'n_sim': len(sims),
        'comps': comps, 'estudiar': estudiar, 'sin_empezar': sin_empezar, 'fuertes': fuertes,
        'falladas': falladas[:8], 'n_falladas': len(falladas),
        'evolucion': puntos_linea([round(100 * s['a'] / s['n']) for s in sims[-12:]]),
        'evolucion_tabla': [{'fecha': _fecha(s.get('f')), 'pct': round(100 * s['a'] / s['n']), 'a': s['a'], 'n': s['n']}
                            for s in sims[-12:]][::-1],
    }


@login_required
def avance(request):
    from .views import _base, _ruta_pedida, puede_entrar
    if not puede_entrar(request.user):
        raise Http404
    ruta = _ruta_pedida(request)
    prog = ProgresoConcurso.objects.filter(usuario=request.user).first()
    datos = (prog.datos if prog else None) or {}
    return render(request, 'concurso/avance.html', {
        'base': _base(request), 'ruta': ruta, 'ruta_nombre': RUTAS[ruta]['nombre'], 'x': analisis(datos, ruta),
        'rutas': sorted(((k, v['nombre']) for k, v in RUTAS.items()), key=lambda r: r[1]), 'pestana': 'avance',
        'es_admin': request.user.is_superuser,
    })
