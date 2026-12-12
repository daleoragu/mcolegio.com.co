# notas/views/promocion_views.py
"""Promoción de fin de año: pasar a cada estudiante al curso que le toca.

Cómo decide, curso por curso:
  * Curso con grado: los promovidos pasan al curso del grado siguiente con el
    mismo subgrupo (601 -> 701), o al único curso de ese grado si hay uno solo.
    Si no se puede saber, se pregunta. Undécimo se gradúa.
  * Curso sin grado (los que se crearon antes, como «PRIMERO» o «SEGUNDO»): se
    pregunta a qué curso pasan. No se adivina por el nombre.
  * Los no promovidos se quedan en el mismo curso.

Quién pasa y quién no lo sugiere el boletín final (la regla de «máximo de
áreas reprobadas» del colegio), pero el administrador decide estudiante por
estudiante: la comisión de evaluación puede haber decidido otra cosa.

Antes de mover a nadie se escribe el historial del año. Con eso el boletín de
ese año sigue saliendo con quienes de verdad estuvieron en cada curso, y la
promoción se puede deshacer.
"""
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponseNotFound
from django.shortcuts import redirect, render
from django.urls import reverse

from ..models import Curso, Estudiante, HistorialMatricula, PeriodoAcademico
from ..models.perfiles import NOMBRE_GRADO
from ..permisos import es_admin, es_admin_usuario

GRADUAR = 'GRADUAR'
ELEGIBLES = ('PROMOVIDO', 'NO_PROMOVIDO', 'RETIRADO')


def es_personal_admin(user):
    return es_admin_usuario(user)


# ---------------------------------------------------------------------------
# Lógica pura: qué le pasa a un estudiante. Sin base de datos, para probarla.
# ---------------------------------------------------------------------------

def resolver(resultado, curso_origen, destino):
    """(resultado_final, curso_donde_queda, sigue_activo).

    destino: el curso al que pasan los promovidos de su curso, o GRADUAR.
    """
    if resultado == 'RETIRADO':
        return 'RETIRADO', curso_origen, False
    if resultado == 'NO_PROMOVIDO':
        return 'NO_PROMOVIDO', curso_origen, True
    if destino == GRADUAR:
        # El graduado conserva su curso y queda inactivo: no aparece en las
        # listas del año nuevo, pero sus boletines siguen ahí.
        return 'GRADUADO', curso_origen, False
    return 'PROMOVIDO', destino, True


def _orden_curso(c):
    return (c.grado is None, c.grado if c.grado is not None else 0, c.orden, c.nombre)


def _anos(colegio):
    anos = sorted(set(PeriodoAcademico.objects.filter(colegio=colegio)
                      .values_list('ano_lectivo', flat=True)), reverse=True)
    return anos


def _ano_por_defecto(colegio, anos):
    """El año que están cursando los estudiantes (el que hay que promover), no el último con periodos:
    si ya se crearon los periodos del año siguiente, antes la pantalla proponía ese y la promoción
    quedaba escrita con un año de más."""
    from django.db.models import Count
    cursando = (Estudiante.objects.filter(colegio=colegio, is_active=True, curso__isnull=False, ano_curso__in=anos)
                .values('ano_curso').annotate(n=Count('id')).order_by('ano_curso'))
    sin_promover = [c['ano_curso'] for c in cursando
                    if not HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo=c['ano_curso']).exists()]
    if sin_promover:
        return sin_promover[0]
    from ..anos import ano_vigente
    vigente = ano_vigente(colegio)
    if vigente in anos:
        return vigente
    return anos[0] if anos else 0


def promocion_corrida(colegio, ano):
    """Si la promoción del año siguiente parece ser la de `ano` (no hay notas en ese año siguiente y sí en
    `ano`, y `ano` no tiene promoción), devuelve ese año siguiente; si no, None."""
    from ..models import Calificacion
    siguiente = ano + 1
    if (HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo=siguiente).exists()
            and not HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo=ano).exists()
            and not HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo__gt=siguiente).exists()
            and Calificacion.objects.filter(colegio=colegio, periodo__ano_lectivo=ano).exists()
            and not Calificacion.objects.filter(colegio=colegio, periodo__ano_lectivo=siguiente).exists()):
        return siguiente
    return None


def _cambiar_ano(request, colegio, ano, anos, url_ano):
    """Pasa una promoción ya hecha a otro año (la que quedó escrita, por ejemplo, como 2027 siendo 2026)."""
    try:
        nuevo = int(request.POST.get('ano_nuevo') or 0)
    except ValueError:
        nuevo = 0
    historial = list(HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo=ano).select_related('estudiante'))
    if not historial or nuevo not in anos or nuevo == ano:
        messages.error(request, 'Escoja un año válido.')
        return redirect(url_ano)
    if HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo__gt=ano).exists():
        messages.error(request, f'Ya se hizo la promoción de un año posterior a {ano}: no se puede cambiar.')
        return redirect(url_ano)
    if HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo=nuevo).exists():
        messages.error(request, f'Ya hay una promoción de {nuevo}.')
        return redirect(url_ano)
    delta = nuevo - ano
    estudiantes = []
    for h in historial:
        h.ano_lectivo = nuevo
        e = h.estudiante
        if e.ano_curso in (ano, ano + 1):
            e.ano_curso += delta
            estudiantes.append(e)
    with transaction.atomic():
        HistorialMatricula.objects.bulk_update(historial, ['ano_lectivo'])
        Estudiante.objects.bulk_update(estudiantes, ['ano_curso'])
    messages.success(request, f'La promoción quedó como la de {nuevo}: {len(historial)} estudiante(s) cursaron '
                              f'{nuevo} y quedan matriculados para {nuevo + 1}.')
    return redirect(reverse('notas:promocion_anual') + f'?ano={nuevo}')


def _sugerencias(colegio, curso, ano):
    """{estudiante_id: {...}} con lo que dice el boletín final de ese año."""
    from ..boletin.logic import get_datos_boletin_final
    try:
        boletines, _ = get_datos_boletin_final(colegio, curso, ano)
    except Exception:
        # Si el boletín no se puede calcular (curso sin materias, por
        # ejemplo), no se sugiere nada y todos arrancan como promovidos.
        return {}
    salida = {}
    for b in boletines:
        sin_notas = not b.get('areas')
        salida[b['estudiante'].id] = {
            'resultado': 'PROMOVIDO' if (sin_notas or b.get('estado_promocion') == 'PROMOVIDO')
                         else 'NO_PROMOVIDO',
            'areas_reprobadas': b.get('areas_reprobadas', 0),
            'motivo': b.get('motivo_promocion', ''),
            'por_comision': b.get('por_comision', False),
            'sin_notas': sin_notas,
        }
    return salida


def _destino_desde_post(valor, cursos_por_id):
    if valor == GRADUAR:
        return GRADUAR
    if valor and valor.isdigit():
        return cursos_por_id.get(int(valor))
    return None


@user_passes_test(es_personal_admin)
def promocion_anual(request):
    colegio = request.colegio
    if not colegio:
        return HttpResponseNotFound('<h1>Colegio no configurado</h1>')

    anos = _anos(colegio)
    try:
        ano = int(request.POST.get('ano') or request.GET.get('ano') or _ano_por_defecto(colegio, anos))
    except ValueError:
        ano = _ano_por_defecto(colegio, anos)
    if not ano:
        messages.error(request, 'El colegio no tiene periodos académicos: no hay año que promover.')
        return redirect('notas:gestion_cursos')

    url_ano = reverse('notas:promocion_anual') + f'?ano={ano}'
    historial = HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo=ano)
    accion = request.POST.get('accion') if request.method == 'POST' else None

    if accion == 'deshacer':
        return _deshacer(request, colegio, ano, url_ano)
    if accion == 'cambiar_ano':
        return _cambiar_ano(request, colegio, ano, anos, url_ano)
    if historial.exists():
        return _resumen(request, colegio, ano, anos, historial)

    cursos = sorted(Curso.objects.filter(colegio=colegio), key=_orden_curso)
    cursos_por_id = {c.id: c for c in cursos}
    # Solo los que cursan ESE año: los matriculados para un año posterior (llegaron o pasaron después de la
    # promoción) no se promueven, y los que siguen en un año anterior esperan la promoción de ese año.
    activos = Estudiante.objects.filter(colegio=colegio, is_active=True, curso__isnull=False)
    atrasados = sorted(set(activos.filter(ano_curso__lt=ano).values_list('ano_curso', flat=True)))
    estudiantes = list(activos.filter(Q(ano_curso=ano) | Q(ano_curso__isnull=True))
                       .select_related('user')
                       .order_by('user__last_name', 'user__first_name'))
    por_curso = {}
    for e in estudiantes:
        por_curso.setdefault(e.curso_id, []).append(e)

    errores = []
    filas = []
    for c in cursos:
        suyos = por_curso.get(c.id, [])
        if not suyos:
            continue
        if accion == 'promover':
            destino = _destino_desde_post(request.POST.get(f'destino_{c.id}'), cursos_por_id)
            sugerencias = {}
        else:
            destino = GRADUAR if c.es_ultimo_grado else c.curso_siguiente_sugerido()
            sugerencias = _sugerencias(colegio, c, ano)
        filas.append({
            'curso': c, 'destino': destino,
            'destino_valor': (GRADUAR if destino == GRADUAR else (destino.id if destino else '')),
            'destino_auto': destino is not None and accion != 'promover',
            'estudiantes': [{
                'e': e,
                'sugerencia': sugerencias.get(e.id),
                'resultado': (request.POST.get(f'resultado_{e.id}') if accion == 'promover'
                              else (sugerencias.get(e.id) or {}).get('resultado', 'PROMOVIDO')),
            } for e in suyos],
        })

    if accion == 'promover':
        for f in filas:
            hay_promovidos = any(x['resultado'] == 'PROMOVIDO' for x in f['estudiantes'])
            if hay_promovidos and f['destino'] is None:
                errores.append(f'Falta decir a qué curso pasan los promovidos de {f["curso"].nombre}.')
            if f['destino'] not in (None, GRADUAR) and f['destino'].id == f['curso'].id and hay_promovidos:
                errores.append(f'Los promovidos de {f["curso"].nombre} no pueden quedarse en el mismo curso: '
                               f'márquelos como «No promovido» o escoja otro curso.')
        if not errores:
            return _aplicar(request, colegio, ano, filas, url_ano)
        for e in errores:
            messages.error(request, e)

    return render(request, 'notas/admin_crud/promocion_anual.html', {
        'titulo': f'Promoción de fin de año {ano}',
        'colegio': colegio, 'ano': ano, 'anos': anos, 'filas': filas,
        'cursos': cursos, 'GRADUAR': GRADUAR,
        'sin_grado': [f['curso'] for f in filas if f['curso'].grado is None],
        'total_estudiantes': sum(len(f['estudiantes']) for f in filas),
        'modo': 'planear', 'atrasados': atrasados, 'corrida': promocion_corrida(colegio, ano),
    })


def _aplicar(request, colegio, ano, filas, url_ano):
    """Escribe el historial y mueve a los estudiantes, todo o nada."""
    conteo = {'PROMOVIDO': 0, 'NO_PROMOVIDO': 0, 'GRADUADO': 0, 'RETIRADO': 0}
    registros, cambiados = [], []
    for f in filas:
        curso = f['curso']
        for x in f['estudiantes']:
            resultado = x['resultado']
            if resultado not in ELEGIBLES:
                # Estudiante que apareció después de abrir la pantalla: no se
                # toca, para no moverlo sin que nadie lo haya visto.
                continue
            e = x['e']
            final, queda_en, activo = resolver(resultado, curso, f['destino'])
            registros.append(HistorialMatricula(
                colegio=colegio, estudiante=e, ano_lectivo=ano,
                curso=curso, curso_nombre=curso.nombre, grado=curso.grado,
                resultado=final,
                curso_destino=queda_en if final == 'PROMOVIDO' else None,
                estaba_activo=e.is_active, registrado_por=request.user))
            e.curso = queda_en
            e.is_active = activo
            # El curso donde queda es el del año siguiente; graduados y retirados se quedan en el de este año.
            e.ano_curso = ano + 1 if activo else ano
            cambiados.append(e)
            conteo[final] += 1

    with transaction.atomic():
        # Primero el historial: si algo falla después, no queda nadie movido
        # sin rastro de dónde estaba.
        HistorialMatricula.objects.bulk_create(registros)
        Estudiante.objects.bulk_update(cambiados, ['curso', 'is_active', 'ano_curso'])

    messages.success(
        request,
        f'Promoción {ano} hecha: {conteo["PROMOVIDO"]} promovido(s), '
        f'{conteo["NO_PROMOVIDO"]} no promovido(s), {conteo["GRADUADO"]} graduado(s), '
        f'{conteo["RETIRADO"]} retirado(s). Los boletines de {ano} siguen saliendo con '
        f'los cursos de ese año.')
    return redirect(url_ano)


def _resumen(request, colegio, ano, anos, historial):
    """Lo que ya se hizo ese año, curso por curso, con la opción de deshacer."""
    filas = {}
    for h in historial.select_related('curso_destino', 'estudiante__user').order_by('curso_nombre'):
        f = filas.setdefault(h.curso_nombre or '(curso borrado)', {
            'curso': h.curso_nombre, 'grado': NOMBRE_GRADO.get(h.grado, '') if h.grado is not None else '',
            'PROMOVIDO': 0, 'NO_PROMOVIDO': 0, 'GRADUADO': 0, 'RETIRADO': 0,
            'destinos': set(), 'no_promovidos': []})
        f[h.resultado] += 1
        if h.curso_destino:
            f['destinos'].add(h.curso_destino.nombre)
        if h.resultado == 'NO_PROMOVIDO':
            f['no_promovidos'].append(str(h.estudiante))
    for f in filas.values():
        f['destinos'] = ', '.join(sorted(f['destinos']))
    posterior = HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo__gt=ano).exists()
    return render(request, 'notas/admin_crud/promocion_anual.html', {
        'titulo': f'Promoción de fin de año {ano}',
        'colegio': colegio, 'ano': ano, 'anos': anos,
        'resumen': list(filas.values()), 'modo': 'hecha',
        'puede_deshacer': not posterior,
        'sin_notas': promocion_corrida(colegio, ano - 1) == ano,
        'anos_para_cambiar': [] if posterior else [
            a for a in anos if a != ano and not HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo=a).exists()],
        'fecha': historial.order_by('registrado').first().registrado,
    })


def _deshacer(request, colegio, ano, url_ano):
    """Devuelve a cada estudiante al curso y estado que tenía antes."""
    historial = list(HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo=ano)
                     .select_related('estudiante'))
    if not historial:
        messages.info(request, f'La promoción {ano} no se ha hecho; no hay nada que deshacer.')
        return redirect(url_ano)
    if HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo__gt=ano).exists():
        messages.error(request, f'Ya se hizo la promoción de un año posterior a {ano}. '
                                f'Deshaga primero esa.')
        return redirect(url_ano)

    estudiantes = []
    for h in historial:
        e = h.estudiante
        if h.curso_id:
            e.curso_id = h.curso_id
        e.is_active = h.estaba_activo
        e.ano_curso = ano
        estudiantes.append(e)
    with transaction.atomic():
        Estudiante.objects.bulk_update(estudiantes, ['curso', 'is_active', 'ano_curso'])
        HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo=ano).delete()
    messages.success(request, f'Se deshizo la promoción {ano}: {len(estudiantes)} estudiante(s) '
                              f'volvieron al curso donde estaban.')
    return redirect(url_ano)


# ---------------------------------------------------------------------------
# Promoción anticipada (Decreto 1290, art. 7): un estudiante, durante el año
# ---------------------------------------------------------------------------
@user_passes_test(es_personal_admin)
def promocion_anticipada(request, estudiante_id):
    import datetime

    from django.shortcuts import get_object_or_404

    from .. import matriculas
    colegio = request.colegio
    est = get_object_or_404(Estudiante.objects.select_related('user', 'curso'), pk=estudiante_id, colegio=colegio)
    volver = reverse('certificados:estudiante', args=[est.id])
    hecha = est.promociones_anticipadas.order_by('-ano_lectivo').first()

    if request.method == 'POST' and request.POST.get('accion') == 'deshacer' and hecha:
        try:
            matriculas.deshacer_anticipada(hecha)
            messages.success(request, f'Se deshizo la promoción anticipada: volvió a {hecha.curso_origen_nombre}.')
        except matriculas.NoSePuede as e:
            messages.error(request, str(e))
        return redirect(volver)

    cursos = list(matriculas.cursos_para_anticipada(est)) if est.curso_id else []
    if request.method == 'POST':
        destino = next((c for c in cursos if str(c.pk) == request.POST.get('destino')), None)
        try:
            fecha = datetime.date.fromisoformat(request.POST.get('fecha') or '')
        except ValueError:
            fecha = None
        if destino is None or fecha is None:
            messages.error(request, 'Escoja el curso al que pasa y la fecha.')
        else:
            try:
                matriculas.promover_anticipadamente(est, destino, fecha, request.POST.get('acta', '').strip(),
                                                    request.POST.get('observacion', '').strip(), request.user)
                messages.success(request, f'{est} quedó en {destino.nombre}. En los certificados de este año sale '
                                          f'que se matriculó en {hecha_txt(est)} y terminó en {destino.nombre}.')
                return redirect(volver)
            except matriculas.NoSePuede as e:
                messages.error(request, str(e))

    return render(request, 'notas/admin_crud/promocion_anticipada.html', {
        'titulo': 'Promoción anticipada', 'est': est, 'cursos': cursos, 'hecha': hecha,
        'ano': matriculas.ano_del_curso(est), 'hoy': datetime.date.today().isoformat(), 'volver': volver,
    })


def hecha_txt(est):
    p = est.promociones_anticipadas.order_by('-ano_lectivo').first()
    return p.curso_origen_nombre if p else ''
