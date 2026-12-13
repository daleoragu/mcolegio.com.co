"""Entrenador de ajedrez: aperturas, defensas, principios y ejercicios. Para docentes y estudiantes."""
import datetime
import json
import re

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from .models import ProgresoAjedrez

_ID = re.compile(r'^[a-z0-9_]{1,40}$')
_SAN = re.compile(r'^[a-hKQRBNO1-8x=+#O-]{2,10}$')
_FEN = re.compile(r'^[pnbrqkPNBRQK1-8/]{15,90} [wb] (-|[KQkq]{1,4}) (-|[a-h][36]) \d{1,3} \d{1,4}$')
MAX_CAJA = 5
MAX_PROPIOS = 300


def _texto(v, n):
    return ' '.join(str(v or '').replace('<', '').replace('>', '').split())[:n]


def _propio(v):
    """Una partida, ejercicio o posición que subió la persona (se revisa con chess.js en el navegador; aquí solo la forma)."""
    if not isinstance(v, dict) or not _ID.match(str(v.get('id') or '')):
        return None
    tipo = v.get('tipo') if v.get('tipo') in ('partida', 'ejercicio', 'posicion') else None
    fen = str(v.get('fen') or '').strip()
    if tipo is None or (fen and not _FEN.match(fen)):
        return None
    jugadas = []
    for j in (v.get('jugadas') or [])[:400]:
        if isinstance(j, (list, tuple)) and j and _SAN.match(str(j[0])):
            jugadas.append([str(j[0]), _texto(j[1] if len(j) > 1 else '', 300)])
    sol = [str(s) for s in (v.get('sol') or [])[:20] if _SAN.match(str(s))]
    if tipo == 'partida' and not jugadas or tipo == 'ejercicio' and not (fen and sol) or tipo == 'posicion' and not fen:
        return None
    return {'id': v['id'], 'tipo': tipo, 'titulo': _texto(v.get('titulo'), 80) or 'Sin título', 'fen': fen,
            'lado': 'b' if v.get('lado') == 'b' else 'w', 'jugadas': jugadas, 'sol': sol, 'mate': bool(v.get('mate')),
            'nota': _texto(v.get('nota'), 300)}


def _fecha(v):
    try:
        return datetime.date.fromisoformat(str(v)[:10]).isoformat()
    except ValueError:
        return None


def _entero(v, minimo, maximo):
    try:
        return max(minimo, min(maximo, int(v)))
    except (TypeError, ValueError):
        return minimo


def limpiar(datos):
    """Solo lo que el entrenador guarda: {lineas: {id: {caja, proxima, aciertos, intentos}}, ejercicios: {id: {...}}, plan: {sesión: fecha}}."""
    datos = datos if isinstance(datos, dict) else {}
    lineas, ejercicios = {}, {}
    for clave, v in list((datos.get('lineas') or {}).items())[:400]:
        if _ID.match(str(clave)) and isinstance(v, dict):
            lineas[clave] = {'caja': _entero(v.get('caja'), 0, MAX_CAJA), 'proxima': _fecha(v.get('proxima')),
                             'aciertos': _entero(v.get('aciertos'), 0, 100000), 'intentos': _entero(v.get('intentos'), 0, 100000)}
    for clave, v in list((datos.get('ejercicios') or {}).items())[:600]:
        if _ID.match(str(clave)) and isinstance(v, dict):
            ejercicios[clave] = {'resuelto': bool(v.get('resuelto')), 'intentos': _entero(v.get('intentos'), 0, 100000),
                                 'fecha': _fecha(v.get('fecha'))}
    plan = {}
    for clave, v in list((datos.get('plan') or {}).items())[:100]:
        if _ID.match(str(clave)) and _fecha(v):
            plan[clave] = _fecha(v)
    propios, vistos = [], set()
    for v in (datos.get('propios') or [])[:MAX_PROPIOS]:
        p = _propio(v)
        if p and p['id'] not in vistos:
            vistos.add(p['id'])
            propios.append(p)
    return {'lineas': lineas, 'ejercicios': ejercicios, 'plan': plan, 'propios': propios}


def _base(request):
    return 'notas/base.html' if getattr(request, 'colegio', None) is not None else 'aula/base_salon.html'


@login_required
def inicio(request):
    progreso = ProgresoAjedrez.objects.filter(usuario=request.user).first()
    return render(request, 'ajedrez/inicio.html', {
        'base': _base(request),
        'progreso': limpiar(progreso.datos if progreso else {}),
        'hoy': datetime.date.today().isoformat(),
        'url_ia': _url_ia(),
    })


def _url_ia():
    """Leer diagramas desde una imagen usa la IA de Mis materiales (si esa parte está instalada)."""
    from django.urls import NoReverseMatch, reverse
    try:
        return reverse('materiales:ia', args=['ajedrez'])
    except NoReverseMatch:
        return ''


@require_POST
@login_required
def guardar(request):
    if len(request.body or b'') > 1_500_000:
        return JsonResponse({'ok': False, 'error': 'Demasiados datos.'}, status=400)
    try:
        datos = json.loads(request.body or b'{}')
    except ValueError:
        return JsonResponse({'ok': False, 'error': 'Los datos no llegaron bien.'}, status=400)
    progreso, _ = ProgresoAjedrez.objects.get_or_create(usuario=request.user)
    progreso.datos = limpiar(datos)
    progreso.save()
    return JsonResponse({'ok': True})
