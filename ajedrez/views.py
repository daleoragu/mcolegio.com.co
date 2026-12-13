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
MAX_CAJA = 5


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
    for clave, v in list((datos.get('lineas') or {}).items())[:100]:
        if _ID.match(str(clave)) and isinstance(v, dict):
            lineas[clave] = {'caja': _entero(v.get('caja'), 0, MAX_CAJA), 'proxima': _fecha(v.get('proxima')),
                             'aciertos': _entero(v.get('aciertos'), 0, 100000), 'intentos': _entero(v.get('intentos'), 0, 100000)}
    for clave, v in list((datos.get('ejercicios') or {}).items())[:300]:
        if _ID.match(str(clave)) and isinstance(v, dict):
            ejercicios[clave] = {'resuelto': bool(v.get('resuelto')), 'intentos': _entero(v.get('intentos'), 0, 100000),
                                 'fecha': _fecha(v.get('fecha'))}
    plan = {}
    for clave, v in list((datos.get('plan') or {}).items())[:100]:
        if _ID.match(str(clave)) and _fecha(v):
            plan[clave] = _fecha(v)
    return {'lineas': lineas, 'ejercicios': ejercicios, 'plan': plan}


def _base(request):
    return 'notas/base.html' if getattr(request, 'colegio', None) is not None else 'aula/base_salon.html'


@login_required
def inicio(request):
    progreso = ProgresoAjedrez.objects.filter(usuario=request.user).first()
    return render(request, 'ajedrez/inicio.html', {
        'base': _base(request),
        'progreso': limpiar(progreso.datos if progreso else {}),
        'hoy': datetime.date.today().isoformat(),
    })


@require_POST
@login_required
def guardar(request):
    if len(request.body or b'') > 200_000:
        return JsonResponse({'ok': False, 'error': 'Demasiados datos.'}, status=400)
    try:
        datos = json.loads(request.body or b'{}')
    except ValueError:
        return JsonResponse({'ok': False, 'error': 'Los datos no llegaron bien.'}, status=400)
    progreso, _ = ProgresoAjedrez.objects.get_or_create(usuario=request.user)
    progreso.datos = limpiar(datos)
    progreso.save()
    return JsonResponse({'ok': True})
