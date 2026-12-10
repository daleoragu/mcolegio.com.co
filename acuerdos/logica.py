"""Lo que hace el acuerdo pedagógico: armarlo desde la planilla, guardarlo, revisarlo y el PDF."""
from decimal import Decimal

from django.template.loader import render_to_string
from django.utils import timezone

from notas.models import Docente, IndicadorLogroPeriodo
from notas.permisos import es_admin
from notas.planillas.columnas import configuracion as config_notas, plan_completo
from notas.planillas.excel import _mezclar, aprobacion_de, color_componente, escala_de

from .models import AcuerdoPedagogico, ConfiguracionAcuerdo

LARGO_TEXTO = 4000      # cada sección
LARGO_DETALLE = 600     # lo que va al lado de un componente, nodo o nota
LARGO_CANTIDAD = 30     # «3», «3 a 4», «una por semana»…


def config_de(colegio):
    config, _ = ConfiguracionAcuerdo.objects.get_or_create(colegio=colegio)
    return config


def _pct(v):
    return format(Decimal(v).normalize(), 'f')


def clave(*partes, cuadro=''):
    """La clave del texto en el detalle: 'comp|SABER', 'nodo|SABER|Tareas'… El segundo cuadro y los demás
    llevan su clave adelante: 'c2~comp|SABER'."""
    base = '|'.join(str(p) for p in partes)
    return f'{cuadro}~{base}' if cuadro else base


def clave_valida(k, config):
    cabeza, sep, resto = k.partition('|')
    cuadro, _, nivel = cabeza.rpartition('~')
    return bool(sep and resto) and nivel in config.lista_niveles() and cuadro in {c for c, _ in config.lista_cuadros()}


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


def estructura(asignacion, periodo, detalle=None, bn=False, config=None):
    """Los componentes con su porcentaje, sus nodos y sus notas, como están en la planilla, y al lado
    de cada uno el texto del docente.

    [{'codigo', 'nombre', 'peso', 'color', 'claro', 'texto',
      'nodos': [{'nombre', 'peso', 'texto', 'notas': [{'nombre', 'texto'}]}],
      'notas': [{'nombre', 'texto'}]   (las del componente sin nodos)}]
    """
    detalle = detalle or {}
    config = config or config_de(asignacion.colegio)
    cuadros, niveles = config.lista_cuadros(), config.lista_niveles()
    fijos = config.textos_componentes or {}

    def textos(*partes):
        """Lo del docente en cada cuadro: 'texto' (el primero), 'textos' [{'titulo','clave','texto'}] y 'hay'."""
        escribe = partes[0] in niveles
        lista = [{'titulo': t, 'clave': clave(*partes, cuadro=c),
                  'texto': detalle.get(clave(*partes, cuadro=c), '') if escribe else ''} for c, t in cuadros]
        con_texto = [x for x in lista if x['texto']]
        resumen = '; '.join((f"{x['titulo'].lower()}: " if len(lista) > 1 else '') + x['texto'].strip().rstrip('.')
                            for x in con_texto)
        return {'texto': lista[0]['texto'], 'textos': lista, 'hay': bool(con_texto), 'resumen': resumen,
                'escribe': escribe}

    def cantidad(n, *partes):
        """Cuántas notas lleva (aproximado): lo que escribió el docente o, si no, las de la planilla."""
        k = clave('cant', *partes)
        propio = (detalle.get(k) or '').strip()
        valor = propio or (str(n) if n else '')
        if not valor:
            texto = ''
        elif 'nota' in valor.lower():
            texto = valor
        else:
            texto = f"aprox. {valor} {'nota' if valor == '1' else 'notas'}"
        return {'cant_clave': k, 'cant_propia': propio, 'cant_planilla': n, 'cant_texto': texto}

    plan = plan_completo(asignacion, periodo, config=config_notas(asignacion.colegio))
    salida = []
    for k, (codigo, d) in enumerate(plan.items()):
        color = '#' + color_componente(k)
        nota = lambda col: {'nombre': col, **textos('nota', codigo, col)}  # noqa: E731
        comp = {'codigo': codigo, 'nombre': d['nombre'], 'peso': _pct(d['peso']), 'fijo': fijos.get(codigo, ''),
                'color': '#000000' if bn else color, 'claro': '#ffffff' if bn else '#' + _mezclar(color[1:], 0.88),
                **textos('comp', codigo), 'nodos': [], 'notas': []}
        if d.get('nodos'):
            for nombre, peso in d['nodos']:
                notas = [nota(c) for c, n in zip(d['columnas'], d['nodos_columnas']) if n == nombre]
                comp['nodos'].append({'nombre': nombre, 'peso': _pct(peso), **textos('nodo', codigo, nombre),
                                      **cantidad(len(notas), codigo, nombre), 'notas': notas})
            comp.update(cantidad(0, codigo))
        else:
            comp['notas'] = [nota(c) for c in d['columnas']]
            comp.update(cantidad(len(comp['notas']), codigo))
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
    textos = dict(acuerdo.textos or {})
    for c, _, _ in config.catalogo():
        if c == 'indicadores':
            continue
        forma, columnas = config.forma_de(c)
        if forma == 'tabla' and f'tab_{c}__0' in datos:
            filas = leer_cuadro(datos, c, len(columnas))
            if filas:
                textos[c] = filas
            else:
                textos.pop(c, None)
        elif f'sec_{c}' in datos:
            texto = (datos.get(f'sec_{c}') or '').strip()[:LARGO_TEXTO]
            if texto:
                textos[c] = texto
            else:
                textos.pop(c, None)
    # Lo que ya no se ve (otro cuadro u otro nivel que el colegio quitó) se conserva por si lo vuelve a poner.
    detalle = {k: v for k, v in (acuerdo.detalle or {}).items() if not clave_valida(k, config)}
    for k, v in datos.items():
        if '|' in k and clave_valida(k, config):
            v = (v or '').strip()[:LARGO_DETALLE]
            if v:
                detalle[k] = v
    # Cuántas notas (aproximado) de cada componente o nodo: vacío = las de la planilla.
    for k, v in datos.items():
        if k.startswith('cant|') and k.count('|') in (1, 2):
            v = (v or '').strip()[:LARGO_CANTIDAD]
            if v:
                detalle[k] = v
            else:
                detalle.pop(k, None)
    acuerdo.textos, acuerdo.detalle = textos, detalle
    if (config.docente_escoge_notas or es_admin(request)) and 'notas' in datos:
        acuerdo.mostrar_notas = {'si': True, 'no': False}.get(datos.get('notas'))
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


def leer_cuadro(datos, c, n_columnas):
    """Las filas de una sección en cuadro: los campos tab_<c>__<columna> vienen en listas del mismo largo."""
    lee = datos.getlist if hasattr(datos, 'getlist') else (lambda k: datos.get(k) or [])
    columnas = [[(v or '').strip()[:LARGO_DETALLE] for v in lee(f'tab_{c}__{i}')] for i in range(n_columnas)]
    filas = [list(f) for f in zip(*columnas)] if columnas else []
    return [f for f in filas if any(f)][:60]


def contenido(valor, forma, columnas):
    """Lo guardado en una sección, como lo pide su forma: texto, lista de renglones o filas del cuadro.
    Si el colegio cambió la forma después, se convierte lo que haya."""
    if isinstance(valor, list):
        filas = [[str(x) for x in f] if isinstance(f, list) else [str(f)] for f in valor]
        if forma == 'tabla':
            n = len(columnas)
            return [(f + [''] * n)[:n] for f in filas]
        renglones = [' · '.join(x for x in f if x) for f in filas]
        return renglones if forma == 'lista' else '\n'.join(renglones)
    texto = valor or ''
    if forma == 'lista':
        return [r.strip(' -•*\t') for r in texto.splitlines() if r.strip(' -•*\t')]
    if forma == 'tabla':
        return [([r] + [''] * len(columnas))[:len(columnas)] for r in texto.splitlines() if r.strip()]
    return texto


def secciones_de(config, textos, asignacion, periodo):
    """Las secciones activas, cada una con su forma y lo que tiene:
    [{'clave', 'titulo', 'ayuda', 'forma', 'columnas', 'texto', 'items', 'filas', 'vacia'}]"""
    ayudas = {c: a for c, _, a in config.catalogo()}
    salida = []
    for c, titulo in config.secciones_activas():
        forma, columnas = config.forma_de(c)
        s = {'clave': c, 'titulo': titulo, 'ayuda': ayudas.get(c, ''), 'forma': forma, 'columnas': columnas,
             'texto': '', 'items': [], 'filas': []}
        if c == 'indicadores':
            s['items'] = [i.descripcion for i in indicadores(asignacion, periodo)]
        else:
            valor = contenido((textos or {}).get(c), forma, columnas)
            s[{'texto': 'texto', 'lista': 'items', 'tabla': 'filas'}[forma]] = valor
        s['vacia'] = not (s['texto'] or s['items'] or s['filas'])
        salida.append(s)
    return salida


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


def ver_notas(acuerdo, config):
    """¿Salen las notas planeadas (Taller 1, Quiz…)? Lo del colegio, salvo que deje decidir al docente."""
    if config.docente_escoge_notas and acuerdo is not None and acuerdo.mostrar_notas is not None:
        return acuerdo.mostrar_notas
    return config.mostrar_notas


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------
def datos_pdf(asignacion, periodo, acuerdo, config, estilo=None, bn=None):
    """Lo que necesita la plantilla del PDF para una asignatura."""
    bn = config.blanco_negro if bn is None else bn
    estilo = estilo or (acuerdo.estilo if acuerdo and acuerdo.estilo else '') or config.estilo
    textos = (acuerdo.textos if acuerdo else None) or {}
    secciones = secciones_de(config, textos, asignacion, periodo)
    escala = escala_de(asignacion.colegio, asignacion)
    componentes = estructura(asignacion, periodo, acuerdo.detalle if acuerdo else {}, bn=bn, config=config)
    notas = ver_notas(acuerdo, config)
    return {
        'asignacion': asignacion, 'periodo': periodo, 'acuerdo': acuerdo, 'estilo': estilo,
        'componentes': componentes,
        'filas': filas_tabla(componentes, notas),
        'ver_notas': notas,
        'ver_cantidad': not notas and config.cantidad_notas,
        'hay_nodos': any(c['nodos'] for c in componentes),
        'cuadros': config.lista_cuadros(),
        'varios': len(config.lista_cuadros()) > 1,
        'niveles': config.lista_niveles(),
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
