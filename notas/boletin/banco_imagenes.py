"""Banco de imágenes del boletín de preescolar.

El administrador escoge de aquí la imagen de cada dimensión o materia. Una misma imagen puede servir para varias
(el tambor: Estética, Corporal y Artística). Salen de tres partes:
  * de fábrica («f-cognitiva»): la ilustración que ya salía según el nombre de la dimensión;
  * del banco de mcolegio («b-mat-abaco») y las que se agreguen en notas/static/notas/dimensiones/banco/
    («n-cognitiva+matematicas-bloques»: las categorías van en el nombre del archivo, separadas por +);
  * las que sube el colegio («s-15»), que quedan guardadas para usarlas en las dimensiones que quiera.
"""
import base64
import io
import re
from functools import lru_cache
from pathlib import Path

from django.templatetags.static import static

CATEGORIAS = [
    ('cognitiva', 'Cognitiva'), ('comunicativa', 'Comunicativa'), ('corporal', 'Corporal'),
    ('socioafectiva', 'Socioafectiva'), ('estetica', 'Estética'), ('etica', 'Ética y espiritual'),
    ('comportamiento', 'Comportamiento'),
    ('matematicas', 'Matemáticas'), ('lenguaje', 'Lenguaje'), ('ciencias', 'Ciencias'), ('sociales', 'Sociales'),
    ('ingles', 'Inglés'), ('artistica', 'Artística'), ('edfisica', 'Educación física'),
    ('tecnologia', 'Tecnología'), ('religion', 'Religión'), ('general', 'General'),
]
_CATS = dict(CATEGORIAS)
_RAIZ = Path(__file__).resolve().parents[2]
_FABRICA = _RAIZ / 'notas' / 'static' / 'notas' / 'dimensiones'
_NUEVAS = _FABRICA / 'banco'
_MCOLEGIO = _RAIZ / 'materiales' / 'static' / 'materiales' / 'presentaciones' / 'banco'
_FABRICA_NOMBRES = {'cognitiva': 'Aprender a pensar', 'comunicativa': 'Comunicarse', 'corporal': 'Moverse',
                    'socioafectiva': 'Abrazo', 'estetica': 'Crear', 'etica': 'Compartir', 'comportamiento': 'En grupo', 'otra': 'Mi curso'}
_FABRICA_CATS = {'cognitiva': 'cognitiva matematicas', 'comunicativa': 'comunicativa lenguaje', 'corporal': 'corporal edfisica',
                 'socioafectiva': 'socioafectiva', 'estetica': 'estetica artistica', 'etica': 'etica religion',
                 'comportamiento': 'comportamiento', 'otra': 'general'}
# archivo del banco de mcolegio (banco-c-<archivo>.webp) → nombre y para qué dimensiones o materias sirve
_BANCO = {
    'mat-abaco': ('Ábaco', 'cognitiva matematicas'), 'mat-cubo': ('Cubo', 'cognitiva matematicas'),
    'mat-dados': ('Dados', 'cognitiva matematicas'), 'mat-fracciones': ('Pizza en partes', 'cognitiva matematicas'),
    'mat-triangulo': ('Triángulo', 'cognitiva matematicas'), 'mat-regla': ('Regla', 'matematicas'),
    'mat-calculadora': ('Calculadora', 'matematicas'), 'mat-palillos': ('Figuras con palillos', 'cognitiva matematicas'),
    'mat-ruleta': ('Ruleta de colores', 'cognitiva matematicas estetica'), 'mat-escuadra': ('Escuadra', 'matematicas'),
    'mat-grafica': ('Barras de colores', 'matematicas'), 'con-monedas': ('Monedas', 'matematicas sociales'),
    'con-alcancia': ('Alcancía', 'matematicas etica'), 'emo-pensando': ('Pensando', 'cognitiva'),
    'con-lupa': ('Lupa', 'cognitiva ciencias'), 'tec-bombillo': ('Bombillo', 'cognitiva tecnologia ciencias'),
    'fil-buho': ('Búho', 'cognitiva lenguaje general'), 'aje-caballo': ('Caballo de ajedrez', 'cognitiva'),
    'aje-tablero': ('Tablero de ajedrez', 'cognitiva'),
    'len-libro': ('Libro abierto', 'comunicativa lenguaje general'), 'len-lapiz': ('Lápiz', 'comunicativa lenguaje general'),
    'len-cuaderno': ('Cuaderno', 'comunicativa lenguaje general'), 'len-biblioteca': ('Biblioteca', 'comunicativa lenguaje'),
    'len-globo-dialogo': ('Globo de diálogo', 'comunicativa lenguaje'), 'ing-dialogo': ('Conversación', 'comunicativa ingles lenguaje'),
    'len-megafono': ('Megáfono', 'comunicativa lenguaje'), 'len-microfono': ('Micrófono', 'comunicativa lenguaje estetica'),
    'len-titeres': ('Teatro de títeres', 'comunicativa estetica lenguaje artistica'), 'len-sobre': ('Carta', 'comunicativa socioafectiva lenguaje'),
    'dep-balon': ('Balón', 'corporal edfisica'), 'dep-cuerda': ('Lazo de saltar', 'corporal edfisica'),
    'dep-bicicleta': ('Bicicleta', 'corporal edfisica'), 'dep-tenis': ('Tenis', 'corporal edfisica'),
    'dep-cancha': ('Cancha', 'corporal edfisica'), 'dep-cronometro': ('Cronómetro', 'corporal edfisica'),
    'dep-medalla': ('Medalla', 'corporal edfisica comportamiento'), 'dep-trofeo': ('Trofeo', 'corporal edfisica comportamiento'),
    'art-danza': ('Danza', 'corporal estetica artistica sociales'), 'con-silla-ruedas': ('Niño en silla de ruedas', 'corporal socioafectiva general'),
    'cie-corazon': ('Corazón', 'corporal ciencias'), 'cie-esqueleto': ('Esqueleto', 'corporal ciencias'),
    'soc-familia': ('Familia', 'socioafectiva sociales'), 'con-corazon-manos': ('Corazón en las manos', 'socioafectiva etica religion'),
    'rel-manos-circulo': ('Manos en círculo', 'socioafectiva etica religion comportamiento'), 'emo-feliz': ('Feliz', 'socioafectiva comportamiento'),
    'emo-sorpresa': ('Sorpresa', 'socioafectiva'), 'emo-triste': ('Triste', 'socioafectiva'), 'emo-enojado': ('Enojado', 'socioafectiva'),
    'con-apreton-manos': ('Acuerdo', 'socioafectiva etica comportamiento'), 'eti-espejo': ('Frente al espejo', 'socioafectiva etica'),
    'art-paleta': ('Paleta de pintura', 'estetica artistica'), 'art-caballete': ('Caballete', 'estetica artistica'),
    'art-tambor': ('Tambor', 'estetica artistica corporal'), 'art-maracas': ('Maracas', 'estetica artistica'),
    'art-guitarra': ('Guitarra', 'estetica artistica'), 'art-notas': ('Notas musicales', 'estetica artistica'),
    'art-mascaras': ('Máscaras', 'estetica artistica'),
    'con-paloma': ('Paloma de la paz', 'etica religion socioafectiva'), 'rel-vela': ('Vela', 'etica religion'),
    'soc-iglesia': ('Iglesia', 'religion'), 'soc-balanza': ('Balanza', 'etica'), 'fil-pensador': ('Reflexión', 'etica cognitiva'),
    'con-semaforo': ('Semáforo', 'comportamiento'), 'con-portapapeles': ('Lista de acuerdos', 'comportamiento general'),
    'con-meta': ('Meta', 'comportamiento general'), 'con-escalera': ('Escalera', 'comportamiento general'),
    'con-escudo': ('Escudo', 'comportamiento'), 'esc-campana': ('Campana', 'comportamiento general'),
    'cie-planta': ('Planta', 'ciencias cognitiva'), 'cie-arbol': ('Árbol', 'ciencias'), 'cie-hoja': ('Hoja', 'ciencias'),
    'cie-mariposa': ('Mariposa', 'ciencias estetica'), 'cie-sol': ('Sol', 'ciencias general'), 'cie-gota': ('Gota de agua', 'ciencias'),
    'cie-huerta': ('Huerta', 'ciencias'), 'cie-reciclaje': ('Reciclaje', 'ciencias etica'), 'cie-planeta': ('Planeta', 'ciencias'),
    'cie-volcan': ('Volcán', 'ciencias sociales'), 'cie-ciclo-agua': ('Ciclo del agua', 'ciencias'), 'cie-iman': ('Imán', 'ciencias'),
    'cie-microscopio': ('Microscopio', 'ciencias'), 'cie-prisma': ('Arcoíris', 'ciencias estetica'),
    'soc-casa': ('Casa', 'sociales socioafectiva'), 'soc-globo': ('Globo terráqueo', 'sociales'), 'soc-mapa': ('Mapa', 'sociales'),
    'soc-montana': ('Paisaje', 'sociales ciencias'), 'soc-campesino': ('Campesino', 'sociales'), 'soc-canoa': ('Canoa', 'sociales'),
    'soc-bus': ('Bus escolar', 'sociales general'), 'soc-vasija': ('Vasija', 'sociales estetica'), 'soc-brujula': ('Brújula', 'sociales'),
    'soc-cafe': ('Café', 'sociales ciencias'), 'soc-bandera': ('Bandera', 'sociales'), 'soc-urna': ('Votación', 'sociales'),
    'tec-robot': ('Robot', 'tecnologia'), 'tec-computador': ('Computador', 'tecnologia'), 'tec-tableta': ('Tableta', 'tecnologia'),
    'tec-engranajes': ('Engranajes', 'tecnologia'),
    'esc-colegio': ('Colegio', 'general'), 'esc-mochila': ('Mochila', 'general'), 'esc-pupitre': ('Pupitre', 'general'),
    'esc-tablero': ('Tablero', 'general'), 'esc-reloj': ('Reloj', 'general matematicas'), 'esc-birrete': ('Birrete', 'general'),
}
# Escenas de notas/static/notas/dimensiones/banco/: nombre y otras materias para las que también sirven
# (las de siempre ya van en el nombre del archivo). Las que no estén aquí toman el nombre del archivo.
_ESCENAS = {
    'cognitiva+matematicas-bloques': ('Torre de bloques', ''), 'cognitiva-rompecabezas': ('Rompecabezas', 'matematicas'),
    'cognitiva+matematicas-clasificar': ('Clasificar por colores', ''), 'cognitiva+matematicas-figuras': ('Encajar figuras', ''),
    'cognitiva+ciencias-lupa': ('Explorar con la lupa', ''), 'comunicativa+lenguaje-cuento': ('Hora del cuento', 'general'),
    'comunicativa+lenguaje-conversar': ('Conversar', 'ingles socioafectiva'), 'comunicativa+lenguaje-titeres': ('Jugar con títeres', 'estetica artistica'),
    'comunicativa+lenguaje-escribir': ('Primeros trazos', 'estetica'), 'comunicativa+socioafectiva-escuchar': ('Pedir la palabra', 'comportamiento lenguaje'),
    'corporal+edfisica-saltar': ('Saltar en los aros', ''), 'corporal+edfisica-equilibrio': ('Equilibrio', ''),
    'corporal+edfisica-pelota': ('Jugar con la pelota', ''), 'corporal-gatear': ('Túnel de tela', 'edfisica'),
    'corporal+edfisica-bailar': ('Bailar con cintas', 'estetica artistica'), 'socioafectiva-abrazo-grupo': ('Abrazo en grupo', 'etica religion'),
    'socioafectiva-emociones': ('Las emociones', 'comportamiento'), 'socioafectiva-compartir': ('Compartir la lonchera', 'etica religion'),
    'socioafectiva-familia': ('Mi familia', 'sociales religion'), 'socioafectiva-consolar': ('Consolar a un amigo', 'etica'),
    'estetica+artistica-pintar': ('Mural con las manos', ''), 'estetica+artistica-plastilina': ('Modelar con plastilina', 'corporal'),
    'estetica+artistica-musica': ('Tocar instrumentos', ''), 'estetica+artistica-disfraz': ('Obra de teatro', 'comunicativa'),
    'estetica+artistica-collage': ('Recortar y pegar', ''), 'etica+religion-ayudar': ('Ayudar a levantarse', 'socioafectiva comportamiento'),
    'etica-cuidar-planta': ('Cuidar una planta', 'ciencias'), 'etica+comportamiento-recoger': ('Recoger los juguetes', ''),
    'etica+religion-agradecer': ('Dar gracias', 'socioafectiva'), 'etica+ciencias-animales': ('Cuidar a los animales', 'socioafectiva'),
    'comportamiento-fila': ('Hacer la fila', 'general'), 'comportamiento-turnos': ('Esperar el turno', 'corporal etica'),
    'comportamiento-lavarse-manos': ('Lavarse las manos', 'ciencias corporal'), 'comportamiento-acuerdos': ('Acuerdos del salón', 'etica socioafectiva'),
    'ciencias-sembrar': ('Sembrar', 'cognitiva'), 'ciencias-clima': ('El arcoíris', 'estetica'),
    'sociales-comunidad': ('Mi comunidad', 'etica'), 'ingles+comunicativa-cantar': ('Ronda del mundo', 'sociales estetica'),
    'tecnologia+cognitiva-tableta': ('Aprender con la tableta', 'matematicas'), 'general-patio': ('Llegar al jardín', 'socioafectiva comportamiento'),
}
_MIME = {'.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg'}
MAX_PROPIAS = 80
MAX_MB = 5


def limpiar_categorias(lista):
    """Solo las que existen, sin repetir; sin ninguna, «general»."""
    return [c for c in dict.fromkeys(lista or []) if c in _CATS] or ['general']


@lru_cache(maxsize=1)
def _plataforma():
    """{clave: (nombre, [categorías], archivo, dirección estática)} de las que trae la plataforma."""
    salida = {}
    for tipo, nombre in _FABRICA_NOMBRES.items():
        for ext in ('.png', '.webp', '.jpg'):
            if (_FABRICA / (tipo + ext)).is_file():
                salida[f'f-{tipo}'] = (nombre, _FABRICA_CATS[tipo].split(), _FABRICA / (tipo + ext), f'notas/dimensiones/{tipo}{ext}')
                break
    if _NUEVAS.is_dir():
        for f in sorted(_NUEVAS.iterdir()):
            m = re.fullmatch(r'([a-z]+(?:\+[a-z]+)*)-([a-z0-9-]+)', f.stem)
            if f.suffix.lower() in _MIME and m and len(f.stem) <= 56:
                nombre, mas = _ESCENAS.get(f.stem, (m.group(2).replace('-', ' ').capitalize(), ''))
                salida[f'n-{f.stem}'] = (nombre, limpiar_categorias(m.group(1).split('+') + mas.split()), f,
                                         f'notas/dimensiones/banco/{f.name}')
    for archivo, (nombre, cats) in _BANCO.items():
        f = _MCOLEGIO / f'banco-c-{archivo}.webp'
        if f.is_file():
            salida[f'b-{archivo}'] = (nombre, cats.split(), f, f'materiales/presentaciones/banco/{f.name}')
    return salida


@lru_cache(maxsize=None)
def _datos_plataforma(clave):
    f = _plataforma()[clave][2]
    return f'data:{_MIME[f.suffix.lower()]};base64,' + base64.b64encode(f.read_bytes()).decode()


def _propia(clave, colegio_id):
    from ..models import ImagenBoletin
    m = re.fullmatch(r's-(\d{1,9})', clave or '')
    return ImagenBoletin.objects.filter(pk=int(m.group(1)), colegio_id=colegio_id).first() if m and colegio_id else None


def existe(clave, colegio):
    """¿Esa clave se puede usar en este colegio? (las que subió otro colegio, no)."""
    return clave in _plataforma() or _propia(clave, colegio.pk) is not None


def datos(clave, colegio_id):
    """La imagen como data URI para el PDF y la vista previa; '' si ya no está."""
    if not clave:
        return ''
    if clave in _plataforma():
        return _datos_plataforma(clave)
    propia = _propia(clave, colegio_id)
    if propia is None:
        return ''
    try:
        with propia.archivo.open('rb') as f:
            return 'data:image/webp;base64,' + base64.b64encode(f.read()).decode()
    except Exception:
        return ''


def como_json(imagen):
    return {'k': f's-{imagen.pk}', 'n': imagen.nombre, 'c': limpiar_categorias(imagen.categorias), 'u': imagen.archivo.url, 'propia': True}


def galeria(colegio):
    """[{k, n, c, u, propia}]: primero las del colegio y luego las de la plataforma."""
    from ..models import ImagenBoletin
    propias = [como_json(i) for i in ImagenBoletin.objects.filter(colegio=colegio)]
    return propias + [{'k': k, 'n': n, 'c': c, 'u': static(ruta), 'propia': False} for k, (n, c, _, ruta) in _plataforma().items()]


def preparar_archivo(subido):
    """(contenido webp, error). Revisa que sea una foto o dibujo de verdad y la deja liviana (700 px)."""
    from django.core.files.base import ContentFile
    from PIL import Image, ImageOps
    if subido is None:
        return None, 'Escoja una imagen.'
    if subido.size > MAX_MB * 1024 * 1024:
        return None, f'La imagen pesa más de {MAX_MB} MB; redúzcala.'
    try:
        img = Image.open(subido)
        if img.format not in ('PNG', 'JPEG', 'WEBP') or img.width * img.height > 40_000_000:
            return None, 'Use una imagen PNG, JPG o WEBP.'
        img = ImageOps.exif_transpose(img)
        img = img.convert('RGBA' if img.mode in ('RGBA', 'LA', 'P') else 'RGB')
        img.thumbnail((700, 700))
        salida = io.BytesIO()
        img.save(salida, 'WEBP', quality=88)
    except Exception:
        return None, 'Ese archivo no es una imagen que se pueda leer.'
    return ContentFile(salida.getvalue()), ''
