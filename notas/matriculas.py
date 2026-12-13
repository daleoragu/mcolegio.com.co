"""En qué curso y grado estuvo (o está, o estará) cada estudiante en cada año lectivo.

Fuentes, en este orden:
  * HistorialMatricula: lo escribe la promoción de fin de año; es el curso donde terminó ese año.
  * El curso de hoy (Estudiante.curso) con su año (Estudiante.ano_curso). Después de la promoción de
    diciembre ese curso ya es el del año siguiente: el estudiante está «matriculado» para ese año.
  * PromocionAnticipada: si durante un año pasó al grado siguiente, ese año se matriculó en un grado y
    terminó en otro.
"""
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from django.db import transaction

from .anos import ano_vigente
from .models import Curso, Estudiante, HistorialMatricula, PromocionAnticipada
from .models.perfiles import NOMBRE_GRADO

CURSA, CURSO, MATRICULADO = 'CURSA', 'CURSO', 'MATRICULADO'


@dataclass
class Matricula:
    ano: int
    curso: Optional[Curso]
    curso_nombre: str
    grado: Optional[int]
    estado: str                      # CURSA (este año), CURSO (año terminado) o MATRICULADO (año que viene)
    resultado: str = ''              # PROMOVIDO, NO_PROMOVIDO, GRADUADO, RETIRADO (solo años terminados)
    anticipada: Optional[PromocionAnticipada] = None
    fuente: str = field(default='', repr=False)

    @property
    def resultado_txt(self):
        return dict(HistorialMatricula.RESULTADOS).get(self.resultado, 'Terminado')

    @property
    def nombre_grado(self):
        if self.grado is not None and self.grado in NOMBRE_GRADO:
            return NOMBRE_GRADO[self.grado]
        return self.curso_nombre

    @property
    def grado_y_curso(self):
        """«Tercero (301)» o, si el curso no tiene grado, solo su nombre."""
        if self.grado is not None and self.grado in NOMBRE_GRADO:
            return f'{NOMBRE_GRADO[self.grado]} ({self.curso_nombre})' if self.curso_nombre else NOMBRE_GRADO[self.grado]
        return self.curso_nombre

    @property
    def grado_matriculado(self):
        """El grado en que se matriculó ese año (el de origen si tuvo promoción anticipada)."""
        if self.anticipada and self.anticipada.grado_origen is not None:
            return NOMBRE_GRADO.get(self.anticipada.grado_origen, self.anticipada.curso_origen_nombre)
        if self.anticipada:
            return self.anticipada.curso_origen_nombre
        return self.nombre_grado


def ano_del_curso(estudiante):
    """A qué año corresponde el curso de hoy."""
    if estudiante.ano_curso:
        return estudiante.ano_curso
    ultimo = (HistorialMatricula.objects.filter(estudiante=estudiante)
              .order_by('-ano_lectivo').values_list('ano_lectivo', 'resultado').first())
    vigente = ano_vigente(estudiante.colegio)
    if ultimo:
        if ultimo[1] in ('GRADUADO', 'RETIRADO'):
            return ultimo[0]
        return max(vigente, ultimo[0] + 1)
    return vigente


def ano_de_matricula(colegio):
    """Para qué año se matricula a un estudiante nuevo hoy: el siguiente si ya se hizo la promoción del vigente."""
    vigente = ano_vigente(colegio)
    if HistorialMatricula.objects.filter(colegio=colegio, ano_lectivo=vigente).exists():
        return vigente + 1
    return vigente


def _anticipadas(estudiante):
    return {p.ano_lectivo: p for p in PromocionAnticipada.objects.filter(estudiante=estudiante)}


def matricula_en(estudiante, ano):
    """La matrícula de ese año, o None si ese año no estuvo en el colegio."""
    ano = int(ano)
    anticipada = _anticipadas(estudiante).get(ano)
    h = HistorialMatricula.objects.filter(estudiante=estudiante, ano_lectivo=ano).select_related('curso').first()
    if h:
        return Matricula(ano, h.curso, h.curso.nombre if h.curso else h.curso_nombre,
                         h.curso.grado if h.curso else h.grado, CURSO, h.resultado, anticipada, 'historial')
    if estudiante.curso_id and ano == ano_del_curso(estudiante):
        if not estudiante.is_active:
            # Se retiró sin promoción de ese año: estuvo, pero no terminó.
            return Matricula(ano, estudiante.curso, estudiante.curso.nombre, estudiante.curso.grado, CURSO,
                             'RETIRADO', anticipada, 'retiro')
        vigente = ano_vigente(estudiante.colegio)
        estado = CURSA if ano == vigente else (MATRICULADO if ano > vigente else CURSO)
        if estado == CURSA and not _ya_empezo(estudiante.colegio, ano):
            estado = MATRICULADO        # se abrió el año nuevo, pero sus clases todavía no empiezan
        return Matricula(ano, estudiante.curso, estudiante.curso.nombre, estudiante.curso.grado, estado, '',
                         anticipada, 'actual')
    return None


def _ya_empezo(colegio, ano):
    from .models import PeriodoAcademico
    inicio = (PeriodoAcademico.objects.filter(colegio=colegio, ano_lectivo=ano)
              .order_by('fecha_inicio').values_list('fecha_inicio', flat=True).first())
    return inicio is None or inicio <= date.today()


def anos_de_estudio(estudiante):
    """Todas sus matrículas, de la más reciente a la más vieja."""
    anos = set(HistorialMatricula.objects.filter(estudiante=estudiante).values_list('ano_lectivo', flat=True))
    if estudiante.curso_id:
        anos.add(ano_del_curso(estudiante))
    salida = [matricula_en(estudiante, a) for a in sorted(anos, reverse=True)]
    return [m for m in salida if m]


def curso_del_ano(estudiante, ano):
    m = matricula_en(estudiante, ano)
    return m.curso if m else None


# ---------------------------------------------------------------------------
# Promoción anticipada
# ---------------------------------------------------------------------------
class NoSePuede(Exception):
    pass


def cursos_para_anticipada(estudiante):
    """Cursos del grado siguiente; si no hay, los de grados mayores (nunca uno menor).
    Si el curso no tiene grado, todos los demás."""
    cursos = Curso.objects.filter(colegio=estudiante.colegio).exclude(pk=estudiante.curso_id)
    g = estudiante.curso.grado if estudiante.curso_id else None
    if g is not None:
        siguientes = cursos.filter(grado=g + 1)
        if siguientes.exists():
            return siguientes.order_by('orden', 'nombre')
        return cursos.filter(grado__gt=g).order_by('grado', 'orden', 'nombre')
    return cursos.order_by('grado', 'orden', 'nombre')


def promover_anticipadamente(estudiante, destino, fecha=None, acta='', observacion='', usuario=None):
    if not estudiante.is_active or not estudiante.curso_id:
        raise NoSePuede('Solo se promueve a un estudiante activo con curso.')
    if destino.colegio_id != estudiante.colegio_id or destino.pk == estudiante.curso_id:
        raise NoSePuede('Escoja un curso distinto del colegio.')
    ano = ano_del_curso(estudiante)
    vigente = ano_vigente(estudiante.colegio)
    if ano != vigente:
        raise NoSePuede(f'El curso de este estudiante es del año {ano}; la promoción anticipada es para el año en curso ({vigente}).')
    if PromocionAnticipada.objects.filter(estudiante=estudiante, ano_lectivo=ano).exists():
        raise NoSePuede(f'Ya tuvo una promoción anticipada en {ano}.')
    origen = estudiante.curso
    with transaction.atomic():
        p = PromocionAnticipada.objects.create(
            colegio=estudiante.colegio, estudiante=estudiante, ano_lectivo=ano,
            curso_origen=origen, curso_origen_nombre=origen.nombre, grado_origen=origen.grado,
            curso_destino=destino, curso_destino_nombre=destino.nombre, grado_destino=destino.grado,
            fecha=fecha or date.today(), acta=(acta or '')[:60], observacion=(observacion or '')[:300],
            registrado_por=usuario if usuario and usuario.is_authenticated else None)
        Estudiante.objects.filter(pk=estudiante.pk).update(curso=destino, ano_curso=ano)
        estudiante.curso, estudiante.ano_curso = destino, ano
    return p


def deshacer_anticipada(promocion):
    """Lo devuelve al curso de origen, si sigue en el de destino y no se ha hecho la promoción de ese año."""
    e = promocion.estudiante
    if HistorialMatricula.objects.filter(estudiante=e, ano_lectivo=promocion.ano_lectivo).exists():
        raise NoSePuede('Ya se hizo la promoción de fin de año de ese año; deshágala primero.')
    if e.curso_id != promocion.curso_destino_id or not promocion.curso_origen_id:
        raise NoSePuede('El estudiante ya no está en el curso al que fue promovido.')
    with transaction.atomic():
        Estudiante.objects.filter(pk=e.pk).update(curso=promocion.curso_origen)
        promocion.delete()
