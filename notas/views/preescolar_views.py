"""Valoración de preescolar por dimensiones.

En preescolar no se ponen notas: por cada dimensión y estudiante el docente marca el desempeño (con las
caritas), las fallas y escribe la descripción del niño. Eso es justo lo que sale en el boletín por
dimensiones. Por dentro se guarda como la definitiva del periodo (un valor dentro del rango del desempeño
escogido), así el boletín, la sábana y las estadísticas siguen funcionando sin cambios.

No es una pantalla aparte: «Ingresar notas» reconoce que el curso es de preescolar y muestra las caritas
(o la planilla de notas, si el docente o el colegio trabajan con números). Ver modo_de().
"""
import unicodedata
from decimal import ROUND_HALF_UP, Decimal
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, HttpResponseNotFound
from django.shortcuts import redirect
from django.urls import reverse

from .. import escalas
from ..boletin import dimensiones
from ..models import (Asistencia, AsignacionDocente, Calificacion, Docente, Estudiante, IndicadorLogroPeriodo,
                      InasistenciasManualesPeriodo)
from ..planillas.guardar import LARGO_OBSERVACION, limpiar_observacion
from ..permisos import es_admin

NIVELES = [('SUPERIOR', 'Superior'), ('ALTO', 'Alto'), ('BASICO', 'Básico'), ('BAJO', 'Bajo')]

# Frases de apoyo para la descripción (el docente las ajusta a cada niño).
FRASES = [
    'Participa con entusiasmo en las actividades de clase.',
    'Sigue instrucciones sencillas con facilidad.',
    'Comparte con sus compañeros y respeta los turnos.',
    'Expresa sus ideas y emociones con claridad.',
    'Demuestra curiosidad por explorar su entorno.',
    'Se le recomienda reforzar en casa la lectura de cuentos.',
    'Necesita acompañamiento para terminar sus trabajos a tiempo.',
    'Felicitaciones por su esfuerzo y dedicación.',
]


def _llano(texto):
    texto = unicodedata.normalize('NFKD', texto or '')
    return ''.join(c for c in texto if not unicodedata.combining(c)).upper().strip()


def valor_de_nivel(colegio, nivel, materia_id=None, grado=None):
    """Un valor dentro del rango de ese desempeño (la mitad del rango, a una décima)."""
    for n in escalas.de(colegio).niveles(materia_id, grado):
        if _llano(n.nombre_desempeno) == nivel and n.valor_minimo is not None and n.valor_maximo is not None:
            medio = (Decimal(n.valor_minimo) + Decimal(n.valor_maximo)) / 2
            return medio.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)
    respaldo = {'SUPERIOR': '4.8', 'ALTO': '4.3', 'BASICO': '3.5', 'BAJO': '2.0'}
    return Decimal(respaldo[nivel]) if nivel in respaldo else None


def _asignaciones(request):
    base = (AsignacionDocente.objects.filter(colegio=request.colegio, curso__nivel='PRE')
            .select_related('materia', 'curso', 'docente__user').order_by('curso__nombre', 'materia__nombre'))
    if es_admin(request):
        return base
    docente = Docente.objects.filter(user=request.user, colegio=request.colegio).first()
    return base.filter(docente=docente) if docente else base.none()


def modo_de(request, asignacion, periodo, dz=None):
    """Cómo se valora esta dimensión: «caritas» o «notas» (la planilla con números).

    Manda lo que escoja el docente (?modo=). Si no, se reconoce solo: notas si ya hay notas en la planilla;
    caritas si ya se valoró con caritas; y sin nada todavía, como trabaje el colegio (los que sacan
    «Nota y puesto» en el boletín de preescolar califican con números)."""
    if request.GET.get('modo') in ('caritas', 'notas'):
        return request.GET['modo']
    del_periodo = {'colegio': request.colegio, 'materia': asignacion.materia, 'periodo': periodo,
                   'estudiante__curso': asignacion.curso}
    if Calificacion.objects.filter(notas_detalladas__isnull=False, **del_periodo).exists():
        return 'notas'
    if Calificacion.objects.filter(tipo_nota='PROM_PERIODO', **del_periodo).exists():
        return 'caritas'
    return 'notas' if (dz or dimensiones.diseno(request.colegio))['puesto'] else 'caritas'


def _estudiantes(asignacion):
    return list(Estudiante.objects.filter(colegio=asignacion.colegio, curso=asignacion.curso, is_active=True)
                .select_related('user').order_by('user__last_name', 'user__first_name'))


def contexto_valoracion(request, asignacion, periodo):
    """Lo que necesita notas/partials/_valoracion_preescolar.html."""
    colegio, curso, materia = request.colegio, asignacion.curso, asignacion.materia
    estudiantes = _estudiantes(asignacion)
    proms = {c.estudiante_id: c for c in Calificacion.objects.filter(
        colegio=colegio, materia=materia, periodo=periodo, tipo_nota='PROM_PERIODO', estudiante__in=estudiantes)}
    fallas = dict(InasistenciasManualesPeriodo.objects.filter(
        colegio=colegio, asignacion=asignacion, periodo=periodo).values_list('estudiante_id', 'cantidad'))
    # Las fallas tomadas día a día en «Toma de asistencia»: el boletín usa la mayor entre esas y las escritas aquí.
    from django.db.models import Count
    tomadas = dict(Asistencia.objects.filter(
        colegio=colegio, asignacion=asignacion, estado='A', estudiante__in=estudiantes,
        fecha__range=(periodo.fecha_inicio, periodo.fecha_fin)).values('estudiante_id')
        .annotate(n=Count('id')).values_list('estudiante_id', 'n'))
    esc = escalas.de(colegio)
    filas = []
    for e in estudiantes:
        c = proms.get(e.id)
        nivel = _llano(esc.desempeno(c.valor_nota, materia.id, curso.grado)) if c else ''
        manual, asistencia = fallas.get(e.id, 0), tomadas.get(e.id, 0)
        filas.append({'e': e, 'nivel': nivel, 'obs': c.observacion if c else '', 'fallas': manual,
                      'tomadas': asistencia, 'en_boletin': max(manual, asistencia)})
    return {
        'NIVELES': NIVELES, 'FRASES': FRASES, 'LARGO': LARGO_OBSERVACION, 'dz': dimensiones.diseno(colegio),
        # La nota con que queda cada carita (sale en el boletín si el colegio muestra «Nota y puesto»).
        'valores': {v: str(valor_de_nivel(colegio, v, materia.id, curso.grado)).replace('.', ',') for v, _ in NIVELES},
        'filas': filas,
        'indicadores_texto': list(IndicadorLogroPeriodo.objects.filter(
            colegio=colegio, asignacion=asignacion, periodo=periodo).order_by('id').values_list('descripcion', flat=True)),
        'imagen': dimensiones.imagen_de(materia, materia.nombre),
        'es_comportamiento': dimensiones.es_comportamiento(materia.nombre),
        'marcados': sum(1 for f in filas if f['nivel']),
        'con_notas': Calificacion.objects.filter(
            colegio=colegio, materia=materia, periodo=periodo, estudiante__in=estudiantes,
            notas_detalladas__isnull=False).exists(),
    }


def _guardar(request, asignacion, periodo):
    colegio, curso, materia = request.colegio, asignacion.curso, asignacion.materia
    esc = escalas.de(colegio)
    guardados, sin_desempeno = 0, []
    for e in _estudiantes(asignacion):
        nivel = request.POST.get(f'nivel_{e.id}', '')
        obs = limpiar_observacion(request.POST.get(f'obs_{e.id}', ''))
        prom = Calificacion.objects.filter(colegio=colegio, estudiante=e, materia=materia, periodo=periodo,
                                           tipo_nota='PROM_PERIODO').first()
        # La misma carita que ya tenía: no se le cambia la nota (un 4,6 sigue en 4,6, no pasa a la mitad del rango).
        igual = prom is not None and _llano(esc.desempeno(prom.valor_nota, materia.id, curso.grado)) == nivel
        if nivel in dict(NIVELES) and not igual:
            valor = valor_de_nivel(colegio, nivel, materia.id, curso.grado)
            Calificacion.objects.update_or_create(
                colegio=colegio, estudiante=e, materia=materia, periodo=periodo, tipo_nota='PROM_PERIODO',
                defaults={'valor_nota': valor, 'observacion': obs, 'docente': asignacion.docente,
                          'observacion_inclusion': prom.observacion_inclusion or '' if prom else ''})
            guardados += 1
        elif prom is not None:
            if prom.observacion != obs:
                Calificacion.objects.filter(pk=prom.pk).update(observacion=obs)
            guardados += 1
        elif obs:
            sin_desempeno.append(e.user.get_full_name() or e.user.username)
        fallas = (request.POST.get(f'fallas_{e.id}') or '').strip()
        if fallas.isdigit():
            InasistenciasManualesPeriodo.objects.update_or_create(
                colegio=colegio, estudiante=e, asignacion=asignacion, periodo=periodo,
                defaults={'cantidad': min(int(fallas), 999)})
    if sin_desempeno:
        messages.warning(request, 'Para guardar la descripción, marque también el desempeño de: '
                         + ', '.join(sin_desempeno) + '.')
    messages.success(request, f'Guardado: {materia.nombre} · {periodo.nombre} ({guardados} estudiante(s)).')


def url_ingresar(request, asignacion=None, periodo=None, modo=''):
    """«Ingresar notas» en esa asignación (al administrador se le deja escogido el docente)."""
    datos = {}
    if asignacion is not None:
        datos['asignacion_id'] = asignacion.pk
        if es_admin(request):
            datos['docente_id'] = asignacion.docente_id
    if periodo is not None:
        datos['periodo_id'] = periodo.pk
    if modo:
        datos['modo'] = modo
    return reverse('notas:ingresar_notas_periodo') + (f'?{urlencode(datos)}' if datos else '')


@login_required
def valoracion_preescolar(request):
    """Guarda las caritas que se marcan en «Ingresar notas». Los enlaces viejos a esta dirección llevan allá."""
    colegio = request.colegio
    if not colegio:
        return HttpResponseNotFound('<h1>Colegio no configurado</h1>')
    from ..anos import periodos_en_uso
    asignacion = next((a for a in _asignaciones(request) if str(a.pk) == request.GET.get('asignacion_id')), None)
    periodos = list(periodos_en_uso(request))
    periodo = next((p for p in periodos if str(p.pk) == request.GET.get('periodo_id')), None)
    if request.method == 'POST':
        if asignacion is None or periodo is None:
            return HttpResponseForbidden('No tiene permiso para valorar esta dimensión.')
        if periodo.esta_activo:
            _guardar(request, asignacion, periodo)
        else:
            messages.error(request, f'El periodo {periodo.nombre} está cerrado: no se puede cambiar.')
    elif asignacion is not None and periodo is None and periodos:
        periodo = next((p for p in periodos if p.esta_activo), periodos[-1])
    return redirect(url_ingresar(request, asignacion, periodo, 'caritas' if asignacion else ''))
