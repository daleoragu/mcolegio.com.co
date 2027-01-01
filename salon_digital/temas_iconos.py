"""Estilos de los íconos: cada persona escoge el suyo y el colegio puede dejar uno de inicio.

Cada estilo es una carpeta de salon_digital/static/salon_digital/iconos/<estilo>/ con las mismas claves de los dibujos
clásicos. Si a un estilo le falta un dibujo, sale el clásico. Un estilo aparece para escoger solo cuando su carpeta trae
los dibujos (así los ilustrados se agregan copiando la carpeta, sin tocar el código).
Lo que pone el color del cuadro está en iconos/temas.css (clase «ico-<estilo>»).
"""
import logging
from contextvars import ContextVar

from django.db import transaction

from . import dibujos

logger = logging.getLogger('mcolegio.iconos')
CLASICO = 'clasico'
TEMAS = {
    CLASICO: ('Clásico', 'Los dibujos de colores de siempre.'),
    'minimalista': ('Minimalista', 'Línea fina en un solo tono, sobre cuadros claros. El más sobrio.'),
    'institucional': ('Institucional', 'Íconos blancos sobre el color del colegio.'),
    'tresd': ('3D', 'Objetos con volumen, brillo y colores suaves.'),
    'neorretro': ('Neorretro', 'Crema, mostaza y coral con sombra desplazada, como un afiche de los setenta.'),
    'ciberpunk': ('Ciberpunk', 'Luces de neón sobre fondo oscuro.'),
    'tiza': ('Tablero de tiza', 'Trazos de tiza sobre el tablero verde del salón.'),
    'anime': ('Anime', 'Escenas de colores vivos con luz de película animada.'),
    'realista': ('Realista', 'Objetos reales con acabado de fotografía de estudio.'),
    'animado': ('3D animado', 'Modelados con ternura, como una película de animación.'),
    'acuarela': ('Acuarela', 'Pintados a mano sobre papel.'),
    'papel': ('Papel recortado', 'Capas de cartulina con sombra suave.'),
}
# Las imágenes de estos estilos ya traen su propio fondo: llenan el cuadro completo.
LLENOS = {'anime', 'realista', 'animado', 'acuarela', 'papel'}
# Dibujos que a los ilustrados todavía les faltan y tienen uno equivalente en el mismo estilo. Solo se usa mientras el
# propio no esté en la carpeta; los que no aparecen aquí salen con el clásico.
PARECIDOS = {
    'aje-caballo': 'pro-ajedrez', 'art-caballete': 'art-paleta', 'cap-gestion': 'con-portapapeles',
    'cap-guias': 'pru-repasar', 'cap-lectura': 'len-libro', 'cap-lenguaje': 'len-lapiz', 'cap-mi-avance': 'mat-grafica',
    'cap-normativa': 'con-mazo', 'cap-orientador': 'pro-asesoria', 'cap-pedagogica': 'cap-docente-aula',
    'cap-rector': 'esc-colegio', 'cap-situacional': 'con-reunion', 'con-corazon-manos': 'con-apreton-manos',
    'con-meta': 'pro-puntoexacto', 'con-ruta': 'pro-mi-camino', 'eva-camara': 'col-qr', 'eva-clave': 'con-portapapeles',
    'eva-cuestionario': 'eva-nuevo-examen', 'eva-digitar': 'eva-planilla', 'eva-dudosas': 'con-lupa',
    'eva-hojas': 'eva-nuevo-examen', 'eva-rubrica': 'col-sabana', 'eva-unir': 'eva-formas',
    'ing-dialogo': 'len-globo-dialogo', 'len-pergamino': 'esc-diploma', 'pla-banco': 'con-archivador',
    'pro-biblioteca': 'len-biblioteca', 'pro-pizarra': 'esc-tablero', 'pro-sala-profesores': 'con-reunion',
    'pru-crear-simulacro': 'pla-interactiva', 'pru-cuadernillo': 'len-cuaderno', 'pru-mis-cursos': 'esc-tablero',
    'pru-pizarra-mano': 'len-lapiz', 'pru-preguntas': 'eva-nuevo-examen', 'pru-simulacro': 'pru-meta',
    'tec-computador': 'pro-salon-virtual',
}
MUESTRA = ['pro-horarios', 'pru-informe', 'esc-mochila', 'mat-grafica', 'len-megafono', 'esc-birrete']

_peticion = ContextVar('mcolegio_peticion_iconos', default=None)


def empezar(request):
    """La llama ColegioMiddleware: los dibujos de esta petición salen en el estilo de quien la hace."""
    return _peticion.set(request)


def terminar(ficha):
    _peticion.reset(ficha)


def disponible(tema):
    return tema == CLASICO or (tema in TEMAS and all(dibujos.existe(c, tema) for c in MUESTRA))


def disponibles():
    return [t for t in TEMAS if disponible(t)]


def elegido(usuario, colegio):
    """(estilo de la persona o '', estilo de inicio del colegio o '')."""
    from django.db.models import Q
    from .models import EstiloIconos
    filtro = Q(usuario=usuario)
    if colegio is not None:
        filtro |= Q(colegio=colegio)
    suyo = del_colegio = ''
    for e in EstiloIconos.objects.filter(filtro):
        if e.usuario_id:
            suyo = e.tema
        else:
            del_colegio = e.tema
    return suyo, del_colegio


def de_la_peticion(request):
    """El estilo que le toca a quien hace la petición. Se consulta una sola vez, y solo si la página lleva dibujos."""
    tema = getattr(request, '_estilo_iconos', None)
    if tema is None:
        tema = CLASICO
        usuario = getattr(request, 'user', None)
        if usuario is not None and usuario.is_authenticated:
            try:
                with transaction.atomic():
                    suyo, del_colegio = elegido(usuario, getattr(request, 'colegio', None))
                tema = next((t for t in (suyo, del_colegio) if t and disponible(t)), CLASICO)
            except Exception:       # sin migrar todavía: la página sale con los clásicos
                logger.exception('No se pudo leer el estilo de los íconos')
        request._estilo_iconos = tema
    return tema


def actual():
    request = _peticion.get()
    return CLASICO if request is None else de_la_peticion(request)


def color_institucional(colegio):
    """El color del colegio donde se lee bien el blanco: el de la barra, el principal o el secundario; si no, azul oscuro."""
    from notas.colores import a_hex, a_rgb, contraste
    for campo in ('color_topbar', 'color_primario', 'color_secundario'):
        rgb = a_rgb(getattr(colegio, campo, '') or '')
        if rgb and contraste(rgb, (1, 1, 1)) >= 3.4:
            return a_hex(rgb)
    return '#193661'
