# notas/views/documentos_views.py
"""«Documentos»: en una sola página, todos los documentos que saca la plataforma con lo que el colegio
puede cambiar de cada uno: si llevan marca de agua (los boletines por nivel), quién firma, el formato
especial que tengan y el enlace a su configuración. El encabezado es uno solo para todos y se edita
en «Encabezado de documentos»."""
from django.contrib import messages
from django.http import HttpResponseNotFound
from django.shortcuts import redirect, render
from django.urls import NoReverseMatch, reverse

from ..models.perfiles import FIRMA_DIRECTOR_DOCUMENTOS, MARCA_AGUA_DOCUMENTOS
from ..modulos import esta_activo
from ..permisos import admin_requerido


def _url(nombre):
    try:
        return reverse(nombre)
    except NoReverseMatch:
        return ''


def _documentos(colegio):
    """Lista de documentos para la tabla. marca: clave en MARCA_AGUA_DOCUMENTOS (o None si no aplica)."""
    pre = dict(colegio.FORMATO_PREESCOLAR).get(colegio.formato_boletin_preescolar, '')
    docs = [
        {'grupo': 'Boletines', 'nombre': 'Boletín de preescolar', 'marca': 'boletin_preescolar', 'firma': 'preescolar',
         'detalle': f'Formato: {pre}.', 'enlaces': [('Formato y diseño', _url('notas:diseno_preescolar')),
                                                     ('Generar', _url('notas:selector_boletin'))]},
        {'grupo': 'Boletines', 'nombre': 'Boletín de básica primaria', 'marca': 'boletin_primaria', 'firma': 'boletin',
         'detalle': 'De periodo y final.', 'enlaces': [('Generar', _url('notas:selector_boletin'))]},
        {'grupo': 'Boletines', 'nombre': 'Boletín de básica secundaria y media', 'marca': 'boletin_secundaria',
         'firma': 'boletin', 'detalle': 'De periodo y final.', 'enlaces': [('Generar', _url('notas:selector_boletin'))]},
    ]
    comunes = [
        ('Boletines', 'Opciones de todos los boletines', None, None,
         ('Foto del estudiante: ' + ('sí' if colegio.mostrar_foto_estudiante_boletin else 'no') +
          ' · Firma de rectoría: ' + ('sí' if colegio.mostrar_firma_rector_boletin else 'no') + '.'),
         [('Cambiar', _url('notas:encabezado_documentos') + '#boletines'),
          ('Escala y porcentajes', _url('notas:configuracion_calificaciones'))], None),
        ('Seguimiento', 'Informe parcial (a mitad de periodo)', 'informe_parcial', 'informe_parcial', '',
         [('Reporte parcial', _url('notas:reporte_parcial'))], 'reporte_parcial'),
        ('Seguimiento', 'Observador del estudiante', 'observador', None, '', [], None),
        ('Seguimiento', 'PIAR', 'piar', 'piar', 'Plan Individual de Ajustes Razonables.',
         [('Configuración', _url('piar:configuracion'))], 'piar'),
        ('Certificados', 'Certificados de estudio y de calificaciones', 'certificado', None,
         'Texto «hace constar» o «certifica», quién firma, vigencia.',
         [('Configuración', _url('certificados:configuracion'))], 'certificados'),
        ('Certificados', 'Libro final de calificaciones', 'libro', 'libro', '',
         [('Generar', _url('certificados:libro'))], 'certificados'),
        ('Actas y acuerdos', 'Actas', 'acta', 'acta_comision', 'Comisión de evaluación, consejo y reuniones.',
         [('Ver actas', _url('actas:lista'))], 'actas'),
        ('Actas y acuerdos', 'Acuerdo pedagógico', 'acuerdo', None, 'Tiene además su propio encabezado de calidad.',
         [('Configuración', _url('acuerdos:configuracion'))], 'acuerdos'),
        ('Carnés', 'Carné estudiantil y docente', None, None, 'Diseño, colores, datos, vigencia y reverso (sin marca de agua).',
         [('Diseño del carné', _url('notas:diseno_carnets'))], None),
    ]
    for grupo, nombre, marca, firma, detalle, enlaces, modulo in comunes:
        if modulo and not esta_activo(colegio, modulo):
            continue
        docs.append({'grupo': grupo, 'nombre': nombre, 'marca': marca, 'firma': firma, 'detalle': detalle,
                     'enlaces': [e for e in enlaces if e[1]]})
    elegida = colegio.marca_agua_elegida
    firmas = colegio.firma_director
    vistas = set()
    for d in docs:
        d['firma_repetida'] = d['firma'] in vistas      # una sola casilla por firma (primaria y secundaria la comparten)
        vistas.add(d['firma'])
        d['marca_activa'] = elegida.get(d['marca'], False) if d['marca'] else None
        d['firma_activa'] = firmas.get(d['firma'], False) if d['firma'] else None
    return docs


@admin_requerido
def documentos_colegio(request):
    colegio = getattr(request, 'colegio', None)
    if colegio is None:
        return HttpResponseNotFound('<h1>Colegio no configurado</h1>')
    if request.method == 'POST' and request.POST.get('accion') == 'rectoria':
        from django.utils.html import strip_tags
        nombre = ' '.join(strip_tags(request.POST.get('nombre_rector') or '').split())[:255]
        trato = request.POST.get('trato_rector') or ''
        colegio.nombre_rector = nombre or None
        colegio.trato_rector = trato if trato in dict(colegio.TRATOS_RECTOR) else ''
        colegio.save(update_fields=['nombre_rector', 'trato_rector'])
        messages.success(request, f'Rectoría guardada: en los documentos sale «{colegio.cargo_rector}».')
        return redirect('notas:documentos_colegio')
    if request.method == 'POST':
        # Solo se tocan las claves que se muestran (un módulo apagado conserva lo que tenía).
        visibles = {d['marca'] for d in _documentos(colegio) if d['marca']}
        firmas_visibles = {d['firma'] for d in _documentos(colegio) if d['firma']}
        marcas = dict(colegio.marca_agua_elegida)
        for clave, _, _ in MARCA_AGUA_DOCUMENTOS:
            if clave in visibles:
                marcas[clave] = request.POST.get(f'marca_doc_{clave}') == 'on'
        firmas = dict(colegio.firma_director)
        for clave, _, _ in FIRMA_DIRECTOR_DOCUMENTOS:
            if clave in firmas_visibles:
                firmas[clave] = request.POST.get(f'firma_director_{clave}') == 'on'
        colegio.marca_agua_documentos = marcas
        colegio.firmas_director = firmas
        colegio.save(update_fields=['marca_agua_documentos', 'firmas_director'])
        messages.success(request, 'Listo: los documentos ya salen así.')
        return redirect('notas:documentos_colegio')
    docs = _documentos(colegio)
    grupos = []
    for d in docs:
        if not grupos or grupos[-1]['nombre'] != d['grupo']:
            grupos.append({'nombre': d['grupo'], 'docs': []})
        grupos[-1]['docs'].append(d)
    lineas = [getattr(colegio, f'linea_encabezado_{k}') for k in range(1, 6)]
    return render(request, 'notas/admin_tools/documentos_colegio.html', {
        'colegio': colegio, 'grupos': grupos, 'lineas_encabezado': [x for x in lineas if x],
        'nombre_marca': dict(colegio._meta.get_field('marca_agua').choices).get(colegio.marca_agua, ''),
        'page_title': 'Documentos'})


# ---------------------------------------------------------------------------
# Diseño del boletín de preescolar por dimensiones
# ---------------------------------------------------------------------------
def _diseno_desde_post(post):
    from ..boletin import dimensiones
    return dimensiones.limpiar_diseno({
        'docente': post.get('docente') == 'on', 'fallas': post.get('fallas') == 'on',
        'horas': post.get('horas') == 'on', 'leyenda': post.get('leyenda') == 'on',
        'puesto': post.get('puesto') == 'on',
        'desempeno': post.get('desempeno'), 'imagen': post.get('imagen'),
        'indicadores': post.get('indicadores'), 'por_fila': post.get('por_fila'),
        'color': '' if post.get('sin_color') == 'on' else post.get('color'),
        'titulo': post.get('titulo'), 'etiqueta': post.get('etiqueta'),
    })


def _muestra(request, colegio, diseno_guardar):
    """PDF con datos inventados y el diseño dado (guardado o no)."""
    import datetime
    from decimal import Decimal
    from types import SimpleNamespace

    from django.http import HttpResponse
    from django.template.loader import render_to_string
    from weasyprint import HTML

    from ..anos import ano_vigente
    from ..boletin import dimensiones
    original = colegio.diseno_preescolar
    colegio.diseno_preescolar = diseno_guardar
    ejemplos = [
        ('Dimensión Cognitiva', 'SUPERIOR', 0, 5, ['Clasifica objetos por color, forma y tamaño']),
        ('Dimensión Comunicativa', 'ALTO', 1, 5, ['Expresa sus ideas con claridad ante sus compañeros']),
        ('Dimensión Corporal', 'SUPERIOR', 0, 2, ['Coordina movimientos al saltar, correr y lanzar']),
        ('Dimensión Socioafectiva', 'ALTO', 0, 2, ['Comparte y respeta los turnos de juego']),
        ('Dimensión Estética', 'BASICO', 0, 2, ['Disfruta pintar y crear con diferentes materiales']),
        ('Comportamiento', 'ALTO', 0, 0, []),
    ]
    if dimensiones.limpiar_diseno(diseno_guardar)['etiqueta'] != 'DIMENSION':
        # Un colegio que trabaja por áreas ve nombres de áreas en la muestra.
        areas = ['Matemáticas', 'Lengua castellana', 'Educación física', 'Ciencias naturales', 'Artística']
        ejemplos = [(areas[i], *e[1:]) for i, e in enumerate(ejemplos[:5])] + ejemplos[5:]
    dims = []
    for nombre, v, fallas, ih, logros in ejemplos:
        dims.append({
            'nombre': nombre, 'docente_nombre': 'Docente de ejemplo', 'inasistencias': fallas, 'ih': ih, 'v_n': v,
            'desempeno_txt': dimensiones.NOMBRES[v], 'letra': dimensiones.LETRAS[v],
            'def': {'SUPERIOR': Decimal('4.8'), 'ALTO': Decimal('4.3'), 'BASICO': Decimal('3.5')}.get(v),
            'logros': [SimpleNamespace(descripcion=t) for t in logros],
            'observacion': 'Participa con entusiasmo en las actividades.' if v == 'SUPERIOR' else '',
            'imagen': dimensiones.dibujo(dimensiones.tipo_de_dimension(nombre)),
            'es_comportamiento': dimensiones.es_comportamiento(nombre),
        })
    estudiante = SimpleNamespace(user=SimpleNamespace(first_name='Estudiante', last_name='De Ejemplo'))
    boletin = {'estudiante': estudiante, 'dimensiones': dims, 'filas_dimensiones': dimensiones.en_filas(dims, 2),
               'observacion_general': 'Texto de ejemplo para las observaciones generales.',
               'promedio_general': Decimal('4.34'), 'puesto': 3}
    curso = SimpleNamespace(nombre='Transición A', sede=None, nivel='PRE', director_grado=None)
    periodo = SimpleNamespace(get_nombre_display='Primer periodo', ano_lectivo=ano_vigente(colegio))
    hoy = datetime.date.today()
    try:
        html = render_to_string(dimensiones.plantilla(colegio), {
            'boletines': [boletin], 'curso': curso, 'periodo': periodo, 'colegio': colegio,
            'escala_caritas': dimensiones.ESCALA_CARITAS, 'dz': dimensiones.diseno(colegio),
            'letras': dimensiones.LETRAS, 'fecha_informe': f'{hoy.day:02d}/{hoy.month:02d}/{hoy.year}'})
    finally:
        colegio.diseno_preescolar = original
    pdf = HTML(string=html, base_url=request.build_absolute_uri()).write_pdf()
    respuesta = HttpResponse(pdf, content_type='application/pdf')
    respuesta['Content-Disposition'] = 'inline; filename="muestra_boletin_preescolar.pdf"'
    return respuesta


@admin_requerido
def diseno_preescolar(request):
    from ..boletin import dimensiones
    colegio = getattr(request, 'colegio', None)
    if colegio is None:
        return HttpResponseNotFound('<h1>Colegio no configurado</h1>')
    if request.method == 'POST':
        nuevo = _diseno_desde_post(request.POST)
        if request.POST.get('accion') == 'muestra':
            return _muestra(request, colegio, nuevo)
        formato = request.POST.get('formato')
        colegio.diseno_preescolar = nuevo
        campos = ['diseno_preescolar']
        if formato in dict(colegio.FORMATO_PREESCOLAR):
            colegio.formato_boletin_preescolar = formato
            campos.append('formato_boletin_preescolar')
        colegio.save(update_fields=campos)
        messages.success(request, 'Diseño del boletín de preescolar guardado.')
        return redirect('notas:diseno_preescolar')
    if request.GET.get('muestra') == '1':
        return _muestra(request, colegio, colegio.diseno_preescolar)
    return render(request, 'notas/admin_tools/diseno_preescolar.html', {
        'colegio': colegio, 'dz': dimensiones.diseno(colegio), 'page_title': 'Boletín de preescolar',
        'OPC_DESEMPENO': dimensiones.OPCIONES_DESEMPENO, 'OPC_IMAGEN': dimensiones.OPCIONES_IMAGEN,
        'OPC_INDICADORES': dimensiones.OPCIONES_INDICADORES, 'OPC_POR_FILA': dimensiones.OPCIONES_POR_FILA,
        'OPC_ETIQUETA': dimensiones.OPCIONES_ETIQUETA,
        'propia': dimensiones.plantilla(colegio) != 'notas/boletin/boletin_prescolar_dimensiones_pdf.html',
    })
