from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseForbidden, HttpResponseNotFound
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from notas.models import AsignacionDocente, Curso, Docente, PeriodoAcademico
from notas.permisos import admin_requerido, es_admin

from . import logica
from notas.componentes import componentes as componentes_del_colegio

from .models import ESTILOS, FORMAS, MAX_COLUMNAS, MAX_CUADROS, NIVELES, AcuerdoPedagogico, ConfiguracionAcuerdo

LARGO_FIJO = 300


def _periodo(request):
    """El periodo escogido, o el abierto más reciente, o el último."""
    periodos = PeriodoAcademico.objects.filter(colegio=request.colegio).order_by('-ano_lectivo', 'orden')
    pid = request.GET.get('periodo') or request.POST.get('periodo')
    if pid and str(pid).isdigit():
        p = periodos.filter(id=pid).first()
        if p:
            return p, periodos
    recientes = periodos.order_by('-ano_lectivo', '-orden')
    return (recientes.filter(esta_activo=True).first() or recientes.first()), periodos


def _pdf(contenido, nombre):
    r = HttpResponse(contenido, content_type='application/pdf')
    r['Content-Disposition'] = f'inline; filename="{slugify(nombre) or "acuerdo"}.pdf"'
    return r


def _sin_colegio(request):
    return None if request.colegio else HttpResponseNotFound('<h1>Colegio no configurado</h1>')


# ---------------------------------------------------------------------------
# Docente
# ---------------------------------------------------------------------------
@login_required
def inicio(request):
    """Mis acuerdos: una fila por asignatura del docente, con su estado."""
    if (r := _sin_colegio(request)):
        return r
    if getattr(request.user, 'estudiante', None) and not es_admin(request):
        return redirect('acuerdos:estudiante')
    config = logica.config_de(request.colegio)
    periodo, periodos = _periodo(request)
    if es_admin(request):
        did = request.GET.get('docente')
        docente = Docente.objects.filter(id=did, colegio=request.colegio).first() if did else logica.docente_actual(request)
    else:
        docente = logica.docente_actual(request)
    if docente is None and not es_admin(request):
        return HttpResponseForbidden('El acuerdo pedagógico es para los docentes.')
    asignaciones = (AsignacionDocente.objects.filter(docente=docente, colegio=request.colegio)
                    .select_related('materia', 'curso').order_by('curso__nombre', 'materia__nombre')) if docente else []
    acuerdos = {a.asignacion_id: a for a in AcuerdoPedagogico.objects.filter(periodo=periodo, asignacion__in=asignaciones)} \
        if periodo else {}
    filas = [{'a': a, 'acuerdo': acuerdos.get(a.id)} for a in asignaciones]
    return render(request, 'acuerdos/inicio.html', {
        'colegio': request.colegio, 'config': config, 'periodo': periodo, 'periodos': periodos, 'filas': filas,
        'docente': docente, 'es_admin': es_admin(request),
        'docentes': (Docente.objects.filter(colegio=request.colegio).select_related('user').order_by('user__last_name')
                     if es_admin(request) else None),
    })


def _asignacion_y_periodo(request, asignacion_id, periodo_id):
    asignacion = get_object_or_404(AsignacionDocente.objects.select_related('materia', 'curso', 'docente__user'),
                                   id=asignacion_id, colegio=request.colegio)
    periodo = get_object_or_404(PeriodoAcademico, id=periodo_id, colegio=request.colegio)
    return asignacion, periodo


@login_required
def editar(request, asignacion_id, periodo_id):
    if (r := _sin_colegio(request)):
        return r
    asignacion, periodo = _asignacion_y_periodo(request, asignacion_id, periodo_id)
    if not logica.puede_ver(request, asignacion):
        return HttpResponseForbidden('Este acuerdo es de otro docente.')
    config = logica.config_de(request.colegio)
    acuerdo = logica.acuerdo_de(asignacion, periodo, crear=True)
    editable = logica.puede_editar(request, acuerdo, config)
    if request.method == 'POST':
        if not editable:
            messages.error(request, 'El acuerdo está en revisión: no se puede cambiar hasta que la administración lo revise.')
            return redirect(request.path)
        for aviso in logica.guardar(request, acuerdo, config, request.POST):
            messages.warning(request, aviso)
        if request.POST.get('accion') == 'enviar' and config.requiere_aprobacion:
            logica.enviar(acuerdo)
            messages.success(request, 'Acuerdo guardado y enviado a revisión.')
        else:
            messages.success(request, 'Acuerdo guardado.')
        return redirect(request.path)
    secciones = logica.secciones_de(config, acuerdo.textos, asignacion, periodo)
    for s in secciones:
        if s['forma'] == 'lista':
            s['texto'] = '\n'.join(s['items'])
        if s['forma'] == 'tabla':
            s['filas'] = s['filas'] + [[''] * len(s['columnas'])]     # siempre una fila libre al final
    return render(request, 'acuerdos/editar.html', {
        'colegio': request.colegio, 'config': config, 'a': asignacion, 'periodo': periodo, 'acuerdo': acuerdo,
        'componentes': logica.estructura(asignacion, periodo, acuerdo.detalle, config=config),
        'cuadros': config.lista_cuadros(), 'niveles': config.lista_niveles(),
        'secciones': secciones, 'indicadores': logica.indicadores(asignacion, periodo),
        'editable': editable, 'estilos': ESTILOS, 'es_admin': es_admin(request),
        'largo_detalle': logica.LARGO_DETALLE, 'ver_notas': logica.ver_notas(acuerdo, config),
        'ver_cantidad': config.cantidad_notas and not logica.ver_notas(acuerdo, config),
    })


@login_required
@require_POST
def accion(request, asignacion_id, periodo_id):
    """El docente envía su acuerdo a revisión o lo retira."""
    asignacion, periodo = _asignacion_y_periodo(request, asignacion_id, periodo_id)
    if not logica.puede_ver(request, asignacion):
        return HttpResponseForbidden()
    acuerdo = logica.acuerdo_de(asignacion, periodo, crear=True)
    config = logica.config_de(request.colegio)
    que = request.POST.get('accion')
    if que == 'enviar' and config.requiere_aprobacion and acuerdo.estado != AcuerdoPedagogico.APROBADO:
        logica.enviar(acuerdo)
        messages.success(request, 'Enviado a revisión.')
    elif que == 'retirar' and acuerdo.estado == AcuerdoPedagogico.ENVIADO:
        logica.retirar(acuerdo)
        messages.info(request, 'Retiró el acuerdo de revisión: ya puede cambiarlo.')
    return redirect('acuerdos:editar', asignacion.id, periodo.id)


@login_required
def pdf(request, asignacion_id, periodo_id):
    if (r := _sin_colegio(request)):
        return r
    asignacion, periodo = _asignacion_y_periodo(request, asignacion_id, periodo_id)
    if not logica.puede_ver(request, asignacion):
        return HttpResponseForbidden('Este acuerdo es de otro docente.')
    config = logica.config_de(request.colegio)
    acuerdo = logica.acuerdo_de(asignacion, periodo)
    estilo = request.GET.get('estilo') if request.GET.get('estilo') in dict(ESTILOS) else None
    bn = {'1': True, '0': False}.get(request.GET.get('bn'))
    pieza = logica.datos_pdf(asignacion, periodo, acuerdo, config, estilo=estilo, bn=bn)
    contenido = logica.generar_pdf(request, request.colegio, [pieza], config, bn=bn)
    return _pdf(contenido, f'acuerdo {asignacion.materia.nombre} {asignacion.curso.nombre} {periodo.get_nombre_display()}')


# ---------------------------------------------------------------------------
# Administración
# ---------------------------------------------------------------------------
@admin_requerido
def revision(request):
    """Todos los acuerdos del periodo, con su estado, para aprobarlos o devolverlos."""
    if (r := _sin_colegio(request)):
        return r
    config = logica.config_de(request.colegio)
    periodo, periodos = _periodo(request)
    cursos = Curso.objects.filter(colegio=request.colegio).order_by('nombre')
    curso_id = request.GET.get('curso') or ''
    estado = request.GET.get('estado') or ''
    asignaciones = (AsignacionDocente.objects.filter(colegio=request.colegio)
                    .select_related('materia', 'curso', 'docente__user').order_by('curso__nombre', 'materia__nombre'))
    if curso_id.isdigit():
        asignaciones = asignaciones.filter(curso_id=curso_id)
    acuerdos = {a.asignacion_id: a for a in AcuerdoPedagogico.objects.filter(periodo=periodo, colegio=request.colegio)} \
        if periodo else {}
    filas, cuenta = [], {'SIN': 0}
    for a in asignaciones:
        ac = acuerdos.get(a.id)
        est = ac.estado if ac else 'SIN'
        cuenta[est] = cuenta.get(est, 0) + 1
        if not estado or estado == est:
            filas.append({'a': a, 'acuerdo': ac, 'estado': est})
    return render(request, 'acuerdos/revision.html', {
        'colegio': request.colegio, 'config': config, 'periodo': periodo, 'periodos': periodos, 'cursos': cursos,
        'curso_id': curso_id, 'estado': estado, 'filas': filas, 'cuenta': cuenta, 'estados': AcuerdoPedagogico.ESTADOS,
    })


@admin_requerido
@require_POST
def revisar(request, acuerdo_id):
    acuerdo = get_object_or_404(AcuerdoPedagogico, id=acuerdo_id, colegio=request.colegio)
    if request.POST.get('accion') == 'aprobar':
        logica.aprobar(acuerdo, request.user)
        messages.success(request, f'Aprobado: {acuerdo.asignacion.materia} · {acuerdo.asignacion.curso}.')
    elif request.POST.get('accion') == 'devolver':
        logica.devolver(acuerdo, request.user, request.POST.get('comentario', ''))
        messages.info(request, f'Devuelto al docente: {acuerdo.asignacion.materia} · {acuerdo.asignacion.curso}.')
    volver = request.POST.get('volver') or ''
    return redirect(volver if volver.startswith('/acuerdos/') else reverse('acuerdos:revision'))


@admin_requerido
def curso_pdf(request, curso_id, periodo_id):
    """Los acuerdos de todas las asignaturas de un curso en un solo PDF (para la reunión de padres)."""
    curso = get_object_or_404(Curso, id=curso_id, colegio=request.colegio)
    periodo = get_object_or_404(PeriodoAcademico, id=periodo_id, colegio=request.colegio)
    config = logica.config_de(request.colegio)
    asignaciones = (AsignacionDocente.objects.filter(colegio=request.colegio, curso=curso)
                    .select_related('materia', 'curso', 'docente__user').order_by('materia__nombre'))
    solo_aprobados = request.GET.get('aprobados') == '1'
    piezas = []
    for a in asignaciones:
        ac = logica.acuerdo_de(a, periodo)
        if solo_aprobados and not (ac and ac.aprobado):
            continue
        piezas.append(logica.datos_pdf(a, periodo, ac, config, bn={'1': True, '0': False}.get(request.GET.get('bn'))))
    if not piezas:
        messages.info(request, 'No hay acuerdos para ese curso con ese filtro.')
        return redirect(f"{reverse('acuerdos:revision')}?periodo={periodo.id}&curso={curso.id}")
    contenido = logica.generar_pdf(request, request.colegio, piezas, config,
                                   bn={'1': True, '0': False}.get(request.GET.get('bn')))
    return _pdf(contenido, f'acuerdos {curso.nombre} {periodo.get_nombre_display()}')


class ConfiguracionForm(forms.ModelForm):
    class Meta:
        model = ConfiguracionAcuerdo
        fields = ['titulo', 'requiere_aprobacion', 'estilo', 'docente_escoge_estilo', 'encabezado', 'proceso', 'codigo',
                  'version', 'fecha_version', 'introduccion', 'mostrar_notas', 'docente_escoge_notas', 'cantidad_notas', 'firma_estudiante', 'firma_acudiente',
                  'blanco_negro']
        widgets = {
            'fecha_version': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'introduccion': forms.Textarea(attrs={'rows': 3}),
            'estilo': forms.RadioSelect, 'encabezado': forms.RadioSelect,
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nombre, campo in self.fields.items():
            if isinstance(campo.widget, forms.CheckboxInput):
                campo.widget.attrs['class'] = 'form-check-input'
            elif not isinstance(campo.widget, forms.RadioSelect):
                campo.widget.attrs['class'] = 'form-control'


@admin_requerido
def configuracion(request):
    if (r := _sin_colegio(request)):
        return r
    config = logica.config_de(request.colegio)
    form = ConfiguracionForm(request.POST or None, instance=config)
    if request.method == 'POST' and form.is_valid():
        config = form.save(commit=False)
        _guardar_secciones(config, request.POST)
        _guardar_cuadros(config, request.POST, request.colegio)
        config.save()
        messages.success(request, 'Configuración guardada.')
        return redirect('acuerdos:configuracion')
    activas = config.secciones or [c for c, _ in config.secciones_activas()]
    catalogo = config.catalogo()
    orden = activas + [c for c, _, _ in catalogo if c not in activas]
    info = {c: (t, a) for c, t, a in catalogo}
    propias = {p['clave'] for p in (config.secciones_propias or [])}
    secciones = []
    for c in orden:
        if c not in info:
            continue
        forma, columnas = config.forma_de(c)
        secciones.append({'clave': c, 'titulo': info[c][0], 'ayuda': info[c][1], 'activa': c in activas,
                          'propia': c in propias, 'forma': forma, 'columnas': ', '.join(columnas),
                          'nombre': (config.nombres_secciones or {}).get(c, ''),
                          'defecto': (config.textos_por_defecto or {}).get(c, '')})
    cuadros = [t for _, t in config.lista_cuadros()]
    componentes = [{'codigo': c.codigo, 'nombre': c.nombre, 'texto': (config.textos_componentes or {}).get(c.codigo, '')}
                   for c in componentes_del_colegio(request.colegio)]
    return render(request, 'acuerdos/configuracion.html', {
        'colegio': request.colegio, 'form': form, 'config': config, 'secciones': secciones, 'formas': FORMAS,
        'cuadros': cuadros + [''] * (MAX_CUADROS - len(cuadros)), 'niveles': NIVELES,
        'niveles_activos': config.lista_niveles(), 'componentes': componentes, 'max_columnas': MAX_COLUMNAS})


def _guardar_secciones(config, post):
    """Secciones: cuáles van y en qué orden, su nombre, su forma, su texto inicial y las que creó el colegio."""
    propias, usadas = [], set()
    anteriores = {p['clave']: p for p in (config.secciones_propias or [])}
    numero = max([int(k[1:]) for k in anteriores if k[1:].isdigit()] + [0])
    orden, renombre = [], {}
    for c in post.getlist('orden'):
        if c in usadas:
            continue
        usadas.add(c)
        if c in anteriores or c.startswith('nueva'):
            titulo = post.get(f'nombre_{c}', '').strip()[:60]
            if not titulo or post.get(f'quitar_{c}'):
                continue                    # una sección propia sin nombre (o marcada para quitar) se elimina
            if c.startswith('nueva'):
                numero += 1
                renombre[c] = f'p{numero}'
            propias.append({'clave': renombre.get(c, c), 'titulo': titulo,
                            'ayuda': post.get(f'ayuda_{c}', '').strip()[:150]})
        orden.append(c)
    config.secciones_propias = propias
    validas = {c for c, _, _ in config.catalogo()}
    def k(c):
        return renombre.get(c, c)
    config.secciones = [k(c) for c in orden if k(c) in validas and post.get(f'activa_{c}')] or ['indicadores']
    config.nombres_secciones = {k(c): post.get(f'nombre_{c}', '').strip()[:60] for c in orden
                                if k(c) in validas and k(c) not in {p['clave'] for p in propias} and post.get(f'nombre_{c}', '').strip()}
    formas, defectos = {}, {}
    for c in orden:
        if k(c) not in validas or k(c) == 'indicadores':
            continue
        forma = post.get(f'forma_{c}', 'texto')
        forma = forma if forma in dict(FORMAS) else 'texto'
        columnas = [x.strip()[:40] for x in post.get(f'columnas_{c}', '').split(',') if x.strip()][:MAX_COLUMNAS]
        formas[k(c)] = {'forma': forma, 'columnas': columnas} if forma == 'tabla' else {'forma': forma}
        texto = post.get(f'defecto_{c}', '').strip()[:logica.LARGO_TEXTO]
        if texto and forma != 'tabla':
            defectos[k(c)] = texto
    config.formas, config.textos_por_defecto = formas, defectos


def _guardar_cuadros(config, post, colegio):
    """Los cuadros al lado de cada componente, en qué niveles escribe el docente y la descripción fija de
    cada componente."""
    config.cuadros = [t.strip()[:50] for t in post.getlist('cuadro') if t.strip()][:MAX_CUADROS]
    config.niveles = [n for n, _ in NIVELES if post.get(f'nivel_{n}')] or ['comp']
    config.textos_componentes = {c.codigo: post.get(f'fijo_{c.codigo}', '').strip()[:LARGO_FIJO]
                                 for c in componentes_del_colegio(colegio) if post.get(f'fijo_{c.codigo}', '').strip()}


@admin_requerido
def muestra(request):
    """Vista previa de un estilo y un encabezado con la primera asignatura del colegio."""
    config = logica.config_de(request.colegio)
    a = (AsignacionDocente.objects.filter(colegio=request.colegio).select_related('materia', 'curso', 'docente__user')
         .order_by('curso__nombre', 'materia__nombre').first())
    periodo, _ = _periodo(request)
    if a is None or periodo is None:
        messages.info(request, 'Para ver una muestra hace falta al menos una asignación y un periodo.')
        return redirect('acuerdos:configuracion')
    estilo = request.GET.get('estilo') if request.GET.get('estilo') in dict(ESTILOS) else None
    from .models import ENCABEZADOS
    if request.GET.get('encabezado') in dict(ENCABEZADOS):
        config.encabezado = request.GET['encabezado']     # solo para esta muestra: no se guarda
    pieza = logica.datos_pdf(a, periodo, logica.acuerdo_de(a, periodo), config, estilo=estilo)
    return _pdf(logica.generar_pdf(request, request.colegio, [pieza], config), 'muestra acuerdo')


# ---------------------------------------------------------------------------
# Estudiante y familia
# ---------------------------------------------------------------------------
@login_required
def estudiante(request):
    if (r := _sin_colegio(request)):
        return r
    est = getattr(request.user, 'estudiante', None)
    if est is None or est.colegio_id != request.colegio.id or not est.curso_id:
        return redirect('acuerdos:inicio')
    config = logica.config_de(request.colegio)
    periodo, periodos = _periodo(request)
    asignaciones = (AsignacionDocente.objects.filter(colegio=request.colegio, curso=est.curso)
                    .select_related('materia', 'docente__user').order_by('materia__nombre'))
    acuerdos = {a.asignacion_id: a for a in AcuerdoPedagogico.objects.filter(periodo=periodo, asignacion__in=asignaciones)}
    filas = [{'a': a, 'acuerdo': acuerdos.get(a.id) if logica.visible_para_estudiantes(acuerdos.get(a.id), config) else None}
             for a in asignaciones]
    return render(request, 'acuerdos/estudiante.html', {'colegio': request.colegio, 'periodo': periodo,
                                                        'periodos': periodos, 'filas': filas})


@login_required
def estudiante_pdf(request, acuerdo_id):
    acuerdo = get_object_or_404(AcuerdoPedagogico.objects.select_related('asignacion__materia', 'asignacion__curso'),
                                id=acuerdo_id, colegio=request.colegio)
    est = getattr(request.user, 'estudiante', None)
    config = logica.config_de(request.colegio)
    if not (es_admin(request) or (est and est.curso_id == acuerdo.asignacion.curso_id
                                  and logica.visible_para_estudiantes(acuerdo, config))):
        return HttpResponseForbidden('Este acuerdo no está disponible.')
    pieza = logica.datos_pdf(acuerdo.asignacion, acuerdo.periodo, acuerdo, config)
    return _pdf(logica.generar_pdf(request, request.colegio, [pieza], config),
                f'acuerdo {acuerdo.asignacion.materia.nombre} {acuerdo.periodo.get_nombre_display()}')
