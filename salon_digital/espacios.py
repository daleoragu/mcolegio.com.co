"""Los espacios de Mi Salón Virtual: Inicio, Sala de Profesores, Mi Espacio, Mis Estudiantes, Planeación, Evaluaciones
y Capacitaciones.

Cada página de la plataforma pertenece a uno de ellos; el menú de arriba (y la barra de abajo en el celular)
marca el espacio y, debajo, salen sus secciones como pestañas."""
from django.urls import NoReverseMatch, reverse

ESPACIOS = [
    # id, nombre, icono, url
    ('inicio', 'Pizarra', 'fa-chalkboard', 'salon_digital:inicio'),
    ('sala', 'Sala de Profesores', 'fa-comments', 'chat:muro'),
    ('espacio', 'Mi Espacio', 'fa-folder-open', 'salon_digital:mi_espacio'),
    ('estudiantes', 'Mis Estudiantes', 'fa-users', 'aula:inicio'),
    ('planeacion', 'Planeación', 'fa-wand-magic-sparkles', 'materiales:lista'),
    ('evaluaciones', 'Evaluaciones', 'fa-clipboard-check', 'puntoexacto:lista'),
    ('capacitaciones', 'Capacitaciones', 'fa-graduation-cap', 'concurso:escoger'),
]

SECCIONES = {
    'sala': [('Muro', 'fa-newspaper', '/chat/colegas/muro/', 'muro'),
             ('Mis colegas', 'fa-user-group', '/chat/colegas/?tab=colegas', 'colegas'),
             ('Eventos y olimpiadas', 'fa-trophy', 'aula:eventos', 'eventos'),
             ('Mensajes', 'fa-comment-dots', '/chat/colegas/', 'mensajes')],
    'espacio': [('Mi perfil', 'fa-id-badge', 'salon_digital:mi_espacio', 'perfil'),
                ('Mis páginas interactivas HTML', 'fa-code', 'salon_digital:panel', 'paginas'),
                ('Mis publicaciones', 'fa-pen', '/chat/colegas/muro/?ver=mias', 'mias'),
                ('Guardados', 'fa-bookmark', '/chat/colegas/muro/?ver=guardados', 'guardados'),
                ('Mi cuenta y plan', 'fa-gear', 'salon_digital:mi_cuenta', 'cuenta')],
    'estudiantes': [('Mis clases', 'fa-chalkboard-user', 'aula:inicio', 'clases'),
                    ('Grupos, PIN y tarjetas QR', 'fa-id-card', 'salon_digital:grupos', 'grupos')],
    'planeacion': [('Mis materiales', 'fa-file-lines', 'materiales:lista', 'materiales'),
                   ('Mis juegos', 'fa-gamepad', 'materiales:juegos', 'juegos'),
                   ('Rúbricas', 'fa-list-check', 'aula:instrumentos', 'rubricas'),
                   ('Banco de preguntas', 'fa-box-archive', 'aula:banco', 'banco'),
                   ('Mi escala', 'fa-scale-balanced', 'aula:escala', 'escala'),
                   ('Compartido conmigo', 'fa-inbox', 'aula:compartidos', 'compartidos'),
                   ('Pruebas tipo Icfes', 'fa-route', 'concurso:camino_simulacros', 'icfes')],
    # Evaluaciones no lleva pestañas: la lista de PuntoExacto ya tiene sus botones (Nuevo examen, Unir exámenes,
    # Ver archivados) y cada página interna su botón «Mis exámenes»; las pestañas los repetían.
    'evaluaciones': [],
    # Capacitaciones (concurso docente y, después, los cursos del colegio) trae sus propias pestañas.
    'capacitaciones': [],
}

_PLANEACION_AULA = {'instrumentos': 'rubricas', 'instrumento': 'rubricas', 'instrumento_accion': 'rubricas',
                    'escala': 'escala', 'banco': 'banco', 'banco_json': 'banco', 'banco_planilla': 'banco',
                    'compartidos': 'compartidos'}


def ubicar(request):
    """(espacio, sección) de la página que se está viendo."""
    m = getattr(request, 'resolver_match', None)
    if m is None:
        return '', ''
    app, nombre = m.app_name, m.url_name
    if app == 'salon_digital':
        if nombre in ('inicio', 'tablero', 'tablero_abrir'):
            return 'inicio', ''
        if nombre in ('grupos', 'nuevo_grupo', 'ver_grupo', 'editar_grupo', 'tarjetas_grupo', 'editar_integrante'):
            return 'estudiantes', 'grupos'
        if nombre in ('mi_cuenta', 'planes', 'pago'):
            return 'espacio', 'cuenta'
        if nombre == 'mi_espacio':
            return 'espacio', 'perfil'
        if nombre.startswith('panel') or nombre in ('nueva_pagina', 'subir_varias', 'editar_pagina', 'eliminar_pagina',
                                                     'qr_hoja', 'moderar_comentarios'):
            return 'espacio', 'paginas'
        return '', ''
    if app == 'chat':
        ver = request.GET.get('ver')
        if nombre == 'muro' and ver in ('mias', 'guardados'):
            return 'espacio', ver
        if nombre and nombre.startswith('muro'):
            return 'sala', 'muro'
        if nombre == 'colegas' and request.GET.get('tab') in ('colegas', 'solicitudes', 'buscar'):
            return 'sala', 'colegas'
        return 'sala', 'mensajes'
    if app in ('materiales',):
        if nombre and (nombre.startswith('juego') or nombre == 'logica_probar'):
            return 'planeacion', 'juegos'
        return 'planeacion', 'materiales'
    if app == 'puntoexacto':
        if nombre == 'crear':
            return 'evaluaciones', 'nuevo'
        if nombre and nombre.startswith('unid'):
            return 'evaluaciones', 'unidas'
        if nombre == 'lista' and request.GET.get('archivados') == '1':
            return 'evaluaciones', 'archivados'
        return 'evaluaciones', 'examenes'
    if app == 'concurso':
        # Mi camino al saber (pruebas tipo Icfes) es material para los estudiantes: va en Planeación.
        if nombre and nombre.startswith('camino'):
            return 'planeacion', 'icfes'
        return 'capacitaciones', ''
    if app == 'aula':
        if nombre and nombre.startswith('evento'):
            return 'sala', 'eventos'
        if nombre in _PLANEACION_AULA:
            return 'planeacion', _PLANEACION_AULA[nombre]
        return 'estudiantes', 'clases'
    return '', ''


# Menú lateral (barra izquierda fija que se puede encoger): accesos rápidos agrupados de cada espacio.
# (título del grupo, [(nombre, icono, destino, marca)]); marca=False: atajo de crear que nunca queda «activo».
LATERAL = {
    'inicio': [
        ('Accesos rápidos', [('Pizarra', 'fa-chalkboard', 'salon_digital:inicio', True),
                             ('Nuevo documento', 'fa-file-circle-plus', '/materiales/?ver=crear&plantilla=1', False),
                             ('Mis documentos', 'fa-folder-open', '/materiales/?ver=banco&abrir=1', True),
                             ('Mis clases', 'fa-chalkboard-user', 'aula:inicio', True),
                             ('Mis exámenes', 'fa-clipboard-check', 'puntoexacto:lista', True),
                             ('Pruebas tipo Icfes', 'fa-route', 'concurso:camino_simulacros', True),
                             ('Muro de la Sala', 'fa-newspaper', '/chat/colegas/muro/', True),
                             ('Capacitaciones', 'fa-graduation-cap', 'concurso:escoger', True)]),
    ],
    'planeacion': [
        ('Crear', [('Nuevo documento', 'fa-file-circle-plus', '/materiales/?ver=crear&plantilla=1', False),
                   ('Presentación', 'fa-person-chalkboard', '/materiales/presentaciones/?crear=1', False),
                   ('Juego', 'fa-gamepad', '/materiales/juegos/#crear', False),
                   ('Mapa u organizador', 'fa-diagram-project', 'materiales:mappo', True)]),
        ('Lo mío', [('Mis documentos', 'fa-folder-open', '/materiales/?ver=banco&abrir=1', True),
                    ('Mis presentaciones', 'fa-display', 'materiales:presentaciones', True),
                    ('Mis juegos', 'fa-puzzle-piece', 'materiales:juegos', True),
                    ('Rúbricas', 'fa-list-check', 'aula:instrumentos', True),
                    ('Banco de preguntas', 'fa-box-archive', 'aula:banco', True)]),
        ('Pruebas tipo Icfes', [('Simulacros tipo Icfes', 'fa-clipboard-list', 'concurso:camino_simulacros', True),
                                ('Practicar (Mi camino al saber)', 'fa-route', 'concurso:camino', True)]),
        ('Compartir', [('Compartido conmigo', 'fa-inbox', 'aula:compartidos', True),
                       ('Biblioteca comunitaria', 'fa-book-bookmark', 'materiales:biblioteca', True)]),
        ('Ajustes', [('Mi escala', 'fa-scale-balanced', 'aula:escala', True)]),
    ],
    'evaluaciones': [
        ('Evaluaciones', [('Nuevo examen', 'fa-plus', 'puntoexacto:crear', True),
                          ('Mis exámenes', 'fa-clipboard-check', 'puntoexacto:lista', True),
                          ('Archivados', 'fa-box-archive', '/puntoexacto/?archivados=1', True)]),
    ],
}


# Dibujo (salon_digital/static/salon_digital/iconos/<dibujo>.webp, copia pequeña del banco) y color de cada enlace del
# menú lateral. Uno que no esté aquí sale con su icono sencillo.
FICHAS = {
    'Pizarra': ('pro-pizarra', '#0369a1'),
    'Mis clases': ('esc-tablero', '#1e3a8a'),
    'Grupos, PIN y tarjetas QR': ('con-candado', '#0f766e'),
    'Muro': ('len-periodico', '#0369a1'),
    'Muro de la Sala': ('len-periodico', '#0369a1'),
    'Mis colegas': ('con-apreton-manos', '#15803d'),
    'Eventos y olimpiadas': ('dep-trofeo', '#7c3aed'),
    'Mensajes': ('len-globo-dialogo', '#be185d'),
    'Mi perfil': ('fil-buho', '#7c3aed'),
    'Mis páginas interactivas HTML': ('pla-interactiva', '#1e3a8a'),
    'Mis publicaciones': ('len-megafono', '#0f766e'),
    'Guardados': ('con-corazon-manos', '#0369a1'),
    'Mi cuenta y plan': ('tec-engranajes', '#334155'),
    'Nuevo documento': ('len-lapiz', '#1e3a8a'),
    'Mis documentos': ('con-carpeta', '#0369a1'),
    'Mis exámenes': ('pro-puntoexacto', '#0f766e'),
    'Nuevo examen': ('eva-nuevo-examen', '#1e3a8a'),
    'Archivados': ('con-archivador', '#334155'),
    'Pruebas tipo Icfes': ('pru-simulacro', '#b91c1c'),
    'Simulacros tipo Icfes': ('pru-simulacro', '#b91c1c'),
    'Practicar (Mi camino al saber)': ('pro-mi-camino', '#7c3aed'),
    'Capacitaciones': ('pro-capacitaciones', '#0f766e'),
    'Presentación': ('pro-diapositivas', '#c2410c'),
    'Mis presentaciones': ('pro-orbita', '#c2410c'),
    'Juego': ('pro-aula-arcade', '#15803d'),
    'Mis juegos': ('pro-juegos-logica', '#1e3a8a'),
    'Mapa u organizador': ('pro-mappo', '#7c3aed'),
    'Rúbricas': ('eva-rubrica', '#0f766e'),
    'Banco de preguntas': ('pla-banco', '#0369a1'),
    'Compartido conmigo': ('pla-compartir', '#be185d'),
    'Biblioteca comunitaria': ('pro-biblioteca', '#7c3aed'),
    'Mi escala': ('soc-balanza', '#1e3a8a'),
}


def _con_ficha(item):
    from django.templatetags.static import static
    if item['nombre'] not in FICHAS:
        return item
    dibujo, color = FICHAS[item['nombre']]
    return {**item, 'tema': {'color': color, 'dibujo': static(f'salon_digital/iconos/{dibujo}.webp')}}


# Pantallas de trabajo a lo ancho (editores): sin menú lateral, para no tapar sus barras.
SIN_LATERAL = {('materiales', 'editor'), ('materiales', 'presentacion_editor'), ('materiales', 'mappo_editor')}


def _activo(request, url):
    """¿El enlace lleva a la página que se está viendo? En «Mis materiales» cuenta la pestaña (?ver=banco)."""
    from urllib.parse import parse_qs, urlsplit
    partes = urlsplit(url)
    if partes.path != request.path:
        return False
    pide = parse_qs(partes.query)
    if 'ver' in pide:
        return request.GET.get('ver') == pide['ver'][0]     # sin ?ver la pestaña depende de si hay documentos: no se marca
    if 'archivados' in pide or request.GET.get('archivados'):
        return request.GET.get('archivados') == (pide.get('archivados') or [None])[0]
    return True


def _lateral(request, actual, secciones):
    """Grupos del menú lateral del espacio. Los espacios sin lista propia usan sus secciones (con los grupos, en Mis Estudiantes).
    Capacitaciones no lleva: el curso ya tiene su propia barra de unidades."""
    m = getattr(request, 'resolver_match', None)
    if actual == 'capacitaciones' or not actual or (m and (m.app_name, m.url_name) in SIN_LATERAL):
        return []
    if actual == 'estudiantes':
        # Los grupos van en su propio bloque: es el único sitio para cambiar de grupo (no hay franjas sobre la página)
        fijas = [x for x in secciones if 'codigo' not in x]
        grupos = [x for x in secciones if 'codigo' in x]
        nuevo = {**fijas.pop(), 'clase': 'nuevo'}
        fijas = [_con_ficha(x) for x in fijas]
        return [{'titulo': 'Accesos', 'items': fijas}, {'titulo': 'Mis grupos', 'items': grupos + [nuevo]}]
    if actual not in LATERAL:
        items = [_con_ficha({'nombre': x['nombre'], 'icono': x['icono'], 'url': x['url'], 'on': x['on']}) for x in secciones]
        return [{'titulo': dict((e[0], e[1]) for e in ESPACIOS).get(actual, ''), 'items': items}] if items else []
    grupos = []
    for titulo, lista in LATERAL[actual]:
        items = []
        for nombre, icono, destino, marca in lista:
            try:
                url = _url(destino)
            except NoReverseMatch:
                continue
            items.append(_con_ficha({'nombre': nombre, 'icono': icono, 'url': url, 'on': marca and _activo(request, url)}))
        if items:
            grupos.append({'titulo': titulo, 'items': items})
    return grupos


def _url(destino):
    return destino if destino.startswith('/') else reverse(destino)


def _menu(actual):
    """Los espacios del menú. Uno cuyo módulo no está instalado (p. ej. falta su línea en config/urls.py) no sale:
    así una configuración incompleta esconde el enlace en vez de tumbar todas las páginas."""
    menu = []
    for i, n, ic, u in ESPACIOS:
        try:
            menu.append({'id': i, 'nombre': n, 'icono': ic, 'url': _url(u), 'on': i == actual})
        except NoReverseMatch:
            continue
    return menu


def espacios(request):
    """Procesador de contexto: solo para los docentes de Mi Salón Virtual (sin colegio)."""
    user = getattr(request, 'user', None)
    if not (user and user.is_authenticated and getattr(request, 'colegio', None) is None):
        return {}
    try:
        if user.cuenta_salon is None:
            return {}
    except Exception:
        return {}
    actual, seccion = ubicar(request)
    secciones = []
    for n, ic, u, k in SECCIONES.get(actual, []):
        try:
            secciones.append({'nombre': n, 'icono': ic, 'url': _url(u), 'on': k == seccion})
        except NoReverseMatch:
            continue
    extra = {}
    if actual == 'estudiantes':
        # Cambio rápido de grupo en el menú lateral: cada grupo activo (el del aula abierta, marcado)
        m = request.resolver_match
        aula_pk = m.kwargs.get('pk') if m and m.app_name == 'aula' else None
        grupo_abierto = None
        from aula.models import Aula
        if aula_pk:
            grupo_abierto = Aula.objects.filter(pk=aula_pk).values_list('grupo_id', flat=True).first()
        # Cada grupo lleva el dibujo y el color de su tarjeta (si aún no tiene aula, los que le tocarían)
        grupos = [{'nombre': g.nombre, 'codigo': g.codigo, 'icono': 'fa-users', 'tema': (getattr(g, 'aula', None) or Aula(grupo=g)).tema,
                   'url': reverse('aula:por_grupo', args=[g.pk]), 'on': g.pk == grupo_abierto}
                  for g in user.cuenta_salon.grupos.filter(activo=True).select_related('aula').order_by('nombre')[:12]]
        if grupo_abierto:
            secciones[0]['on'] = False
            extra['en_aula'] = True     # dentro de un aula: pestañas y encabezado con el estilo del salón
        secciones = secciones[:1] + grupos + secciones[1:] + [{'nombre': 'Nuevo grupo', 'icono': 'fa-plus', 'url': reverse('salon_digital:nuevo_grupo'), 'on': False}]
    return {
        'espacio_actual': actual,
        'espacios_menu': _menu(actual),
        'secciones_menu': secciones,
        'lateral_menu': _lateral(request, actual, secciones),
        **extra,
    }
