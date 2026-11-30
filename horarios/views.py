import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse, HttpResponseForbidden, HttpResponseNotFound
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from notas.models import Curso, Docente
from notas.modulos import esta_activo
from notas.permisos import admin_requerido, es_admin

from . import ciclo, cuadricula, intensidad, intercambio, logica, nucleo, reemplazos
from .models import (CICLO_MAX, DIAS, DIAS_CICLO, DIAS_SEMANA, AplicacionEscritorio, ConfiguracionHorario,
                     DiaSinClase, Disponibilidad, Franja, Horario, Jornada, Reemplazo, Sesion)


def _premium(request):
    return esta_activo(request.colegio, 'generador_horarios')


# ---------------------------------------------------------------------------
# Panel
# ---------------------------------------------------------------------------
@admin_requerido
def panel(request):
    colegio = request.colegio
    if not colegio:
        return HttpResponseNotFound('<h1>Colegio no configurado</h1>')
    jornadas = list(Jornada.objects.filter(colegio=colegio).prefetch_related('franjas', 'cursos'))
    en_jornada = {c.id for j in jornadas for c in j.cursos.all()}
    sin_jornada = Curso.objects.filter(colegio=colegio).exclude(id__in=en_jornada).order_by('orden')
    horarios = Horario.objects.filter(colegio=colegio).exclude(estado='ARCHIVADO')
    return render(request, 'horarios/panel.html', {
        'colegio': colegio, 'jornadas': jornadas, 'sin_jornada': sin_jornada, 'horarios': horarios,
        'archivados': Horario.objects.filter(colegio=colegio, estado='ARCHIVADO')[:10],
        'premium': _premium(request), 'app': AplicacionEscritorio.objects.first()})


def _hora(txt):
    try:
        return datetime.datetime.strptime((txt or '').strip(), '%H:%M').time()
    except ValueError:
        return None


@admin_requerido
def jornadas(request, pk=None):
    colegio = request.colegio
    jornada = get_object_or_404(Jornada, pk=pk, colegio=colegio) if pk else None
    cursos = Curso.objects.filter(colegio=colegio).order_by('orden')
    otras = {c.id: j.nombre for j in Jornada.objects.filter(colegio=colegio).exclude(pk=pk or 0)
             for c in j.cursos.all()}
    if request.method == 'POST':
        accion = request.POST.get('accion')
        if accion == 'eliminar' and jornada:
            jornada.delete()
            messages.success(request, 'Jornada eliminada.')
            return redirect('horarios:panel')
        nombre = (request.POST.get('nombre') or '').strip() or 'Jornada'
        if request.POST.get('tipo_dias') == 'ciclo':
            try:
                n = max(2, min(CICLO_MAX, int(request.POST.get('n_ciclo') or 5)))
            except ValueError:
                n = 5
            dias = [100 + k for k in range(1, n + 1)]
        else:
            dias = sorted(int(d) for d in request.POST.getlist('dias') if d.isdigit() and 1 <= int(d) <= 6) or [1, 2, 3, 4, 5]
        if jornada is not None and jornada.dias != dias and Sesion.objects.filter(franja__jornada=jornada).exclude(
                dia__in=dias).exists():
            messages.warning(request, 'Ojo: hay horarios con clases en días que ya no tiene esta jornada; '
                                      'vuelva a generarlos o importarlos.')
        if jornada is None:
            jornada = Jornada.objects.create(colegio=colegio, nombre=nombre, dias=dias,
                                             orden=Jornada.objects.filter(colegio=colegio).count())
        else:
            jornada.nombre, jornada.dias = nombre, dias
            jornada.save()
        elegidos = [int(c) for c in request.POST.getlist('cursos') if c.isdigit()]
        jornada.cursos.set(cursos.filter(id__in=elegidos).exclude(id__in=otras.keys()))
        if accion == 'generar_franjas':
            ini = _hora(request.POST.get('g_inicio'))
            try:
                dur = int(request.POST.get('g_duracion') or 55)
                n = int(request.POST.get('g_clases') or 6)
                tras = [int(x) for x in (request.POST.get('g_descanso_tras') or '').replace(' ', '').split(',') if x.isdigit()]
                dur_desc = int(request.POST.get('g_descanso_min') or 30)
            except ValueError:
                ini = None
            if not ini or not (1 <= n <= 14) or not (20 <= dur <= 120):
                messages.error(request, 'Revise la hora de inicio, la duración y el número de clases.')
            else:
                if Sesion.objects.filter(franja__jornada=jornada).exists():
                    messages.error(request, 'Esta jornada ya tiene horarios con clases: cambie las horas una por una.')
                    return redirect('horarios:jornada', jornada.pk)
                jornada.franjas.all().delete()
                t = datetime.datetime.combine(datetime.date.today(), ini)
                orden = 0
                for k in range(1, n + 1):
                    Franja.objects.create(jornada=jornada, orden=orden, inicio=t.time(),
                                          fin=(t + datetime.timedelta(minutes=dur)).time(), etiqueta=f'{k}.ª hora')
                    t += datetime.timedelta(minutes=dur)
                    orden += 1
                    if k in tras and k < n:
                        Franja.objects.create(jornada=jornada, orden=orden, inicio=t.time(),
                                              fin=(t + datetime.timedelta(minutes=dur_desc)).time(), descanso=True,
                                              etiqueta='Descanso')
                        t += datetime.timedelta(minutes=dur_desc)
                        orden += 1
                messages.success(request, 'Horas de clase creadas.')
            return redirect('horarios:jornada', jornada.pk)
        # Editar franjas una por una
        for f in jornada.franjas.all():
            if request.POST.get(f'borrar_{f.id}'):
                if Sesion.objects.filter(franja=f).exists():
                    messages.error(request, f'La hora {f} tiene clases en algún horario: no se puede quitar.')
                    continue
                f.delete()
                continue
            i, fi = _hora(request.POST.get(f'ini_{f.id}')), _hora(request.POST.get(f'fin_{f.id}'))
            if i and fi and i < fi:
                f.inicio, f.fin = i, fi
                f.descanso = bool(request.POST.get(f'desc_{f.id}'))
                f.etiqueta = (request.POST.get(f'etq_{f.id}') or '')[:30]
                f.save()
        i, fi = _hora(request.POST.get('nueva_ini')), _hora(request.POST.get('nueva_fin'))
        if i and fi and i < fi:
            Franja.objects.create(jornada=jornada, inicio=i, fin=fi, descanso=bool(request.POST.get('nueva_desc')),
                                  etiqueta=(request.POST.get('nueva_etq') or '')[:30],
                                  orden=jornada.franjas.count())
        for k, f in enumerate(sorted(jornada.franjas.all(), key=lambda x: x.inicio)):
            if f.orden != k:
                f.orden = k
                f.save(update_fields=['orden'])
        messages.success(request, 'Jornada guardada.')
        return redirect('horarios:jornada', jornada.pk)
    return render(request, 'horarios/jornada.html', {
        'colegio': colegio, 'jornada': jornada, 'cursos': cursos, 'otras': otras, 'dias_todos': DIAS_SEMANA,
        'por_ciclo': bool(jornada and jornada.por_ciclo), 'n_ciclo': jornada.dias_ciclo if jornada and jornada.por_ciclo else 5,
        'elegidos': {c.id for c in jornada.cursos.all()} if jornada else set(),
        'dias': jornada.dias if jornada else [1, 2, 3, 4, 5],
        'franjas': sorted(jornada.franjas.all(), key=lambda x: (x.orden, x.inicio)) if jornada else []})


# ---------------------------------------------------------------------------
# Generador (Premium): exportar datos, descargar la app, importar resultado
# ---------------------------------------------------------------------------
@admin_requerido
def exportar_datos(request):
    if not _premium(request):
        return HttpResponseForbidden('El generador de horarios es del plan Premium.')
    if not Jornada.objects.filter(colegio=request.colegio, cursos__isnull=False).exists():
        messages.error(request, 'Primero cree las jornadas, sus horas de clase y asígneles los cursos.')
        return redirect('horarios:panel')
    sin_docente = request.GET.get('sin_docente', '1') != '0'
    subir = {'url': request.build_absolute_uri(reverse('horarios:subir_desde_app')),
             'token': intercambio.llave_subida(request.colegio, request.user)}
    r = HttpResponse(intercambio.archivo_datos(request.colegio, sin_docente=sin_docente, subir=subir),
                     content_type='application/json')
    r['Content-Disposition'] = f'attachment; filename="datos_horario_{request.colegio.slug}_{timezone.localdate():%Y%m%d}.mch"'
    return r


@admin_requerido
def descargar_app(request):
    if not _premium(request):
        return HttpResponseForbidden('El generador de horarios es del plan Premium.')
    app = AplicacionEscritorio.objects.first()
    if not app:
        messages.info(request, 'La aplicación todavía no está disponible para descargar.')
        return redirect('horarios:panel')
    return redirect(app.archivo.url)


@login_required
def subir_app(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden('Solo el dueño de la plataforma.')
    if request.method == 'POST' and request.FILES.get('archivo'):
        AplicacionEscritorio.objects.create(archivo=request.FILES['archivo'],
                                            version=(request.POST.get('version') or '1.0')[:20],
                                            notas=(request.POST.get('notas') or '')[:250])
        messages.success(request, 'Aplicación subida: los colegios Premium ya la pueden descargar.')
        return redirect('horarios:subir_app')
    return render(request, 'horarios/subir_app.html', {'colegio': request.colegio,
                                                         'apps': AplicacionEscritorio.objects.all()[:10]})


@admin_requerido
@require_POST
def importar(request):
    archivo = request.FILES.get('archivo')
    if not archivo:
        messages.error(request, 'Escoja el archivo.')
        return redirect('horarios:panel')
    nombre = (archivo.name or '').lower()
    try:
        if nombre.endswith('.mchr') or nombre.endswith('.json'):
            if not _premium(request):
                return HttpResponseForbidden('El generador de horarios es del plan Premium.')
            h, avisos = intercambio.importar_resultado(archivo, request.colegio)
        elif nombre.endswith('.xlsx'):
            h, avisos = intercambio.importar_excel(archivo, request.colegio)
        else:
            raise nucleo.ArchivoInvalido('Suba el archivo del generador (.mchr) o un Excel (.xlsx).')
    except nucleo.ArchivoInvalido as e:
        messages.error(request, str(e))
        return redirect('horarios:panel')
    for a in avisos[:10]:
        messages.warning(request, a)
    choques = h.informe.get('choques', [])
    if choques:
        messages.warning(request, f'Se importó con {len(choques)} choque(s): revíselos antes de publicar.')
    else:
        messages.success(request, 'Horario importado sin choques. Revíselo y publíquelo.')
    return redirect('horarios:detalle', h.pk)


@csrf_exempt
@require_POST
def subir_desde_app(request):
    """La app de escritorio sube el horario (.mchr) con un botón. Sin sesión: la autoriza la llave firmada
    que va en el archivo de datos (colegio + administrador que lo exportó). Queda como borrador para revisar."""
    from django.contrib.auth import get_user_model
    from django.http import JsonResponse

    from notas.models import Colegio
    from notas.permisos import es_admin_colegio

    def no(texto, codigo=403):
        return JsonResponse({'ok': False, 'error': texto}, status=codigo)
    cabecera = request.headers.get('Authorization') or ''
    datos = intercambio.leer_llave(cabecera[6:].strip() if cabecera.startswith('Token ') else '')
    if not datos:
        return no('La llave para subir no sirve o ya venció. Descargue otra vez los datos desde la plataforma.')
    colegio = Colegio.objects.filter(pk=datos.get('c')).first()
    user = get_user_model().objects.filter(pk=datos.get('u'), is_active=True).first()
    if not colegio or (request.colegio and request.colegio.pk != colegio.pk):
        return no('Esta llave es de otro colegio.')
    if not es_admin_colegio(user, colegio):
        return no('Quien descargó los datos ya no administra el colegio.')
    if not esta_activo(colegio, 'generador_horarios'):
        return no('El generador de horarios es del plan Premium.')
    if len(request.body) > 20 * 1024 * 1024:
        return no('El archivo es demasiado grande.', 413)
    import io
    try:
        h, avisos = intercambio.importar_resultado(io.BytesIO(request.body), colegio)
    except nucleo.ArchivoInvalido as e:
        return no(str(e), 400)
    return JsonResponse({'ok': True, 'url': request.build_absolute_uri(reverse('horarios:detalle', args=[h.pk])),
                         'avisos': avisos[:10], 'choques': len(h.informe.get('choques', []))})


# ---------------------------------------------------------------------------
# Horario por días de ciclo (Día 1, Día 2…): qué día le toca a cada fecha
# ---------------------------------------------------------------------------
@admin_requerido
def ciclo_vista(request):
    colegio = request.colegio
    conf, _ = ConfiguracionHorario.objects.get_or_create(colegio=colegio)
    hoy = timezone.localdate()
    if request.method == 'POST':
        accion = request.POST.get('accion')
        if accion == 'config':
            try:
                conf.ciclo_inicio = datetime.datetime.strptime(request.POST.get('inicio') or '', '%Y-%m-%d').date()
            except ValueError:
                conf.ciclo_inicio = None
            conf.ciclo_dias_semana = sorted(int(d) for d in request.POST.getlist('semana') if d.isdigit()
                                            and 1 <= int(d) <= 6) or [1, 2, 3, 4, 5]
            conf.save()
            messages.success(request, 'Ciclo guardado.')
        elif accion in ('sin_clase', 'hoy'):
            try:
                f = hoy if accion == 'hoy' else datetime.datetime.strptime(request.POST.get('fecha') or '', '%Y-%m-%d').date()
                DiaSinClase.objects.update_or_create(colegio=colegio, fecha=f, defaults={
                    'motivo': (request.POST.get('motivo') or '').strip()[:120] or 'Sin clase'})
                messages.success(request, f'El {f:%d/%m/%Y} queda sin clase: el ciclo se corre al día siguiente.')
            except ValueError:
                messages.error(request, 'Escoja la fecha.')
        elif accion == 'quitar':
            DiaSinClase.objects.filter(colegio=colegio, pk=request.POST.get('id')).delete()
            messages.success(request, 'Día quitado: el ciclo vuelve a contarlo.')
        return redirect('horarios:ciclo')
    n = ciclo.largo_ciclo(colegio)
    return render(request, 'horarios/ciclo.html', {
        'colegio': colegio, 'conf': conf, 'n': n, 'hoy': hoy, 'hoy_dia': ciclo.dia_del_ciclo(colegio, hoy, n) if n else None,
        'proximos': ciclo.proximos(colegio, hoy, 20), 'semana': DIAS_SEMANA,
        'sin_clase': DiaSinClase.objects.filter(colegio=colegio, fecha__gte=hoy - datetime.timedelta(days=60))})


# ---------------------------------------------------------------------------
# Intensidad horaria por grado (para «empatar» y para armar sin docente)
# ---------------------------------------------------------------------------
@admin_requerido
def intensidad_vista(request):
    from notas.models import Materia
    colegio = request.colegio
    if request.method == 'POST':
        if request.POST.get('accion') == 'agregar':
            try:
                g = request.POST.get('grado')
                grado = int(g) if g not in (None, '', 'None') else None
                n = intensidad.agregar_materia(colegio, grado, int(request.POST.get('materia') or 0),
                                               int(request.POST.get('horas') or 0))
                messages.success(request, f'Materia agregada a {n} curso(s) del grado (sin docente).')
            except ValueError:
                messages.error(request, 'Revise la materia y las horas.')
        else:
            n = intensidad.guardar(colegio, request.POST)
            messages.success(request, f'Intensidad horaria guardada ({n} cambio{"s" if n != 1 else ""}).')
        return redirect(f"{reverse('horarios:intensidad')}#{request.POST.get('ancla') or ''}")
    grados, carga = intensidad.tabla(colegio)
    docentes = sorted(((d, carga.get(d.id, 0)) for d in Docente.objects.filter(colegio=colegio, user__is_active=True)
                       .select_related('user') if carga.get(d.id)), key=lambda x: -x[1])
    return render(request, 'horarios/intensidad.html', {
        'colegio': colegio, 'grados': grados, 'docentes': docentes,
        'materias': Materia.objects.filter(colegio=colegio).order_by('nombre'),
        'hay_jornadas': Jornada.objects.filter(colegio=colegio).exists()})


# ---------------------------------------------------------------------------
# Un horario
# ---------------------------------------------------------------------------
@admin_requerido
def detalle(request, pk):
    h = get_object_or_404(Horario, pk=pk, colegio=request.colegio)
    amarradas = logica.vincular(h)
    if amarradas:
        messages.info(request, f'{amarradas} clase(s) que estaban sin docente ya quedaron con su docente.')
    todas = list(cuadricula.sesiones(h))
    cursos = sorted({s.curso for s in todas}, key=lambda c: c.orden)
    docentes = sorted({s.asignacion.docente for s in todas if s.asignacion_id and s.asignacion.docente_id},
                      key=lambda d: (d.user.last_name, d.user.first_name))
    sin_docente = sorted({(s.curso.nombre, s.nombre_materia) for s in todas if not s.asignacion_id})
    ver = request.GET.get('ver') or 'curso'
    elegido = request.GET.get('id')
    tablas = []
    if ver == 'docente' and docentes:
        doc = next((d for d in docentes if str(d.id) == elegido), docentes[0])
        tablas = cuadricula.de_docente(h, doc, todas)
        elegido = doc.id
    elif cursos:
        cur = next((c for c in cursos if str(c.id) == elegido), cursos[0])
        t = cuadricula.de_curso(h, cur, todas)
        tablas = [t] if t else []
        elegido = cur.id
    actual = nucleo.Datos(intercambio.datos_del_colegio(request.colegio, con_firma=False))
    planes = intercambio.mapa_planes(request.colegio)
    claves = [intercambio.clave_sesion(s, planes) for s in todas]
    choques = nucleo.revisar(actual, [{'asignacion': k, 'dia': s.dia, 'franja': s.franja_id} for k, s in zip(claves, todas)],
                             juntos=(h.informe or {}).get('multigrado'))
    faltan = nucleo.horas_faltantes(actual, [{'asignacion': k} for k in claves])
    return render(request, 'horarios/detalle.html', {
        'colegio': request.colegio, 'h': h, 'tablas': tablas, 'cursos': cursos, 'docentes': docentes, 'ver': ver,
        'elegido': elegido, 'choques': choques, 'n_sesiones': len(todas), 'sin_docente': sin_docente,
        'faltan': [(actual.nombre_materia(a['materia']), actual.nombre_curso(a['curso']), n) for a, n in faltan][:40],
        'n_faltan': len(faltan)})


@admin_requerido
@require_POST
def accion(request, pk):
    h = get_object_or_404(Horario, pk=pk, colegio=request.colegio)
    que = request.POST.get('que')
    if que == 'publicar':
        logica.vincular(h)
        todas = list(cuadricula.sesiones(h))
        actual = nucleo.Datos(intercambio.datos_del_colegio(request.colegio, con_firma=False))
        planes = intercambio.mapa_planes(request.colegio)
        choques = nucleo.revisar(actual, [{'asignacion': intercambio.clave_sesion(s, planes), 'dia': s.dia,
                                           'franja': s.franja_id} for s in todas], juntos=(h.informe or {}).get('multigrado'))
        if choques:
            messages.error(request, 'No se puede publicar un horario con choques. Corríjalos en el generador y vuelva a importarlo.')
            return redirect('horarios:detalle', h.pk)
        n = logica.publicar(h, request.build_absolute_uri(reverse('horarios:mi_horario')))
        messages.success(request, f'Horario publicado. Se avisó a {n} persona{"s" if n != 1 else ""}.')
    elif que == 'renombrar':
        h.nombre = (request.POST.get('nombre') or h.nombre)[:80]
        h.save(update_fields=['nombre'])
    elif que == 'archivar':
        h.estado = 'ARCHIVADO'
        h.save(update_fields=['estado'])
        messages.success(request, 'Horario archivado.')
        return redirect('horarios:panel')
    elif que == 'eliminar' and h.estado != 'PUBLICADO':
        h.delete()
        messages.success(request, 'Horario eliminado.')
        return redirect('horarios:panel')
    return redirect('horarios:detalle', h.pk)


def _pdf(request, contexto, nombre):
    try:
        from weasyprint import HTML
    except ImportError:
        return HttpResponse('La generación de PDF no está disponible en este servidor.', status=500)
    contexto.update({'colegio': request.colegio, 'hoy': timezone.localdate()})
    html = render_to_string('horarios/pdf.html', contexto, request=request)
    r = HttpResponse(HTML(string=html, base_url=request.build_absolute_uri('/')).write_pdf(), content_type='application/pdf')
    r['Content-Disposition'] = f'inline; filename="{nombre}.pdf"'
    return r


@admin_requerido
def pdf(request, pk):
    h = get_object_or_404(Horario, pk=pk, colegio=request.colegio)
    todas = list(cuadricula.sesiones(h))
    paginas = []
    if request.GET.get('ver') == 'docente':
        docentes = sorted({s.asignacion.docente for s in todas if s.asignacion_id and s.asignacion.docente_id},
                          key=lambda d: (d.user.last_name, d.user.first_name))
        if request.GET.get('id'):
            docentes = [d for d in docentes if str(d.id) == request.GET['id']]
        for d in docentes:
            paginas.append({'titulo': d.user.get_full_name(), 'tablas': cuadricula.de_docente(h, d, todas)})
    else:
        cursos = sorted({s.curso for s in todas}, key=lambda c: c.orden)
        if request.GET.get('id'):
            cursos = [c for c in cursos if str(c.id) == request.GET['id']]
        for c in cursos:
            t = cuadricula.de_curso(h, c, todas)
            paginas.append({'titulo': f'Curso {c.nombre}', 'tablas': [t] if t else []})
    return _pdf(request, {'h': h, 'paginas': paginas}, f'Horario {h.nombre}')


# ---------------------------------------------------------------------------
# Mi horario (docente o estudiante)
# ---------------------------------------------------------------------------
@login_required
def mi_horario(request):
    colegio = request.colegio
    h = cuadricula.publicado(colegio)
    tablas, titulo = [], ''
    docente = Docente.objects.filter(user=request.user, colegio=colegio).first()
    if h and docente:
        tablas = cuadricula.de_docente(h, docente)
        titulo = 'Mi horario de clases'
    elif h:
        curso = cuadricula.curso_del_usuario(request.user, colegio)
        if curso:
            t = cuadricula.de_curso(h, curso)
            tablas = [t] if t else []
            titulo = f'Horario del curso {curso.nombre}'
    if request.GET.get('pdf') and h and tablas:
        return _pdf(request, {'h': h, 'paginas': [{'titulo': titulo, 'tablas': tablas}]}, 'Mi horario')
    proximos = reemplazos.reemplazos_proximos(colegio, docente) if (h and docente) else []
    conf = ConfiguracionHorario.objects.filter(colegio=colegio).first()
    hoy_ciclo = ciclo.dia_del_ciclo(colegio, timezone.localdate()) if (h and ciclo.largo_ciclo(colegio)) else None
    return render(request, 'horarios/mi_horario.html', {'colegio': colegio, 'h': h, 'tablas': tablas, 'hoy_ciclo': hoy_ciclo,
                                                        'titulo': titulo or 'Horario de clases',
                                                        'es_admin': es_admin(request), 'proximos': proximos,
                                                        'otras_tareas': _otras_tareas(h, docente) if h and docente else [],
                                                        'pedir': bool(docente and conf and conf.pedir_disponibilidad)})


def _otras_tareas(h, docente):
    """Turnos de descanso y actividades complementarias del docente (vienen del generador)."""
    franjas = {f.id: f for f in Franja.objects.filter(jornada__colegio=h.colegio)}
    dias = dict(DIAS)
    out = []
    for x in (h.informe or {}).get('acompanamientos', []):
        if docente.id in x.get('docentes', []) and x.get('franja') in franjas:
            f = franjas[x['franja']]
            out.append({'orden': (x['dia'], f.inicio), 'texto': f"{dias.get(x['dia'])} {f.inicio:%H:%M}–{f.fin:%H:%M}",
                        'que': f"Acompañamiento de descanso · {x.get('zona')}"})
    for x in (h.informe or {}).get('actividades', []):
        if x.get('docente') == docente.id and x.get('franja') in franjas:
            f = franjas[x['franja']]
            out.append({'orden': (x['dia'], f.inicio), 'texto': f"{dias.get(x['dia'])} {f.inicio:%H:%M}–{f.fin:%H:%M}",
                        'que': x.get('nombre') or 'Actividad'})
    return sorted(out, key=lambda x: x['orden'])


# ---------------------------------------------------------------------------
# Disponibilidad de los docentes («desideratas»): la marcan aquí y viaja al generador
# ---------------------------------------------------------------------------
def _jornadas_docente(colegio, docente):
    from notas.models import AsignacionDocente
    cursos = set(AsignacionDocente.objects.filter(colegio=colegio, docente=docente).values_list('curso_id', flat=True))
    todas = list(Jornada.objects.filter(colegio=colegio).prefetch_related('franjas', 'cursos'))
    mias = [j for j in todas if cursos & {c.id for c in j.cursos.all()}]
    return mias or todas


@login_required
def mi_disponibilidad(request):
    colegio = request.colegio
    docente = Docente.objects.filter(user=request.user, colegio=colegio).first()
    if not docente:
        messages.info(request, 'Esta página es para los docentes.')
        return redirect('horarios:mi_horario')
    conf = ConfiguracionHorario.objects.filter(colegio=colegio).first()
    disp, _ = Disponibilidad.objects.get_or_create(colegio=colegio, docente=docente)
    jornadas = _jornadas_docente(colegio, docente)
    abierta = bool(conf and conf.pedir_disponibilidad)
    if request.method == 'POST' and abierta:
        validas = {f'{d}-{f.id}' for j in jornadas for d in j.dias for f in j.franjas.all() if not f.descanso}
        celdas = {}
        for k in validas:
            v = request.POST.get(f'c_{k}')
            if v in (Disponibilidad.NO, Disponibilidad.PREF):
                celdas[k] = v
        disp.celdas = celdas
        disp.dia_libre = bool(request.POST.get('dia_libre'))
        disp.nota = (request.POST.get('nota') or '').strip()[:300]
        disp.save()
        messages.success(request, 'Su disponibilidad quedó guardada. Gracias.')
        return redirect('horarios:mi_disponibilidad')
    tablas = []
    for j in jornadas:
        dias = [(d, n) for d, n in DIAS if d in j.dias]
        filas = []
        for f in sorted(j.franjas.all(), key=lambda x: (x.orden, x.inicio)):
            filas.append({'franja': f, 'celdas': [{'clave': f'{d}-{f.id}', 'valor': (disp.celdas or {}).get(f'{d}-{f.id}', '')}
                                                  for d, _ in dias]})
        tablas.append({'jornada': j, 'dias': dias, 'filas': filas})
    total = sum(1 for t in tablas for fl in t['filas'] if not fl['franja'].descanso for _ in fl['celdas'])
    return render(request, 'horarios/mi_disponibilidad.html', {
        'colegio': colegio, 'tablas': tablas, 'disp': disp, 'conf': conf, 'abierta': abierta,
        'total': total, 'n_no': len(disp.lista('no'))})


@admin_requerido
def disponibilidad_docentes(request):
    colegio = request.colegio
    conf, _ = ConfiguracionHorario.objects.get_or_create(colegio=colegio)
    if request.method == 'POST':
        antes = conf.pedir_disponibilidad
        conf.pedir_disponibilidad = bool(request.POST.get('pedir'))
        conf.mensaje = (request.POST.get('mensaje') or '').strip()[:250]
        try:
            conf.fecha_limite = datetime.datetime.strptime(request.POST.get('fecha_limite') or '', '%Y-%m-%d').date()
        except ValueError:
            conf.fecha_limite = None
        conf.save()
        if conf.pedir_disponibilidad and not antes:
            from notas.models.comunicaciones import Notificacion
            texto = 'Marque en la plataforma las horas en que no puede tener clase (para el horario).'
            if conf.fecha_limite:
                texto += f' Plazo: {conf.fecha_limite:%d/%m}.'
            Notificacion.objects.bulk_create([
                Notificacion(colegio=colegio, destinatario_id=u, tipo='GENERAL', mensaje=texto,
                             url=reverse('horarios:mi_disponibilidad'))
                for u in Docente.objects.filter(colegio=colegio, user__is_active=True).values_list('user_id', flat=True)])
            messages.success(request, 'Listo: se avisó a los docentes para que marquen su disponibilidad.')
        else:
            messages.success(request, 'Guardado.')
        return redirect('horarios:disponibilidad')
    marcadas = {x.docente_id: x for x in Disponibilidad.objects.filter(colegio=colegio)}
    filas = []
    for d in Docente.objects.filter(colegio=colegio, user__is_active=True).select_related('user'):
        x = marcadas.get(d.id)
        filas.append({'docente': d, 'disp': x, 'no': len(x.lista('no')) if x else 0,
                      'pref': len(x.lista('pref')) if x else 0,
                      'listo': bool(x and (x.celdas or x.nota or x.dia_libre))})
    filas.sort(key=lambda f: (not f['listo'], f['docente'].user.last_name))
    return render(request, 'horarios/disponibilidad.html', {
        'colegio': colegio, 'conf': conf, 'filas': filas, 'listos': sum(1 for f in filas if f['listo'])})


# ---------------------------------------------------------------------------
# Reemplazos: un docente falta y se busca quién cubre sus clases
# ---------------------------------------------------------------------------
def _fecha(txt):
    try:
        return datetime.datetime.strptime(txt or '', '%Y-%m-%d').date()
    except ValueError:
        return timezone.localdate()


@admin_requerido
def reemplazos_vista(request):
    colegio = request.colegio
    h = cuadricula.publicado(colegio)
    fecha = _fecha(request.POST.get('fecha') or request.GET.get('fecha'))
    docente = None
    did = request.POST.get('docente') or request.GET.get('docente')
    if did and str(did).isdigit():
        docente = Docente.objects.filter(colegio=colegio, pk=did).select_related('user').first()
    url_aviso = reverse('horarios:mi_horario')

    if request.method == 'POST' and h and docente:
        accion = request.POST.get('accion')
        if accion == 'quitar':
            Reemplazo.objects.filter(colegio=colegio, fecha=fecha, ausente=docente).delete()
            messages.success(request, f'Se quitó la ausencia de {docente} el {fecha:%d/%m/%Y}.')
            return redirect(f"{reverse('horarios:reemplazos')}?fecha={fecha:%Y-%m-%d}")
        motivo = (request.POST.get('motivo') or '').strip()[:120]
        avisados = 0
        for s in reemplazos.clases_de(h, docente, fecha):
            rid = request.POST.get(f'r_{s.id}', '')
            nuevo = Docente.objects.filter(colegio=colegio, pk=rid).first() if rid.isdigit() else None
            nota = (request.POST.get(f'n_{s.id}') or '').strip()[:200]
            r, creado = Reemplazo.objects.get_or_create(colegio=colegio, fecha=fecha, sesion=s,
                                                        defaults={'ausente': docente})
            cambio = creado or r.reemplazante_id != (nuevo.id if nuevo else None) or r.nota != nota
            r.ausente, r.reemplazante, r.nota, r.motivo = docente, nuevo, nota, motivo
            r.save()
            if nuevo and cambio:
                reemplazos.avisar(r, url_aviso)
                avisados += 1
        messages.success(request, f'Ausencia de {docente} guardada. Se avisó a {avisados} docente(s).')
        return redirect(f"{reverse('horarios:reemplazos')}?fecha={fecha:%Y-%m-%d}&docente={docente.pk}")

    plan = []
    if h and docente:
        _, plan = reemplazos.plan_de_ausencia(colegio, docente, fecha)
    dia = (Reemplazo.objects.filter(colegio=colegio, fecha=fecha)
           .select_related('ausente__user', 'reemplazante__user', 'sesion__curso', 'sesion__franja',
                           'sesion__asignacion__materia').order_by('ausente__user__last_name', 'sesion__franja__inicio'))
    con_clase = set()
    if h:
        con_clase = set(Sesion.objects.filter(horario=h, dia__in=ciclo.dias_de_fecha(colegio, fecha))
                        .values_list('asignacion__docente_id', flat=True))
    docentes = [d for d in Docente.objects.filter(colegio=colegio, user__is_active=True).select_related('user')]
    return render(request, 'horarios/reemplazos.html', {
        'colegio': colegio, 'h': h, 'fecha': fecha, 'docente': docente, 'plan': plan, 'dia': dia,
        'docentes': docentes, 'con_clase': con_clase,
        'motivo': next((r.motivo for p in plan if (r := p['reemplazo'])), ''),
        'nombre_dia': dict(DIAS).get(fecha.isoweekday(), 'Domingo') + ciclo.nombre_fecha(colegio, fecha)})
