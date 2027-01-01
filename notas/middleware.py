# notas/middleware.py
import logging

from .models import Colegio

logger = logging.getLogger('mcolegio.colegio')

class ColegioMiddleware:
    """
    Middleware que identifica el colegio activo basándose en el subdominio.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # --- ¡ESTA ES LA CORRECCIÓN CLAVE! ---
        # Ahora solo ignoramos el panel de SUPER-ADMIN, permitiendo que
        # nuestras vistas personalizadas en /admin/ funcionen correctamente.
        if request.path.startswith('/super-admin/'):
            request.colegio = None
            return self.get_response(request)

        host = request.get_host().split(':')[0].lower()
        
        # Define tu dominio principal.
        # Asegúrate de que este dominio coincida con el tuyo en producción.
        main_domain = 'mcolegio.com.co'
        
        request.colegio = None
        
        try:
            # Lógica para producción (ej: colegio-x.mcolegio.com.co)
            if host.endswith(main_domain) and host != main_domain and host != f'www.{main_domain}':
                # Extrae el 'slug' del subdominio.
                slug = host.replace(f'.{main_domain}', '')
                request.colegio = Colegio.objects.get(slug=slug)
            
            # Lógica para desarrollo en localhost (ej: colegio-bilingue-san-sebastian.localhost)
            elif host.endswith('.localhost'):
                slug = host.split('.')[0]
                request.colegio = Colegio.objects.get(slug=slug)

        except Colegio.DoesNotExist:
            # Subdominio sin colegio con ese slug en la base: la página sale
            # como la portada general. Se deja rastro, porque eso es justo lo
            # que se ve cuando «no me deja entrar a un colegio».
            logger.warning('No hay colegio con el subdominio de %s (¿slug mal escrito o base '
                           'distinta?). La página se muestra sin colegio.', host)
        except Exception:
            # Cualquier otro error (base caída, migración pendiente…) tampoco
            # tumba el sitio, pero ya no se pierde: queda en el log con todo
            # el detalle para poder arreglarlo.
            logger.exception('Error identificando el colegio para %s', host)
        
        # ¿Administra el usuario ESTE colegio? Se calcula una vez y queda en
        # request.user, así cualquier vista o plantilla lo consulta sin repetir
        # la búsqueda (ver notas/permisos.py).
        try:
            usuario = getattr(request, 'user', None)
            if usuario is not None and usuario.is_authenticated:
                from .permisos import es_admin_colegio
                usuario.es_admin_colegio = es_admin_colegio(usuario, request.colegio)
        except Exception:
            logger.exception('Error calculando si el usuario administra %s', host)

        # Módulo apagado para este colegio: su dirección muestra un aviso.
        try:
            from .modulos import modulo_de_ruta, esta_activo, MODULOS
            codigo = modulo_de_ruta(request.path) if request.colegio else None
            if codigo and not esta_activo(request.colegio, codigo):
                from django.shortcuts import render
                return render(request, 'notas/modulo_inactivo.html',
                              {'colegio': request.colegio, 'modulo': MODULOS[codigo][0]}, status=403)
        except Exception:
            logger.exception('Error revisando los módulos de %s', host)

        # Plazos de periodos con cierre programado que ya vencieron.
        try:
            from .plazos import aplicar_si_toca
            aplicar_si_toca(request.colegio)
        except Exception:
            logger.exception('Error cerrando plazos programados de %s', host)

        # Los dibujos de la página salen en el estilo de íconos de quien la pide.
        from salon_digital import temas_iconos
        ficha = temas_iconos.empezar(request)
        try:
            return self.get_response(request)
        finally:
            temas_iconos.terminar(ficha)


class AnoLectivoMiddleware:
    """Año en consulta (menú de años). Si el usuario escogió un año pasado, durante la petición la carga
    académica es la de ese año (notas/anos.py) y no se deja guardar nada: los años pasados son solo
    para consultar. Las rutas que no son del año (salir, chat, mensajes, notificaciones) siguen libres."""
    LIBRES = ('/ano-lectivo/', '/logout/', '/login', '/chat/', '/mensajeria/', '/notificaciones/', '/super-admin/',
              '/i18n/', '/accounts/')

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        from .anos import clave_sesion, en_ano, ano_vigente
        request.ano_consulta = None
        colegio = getattr(request, 'colegio', None)
        usuario = getattr(request, 'user', None)
        if colegio is None or usuario is None or not usuario.is_authenticated or not hasattr(request, 'session'):
            return self.get_response(request)
        clave = clave_sesion(colegio)
        ano = request.session.get(clave)
        if ano:
            try:
                ano = int(ano)
            except (TypeError, ValueError):
                ano = None
            if not ano or ano >= ano_vigente(colegio):
                request.session.pop(clave, None)
                ano = None
        if not ano:
            return self.get_response(request)
        request.ano_consulta = ano
        if request.method not in ('GET', 'HEAD', 'OPTIONS') and not request.path.startswith(self.LIBRES):
            texto = (f'Está viendo el año {ano}, que es solo para consultar. '
                     f'Vuelva a {ano_vigente(colegio)} en el menú de años para hacer cambios.')
            pide_json = ('application/json' in request.headers.get('Accept', '')
                         or request.headers.get('X-Requested-With') == 'XMLHttpRequest')
            if pide_json:
                from django.http import JsonResponse
                return JsonResponse({'ok': False, 'error': texto}, status=403)
            from django.contrib import messages
            from django.shortcuts import redirect
            from django.utils.http import url_has_allowed_host_and_scheme
            messages.warning(request, texto)
            volver = request.headers.get('Referer') or '/'
            if not url_has_allowed_host_and_scheme(volver, allowed_hosts={request.get_host()}):
                volver = '/'
            return redirect(volver)
        with en_ano(ano):
            return self.get_response(request)
