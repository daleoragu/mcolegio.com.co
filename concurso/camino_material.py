"""Mi camino al saber: material explicativo por habilidad.

- Presentación interactiva de cada habilidad (lección): qué evalúa, cómo reconocer la pregunta, paso a paso, ideas
  clave de cada temática, dos ejemplos resueltos del banco (con sus pistas) y las trampas frecuentes.
- Cuadernillo para imprimir de cada área: la lección de cada habilidad, un ejemplo resuelto, preguntas de práctica
  y, al final, la clave de respuestas con la explicación de cada una.
Las lecciones están en concurso/datos/camino_lecciones.py y las temáticas en concurso/datos/camino_tematicas.py.
"""
import hashlib
import json

from django.http import Http404
from django.shortcuts import render

from .camino import _base, _dato, con_acceso, filtro_zona, habilidades_de, zona_de
from .datos.camino_icfes import COMPETENCIAS
from .datos.camino_lecciones import leccion as texto_leccion
from .datos.camino_tematicas import ideas
from .models import AREAS_CAMINO, ETAPAS_CAMINO, PreguntaCamino

EJEMPLOS = 2          # ejemplos resueltos por habilidad en la presentación
POR_HABILIDAD = 6     # preguntas de práctica por habilidad en el cuadernillo (se puede pedir de 3 a 12)
POR_ETAPA = 4         # en el cuadernillo de toda la etapa (de 2 a 12)


def _orden(p, sal=''):
    """Orden estable y bien repartido (el mismo cuadernillo cada vez que se imprime)."""
    return hashlib.md5(f'{sal}{p.clave or p.pk}'.encode()).hexdigest()


def _con_grafica(d):
    """Para el cuadernillo: la gráfica va en un atributo (JSON) y la dibuja camino_grafica.js al abrir la página."""
    d['graf_json'] = json.dumps(d['graf'], ensure_ascii=False) if d.get('graf') else ''
    d['pistas_txt'] = [x for x in d.get('pistas', []) if not x.get('final')]
    d['letra'] = 'ABCD'[d['ok']] if 0 <= d['ok'] < 4 else ''
    return d


def _validar(etapa, area):
    if etapa not in ETAPAS_CAMINO or area not in ETAPAS_CAMINO[etapa]['areas']:
        raise Http404


def ejemplos_de(qs, n=EJEMPLOS):
    """n ejemplos resueltos de temáticas distintas: preguntas generales con explicación, mejor si tienen imagen o gráfica."""
    por_tema = {}
    for p in qs.filter(alcance='general').exclude(explicacion=''):
        por_tema.setdefault(p.tema or '', []).append(p)
    salida = []
    for tema in sorted(por_tema, key=lambda t: -len(por_tema[t])):
        lista = sorted(por_tema[tema], key=lambda p: (not (p.imagen or p.grafica), _orden(p, 'ej')))
        salida.append(lista[0])
        if len(salida) == n:
            break
    return salida


def material(request, etapa, area):
    """Las habilidades del área con su lección, temáticas y ejemplos (lo que comparten la presentación y el cuadernillo)."""
    dep, mun, _ = zona_de(request)
    q = filtro_zona(dep, mun)
    oficiales = {n: (pc, d) for n, pc, d in COMPETENCIAS.get(etapa, {}).get(area, [])}
    salida = []
    for i, h in enumerate(habilidades_de(etapa, area, q, {}), 1):
        base = PreguntaCamino.objects.filter(q, etapa=etapa, area=area, competencia=h['nombre'], activa=True)
        temas = [{'nombre': tm, 'n': k, 'ideas': ideas(area, tm, etapa)} for tm, k in h['temas']]
        salida.append({'i': i, 'nombre': h['nombre'], 'n': h['n'], 'peso': oficiales.get(h['nombre'], (None, ''))[0],
                       'desc': oficiales.get(h['nombre'], (None, ''))[1], 'leccion': texto_leccion(area, h['nombre']),
                       'temas': [t for t in temas if t['ideas']], 'qs': base})
    return salida


@con_acceso
def leccion(request, etapa, area, n):
    """La presentación interactiva de una habilidad: diapositivas que se recorren con flechas, toques o el teclado."""
    _validar(etapa, area)
    habs = material(request, etapa, area)
    if not 1 <= n <= len(habs):
        raise Http404
    h = habs[n - 1]
    lec = h['leccion'] or {}
    a, e = AREAS_CAMINO[area], ETAPAS_CAMINO[etapa]
    diapos = [{'t': 'portada', 'area': a['nombre'], 'hab': h['nombre'], 'etapa': e['meta'], 'idea': lec.get('idea', ''),
               'peso': h['peso'], 'n': h['n']}]
    if lec:
        diapos.append({'t': 'texto', 'tit': '¿Qué evalúa esta habilidad?', 'ic': 'fa-bullseye', 'p': lec['que'],
                       'extra': h['desc']})
        diapos.append({'t': 'lista', 'tit': '¿Cómo reconozco la pregunta?', 'ic': 'fa-magnifying-glass', 'lista': lec['senales']})
        diapos.append({'t': 'pasos', 'tit': 'Paso a paso', 'ic': 'fa-shoe-prints', 'lista': lec['pasos']})
    for t in h['temas']:
        diapos.append({'t': 'tema', 'tit': t['nombre'], 'ic': 'fa-book-open', 'lista': t['ideas'], 'n': t['n']})
    for k, p in enumerate(ejemplos_de(h['qs']), 1):
        diapos.append({'t': 'ejemplo', 'tit': f'Ejemplo resuelto {k}', 'p': _dato(p)})
    if lec:
        diapos.append({'t': 'lista', 'tit': 'Cuidado con estas trampas', 'ic': 'fa-triangle-exclamation', 'lista': lec['trampas'],
                       'clase': 'trampas'})
    diapos.append({'t': 'cierre', 'consejo': lec.get('consejo', ''), 'hab': h['nombre'],
                   'sig': habs[n]['nombre'] if n < len(habs) else ''})
    return render(request, 'concurso/camino_leccion.html', {
        'base': _base(request), 'etapa': etapa, 'e': e, 'area': area, 'a': a, 'h': h, 'n': n, 'total': len(habs),
        'diapos': diapos, 'siguiente': n + 1 if n < len(habs) else None,
    })


def _area_cuadernillo(request, etapa, area, por, clave):
    """Un área del cuadernillo: lección, ejemplo y práctica por habilidad; agrega sus preguntas a la clave."""
    habs = material(request, etapa, area)
    for h in habs:
        ej = ejemplos_de(h['qs'], 1)
        h['ejemplo'] = _con_grafica(_dato(ej[0])) if ej else None
        usados = {p.pk for p in ej}
        # Práctica repartida entre las temáticas: se van tomando por turnos, en un orden estable.
        grupos = {}
        for p in sorted((p for p in h['qs'] if p.pk not in usados), key=lambda p: _orden(p, 'pr')):
            grupos.setdefault(p.tema or '', []).append(p)
        elegidas = []
        while len(elegidas) < por and any(grupos.values()):
            for tm in sorted(grupos):
                if grupos[tm] and len(elegidas) < por:
                    elegidas.append(grupos[tm].pop(0))
        h['practica'] = []
        for p in elegidas:
            d = _con_grafica(_dato(p, con_pistas=False))
            d['num'] = len(clave) + 1
            h['practica'].append(d)
            clave.append({'num': d['num'], 'letra': 'ABCD'[p.correcta], 'expl': p.explicacion, 'hab': h['nombre'],
                          'area': AREAS_CAMINO[area]['nombre']})
        del h['qs']
    # Las temáticas se repiten entre habilidades: en el cuadernillo van una sola vez, antes de las lecciones.
    temas, vistos = [], set()
    for h in habs:
        for t in h['temas']:
            if t['nombre'] not in vistos:
                vistos.add(t['nombre'])
                temas.append(t)
    return {'id': area, 'a': AREAS_CAMINO[area], 'habs': habs, 'temas': temas}


def _por(request, defecto, minimo):
    try:
        return max(minimo, min(12, int(request.GET.get('n', defecto))))
    except ValueError:
        return defecto


@con_acceso
def cuadernillo(request, etapa, area):
    """El cuadernillo para imprimir del área: lección, ejemplo resuelto y práctica por habilidad, y la clave al final."""
    _validar(etapa, area)
    por, clave = _por(request, POR_HABILIDAD, 3), []
    areas = [_area_cuadernillo(request, etapa, area, por, clave)]
    return render(request, 'concurso/camino_cuadernillo.html', {
        'etapa': etapa, 'e': ETAPAS_CAMINO[etapa], 'area': area, 'a': AREAS_CAMINO[area], 'areas': areas,
        'habs': areas[0]['habs'], 'temas': areas[0]['temas'], 'clave': clave, 'por': por, 'colegio': getattr(request, 'colegio', None),
    })


@con_acceso
def cuadernillo_etapa(request, etapa):
    """El cuadernillo de toda la etapa: todas las áreas seguidas, con una sola clave al final."""
    if etapa not in ETAPAS_CAMINO:
        raise Http404
    por, clave = _por(request, POR_ETAPA, 2), []
    areas = [x for x in (_area_cuadernillo(request, etapa, a, por, clave) for a in ETAPAS_CAMINO[etapa]['areas']) if x['habs']]
    return render(request, 'concurso/camino_cuadernillo.html', {
        'etapa': etapa, 'e': ETAPAS_CAMINO[etapa], 'areas': areas, 'clave': clave, 'por': por, 'toda': True,
        'colegio': getattr(request, 'colegio', None),
    })
