"""Valoración de preescolar por dimensiones.

En preescolar no se ponen notas: por cada dimensión y estudiante el docente marca el desempeño (con las
caritas), las fallas y escribe la descripción del niño. Eso es justo lo que sale en el boletín por
dimensiones. Por dentro se guarda como la definitiva del periodo (un valor dentro del rango del desempeño
escogido), así el boletín, la sábana y las estadísticas siguen funcionando sin cambios.
"""
import unicodedata
from decimal import ROUND_HALF_UP, Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, HttpResponseNotFound
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .. import escalas
from ..boletin import dimensiones
from ..models import (Asistencia, AsignacionDocente, Calificacion, Docente, Estudiante, IndicadorLogroPeriodo,
                      InasistenciasManualesPeriodo, PeriodoAcademico)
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


@login_required
def valoracion_preescolar(request):
    colegio = request.colegio
    if not colegio:
        return HttpResponseNotFound('<h1>Colegio no configurado</h1>')
    from ..anos import periodos_en_uso
    asignaciones = list(_asignaciones(request))
    if not asignaciones and not es_admin(request) and not Docente.objects.filter(user=request.user, colegio=colegio).exists():
        return HttpResponseForbidden('Solo para docentes y administración.')
    periodos = list(periodos_en_uso(request))
    asignacion = next((a for a in asignaciones if str(a.pk) == request.GET.get('asignacion_id')), None)
    periodo = next((p for p in periodos if str(p.pk) == request.GET.get('periodo_id')), None)
    if periodo is None and periodos:
        periodo = next((p for p in periodos if p.esta_activo), periodos[-1])

    ctx = {'colegio': colegio, 'asignaciones': asignaciones, 'periodos': periodos, 'asignacion': asignacion,
           'periodo': periodo, 'NIVELES': NIVELES, 'FRASES': FRASES, 'LARGO': LARGO_OBSERVACION,
           'dz': dimensiones.diseno(colegio)}
    if not asignacion or not periodo:
        return render(request, 'notas/docente/valoracion_preescolar.html', ctx)

    curso, materia = asignacion.curso, asignacion.materia
    # La nota con que queda cada carita (sale en el boletín si el colegio muestra «Nota y puesto»).
    ctx['valores'] = {v: str(valor_de_nivel(colegio, v, materia.id, curso.grado)).replace('.', ',')
                      for v, _ in NIVELES}
    estudiantes = list(Estudiante.objects.filter(colegio=colegio, curso=curso, is_active=True)
                       .select_related('user').order_by('user__last_name', 'user__first_name'))
    cerrado = not periodo.esta_activo
    url = reverse('notas:valoracion_preescolar') + f'?asignacion_id={asignacion.pk}&periodo_id={periodo.pk}'

    if request.method == 'POST':
        if cerrado:
            messages.error(request, f'El periodo {periodo.nombre} está cerrado: no se puede cambiar.')
            return redirect(url)
        guardados, sin_desempeno = 0, []
        for e in estudiantes:
            nivel = request.POST.get(f'nivel_{e.id}', '')
            obs = limpiar_observacion(request.POST.get(f'obs_{e.id}', ''))
            prom = Calificacion.objects.filter(colegio=colegio, estudiante=e, materia=materia, periodo=periodo,
                                               tipo_nota='PROM_PERIODO').first()
            if nivel in dict(NIVELES):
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
        return redirect(url)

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
    indicadores = list(IndicadorLogroPeriodo.objects.filter(colegio=colegio, asignacion=asignacion, periodo=periodo)
                       .values_list('descripcion', flat=True))
    ctx.update({
        'filas': filas, 'cerrado': cerrado, 'indicadores': indicadores,
        'imagen': dimensiones.imagen_de(materia, materia.nombre),
        'es_comportamiento': dimensiones.es_comportamiento(materia.nombre),
        'marcados': sum(1 for f in filas if f['nivel']),
    })
    return render(request, 'notas/docente/valoracion_preescolar.html', ctx)
