"""Convierte la presentación de una norma (concurso/normas.py) en el contenido de «Mis presentaciones»
(materiales/presentaciones.py), para que el docente la vuelva TrazoVivo (pizarra a mano), la narre y la exporte a video."""
import math

from materiales import presentaciones as P

LETRAS = 'ABCD'


def _escena(k, titulo, elementos, notas='', narracion=''):
    return {'id': f's{k}', 'titulo': titulo[:120], 'transicion': 'deslizar', 'espera': 3, 'notas': notas[:3000],
            'narracion': narracion[:P.MAX_NARRACION], 'elementos': elementos}


def _frase(t):
    t = (t or '').strip()
    return t if not t or t[-1] in '.!?:;' else t + '.'


def _ref(d):
    return d.get('ref') or f'Art. {d.get("art", "")}'


def _alto_cita(texto, maximo=250):
    """Alto del recuadro de la cita según lo largo del texto (unos 88 caracteres por renglón a 30 px)."""
    return min(maximo, 50 + 40 * math.ceil(len(texto) / 88))


def contenido(diapos, estilo):
    pizarra = estilo == 'pizarra'
    efecto = 'dibujar' if pizarra else 'aparecer'
    tema = {'fondo': '#ffffff', 'papel': 'blanco', 'fuente': 'Nunito',
            'fuente_titulo': 'Caveat' if estilo != 'diapositivas' else 'Fredoka', 'color': '#1f2937', 'acento': '#2563eb'}
    ft = tema['fuente_titulo']
    escenas = []
    for k, d in enumerate(diapos):
        if d['tipo'] == 'portada':
            escenas.append(_escena(k, 'Portada', [
                P._t(0, 150, 280, 1300, 200, d['t'], 104, alinear='center', fuente=ft, negrita=True, efecto=efecto, dur=2.2),
                P._t(1, 250, 520, 1100, 100, (d['p'] or [''])[0], 50, alinear='center', efecto=efecto),
            ], narracion=f'Hoy repasamos {_frase(d["t"])} {_frase((d["p"] or [""])[0])}'.strip()))
        elif d['tipo'] == 'idea':
            puntos = '\n'.join('• ' + x for x in d.get('p', []))
            els = [P._t(0, 90, 60, 1420, 120, d['t'], 76, fuente=ft, negrita=True, efecto=efecto)]
            alto_p = 360 if d.get('cita') else 640
            els.append(P._t(1, 110, 210, 1380, alto_p, puntos, 40, efecto=efecto, dur=2.4))
            if d.get('cita'):
                cita = f'«{d["cita"]}»  ({_ref(d)})'[:P.MAX_TEXTO]
                els.append(P._t(2, 110, 600, 1380, _alto_cita(cita), cita, 30,
                                cursiva=True, fondo='#eff6ff', color='#1e3a8a', efecto=efecto, dur=2.0))
            guion = ' '.join([_frase(d['t'])] + [_frase(x) for x in d.get('p', [])])
            if d.get('cita'):
                guion += f' El texto dice: {_frase(d["cita"])}'
            escenas.append(_escena(k, d['t'], els, narracion=guion))
        else:
            opciones = '\n'.join(f'{LETRAS[i]}. {o}' for i, o in enumerate(d['o']))
            escenas.append(_escena(k, 'Póngase a prueba', [
                P._t(0, 90, 50, 1420, 110, 'Póngase a prueba', 72, fuente=ft, negrita=True, efecto=efecto),
                P._t(1, 110, 180, 1380, 220, d['q'], 42, efecto=efecto, dur=2.2),
                P._t(2, 140, 420, 1340, 420, opciones, 36, efecto=efecto, dur=2.4),
            ], notas=f'Respuesta: {LETRAS[d["r"]]}. {d.get("e", "")}',
               narracion=f'Póngase a prueba. {_frase(d["q"])} ' + ' '.join(f'Opción {LETRAS[i]}: {_frase(o)}' for i, o in enumerate(d['o']))
               + ' Piense su respuesta antes de seguir.'))
            escenas.append(_escena(len(diapos) + k, 'Respuesta', [
                P._t(0, 90, 60, 1420, 120, f'Respuesta: {LETRAS[d["r"]]}', 80, fuente=ft, negrita=True, efecto=efecto),
                P._t(1, 110, 220, 1380, 300, d.get('e', ''), 42, efecto=efecto, dur=2.2),
            ] + ([P._t(2, 110, 560, 1380, _alto_cita(f'«{d["cita"]}»  ({_ref(d)})', 280),
                       f'«{d["cita"]}»  ({_ref(d)})'[:P.MAX_TEXTO], 30, cursiva=True,
                       fondo='#eff6ff', color='#1e3a8a', efecto=efecto)] if d.get('cita') else []),
                narracion=f'La respuesta es la {LETRAS[d["r"]]}. {_frase(d.get("e", ""))}'.strip()))
    if estilo == 'pizarra':
        for k, esc in enumerate(escenas):
            esc.update({'x': (k % 3) * 1900, 'y': (k // 3) * 1150, 'escala': 1, 'transicion': 'zoom'})
    elif estilo == 'lienzo' and len(escenas) > 1:
        tema.update({'papel': 'color', 'fondo': '#eef6ff'})
        escenas[0].update({'x': 0, 'y': 0, 'escala': 3})
        n = len(escenas) - 1
        for k, esc in enumerate(escenas[1:]):
            ang = -math.pi / 2 + 2 * math.pi * k / n
            esc.update({'x': round(2400 + math.cos(ang) * 3600 - 800), 'y': round(1350 + math.sin(ang) * 2600 - 450),
                        'escala': 1, 'giro': [-4, 3, -2, 4][k % 4], 'fondo': '#ffffff', 'transicion': 'zoom'})
        for esc in escenas:
            for el in esc['elementos']:
                el['entrada']['efecto'] = 'ninguno'
    return P.limpiar({'estilo': estilo, 'tema': tema, 'mano': 'marcador', 'mano_img': 'realista-clara-marcador',
                      'escenas': escenas}, estilo)
