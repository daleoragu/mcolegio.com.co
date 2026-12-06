"""«Mi personaje»: el muñeco del docente (estilo caricatura, dibujado aquí mismo) para pegarlo en guías y talleres
con globos de diálogo, nubes de pensamiento o ideas, y en poses de profesor (explicando, señalando, pensando…).

El navegador lo dibuja (materiales/static/materiales/personaje.js) y manda el PNG; aquí solo se limpian los datos
para volver a editarlo. Las opciones viven aquí y el editor las recibe tal cual.
"""
import re

# Cómo se ve el docente (se guarda en «Mi encabezado» para la próxima vez)
RASGOS = {
    'genero': [('hombre', 'Hombre'), ('mujer', 'Mujer')],
    'cabello': [('corto', 'Corto'), ('lado', 'De lado'), ('rapado', 'Rapado'), ('calvo', 'Calvo'), ('afro', 'Afro'),
                ('largo', 'Largo'), ('melena', 'Melena'), ('mono', 'Moño'), ('cola', 'Cola de caballo'),
                ('rizos', 'Rizos largos'), ('trenzas', 'Trenzas')],
    'ojos': [('puntos', 'Sencillos'), ('grandes', 'Grandes'), ('pestanas', 'Con pestañas')],
    'cejas': [('finas', 'Finas'), ('gruesas', 'Gruesas')],
    'gafas': [('no', 'Sin gafas'), ('redondas', 'Redondas'), ('cuadradas', 'Cuadradas')],
    'barba': [('no', 'Sin barba'), ('barba', 'Barba'), ('bigote', 'Bigote'), ('candado', 'Candado')],
    'ropa': [('camiseta', 'Camiseta'), ('camisa', 'Camisa'), ('saco', 'Saco'), ('bata', 'Bata'),
             ('sueter', 'Suéter'), ('vestido', 'Vestido')],
    'manga': [('auto', 'Según la prenda'), ('corta', 'Corta'), ('larga', 'Larga')],
    'por_dentro': [('fuera', 'Por fuera'), ('dentro', 'Por dentro, con correa')],
    'abajo': [('pantalon', 'Pantalón'), ('jean', 'Jean'), ('bermuda', 'Bermuda'), ('falda', 'Falda')],
    'zapatos': [('formales', 'Formales'), ('tenis', 'Tenis'), ('botas', 'Botas'), ('baletas', 'Baletas'),
                ('tacones', 'Tacones'), ('sandalias', 'Sandalias')],
    'sombrero': [('no', 'Nada'), ('gorra', 'Gorra'), ('sombrero', 'Sombrero'), ('gorro', 'Gorro de lana'),
                 ('diadema', 'Diadema'), ('birrete', 'Birrete de grado')],
    'accesorio': [('no', 'Nada'), ('carnet', 'Carné'), ('corbata', 'Corbata'), ('corbatin', 'Corbatín'),
                  ('collar', 'Collar'), ('panoleta', 'Pañoleta')],
}
COLORES = ('piel', 'c_pelo', 'c_ojos', 'c_ropa', 'c_ropa2', 'c_pantalon', 'c_acc', 'c_gafas', 'c_zapatos', 'c_sombrero')
PIELES = ['#fde3cf', '#f6cfa8', '#e9b58a', '#d49a6a', '#b07548', '#8a5530', '#5e3a22']
LOOK_DEFECTO = {
    'genero': 'hombre', 'cabello': 'corto', 'ojos': 'puntos', 'cejas': 'finas', 'gafas': 'no', 'barba': 'no', 'ropa': 'saco',
    'accesorio': 'carnet', 'mejillas': True, 'manga': 'auto', 'por_dentro': 'fuera', 'abajo': 'pantalon',
    'zapatos': 'formales', 'sombrero': 'no',
    'piel': '#e9b58a', 'c_pelo': '#3b2416', 'c_ojos': '#5b3a1e', 'c_ropa': '#1f3a68', 'c_ropa2': '#f8fafc',
    'c_pantalon': '#334155', 'c_acc': '#dc2626', 'c_gafas': '#1f2937', 'c_zapatos': '#3f2a1d', 'c_sombrero': '#1f3a68',
}
# «Empezar como hombre / mujer»: solo un punto de partida (cambia la silueta y pone prendas de base); todo lo
# demás queda libre: una docente puede llevar pelo corto y pantalón, y un docente cola de caballo.
INICIO_GENERO = {
    'hombre': {'genero': 'hombre', 'cabello': 'corto', 'ojos': 'puntos', 'ropa': 'saco', 'manga': 'auto', 'abajo': 'pantalon',
               'zapatos': 'formales', 'c_zapatos': '#3f2a1d', 'accesorio': 'carnet'},
    'mujer': {'genero': 'mujer', 'cabello': 'melena', 'ojos': 'pestanas', 'barba': 'no', 'ropa': 'camisa', 'manga': 'auto',
              'por_dentro': 'dentro', 'abajo': 'falda', 'zapatos': 'tacones', 'c_zapatos': '#111827', 'accesorio': 'collar'},
}

# Personajes listos, por si el docente no quiere usar el suyo. Los humanos son el mismo muñeco con otra ropa (los
# estudiantes, con proporciones de niño); los demás tienen su propio dibujo. Todos son dibujos propios de mcolegio.
_UNIFORME = {'ropa': 'camisa', 'c_ropa': '#f8fafc', 'por_dentro': 'dentro', 'c_pantalon': '#1e3a8a', 'zapatos': 'formales',
             'c_zapatos': '#111827', 'accesorio': 'no', 'barba': 'no', 'mejillas': True, 'manga': 'corta'}
PERSONAJES = [
    ('yo', 'Mi personaje', None),
    ('nino', 'Estudiante (niño)', dict(_UNIFORME, nino=True, cabello='corto', c_pelo='#2b1a0e', piel='#d49a6a', ojos='grandes')),
    ('nina', 'Estudiante (niña)', dict(_UNIFORME, nino=True, genero='mujer', cabello='cola', c_pelo='#3b2416', piel='#f6cfa8', ojos='pestanas',
                                       abajo='falda', c_acc='#dc2626', zapatos='baletas')),
    ('deportista', 'Estudiante deportista', dict(_UNIFORME, nino=True, ropa='camiseta', c_ropa='#15803d', por_dentro='fuera',
                                                  abajo='bermuda', c_pantalon='#f8fafc', zapatos='tenis', c_zapatos='#f8fafc',
                                                  sombrero='gorra', c_sombrero='#dc2626', cabello='rapado', piel='#8a5530')),
    ('lectora', 'Estudiante con gafas', dict(_UNIFORME, nino=True, genero='mujer', ropa='sueter', c_ropa='#7c3aed', c_ropa2='#f8fafc',
                                             cabello='trenzas', c_pelo='#111827', c_acc='#f2d16b', piel='#b07548',
                                             gafas='redondas', c_gafas='#be185d', abajo='jean', c_pantalon='#2563eb',
                                             zapatos='tenis', c_zapatos='#be185d', manga='larga')),
    ('abuelo', 'Abuelo sabio', {'cabello': 'calvo', 'c_pelo': '#e5e7eb', 'barba': 'barba', 'gafas': 'redondas', 'ropa': 'sueter',
                                'c_ropa': '#a0522d', 'c_ropa2': '#f8fafc', 'c_pantalon': '#6b7280', 'piel': '#f6cfa8',
                                'accesorio': 'no', 'sombrero': 'sombrero', 'c_sombrero': '#d4a056'}),
    ('cientifica', 'Científica', {'genero': 'mujer', 'cabello': 'rizos', 'c_pelo': '#111827', 'ropa': 'bata', 'c_ropa2': '#0f766e', 'piel': '#5e3a22',
                                  'gafas': 'cuadradas', 'c_gafas': '#0f766e', 'accesorio': 'carnet', 'c_acc': '#0f766e',
                                  'zapatos': 'tenis', 'c_zapatos': '#0f766e', 'barba': 'no'}),
    ('buho', 'Búho profe', {'especie': 'buho'}),
    ('robot', 'Robot ayudante', {'especie': 'robot'}),
    ('lapiz', 'Lápiz animado', {'especie': 'lapiz'}),
    ('gato', 'Gato curioso', {'especie': 'gato'}),
    ('perro', 'Perrito', {'especie': 'perro'}),
    ('tortuga', 'Tortuga sabia', {'especie': 'tortuga'}),
    ('dinosaurio', 'Dinosaurio', {'especie': 'dinosaurio'}),
    ('superheroe', 'Superhéroe', {'especie': 'superheroe', 'genero': 'hombre', 'cabello': 'corto', 'c_pelo': '#111827',
                                  'piel': '#d49a6a', 'barba': 'no', 'gafas': 'no'}),
    ('superheroina', 'Superheroína', {'especie': 'superheroe', 'genero': 'mujer', 'cabello': 'largo', 'c_pelo': '#7c2d12',
                                      'piel': '#f6cfa8', 'ojos': 'pestanas', 'barba': 'no', 'gafas': 'no'}),
]
# Los dos colores que se pueden cambiar en cada personaje listo (los estudiantes, la ropa y lo de abajo)
COLORES_LISTOS = {
    'nino': ('Camisa', 'Pantalón'), 'nina': ('Camisa', 'Falda'), 'deportista': ('Camiseta', 'Bermuda'),
    'lectora': ('Suéter', 'Jean'), 'abuelo': ('Suéter', 'Pantalón'), 'cientifica': ('Camisa de adentro', 'Pantalón'),
    'buho': ('Plumas', 'Pecho'), 'robot': ('Cuerpo', 'Luces'), 'lapiz': ('Lápiz', 'Borrador'), 'gato': ('Pelaje', 'Rayas'),
    'perro': ('Pelaje', 'Orejas y manchas'), 'tortuga': ('Piel', 'Caparazón'), 'dinosaurio': ('Piel', 'Púas'),
    'superheroe': ('Traje', 'Capa y botas'), 'superheroina': ('Traje', 'Capa y botas'),
}
QUIEN = [(k, n) for k, n, _ in PERSONAJES]
# Un nombre sugerido para cada personaje listo (el docente lo cambia)
NOMBRES = {'nino': 'Tomás', 'nina': 'Sofía', 'deportista': 'Mateo', 'lectora': 'Valentina', 'abuelo': 'Don Abelardo',
           'cientifica': 'Doctora Luz', 'buho': 'Profe Búho', 'robot': 'Robi', 'lapiz': 'Lapicín', 'gato': 'Michi',
           'perro': 'Toby', 'tortuga': 'Doña Tuga', 'dinosaurio': 'Dino', 'superheroe': 'Súper Saber',
           'superheroina': 'Capitana Saber'}

# Lo que hace en la imagen
ESCENA = {
    'quien': QUIEN,
    'pose': [('parado', 'De pie'), ('saludar', 'Saludando'), ('explicar', 'Explicando'), ('senalar', 'Señalando'), ('pensar', 'Pensando'),
             ('celebrar', 'Celebrando'), ('leer', 'Leyendo'), ('pulgar', '¡Muy bien!'), ('lupa', 'Con lupa'),
             ('puntero', 'Con puntero')],
    'gesto': [('feliz', 'Feliz'), ('risa', 'Riendo'), ('sorprendido', 'Sorprendido'), ('guino', 'Guiño'),
              ('pensativo', 'Pensativo'), ('serio', 'Serio'), ('triste', 'Triste'), ('enojado', 'Enojado'),
              ('preocupado', 'Preocupado'), ('avergonzado', 'Avergonzado'), ('cansado', 'Cansado')],
    'objeto': [('no', 'Nada'), ('lapiz', 'Lápiz'), ('regla', 'Regla'), ('globo', 'Globo terráqueo'), ('tableta', 'Tableta'),
               ('calculadora', 'Calculadora'), ('matraz', 'Matraz'), ('pincel', 'Pincel'), ('balon', 'Balón'),
               ('taza', 'Taza de café'), ('manzana', 'Manzana')],
    'globo': [('no', 'Sin globo'), ('dialogo', 'Diálogo'), ('pensamiento', 'Pensamiento'), ('idea', 'Idea'),
              ('grito', '¡Atención!'), ('tablero', 'Tablero')],
    'lado': [('derecha', 'Globo a la derecha'), ('izquierda', 'Globo a la izquierda')],
    'mira': [('globo', 'Hacia el globo'), ('otro', 'Hacia el otro lado')],
    'nombre_en': [('no', 'No mostrarlo'), ('placa', 'En una placa abajo'), ('carne', 'En el carné'), ('globo', 'Al empezar el globo')],
    'fondo': [('no', 'Sin fondo'), ('salon', 'Salón'), ('biblioteca', 'Biblioteca'), ('naturaleza', 'Naturaleza'),
              ('laboratorio', 'Laboratorio'), ('espacio', 'Espacio')],
    'adorno': [('no', 'Nada'), ('estrellas', 'Estrellas'), ('preguntas', 'Preguntas'), ('corazones', 'Corazones'),
               ('chispas', 'Chispas'), ('notas', 'Notas musicales')],
    'encuadre': [('entero', 'Cuerpo entero'), ('medio', 'Medio cuerpo'), ('cara', 'Solo la cara')],
}
ESCENA_DEFECTO = {'quien': 'yo', 'pose': 'saludar', 'gesto': 'feliz', 'objeto': 'no', 'globo': 'dialogo', 'lado': 'derecha',
                  'mira': 'globo', 'nombre_en': 'no', 'fondo': 'no', 'adorno': 'no', 'encuadre': 'entero', 'nombre': '', 'c1': '', 'c2': '',
                  'texto': '¡Hola! Hoy vamos a aprender algo nuevo.'}
MAX_TEXTO = 160
MAX_NOMBRE = 30
_HEX = re.compile(r'^#[0-9a-fA-F]{6}$')


def opciones():
    """Lo que el editor necesita para armar el creador (va en un json_script)."""
    return {'rasgos': RASGOS, 'escena': ESCENA, 'pieles': PIELES, 'look': LOOK_DEFECTO, 'escena_defecto': ESCENA_DEFECTO,
            'max_texto': MAX_TEXTO, 'max_nombre': MAX_NOMBRE, 'personajes': {k: v for k, _, v in PERSONAJES if v},
            'nombres': NOMBRES, 'inicio_genero': INICIO_GENERO, 'colores_listos': COLORES_LISTOS}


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
    esc['nombre'] = ' '.join(str(d.get('nombre') or '').split())[:MAX_NOMBRE]
    for k in ('c1', 'c2'):          # colores del personaje listo ('' = los suyos)
        v = d.get(k)
        esc[k] = v.lower() if isinstance(v, str) and _HEX.match(v) and esc['quien'] != 'yo' else ''
    return esc
