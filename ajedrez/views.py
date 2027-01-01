"""Entrenador de ajedrez: aperturas, defensas, principios y ejercicios. Para docentes y estudiantes."""
import datetime
import json
import os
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
MAX_PROPIOS = 1500
MAX_CUERPO = 6_000_000
_CLASES = re.compile(r'^[mueboig.-]{0,400}$')
_MOTIVOS = re.compile(r'^[tmcsdreax]{0,400}$')
ORIGENES = ('', 'archivo', 'mcolegio', 'chesscom', 'lichess', 'imagen')
_URL_PARTIDA = re.compile(r'^https://(www\.chess\.com|lichess\.org)/[A-Za-z0-9/_\-?=.#]{1,120}$')
_USUARIO = re.compile(r'^[A-Za-z0-9_\-]{2,30}$')
_PUZ = re.compile(r'^[A-Za-z0-9]{3,8}$')
_TEMA = re.compile(r'^[A-Za-z0-9]{2,30}$')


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
    p = {'id': v['id'], 'tipo': tipo, 'titulo': _texto(v.get('titulo'), 80) or 'Sin título', 'fen': fen,
         'lado': 'b' if v.get('lado') == 'b' else 'w', 'jugadas': jugadas, 'sol': sol, 'mate': bool(v.get('mate')),
         'nota': _texto(v.get('nota'), 300)}
    # Datos de las partidas jugadas (en mcolegio o traídas de Chess.com / Lichess) y de los errores para repasar
    if v.get('origen') in ORIGENES and v.get('origen'):
        p['origen'] = v['origen']
    if _fecha(v.get('fecha')):
        p['fecha'] = _fecha(v.get('fecha'))
    if v.get('rival'):
        p['rival'] = _texto(v.get('rival'), 40)
    for k in ('elo_rival', 'mi_elo', 'nivel'):
        if v.get(k) not in (None, ''):
            p[k] = _entero(v.get(k), 0, 4000)
    if v.get('resultado') in ('gane', 'perdi', 'tablas'):
        p['resultado'] = v['resultado']
    if v.get('ritmo'):
        p['ritmo'] = _texto(v.get('ritmo'), 20)
    if isinstance(v.get('url'), str) and _URL_PARTIDA.match(v['url']):
        p['url'] = v['url']
    if isinstance(v.get('precision'), (int, float)):
        p['precision'] = max(0, min(100, round(float(v['precision']), 1)))
    if isinstance(v.get('errores'), list) and len(v['errores']) == 3:
        p['errores'] = [_entero(x, 0, 500) for x in v['errores']]
    if tipo == 'partida' and isinstance(v.get('relojes'), list):    # segundos que quedaban en el reloj después de cada jugada (-1: no se sabe)
        rel = [_entero(x, -1, 36000) if isinstance(x, (int, float)) else -1 for x in v['relojes'][:len(jugadas)]]
        if any(x >= 0 for x in rel):
            p['relojes'] = rel
            p['inc'] = _entero(v.get('inc'), 0, 600)
    if tipo == 'partida' and isinstance(v.get('clases'), str) and _CLASES.match(v['clases']):
        p['clases'] = v['clases'][:len(jugadas)]      # una letra por jugada: cómo la calificó la computadora
    if tipo == 'partida' and isinstance(v.get('motivos'), str) and _MOTIVOS.match(v['motivos']):
        p['motivos'] = v['motivos']                  # de dónde vino cada error: táctica, centro, movilidad, rey…
    if tipo == 'partida' and isinstance(v.get('brillantes'), int) and not isinstance(v.get('brillantes'), bool):
        p['brillantes'] = _entero(v['brillantes'], 0, 500)
    if tipo == 'partida' and v.get('grupo'):          # rama de un repertorio con variantes
        p['grupo'] = _texto(v.get('grupo'), 60)
        p['rama'] = _texto(v.get('rama'), 80)
    if v.get('tema') == 'errores' and tipo == 'ejercicio':
        p['tema'] = 'errores'
        if _ID.match(str(v.get('de') or '')):
            p['de'] = v['de']                         # la partida de donde salió el error
        if isinstance(v.get('motivo'), str) and len(v['motivo']) == 1 and v['motivo'] in 'tmcsdreax':
            p['motivo'] = v['motivo']                 # qué empeoró: táctica, centro, rey…
    return p


def _tactica(v):
    """Puntaje de táctica (como en las páginas de ajedrez), racha, historia y temas."""
    v = v if isinstance(v, dict) else {}
    historia = []
    for x in (v.get('historia') or [])[-400:]:
        if isinstance(x, (list, tuple)) and len(x) == 2 and _fecha(x[0]):
            historia.append([_fecha(x[0]), _entero(x[1], 100, 3500)])
    temas = {}
    for k, x in list((v.get('temas') or {}).items())[:120]:
        if _TEMA.match(str(k)) and isinstance(x, (list, tuple)) and len(x) == 2:
            temas[k] = [_entero(x[0], 0, 100000), _entero(x[1], 0, 100000)]
    ids = lambda lista, n: [str(i) for i in (lista or [])[-n:] if _PUZ.match(str(i))]
    return {'rating': _entero(v.get('rating') or 1200, 100, 3500), 'rd': _entero(v.get('rd') or 300, 40, 350),
            'hechos': _entero(v.get('hechos'), 0, 10 ** 7), 'aciertos': _entero(v.get('aciertos'), 0, 10 ** 7),
            'racha': _entero(v.get('racha'), 0, 100000), 'mejor_racha': _entero(v.get('mejor_racha'), 0, 100000),
            'dias': _entero(v.get('dias'), 0, 100000), 'ultima': _fecha(v.get('ultima')),
            'rush': _entero(v.get('rush'), 0, 1000), 'dia': _fecha(v.get('dia')), 'historia': historia, 'temas': temas,
            'recientes': ids(v.get('recientes'), 400), 'fallados': ids(v.get('fallados'), 200)}


def _juego(v):
    """Preferencias para jugar contra la computadora, la cuenta en línea y el historial de partidas."""
    v = v if isinstance(v, dict) else {}
    cuenta = v.get('cuenta') if isinstance(v.get('cuenta'), dict) else {}
    salida = {'nivel': _entero(v.get('nivel') or 1200, 400, 3200), 'color': v.get('color') if v.get('color') in ('w', 'b', 'azar') else 'azar',
              'reloj': _texto(v.get('reloj'), 10), 'cuenta': {}, 'historial': [], 'estilo': _estilo(v.get('estilo')),
              'adaptar': v.get('adaptar') is True}
    if v.get('elo') not in (None, ''):             # ELO aproximado del estudiante contra la computadora
        salida['elo'] = _entero(v.get('elo'), 100, 3200)
        salida['partidas_elo'] = _entero(v.get('partidas_elo'), 0, 100000)
    if cuenta.get('sitio') in ('chesscom', 'lichess') and _USUARIO.match(str(cuenta.get('usuario') or '')):
        salida['cuenta'] = {'sitio': cuenta['sitio'], 'usuario': cuenta['usuario']}
    for k in ('ayuda_avisos', 'ayuda_libro', 'ayuda_chances', 'ayuda_eval'):   # el entrenador al lado mientras juega
        if isinstance(v.get(k), bool):
            salida[k] = v[k]
    finales = {}
    for k, x in list((v.get('finales') or {}).items())[:40]:
        if _ID.match(str(k)) and isinstance(x, (list, tuple)) and len(x) == 3:
            finales[k] = [_entero(x[0], 0, 100000), _entero(x[1], 0, 100000), _entero(x[2], 0, 1000)]
    salida['finales'] = finales
    for k in ('ventaja', 'adivina'):            # [intentos, logrados, mejor]
        x = v.get(k)
        if isinstance(x, (list, tuple)) and len(x) == 3:
            salida[k] = [_entero(x[0], 0, 100000), _entero(x[1], 0, 1000000), _entero(x[2], 0, 100000)]
    salida['logros'] = [x for x in (v.get('logros') or [])[:80] if isinstance(x, str) and _ID.match(x)]
    for x in (v.get('historial') or [])[-300:]:
        if isinstance(x, (list, tuple)) and len(x) == 3 and _fecha(x[0]) and x[2] in ('gane', 'perdi', 'tablas'):
            salida['historial'].append([_fecha(x[0]), _entero(x[1], 400, 3200), x[2]])
    return salida


ACTIVIDADES = ('t', 'l', 'a', 'e', 'j')       # táctica, líneas de repertorio, análisis, ejercicios, partidas contra la computadora


def _actividad(v):
    """Lo que hizo cada día (para el plan semanal) y sus metas por semana."""
    v = v if isinstance(v, dict) else {}
    dias = {}
    for k, x in sorted(((k, x) for k, x in (v.get('dias') or {}).items() if _fecha(k) and isinstance(x, dict)), reverse=True)[:120]:
        dias[_fecha(k)] = {a: n for a in ACTIVIDADES if (n := _entero(x.get(a), 0, 10000))}
    metas_in = v.get('metas') if isinstance(v.get('metas'), dict) else {}
    metas = {a: _entero(metas_in.get(a), 0, 2000) for a in ACTIVIDADES if metas_in.get(a) not in (None, '')}
    return {'dias': dias, 'metas': metas}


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


def _reto(v):
    """Reto de 30 días: modo del plan, cuándo empezó, qué hizo cada día, la autoevaluación de cada semana y las tres aperturas."""
    v = v if isinstance(v, dict) else {}
    dic = lambda k: v.get(k) if isinstance(v.get(k), dict) else {}
    dias = {}
    for k, x in list(dic('dias').items())[:60]:
        n = _entero(k, 0, 99)
        if not 1 <= n <= 30 or not isinstance(x, dict):
            continue
        lista = lambda c: x.get(c) if isinstance(x.get(c), list) else []
        dias[str(n)] = {'h': sorted({_entero(i, 0, 19) for i in lista('h')[:20]}), 'b': [_entero(i, 0, 1000000) for i in lista('b')[:20]],
                        'r': None if x.get('r') is None else _entero(x.get('r'), 0, 99), 'ok': x.get('ok') is True}
        if _fecha(x.get('f')):
            dias[str(n)]['f'] = _fecha(x.get('f'))
    auto = {str(s): [_entero(i, 0, 3) for i in notas[:10]] for s in range(1, 5) if isinstance(notas := dic('auto').get(str(s)), list)}
    rep = {k: str(a) for k in ('b', 'e4', 'd4') if (a := dic('rep').get(k)) and _ID.match(str(a))}
    return {'modo': v.get('modo') if v.get('modo') in ('reto', 'etapas') else '', 'ini': _fecha(v.get('ini')), 'dias': dias, 'auto': auto, 'rep': rep}


def limpiar(datos):
    """Solo lo que el entrenador guarda: {lineas: {id: {caja, proxima, aciertos, intentos}}, ejercicios: {id: {...}}, plan: {sesión: fecha},
    respuestas: {tarea: {texto, fecha}}}."""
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
            if v.get('caja') is not None:             # repaso espaciado (mates que se escaparon)
                ejercicios[clave]['caja'] = _entero(v.get('caja'), 0, MAX_CAJA)
                ejercicios[clave]['proxima'] = _fecha(v.get('proxima'))
    plan = {}
    for clave, v in list((datos.get('plan') or {}).items())[:100]:
        if _ID.match(str(clave)) and _fecha(v):
            plan[clave] = _fecha(v)
    respuestas = {}
    for clave, v in list((datos.get('respuestas') or {}).items())[:300]:
        if _ID.match(str(clave)) and isinstance(v, dict) and str(v.get('texto') or '').strip():
            respuestas[clave] = {'texto': str(v.get('texto')).strip()[:2000], 'fecha': _fecha(v.get('fecha'))}
    propios, vistos = [], set()
    for v in (datos.get('propios') or [])[:MAX_PROPIOS]:
        p = _propio(v)
        if p and p['id'] not in vistos:
            vistos.add(p['id'])
            propios.append(p)
    return {'lineas': lineas, 'ejercicios': ejercicios, 'plan': plan, 'respuestas': respuestas, 'propios': propios,
            'tactica': _tactica(datos.get('tactica')), 'juego': _juego(datos.get('juego')),
            'actividad': _actividad(datos.get('actividad')), 'reto': _reto(datos.get('reto'))}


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
        'tactica_urls': _tactica_urls(),
        'piezas_urls': _piezas_urls(),
        'maestros_urls': _maestros_urls(),
    })


def _tactica_urls():
    """Un archivo de problemas por cada franja de 100 puntos (se cargan solo cuando hacen falta)."""
    from django.templatetags.static import static
    return {str(b): static(f'ajedrez/tactica/r{b:02d}.json') for b in range(4, 28)}


def _maestros_urls():
    """Base de partidas de maestros (static/ajedrez/maestros): árbol de aperturas, nombres, posiciones y lotes de partidas."""
    from django.templatetags.static import static
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'ajedrez', 'maestros')
    try:
        archivos = sorted(os.listdir(carpeta))
    except OSError:
        return None
    urls = {}
    for f in archivos:
        nombre, ext = os.path.splitext(f)
        if ext in ('.json', '.bin'):
            urls[nombre] = static(f'ajedrez/maestros/{f}')
    return urls if {'arbol', 'nombres', 'estructuras'} <= set(urls) else None


ESTILOS_PIEZAS = ('madera', 'caricatura', 'plano', 'marmol', 'animales', 'merida', 'chessnut')
COLORES_TABLERO = ('verde', 'caoba', 'madera', 'azul', 'gris', 'morado', 'coral', 'noche', 'propio')
_HEX = re.compile(r'^#[0-9a-fA-F]{6}$')


def _piezas_urls():
    """Imágenes de cada juego de piezas (las clásicas se dibujan en el navegador)."""
    from django.templatetags.static import static
    return {e: {c + t: static(f'ajedrez/piezas/{e}/{c}{t}.webp') for c in 'wb' for t in 'kqrbnp'} for e in ESTILOS_PIEZAS}


def _estilo(v):
    """Cómo quiere ver el tablero: colores de las casillas, juego de piezas y coordenadas."""
    v = v if isinstance(v, dict) else {}
    e = {'casillas': v.get('casillas') if v.get('casillas') in COLORES_TABLERO else 'verde',
         'piezas': v.get('piezas') if v.get('piezas') in ESTILOS_PIEZAS + ('clasicas',) else 'clasicas',
         'coords': v.get('coords') is not False, 'destinos': v.get('destinos') is not False,
         # Sonidos: al mover, jaque y mate, avisos del entrenamiento; tipo de sonido, volumen y silencio total
         'sonido': v.get('sonido') is not False, 'sonido_jaque': v.get('sonido_jaque') is not False,
         'sonido_entreno': v.get('sonido_entreno') is not False,
         'sonido_juego': v.get('sonido_juego') if v.get('sonido_juego') in ('madera', 'suave', 'electronico') else 'madera',
         'volumen': _entero(v.get('volumen'), 0, 100) if v.get('volumen') not in (None, '') else 70,
         'silencio': v.get('silencio') is True,
         # Entrenador con voz (voces del propio equipo): quién habla, qué voz, velocidad y si dice las jugadas
         'voz': v.get('voz') is True,
         'entrenador': v.get('entrenador') if v.get('entrenador') in ('ana', 'leo', 'tomas', 'robot') else 'ana',
         'voz_nombre': _texto(v.get('voz_nombre'), 100),
         'voz_vel': _entero(v.get('voz_vel'), 60, 160) if v.get('voz_vel') not in (None, '') else 100,
         'voz_jugadas': v.get('voz_jugadas') is True,
         # Ayudas visuales: resaltar la última jugada y celebrar las brillantes
         'ultima': v.get('ultima') is not False, 'celebrar': v.get('celebrar') is not False}
    if e['casillas'] == 'propio':
        if _HEX.match(str(v.get('claro') or '')) and _HEX.match(str(v.get('oscuro') or '')):
            e['claro'], e['oscuro'] = v['claro'], v['oscuro']
        else:
            e['casillas'] = 'verde'
    return e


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
    if len(request.body or b'') > MAX_CUERPO:
        return JsonResponse({'ok': False, 'error': 'Demasiados datos.'}, status=400)
    try:
        datos = json.loads(request.body or b'{}')
    except ValueError:
        return JsonResponse({'ok': False, 'error': 'Los datos no llegaron bien.'}, status=400)
    progreso, _ = ProgresoAjedrez.objects.get_or_create(usuario=request.user)
    progreso.datos = limpiar(datos)
    progreso.save()
    return JsonResponse({'ok': True})
