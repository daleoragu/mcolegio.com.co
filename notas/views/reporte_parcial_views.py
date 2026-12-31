# notas/views/reporte_parcial_views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseNotFound
from django.db.models import Q # Importar Q para consultas OR

from ..models import Docente, AsignacionDocente, PeriodoAcademico, Estudiante, ReporteParcial, Observacion, Notificacion, Calificacion, EscalaValoracion, Materia, Curso, Colegio
from ..permisos import MENSAJE_AJENA, asignacion_ajena, es_admin, es_admin_usuario

# Función de ayuda para verificar si el usuario tiene permiso para ver el reporte
def has_report_access(user, estudiante_id, colegio):
    """
    Verifica si el usuario tiene permiso para ver el acta de reporte parcial de un estudiante.
    Permite a superusuarios, al propio estudiante, y a docentes del mismo colegio.
    """
    if es_admin_usuario(user):
        return True
    
    try:
        estudiante = Estudiante.objects.get(id=estudiante_id, colegio=colegio)
    except Estudiante.DoesNotExist:
        return False # El estudiante no existe o no pertenece a este colegio

    # Si el usuario es el propio estudiante
    if hasattr(user, 'estudiante') and user.estudiante == estudiante:
        return True
    
    # Si el usuario es un docente del mismo colegio
    if hasattr(user, 'docente'):
        docente = user.docente
        if docente.colegio == colegio:
            return True
            
    return False

@login_required
def reporte_parcial_vista(request):
    """
    Gestiona la vista para el reporte parcial, asegurando que todos los datos
    y operaciones correspondan al colegio actual.
    """
    if not request.colegio:
        return HttpResponseNotFound("<h1>Colegio no configurado</h1>")

    context = {'colegio': request.colegio}
    user = request.user
    docente_seleccionado_id = request.GET.get('docente_id')
    asignacion_seleccionada_id = request.GET.get('asignacion_id')
    periodo_seleccionado_id = request.GET.get('periodo_id')

    if es_admin_usuario(user):
        # Filtrar docentes y asignaciones por el colegio actual.
        context['todos_los_docentes'] = Docente.objects.filter(colegio=request.colegio).order_by('user__last_name', 'user__first_name')
        if docente_seleccionado_id:
            asignaciones = AsignacionDocente.objects.filter(docente_id=docente_seleccionado_id, colegio=request.colegio)
        else:
            asignaciones = AsignacionDocente.objects.filter(colegio=request.colegio)
    else:
        try:
            # Asegurar que se obtiene el docente del colegio actual.
            docente_actual = Docente.objects.get(user=user, colegio=request.colegio)
            asignaciones = AsignacionDocente.objects.filter(docente=docente_actual, colegio=request.colegio)
            context['docente_actual'] = docente_actual
        except Docente.DoesNotExist:
            messages.error(request, "Acceso denegado. No tiene un perfil de docente asociado en este colegio.")
            return redirect('notas:dashboard')
            
    context['asignaciones'] = asignaciones.select_related('curso', 'materia')
    # Filtrar periodos por el colegio actual.
    from ..anos import periodos_en_uso
    context['periodos'] = periodos_en_uso(request)
    context['docente_seleccionado_id'] = docente_seleccionado_id
    context['asignacion_seleccionada_id'] = asignacion_seleccionada_id
    context['periodo_seleccionado_id'] = periodo_seleccionado_id
    context['mostrar_tabla_estudiantes'] = False
    context['plazo_reporte_cerrado'] = False

    if asignacion_ajena(request, request.POST.get('asignacion_id') if request.method == 'POST' else asignacion_seleccionada_id):
        messages.error(request, MENSAJE_AJENA)
        return redirect('notas:reporte_parcial')

    if request.method == 'POST':
        docente_que_reporta = Docente.objects.filter(user=request.user, colegio=request.colegio).first()
        asignacion_id_post = request.POST.get('asignacion_id')
        periodo_id_post = request.POST.get('periodo_id')

        # Filtrar por colegio al obtener los objetos.
        asignacion = get_object_or_404(AsignacionDocente, id=asignacion_id_post, colegio=request.colegio)
        periodo = get_object_or_404(PeriodoAcademico, id=periodo_id_post, colegio=request.colegio)

        if not periodo.reporte_parcial_activo:
            messages.error(request, f"No se pueden guardar los cambios. El plazo para el reporte parcial de '{periodo}' está cerrado.")
            return redirect(request.get_full_path())

        # La consulta de estudiantes ya está segura porque depende de una 'asignacion' filtrada.
        estudiantes_del_curso = Estudiante.objects.filter(curso=asignacion.curso, is_active=True)

        for estudiante in estudiantes_del_curso:
            estado_reporte = request.POST.get(f'reporte_{estudiante.id}')
            presenta_dificultades = (estado_reporte == 'si')
            sugerencia = (request.POST.get(f'sugerencia_{estudiante.id}') or '').strip()[:500]

            # Asociar el reporte al colegio actual.
            reporte, creado = ReporteParcial.objects.update_or_create(
                colegio=request.colegio,
                estudiante=estudiante, 
                asignacion=asignacion, 
                periodo=periodo,
                defaults={'presenta_dificultades': presenta_dificultades, 'sugerencia': sugerencia}
            )

            # Al estudiante no se le avisa todavía: lo ve cuando se cierre el plazo del reporte parcial
            # (reporte_aviso.avisar_estudiantes_al_cierre).

            if presenta_dificultades and creado:
                docente_a_registrar = docente_que_reporta or asignacion.docente
                Observacion.objects.create(
                    colegio=request.colegio,
                    estudiante=estudiante, 
                    docente_reporta=docente_a_registrar, 
                    asignacion=asignacion, 
                    periodo=periodo,
                    tipo_observacion='AUTOMATICA',
                    descripcion=f"Presenta dificultades académicas en {asignacion.materia.nombre} según el reporte parcial."
                )

        messages.success(request, "Reportes parciales guardados correctamente.")
        return redirect(request.get_full_path())

    if asignacion_seleccionada_id and periodo_seleccionado_id:
        try:
            # Filtrar por colegio al obtener los objetos.
            asignacion_seleccionada = get_object_or_404(AsignacionDocente, id=asignacion_seleccionada_id, colegio=request.colegio)
            periodo_seleccionado = get_object_or_404(PeriodoAcademico, id=periodo_seleccionado_id, colegio=request.colegio)
            
            context['plazo_reporte_cerrado'] = not periodo_seleccionado.reporte_parcial_activo

            # La consulta de estudiantes es segura porque depende de 'asignacion_seleccionada' que ya fue filtrada.
            estudiantes = Estudiante.objects.filter(
                curso=asignacion_seleccionada.curso, is_active=True
            ).order_by('user__last_name', 'user__first_name')
            
            if estudiantes.exists():
                context['mostrar_tabla_estudiantes'] = True
                context['estudiantes'] = estudiantes
                
                # Filtrar por colegio al obtener los reportes.
                reportes_existentes = ReporteParcial.objects.filter(
                    colegio=request.colegio,
                    asignacion_id=asignacion_seleccionada_id,
                    periodo_id=periodo_seleccionado_id
                )
                context['reportes_existentes_map'] = {r.estudiante_id: r.presenta_dificultades for r in reportes_existentes}
                sugerencias = {r.estudiante_id: r.sugerencia for r in reportes_existentes}
                # Nota parcial con lo que ya hay en la planilla: si está en bajo y
                # el docente aún no ha guardado, el «Sí» sale marcado.
                from .. import reporte_aviso
                parciales = reporte_aviso.notas_parciales(asignacion_seleccionada, periodo_seleccionado, estudiantes)
                guardados = context['reportes_existentes_map']
                filas = []
                for est in estudiantes:
                    nota = parciales.get(est.id)
                    bajo = reporte_aviso.esta_en_bajo(request.colegio, nota, asignacion_seleccionada)
                    marcado = guardados.get(est.id) if est.id in guardados else bajo
                    filas.append({'est': est, 'nota': reporte_aviso.texto_nota(nota), 'bajo': bajo,
                                  'desempeno': reporte_aviso.desempeno(request.colegio, nota, asignacion_seleccionada),
                                  'si': marcado, 'guardado': guardados.get(est.id) is True,
                                  'sugerido': bajo and est.id not in guardados,
                                  'sugerencia': sugerencias.get(est.id, '')})
                context['filas'] = filas
                context['hay_sugeridos'] = any(f['sugerido'] for f in filas)
        except Exception as e:
            messages.error(request, f"No se pudo cargar la información: {e}")

    return render(request, 'notas/docente/reporte_parcial.html', context)


def _es_el_estudiante(request, estudiante):
    """Quien mira es el propio estudiante (o su familia con su cuenta), no un docente ni la administración."""
    return (estudiante.user_id == request.user.id and not es_admin_usuario(request.user)
            and not Docente.objects.filter(user=request.user, colegio=request.colegio).exists())


@login_required
def acta_reporte_parcial_estudiante(request, estudiante_id):
    """
    Muestra un acta con todas las asignaturas en las que un estudiante ha sido
    reportado con dificultades en un período específico o en todos los períodos.
    Este reporte se basa en la indicación del docente, no en la nota final del periodo.
    """
    if not request.colegio:
        return HttpResponseNotFound("<h1>Colegio no configurado</h1>")

    # Verificar que el usuario tiene permiso para ver esta acta utilizando la función has_report_access
    if not has_report_access(request.user, estudiante_id, request.colegio):
        messages.error(request, "No tiene permiso para ver este reporte.")
        return redirect('notas:dashboard') # Redirige al dashboard si no tiene permiso

    estudiante = get_object_or_404(Estudiante, id=estudiante_id, colegio=request.colegio)
    
    # Obtener el ID del período desde los parámetros GET
    periodo_seleccionado_id = request.GET.get('periodo_id')
    periodo_seleccionado = None

    # Filtrar reportes de dificultades
    reportes_query = ReporteParcial.objects.filter(
        colegio=request.colegio,
        estudiante=estudiante,
        presenta_dificultades=True
    )
    # El estudiante (y su familia con su cuenta) solo ve los periodos con el plazo ya cerrado.
    solo_cerrados = _es_el_estudiante(request, estudiante)
    if solo_cerrados:
        reportes_query = reportes_query.filter(periodo__reporte_parcial_activo=False)

    if periodo_seleccionado_id:
        try:
            periodo_seleccionado = get_object_or_404(PeriodoAcademico, id=periodo_seleccionado_id, colegio=request.colegio)
            reportes_query = reportes_query.filter(periodo=periodo_seleccionado)
        except Exception as e:
            messages.warning(request, f"El período seleccionado no es válido o no existe: {e}")
            # Si el período no es válido, no filtramos por período y mostramos todos los reportes de dificultades.
            periodo_seleccionado = None


    reportes_dificultades = reportes_query.select_related(
        'asignacion__materia', 
        'asignacion__curso', 
        'periodo', 
        'asignacion__docente__user'
    ).order_by('periodo__ano_lectivo', 'periodo__orden', 'asignacion__materia__nombre')

    # Obtener todos los períodos para el selector
    from ..anos import ano_en_uso, periodos_del_ano
    todos_los_periodos = periodos_del_ano(request.colegio, ano_en_uso(request),
                                          incluir=getattr(periodo_seleccionado, 'id', None))

    context = {
        'colegio': request.colegio,
        'estudiante': estudiante,
        'reportes_dificultades': reportes_dificultades,
        'periodo_aun_abierto': bool(solo_cerrados and periodo_seleccionado and periodo_seleccionado.reporte_parcial_activo),
        'todos_los_periodos': todos_los_periodos, # Para el selector de períodos
        'periodo_seleccionado': periodo_seleccionado, # Para mantener la selección en el dropdown
        'puede_avisar': es_admin(request) or Docente.objects.filter(user=request.user, colegio=request.colegio).exists(),
    }

    return render(request, 'notas/estudiante/acta_reporte_parcial.html', context)


@login_required
def lista_estudiantes_reporte(request):
    """
    Muestra una lista de estudiantes para que el docente o administrador pueda seleccionar
    y ver su acta de reporte parcial, con filtros por grado.
    """
    if not request.colegio:
        return HttpResponseNotFound("<h1>Colegio no configurado</h1>")

    # Obtener todos los cursos del colegio actual para el filtro
    todos_los_cursos = Curso.objects.filter(colegio=request.colegio).order_by('nombre')
    curso_seleccionado_id = request.GET.get('curso_id')
    
    # Consulta base de estudiantes
    estudiantes_query = Estudiante.objects.filter(colegio=request.colegio, is_active=True)

    # Si el usuario es un docente, filtrar por sus cursos asignados
    if not es_admin(request):
        try:
            docente_actual = Docente.objects.get(user=request.user, colegio=request.colegio)
            cursos_del_docente = AsignacionDocente.objects.filter(docente=docente_actual, colegio=request.colegio).values_list('curso', flat=True).distinct()
            estudiantes_query = estudiantes_query.filter(curso__in=cursos_del_docente)
            # Ajustar la lista de cursos disponibles para el filtro del docente
            todos_los_cursos = todos_los_cursos.filter(id__in=cursos_del_docente)
        except Docente.DoesNotExist:
            messages.error(request, "Acceso denegado. No tiene un perfil de docente asociado en este colegio.")
            return redirect('notas:dashboard')

    # Aplicar filtro por curso si se seleccionó uno
    if curso_seleccionado_id:
        try:
            curso_seleccionado = get_object_or_404(Curso, id=curso_seleccionado_id, colegio=request.colegio)
            estudiantes_query = estudiantes_query.filter(curso=curso_seleccionado)
        except Exception as e:
            messages.warning(request, f"El grado seleccionado no es válido o no existe: {e}")
            curso_seleccionado_id = None # Resetear la selección si es inválida

    estudiantes = estudiantes_query.order_by('user__last_name', 'user__first_name')

    context = {
        'colegio': request.colegio,
        'estudiantes': estudiantes,
        'todos_los_cursos': todos_los_cursos,
        'curso_seleccionado_id': curso_seleccionado_id,
    }
    return render(request, 'notas/docente/lista_estudiantes_reporte.html', context)


# ---------------------------------------------------------------------------
# Aviso a la familia e informe parcial en PDF
# ---------------------------------------------------------------------------
from django.http import HttpResponse, HttpResponseForbidden
from django.urls import reverse

from .. import reporte_aviso


def _puede_avisar(request):
    return es_admin(request) or Docente.objects.filter(user=request.user, colegio=request.colegio).exists()


def _url_informe(request, estudiante, periodo):
    return request.build_absolute_uri(
        reverse('notas:informe_parcial_publico', args=[reporte_aviso.token_informe(estudiante, periodo)]))


@login_required
def aviso_reporte_parcial(request, estudiante_id):
    """Avisar a la familia de las asignaturas reportadas: WhatsApp y correo."""
    if not request.colegio:
        return HttpResponseNotFound("<h1>Colegio no configurado</h1>")
    if not _puede_avisar(request):
        return HttpResponseForbidden('Solo para docentes y administración.')
    estudiante = get_object_or_404(Estudiante.objects.select_related('user', 'curso'), id=estudiante_id,
                                   colegio=request.colegio)
    periodo = get_object_or_404(PeriodoAcademico, id=request.GET.get('periodo_id') or request.POST.get('periodo_id'),
                                colegio=request.colegio)
    asignaturas = reporte_aviso.asignaturas_reportadas(estudiante, periodo)
    url_informe = _url_informe(request, estudiante, periodo)
    if request.method == 'POST' and request.POST.get('accion') == 'correo':
        enviado, detalle = reporte_aviso.enviar_correo(estudiante, periodo, asignaturas, url_informe)
        if enviado:
            messages.success(request, f"Aviso enviado al correo {detalle}.")
        else:
            messages.warning(request, f"No se envió el correo: {detalle}.")
        return redirect(reverse('notas:aviso_reporte_parcial', args=[estudiante.id]) + f'?periodo_id={periodo.id}')
    texto = reporte_aviso.texto_aviso(estudiante, periodo, asignaturas, url_informe)
    contactos = reporte_aviso.contactos(estudiante)
    for c in contactos:
        c['enlace'] = reporte_aviso.enlace_whatsapp(c['numero'], texto)
    return render(request, 'notas/docente/aviso_reporte_parcial.html', {
        'colegio': request.colegio, 'estudiante': estudiante, 'periodo': periodo, 'asignaturas': asignaturas,
        'texto': texto, 'contactos': contactos, 'url_informe': url_informe,
        'correo_acudiente': reporte_aviso.correo_acudiente(estudiante),
        'correo_configurado': reporte_aviso.correo_configurado(),
        'volver': request.GET.get('volver') or reverse('notas:reporte_parcial'),
    })


def _pdf_informe(request, estudiante, periodo):
    try:
        from weasyprint import HTML
    except ImportError:
        return HttpResponse('La generación de PDF no está disponible en este servidor.', status=500)
    from django.template.loader import render_to_string
    asignaturas = reporte_aviso.asignaturas_reportadas(estudiante, periodo)
    html = render_to_string('notas/estudiante/informe_parcial_pdf.html', {
        'colegio': estudiante.colegio, 'estudiante': estudiante, 'periodo': periodo,
        'asignaturas': asignaturas, 'hay_sugerencias': any(a['sugerencia'] for a in asignaturas)}, request=request)
    datos = HTML(string=html, base_url=request.build_absolute_uri('/')).write_pdf()
    r = HttpResponse(datos, content_type='application/pdf')
    nombre = f'Informe parcial {periodo.get_nombre_display()} {estudiante.user.get_full_name()}'
    r['Content-Disposition'] = f'inline; filename="{nombre}.pdf"'
    return r


@login_required
def informe_parcial_pdf(request, estudiante_id):
    if not request.colegio:
        return HttpResponseNotFound("<h1>Colegio no configurado</h1>")
    if not has_report_access(request.user, estudiante_id, request.colegio):
        return HttpResponseForbidden('No tiene permiso para ver este informe.')
    estudiante = get_object_or_404(Estudiante, id=estudiante_id, colegio=request.colegio)
    periodo = get_object_or_404(PeriodoAcademico, id=request.GET.get('periodo_id'), colegio=request.colegio)
    if _es_el_estudiante(request, estudiante) and not reporte_aviso.visible_para_estudiante(periodo):
        return HttpResponseForbidden('El informe parcial de este periodo se podrá ver cuando se cierre el plazo del reporte.')
    return _pdf_informe(request, estudiante, periodo)


def informe_parcial_publico(request, token):
    """El enlace del aviso: la familia descarga el informe sin usuario ni contraseña."""
    datos = reporte_aviso.leer_token(token)
    if not datos:
        return HttpResponse('Este enlace venció o no es válido. Pida uno nuevo al colegio o consulte el informe '
                            'en la plataforma.', status=410)
    estudiante = get_object_or_404(Estudiante.objects.select_related('colegio', 'user'), id=datos[0])
    periodo = get_object_or_404(PeriodoAcademico, id=datos[1], colegio=estudiante.colegio)
    return _pdf_informe(request, estudiante, periodo)


# ---------------------------------------------------------------------------
# Sábana del reporte parcial (administración, directores de grupo y docentes)
# ---------------------------------------------------------------------------
def _cursos_sabana(request):
    """La administración ve todos los cursos; el docente, los que dirige y
    aquellos en los que dicta alguna asignatura."""
    if es_admin(request):
        return Curso.objects.filter(colegio=request.colegio)
    docente = Docente.objects.filter(user=request.user, colegio=request.colegio).first()
    if docente is None:
        return Curso.objects.none()
    dicta = AsignacionDocente.objects.filter(docente=docente, colegio=request.colegio).values('curso_id')
    return Curso.objects.filter(Q(director_grado=docente) | Q(id__in=dicta), colegio=request.colegio).distinct()


def _periodo_por_defecto(colegio, periodos):
    """El que tiene el reporte abierto; si no, el último con reportes; si no, el primero."""
    abierto = next((p for p in periodos if p.reporte_parcial_activo), None)
    if abierto:
        return abierto
    con_reportes = set(ReporteParcial.objects.filter(colegio=colegio, periodo__in=periodos)
                       .values_list('periodo_id', flat=True))
    usados = [p for p in periodos if p.id in con_reportes]
    return usados[-1] if usados else (periodos[0] if periodos else None)


@login_required
def sabana_reporte_parcial(request):
    """Estudiantes × asignaturas con la marca de «va perdiendo» y los totales. Excel y PDF."""
    from .. import reporte_sabana
    if not request.colegio:
        return HttpResponseNotFound("<h1>Colegio no configurado</h1>")
    cursos = list(_cursos_sabana(request).order_by('grado', 'orden', 'nombre'))
    if not cursos:
        if es_admin(request):
            messages.info(request, "Todavía no hay cursos creados.")
            return redirect('notas:dashboard')
        return HttpResponseForbidden('La sábana del reporte parcial la ven los docentes del curso, el director de grupo y la administración.')

    anos = sorted(set(PeriodoAcademico.objects.filter(colegio=request.colegio)
                      .values_list('ano_lectivo', flat=True)), reverse=True)
    try:
        ano = int(request.GET.get('ano') or (anos[0] if anos else 0))
    except ValueError:
        ano = anos[0] if anos else 0
    periodos = list(PeriodoAcademico.objects.filter(colegio=request.colegio, ano_lectivo=ano).order_by('orden'))
    periodo = next((p for p in periodos if str(p.id) == request.GET.get('periodo')), None) \
        or _periodo_por_defecto(request.colegio, periodos)
    curso = next((c for c in cursos if str(c.id) == request.GET.get('curso')), None) or cursos[0]

    datos = reporte_sabana.calcular(curso, periodo) if periodo else None
    formato = request.GET.get('formato')
    if datos and formato == 'excel':
        r = HttpResponse(reporte_sabana.excel(curso, periodo, datos, request.colegio),
                         content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        r['Content-Disposition'] = (f'attachment; filename="Reporte parcial {curso.nombre} '
                                    f'{periodo.get_nombre_display()} {periodo.ano_lectivo}.xlsx"')
        return r
    if datos and formato == 'pdf':
        try:
            from weasyprint import HTML
        except ImportError:
            return HttpResponse('La generación de PDF no está disponible en este servidor.', status=500)
        from django.template.loader import render_to_string
        html = render_to_string('notas/reportes/sabana_reporte_parcial_pdf.html', {
            'colegio': request.colegio, 'curso': curso, 'periodo': periodo, **datos}, request=request)
        r = HttpResponse(HTML(string=html, base_url=request.build_absolute_uri('/')).write_pdf(),
                         content_type='application/pdf')
        r['Content-Disposition'] = (f'inline; filename="Reporte parcial {curso.nombre} '
                                    f'{periodo.get_nombre_display()} {periodo.ano_lectivo}.pdf"')
        return r

    return render(request, 'notas/reportes/sabana_reporte_parcial.html', {
        'colegio': request.colegio, 'cursos': cursos, 'curso': curso, 'anos': anos, 'ano': ano,
        'periodos': periodos, 'periodo': periodo, 'datos': datos,
        **(datos or {}),
    })
