"""Concurso docente: cuadernillo para imprimir de una unidad.

Portada, índice, las normas de la unidad, y por cada tema: sus guías de estudio (con la práctica de la guía y su
respuesta) y preguntas del banco para practicar. Al final, la clave con la explicación de cada respuesta.
"""
import hashlib
import re

from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render

from .models import COMPONENTES, RUTAS, Guia, Pregunta, fuentes
from .texto import a_html

POR_TEMA = 4   # preguntas de práctica por tema (se puede pedir de 2 a 10)

_PRACTICA = re.compile(r'<details class="cd-practica"><summary>(.*?)</summary><div>(.*?)</div></details>', re.S)


def _impresa(html):
    """En papel no hay desplegables: la práctica de la guía queda con su respuesta debajo, en letra pequeña."""
    return _PRACTICA.sub(r'<div class="cq-pr"><p class="cq-pr-q">\1</p><p class="cq-pr-r"><b>Respuesta:</b> \2</p></div>', str(html))


def _orden(p):
    return hashlib.md5(f'cq{p.clave or p.pk}'.encode()).hexdigest()


@login_required
def cuadernillo(request, ruta, comp):
    from .lecciones import ordenar_temas
    from .views import _sirve, puede_entrar
    if not puede_entrar(request.user) or ruta not in RUTAS or comp not in RUTAS[ruta]['componentes']:
        raise Http404
    try:
        por = max(2, min(10, int(request.GET.get('n', POR_TEMA))))
    except ValueError:
        por = POR_TEMA
    fu = set(fuentes(ruta, comp))
    preguntas = [p for p in Pregunta.objects.filter(componente=comp, activa=True) if set(p.lista_rutas()) & fu]
    guias = [g for g in Guia.objects.filter(activa=True, seccion=comp).order_by('orden', 'pk') if _sirve(g, ruta, comp)]
    temas = ordenar_temas(comp, {p.tema for p in preguntas if p.tema} | {g.tema for g in guias if g.tema})
    bloques, clave, num = [], [], 0
    sin_tema = [g for g in guias if not g.tema or g.tema not in temas]
    if sin_tema:
        bloques.append({'tema': 'Para empezar', 'guias': [{'g': g, 'html': _impresa(a_html(g.contenido))} for g in sin_tema],
                        'practica': []})
    for t in temas:
        gs = [g for g in guias if g.tema == t]
        lista = sorted((p for p in preguntas if p.tema == t), key=_orden)[:por]
        practica = []
        for p in lista:
            num += 1
            practica.append({'num': num, 'p': p, 'ops': [p.opcion_a, p.opcion_b, p.opcion_c, p.opcion_d]})
            pq = p.lista_por_que()
            k = 'ABCD'.index(p.correcta)
            clave.append({'num': num, 'letra': p.correcta, 'tema': t,
                          'expl': p.explicacion or (pq[k] if pq else '')})
        if gs or practica:
            bloques.append({'tema': t, 'guias': [{'g': g, 'html': _impresa(a_html(g.contenido))} for g in gs],
                            'practica': practica})
    from . import normas as N
    normas = [{'t': N.NORMAS[sl][0], 'n': N.NORMAS[sl][1]} for sl in N.por_componente().get(comp, [])]
    r = RUTAS[ruta]
    return render(request, 'concurso/cuadernillo.html', {
        'ruta': ruta, 'r': r, 'comp': comp, 'nombre': COMPONENTES[comp], 'i': r['componentes'].index(comp) + 1,
        'bloques': bloques, 'clave': clave, 'normas': normas, 'por': por, 'colegio': getattr(request, 'colegio', None),
        'n_guias': len(guias),
    })
