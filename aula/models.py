"""Aula virtual: un mismo motor para dos lugares.

* En mcolegio, un aula por asignación académica (Cálculo 1104): sus estudiantes
  son los del curso y sus notas pasan a la planilla oficial del colegio.
* En Salón Digital, un aula por grupo del docente: sus estudiantes son los
  integrantes del grupo (entran con el código y su nombre) y las notas quedan en
  la planilla propia del aula, que se descarga en Excel.

Partes: muro con comentarios, clase en vivo, material, tareas con entrega e
instrumentos de evaluación (rúbricas y listas de chequeo).
"""
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.utils import timezone

from . import almacen

PLATAFORMAS = [('meet', 'Google Meet'), ('zoom', 'Zoom'), ('teams', 'Microsoft Teams'),
               ('jitsi', 'Jitsi Meet'), ('otra', 'Otra')]


def plataforma_de(url):
    url = (url or '').lower()
    for clave, dominio in (('meet', 'meet.google'), ('zoom', 'zoom.'), ('teams', 'teams.'), ('jitsi', 'jit.si')):
        if dominio in url:
            return clave
    return 'otra' if url else ''


class Aula(models.Model):
    # Uno de los dos: la asignación (colegio) o el grupo (Salón Digital).
    colegio = models.ForeignKey('notas.Colegio', on_delete=models.CASCADE, null=True, blank=True,
                                related_name='aulas')
    asignacion = models.OneToOneField('notas.AsignacionDocente', on_delete=models.CASCADE, null=True, blank=True,
                                      related_name='aula')
    grupo = models.OneToOneField('salon_digital.Grupo', on_delete=models.CASCADE, null=True, blank=True,
                                 related_name='aula')

    bienvenida = models.CharField(max_length=200, blank=True, verbose_name='Mensaje de bienvenida')
    enlace_clase = models.URLField(blank=True, verbose_name='Enlace de la clase en vivo',
                                   help_text='El enlace fijo de Meet, Zoom, Teams o Jitsi.')
    nota_clase = models.CharField(max_length=200, blank=True, verbose_name='Indicaciones para la clase',
                                  help_text='Ej.: «Entrar con la cámara encendida».')
    comentarios_activos = models.BooleanField(default=True, verbose_name='Los estudiantes pueden comentar')
    # Planilla del plan individual: {'pesos': {'tarea:12': 2, 'manual:3': 1}, 'faltantes_minima': false}
    planilla = models.JSONField(default=dict, blank=True)
    # Preguntas que pone el docente para las mascotas de la clase (mismo formato que los juegos).
    preguntas_mascota = models.JSONField(default=list, blank=True)
    texto_preguntas_mascota = models.TextField(blank=True)
    # Personalizar la clase: color y portada del encabezado, y el grado y el área que usan los juegos.
    color = models.CharField(max_length=7, blank=True)
    portada = models.CharField(max_length=40, blank=True)
    grado = models.SmallIntegerField(null=True, blank=True)
    area = models.CharField(max_length=12, blank=True)
    usar_mi_banco = models.BooleanField(default=False, verbose_name='Usar mis preguntas del banco en la práctica libre')
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Aula virtual'
        verbose_name_plural = 'Aulas virtuales'

    def __str__(self):
        return self.titulo

    @property
    def es_salon(self):
        return self.grupo_id is not None

    @property
    def grado_detectado(self):
        """El grado que se reconoce solo: el del curso del colegio o el que dice el nombre («7-01», «1104», «Séptimo B»)."""
        from .temas import grado_de_nombre
        if self.asignacion_id:
            curso = self.asignacion.curso
            return curso.grado if curso.grado is not None else grado_de_nombre(curso.nombre)
        return grado_de_nombre(self.grupo.nombre) if self.grupo_id else None

    @property
    def grado_clase(self):
        """El que escogió el docente o, si no, el detectado."""
        return self.grado if self.grado is not None else self.grado_detectado

    @property
    def nombre_grado(self):
        from .bancos_grado import nombre_grado
        return nombre_grado(self.grado_clase) if self.grado_clase is not None else ''

    @property
    def area_detectada(self):
        from .temas import area_de_nombre
        if self.asignacion_id:
            return area_de_nombre(self.asignacion.materia.nombre)
        return area_de_nombre(f'{self.grupo.nombre} {self.grupo.descripcion}') if self.grupo_id else ''

    @property
    def area_clase(self):
        return self.area or self.area_detectada

    @property
    def docente_usuario(self):
        if self.asignacion_id:
            return self.asignacion.docente.user if self.asignacion.docente_id else None
        return self.grupo.propietario.usuario if self.grupo_id else None

    @property
    def tema(self):
        """Color y dibujo de la clase (los mismos de su tarjeta en «Mis aulas»)."""
        if not hasattr(self, '_tema'):
            from .temas import de_aula
            self._tema = de_aula(self)
        return self._tema

    @property
    def titulo(self):
        if self.asignacion_id:
            a = self.asignacion
            return f'{a.materia.nombre} {a.curso.nombre}'
        if self.grupo_id:
            return self.grupo.nombre
        return 'Aula'

    @property
    def subtitulo(self):
        if self.asignacion_id:
            d = self.asignacion.docente
            return f'Prof. {d.user.get_full_name() or d.user.username}' if d else ''
        if self.grupo_id:
            return self.grupo.descripcion or f'Prof. {self.grupo.propietario.nombre_publico}'
        return ''

    @property
    def plataforma(self):
        return plataforma_de(self.enlace_clase)

    @property
    def plataforma_nombre(self):
        return dict(PLATAFORMAS).get(self.plataforma, '')

    @property
    def docente_usuario(self):
        if self.asignacion_id:
            return self.asignacion.docente.user if self.asignacion.docente_id else None
        if self.grupo_id:
            return self.grupo.propietario.usuario
        return None


class Publicacion(models.Model):
    """Lo que el docente pone en el muro."""
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name='publicaciones')
    autor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='+')
    texto = models.TextField(blank=True)
    enlace = models.URLField(blank=True)
    archivo = models.FileField(upload_to=almacen.ruta_publicacion, storage=almacen.privado, blank=True)
    nombre_archivo = models.CharField(max_length=150, blank=True)
    fijada = models.BooleanField(default=False)
    # Si la publicación anuncia una tarea o un material, enlaza a él.
    tarea = models.ForeignKey('Tarea', on_delete=models.CASCADE, null=True, blank=True, related_name='+')
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fijada', '-creada']

    def __str__(self):
        return (self.texto or self.nombre_archivo or 'Publicación')[:60]

    @property
    def es_html(self):
        return self.nombre_archivo.lower().endswith(('.html', '.htm'))

    @property
    def es_imagen(self):
        return self.nombre_archivo.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp'))


class Comentario(models.Model):
    publicacion = models.ForeignKey(Publicacion, on_delete=models.CASCADE, related_name='comentarios')
    # Quién: un usuario (docente o estudiante del colegio) o un integrante de Salón Digital.
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    integrante = models.ForeignKey('salon_digital.Integrante', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='+')
    nombre = models.CharField(max_length=150)
    texto = models.CharField(max_length=1000)
    oculto = models.BooleanField(default=False)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['creado']


class Material(models.Model):
    TIPOS = [('archivo', 'Archivo'), ('enlace', 'Enlace'), ('video', 'Video')]
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name='materiales')
    periodo = models.ForeignKey('notas.PeriodoAcademico', on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='+')
    unidad = models.CharField(max_length=80, blank=True, verbose_name='Unidad o tema',
                              help_text='Para agrupar: «Unidad 1», «Funciones»…')
    titulo = models.CharField(max_length=150)
    descripcion = models.CharField(max_length=300, blank=True)
    tipo = models.CharField(max_length=8, choices=TIPOS, default='archivo')
    archivo = models.FileField(upload_to=almacen.ruta_material, storage=almacen.privado, blank=True)
    nombre_archivo = models.CharField(max_length=150, blank=True)
    enlace = models.URLField(blank=True)
    para = models.JSONField(default=list, blank=True, help_text='Vacío: toda la clase. Si no, solo los estudiantes escogidos.')
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['unidad', 'creado']

    def __str__(self):
        return self.titulo

    @property
    def es_html(self):
        return self.nombre_archivo.lower().endswith(('.html', '.htm'))

    @property
    def youtube_id(self):
        """El código del video si el enlace es de YouTube (para verlo dentro del aula)."""
        import re
        m = re.search(r'(?:youtu\.be/|youtube\.com/(?:watch\?v=|embed/|shorts/|live/))([\w-]{11})', self.enlace or '')
        return m.group(1) if m else ''


# ---------------------------------------------------------------------------
# Instrumentos de evaluación
# ---------------------------------------------------------------------------
class Instrumento(models.Model):
    """Una rúbrica o una lista de chequeo del docente, reutilizable en varias tareas."""
    TIPOS = [('rubrica', 'Rúbrica'), ('lista', 'Lista de chequeo')]
    propietario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='instrumentos_aula')
    colegio = models.ForeignKey('notas.Colegio', on_delete=models.CASCADE, null=True, blank=True, related_name='+')
    compartido = models.BooleanField(default=False, verbose_name='Compartir con los docentes del colegio')
    tipo = models.CharField(max_length=8, choices=TIPOS, default='rubrica')
    nombre = models.CharField(max_length=120)
    descripcion = models.CharField(max_length=300, blank=True)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return self.nombre

    def criterios_ordenados(self):
        return list(self.criterios.all())

    def niveles_ordenados(self):
        return list(self.niveles.all())


class Nivel(models.Model):
    """Una columna de la rúbrica (Bajo, Básico…) con lo que vale."""
    instrumento = models.ForeignKey(Instrumento, on_delete=models.CASCADE, related_name='niveles')
    nombre = models.CharField(max_length=40)
    valor = models.DecimalField(max_digits=5, decimal_places=2)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['orden', 'valor']


class Criterio(models.Model):
    instrumento = models.ForeignKey(Instrumento, on_delete=models.CASCADE, related_name='criterios')
    nombre = models.CharField(max_length=200)
    peso = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('1'),
                               validators=[MinValueValidator(Decimal('0.01'))])
    orden = models.PositiveSmallIntegerField(default=0)
    # {str(nivel_id): "descriptor"}
    descriptores = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['orden', 'id']

    def descriptor(self, nivel):
        return (self.descriptores or {}).get(str(nivel.id), '')

    @property
    def porcentaje(self):
        """Cuánto vale este criterio sobre el total del instrumento (el peso es relativo: 1-1-1 = 33 % cada uno)."""
        total = sum(c.peso for c in self.instrumento.criterios.all()) or Decimal('1')
        return (self.peso * 100 / total).quantize(Decimal('0.1'))


# ---------------------------------------------------------------------------
# Tareas y entregas
# ---------------------------------------------------------------------------
class Tarea(models.Model):
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name='tareas')
    titulo = models.CharField(max_length=60, help_text='Es también el nombre de la columna en la planilla.')
    instrucciones = models.TextField(blank=True)
    archivo = models.FileField(upload_to=almacen.ruta_tarea, storage=almacen.privado, blank=True)
    nombre_archivo = models.CharField(max_length=150, blank=True)
    enlace = models.URLField(blank=True)
    fecha_limite = models.DateTimeField(null=True, blank=True)
    acepta_tardias = models.BooleanField(default=True, verbose_name='Recibir entregas después de la fecha')
    instrumento = models.ForeignKey(Instrumento, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='tareas', verbose_name='Cómo se califica')
    # Solo en el colegio: a qué periodo y componente va la nota.
    periodo = models.ForeignKey('notas.PeriodoAcademico', on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='+')
    componente = models.CharField(max_length=6, blank=True)
    publicada = models.BooleanField(default=True)
    para = models.JSONField(default=list, blank=True, help_text='Vacío: toda la clase. Si no, solo los estudiantes escogidos.')
    # Ficha de Mis materiales que se resuelve en línea: copia de sus bloques y cómo se califica
    # ({'modo': 'puntos'|'formativa', 'intentos': 1, 'tiempo': 0, 'mostrar': 'al_terminar'|'nunca'}).
    ficha = models.JSONField(default=dict, blank=True)
    ficha_config = models.JSONField(default=dict, blank=True)
    creada = models.DateTimeField(auto_now_add=True)
    pasada_planilla = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-creada']

    def __str__(self):
        return self.titulo

    @property
    def vencida(self):
        return bool(self.fecha_limite) and timezone.now() > self.fecha_limite

    @property
    def recibe(self):
        return self.publicada and (not self.vencida or self.acepta_tardias)


class Entrega(models.Model):
    ESTADOS = [('entregada', 'Entregada'), ('devuelta', 'Devuelta para corregir'), ('calificada', 'Calificada')]
    tarea = models.ForeignKey(Tarea, on_delete=models.CASCADE, related_name='entregas')
    estudiante = models.ForeignKey('notas.Estudiante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='entregas_aula')
    integrante = models.ForeignKey('salon_digital.Integrante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='entregas_aula')
    texto = models.TextField(blank=True)
    archivo = models.FileField(upload_to=almacen.ruta_entrega, storage=almacen.privado, blank=True)
    nombre_archivo = models.CharField(max_length=150, blank=True)
    estado = models.CharField(max_length=10, choices=ESTADOS, default='entregada')
    entregada = models.DateTimeField(null=True, blank=True)
    tardia = models.BooleanField(default=False)
    # {str(criterio_id): nivel_id} en rúbricas; {str(criterio_id): true/false} en listas.
    seleccion = models.JSONField(default=dict, blank=True)
    nota = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True,
                               validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('100'))])
    comentario = models.TextField(blank=True, verbose_name='Comentario para el estudiante')
    calificada = models.DateTimeField(null=True, blank=True)
    # Ficha resuelta en línea: {id_bloque: respuesta}, los puntos que puso el docente a mano y el resumen.
    respuestas = models.JSONField(default=dict, blank=True)
    manuales = models.JSONField(default=dict, blank=True)
    intentos = models.PositiveSmallIntegerField(default=0)
    iniciada = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['tarea', 'estudiante'], condition=models.Q(estudiante__isnull=False),
                                    name='aula_una_entrega_por_estudiante'),
            models.UniqueConstraint(fields=['tarea', 'integrante'], condition=models.Q(integrante__isnull=False),
                                    name='aula_una_entrega_por_integrante'),
        ]

    @property
    def nombre(self):
        if self.estudiante_id:
            u = self.estudiante.user
            return f'{u.last_name} {u.first_name}'.strip() or u.username
        if self.integrante_id:
            return self.integrante.completo
        return ''


# ---------------------------------------------------------------------------
# Escala de valoración del docente (Salón Digital)
# ---------------------------------------------------------------------------
ESCALA_NACIONAL = [
    {'nombre': 'BAJO', 'min': '1.0', 'max': '2.9'},
    {'nombre': 'BÁSICO', 'min': '3.0', 'max': '3.9'},
    {'nombre': 'ALTO', 'min': '4.0', 'max': '4.5'},
    {'nombre': 'SUPERIOR', 'min': '4.6', 'max': '5.0'},
]


def _escala_nacional():
    return [dict(n) for n in ESCALA_NACIONAL]


class EscalaDocente(models.Model):
    """La escala del docente que trabaja por fuera de un colegio (en el colegio rige la del colegio).

    niveles: [{'nombre', 'min', 'max'}] de menor a mayor, con los números como texto.
    """
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='escala_aula')
    niveles = models.JSONField(default=_escala_nacional)
    actualizada = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Escala del docente'
        verbose_name_plural = 'Escalas de los docentes'

    def lista(self):
        """[(nombre, Decimal min, Decimal max)] de menor a mayor."""
        salida = []
        for n in self.niveles or []:
            try:
                salida.append((str(n['nombre']).upper(), Decimal(str(n['min'])), Decimal(str(n['max']))))
            except Exception:
                continue
        return sorted(salida, key=lambda x: x[1]) or [(n['nombre'], Decimal(n['min']), Decimal(n['max']))
                                                     for n in ESCALA_NACIONAL]



# ---------------------------------------------------------------------------
# Actividades interactivas (apps HTML o enlaces) que pueden devolver la nota
# ---------------------------------------------------------------------------
def _ruta_actividad(instancia, nombre):
    return almacen.ruta_material(instancia, nombre).replace('/material/', '/actividades/')


class Actividad(models.Model):
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name='actividades')
    titulo = models.CharField(max_length=60)
    descripcion = models.CharField(max_length=300, blank=True)
    archivo = models.FileField(upload_to=_ruta_actividad, storage=almacen.privado, blank=True)
    nombre_archivo = models.CharField(max_length=150, blank=True)
    enlace = models.URLField(blank=True, help_text='GeoGebra, PhET, Wordwall… (se abre dentro del aula si el sitio lo permite).')
    califica = models.BooleanField(default=False, verbose_name='La actividad envía la nota')
    periodo = models.ForeignKey('notas.PeriodoAcademico', on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='+')
    componente = models.CharField(max_length=6, blank=True)
    publicada = models.BooleanField(default=True)
    para = models.JSONField(default=list, blank=True, help_text='Vacío: toda la clase. Si no, solo los estudiantes escogidos.')
    creada = models.DateTimeField(auto_now_add=True)
    pasada_planilla = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-creada']

    def __str__(self):
        return self.titulo


class ResultadoActividad(models.Model):
    actividad = models.ForeignKey(Actividad, on_delete=models.CASCADE, related_name='resultados')
    estudiante = models.ForeignKey('notas.Estudiante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='+')
    integrante = models.ForeignKey('salon_digital.Integrante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='+')
    nota = models.DecimalField(max_digits=5, decimal_places=2)        # la mejor
    ultima = models.DecimalField(max_digits=5, decimal_places=2)
    intentos = models.PositiveSmallIntegerField(default=1)
    actualizado = models.DateTimeField(auto_now=True)


# ---------------------------------------------------------------------------
# Cuestionarios estilo Quizizz (a su ritmo) y Kahoot (en vivo)
# ---------------------------------------------------------------------------
class Cuestionario(models.Model):
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name='cuestionarios')
    titulo = models.CharField(max_length=60)
    descripcion = models.CharField(max_length=300, blank=True)
    segundos = models.PositiveSmallIntegerField(default=20, verbose_name='Segundos por pregunta')
    mezclar = models.BooleanField(default=True, verbose_name='Mezclar el orden de las preguntas')
    reintentos = models.BooleanField(default=False, verbose_name='Permitir repetirlo (queda la mejor nota)')
    a_su_ritmo = models.BooleanField(default=True, verbose_name='Abierto para responder a su ritmo')
    periodo = models.ForeignKey('notas.PeriodoAcademico', on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='+')
    componente = models.CharField(max_length=6, blank=True)
    creado = models.DateTimeField(auto_now_add=True)
    pasada_planilla = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-creado']

    def __str__(self):
        return self.titulo


class PreguntaQ(models.Model):
    cuestionario = models.ForeignKey(Cuestionario, on_delete=models.CASCADE, related_name='preguntas')
    orden = models.PositiveSmallIntegerField(default=0)
    texto = models.TextField()
    segundos = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        ordering = ['orden', 'id']

    @property
    def tiempo(self):
        return self.segundos or self.cuestionario.segundos


class OpcionQ(models.Model):
    pregunta = models.ForeignKey(PreguntaQ, on_delete=models.CASCADE, related_name='opciones')
    texto = models.CharField(max_length=300)
    correcta = models.BooleanField(default=False)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['orden', 'id']


class SesionVivo(models.Model):
    """Una partida en vivo (estilo Kahoot): el docente proyecta y avanza; los estudiantes responden."""
    ESTADOS = [('espera', 'Sala de espera'), ('pregunta', 'Pregunta'), ('resultado', 'Resultado'), ('fin', 'Terminada')]
    cuestionario = models.ForeignKey(Cuestionario, on_delete=models.CASCADE, related_name='sesiones')
    estado = models.CharField(max_length=10, choices=ESTADOS, default='espera')
    indice = models.SmallIntegerField(default=-1)
    orden = models.JSONField(default=list)          # ids de las preguntas en el orden de la partida
    inicio_pregunta = models.DateTimeField(null=True, blank=True)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creada']


class Intento(models.Model):
    cuestionario = models.ForeignKey(Cuestionario, on_delete=models.CASCADE, related_name='intentos')
    sesion = models.ForeignKey(SesionVivo, on_delete=models.CASCADE, null=True, blank=True, related_name='intentos')
    estudiante = models.ForeignKey('notas.Estudiante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='+')
    integrante = models.ForeignKey('salon_digital.Integrante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='+')
    orden = models.JSONField(default=list)
    actual = models.SmallIntegerField(default=0)
    inicio_pregunta = models.DateTimeField(null=True, blank=True)
    puntos = models.PositiveIntegerField(default=0)
    aciertos = models.PositiveSmallIntegerField(default=0)
    nota = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    iniciado = models.DateTimeField(auto_now_add=True)
    terminado = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-puntos']

    @property
    def nombre(self):
        if self.estudiante_id:
            u = self.estudiante.user
            return f'{u.first_name} {u.last_name}'.strip() or u.username
        return self.integrante.completo if self.integrante_id else ''


class RespuestaQ(models.Model):
    intento = models.ForeignKey(Intento, on_delete=models.CASCADE, related_name='respuestas')
    pregunta = models.ForeignKey(PreguntaQ, on_delete=models.CASCADE, related_name='respuestas')
    opcion = models.ForeignKey(OpcionQ, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    correcta = models.BooleanField(default=False)
    milisegundos = models.PositiveIntegerField(default=0)
    puntos = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('intento', 'pregunta')


class Visto(models.Model):
    """Hasta cuándo vio el estudiante cada sección del aula (para el globo rojo de novedades)."""
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name='vistos')
    estudiante = models.ForeignKey('notas.Estudiante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='+')
    integrante = models.ForeignKey('salon_digital.Integrante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='+')
    secciones = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f'Visto {self.aula_id}'


class ColumnaManual(models.Model):
    """Una columna de notas que el docente del plan individual escribe a mano (quiz en papel, exposición…)."""
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name='columnas_manuales')
    titulo = models.CharField(max_length=60)
    orden = models.PositiveSmallIntegerField(default=0)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['orden', 'id']

    def __str__(self):
        return self.titulo


class NotaManual(models.Model):
    columna = models.ForeignKey(ColumnaManual, on_delete=models.CASCADE, related_name='notas')
    estudiante = models.ForeignKey('notas.Estudiante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='+')
    integrante = models.ForeignKey('salon_digital.Integrante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='+')
    nota = models.DecimalField(max_digits=5, decimal_places=2)


class ArchivoFicha(models.Model):
    """La foto o el audio con que el estudiante responde una pregunta de una ficha."""
    TIPOS = [('foto', 'Foto'), ('audio', 'Audio')]
    entrega = models.ForeignKey(Entrega, on_delete=models.CASCADE, related_name='archivos_ficha')
    bloque = models.CharField(max_length=20)
    tipo = models.CharField(max_length=5, choices=TIPOS, default='foto')
    archivo = models.FileField(upload_to=almacen.ruta_ficha, storage=almacen.privado)
    peso = models.PositiveIntegerField(default=0)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creado']

    def __str__(self):
        return f'{self.get_tipo_display()} de la entrega {self.entrega_id}'


# ---------------------------------------------------------------------------
# Aula invertida: el estudiante ve el video en casa y responde las preguntas
# ---------------------------------------------------------------------------
class ClaseInvertida(models.Model):
    """Un video (YouTube u otro enlace) con preguntas en minutos del video (como Edpuzzle).

    preguntas = [{'texto', 'tipo': 'multiple'|'vf'|'abierta', 'opciones': [{'texto', 'correcta'}], 'segundo', 'puntos'}]
    Las de selección con una correcta se califican solas; las abiertas las califica el docente con puntos.
    La nota sale de los puntos: lo ganado sobre lo calificado, en la escala del aula.
    """
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name='invertidas')
    titulo = models.CharField(max_length=60, help_text='Es también el nombre de la columna en la planilla.')
    video = models.URLField(max_length=300)
    instrucciones = models.TextField(blank=True)
    texto_preguntas = models.TextField(blank=True, help_text='Las preguntas tal como las pegó el docente.')
    preguntas = models.JSONField(default=list, blank=True)
    publicada = models.BooleanField(default=True)
    para = models.JSONField(default=list, blank=True, help_text='Vacío: toda la clase. Si no, solo los estudiantes escogidos.')
    periodo = models.ForeignKey('notas.PeriodoAcademico', on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='+')
    componente = models.CharField(max_length=6, blank=True)
    creada = models.DateTimeField(auto_now_add=True)
    pasada_planilla = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-creada']

    def __str__(self):
        return self.titulo

    @property
    def youtube_id(self):
        import re
        m = re.search(r'(?:youtu\.be/|youtube\.com/(?:watch\?(?:.*&)?v=|embed/|shorts/|live/))([\w-]{11})', self.video or '')
        return m.group(1) if m else ''

    @property
    def calificables(self):
        return sum(1 for p in self.preguntas if any(o.get('correcta') for o in p.get('opciones', [])))

    @property
    def total_puntos(self):
        from .invertida import puntos_de
        return sum(puntos_de(p) for p in self.preguntas if p.get('opciones') and any(o.get('correcta') for o in p['opciones'])
                   or not p.get('opciones'))

    @property
    def abiertas(self):
        return sum(1 for p in self.preguntas if not p.get('opciones'))

    @property
    def con_pausas(self):
        """El video se pausa en las preguntas que tienen minuto (solo con YouTube)."""
        return bool(self.youtube_id) and any(p.get('segundo') is not None for p in self.preguntas)


class RespuestaInvertida(models.Model):
    @property
    def pct_visto(self):
        return min(100, round(self.visto_hasta * 100 / self.duracion)) if self.duracion else None

    clase = models.ForeignKey(ClaseInvertida, on_delete=models.CASCADE, related_name='respuestas')
    estudiante = models.ForeignKey('notas.Estudiante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='+')
    integrante = models.ForeignKey('salon_digital.Integrante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='+')
    respuestas = models.JSONField(default=dict, blank=True)     # {'0': índice de la opción | texto}
    aciertos = models.PositiveSmallIntegerField(default=0)
    nota = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    nota_manual = models.BooleanField(default=False)
    comentario = models.TextField(blank=True, verbose_name='Comentario para el estudiante')
    # Puntos que el docente le dio a cada pregunta abierta: {'3': 1.5}
    puntos_docente = models.JSONField(default=dict, blank=True)
    enviada = models.DateTimeField(auto_now_add=True)
    # Mientras ve el video se guardan las respuestas que va dando (terminada=False).
    terminada = models.BooleanField(default=True)
    visto_hasta = models.PositiveIntegerField(default=0, help_text='Segundo más lejano que vio del video.')
    duracion = models.PositiveIntegerField(default=0, help_text='Duración del video en segundos.')

    class Meta:
        ordering = ['enviada']
        constraints = [
            models.UniqueConstraint(fields=['clase', 'estudiante'], condition=models.Q(estudiante__isnull=False),
                                    name='aula_invertida_una_por_estudiante'),
            models.UniqueConstraint(fields=['clase', 'integrante'], condition=models.Q(integrante__isnull=False),
                                    name='aula_invertida_una_por_integrante'),
        ]


# ---------------------------------------------------------------------------
# Gamificación: juegos con las preguntas del docente (o de los bancos de prueba)
# ---------------------------------------------------------------------------
class JuegoAula(models.Model):
    TIPOS = [
        ('laberinto', 'Laberinto comelón'),
        ('tanques', 'Batalla de tanques'),
        ('tiro', 'Tiro al vuelo'),
        ('salto', 'Salto al vacío'),
        ('puente', 'Puente seguro'),
        ('escape', 'Sala de escape'),
        ('penaltis', 'Penaltis'),
        ('tenis', 'Tenis'),
        ('carrera', 'Carrera de carriles'),
        ('baloncesto', 'Baloncesto'),
        ('bandera', 'Captura la bandera'),
        ('impostor', 'Expulsa al impostor'),
        ('dibujo', 'Arma el dibujo'),
        ('tesoro', 'Búsqueda del tesoro'),
        ('carretera', 'Carretera del saber'),
        ('unir', 'Une con líneas'),
        ('boxeo', 'Boxeo del saber'),
        ('animaplano', 'Animaplano'),
        ('ovejas', 'Ovejas y lobos'),
    ]
    # Cuántas opciones caben en cada juego (las demás, 4). El editor no deja poner más.
    MAX_OPCIONES = {'boxeo': 2, 'carretera': 6, 'ovejas': 6, 'laberinto': 8, 'tiro': 8, 'impostor': 8, 'dibujo': 8,
                    'tesoro': 8, 'unir': 8, 'animaplano': 8}
    # Se pueden jugar entre dos en el mismo equipo (sin nota: es una sola cuenta).
    DOS_JUGADORES = ('penaltis', 'tenis', 'boxeo')
    # Terminan solos (se define la tanda o se acaba el partido): la nota es sobre lo que respondió.
    TERMINAN_SOLOS = ('penaltis', 'tenis', 'boxeo')
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name='juegos')
    tipo = models.CharField(max_length=10, choices=TIPOS, default='laberinto')
    titulo = models.CharField(max_length=60, help_text='Es también el nombre de la columna en la planilla.')
    texto_preguntas = models.TextField(blank=True)
    preguntas = models.JSONField(default=list, blank=True)     # mismo formato que ClaseInvertida
    segundos = models.PositiveSmallIntegerField(default=20, help_text='Tiempo por pregunta (en los juegos con reloj).')
    minutos = models.PositiveSmallIntegerField(default=5, help_text='Duración del partido de tenis.')
    VELOCIDADES = [('lenta', 'Lenta'), ('normal', 'Normal'), ('rapida', 'Rápida')]
    RITMO = {'lenta': .6, 'normal': 1, 'rapida': 1.3}
    velocidad = models.CharField(max_length=6, choices=VELOCIDADES, default='normal',
                                 help_text='Lenta: todo se mueve más despacio y hay más tiempo para responder.')
    publicado = models.BooleanField(default=True)
    para = models.JSONField(default=list, blank=True)
    periodo = models.ForeignKey('notas.PeriodoAcademico', on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='+')
    componente = models.CharField(max_length=6, blank=True)
    creado = models.DateTimeField(auto_now_add=True)
    pasado_planilla = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-creado']

    def __str__(self):
        return f'{self.titulo} ({self.get_tipo_display()})'


class ResultadoJuegoAula(models.Model):
    """La mejor nota de cada estudiante en el juego (y cuántas veces lo jugó)."""
    juego = models.ForeignKey(JuegoAula, on_delete=models.CASCADE, related_name='resultados')
    estudiante = models.ForeignKey('notas.Estudiante', on_delete=models.CASCADE, null=True, blank=True, related_name='+')
    integrante = models.ForeignKey('salon_digital.Integrante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='+')
    aciertos = models.PositiveSmallIntegerField(default=0)
    total = models.PositiveSmallIntegerField(default=0)
    puntaje = models.PositiveIntegerField(default=0)
    nota = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    ultima_nota = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    intentos = models.PositiveSmallIntegerField(default=0)
    # Qué opción escogió en cada pregunta ({"número de pregunta": opción; -1 = se le acabó el tiempo}):
    # el primer intento (lo que sabía) y el último. Con esto el docente ve qué preguntas fallan más.
    primeras = models.JSONField(default=dict, blank=True)
    ultimas = models.JSONField(default=dict, blank=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['juego', 'estudiante'], condition=models.Q(estudiante__isnull=False),
                                    name='aula_juego_uno_por_estudiante'),
            models.UniqueConstraint(fields=['juego', 'integrante'], condition=models.Q(integrante__isnull=False),
                                    name='aula_juego_uno_por_integrante'),
        ]


class PreguntaBanco(models.Model):
    """Banco de preguntas del docente, por tema. Las preguntas compartidas las pueden usar los demás
    docentes del mismo colegio. Desde el editor de juegos se traen al juego que se está armando."""
    propietario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='preguntas_banco')
    colegio = models.ForeignKey('notas.Colegio', on_delete=models.CASCADE, null=True, blank=True, related_name='+')
    tema = models.CharField(max_length=80)
    competencia = models.CharField(max_length=80, blank=True)
    grado = models.SmallIntegerField(null=True, blank=True)
    texto = models.TextField()
    opciones = models.JSONField(default=list)               # [{texto, correcta}]
    compartida = models.BooleanField(default=False)
    usos = models.PositiveIntegerField(default=0)            # veces que se ha llevado a un juego
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['tema', '-creada']
        indexes = [models.Index(fields=['propietario', 'tema']), models.Index(fields=['colegio', 'compartida'])]

    def __str__(self):
        return self.texto[:60]


class GrabacionEvento(models.Model):
    """Un trozo (unos 30 s) de la grabación de cámara y micrófono de un participante, en los eventos donde el
    organizador la exige. Privada: solo la ven los organizadores. Se borra sola a los días que diga el evento."""
    participacion = models.ForeignKey('ParticipacionEvento', on_delete=models.CASCADE, related_name='grabaciones')
    numero = models.PositiveIntegerField(default=0)
    archivo = models.FileField(upload_to=almacen.ruta_grabacion, storage=almacen.privado)
    tipo = models.CharField(max_length=60, blank=True)          # video/webm, video/mp4…
    segundos = models.FloatField(default=0)                     # minuto de la olimpiada en que empieza el trozo
    bytes = models.PositiveIntegerField(default=0)
    nube = models.CharField(max_length=10, blank=True)          # 'google' / 'onedrive' si ya se copió a la nube del organizador
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['participacion', 'numero', 'pk']


@receiver(post_delete, sender=GrabacionEvento)
def _borrar_archivo_grabacion(sender, instance, **kwargs):
    """Al borrar la grabación (o el evento, o la participación) también se borra el archivo."""
    if instance.archivo:
        try:
            instance.archivo.delete(save=False)
        except Exception:
            pass


class ProgresoLogica(models.Model):
    """El avance de un estudiante en un juego de lógica del aula: los niveles superados, con sus estrellas,
    movimientos, tiempo y ayudas. Antes solo quedaba en el navegador; ahora lo ve el docente."""
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name='progresos_logica')
    estudiante = models.ForeignKey('notas.Estudiante', on_delete=models.CASCADE, null=True, blank=True, related_name='+')
    integrante = models.ForeignKey('salon_digital.Integrante', on_delete=models.CASCADE, null=True, blank=True, related_name='+')
    juego = models.CharField(max_length=16)
    niveles = models.JSONField(default=dict, blank=True)      # {"3": {"estrellas", "movs", "segundos", "ayudas", "fecha"}}
    total = models.PositiveSmallIntegerField(default=0)       # cuántos niveles tiene el juego
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['aula', 'juego', 'estudiante'], condition=models.Q(estudiante__isnull=False),
                                    name='aula_logica_uno_por_estudiante'),
            models.UniqueConstraint(fields=['aula', 'juego', 'integrante'], condition=models.Q(integrante__isnull=False),
                                    name='aula_logica_uno_por_integrante'),
        ]

    @property
    def superados(self):
        return len(self.niveles)

    @property
    def estrellas(self):
        return sum(int(v.get('estrellas') or 0) for v in self.niveles.values())

    @property
    def segundos(self):
        return sum(int(v.get('segundos') or 0) for v in self.niveles.values())

    @property
    def ayudas(self):
        return sum(int(v.get('ayudas') or 0) for v in self.niveles.values())


# ---------------------------------------------------------------------------
# Mascota académica: se cuida respondiendo preguntas
# ---------------------------------------------------------------------------
class MascotaAula(models.Model):
    """La mascota virtual de un estudiante en una clase. Sus necesidades bajan con las horas;
    se atienden respondiendo preguntas. Si se le acaban dos, se desmaya y la racha vuelve a cero."""
    ESPECIES = [('dragon', 'Dragoncito'), ('gato', 'Gatico'), ('robot', 'Robotín'), ('buho', 'Búho'),
                ('ajolote', 'Ajolote'), ('perro', 'Perrito')]
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name='mascotas')
    estudiante = models.ForeignKey('notas.Estudiante', on_delete=models.CASCADE, null=True, blank=True, related_name='+')
    integrante = models.ForeignKey('salon_digital.Integrante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='+')
    especie = models.CharField(max_length=10, choices=ESPECIES, default='dragon')
    nombre = models.CharField(max_length=20)
    hambre = models.FloatField(default=80)      # 100 = llena, 0 = muerta de hambre
    sueno = models.FloatField(default=80)       # 100 = descansada
    higiene = models.FloatField(default=80)     # 100 = limpia
    diversion = models.FloatField(default=80)   # 100 = feliz de tanto jugar; 0 = aburrida
    ultimo_juego = models.DateTimeField(null=True, blank=True, help_text='Última partida que le subió el ánimo (para no abusar).')
    juego_reciente = models.CharField(max_length=80, blank=True, help_text='Con qué jugó la última vez (para el mensaje).')
    actualizada = models.DateTimeField(default=timezone.now)
    nacida = models.DateTimeField(default=timezone.now, help_text='Desde cuándo lleva viva (la racha).')
    mejor_racha = models.PositiveIntegerField(default=0)
    debil = models.BooleanField(default=False)
    reanimar = models.PositiveSmallIntegerField(default=0, help_text='Aciertos que lleva para reanimarla.')
    respondidas = models.PositiveIntegerField(default=0)
    aciertos = models.PositiveIntegerField(default=0)
    pendiente = models.JSONField(default=dict, blank=True, help_text='La pregunta que está respondiendo (la califica el servidor).')
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['aula', 'estudiante'], condition=models.Q(estudiante__isnull=False),
                                    name='aula_mascota_una_por_estudiante'),
            models.UniqueConstraint(fields=['aula', 'integrante'], condition=models.Q(integrante__isnull=False),
                                    name='aula_mascota_una_por_integrante'),
        ]

    def __str__(self):
        return f'{self.nombre} ({self.get_especie_display()})'


# ---------------------------------------------------------------------------
# Eventos del colegio (en Mi Salón Virtual): por ahora, la olimpiada de matemáticas
# ---------------------------------------------------------------------------
class Evento(models.Model):
    """Un evento del colegio. Se crea apagado: los estudiantes solo lo ven cuando el organizador lo activa."""
    TIPOS = [('olimpiada', 'Olimpiada de matemáticas')]
    ALCANCES = [('colegio', 'Solo los estudiantes de mi colegio'), ('codigo', 'Abierto: entra quien tenga el código del evento')]
    # Sin colegio: lo creó un docente de Salón Digital (siempre es abierto con código)
    colegio = models.ForeignKey('notas.Colegio', on_delete=models.CASCADE, related_name='eventos_aula', null=True, blank=True)
    creador = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='eventos_creados')
    alcance = models.CharField(max_length=8, choices=ALCANCES, default='colegio')
    codigo = models.CharField(max_length=8, unique=True, null=True, blank=True)
    tipo = models.CharField(max_length=12, choices=TIPOS, default='olimpiada')
    titulo = models.CharField(max_length=80)      # lo escribe el organizador
    activo = models.BooleanField(default=False)
    # Además de los administradores del colegio, estos docentes también lo organizan
    organizadores = models.ManyToManyField(User, blank=True, related_name='eventos_organizados')
    config = models.JSONField(default=dict, blank=True)     # juegos, bloques, minutos, descanso, cada, por_parada
    preguntas = models.JSONField(default=list, blank=True)  # [{ciclo, categoria, texto, opciones:[{texto, correcta}], origen}]
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creado']

    def __str__(self):
        return self.titulo

    def save(self, *args, **kwargs):
        if not self.codigo:
            import secrets
            letras = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
            while True:
                c = ''.join(secrets.choice(letras) for _ in range(6))
                if not Evento.objects.filter(codigo=c).exists():
                    self.codigo = c
                    break
        super().save(*args, **kwargs)


class ParticipacionEvento(models.Model):
    """Lo que lleva un estudiante en el evento. El servidor cuenta los puntos y califica las preguntas."""
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='participaciones')
    # Estudiante del colegio (entra con su cuenta) o inscrito con el código del evento (sin cuenta)
    estudiante = models.ForeignKey('notas.Estudiante', on_delete=models.CASCADE, related_name='+', null=True, blank=True)
    nombre = models.CharField(max_length=120, blank=True)
    institucion = models.CharField(max_length=120, blank=True)
    grado = models.SmallIntegerField(null=True, blank=True)
    token = models.CharField(max_length=40, blank=True, db_index=True)
    ciclo = models.CharField(max_length=16)
    puntos = models.PositiveIntegerField(default=0)
    bonos = models.PositiveIntegerField(default=0)            # preguntas de competencia bien respondidas
    preguntas_hechas = models.PositiveIntegerField(default=0)
    segundos_ultimo_punto = models.FloatField(default=0)      # tiempo de juego hasta el último punto
    bloque = models.PositiveSmallIntegerField(default=1)
    terminada = models.BooleanField(default=False)
    empezada = models.DateTimeField(default=timezone.now)
    actualizada = models.DateTimeField(auto_now=True)
    secuencia = models.PositiveIntegerField(default=0)        # para no contar dos veces lo que llega repetido
    registro = models.JSONField(default=list, blank=True)     # [{tipo, juego, nivel, t, ...}]
    pendiente = models.JSONField(default=dict, blank=True)    # la pregunta que se está respondiendo
    vistas = models.JSONField(default=list, blank=True)       # preguntas ya hechas (para no repetir)
    # Inscripción de los que vienen de fuera del colegio (eventos abiertos): si el organizador pide aprobarlas,
    # quedan pendientes hasta que las apruebe (con los cupos por institución y por nivel que haya puesto).
    ESTADOS = [('aprobada', 'Aprobada'), ('pendiente', 'Pendiente de aprobación'), ('rechazada', 'Rechazada')]
    estado = models.CharField(max_length=10, choices=ESTADOS, default='aprobada', db_index=True)
    datos = models.JSONField(default=dict, blank=True)        # documento, ciudad, contacto, acompañante, clave, motivo

    class Meta:
        constraints = [models.UniqueConstraint(fields=['evento', 'estudiante'], condition=models.Q(estudiante__isnull=False),
                                               name='aula_evento_una_participacion')]

    @property
    def nombre_completo(self):
        return self.estudiante.user.get_full_name() if self.estudiante_id else self.nombre

    @property
    def de_donde(self):
        if self.estudiante_id:
            return self.estudiante.curso.nombre if self.estudiante.curso_id else ''
        return self.institucion

    @property
    def tiempo_efectivo(self):
        """Tiempo hasta el último punto menos 30 s por cada pregunta bien respondida."""
        return max(0.0, self.segundos_ultimo_punto - 30 * self.bonos)


# ---------------------------------------------------------------------------
# Compartir con un colega: lo recibe en «Compartido conmigo» y lo agrega a una de sus clases
# ---------------------------------------------------------------------------
class CompartidoDocente(models.Model):
    TIPOS = [('actividad', 'Actividad interactiva'), ('invertida', 'Clase invertida'), ('publicacion', 'Publicación'),
             ('pagina', 'Taller HTML'), ('muro', 'Publicación de la comunidad')]
    de = models.ForeignKey(User, on_delete=models.CASCADE, related_name='compartidos_enviados')
    para = models.ForeignKey(User, on_delete=models.CASCADE, related_name='compartidos_recibidos')
    tipo = models.CharField(max_length=12, choices=TIPOS)
    objeto_id = models.PositiveIntegerField()
    titulo = models.CharField(max_length=200)
    mensaje = models.CharField(max_length=300, blank=True)
    creado = models.DateTimeField(auto_now_add=True)
    usado = models.DateTimeField(null=True, blank=True, help_text='Cuándo lo agregó a una de sus clases.')

    class Meta:
        ordering = ['-creado']

    def __str__(self):
        return f'{self.get_tipo_display()} «{self.titulo}» para {self.para}'


# ---------------------------------------------------------------------------
# Tablero de la clase (Pizarra): pantalla infinita con trazos, textos e imágenes; se comparte con un aula
# ---------------------------------------------------------------------------
class TableroClase(models.Model):
    """Un tablero del docente. Los objetos están en coordenadas del «mundo» (la pantalla infinita).

    objetos = [{'id', 't': 'trazo'|'linea'|'texto'|'imagen', 'a': autor ('d' docente o clave del estudiante), ...}]
    cambios = [[version, operación], …] las últimas operaciones: así cada pantalla pide solo lo nuevo.
    """
    autor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tableros_clase')
    titulo = models.CharField(max_length=80, default='Tablero de la clase')
    fondo = models.CharField(max_length=10, default='cuadros')
    objetos = models.JSONField(default=list, blank=True)
    cambios = models.JSONField(default=list, blank=True)
    version = models.PositiveIntegerField(default=0)
    aula = models.ForeignKey(Aula, on_delete=models.SET_NULL, null=True, blank=True, related_name='tableros',
                             help_text='La clase con la que está compartido (vacío: solo lo ve el docente).')
    editan_estudiantes = models.BooleanField(default=False, help_text='Los estudiantes de la clase pueden escribir en él.')
    carpeta = models.CharField(max_length=60, blank=True, default='', help_text='Para ordenar el repositorio: un grupo, un tema…')
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-actualizado']

    def __str__(self):
        return self.titulo


class ImagenTablero(models.Model):
    tablero = models.ForeignKey(TableroClase, on_delete=models.CASCADE, related_name='imagenes')
    archivo = models.FileField(upload_to=almacen.ruta_tablero, storage=almacen.privado)
    ancho = models.PositiveIntegerField(default=0)
    alto = models.PositiveIntegerField(default=0)
    peso = models.PositiveIntegerField(default=0, help_text='Bytes: cuentan en la nube del docente.')
    creada = models.DateTimeField(auto_now_add=True)
