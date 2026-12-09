"""Lo que hace el acuerdo pedagógico: armarlo desde la planilla, guardarlo, revisarlo y el PDF."""
from decimal import Decimal

from django.template.loader import render_to_string
from django.utils import timezone

from notas.models import Docente, IndicadorLogroPeriodo
from notas.permisos import es_admin
from notas.planillas.columnas import configuracion as config_notas, plan_completo
from notas.planillas.excel import _mezclar, aprobacion_de, color_componente, escala_de

from .models import SECCIONES, AcuerdoPedagogico, ConfiguracionAcuerdo

LARGO_TEXTO = 4000      # cada sección
LARGO_DETALLE = 600     # lo que va al lado de un componente, nodo o nota


def config_de(colegio):
    config, _ = ConfiguracionAcuerdo.objects.get_or_create(colegio=colegio)
    return config


def _pct(v):
    return format(Decimal(v).normalize(), 'f')


def clave(*partes):
    return '|'.join(str(p) for p in partes)


def acuerdo_de(asignacion, periodo, crear=False):
    """El acuerdo de esa asignatura en ese periodo. Con crear=True, si no existe se crea con los
    textos por defecto del colegio."""
    acuerdo = AcuerdoPedagogico.objects.filter(asignacion=asignacion, periodo=periodo).first()
    if acuerdo is None and crear:
        config = config_de(asignacion.colegio)
        acuerdo = AcuerdoPedagogico.objects.create(
            colegio=asignacion.colegio, asignacion=asignacion, periodo=periodo,
            textos={k: v for k, v in (config.textos_por_defecto or {}).items() if v})
    return acuerdo


def estructura(asignacion, periodo, detalle=None, bn=False):
    """Los componentes con su porcentaje, sus nodos y sus notas, como están en la planilla, y al lado
    de cada uno el texto del docente.

    [{'codigo', 'nombre', 'peso', 'color', 'claro', 'texto',
      'nodos': [{'nombre', 'peso', 'texto', 'notas': [{'nombre', 'texto'}]}],
      'notas': [{'nombre', 'texto'}]   (las del componente sin nodos)}]
    """
    detalle = detalle or {}
    plan = plan_completo(asignacion, periodo, config=config_notas(asignacion.colegio))
    salida = []
    for k, (codigo, d) in enumerate(plan.items()):
        color = '#' + color_componente(k)
        nota = lambda col: {'nombre': col, 'texto': detalle.get(clave('nota', codigo, col), '')}  # noqa: E731
        comp = {'codigo': codigo, 'nombre': d['nombre'], 'peso': _pct(d['peso']),
                'color': '#000000' if bn else color, 'claro': '#ffffff' if bn else '#' + _mezclar(color[1:], 0.88),
                'texto': detalle.get(clave('comp', codigo), ''), 'nodos': [], 'notas': []}
        if d.get('nodos'):
            for nombre, peso in d['nodos']:
                comp['nodos'].append({
                    'nombre': nombre, 'peso': _pct(peso), 'texto': detalle.get(clave('nodo', codigo, nombre), ''),
                    'notas': [nota(c) for c, n in zip(d['columnas'], d['nodos_columnas']) if n == nombre]})
        else:
            comp['notas'] = [nota(c) for c in d['columnas']]
        salida.append(comp)
    return salida


def filas_tabla(componentes, con_notas=True):
    """Las filas de la tabla clásica, con lo que abre cada celda combinada:
    [{'comp': comp|None, 'span_comp', 'abre_nodo': bool, 'nodo': nodo|None, 'span_nodo', 'nota': nota|None}]."""
    filas = []
    for comp in componentes:
        propias = []
        for nodo in comp['nodos'] or [None]:
            notas = (nodo['notas'] if nodo else comp['notas']) if con_notas else []
            for i, nota in enumerate(notas or [None]):
                propias.append({'comp': None, 'span_comp': 0, 'abre_nodo': i == 0, 'nodo': nodo,
                                'span_nodo': max(1, len(notas)), 'nota': nota})
        propias[0]['comp'], propias[0]['span_comp'] = comp, len(propias)
        filas += propias
    return filas


def indicadores(asignacion, periodo):
    return IndicadorLogroPeriodo.objects.filter(asignacion=asignacion, periodo=periodo).order_by('id')


# ---------------------------------------------------------------------------
# Quién puede qué
# ---------------------------------------------------------------------------
def es_su_asignacion(request, asignacion):
    return bool(asignacion.docente_id and asignacion.docente.user_id == request.user.id)


def puede_ver(request, asignacion):
    return es_admin(request) or es_su_asignacion(request, asignacion)


def puede_editar(request, acuerdo, config):
    """El administrador siempre; el docente, salvo mientras está en revisión."""
    if es_admin(request):
        return True
    if not es_su_asignacion(request, acuerdo.asignacion):
        return False
    return not (config.requiere_aprobacion and acuerdo.estado == AcuerdoPedagogico.ENVIADO)


def docente_actual(request):
    return Docente.objects.filter(user=request.user, colegio=request.colegio).first()


# ---------------------------------------------------------------------------
# Guardar
# ---------------------------------------------------------------------------
def guardar(request, acuerdo, config, datos):
    """Guarda los textos que vienen del formulario. Devuelve los mensajes para el usuario."""
    avisos = []
    claves_validas = {c for c, _, _ in SECCIONES if c != 'indicadores'}
    textos = dict(acuerdo.textos or {})
    for c in claves_validas:
        if f'sec_{c}' in datos:
            texto = (datos.get(f'sec_{c}') or '').strip()[:LARGO_TEXTO]
            if texto:
                textos[c] = texto
            else:
                textos.pop(c, None)
    detalle = {}
    for k, v in datos.items():
        if k.startswith(('comp|', 'nodo|', 'nota|')):
            v = (v or '').strip()[:LARGO_DETALLE]
            if v:
                detalle[k] = v
    acuerdo.textos, acuerdo.detalle = textos, detalle
    estilo = datos.get('estilo', '')
    if config.docente_escoge_estilo or es_admin(request):
        acuerdo.estilo = estilo if estilo in dict(acuerdo._meta.get_field('estilo').choices) else ''
    # Un acuerdo ya aprobado que el docente cambia vuelve a revisión.
    if (config.requiere_aprobacion and not es_admin(request)
            and acuerdo.estado in (AcuerdoPedagogico.APROBADO, AcuerdoPedagogico.DEVUELTO)):
        if acuerdo.estado == AcuerdoPedagogico.APROBADO:
            avisos.append('El acuerdo estaba aprobado: con los cambios vuelve a quedar en elaboración. '
                          'Envíelo otra vez a revisión.')
        acuerdo.estado = AcuerdoPedagogico.BORRADOR
    acuerdo.save()
    _guardar_indicadores(acuerdo, datos)
    return avisos


def _guardar_indicadores(acuerdo, datos):
    """Los indicadores del periodo (los mismos del boletín): editar, quitar (si se vacían) y agregar."""
    for ind in indicadores(acuerdo.asignacion, acuerdo.periodo):
        k = f'ind_{ind.id}'
        if k in datos:
            texto = (datos.get(k) or '').strip()
            if not texto:
                ind.delete()
            elif texto != ind.descripcion:
                ind.descripcion = texto
                ind.save(update_fields=['descripcion'])
    lista = datos.getlist('ind_nuevo') if hasattr(datos, 'getlist') else [datos.get('ind_nuevo', '')]
    for texto in lista:
        texto = (texto or '').strip()
        if texto:
            IndicadorLogroPeriodo.objects.create(colegio=acuerdo.colegio, asignacion=acuerdo.asignacion,
                                                 periodo=acuerdo.periodo, descripcion=texto)


# ---------------------------------------------------------------------------
# Revisión
# ---------------------------------------------------------------------------
def enviar(acuerdo):
    acuerdo.estado, acuerdo.enviado, acuerdo.comentario = AcuerdoPedagogico.ENVIADO, timezone.now(), ''
    acuerdo.save(update_fields=['estado', 'enviado', 'comentario', 'actualizado'])


def retirar(acuerdo):
    acuerdo.estado = AcuerdoPedagogico.BORRADOR
    acuerdo.save(update_fields=['estado', 'actualizado'])


def cargo_de(usuario, colegio):
    from notas.models.perfiles import AdministradorColegio
    adm = AdministradorColegio.objects.filter(user=usuario, colegio=colegio, activo=True).first()
    return adm.get_cargo_display() if adm else ''


def aprobar(acuerdo, usuario):
    acuerdo.estado, acuerdo.revisado_por, acuerdo.revisado = AcuerdoPedagogico.APROBADO, usuario, timezone.now()
    acuerdo.cargo_revisor, acuerdo.comentario = cargo_de(usuario, acuerdo.colegio), ''
    acuerdo.save()


def devolver(acuerdo, usuario, comentario):
    acuerdo.estado, acuerdo.revisado_por, acuerdo.revisado = AcuerdoPedagogico.DEVUELTO, usuario, timezone.now()
    acuerdo.comentario = (comentario or '').strip()[:1500]
    acuerdo.save()


def visible_para_estudiantes(acuerdo, config):
    """Al estudiante y su familia les llega cuando está aprobado (o, si el colegio no aprueba, cuando
    el docente escribió algo)."""
    if acuerdo is None:
        return False
    if config.requiere_aprobacion:
        return acuerdo.aprobado
    return bool(acuerdo.textos or acuerdo.detalle)


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------
def datos_pdf(asignacion, periodo, acuerdo, config, estilo=None, bn=None):
    """Lo que necesita la plantilla del PDF para una asignatura."""
    bn = config.blanco_negro if bn is None else bn
    estilo = estilo or (acuerdo.estilo if acuerdo and acuerdo.estilo else '') or config.estilo
    textos = (acuerdo.textos if acuerdo else None) or {}
    secciones = []
    for c, titulo in config.secciones_activas():
        if c == 'indicadores':
            items = [i.descripcion for i in indicadores(asignacion, periodo)]
            secciones.append({'clave': c, 'titulo': titulo, 'items': items, 'texto': ''})
        else:
            secciones.append({'clave': c, 'titulo': titulo, 'texto': textos.get(c, ''), 'items': []})
    escala = escala_de(asignacion.colegio, asignacion)
    componentes = estructura(asignacion, periodo, acuerdo.detalle if acuerdo else {}, bn=bn)
    return {
        'asignacion': asignacion, 'periodo': periodo, 'acuerdo': acuerdo, 'estilo': estilo,
        'componentes': componentes,
        'filas': filas_tabla(componentes, config.mostrar_notas),
        'hay_nodos': any(c['nodos'] for c in componentes),
        'total': _pct(sum((Decimal(c['peso']) for c in componentes), Decimal('0'))),
        'secciones': secciones,
        'escala': [{'desde': a, 'hasta': b, 'nombre': n} for a, b, n in escala],
        'aprobacion': aprobacion_de(asignacion.colegio, asignacion),
        'docente': asignacion.docente.user.get_full_name() if asignacion.docente_id else '',
        'borrador': config.requiere_aprobacion and not (acuerdo and acuerdo.aprobado),
    }


def generar_pdf(request, colegio, piezas, config, bn=None):
    """Bytes del PDF: una o varias asignaturas (piezas = [datos_pdf(...)]), cada una desde su página."""
    from weasyprint import HTML
    bn = config.blanco_negro if bn is None else bn
    html = render_to_string('acuerdos/pdf.html', {
        'colegio': colegio, 'config': config, 'piezas': piezas, 'bn': bn, 'generado': timezone.localtime(),
    })
    return HTML(string=html, base_url=request.build_absolute_uri('/')).write_pdf()
