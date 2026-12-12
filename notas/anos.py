# notas/anos.py
"""Años lectivos.

Cada colegio tiene un año vigente (Colegio.ano_vigente): el que se está trabajando. La carga académica
(AsignacionDocente) va por año, así que cada año guarda quién dictó qué, y cambiar la carga del año nuevo
no toca la del anterior.

El menú de años deja ir a un año pasado a consultar: mientras dure, AsignacionDocente.objects devuelve
la carga de ESE año en todas las pantallas (sin tocar cada consulta) y nada se puede guardar.
El año en consulta vive en la sesión y, durante cada petición, en una ContextVar.
"""
import contextvars
from contextlib import contextmanager

from django.utils import timezone

_ano_consulta = contextvars.ContextVar('ano_consulta', default=None)


def clave_sesion(colegio):
    return f'ano_consulta_{colegio.pk}'


def ano_vigente(colegio):
    if colegio is None:
        return timezone.localdate().year
    return colegio.ano_vigente or timezone.localdate().year


def ano_consulta():
    """El año pasado que se está consultando en esta petición, o None (= el vigente)."""
    return _ano_consulta.get()


@contextmanager
def en_ano(ano):
    """Mientras dure, la carga académica es la de `ano` (None = la del año vigente)."""
    token = _ano_consulta.set(ano)
    try:
        yield
    finally:
        _ano_consulta.reset(token)


def ano_en_uso(request):
    colegio = getattr(request, 'colegio', None)
    return getattr(request, 'ano_consulta', None) or ano_vigente(colegio)


def solo_consulta(request):
    return bool(getattr(request, 'ano_consulta', None))


def anos_del_colegio(colegio):
    """Años que se pueden escoger en el menú, del más nuevo al más viejo."""
    if colegio is None:
        return []
    from .models import AsignacionDocente, PeriodoAcademico
    anos = set(PeriodoAcademico.objects.filter(colegio=colegio).values_list('ano_lectivo', flat=True))
    anos |= set(AsignacionDocente.todas.filter(colegio=colegio).exclude(ano_lectivo=None)
                .values_list('ano_lectivo', flat=True).distinct())
    vigente = ano_vigente(colegio)
    anos.add(vigente)
    return sorted((a for a in anos if a <= vigente), reverse=True)


# ---------------------------------------------------------------------------
# Abrir el año nuevo (y deshacerlo si todavía no se ha trabajado nada en él)
# ---------------------------------------------------------------------------
def _un_ano_despues(fecha):
    try:
        return fecha.replace(year=fecha.year + 1)
    except ValueError:                      # 29 de febrero
        return fecha.replace(year=fecha.year + 1, day=28)


def resumen_apertura(colegio):
    """Lo que se copiaría del año vigente al siguiente."""
    from .models import AsignacionDocente, IndicadorLogroPeriodo, PeriodoAcademico
    ano = ano_vigente(colegio)
    return {
        'ano': ano, 'nuevo': ano + 1,
        'periodos': PeriodoAcademico.objects.filter(colegio=colegio, ano_lectivo=ano).count(),
        'periodos_nuevo': PeriodoAcademico.objects.filter(colegio=colegio, ano_lectivo=ano + 1).count(),
        'carga': AsignacionDocente.todas.filter(colegio=colegio, ano_lectivo=ano).count(),
        'indicadores': IndicadorLogroPeriodo.objects.filter(
            colegio=colegio, asignacion__ano_lectivo=ano, periodo__ano_lectivo=ano).count(),
    }


def abrir_ano(colegio, periodos=True, carga=True, indicadores=True):
    """Crea el año siguiente con lo que se escoja del vigente y lo deja como vigente.
    Lo del año anterior no se toca. Devuelve cuántos de cada cosa se crearon."""
    from django.db import transaction
    from .models import AsignacionDocente, Colegio, IndicadorLogroPeriodo, PeriodoAcademico
    ano = ano_vigente(colegio)
    nuevo = ano + 1
    hecho = {'ano': nuevo, 'periodos': 0, 'carga': 0, 'indicadores': 0}
    with transaction.atomic():
        periodos_nuevos = {p.nombre: p for p in PeriodoAcademico.objects.filter(colegio=colegio, ano_lectivo=nuevo)}
        if periodos:
            for p in PeriodoAcademico.objects.filter(colegio=colegio, ano_lectivo=ano).order_by('orden'):
                if p.nombre in periodos_nuevos:
                    continue
                periodos_nuevos[p.nombre] = PeriodoAcademico.objects.create(
                    colegio=colegio, nombre=p.nombre, ano_lectivo=nuevo, peso_porcentual=p.peso_porcentual,
                    fecha_inicio=_un_ano_despues(p.fecha_inicio), fecha_fin=_un_ano_despues(p.fecha_fin))
                hecho['periodos'] += 1
        mapa = {}
        if carga:
            ya = {(a.docente_id, a.materia_id, a.curso_id): a
                  for a in AsignacionDocente.todas.filter(colegio=colegio, ano_lectivo=nuevo)}
            for a in AsignacionDocente.todas.filter(colegio=colegio, ano_lectivo=ano):
                llave = (a.docente_id, a.materia_id, a.curso_id)
                if llave in ya:
                    mapa[a.pk] = ya[llave]
                    continue
                viejo = a.pk
                a.pk = None
                a.id = None
                a._state.adding = True
                a.ano_lectivo = nuevo
                a.save()
                mapa[viejo] = a
                hecho['carga'] += 1
        if indicadores and mapa:
            for ind in IndicadorLogroPeriodo.objects.filter(
                    colegio=colegio, asignacion_id__in=list(mapa), periodo__ano_lectivo=ano).select_related('periodo'):
                destino = periodos_nuevos.get(ind.periodo.nombre)
                if destino is None:
                    continue
                IndicadorLogroPeriodo.objects.create(colegio=colegio, asignacion=mapa[ind.asignacion_id],
                                                     periodo=destino, descripcion=ind.descripcion)
                hecho['indicadores'] += 1
        Colegio.objects.filter(pk=colegio.pk).update(ano_vigente=nuevo)
        colegio.ano_vigente = nuevo
    return hecho


def trabajo_del_ano(colegio, ano):
    """Qué se ha trabajado ya en `ano` (para saber si se puede deshacer la apertura)."""
    from .models import Asistencia, Calificacion
    partes = []
    n = Calificacion.objects.filter(colegio=colegio, periodo__ano_lectivo=ano).count()
    if n:
        partes.append(f'{n} nota(s) de periodo')
    n = Asistencia.objects.filter(asignacion__colegio=colegio, asignacion__ano_lectivo=ano).count()
    if n:
        partes.append(f'{n} registro(s) de asistencia')
    return ', '.join(partes)


def puede_deshacer(colegio):
    """(se puede, por qué no). Solo si el año anterior existe y en el vigente no se ha trabajado nada."""
    from .models import AsignacionDocente, PeriodoAcademico
    ano = ano_vigente(colegio)
    anterior = ano - 1
    if not (AsignacionDocente.todas.filter(colegio=colegio, ano_lectivo=anterior).exists()
            or PeriodoAcademico.objects.filter(colegio=colegio, ano_lectivo=anterior).exists()):
        return False, f'No hay año {anterior} al cual volver.'
    trabajo = trabajo_del_ano(colegio, ano)
    if trabajo:
        return False, f'En {ano} ya hay {trabajo}.'
    return True, ''


def deshacer_apertura(colegio):
    """Borra lo creado para el año vigente (periodos, carga e indicadores) y vuelve al anterior."""
    from django.db import transaction
    from .models import AsignacionDocente, Colegio, PeriodoAcademico
    ok, motivo = puede_deshacer(colegio)
    if not ok:
        raise ValueError(motivo)
    ano = ano_vigente(colegio)
    with transaction.atomic():
        AsignacionDocente.todas.filter(colegio=colegio, ano_lectivo=ano).delete()
        PeriodoAcademico.objects.filter(colegio=colegio, ano_lectivo=ano).delete()
        Colegio.objects.filter(pk=colegio.pk).update(ano_vigente=ano - 1)
        colegio.ano_vigente = ano - 1
    return ano - 1


def periodos_del_ano(colegio, ano=None, incluir=None):
    """Periodos de un año: el dado, o el que se consulta en el menú, o el vigente. Si ese año no tiene
    periodos, todos (como antes). `incluir`: el id de un periodo que debe estar aunque sea de otro año
    (el que ya tiene guardado un registro que se está editando)."""
    from django.db.models import Q
    from .models import PeriodoAcademico
    todos = PeriodoAcademico.objects.filter(colegio=colegio)
    ano = ano or ano_consulta() or ano_vigente(colegio)
    if not todos.filter(ano_lectivo=ano).exists():
        return todos.order_by('-ano_lectivo', 'orden')
    filtro = Q(ano_lectivo=ano)
    if incluir:
        filtro |= Q(id=incluir)
    return todos.filter(filtro).order_by('-ano_lectivo', 'orden')


def periodos_en_uso(request):
    """Periodos del año que se está trabajando o consultando (si ese año no tiene, todos, como antes)."""
    return periodos_del_ano(request.colegio, ano_en_uso(request))


@contextmanager
def en_ano_de(colegio, ano):
    """Para documentos de un año (boletín final, libro, certificado): la carga de ese año, si el colegio
    la tiene guardada; si no (años de antes de que la carga fuera por año), la de siempre."""
    from .models import AsignacionDocente
    if ano and AsignacionDocente.todas.filter(colegio=colegio, ano_lectivo=ano).exists():
        with en_ano(ano):
            yield
    else:
        yield


def con_carga_del_ano(funcion):
    """Decorador para funciones (colegio, curso, ano_o_periodo, …): las corre con la carga de ese año."""
    import functools

    @functools.wraps(funcion)
    def envuelta(colegio, curso, ano_o_periodo, *args, **kwargs):
        ano = getattr(ano_o_periodo, 'ano_lectivo', ano_o_periodo)
        try:
            ano = int(ano)
        except (TypeError, ValueError):
            ano = None
        with en_ano_de(colegio, ano):
            return funcion(colegio, curso, ano_o_periodo, *args, **kwargs)
    return envuelta
