"""Mis presentaciones: el contenido, sus plantillas y cómo se exporta a PowerPoint y a PDF.

Contenido (JSON) de una presentación::

    {"v": 1, "estilo": "diapositivas" | "pizarra" | "lienzo" | "escenaplay" | "mixta",
     "tema": {"fondo": "#ffffff", "papel": "blanco", "fuente": "Nunito", "fuente_titulo": "Caveat",
              "color": "#1f2937", "acento": "#2563eb"},
     "mano": herramienta de MANOS ("marcador", "lapicero", "tiza"… o "ninguna"), "piel": tono de PIELES,
     "musica": {"audio": <id> | null, "volumen": 0.3},
     "escenas": [{"id", "titulo", "x", "y", "escala", "giro", "fondo", "transicion", "espera", "voz", "notas",
                  "forma": cómo se ve esta escena en la presentación mixta (FORMAS_ESCENA), "escenario": fondo dibujado,
                  "libre": true si cada elemento tiene su propio comienzo ("entrada.t", línea de tiempo por pistas),
                  "sonidos": [{"id", "audio", "t", "volumen", "nombre"}],
                  "elementos": [{"id", "tipo": "texto" | "imagen" | "icono" | "forma" | "personaje" | "organizador",
                                 "x", "y", "w", "h", "giro",
                                 ... (lo de cada tipo) ...,
                                 "entrada": {"efecto", "dur", "retraso", "junto", "t"},
                                 "enfasis": [{"efecto", "tras", "dur", "veces"}], "salida": {"efecto", "tras", "dur"},
                                 "oculto", "bloqueado"}]}]}

Cada escena mide 1600 × 900 (16:9) y sus elementos se ubican dentro de ella. En el estilo «lienzo» las escenas se
ubican en un lienzo grande (x, y, escala, giro) y la cámara vuela de una a otra; en «pizarra» la mano dibuja cada
elemento; en «diapositivas» pasan una tras otra; en «escenaplay» son escenas animadas con personajes, escenarios, voces y
sonidos; en «mixta» cada escena escoge una de las cuatro formas. El dibujo lo hace el navegador (static/materiales/presentaciones/
motor.js); aquí solo se limpia lo que llega y se arma el PowerPoint y el PDF.
"""
import io
import re

ANCHO, ALTO = 1600, 900
MAX_ESCENAS = 80
MAX_ELEMENTOS = 60
MAX_TEXTO = 1500

FORMAS_ESCENA = ('diapositivas', 'pizarra', 'lienzo', 'escenaplay')
ESTILOS = FORMAS_ESCENA + ('mixta',)
PAPELES = ('blanco', 'cuadricula', 'rayado', 'cuaderno', 'puntos', 'milimetrado', 'tablero', 'pizarra_negra',
           'oscuro', 'plano', 'kraft', 'corcho', 'color')
# Fondo y si la tinta es clara (papeles oscuros), para PowerPoint.
FONDOS_PAPEL = {'rayado': '#fffdf5', 'cuaderno': '#fffdf5', 'tablero': '#1f3a2e', 'pizarra_negra': '#222629',
                'oscuro': '#111827', 'plano': '#1e3a8a', 'kraft': '#e8d5b0', 'corcho': '#c8a165'}
PAPELES_OSCUROS = ('tablero', 'pizarra_negra', 'oscuro', 'plano')
MANOS = ('marcador', 'lapicero', 'boligrafo', 'pluma', 'resaltador', 'tiza', 'pincel', 'crayon', 'lapiz', 'ninguna')
PIELES = ('clara', 'triguena', 'morena', 'oscura')
# Manos en imagen (static/materiales/presentaciones/manos/mano-<clave>.webp).
MANOS_IMAGEN = (
    'realista-clara-marcador',
    'realista-clara-lapicero',
    'realista-clara-pincel',
    'realista-clara-tiza',
    'realista-clara-pluma',
    'realista-clara-resaltador',
    'realista-clara-lapiz',
    'realista-triguena-marcador',
    'realista-triguena-lapicero',
    'realista-triguena-pincel',
    'realista-triguena-tiza',
    'realista-triguena-lapiz',
    'realista-morena-marcador',
    'realista-morena-lapicero',
    'realista-morena-pincel',
    'realista-morena-tiza',
    'realista-morena-lapiz',
    'realista-oscura-marcador',
    'realista-oscura-lapicero',
    'realista-oscura-pincel',
    'realista-oscura-tiza',
    'realista-oscura-lapiz',
    'animada-clara-marcador',
    'animada-clara-lapicero',
    'animada-triguena-marcador',
    'animada-triguena-lapicero',
    'animada-morena-marcador',
    'animada-morena-lapicero',
    'animada-oscura-marcador',
    'animada-oscura-lapicero',
    'gatico-naranja-marcador',
    'gatico-gris-marcador',
    'gatico-blanco-marcador',
    'gatico-negro-marcador',
    'perrito-negro-marcador',
    'perrito-cafe-marcador',
    'perrito-crema-marcador',
    'perrito-manchas-marcador',
    'color-azul-marcador',
    'color-verde-marcador',
    'color-rosado-marcador',
    'color-amarillo-marcador',
    'color-morado-marcador',
    'color-arcoiris-marcador',
)
FUENTES = ('Nunito', 'Caveat', 'Patrick Hand', 'Fredoka', 'Bebas Neue', 'Merriweather', 'Kalam', 'Indie Flower',
           'Gloria Hallelujah', 'Shadows Into Light', 'Amatic SC', 'Permanent Marker', 'Dancing Script', 'Schoolbell')
TIPOS = ('texto', 'imagen', 'icono', 'forma', 'personaje', 'organizador')     # organizador: un mapa de Mappo (mappo.py)
# Personajes que hablan (dibujos en static/materiales/presentaciones/personajes/) y sus bocas.
PERSONAJES = ('docente-mujer', 'docente-hombre', 'rectora', 'nina-preescolar', 'nino-preescolar', 'nina-primaria',
              'nino-primaria', 'adolescente-mujer', 'adolescente-hombre', 'abuela', 'abuelo', 'campesino', 'medica',
              'cientifica', 'deportista', 'buho-profesor', 'gata', 'perro', 'guacamaya', 'robot') + tuple(
    f'{g}-{e}' for g in ('rector', 'coordinador', 'coordinadora', 'docente-matematicas', 'orientadora', 'docente-rural',
                        'secretaria', 'padre', 'madre', 'estudiante-mujer', 'estudiante-hombre', 'estudiante-silla', 'personera')
    for e in ('explica', 'piensa', 'sorpresa', 'preocupa'))
TONOS_VOZ = ('normal', 'grave', 'aguda', 'nino')
BOCAS = ('caricatura', 'ilustrada')
VISEMAS = ('reposo', 'mbp', 'a', 'e', 'i', 'o', 'u', 'fv', 'l', 'sonrisa')
GESTOS = ('reposo', 'sonrisa')
LABIOS = ('', 'claro', 'medio', 'oscuro')
MAX_HABLA = 600
FORMAS = ('rect', 'redondeado', 'elipse', 'flecha', 'linea', 'estrella', 'triangulo', 'globo')
EFECTOS = ('dibujar', 'trazo', 'contorno', 'mano', 'revelar', 'maquina', 'partes', 'aparecer', 'deslizar', 'crecer', 'girar',
           'ninguno',         # partes: un organizador aparece idea por idea (sin mano)
           'entrar', 'rebotar', 'voltear', 'zoom', 'barrido', 'letras', 'palabras')
# Lo que hace un elemento después de entrar y cómo se va (línea de tiempo por pistas).
ENFASIS = ('pulso', 'saltar', 'sacudir', 'balancear', 'girar', 'brillar', 'mover', 'pose')   # pose: el personaje cambia de expresión
SALIDAS = ('desvanecer', 'salir', 'encoger', 'caer', 'girar', 'voltear', 'deslizar', 'zoom', 'barrido', 'corte')
MAX_ENFASIS = 12
MAX_SONIDOS = 20
# Escenarios dibujados (static/materiales/presentaciones/escenarios.js). Los oscuros llevan la letra clara.
ESCENARIOS = ('salon', 'biblioteca', 'patio', 'laboratorio', 'oficina', 'escenario', 'casa', 'calle', 'plaza', 'campo', 'montanas',
              'selva', 'playa', 'noche', 'espacio', 'cielo', 'rayos', 'confeti', 'formas', 'nocturno')
ESCENARIOS_OSCUROS = ('escenario', 'noche', 'espacio', 'nocturno')
DESDE = ('abajo', 'izquierda', 'derecha', 'arriba')
PINTADOS = ('liso', 'rayado', 'crayon', 'acuarela')
TRANSICIONES = ('fundido', 'deslizar', 'zoom', 'empujar', 'borrar', 'corte', 'subir', 'circulo', 'barrido', 'persianas', 'cortina', 'voltear')
MOVIMIENTOS = ('natural', 'constante')          # cómo se mueve la mano al dibujar
MODOS_PIZARRA = ('infinita', 'paginas')         # la pizarra: un tablero grande o página por página
ALINEAR = ('left', 'center', 'right')
# Narración: quién lee el guion de cada escena (la voz concreta la elige el docente para cada papel).
VOCES_ROL = ('auto', 'narradora', 'narrador', 'profesora', 'profesor')     # auto: según el personaje de la escena
MAX_NARRACION = 3000

_COLOR = re.compile(r'^#[0-9a-fA-F]{6}$')
_ID = re.compile(r'^[A-Za-z0-9_-]{1,24}$')
_ICONO = re.compile(r'^[a-z0-9_-]{1,30}$')


def _color(v, defecto=''):
    v = (v or '').strip() if isinstance(v, str) else ''
    return v.lower() if _COLOR.match(v) else defecto


def _num(v, minimo, maximo, defecto):
    try:
        n = float(v)
    except (TypeError, ValueError):
        return defecto
    if n != n:          # NaN
        return defecto
    return round(max(minimo, min(maximo, n)), 3)


def _opcion(v, opciones, defecto):
    return v if v in opciones else defecto


def _texto(v, largo):
    return str(v or '')[:largo] if isinstance(v, (str, int, float)) else ''


def _id(v, respaldo):
    return v if isinstance(v, str) and _ID.match(v) else respaldo


def _entero(v):
    try:
        n = int(v)
    except (TypeError, ValueError):
        return None
    return n if n > 0 else None



CAMARAS = ('escena', 'elemento', 'parte')
MANOS_EL = ('', 'abierta', 'agarra', 'pinza', 'senala', 'toca', 'borra', 'escribe', 'ninguna')     # la mano de cada objeto ('' = la predeterminada)


def _limpiar_enfasis(lista):
    out = []
    for x in (lista if isinstance(lista, list) else [])[:MAX_ENFASIS]:
        if not isinstance(x, dict) or x.get('efecto') not in ENFASIS:
            continue
        n = {'efecto': x['efecto'], 'tras': _num(x.get('tras'), 0, 600, 0.5), 'dur': _num(x.get('dur'), 0.1, 60, 0.8)}
        if n['efecto'] == 'pose':
            if x.get('personaje') not in PERSONAJES:
                continue
            n['personaje'] = x['personaje']
        elif n['efecto'] == 'mover':
            n.update({'dx': _num(x.get('dx'), -8000, 8000, 0), 'dy': _num(x.get('dy'), -8000, 8000, 0),
                      'zoom': _num(x.get('zoom'), 0.1, 8, 1), 'rot': _num(x.get('rot'), -720, 720, 0)})
        else:
            n['veces'] = int(_num(x.get('veces'), 1, 12, 1))
        out.append(n)
    return out


def _limpiar_sonidos(lista):
    out = []
    for k, x in enumerate((lista if isinstance(lista, list) else [])[:MAX_SONIDOS]):
        audio = _entero(x.get('audio')) if isinstance(x, dict) else None
        if audio:
            out.append({'id': _id(x.get('id'), f'z{k}'), 'audio': audio, 't': _num(x.get('t'), 0, 600, 0),
                        'volumen': _num(x.get('volumen'), 0, 1, 1), 'nombre': _texto(x.get('nombre'), 60)})
    return out


def _limpiar_elemento(e, k):
    if not isinstance(e, dict) or e.get('tipo') not in TIPOS:
        return None
    tipo = e['tipo']
    efecto_defecto = 'dibujar'
    entrada = e.get('entrada') if isinstance(e.get('entrada'), dict) else {}
    el = {
        'id': _id(e.get('id'), f'e{k}'), 'tipo': tipo,
        'x': _num(e.get('x'), -4000, 8000, 100), 'y': _num(e.get('y'), -4000, 8000, 100),
        'w': _num(e.get('w'), 4, 8000, 400), 'h': _num(e.get('h'), 4, 8000, 200),
        'giro': _num(e.get('giro'), -360, 360, 0), 'opacidad': _num(e.get('opacidad'), 0.05, 1, 1),
        'espejo_h': bool(e.get('espejo_h')), 'espejo_v': bool(e.get('espejo_v')),
        'entrada': {
            'efecto': _opcion(entrada.get('efecto'), EFECTOS, efecto_defecto),
            'dur': _num(entrada.get('dur'), 0.1, 30, 1.5),
            'retraso': _num(entrada.get('retraso'), 0, 30, 0),
            'junto': bool(entrada.get('junto')),
            'desde': _opcion(entrada.get('desde'), DESDE, 'abajo'),
        },
    }
    if entrada.get('t') is not None:            # comienzo propio, en la línea de tiempo por pistas
        el['entrada']['t'] = _num(entrada.get('t'), 0, 600, 0)
    enfasis = _limpiar_enfasis(e.get('enfasis'))
    if enfasis:
        el['enfasis'] = enfasis
    salida = e.get('salida') if isinstance(e.get('salida'), dict) else {}
    if salida.get('efecto') in SALIDAS:
        el['salida'] = {'efecto': salida['efecto'], 'tras': _num(salida.get('tras'), 0, 600, 1),
                        'dur': _num(salida.get('dur'), 0.1, 30, 0.6), 'hacia': _opcion(salida.get('hacia'), DESDE, 'derecha')}
    for clave in ('oculto', 'bloqueado'):
        if e.get(clave):
            el[clave] = True
    mano = _opcion(e.get('mano_el'), MANOS_EL, '')
    if mano:
        el['mano_el'] = mano
    cam = e.get('camara') if isinstance(e.get('camara'), dict) else {}
    modo = _opcion(cam.get('modo'), CAMARAS, 'escena')
    if modo != 'escena':        # la cámara se acerca a este elemento (o a una parte de la escena) mientras aparece
        el['camara'] = {'modo': modo, 'cerca': _num(cam.get('cerca'), 1, 4, 1.6), 'volver': bool(cam.get('volver', True))}
        if modo == 'parte':
            el['camara'].update({'x': _num(cam.get('x'), -4000, 8000, 0), 'y': _num(cam.get('y'), -4000, 8000, 0),
                                 'w': _num(cam.get('w'), 40, 8000, 960), 'h': _num(cam.get('h'), 20, 8000, 540)})
    if tipo == 'texto':
        el.update({
            'texto': _texto(e.get('texto'), MAX_TEXTO), 'tam': _num(e.get('tam'), 8, 400, 48),
            'fuente': _opcion(e.get('fuente'), FUENTES, ''), 'color': _color(e.get('color')),
            'negrita': bool(e.get('negrita')), 'cursiva': bool(e.get('cursiva')),
            'alinear': _opcion(e.get('alinear'), ALINEAR, 'left'), 'fondo': _color(e.get('fondo')),
        })
    elif tipo == 'imagen':
        el['imagen'] = _entero(e.get('imagen'))
        if el['imagen'] is None:
            return None
    elif tipo == 'icono':
        icono = e.get('icono')
        if not isinstance(icono, str) or not _ICONO.match(icono):
            return None
        el.update({'icono': icono, 'color': _color(e.get('color')), 'grosor': _num(e.get('grosor'), 0.5, 20, 3),
                   'relleno': _color(e.get('relleno')), 'pintado': _opcion(e.get('pintado'), PINTADOS, 'liso')})
    elif tipo == 'organizador':
        from . import mappo
        el['mapa'] = mappo.limpiar(e.get('mapa'), FUENTES)
        if not el['mapa']['nodos']:
            return None
    elif tipo == 'personaje':
        if e.get('personaje') not in PERSONAJES:
            return None
        el.update({'personaje': e['personaje'], 'boca': _opcion(e.get('boca'), BOCAS, 'caricatura'),
                   'habla': _texto(e.get('habla'), MAX_HABLA), 'gesto': _opcion(e.get('gesto'), GESTOS, 'reposo'),
                   'labios': _opcion(e.get('labios'), LABIOS, ''), 'globo': bool(e.get('globo')),
                   'voz_escena': e.get('voz_escena') is not False,
                   'voz_eq': _texto(e.get('voz_eq'), 100), 'voz_tono': _opcion(e.get('voz_tono'), TONOS_VOZ, 'normal')})
        if _entero(e.get('voz')):                     # su propia voz, ya generada o grabada
            el['voz'] = _entero(e.get('voz'))
            if _entero(e.get('voz_h')):               # huella del texto con que se hizo (si cambia, el editor avisa)
                el['voz_h'] = _entero(e.get('voz_h'))
        if isinstance(e.get('voz_pack'), str) and _ICONO.match(e['voz_pack']):      # la voz del paquete con que se genera
            el['voz_pack'] = e['voz_pack']
        if e.get('globo_fin'):                        # el globo se va cuando termina de hablar
            el['globo_fin'] = True
        if e.get('vida') is False:                    # quieto, sin el movimiento suave de EscenaPlay
            el['vida'] = False
        if e.get('globo_w'):                          # ancho máximo del globo (cuando dos personajes conversan)
            el['globo_w'] = _num(e.get('globo_w'), 200, 900, 620)
        for k, minimo, maximo in (('bx', 0, 1), ('by', 0, 1), ('bw', 0.02, 0.6)):
            if e.get(k) is not None:                  # sin valor: la ubicación de la boca que trae el personaje
                n = _num(e.get(k), minimo, maximo, None)
                if n is not None:
                    el[k] = n
    else:
        el.update({'forma': _opcion(e.get('forma'), FORMAS, 'rect'), 'color': _color(e.get('color')),
                   'relleno': _color(e.get('relleno')), 'grosor': _num(e.get('grosor'), 0, 40, 4),
                   'texto': _texto(e.get('texto'), 300), 'tam': _num(e.get('tam'), 8, 300, 36),
                   'fuente': _opcion(e.get('fuente'), FUENTES, ''),
                   'pintado': _opcion(e.get('pintado'), PINTADOS, 'liso')})
    return el


def _limpiar_escena(s, k):
    if not isinstance(s, dict):
        return None
    elementos = []
    for j, e in enumerate((s.get('elementos') or [])[:MAX_ELEMENTOS] if isinstance(s.get('elementos'), list) else []):
        el = _limpiar_elemento(e, j)
        if el is not None:
            elementos.append(el)
    vistos = set()
    for el in elementos:                   # ids únicos dentro de la escena
        while el['id'] in vistos:
            el['id'] = (el['id'] + 'x')[-24:]
        vistos.add(el['id'])
    esc = {
        'id': _id(s.get('id'), f's{k}'), 'titulo': _texto(s.get('titulo'), 120),
        'x': _num(s.get('x'), -100000, 100000, k * 1800), 'y': _num(s.get('y'), -100000, 100000, 0),
        'escala': _num(s.get('escala'), 0.02, 50, 1), 'giro': _num(s.get('giro'), -360, 360, 0),
        'fondo': _color(s.get('fondo')), 'transicion': _opcion(s.get('transicion'), TRANSICIONES, 'fundido'),
        'espera': _num(s.get('espera'), 0, 120, 2), 'voz': _entero(s.get('voz')),
        'notas': _texto(s.get('notas'), 3000),
        # Guion: lo que se lee en voz alta en esta escena, y quién lo lee.
        'narracion': _texto(s.get('narracion'), MAX_NARRACION),
        'voz_rol': _opcion(s.get('voz_rol'), VOCES_ROL, 'auto'),
        'elementos': elementos,
    }
    if s.get('forma') in FORMAS_ESCENA:           # solo cuenta en la presentación mixta, pero se recuerda
        esc['forma'] = s['forma']
    if s.get('escenario') in ESCENARIOS:
        esc['escenario'] = s['escenario']
    if s.get('libre'):
        esc['libre'] = True
    sonidos = _limpiar_sonidos(s.get('sonidos'))
    if sonidos:
        esc['sonidos'] = sonidos
    return esc


def limpiar(datos, estilo=None):
    """Lo que llega del editor, con solo claves y valores conocidos (nada de HTML ni scripts: el texto se dibuja
    en un canvas, nunca se inserta como HTML)."""
    datos = datos if isinstance(datos, dict) else {}
    tema = datos.get('tema') if isinstance(datos.get('tema'), dict) else {}
    musica = datos.get('musica') if isinstance(datos.get('musica'), dict) else {}
    escenas = []
    for k, s in enumerate((datos.get('escenas') or [])[:MAX_ESCENAS] if isinstance(datos.get('escenas'), list) else []):
        esc = _limpiar_escena(s, k)
        if esc is not None:
            escenas.append(esc)
    vistos = set()
    for esc in escenas:
        while esc['id'] in vistos:
            esc['id'] = (esc['id'] + 'x')[-24:]
        vistos.add(esc['id'])
    return {
        'v': 1, 'estilo': _opcion(estilo or datos.get('estilo'), ESTILOS, 'diapositivas'),
        'tema': {
            'fondo': _color(tema.get('fondo'), '#ffffff'), 'papel': _opcion(tema.get('papel'), PAPELES, 'blanco'),
            'fuente': _opcion(tema.get('fuente'), FUENTES, 'Nunito'),
            'fuente_titulo': _opcion(tema.get('fuente_titulo'), FUENTES, 'Caveat'),
            'color': _color(tema.get('color'), '#1f2937'), 'acento': _color(tema.get('acento'), '#2563eb'),
        },
        'mano': _opcion(datos.get('mano'), MANOS, 'marcador'),
        'piel': _opcion(datos.get('piel'), PIELES, 'clara'),
        'mano_img': _opcion(datos.get('mano_img'), MANOS_IMAGEN, ''),
        'movimiento': _opcion(datos.get('movimiento'), MOVIMIENTOS, 'natural'),
        'pizarra_modo': _opcion(datos.get('pizarra_modo'), MODOS_PIZARRA, 'infinita'),
        # TrazoVivo en tablero infinito: plano secuencia (la cámara no se detiene) y panorámica final con todo lo escrito.
        'secuencia': datos.get('secuencia') is not False, 'panoramica': datos.get('panoramica') is not False,
        # Con voz, la mano escribe al ritmo de la narración (la animación se estira para acompañarla).
        'ajustar_voz': datos.get('ajustar_voz') is not False,
        'musica': {'audio': _entero(musica.get('audio')), 'volumen': _num(musica.get('volumen'), 0, 1, 0.3)},
        'escenas': escenas,
    }


def imagenes_usadas(contenido):
    return {el['imagen'] for s in (contenido or {}).get('escenas', []) for el in s.get('elementos', [])
            if el.get('tipo') == 'imagen' and el.get('imagen')}


def audios_usados(contenido):
    contenido = contenido or {}
    ids = {s.get('voz') for s in contenido.get('escenas', []) if s.get('voz')}
    for s in contenido.get('escenas', []):
        ids |= {el['voz'] for el in s.get('elementos', []) if el.get('voz')}
        ids |= {x['audio'] for x in s.get('sonidos', []) if x.get('audio')}
    if (contenido.get('musica') or {}).get('audio'):
        ids.add(contenido['musica']['audio'])
    return ids


# ---------------------------------------------------------------------------
# Plantillas para empezar (contenido de ejemplo, inventado)
# ---------------------------------------------------------------------------
def _t(i, x, y, w, h, texto, tam=48, **extra):
    el = {'id': f't{i}', 'tipo': 'texto', 'x': x, 'y': y, 'w': w, 'h': h, 'texto': texto, 'tam': tam,
          'entrada': {'efecto': extra.pop('efecto', 'dibujar'), 'dur': extra.pop('dur', 1.6), 'retraso': 0}}
    el.update(extra)
    return el


def _i(i, x, y, w, h, icono, **extra):
    el = {'id': f'i{i}', 'tipo': 'icono', 'x': x, 'y': y, 'w': w, 'h': h, 'icono': icono, 'grosor': 3,
          'entrada': {'efecto': extra.pop('efecto', 'dibujar'), 'dur': extra.pop('dur', 1.8), 'retraso': 0}}
    el.update(extra)
    return el


def _f(i, x, y, w, h, forma, **extra):
    el = {'id': f'f{i}', 'tipo': 'forma', 'x': x, 'y': y, 'w': w, 'h': h, 'forma': forma, 'grosor': 5,
          'entrada': {'efecto': extra.pop('efecto', 'dibujar'), 'dur': extra.pop('dur', 1.0), 'retraso': 0}}
    el.update(extra)
    return el


PLANTILLAS = {
    'en_blanco': 'En blanco',
    'clase': 'Clase en tres momentos',
    'ciclo': 'Un proceso o ciclo',
    'mapa': 'Mapa de ideas',
    'conversacion': 'Dos personajes conversan',
    'cuento': 'Un cuento en cuatro escenas',
}


def plantilla(estilo, nombre, titulo):
    estilo = estilo if estilo in ESTILOS else 'diapositivas'
    if estilo in ('escenaplay', 'mixta') or nombre in ('conversacion', 'cuento'):
        from .plantillas_escena import armar
        return armar(estilo, nombre, titulo)
    pizarra = estilo == 'pizarra'
    tema = {'fondo': '#ffffff', 'papel': 'blanco', 'fuente': 'Nunito',
            'fuente_titulo': 'Caveat' if estilo != 'diapositivas' else 'Fredoka',
            'color': '#1f2937', 'acento': '#2563eb'}
    if estilo == 'lienzo':
        tema.update({'papel': 'color', 'fondo': '#eef6ff'})
    efecto = 'dibujar' if pizarra else 'aparecer'
    titulo = (titulo or 'Mi presentación')[:120]
    portada = {'id': 's0', 'titulo': 'Portada', 'transicion': 'fundido', 'espera': 2, 'elementos': [
        _t(0, 200, 300, 1200, 180, titulo, 110, alinear='center', fuente=tema['fuente_titulo'], negrita=True,
           efecto=efecto, dur=2.2),
        _t(1, 300, 520, 1000, 80, 'Escriba aquí el tema o el nombre del curso', 44, alinear='center',
           efecto=efecto),
    ]}
    escenas = [portada]
    if nombre == 'clase':
        momentos = [('Exploración', 'bombilla', '¿Qué sabemos? Una pregunta para empezar.'),
                    ('Estructuración', 'libro', 'La idea central, con un ejemplo.'),
                    ('Práctica', 'lapiz', 'Lo hacemos: un reto para la clase.')]
        for k, (nombre_m, icono, texto) in enumerate(momentos, start=1):
            escenas.append({'id': f's{k}', 'titulo': nombre_m, 'transicion': 'deslizar', 'espera': 2, 'elementos': [
                _t(0, 120, 90, 1360, 130, f'{k}. {nombre_m}', 84, fuente=tema['fuente_titulo'], negrita=True,
                   efecto=efecto),
                _i(1, 160, 300, 380, 380, icono, efecto='dibujar' if pizarra else 'crecer'),
                _t(2, 620, 360, 860, 260, texto, 54, efecto=efecto, dur=2.0),
            ]})
    elif nombre == 'ciclo':
        pasos = ['Paso 1', 'Paso 2', 'Paso 3', 'Paso 4']
        els = [_t(0, 120, 60, 1360, 120, 'El ciclo', 80, alinear='center', fuente=tema['fuente_titulo'],
                  negrita=True, efecto=efecto)]
        pos = [(620, 200), (1080, 450), (620, 690), (160, 450)]
        for k, ((x, y), texto) in enumerate(zip(pos, pasos), start=1):
            els.append(_f(k, x, y, 360, 150, 'redondeado', relleno='#dbeafe', color='#2563eb', texto=texto, tam=44,
                          efecto='dibujar' if pizarra else 'crecer'))
        for k, (x, y, giro) in enumerate([(1000, 300, 35), (1000, 640, 145), (520, 640, 215), (520, 300, 325)], start=10):
            els.append(_f(k, x, y, 120, 50, 'flecha', color='#64748b', grosor=5, giro=giro, efecto='dibujar'))
        escenas.append({'id': 's1', 'titulo': 'Ciclo', 'transicion': 'zoom', 'espera': 2, 'elementos': els})
    elif nombre == 'mapa':
        ideas = [('Idea 1', 'estrella'), ('Idea 2', 'globo_terraqueo'), ('Idea 3', 'corazon')]
        escenas.append({'id': 's1', 'titulo': 'Idea central', 'transicion': 'zoom', 'espera': 2, 'elementos': [
            _f(0, 500, 300, 600, 300, 'elipse', relleno='#fef3c7', color='#d97706', texto='Idea central', tam=64,
               efecto='dibujar' if pizarra else 'crecer'),
        ]})
        for k, (texto, icono) in enumerate(ideas, start=2):
            escenas.append({'id': f's{k}', 'titulo': texto, 'transicion': 'zoom', 'espera': 2, 'elementos': [
                _i(0, 140, 240, 400, 400, icono, efecto='dibujar' if pizarra else 'crecer'),
                _t(1, 620, 260, 860, 120, texto, 80, fuente=tema['fuente_titulo'], negrita=True, efecto=efecto),
                _t(2, 620, 420, 860, 260, 'Explique la idea con sus palabras.', 50, efecto=efecto),
            ]})
    if estilo == 'lienzo' and len(escenas) > 1:
        # La portada grande en el centro y las demás alrededor, más pequeñas: la cámara entra y sale.
        escenas[0].update({'x': 0, 'y': 0, 'escala': 3})
        n = len(escenas) - 1
        import math
        for k, esc in enumerate(escenas[1:]):
            ang = -math.pi / 2 + 2 * math.pi * k / n
            esc.update({'x': round(2400 + math.cos(ang) * 3300 - 800), 'y': round(1350 + math.sin(ang) * 2300 - 450),
                        'escala': 1, 'giro': [-6, 4, -3, 5][k % 4], 'fondo': '#ffffff'})
    if estilo == 'lienzo':
        # En el lienzo todo se ve desde el principio, como un mapa: la cámara es la que cuenta la historia.
        for esc in escenas:
            for el in esc['elementos']:
                el['entrada']['efecto'] = 'ninguno'
    elif estilo == 'pizarra':
        for k, esc in enumerate(escenas):
            esc.update({'x': (k % 3) * 1900, 'y': (k // 3) * 1150, 'escala': 1, 'transicion': 'zoom'})
    return limpiar({'estilo': estilo, 'tema': tema, 'mano': 'marcador', 'mano_img': 'realista-clara-marcador',
                    'escenas': escenas}, estilo)


# ---------------------------------------------------------------------------
# Exportar
# ---------------------------------------------------------------------------
def _rgb(color, defecto='#1f2937'):
    from pptx.dml.color import RGBColor
    c = _color(color, defecto)
    return RGBColor(int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))


# Dónde va la boca de cada personaje [x, y, ancho] (igual que en motor.js).
BOCA_PERSONAJE = {
    'docente-mujer': (0.5, 0.385, 0.108), 'docente-hombre': (0.5, 0.317, 0.095), 'rectora': (0.5, 0.36, 0.108),
    'nina-preescolar': (0.5, 0.38, 0.121), 'nino-preescolar': (0.5, 0.425, 0.121), 'nina-primaria': (0.5, 0.43, 0.121),
    'nino-primaria': (0.5, 0.39, 0.108), 'adolescente-mujer': (0.5, 0.37, 0.108), 'adolescente-hombre': (0.5, 0.365, 0.108),
    'abuela': (0.5, 0.335, 0.121), 'abuelo': (0.5, 0.385, 0.108), 'campesino': (0.5, 0.325, 0.108),
    'medica': (0.5, 0.325, 0.095), 'cientifica': (0.5, 0.45, 0.108), 'deportista': (0.5, 0.29, 0.108),
    'buho-profesor': (0.5, 0.4, 0.135), 'gata': (0.5, 0.515, 0.162), 'perro': (0.5, 0.36, 0.162),
    'guacamaya': (0.5, 0.51, 0.135), 'robot': (0.5, 0.43, 0.135),
    'rector-explica': (0.5, 0.299, 0.085), 'rector-piensa': (0.491, 0.295, 0.088),
    'rector-sorpresa': (0.5, 0.299, 0.087), 'rector-preocupa': (0.5, 0.299, 0.084),
    'coordinador-explica': (0.499, 0.321, 0.089), 'coordinador-piensa': (0.491, 0.288, 0.088),
    'coordinador-sorpresa': (0.5, 0.302, 0.088), 'coordinador-preocupa': (0.5, 0.301, 0.092),
    'coordinadora-explica': (0.501, 0.303, 0.08), 'coordinadora-piensa': (0.509, 0.293, 0.087),
    'coordinadora-sorpresa': (0.501, 0.301, 0.087), 'coordinadora-preocupa': (0.501, 0.304, 0.088),
    'docente-matematicas-explica': (0.501, 0.32, 0.074), 'docente-matematicas-piensa': (0.49, 0.319, 0.088),
    'docente-matematicas-sorpresa': (0.502, 0.317, 0.087), 'docente-matematicas-preocupa': (0.502, 0.32, 0.072),
    'orientadora-explica': (0.499, 0.407, 0.076), 'orientadora-piensa': (0.489, 0.403, 0.084),
    'orientadora-sorpresa': (0.499, 0.407, 0.084), 'orientadora-preocupa': (0.499, 0.407, 0.077),
    'docente-rural-explica': (0.5, 0.332, 0.106), 'docente-rural-piensa': (0.489, 0.321, 0.102),
    'docente-rural-sorpresa': (0.5, 0.33, 0.102), 'docente-rural-preocupa': (0.5, 0.332, 0.106),
    'secretaria-explica': (0.5, 0.299, 0.08), 'secretaria-piensa': (0.489, 0.295, 0.086),
    'secretaria-sorpresa': (0.5, 0.3, 0.082), 'secretaria-preocupa': (0.5, 0.299, 0.08),
    'padre-explica': (0.49, 0.36, 0.1), 'padre-piensa': (0.499, 0.339, 0.102),
    'padre-sorpresa': (0.491, 0.352, 0.102), 'padre-preocupa': (0.49, 0.352, 0.102),
    'madre-explica': (0.5, 0.349, 0.098), 'madre-piensa': (0.487, 0.342, 0.104),
    'madre-sorpresa': (0.5, 0.348, 0.104), 'madre-preocupa': (0.499, 0.35, 0.103),
    'estudiante-mujer-explica': (0.5, 0.355, 0.089), 'estudiante-mujer-piensa': (0.508, 0.333, 0.098),
    'estudiante-mujer-sorpresa': (0.5, 0.341, 0.098), 'estudiante-mujer-preocupa': (0.5, 0.342, 0.091),
    'estudiante-hombre-explica': (0.495, 0.29, 0.076), 'estudiante-hombre-piensa': (0.495, 0.29, 0.076),
    'estudiante-hombre-sorpresa': (0.495, 0.29, 0.076), 'estudiante-hombre-preocupa': (0.495, 0.29, 0.076),
    'estudiante-silla-explica': (0.499, 0.323, 0.094), 'estudiante-silla-piensa': (0.512, 0.324, 0.094),
    'estudiante-silla-sorpresa': (0.499, 0.323, 0.094), 'estudiante-silla-preocupa': (0.499, 0.323, 0.094),
    'personera-explica': (0.501, 0.31, 0.089), 'personera-piensa': (0.511, 0.302, 0.09),
    'personera-sorpresa': (0.501, 0.308, 0.09), 'personera-preocupa': (0.501, 0.309, 0.085),
}


def imagen_personaje(el):
    """PNG del personaje con la boca quieta (para PowerPoint, donde no se anima)."""
    from django.contrib.staticfiles import finders
    from PIL import Image
    ruta = finders.find(f"materiales/presentaciones/personajes/personaje-{el['personaje']}.webp")
    boca = finders.find(f"materiales/presentaciones/bocas/boca-{el.get('boca') or 'caricatura'}-{el.get('gesto') or 'reposo'}.webp")
    if not ruta:
        return None
    with Image.open(ruta) as im:
        lienzo = im.convert('RGBA')
    if boca:
        bx, by, bw = BOCA_PERSONAJE.get(el['personaje'], (0.5, 0.4, 0.09))
        bx, by, bw = el.get('bx', bx), el.get('by', by), el.get('bw', bw)
        with Image.open(boca) as b:
            b = b.convert('RGBA')
            ancho = max(2, round(bw * lienzo.width))
            b = b.resize((ancho, max(2, round(ancho * b.height / b.width))))
            lienzo.alpha_composite(b, (max(0, round(bx * lienzo.width - b.width / 2)), max(0, round(by * lienzo.height - b.height / 2))))
    salida = io.BytesIO()
    lienzo.save(salida, 'PNG')
    return salida.getvalue()


def a_pptx(presentacion, leer_imagen, pngs=None, organizadores=None):
    """El PowerPoint: una diapositiva por escena, con los textos y formas editables, las imágenes y los íconos
    (que llegan ya dibujados en PNG desde el navegador), los mapas de Mappo como figuras nativas editables y las
    notas del presentador.

    leer_imagen(id) → bytes o None. pngs = {'<escena>/<elemento>': bytes} (íconos ya dibujados).
    organizadores = {'<escena>/<elemento>': geometría del mapa (Mappo.aPptx)}; sin ella el mapa va como imagen."""
    from pptx import Presentation as PPT
    from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.util import Emu, Pt
    from pptx.oxml.ns import qn
    from . import mappo

    pngs, organizadores = pngs or {}, organizadores or {}
    c = limpiar(presentacion.contenido, presentacion.estilo)
    tema = c['tema']
    ppt = PPT()
    ppt.slide_width, ppt.slide_height = Emu(12192000), Emu(6858000)
    px = 12192000 / ANCHO                  # EMU por punto de la escena
    a_pt = 960 / ANCHO                     # la escena (1600) mide 960 pt de ancho
    vacia = ppt.slide_layouts[6]
    formas = {'rect': MSO_SHAPE.RECTANGLE, 'redondeado': MSO_SHAPE.ROUNDED_RECTANGLE, 'elipse': MSO_SHAPE.OVAL,
              'flecha': MSO_SHAPE.RIGHT_ARROW, 'estrella': MSO_SHAPE.STAR_5_POINT,
              'triangulo': MSO_SHAPE.ISOSCELES_TRIANGLE, 'globo': MSO_SHAPE.ROUNDED_RECTANGULAR_CALLOUT}
    alinear = {'left': PP_ALIGN.LEFT, 'center': PP_ALIGN.CENTER, 'right': PP_ALIGN.RIGHT}

    def caja(el):
        return Emu(int(el['x'] * px)), Emu(int(el['y'] * px)), Emu(int(el['w'] * px)), Emu(int(el['h'] * px))

    def escribir(tf, texto, el, color):
        tf.clear()
        tf.word_wrap = True
        for k, linea in enumerate((texto or '').split('\n')):
            p = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
            p.alignment = alinear.get(el.get('alinear', 'center'), PP_ALIGN.CENTER)
            r = p.add_run()
            r.text = linea
            r.font.size = Pt(max(6, round(el.get('tam', 36) * a_pt)))
            r.font.name = el.get('fuente') or tema['fuente']
            r.font.bold = bool(el.get('negrita'))
            r.font.italic = bool(el.get('cursiva'))
            r.font.color.rgb = _rgb(color, tema['color'])

    for esc in c['escenas']:
        slide = ppt.slides.add_slide(vacia)
        fondo = esc['fondo'] or tema['fondo']
        if not esc['fondo'] and tema['papel'] in FONDOS_PAPEL:
            fondo = FONDOS_PAPEL[tema['papel']]
        elif not esc['fondo'] and tema['papel'] != 'color':
            fondo = '#ffffff'
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = _rgb(fondo, '#ffffff')
        oscuro = tema['papel'] in PAPELES_OSCUROS and not esc['fondo']
        if esc.get('escenario'):                # el escenario llega dibujado desde el navegador y va al fondo
            oscuro = esc['escenario'] in ESCENARIOS_OSCUROS
            if pngs.get(f"{esc['id']}/fondo"):
                slide.shapes.add_picture(io.BytesIO(pngs[f"{esc['id']}/fondo"]), 0, 0, ppt.slide_width, ppt.slide_height)
        color_texto = '#f8fafc' if oscuro else tema['color']
        for el in esc['elementos']:
            if el.get('oculto'):
                continue
            x, y, w, h = caja(el)
            forma = None
            if el['tipo'] == 'texto':
                forma = slide.shapes.add_textbox(x, y, w, h)
                if el.get('fondo'):
                    forma.fill.solid()
                    forma.fill.fore_color.rgb = _rgb(el['fondo'])
                escribir(forma.text_frame, el['texto'], el, el.get('color') or color_texto)
                forma.text_frame.vertical_anchor = MSO_ANCHOR.TOP
            elif el['tipo'] == 'imagen':
                datos = leer_imagen(el['imagen'])
                if datos:
                    forma = slide.shapes.add_picture(io.BytesIO(datos), x, y, w, h)
            elif el['tipo'] == 'organizador' and organizadores.get(f"{esc['id']}/{el['id']}"):
                forma = mappo.organizador_a_pptx(slide.shapes, organizadores[f"{esc['id']}/{el['id']}"], px, a_pt,
                                                 fuente=el['mapa'].get('fuente') or tema['fuente'],
                                                 nombre=mappo.NOMBRES_TIPO.get(el['mapa'].get('tipo'), 'Mapa'))
            elif el['tipo'] in ('icono', 'organizador'):
                datos = pngs.get(f"{esc['id']}/{el['id']}")
                if datos:
                    forma = slide.shapes.add_picture(io.BytesIO(datos), x, y, w, h)
            elif el['tipo'] == 'personaje':
                datos = imagen_personaje(el)
                if datos:
                    lado = min(el['w'], el['h'])
                    forma = slide.shapes.add_picture(io.BytesIO(datos), Emu(int((el['x'] + (el['w'] - lado) / 2) * px)),
                                                     Emu(int((el['y'] + el['h'] - lado) * px)),
                                                     Emu(int(lado * px)), Emu(int(lado * px)))
            elif el['forma'] == 'linea':
                forma = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x, Emu(int((el['y'] + el['h'] / 2) * px)),
                                                   Emu(int((el['x'] + el['w']) * px)),
                                                   Emu(int((el['y'] + el['h'] / 2) * px)))
                forma.line.color.rgb = _rgb(el.get('color') or color_texto)
                forma.line.width = Pt(max(0.5, el.get('grosor', 4) * a_pt))
            else:
                forma = slide.shapes.add_shape(formas[el['forma']], x, y, w, h)
                if el.get('relleno'):
                    forma.fill.solid()
                    forma.fill.fore_color.rgb = _rgb(el['relleno'])
                else:
                    forma.fill.background()
                if el.get('grosor'):
                    forma.line.color.rgb = _rgb(el.get('color') or color_texto)
                    forma.line.width = Pt(max(0.5, el['grosor'] * a_pt))
                else:
                    forma.line.fill.background()
                if el.get('texto'):
                    escribir(forma.text_frame, el['texto'], {**el, 'alinear': 'center'}, el.get('color') or color_texto)
                    forma.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
            es_linea = el['tipo'] == 'forma' and el['forma'] == 'linea'
            if forma is not None and el.get('giro') and not es_linea:
                forma.rotation = el['giro'] % 360
            if forma is not None and (el.get('espejo_h') or el.get('espejo_v')) and el['tipo'] in ('imagen', 'icono'):
                xfrm = forma._element.spPr.find(qn('a:xfrm'))
                if xfrm is not None:
                    if el.get('espejo_h'):
                        xfrm.set('flipH', '1')
                    if el.get('espejo_v'):
                        xfrm.set('flipV', '1')
        notas = '\n\n'.join(x for x in (esc.get('narracion') and 'Guion: ' + esc['narracion'], esc['notas']) if x)
        if notas:
            slide.notes_slide.notes_text_frame.text = notas
    salida = io.BytesIO()
    ppt.save(salida)
    return salida.getvalue()


def a_pdf(paginas):
    """El PDF: una página por escena, con la imagen de cada escena tal como queda al final (la dibuja el navegador
    con el mismo motor de la presentación, así sale idéntica). paginas = [bytes JPEG o PNG]."""
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas
    ancho, alto = 960, 540
    salida = io.BytesIO()
    pdf = canvas.Canvas(salida, pagesize=(ancho, alto))
    for datos in paginas:
        pdf.drawImage(ImageReader(io.BytesIO(datos)), 0, 0, ancho, alto)
        pdf.showPage()
    pdf.save()
    return salida.getvalue()
