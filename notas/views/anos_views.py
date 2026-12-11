# notas/views/anos_views.py
"""Menú de años (ir a consultar un año pasado) y «Años lectivos» (abrir el año nuevo)."""
from django.contrib import messages
from django.http import HttpResponseForbidden, HttpResponseNotFound
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .. import anos
from ..permisos import admin_requerido, es_admin_usuario, es_docente_usuario


def puede_cambiar_ano(user):
    return user.is_authenticated and (getattr(user, 'es_admin_colegio', False) or es_admin_usuario(user)
                                      or es_docente_usuario(user))


@require_POST
def cambiar_ano(request):
    colegio = getattr(request, 'colegio', None)
    if colegio is None:
        return HttpResponseNotFound('<h1>Colegio no configurado</h1>')
    if not puede_cambiar_ano(request.user):
        return HttpResponseForbidden('Solo administración y docentes.')
    try:
        ano = int(request.POST.get('ano') or 0)
    except ValueError:
        ano = 0
    clave = anos.clave_sesion(colegio)
    vigente = anos.ano_vigente(colegio)
    if ano == vigente or ano not in anos.anos_del_colegio(colegio):
        request.session.pop(clave, None)
        messages.info(request, f'Está en el año {vigente}.')
    else:
        request.session[clave] = ano
        messages.info(request, f'Está viendo el año {ano} (solo consulta).')
    volver = request.POST.get('volver') or request.headers.get('Referer') or '/'
    if not url_has_allowed_host_and_scheme(volver, allowed_hosts={request.get_host()}):
        volver = '/'
    return redirect(volver)


@admin_requerido
def anos_lectivos(request):
    colegio = getattr(request, 'colegio', None)
    if colegio is None:
        return HttpResponseNotFound('<h1>Colegio no configurado</h1>')
    if request.method == 'POST':
        accion = request.POST.get('accion')
        if accion == 'abrir':
            r = anos.resumen_apertura(colegio)
            if request.POST.get('confirmar') != str(r['nuevo']):
                messages.error(request, f'Escriba {r["nuevo"]} para confirmar.')
                return redirect('notas:anos_lectivos')
            hecho = anos.abrir_ano(colegio, periodos='periodos' in request.POST, carga='carga' in request.POST,
                                   indicadores='indicadores' in request.POST)
            request.session.pop(anos.clave_sesion(colegio), None)
            messages.success(request, f'Año {hecho["ano"]} abierto: {hecho["periodos"]} periodo(s), '
                                      f'{hecho["carga"]} asignación(es) y {hecho["indicadores"]} indicador(es) '
                                      f'copiados. {r["ano"]} queda guardado para consultar.')
        elif accion == 'deshacer':
            try:
                ano = anos.deshacer_apertura(colegio)
                request.session.pop(anos.clave_sesion(colegio), None)
                messages.success(request, f'Se deshizo la apertura: el año vigente vuelve a ser {ano}.')
            except ValueError as e:
                messages.error(request, f'No se puede deshacer: {e}')
        return redirect('notas:anos_lectivos')
    from ..models import AsignacionDocente, Calificacion, PeriodoAcademico
    filas = []
    for a in anos.anos_del_colegio(colegio):
        filas.append({
            'ano': a, 'vigente': a == anos.ano_vigente(colegio),
            'periodos': PeriodoAcademico.objects.filter(colegio=colegio, ano_lectivo=a).count(),
            'carga': AsignacionDocente.todas.filter(colegio=colegio, ano_lectivo=a).count(),
            'notas': Calificacion.objects.filter(colegio=colegio, periodo__ano_lectivo=a).count(),
        })
    deshacer, motivo = anos.puede_deshacer(colegio)
    return render(request, 'notas/admin_tools/anos_lectivos.html', {
        'colegio': colegio, 'filas': filas, 'resumen': anos.resumen_apertura(colegio),
        'puede_deshacer': deshacer, 'motivo_deshacer': motivo, 'page_title': 'Años lectivos'})
