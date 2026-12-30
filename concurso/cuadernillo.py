"""Concurso docente: cuadernillo para imprimir de una unidad o del curso completo (todas sus unidades).

Portada, índice y, por cada unidad: sus normas y, por cada tema, las guías de estudio (con la práctica de la guía y su
respuesta) y preguntas del banco para practicar. Al final, la clave con la explicación de cada respuesta.
"""
import hashlib
import re

from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render

from .models import COMPONENTES, RUTAS, Guia, Pregunta, fuentes
from .texto import a_html

POR_TEMA = 4        # preguntas de práctica por tema en el cuadernillo de una unidad (de 2 a 10)
POR_TEMA_CURSO = 2  # en el del curso completo, para que no sea tan largo (de 1 a 10)

_PRACTICA = re.compile(r'<details class="cd-practica"><summary>(.*?)</summary><div>(.*?)</div></details>', re.S)


def _impresa(html):
    """En papel no hay desplegables: la práctica de la guía queda con su respuesta debajo, en letra pequeña."""
    return _PRACTICA.sub(r'<div class="cq-pr"><p class="cq-pr-q">\1</p><p class="cq-pr-r"><b>Respuesta:</b> \2</p></div>', str(html))


def _orden(p):
    return hashlib.md5(f'cq{p.clave or p.pk}'.encode()).hexdigest()


def _por(request, defecto, minimo):
    try:
        return max(minimo, min(10, int(request.GET.get('n', defecto))))
    except ValueError:
        return defecto


def unidad(ruta, comp, por, clave, guias_ok=True):
    """Una unidad del cuadernillo; agrega sus preguntas a la clave (la numeración sigue la de la clave)."""
    from . import normas as N
    from .lecciones import ordenar_temas
    from .views import _sirve
    fu = set(fuentes(ruta, comp))
    preguntas = [p for p in Pregunta.objects.filter(componente=comp, activa=True) if set(p.lista_rutas()) & fu]
    guias = [g for g in Guia.objects.filter(activa=True, seccion=comp).order_by('orden', 'pk') if _sirve(g, ruta, comp)] if guias_ok else []
    temas = ordenar_temas(comp, {p.tema for p in preguntas if p.tema} | {g.tema for g in guias if g.tema})
    bloques = []
    sin_tema = [g for g in guias if not g.tema or g.tema not in temas]
    if sin_tema:
        bloques.append({'tema': 'Para empezar', 'guias': [{'g': g, 'html': _impresa(a_html(g.contenido))} for g in sin_tema],
                        'practica': []})
    for t in temas:
        gs = [g for g in guias if g.tema == t]
        practica = []
        for p in sorted((p for p in preguntas if p.tema == t), key=_orden)[:por]:
            num = len(clave) + 1
            practica.append({'num': num, 'p': p, 'ops': [p.opcion_a, p.opcion_b, p.opcion_c, p.opcion_d],
                             'ctx': a_html(p.contexto) if '|---' in p.contexto else ''})
            pq = p.lista_por_que()
            clave.append({'num': num, 'letra': p.correcta, 'tema': t,
                          'expl': p.explicacion or (pq['ABCD'.index(p.correcta)] if pq else '')})
        if gs or practica:
            bloques.append({'tema': t, 'guias': [{'g': g, 'html': _impresa(a_html(g.contenido))} for g in gs],
                            'practica': practica})
    normas = [{'t': N.NORMAS[sl][0], 'n': N.NORMAS[sl][1]} for sl in N.por_componente().get(comp, [])]
    return {'id': comp, 'i': RUTAS[ruta]['componentes'].index(comp) + 1, 'nombre': COMPONENTES[comp], 'bloques': bloques,
            'normas': normas, 'n_guias': len(guias)}


def _pintar(request, ruta, unidades, clave, por, comp=None):
    return render(request, 'concurso/cuadernillo.html', {
        'ruta': ruta, 'r': RUTAS[ruta], 'comp': comp, 'unidades': unidades, 'clave': clave, 'por': por,
        'curso': comp is None, 'colegio': getattr(request, 'colegio', None),
    })


@login_required
def cuadernillo(request, ruta, comp):
    from .views import puede_entrar
    if not puede_entrar(request.user) or ruta not in RUTAS or comp not in RUTAS[ruta]['componentes']:
        raise Http404
    por, clave = _por(request, POR_TEMA, 2), []
    return _pintar(request, ruta, [unidad(ruta, comp, por, clave)], clave, por, comp)


@login_required
def cuadernillo_curso(request, ruta):
    """El curso completo: todas las unidades seguidas, con una sola clave al final."""
    from .views import puede_entrar
    if not puede_entrar(request.user) or ruta not in RUTAS:
        raise Http404
    por, clave = _por(request, POR_TEMA_CURSO, 1), []
    unidades = [u for u in (unidad(ruta, c, por, clave) for c in RUTAS[ruta]['componentes']) if u['bloques'] or u['normas']]
    return _pintar(request, ruta, unidades, clave, por)
