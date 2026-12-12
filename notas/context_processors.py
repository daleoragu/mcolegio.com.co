# notas/context_processors.py
from .models import Notificacion

def contador_notificaciones(request):
    """
    Devuelve la cantidad de notificaciones no leídas para el usuario autenticado.
    Se incluye en el contexto de todas las plantillas que extienden base.html.
    """
    if request.user.is_authenticated:
        no_leidas = Notificacion.objects.filter(destinatario=request.user, leido=False).count()
    else:
        no_leidas = 0
    return {'contador_notificaciones_no_leidas': no_leidas}

def notificaciones_destacadas(request):
    """
    Devuelve las notificaciones más importantes no leídas para el usuario.
    """
    if request.user.is_authenticated:
        return {
            'notificaciones_destacadas': Notificacion.objects.filter(destinatario=request.user, leido=False, tipo__in=['OBSERVADOR', 'RENDIMIENTO'])[:1]
        }
    return {'notificaciones_destacadas': []}

def colegio_context(request):
    """
    Pone el objeto del colegio actual en el contexto de todas las plantillas.
    
    Utiliza el atributo 'colegio' que es establecido en el request por el 
    ColegioMiddleware, asegurando que la información del colegio esté siempre
    disponible de forma global.
    """
    # getattr es una forma segura de obtener el atributo, devolviendo None si no existe.
    colegio = getattr(request, 'colegio', None)
    from .modulos import activos
    # «mods»: los módulos activos del colegio, para mostrar u ocultar menús
    # ({% if 'circulares' in mods %}). Ver notas/modulos.py.
    from .colores import iconos_topbar
    return {'colegio': colegio, 'mods': activos(colegio), 'color_iconos_topbar': iconos_topbar(colegio)}


def familia_context(request):
    """Los hermanos del estudiante que tiene la sesión abierta, para cambiar de hijo con un toque."""
    user = getattr(request, 'user', None)
    if user is None or not user.is_authenticated:
        return {}
    try:
        est = user.estudiante
    except Exception:
        return {}
    if not est.familia_id:
        return {'familia_hermanos': []}
    from .familia import hermanos
    return {'familia_hermanos': list(hermanos(est))}


def anos_context(request):
    """Menú de años (solo administración y docentes)."""
    colegio = getattr(request, 'colegio', None)
    user = getattr(request, 'user', None)
    if colegio is None or user is None or not user.is_authenticated:
        return {}
    from .anos import ano_vigente, anos_del_colegio
    from .views.anos_views import puede_cambiar_ano
    datos = {'ano_vigente': ano_vigente(colegio), 'ano_consulta': getattr(request, 'ano_consulta', None)}
    try:
        if puede_cambiar_ano(user):
            datos['anos_menu'] = anos_del_colegio(colegio)
    except Exception:
        pass
    try:
        # ¿Mostrar «Valoración de preescolar»? A quien dicta en preescolar (o administra un colegio con preescolar).
        from .models import AsignacionDocente, Curso
        from .permisos import es_admin
        if es_admin(request):
            datos['tiene_preescolar'] = Curso.objects.filter(colegio=colegio, nivel='PRE').exists()
        else:
            datos['tiene_preescolar'] = AsignacionDocente.objects.filter(
                colegio=colegio, docente__user=user, curso__nivel='PRE').exists()
    except Exception:
        pass
    return datos
