"""Plantillas de EscenaPlay (escenas animadas con personajes) y de la presentación mixta (cada escena con su forma).

Todo el contenido es de ejemplo e inventado; los escenarios, personajes y voces son los de mcolegio. En EscenaPlay cada
elemento tiene su propio comienzo («t», en segundos), como en un editor de video.
"""
from . import presentaciones as P

TITULO = 'Fredoka'


def _en(el, t, **entrada):
    el['entrada'].update({'t': t, **entrada})
    return el


def _texto(i, x, y, w, h, texto, tam, t, efecto='palabras', dur=1.0, **extra):
    return _en(P._t(i, x, y, w, h, texto, tam, efecto=efecto, dur=dur, **extra), t)


def _tarjeta(i, x, y, w, h, t, color='#ffffff', **extra):
    """Una tarjeta clara detrás del texto, para que se lea sobre el escenario."""
    return _en(P._f(i, x, y, w, h, 'redondeado', relleno=color, color='#ffffff', grosor=0, efecto='crecer', dur=0.5, **extra), t)


def _personaje(i, quien, x, t, habla='', lado=520, desde='izquierda', efecto='entrar', y=None, **extra):
    el = {'id': f'p{i}', 'tipo': 'personaje', 'personaje': quien, 'x': x, 'y': P.ALTO - lado - 20 if y is None else y, 'w': lado, 'h': lado,
          'boca': 'caricatura', 'habla': habla, 'gesto': 'sonrisa', 'globo': bool(habla), 'globo_fin': True, 'voz_escena': not habla,
          'entrada': {'efecto': efecto, 'dur': 0.9, 'retraso': 0, 't': t, 'desde': desde}}
    el.update(extra)
    return el


def _dice(texto):
    """Cuánto dura un parlamento sin voz grabada (igual que duracionHabla en motor.js)."""
    return len(texto) / 13 + 0.4


def _escena(k, titulo, escenario, elementos, **extra):
    esc = {'id': f's{k}', 'titulo': titulo, 'escenario': escenario, 'libre': True, 'forma': 'escenaplay', 'transicion': 'circulo', 'espera': 1.5,
           'elementos': elementos}
    esc.update(extra)
    return esc


def _portada(titulo, subtitulo='Escriba aquí el tema o el nombre del curso'):
    saludo = '¡Hola! Hoy vamos a aprender algo nuevo.'
    return _escena(0, 'Portada', 'salon', [
        _texto(0, 440, 130, 720, 170, titulo, 76, 0.4, 'letras', 1.4, alinear='center', fuente=TITULO, negrita=True, color='#ffffff'),
        _texto(1, 470, 300, 660, 60, subtitulo, 34, 1.9, 'aparecer', 0.6, alinear='center', color='#e7fff4'),
        _personaje(0, 'docente-mujer', 150, 2.3, saludo, 440, 'izquierda'),
    ])


def _clase(titulo):
    idea = '¿Qué sabemos? Una pregunta para empezar.'
    return [
        _portada(titulo),
        _escena(1, 'Exploración', 'formas', [
            _texto(0, 480, 50, 1000, 120, 'Exploración', 92, 0.2, 'letras', 1.0, fuente=TITULO, negrita=True, color='#4338ca'),
            _tarjeta(1, 480, 185, 1000, 190, 1.1),
            _texto(2, 530, 240, 900, 90, idea, 46, 1.4, 'palabras', 1.3),
            {**_personaje(0, 'estudiante-mujer-explica', 150, 0.5, 'Yo tengo una idea.', 450), 'enfasis': [
                {'efecto': 'pose', 'tras': 0.2, 'personaje': 'estudiante-mujer-piensa'}, {'efecto': 'pose', 'tras': 1.8, 'personaje': 'estudiante-mujer-sorpresa'},
                {'efecto': 'saltar', 'tras': 1.8, 'dur': 0.7, 'veces': 1}]},
            {**_en(P._i(3, 1120, 500, 300, 300, 'bombilla', color='#f59e0b', efecto='zoom', dur=0.6), 3.0), 'enfasis': [{'efecto': 'brillar', 'tras': 0.3, 'dur': 1.6, 'veces': 2}]},
        ]),
        _escena(2, 'Estructuración', 'biblioteca', [
            _tarjeta(0, 110, 60, 1000, 320, 0.2),
            _texto(1, 170, 85, 880, 110, 'La idea central', 80, 0.6, 'letras', 0.9, fuente=TITULO, negrita=True, color='#b45309'),
            _texto(2, 170, 210, 880, 150, 'Explique aquí la idea, con un ejemplo.', 50, 1.6, 'palabras', 1.6),
            _personaje(0, 'docente-hombre', 1060, 0.8, 'Lo vemos con un ejemplo.', 460, 'derecha'),
        ], transicion='barrido'),
        _escena(3, 'Práctica', 'patio', [
            _tarjeta(0, 380, 60, 840, 250, 0.2),
            _texto(1, 420, 85, 760, 110, 'Ahora lo hacemos', 76, 0.5, 'letras', 1.0, alinear='center', fuente=TITULO, negrita=True, color='#15803d'),
            _texto(2, 420, 200, 760, 80, 'Un reto para la clase', 46, 1.6, 'aparecer', 0.6, alinear='center'),
            {**_personaje(0, 'nina-primaria', 300, 1.2, '', 430), 'enfasis': [{'efecto': 'saltar', 'tras': 1.0, 'dur': 1.6, 'veces': 2}]},
            {**_personaje(1, 'nino-primaria', 860, 1.5, '', 430, 'derecha'), 'enfasis': [{'efecto': 'saltar', 'tras': 0.9, 'dur': 1.6, 'veces': 2}]},
        ], transicion='persianas'),
    ]


def _conversacion(titulo):
    a, b, c, d = ('¿Ya sabe de qué trata el tema de hoy?', 'Un poco. ¿Me lo explica con un ejemplo?', 'Claro: escriba aquí el ejemplo.', '¡Ahora sí lo entiendo!')
    t1 = 1.4
    t2 = t1 + 0.1 + _dice(a) + 0.4
    t3 = t2 + 0.1 + _dice(b) + 0.4
    t4 = t3 + 0.1 + _dice(c) + 0.4
    izq, der = {'lado': 560}, {'lado': 560, 'desde': 'derecha'}
    ya = {'efecto': 'aparecer'}

    def turno(i, quien, x, t, habla, otros):
        el = _personaje(i, quien, x, t, habla, **otros, **ya)
        el['entrada']['dur'] = 0.1
        return el
    return [
        _portada(titulo),
        _escena(1, 'Conversación', 'plaza', [
            _personaje(0, 'docente-rural-explica', 150, 0.2, **izq),
            _personaje(1, 'estudiante-hombre-explica', 890, 0.5, **der),
            turno(2, 'docente-rural-explica', 150, t1, a, izq),
            turno(3, 'estudiante-hombre-piensa', 890, t2, b, der),
            turno(4, 'docente-rural-explica', 150, t3, c, izq),
            turno(5, 'estudiante-hombre-sorpresa', 890, t4, d, der),
        ]),
        _escena(2, 'Para recordar', 'nocturno', [
            _texto(0, 200, 170, 1200, 140, 'Para recordar', 100, 0.2, 'letras', 1.0, alinear='center', fuente=TITULO, negrita=True),
            _texto(1, 250, 380, 1100, 260, 'Escriba en una frase lo que quedó claro.', 64, 1.4, 'palabras', 1.6, alinear='center'),
        ], transicion='cortina'),
    ]


def _cuento(titulo):
    return [
        _escena(0, 'Portada', 'escenario', [
            _texto(0, 360, 250, 880, 260, titulo, 100, 0.5, 'letras', 1.5, alinear='center', fuente='Gloria Hallelujah', negrita=True),
            _texto(1, 460, 560, 680, 80, 'Un cuento de nuestra clase', 42, 2.2, 'aparecer', 0.7, alinear='center'),
        ]),
        _escena(1, 'Había una vez…', 'campo', [
            _tarjeta(0, 90, 50, 900, 190, 0.2), _texto(1, 130, 75, 820, 150, 'Había una vez… (escriba quién y dónde).', 50, 0.5, 'palabras', 1.5),
            {**_personaje(0, 'nina-primaria', 420, 1.6, '', 460), 'enfasis': [{'efecto': 'mover', 'tras': 0.6, 'dur': 2.6, 'dx': 480, 'dy': 0}]},
        ], transicion='cortina'),
        _escena(2, 'Un problema', 'noche', [
            _texto(0, 130, 70, 1100, 150, 'De pronto, algo pasó… (escriba el problema).', 52, 0.3, 'palabras', 1.5),
            {**_personaje(0, 'nina-primaria', 300, 1.0, '¿Y ahora qué hago?', 460), 'enfasis': [{'efecto': 'sacudir', 'tras': 0.2, 'dur': 0.8, 'veces': 1}]},
            _personaje(1, 'buho-profesor', 980, 3.0, '', 430, 'arriba', 'rebotar'),
        ]),
        _escena(3, 'La solución', 'selva', [
            _tarjeta(0, 90, 50, 1000, 190, 0.2), _texto(1, 130, 75, 920, 150, 'Entre todos encontraron la solución (escríbala).', 50, 0.5, 'palabras', 1.5),
            _personaje(0, 'nina-primaria', 250, 1.2, '', 460), _personaje(1, 'buho-profesor', 900, 1.5, 'Pensar juntos ayuda.', 430, 'derecha'),
        ]),
        _escena(4, 'Lo que aprendimos', 'confeti', [
            _texto(0, 200, 200, 1200, 150, 'Lo que aprendimos', 104, 0.2, 'letras', 1.1, alinear='center', fuente=TITULO, negrita=True, color='#be185d'),
            _texto(1, 250, 430, 1100, 220, 'Escriba aquí la enseñanza del cuento.', 62, 1.5, 'palabras', 1.5, alinear='center'),
        ]),
    ]


def _idea(k, titulo, icono, texto, escenario='formas'):
    return _escena(k, titulo, escenario, [
        _texto(0, 620, 200, 880, 130, titulo, 88, 0.2, 'letras', 0.9, fuente=TITULO, negrita=True, color='#4338ca'),
        {**_en(P._i(1, 150, 230, 400, 400, icono, color='#f59e0b', efecto='zoom', dur=0.6), 0.6), 'enfasis': [{'efecto': 'pulso', 'tras': 1.2, 'dur': 1.4, 'veces': 2}]},
        _texto(2, 620, 370, 880, 280, texto, 54, 1.2, 'palabras', 1.5),
    ], transicion='empujar')


def _ciclo(titulo):
    els = [_texto(0, 120, 40, 1360, 120, 'El ciclo', 80, 0.1, 'letras', 0.8, alinear='center', fuente=TITULO, negrita=True, color='#4338ca')]
    for k, ((x, y), color) in enumerate(zip([(620, 190), (1080, 440), (620, 690), (160, 440)], ['#fde68a', '#bbf7d0', '#bfdbfe', '#fbcfe8']), start=1):
        el = _en(P._f(k, x, y, 360, 150, 'redondeado', relleno=color, color='#334155', grosor=4, texto=f'Paso {k}', tam=46, efecto='rebotar', dur=0.8), 0.6 + k * 1.3)
        el['enfasis'] = [{'efecto': 'pulso', 'tras': 0.2, 'dur': 0.8, 'veces': 1}]
        els.append(el)
    for k, (x, y, giro) in enumerate([(1000, 300, 35), (1000, 640, 145), (520, 640, 215), (520, 300, 325)], start=1):
        els.append(_en(P._f(k + 9, x, y, 120, 50, 'flecha', color='#64748b', grosor=5, giro=giro, efecto='aparecer', dur=0.4), 1.4 + k * 1.3))
    return [_portada(titulo), _escena(1, 'Ciclo', 'formas', els)]


def _mapa(titulo):
    return [_portada(titulo)] + [_idea(k, f'Idea {k}', icono, 'Explique la idea con sus palabras.', esc)
                                 for k, (icono, esc) in enumerate([('estrella', 'formas'), ('planeta', 'cielo'), ('corazon', 'formas')], start=1)]


EFECTO_DE = {'pizarra': 'dibujar', 'lienzo': 'ninguno', 'diapositivas': 'aparecer', 'escenaplay': 'palabras'}


def adaptar(esc, forma):
    """La misma escena en otra forma: con la mano (TrazoVivo), quieta (Órbita) o con entradas sencillas (diapositivas)."""
    esc = dict(esc, forma=forma)
    if forma == 'escenaplay':
        return esc
    esc.pop('escenario', None)
    esc.pop('libre', None)
    for el in esc['elementos']:
        en = el['entrada']
        en.pop('t', None)
        en['retraso'] = 0
        el.pop('enfasis', None)
        if el['tipo'] == 'personaje':
            en['efecto'] = 'ninguno' if forma == 'lienzo' else 'aparecer'
        else:
            en['efecto'] = EFECTO_DE[forma]
            en['dur'] = 1.6 if forma == 'pizarra' else 0.8
        if forma != 'escenaplay' and el['tipo'] == 'texto' and el.get('color') in ('#ffffff', '#e7fff4'):
            el['color'] = ''                        # el texto claro era para el escenario
    return esc


def _mixta(nombre, titulo):
    """Una escena de cada forma, para ver cómo se combinan."""
    def hoja(k, tit, forma, els, **extra):
        return {'id': f's{k}', 'titulo': tit, 'forma': forma, 'transicion': 'fundido', 'espera': 2, 'elementos': els, **extra}

    def titulo_de(texto, efecto, **extra):
        return P._t(0, 120, 80, 1360, 130, texto, 84, fuente=TITULO, negrita=True, efecto=efecto, **extra)
    escenas = [_portada(titulo)]
    if nombre == 'en_blanco':
        return escenas
    escenas.append(hoja(1, 'Exploración', 'diapositivas', [
        titulo_de('¿Qué sabemos?', 'aparecer', dur=0.8),
        P._i(1, 160, 300, 380, 380, 'bombilla', efecto='crecer', dur=0.8, color='#f59e0b'),
        P._t(2, 620, 360, 860, 260, 'Una pregunta para empezar.', 54, efecto='aparecer', dur=0.8)], transicion='barrido'))
    escenas.append(hoja(2, 'Lo explicamos', 'pizarra', [
        titulo_de('Lo explicamos a mano', 'dibujar', dur=2.2),
        P._t(1, 120, 290, 860, 300, 'La mano escribe la idea central, paso a paso.', 58, efecto='dibujar', dur=3.2),
        P._i(2, 1080, 330, 360, 360, 'lapiz', efecto='dibujar', dur=2.4)]))
    for k, (tit, icono) in enumerate([('El tema', 'libro'), ('Idea 1', 'estrella'), ('Idea 2', 'globo_terraqueo'), ('Idea 3', 'corazon')]):
        escenas.append(hoja(3 + k, tit, 'lienzo', [
            P._i(0, 140, 250, 400, 400, icono, efecto='ninguno', color='#2563eb'),
            P._t(1, 620, 260, 860, 130, tit, 92, fuente=TITULO, negrita=True, efecto='ninguno'),
            P._t(2, 620, 430, 860, 260, 'Escriba aquí la idea.', 52, efecto='ninguno')], transicion='zoom' if k == 0 else 'fundido'))
    escenas.append(dict(_clase(titulo)[3], id='s7', titulo='Cierre', transicion='circulo'))
    return escenas


def armar(estilo, nombre, titulo):
    """El contenido completo de una plantilla para EscenaPlay o mixta (y, en otros estilos, la conversación y el cuento)."""
    titulo = (titulo or 'Mi presentación')[:120]
    hacer = {'clase': _clase, 'ciclo': _ciclo, 'mapa': _mapa, 'conversacion': _conversacion, 'cuento': _cuento}.get(nombre)
    if estilo == 'mixta' and nombre not in ('conversacion', 'cuento'):
        escenas = _mixta(nombre, titulo)
    else:
        escenas = hacer(titulo) if hacer else [_portada(titulo)]
    tema = {'fondo': '#ffffff', 'papel': 'blanco', 'fuente': 'Nunito', 'fuente_titulo': TITULO, 'color': '#1f2937', 'acento': '#7c3aed'}
    if estilo in ('diapositivas', 'pizarra', 'lienzo'):
        from .guion import ubicar
        escenas = [adaptar(e, estilo) for e in escenas]
        for e in escenas:
            e.pop('forma', None)
        ubicar(escenas, estilo, tema)
    return P.limpiar({'estilo': estilo, 'tema': tema, 'mano': 'marcador', 'mano_img': 'realista-clara-marcador', 'escenas': escenas}, estilo)


ESCENARIOS_DOC = ('formas', 'cielo')


def vestir(escenas, estilo):
    """Lo que sale de un documento, en EscenaPlay o mixta: escenarios claros, texto que entra por palabras y un personaje que
    lee el guion (con la voz de la escena). En la mixta se alternan las formas para que no sea pareja."""
    for k, esc in enumerate(escenas):
        forma = 'escenaplay' if estilo == 'escenaplay' else ('escenaplay', 'diapositivas', 'pizarra', 'diapositivas')[k % 4]
        esc['forma'] = forma
        if forma != 'escenaplay':
            for el in esc['elementos']:
                el['entrada']['efecto'] = EFECTO_DE[forma]
            continue
        t, textos = 0.2, [el for el in esc['elementos'] if el['tipo'] == 'texto']
        esc.update({'escenario': 'salon' if k == 0 else ESCENARIOS_DOC[k % 2], 'libre': True, 'transicion': esc.get('transicion') or 'circulo'})
        for n, el in enumerate(textos):
            if k == 0:                              # portada: dentro del tablero del salón
                el.update({'x': 440, 'w': 720, 'y': 130 if n == 0 else 310, 'h': 170 if n == 0 else 80, 'tam': 64 if n == 0 else 32, 'color': '#ffffff'})
            elif n > 0:
                el['w'] = 960
            largo = min(3.0, 0.8 + len(el.get('texto') or '') * 0.01)
            el['entrada'].update({'efecto': 'letras' if n == 0 else 'palabras', 'dur': largo, 't': round(t, 2)})
            t += largo + 0.2
        esc['elementos'].append(_personaje(0, ('docente-mujer', 'docente-hombre')[k % 2], 90 if k == 0 else 1070, 0.5, '', 540,
                                           'izquierda' if k == 0 else 'derecha'))
