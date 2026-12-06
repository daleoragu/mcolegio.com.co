"""«Mi personaje»: el muñeco del docente (estilo caricatura, dibujado aquí mismo) para pegarlo en guías y talleres
con globos de diálogo, nubes de pensamiento o ideas, y en poses de profesor (explicando, señalando, pensando…).

El navegador lo dibuja (materiales/static/materiales/personaje.js) y manda el PNG; aquí solo se limpian los datos
para volver a editarlo. Las opciones viven aquí y el editor las recibe tal cual.
"""
import re

# Cómo se ve el docente (se guarda en «Mi encabezado» para la próxima vez)
RASGOS = {
    'cabello': [('corto', 'Corto'), ('lado', 'De lado'), ('rapado', 'Rapado'), ('calvo', 'Calvo'), ('afro', 'Afro'),
                ('largo', 'Largo'), ('melena', 'Melena'), ('mono', 'Moño'), ('cola', 'Cola de caballo'),
                ('rizos', 'Rizos largos'), ('trenzas', 'Trenzas')],
    'ojos': [('puntos', 'Sencillos'), ('grandes', 'Grandes'), ('pestanas', 'Con pestañas')],
    'cejas': [('finas', 'Finas'), ('gruesas', 'Gruesas')],
    'gafas': [('no', 'Sin gafas'), ('redondas', 'Redondas'), ('cuadradas', 'Cuadradas')],
    'barba': [('no', 'Sin barba'), ('barba', 'Barba'), ('bigote', 'Bigote'), ('candado', 'Candado')],
    'ropa': [('camiseta', 'Camiseta'), ('camisa', 'Camisa'), ('saco', 'Saco'), ('bata', 'Bata'),
             ('sueter', 'Suéter'), ('vestido', 'Vestido')],
    'accesorio': [('no', 'Nada'), ('carnet', 'Carné'), ('corbata', 'Corbata'), ('corbatin', 'Corbatín'),
                  ('collar', 'Collar'), ('panoleta', 'Pañoleta')],
}
COLORES = ('piel', 'c_pelo', 'c_ojos', 'c_ropa', 'c_ropa2', 'c_pantalon', 'c_acc', 'c_gafas')
PIELES = ['#fde3cf', '#f6cfa8', '#e9b58a', '#d49a6a', '#b07548', '#8a5530', '#5e3a22']
LOOK_DEFECTO = {
    'cabello': 'corto', 'ojos': 'puntos', 'cejas': 'finas', 'gafas': 'no', 'barba': 'no', 'ropa': 'saco',
    'accesorio': 'carnet', 'mejillas': True,
    'piel': '#e9b58a', 'c_pelo': '#3b2416', 'c_ojos': '#5b3a1e', 'c_ropa': '#1f3a68', 'c_ropa2': '#f8fafc',
    'c_pantalon': '#334155', 'c_acc': '#dc2626', 'c_gafas': '#1f2937',
}

# Lo que hace en la imagen
ESCENA = {
    'pose': [('saludar', 'Saludando'), ('explicar', 'Explicando'), ('senalar', 'Señalando'), ('pensar', 'Pensando'),
             ('celebrar', 'Celebrando'), ('leer', 'Leyendo'), ('pulgar', '¡Muy bien!'), ('lupa', 'Con lupa'),
             ('puntero', 'Con puntero')],
    'gesto': [('feliz', 'Feliz'), ('risa', 'Riendo'), ('sorprendido', 'Sorprendido'), ('guino', 'Guiño'),
              ('pensativo', 'Pensativo'), ('serio', 'Serio')],
    'globo': [('no', 'Sin globo'), ('dialogo', 'Diálogo'), ('pensamiento', 'Pensamiento'), ('idea', 'Idea'),
              ('grito', '¡Atención!'), ('tablero', 'Tablero')],
    'lado': [('derecha', 'Globo a la derecha'), ('izquierda', 'Globo a la izquierda')],
}
ESCENA_DEFECTO = {'pose': 'saludar', 'gesto': 'feliz', 'globo': 'dialogo', 'lado': 'derecha',
                  'texto': '¡Hola! Hoy vamos a aprender algo nuevo.'}
MAX_TEXTO = 160
_HEX = re.compile(r'^#[0-9a-fA-F]{6}$')


def opciones():
    """Lo que el editor necesita para armar el creador (va en un json_script)."""
    return {'rasgos': RASGOS, 'escena': ESCENA, 'pieles': PIELES, 'look': LOOK_DEFECTO, 'escena_defecto': ESCENA_DEFECTO,
            'max_texto': MAX_TEXTO}


def _elegir(d, clave, lista, defecto):
    v = d.get(clave)
    return v if v in dict(lista) else defecto


def limpiar_look(d):
    d = d if isinstance(d, dict) else {}
    look = {k: _elegir(d, k, lista, LOOK_DEFECTO[k]) for k, lista in RASGOS.items()}
    for k in COLORES:
        v = d.get(k)
        look[k] = v.lower() if isinstance(v, str) and _HEX.match(v) else LOOK_DEFECTO[k]
    look['mejillas'] = bool(d.get('mejillas', LOOK_DEFECTO['mejillas']))
    return look


def limpiar_escena(d):
    d = d if isinstance(d, dict) else {}
    esc = {k: _elegir(d, k, lista, ESCENA_DEFECTO[k]) for k, lista in ESCENA.items()}
    esc['texto'] = ' '.join(str(d.get('texto') or '').split())[:MAX_TEXTO]
    return esc
