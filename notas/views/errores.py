"""Página para cuando el navegador manda un formulario que Django no acepta (error 403 de CSRF)."""
import logging

from django.shortcuts import render

logger = logging.getLogger('mcolegio.csrf')


def csrf_fallo(request, reason=''):
    # El motivo queda en el registro del servidor: «Origin checking failed» casi siempre es que falta
    # la dirección en CSRF_TRUSTED_ORIGINS; «CSRF token missing/incorrect», que la página quedó vieja.
    logger.warning('Formulario rechazado (CSRF) en %s%s: %s · Origin=%s', request.get_host(), request.path, reason,
                   request.META.get('HTTP_ORIGIN', '-'))
    return render(request, 'errores/csrf.html', {'volver': request.path, 'motivo': reason}, status=403)
