"""Videos de pizarra de cada tema del concurso, hechos con el motor de «Mis presentaciones».

Cada guion (concurso/guiones/*.py) es una lista de escenas sencillas: portada, ideas, situación del colegio,
ejemplo, pregunta y cierre. Aquí se vuelven una pizarra animada (la mano escribe, los personajes hablan) y las
preguntas quedan marcadas en su escena: el reproductor pausa el video ahí y espera la respuesta.

Formato de un guion:
    {'seccion': 'pedagogica', 'tema': 'Evaluación', 'titulo': 'La evaluación formativa', 'guia': 'docente-matematicas',
     'escenas': [
        ('portada', {'sub': '…', 'narra': '…'}),
        ('ideas', {'t': '…', 'p': ['…', '…'], 'icono': 'banco-c-len-libro', 'narra': '…'}),
        ('situacion', {'lugar': '…', 'ctx': '…', 'd': [('coordinadora-preocupa', '…'), ('docente-matematicas-piensa', '…')],
                       'narra': '…'}),
        ('ejemplo', {'t': '…', 'p': ['…'], 'res': '…', 'narra': '…'}),
        ('pregunta', {'q': '…', 'o': ['…', '…', '…', '…'], 'r': 1, 'e': '…'}),
        ('cierre', {'p': ['…', '…', '…'], 'narra': '…'}),
     ]}
En «situacion» el primer personaje que habla queda a la izquierda (volteado, mirando al centro) y el segundo a la
derecha; si alguien vuelve a hablar, su nueva línea reemplaza la anterior en el mismo sitio.
"""
import importlib
import pkgutil
import re

from materiales import presentaciones as P

from .models import COMPONENTES

ANCHO, ALTO = 1600, 900
TITULO, CUERPO = 'Caveat', 'Patrick Hand'
AZUL, TINTA, VERDE, GRIS = '#1e3a8a', '#1f2937', '#15803d', '#475569'
LETRAS = 'ABCD'
# Voz del navegador para cada personaje (grave para los hombres, aguda para los estudiantes).
GRAVES = ('rector', 'coordinador-', 'docente-matematicas', 'padre', 'estudiante-hombre', 'estudiante-silla')
AGUDAS = ('estudiante-mujer', 'personera')
MANOS = ('realista-clara-marcador', 'realista-triguena-marcador', 'realista-morena-marcador')


def _tono(personaje):
    if personaje.startswith(AGUDAS):
        return 'aguda'
    return 'grave' if personaje.startswith(GRAVES) else 'normal'


def _unir(texto):
    """Espacio no separable en cifras y unidades («120 000», «25 %», «10 m»), para que no se partan al final del renglón."""
    texto = re.sub(r'(?<=\d) (?=\d{3}(?!\d))', '\u00a0', texto)
    return re.sub(r'(?<=\d) (?=(%|m\b|m²|cm|km|°|horas?\b|años?\b|meses\b))', '\u00a0', texto)


def _dur(texto, rapido=1.0):
    """Lo que tarda la mano en escribir un texto (segundos)."""
    return round(min(7.0, max(0.9, len(texto) / (17 * rapido) + 0.5)), 2)


def _habla(texto):
    return len(texto.strip()) / 13 + 0.4 if texto.strip() else 0


def _narracion(texto):
    return len(texto) / 14.5


# Personajes cuyo dibujo señala hacia la derecha (los demás señalan a la izquierda, hacia el contenido).
AL_REVES = {'coordinador-explica'}


class _Escena:
    """Arma los elementos de una escena llevando la cuenta del tiempo de animación (igual que el motor)."""

    def __init__(self, titulo, narra=''):
        self.titulo, self.narra, self.elementos, self.anim = titulo, narra.strip(), [], 0.0

    def _sumar(self, el, dur, habla=0.0):
        el['id'] = f'e{len(self.elementos)}'
        self.elementos.append(el)
        self.anim += dur + habla
        return el

    def texto(self, x, y, w, h, texto, tam, fuente=CUERPO, color=TINTA, negrita=False, efecto='dibujar', rapido=1.0,
              **extra):
        texto = _unir(texto)
        dur = 0.6 if efecto == 'aparecer' else _dur(texto, rapido)
        el = P._t(0, x, y, w, h, texto, tam, fuente=fuente, color=color, negrita=negrita, efecto=efecto, dur=dur, **extra)
        return self._sumar(el, dur)

    def icono(self, x, y, w, h, icono, dur=1.8):
        return self._sumar({'tipo': 'icono', 'icono': icono, 'x': x, 'y': y, 'w': w, 'h': h,
                            'entrada': {'efecto': 'dibujar', 'dur': dur, 'retraso': 0}}, dur)

    def forma(self, x, y, w, h, forma, dur=0.8, **extra):
        return self._sumar({'tipo': 'forma', 'forma': forma, 'x': x, 'y': y, 'w': w, 'h': h,
                            'entrada': {'efecto': 'dibujar', 'dur': dur, 'retraso': 0}, **extra}, dur)

    def personaje(self, x, y, w, h, personaje, habla='', espejo=False, entra=True, globo_w=None):
        dur = 0.6 if entra else 0
        if personaje in AL_REVES:              # dibujado señalando a la derecha: se voltea para que señale el contenido
            espejo = not espejo
        el = {'tipo': 'personaje', 'personaje': personaje, 'x': x, 'y': y, 'w': w, 'h': h, 'espejo_h': espejo,
              'habla': habla, 'globo': bool(habla), 'voz_eq': 'auto' if habla else '', 'voz_tono': _tono(personaje),
              'voz_escena': False,             # la narración de la escena no es la voz del personaje
              'entrada': {'efecto': 'aparecer' if entra else 'ninguno', 'dur': dur or 0.1, 'retraso': 0}}
        if globo_w:
            el['globo_w'] = globo_w
        return self._sumar(el, dur, _habla(habla))

    def armar(self, k):
        # Con narración, la escena espera a que termine de leerse (además de lo que tarda la mano).
        espera = max(1.6, _narracion(self.narra) - self.anim + 0.8) if self.narra else 1.6
        return {'id': f's{k}', 'titulo': self.titulo[:120], 'transicion': 'zoom', 'espera': round(min(espera, 60), 2),
                'notas': self.narra[:3000], 'elementos': self.elementos}


def _viñetas(esc, puntos, x, y0, w, alto_total, tam=44, simbolo='•'):
    n = max(1, len(puntos))
    paso = min(150, alto_total / n)
    for i, p in enumerate(puntos):
        esc.texto(x, y0 + i * paso, w, paso - 8, f'{simbolo} {p}', tam)


def _portada(v, d, comp):
    esc = _Escena('Portada', d.get('narra') or f'{v["titulo"]}. {d.get("sub", "")}')
    esc.texto(90, 70, 1000, 50, f'Concurso docente · {comp}', 30, fuente='Nunito', color='#2563eb', efecto='aparecer')
    lineas = min(3, -(-len(v['titulo']) // 26))          # unas 26 letras por renglón a 100 px
    esc.texto(90, 140, 960, lineas * 125, v['titulo'], 100, fuente=TITULO, color=AZUL, negrita=True)
    y = 140 + lineas * 125 + 10
    esc.forma(95, y, 620, 30, 'linea', color='#f59e0b', grosor=6)
    if d.get('sub'):
        esc.texto(90, y + 60, 920, 220, d['sub'], 46, color=GRIS)
    esc.personaje(1060, 230, 500, 640, d.get('personaje') or f'{v["guia"]}-explica')
    return [esc]


def _ideas(v, d):
    esc = _Escena(d['t'], d.get('narra', ''))
    esc.texto(90, 50, 1420, 110, d['t'], 76, fuente=TITULO, color=AZUL, negrita=True)
    ancho = 1400 if d.get('ancho') else 960
    _viñetas(esc, d['p'], 120, 190, ancho, 620, tam=d.get('tam', 44))
    if d.get('personaje'):
        esc.personaje(1100, 270, 450, 600, d['personaje'])
    elif d.get('icono') and not d.get('ancho'):
        esc.icono(1140, 250, 380, 380, d['icono'])
    return [esc]


def _situacion(v, d):
    esc = _Escena(f'Situación: {d.get("lugar", "")}'.strip(': '), d.get('narra', ''))
    esc.texto(90, 36, 1420, 90, f'Situación · {d["lugar"]}' if d.get('lugar') else 'Situación', 62, fuente=TITULO,
              color=AZUL, negrita=True)
    if d.get('ctx'):
        esc.texto(90, 120, 1420, 120, d['ctx'], 36, color=GRIS, rapido=1.4)
    # Dos personajes, uno a cada lado; cada globo queda en su mitad para que no se tapen.
    sitios, vistos = {}, set()
    cajas = [(50, 300, 430, 590, True), (1120, 300, 430, 590, False)]
    for personaje, linea in d['d']:
        grupo = personaje.rsplit('-', 1)[0] if personaje.endswith(('-explica', '-piensa', '-sorpresa', '-preocupa')) else personaje
        if grupo not in sitios:
            sitios[grupo] = cajas[min(len(sitios), 1)]
        x, y, w, h, espejo = sitios[grupo]
        esc.personaje(x, y, w, h, personaje, habla=linea, espejo=espejo, entra=grupo not in vistos, globo_w=470)
        vistos.add(grupo)
    return [esc]


def _ejemplo(v, d):
    esc = _Escena(d['t'], d.get('narra', ''))
    esc.texto(90, 50, 1420, 100, d['t'], 70, fuente=TITULO, color=AZUL, negrita=True)
    n = max(1, len(d['p']))
    alto = 500 if d.get('res') else 630
    paso = min(130, alto / n)
    for i, p in enumerate(d['p']):
        esc.texto(130, 175 + i * paso, 1340, paso - 6, p, d.get('tam', 42))
    if d.get('res'):
        esc.forma(110, 680, 1380, 140, 'redondeado', relleno='#fef9c3', color='#ca8a04', grosor=4)
        esc.texto(140, 722, 1320, 90, d['res'], 44, color='#713f12', negrita=True)
    return [esc]


def _pregunta(v, d, numero):
    q = _Escena(f'Pregunta {numero}', d.get('narra') or f'Pausa. {d["q"]}')
    q.texto(90, 40, 1240, 100, 'Pausa: ¿usted qué haría?' if d.get('situacional') else 'Póngase a prueba', 70,
            fuente=TITULO, color='#7c3aed', negrita=True)
    q.icono(1380, 30, 130, 130, 'pregunta', dur=0.8)
    q.texto(90, 160, 1420, 230, d['q'], 42, rapido=1.5)
    for i, o in enumerate(d['o']):
        q.texto(130, 390 + i * 108, 1340, 104, f'{LETRAS[i]}. {o}', 36, rapido=2.2)
    r = _Escena(f'Respuesta {numero}', d.get('narra_r') or f'La respuesta es la {LETRAS[d["r"]]}. {d["e"]}')
    r.texto(90, 50, 1000, 110, f'Respuesta: {LETRAS[d["r"]]}', 80, fuente=TITULO, color=VERDE, negrita=True)
    r.texto(110, 175, 960, 150, d['o'][d['r']], 40, color=VERDE, rapido=1.6)
    r.texto(110, 340, 960, 470, d['e'], 38, rapido=1.5)
    r.personaje(1100, 270, 450, 600, f'{v["guia"]}-explica')
    return [q, r], {'e': _unir(d['q']), 'o': [_unir(o) for o in d['o']], 'k': d['r'], 'ex': _unir(d['e'])}


def _cierre(v, d):
    esc = _Escena('Para recordar', d.get('narra', ''))
    esc.texto(90, 50, 1000, 110, 'Para recordar', 80, fuente=TITULO, color=AZUL, negrita=True)
    _viñetas(esc, d['p'], 120, 180, 940, 500, tam=42)
    esc.texto(90, 700, 960, 90, d.get('fin', 'Ahora, haga el reto del tema.'), 54, fuente=TITULO, color='#2563eb', negrita=True)
    esc.personaje(1100, 270, 450, 600, f'{v["guia"]}-explica')
    return [esc]


def presentacion(v, indice=0):
    """El guion como presentación de pizarra (contenido de «Mis presentaciones») + las preguntas por escena."""
    comp = COMPONENTES.get(v['seccion'], '').split(':')[-1].strip()
    escenas, preguntas, sin_sub = [], [], []
    for tipo, d in v['escenas']:
        if tipo == 'portada':
            nuevas = _portada(v, d, comp)
        elif tipo == 'ideas':
            nuevas = _ideas(v, d)
        elif tipo == 'situacion':
            nuevas = _situacion(v, d)
        elif tipo == 'ejemplo':
            nuevas = _ejemplo(v, d)
        elif tipo == 'pregunta':
            nuevas, preg = _pregunta(v, d, len(preguntas) + 1)
            preg['escena'] = len(escenas)          # pausa al terminar de escribir la pregunta
            preguntas.append(preg)
            sin_sub.append(len(escenas))           # la pregunta ya está escrita en la pizarra
        elif tipo == 'cierre':
            nuevas = _cierre(v, d)
        else:
            raise ValueError(f'Escena desconocida: {tipo}')
        escenas.extend(nuevas)
    armadas = [e.armar(k) for k, e in enumerate(escenas)]
    # Pizarra infinita: las escenas en zigzag (la cámara vuela de una a la siguiente).
    for k, esc in enumerate(armadas):
        fila, col = divmod(k, 4)
        esc.update({'x': (col if fila % 2 == 0 else 3 - col) * 1900, 'y': fila * 1150, 'escala': 1})
    contenido = P.limpiar({
        'estilo': 'pizarra', 'mano': 'marcador', 'mano_img': MANOS[indice % len(MANOS)], 'movimiento': 'natural',
        'tema': {'fondo': '#ffffff', 'papel': 'blanco', 'fuente': CUERPO, 'fuente_titulo': TITULO, 'color': TINTA,
                 'acento': '#2563eb'},
        'escenas': armadas}, 'pizarra')
    narracion = [e.narra for e in escenas]
    return contenido, preguntas, narracion, sin_sub


def _cargar():
    from . import guiones as paquete
    salida = []
    for m in sorted(pkgutil.iter_modules(paquete.__path__), key=lambda m: m.name):
        salida.extend(importlib.import_module(f'concurso.guiones.{m.name}').VIDEOS)
    return salida


_GUIONES = None


def guiones():
    global _GUIONES
    if _GUIONES is None:
        _GUIONES = _cargar()
    return _GUIONES


def del_tema(seccion, tema):
    """(guion, índice) del video de ese tema, o (None, -1)."""
    for i, v in enumerate(guiones()):
        if v['seccion'] == seccion and v['tema'] == tema:
            return v, i
    return None, -1


def config(seccion, tema):
    """Lo que necesita el reproductor de la guía, o None si el tema no tiene video de pizarra."""
    v, i = del_tema(seccion, tema)
    if not v:
        return None
    contenido, preguntas, narracion, sin_sub = presentacion(v, i)
    return {'pizarra': contenido, 'preguntas': preguntas, 'narracion': narracion, 'sin_sub': sin_sub,
            'titulo': v['titulo']}


def temas_con_video():
    return {f'{v["seccion"]}|{v["tema"]}' for v in guiones()}
