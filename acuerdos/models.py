"""El acuerdo pedagógico de cada asignatura en cada periodo.

Lo que se evalúa (componentes, porcentajes, nodos y las notas planeadas) NO se
escribe aquí: sale de la configuración de calificaciones y de «Mis planillas»,
así el acuerdo siempre dice lo mismo que la planilla. El docente agrega los
textos: lo que va al lado de cada componente, nodo o nota (criterios,
evidencias, fechas) y las secciones del acuerdo (competencias, metodología…).
Los indicadores de desempeño son los mismos del boletín (IndicadorLogroPeriodo).
"""
from django.conf import settings
from django.db import models

from notas.models import AsignacionDocente, Colegio, PeriodoAcademico

# Secciones de texto que puede tener el acuerdo: (clave, título por defecto, ayuda).
# 'indicadores' es especial: son los indicadores de logro del periodo (los del boletín).
SECCIONES = [
    ('competencias', 'Competencias y estándares', 'Lo que se espera que el estudiante desarrolle en el periodo.'),
    ('indicadores', 'Indicadores de desempeño', 'Los mismos indicadores de logro que salen en el boletín.'),
    ('contenidos', 'Temas y contenidos', 'Los temas o ejes que se trabajarán.'),
    ('metodologia', 'Metodología', 'Cómo se trabajará en clase.'),
    ('recursos', 'Recursos y materiales', 'Lo que el estudiante necesita.'),
    ('compromisos', 'Compromisos', 'Lo que se comprometen a hacer el estudiante y el docente.'),
    ('recuperacion', 'Actividades de apoyo y recuperación', 'Qué pasa con quien no alcanza los logros.'),
    ('criterios', 'Criterios de evaluación', 'Qué se tiene en cuenta para calificar.'),
    ('evidencias', 'Evidencias de aprendizaje', 'Lo que el estudiante entrega o muestra para demostrar lo aprendido.'),
    ('dba', 'Derechos básicos de aprendizaje (DBA)', 'Los DBA que se trabajan en el periodo.'),
    ('cronograma', 'Cronograma', 'Qué se hace cada semana y cuándo se entrega.'),
    ('proyecto', 'Proyecto transversal', 'El proyecto con el que se articula la asignatura.'),
    ('tareas', 'Tareas y trabajos', 'Cómo se dejan, cómo se entregan y qué pasa con las entregas tarde.'),
    ('normas', 'Normas de clase', 'Los acuerdos de convivencia dentro del aula.'),
    ('autoevaluacion', 'Autoevaluación y coevaluación', 'Cómo participa el estudiante en su propia evaluación.'),
    ('inclusion', 'Flexibilización y ajustes razonables', 'Los ajustes para estudiantes con PIAR o necesidades particulares.'),
    ('bibliografia', 'Bibliografía y enlaces', ''),
    ('observaciones', 'Observaciones', ''),
]
SECCIONES_POR_DEFECTO = ['competencias', 'indicadores', 'metodologia', 'compromisos', 'recuperacion']

# Cómo se llena cada sección: texto corrido, lista de puntos (un renglón = un punto) o un cuadro con columnas.
FORMAS = [('texto', 'Texto'), ('lista', 'Lista de puntos'), ('tabla', 'Cuadro con columnas')]
FORMAS_POR_DEFECTO = {
    'recursos': {'forma': 'lista'}, 'compromisos': {'forma': 'lista'}, 'evidencias': {'forma': 'lista'},
    'normas': {'forma': 'lista'}, 'bibliografia': {'forma': 'lista'}, 'criterios': {'forma': 'lista'},
    'cronograma': {'forma': 'tabla', 'columnas': ['Semana', 'Tema', 'Actividades', 'Entrega']},
}
MAX_COLUMNAS = 6
MAX_CUADROS = 4
CUADRO_POR_DEFECTO = 'Qué se evalúa y cuándo'
NIVELES = [('comp', 'Componentes'), ('nodo', 'Nodos'), ('nota', 'Notas (Taller 1, Quiz…)')]

ESTILOS = [
    ('tabla', 'Tabla clásica'),
    ('tarjetas', 'Por componentes (moderno)'),
    ('acta', 'Acta con cláusulas'),
    ('compacto', 'Compacto (una hoja)'),
]
ENCABEZADOS = [
    ('colegio', 'El encabezado del colegio'),
    ('calidad', 'Formato de calidad (código, versión y página)'),
    ('sencillo', 'Sencillo (una franja con el escudo)'),
]


class ConfiguracionAcuerdo(models.Model):
    """Cómo es el acuerdo pedagógico en este colegio."""
    colegio = models.OneToOneField(Colegio, on_delete=models.CASCADE, related_name='config_acuerdo')
    titulo = models.CharField(max_length=80, default='ACUERDO PEDAGÓGICO', verbose_name='Título del documento')
    requiere_aprobacion = models.BooleanField(
        default=False, verbose_name='La administración aprueba cada acuerdo',
        help_text='Si se marca, el docente lo envía a revisión y en el PDF sale «Aprobado por» con el nombre de quien '
                  'lo aprobó. Mientras no esté aprobado, el PDF lleva la marca BORRADOR.')
    estilo = models.CharField(max_length=10, choices=ESTILOS, default='tabla', verbose_name='Estilo')
    docente_escoge_estilo = models.BooleanField(default=True, verbose_name='Cada docente puede escoger otro estilo')
    encabezado = models.CharField(max_length=10, choices=ENCABEZADOS, default='colegio', verbose_name='Encabezado')
    # Formato de calidad (SGC)
    proceso = models.CharField(max_length=80, blank=True, default='Gestión académica', verbose_name='Proceso')
    codigo = models.CharField(max_length=30, blank=True, verbose_name='Código del formato', help_text='Ej.: GA-F-07')
    version = models.CharField(max_length=10, blank=True, verbose_name='Versión')
    fecha_version = models.DateField(null=True, blank=True, verbose_name='Fecha de la versión')
    introduccion = models.TextField(
        blank=True, verbose_name='Texto de introducción',
        help_text='Sale arriba en todos los acuerdos. Ej.: «De acuerdo con el Sistema Institucional de Evaluación (SIEE)…».')
    secciones = models.JSONField(default=list, blank=True, verbose_name='Secciones')
    nombres_secciones = models.JSONField(default=dict, blank=True, help_text='{clave: título propio del colegio}')
    textos_por_defecto = models.JSONField(default=dict, blank=True,
                                          help_text='{clave: texto con el que arranca cada acuerdo nuevo}')
    secciones_propias = models.JSONField(default=list, blank=True,
                                         help_text='[{clave: "p1", titulo, ayuda}] secciones que creó el colegio')
    formas = models.JSONField(default=dict, blank=True, help_text='{clave: {forma, columnas}}')
    cuadros = models.JSONField(default=list, blank=True,
                               help_text='Títulos de los cuadros que van al lado de cada componente, nodo o nota.')
    niveles = models.JSONField(default=list, blank=True, help_text="Dónde escribe el docente: 'comp', 'nodo', 'nota'.")
    textos_componentes = models.JSONField(default=dict, blank=True,
                                          help_text='{codigo: descripción fija del componente que pone el colegio}')
    mostrar_notas = models.BooleanField(default=True, verbose_name='Mostrar las notas planeadas (Taller 1, Quiz…)')
    docente_escoge_notas = models.BooleanField(
        default=True, verbose_name='Cada docente decide si salen sus notas o solo los componentes y nodos')
    cantidad_notas = models.BooleanField(
        default=True, verbose_name='Cuando no salen las notas, decir cuántas notas lleva cada componente o nodo (aproximado)')
    firma_estudiante = models.BooleanField(default=True, verbose_name='Firma del representante de los estudiantes')
    firma_acudiente = models.BooleanField(default=False, verbose_name='Firma del acudiente')
    blanco_negro = models.BooleanField(default=False, verbose_name='Sin colores (para fotocopiar)')
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Configuración del acuerdo pedagógico'
        verbose_name_plural = 'Configuraciones del acuerdo pedagógico'

    def __str__(self):
        return f'Acuerdo pedagógico · {self.colegio}'

    def catalogo(self):
        """Todas las secciones posibles: las de la plataforma y las que creó el colegio. [(clave, título, ayuda)]"""
        propias = [(p['clave'], p.get('titulo') or 'Sección', p.get('ayuda', ''))
                   for p in (self.secciones_propias or []) if p.get('clave')]
        return list(SECCIONES) + propias

    def secciones_activas(self):
        """[(clave, título)] en el orden del colegio."""
        catalogo = self.catalogo()
        validas = {c for c, _, _ in catalogo}
        claves = [c for c in (self.secciones or SECCIONES_POR_DEFECTO) if c in validas]
        nombres = {c: t for c, t, _ in catalogo}
        nombres.update({k: v for k, v in (self.nombres_secciones or {}).items() if v and k in validas})
        return [(c, nombres[c]) for c in claves]

    def forma_de(self, clave):
        """(forma, columnas) de una sección. Los indicadores siempre son lista."""
        if clave == 'indicadores':
            return 'lista', []
        d = (self.formas or {}).get(clave) or FORMAS_POR_DEFECTO.get(clave) or {}
        forma = d.get('forma') if d.get('forma') in dict(FORMAS) else 'texto'
        columnas = [c for c in (d.get('columnas') or []) if c][:MAX_COLUMNAS] if forma == 'tabla' else []
        if forma == 'tabla' and not columnas:
            columnas = ['Columna 1', 'Columna 2']
        return forma, columnas

    def lista_cuadros(self):
        """[(clave, título)] de los cuadros al lado de cada componente. El primero tiene clave '' (así quedan
        los textos que ya existían)."""
        titulos = [t for t in (self.cuadros or []) if t][:MAX_CUADROS] or [CUADRO_POR_DEFECTO]
        return [('' if i == 0 else f'c{i + 1}', t) for i, t in enumerate(titulos)]

    def lista_niveles(self):
        return [n for n in (self.niveles or ['comp', 'nodo', 'nota']) if n in dict(NIVELES)]


class AcuerdoPedagogico(models.Model):
    BORRADOR, ENVIADO, APROBADO, DEVUELTO = 'BORRADOR', 'ENVIADO', 'APROBADO', 'DEVUELTO'
    ESTADOS = [(BORRADOR, 'En elaboración'), (ENVIADO, 'Enviado a revisión'),
               (APROBADO, 'Aprobado'), (DEVUELTO, 'Devuelto con observaciones')]

    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name='acuerdos_pedagogicos')
    asignacion = models.ForeignKey(AsignacionDocente, on_delete=models.CASCADE, related_name='acuerdos')
    periodo = models.ForeignKey(PeriodoAcademico, on_delete=models.CASCADE, related_name='acuerdos')
    # {clave de sección: texto}
    textos = models.JSONField(default=dict, blank=True)
    # Lo que va al lado de cada componente, nodo o nota: {'comp|SABER': …, 'nodo|SABER|Tareas': …, 'nota|SABER|Taller 1': …}
    detalle = models.JSONField(default=dict, blank=True)
    estilo = models.CharField(max_length=10, choices=ESTILOS, blank=True, help_text='Vacío: el del colegio.')
    mostrar_notas = models.BooleanField(null=True, blank=True, help_text='Vacío: lo que diga el colegio.')
    estado = models.CharField(max_length=10, choices=ESTADOS, default=BORRADOR)
    enviado = models.DateTimeField(null=True, blank=True)
    revisado_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='+')
    revisado = models.DateTimeField(null=True, blank=True)
    cargo_revisor = models.CharField(max_length=60, blank=True)
    comentario = models.TextField(blank=True, verbose_name='Observaciones de la revisión')
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('asignacion', 'periodo')
        verbose_name = 'Acuerdo pedagógico'
        verbose_name_plural = 'Acuerdos pedagógicos'

    def __str__(self):
        return f'Acuerdo · {self.asignacion.materia} {self.asignacion.curso} · {self.periodo}'

    @property
    def aprobado(self):
        return self.estado == self.APROBADO
