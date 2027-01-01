"""Página «Estilo de los íconos»: cada persona escoge el suyo; quien administra el colegio deja el de inicio."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from . import dibujos, temas_iconos as T
from .models import EstiloIconos


def _volver(request):
    destino = request.POST.get('volver') or request.GET.get('volver') or ''
    return destino if url_has_allowed_host_and_scheme(destino, {request.get_host()}, request.is_secure()) else ''


@login_required
def estilo_iconos(request):
    from notas.permisos import es_admin_colegio
    colegio = getattr(request, 'colegio', None)
    administra = colegio is not None and es_admin_colegio(request.user, colegio)
    volver = _volver(request)
    if request.method == 'POST':
        tema = request.POST.get('tema', '')
        if tema == '' and colegio is not None:                 # volver al que tiene el colegio
            EstiloIconos.objects.filter(usuario=request.user).delete()
            messages.success(request, 'Listo: ahora ve los íconos con el estilo del colegio.')
        elif T.disponible(tema):
            if administra and request.POST.get('todos'):
                EstiloIconos.objects.update_or_create(colegio=colegio, defaults={'tema': tema})
            EstiloIconos.objects.update_or_create(usuario=request.user, defaults={'tema': tema})
            nombre = T.TEMAS[tema][0]
            messages.success(request, f'Estilo «{nombre}» guardado para usted y como estilo inicial del colegio.'
                             if administra and request.POST.get('todos') else f'Estilo «{nombre}» guardado.')
        else:
            messages.error(request, 'Ese estilo no está disponible.')
        from django.urls import reverse
        from urllib.parse import urlencode
        return redirect(reverse('notas:estilo_iconos') + (f'?{urlencode({"volver": volver})}' if volver else ''))
    suyo, del_colegio = T.elegido(request.user, colegio)
    en_uso = T.de_la_peticion(request)
    opciones = [{'clave': t, 'nombre': T.TEMAS[t][0], 'descripcion': T.TEMAS[t][1], 'lleno': t in T.LLENOS, 'en_uso': t == en_uso,
                 'del_colegio': t == (del_colegio or T.CLASICO) and colegio is not None,
                 'muestra': [dibujos.url(c, t) for c in T.MUESTRA]} for t in T.disponibles()]
    return render(request, 'salon_digital/estilo_iconos.html', {
        'opciones': opciones, 'administra': administra, 'propio': bool(suyo) and colegio is not None, 'volver': volver,
        'color_colegio': T.color_institucional(colegio),
        'base': 'notas/base.html' if colegio is not None else 'aula/base_salon.html'})
