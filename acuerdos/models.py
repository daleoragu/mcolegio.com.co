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
    ('observaciones', 'Observaciones', ''),
]
SECCIONES_POR_DEFECTO = ['competencias', 'indicadores', 'metodologia', 'compromisos', 'recuperacion']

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
    mostrar_notas = models.BooleanField(default=True, verbose_name='Mostrar las notas planeadas (Taller 1, Quiz…)')
    firma_estudiante = models.BooleanField(default=True, verbose_name='Firma del representante de los estudiantes')
    firma_acudiente = models.BooleanField(default=False, verbose_name='Firma del acudiente')
    blanco_negro = models.BooleanField(default=False, verbose_name='Sin colores (para fotocopiar)')
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Configuración del acuerdo pedagógico'
        verbose_name_plural = 'Configuraciones del acuerdo pedagógico'

    def __str__(self):
        return f'Acuerdo pedagógico · {self.colegio}'

    def secciones_activas(self):
        """[(clave, título)] en el orden del colegio."""
        validas = {c for c, _, _ in SECCIONES}
        claves = [c for c in (self.secciones or SECCIONES_POR_DEFECTO) if c in validas]
        nombres = {c: t for c, t, _ in SECCIONES}
        nombres.update({k: v for k, v in (self.nombres_secciones or {}).items() if v})
        return [(c, nombres[c]) for c in claves]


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
