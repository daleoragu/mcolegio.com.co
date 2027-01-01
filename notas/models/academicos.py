# notas/models/academicos.py
from django.db import models
from django.db.models import F, Q
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
import datetime

from django.contrib.auth.models import User
from .perfiles import Docente, Estudiante, Curso, Colegio, _ano_de_hoy

class AreaConocimiento(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="areas_conocimiento", null=True)
    nombre = models.CharField(max_length=100, verbose_name="Nombre del Área")
    materias = models.ManyToManyField('Materia', through='PonderacionAreaMateria', related_name='areas_ponderadas')
    def __str__(self): return self.nombre
    def save(self, *args, **kwargs):
        self.nombre = self.nombre.upper()
        super().save(*args, **kwargs)
    class Meta:
        unique_together = ('nombre', 'colegio')
        verbose_name = "Área de Conocimiento"; verbose_name_plural = "Áreas de Conocimiento"; ordering = ['nombre']

# Componentes de evaluación: los tres de siempre conservan su código (las notas
# ya guardadas los usan) y los que el colegio agregue son C4, C5… Cómo se llama
# cada uno lo decide el colegio (ComponenteEvaluacion).
CODIGOS_LEGADO = ('SER', 'SABER', 'HACER')
CODIGOS_EXTRA = tuple(f'C{n}' for n in range(4, 13))
CODIGOS_COMPONENTE = CODIGOS_LEGADO + CODIGOS_EXTRA
CHOICES_COMPONENTE = [(c, c) for c in CODIGOS_COMPONENTE]


class Materia(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="materias", null=True)
    nombre = models.CharField(max_length=100, verbose_name="Nombre de la Materia")
    abreviatura = models.CharField(max_length=10, blank=True, null=True, verbose_name="Abreviatura")
    usar_ponderacion_equitativa = models.BooleanField(default=True, verbose_name="Usar ponderación equitativa por defecto")
    porcentaje_ser = models.PositiveIntegerField(default=30, validators=[MinValueValidator(0), MaxValueValidator(100)], verbose_name="Porcentaje SER por defecto")
    porcentaje_saber = models.PositiveIntegerField(default=40, validators=[MinValueValidator(0), MaxValueValidator(100)], verbose_name="Porcentaje SABER por defecto")
    porcentaje_hacer = models.PositiveIntegerField(default=30, validators=[MinValueValidator(0), MaxValueValidator(100)], verbose_name="Porcentaje HACER por defecto")
    
    # --- NUEVOS CAMPOS PARA FLEXIBILIDAD EN MATERIAS ESPECIALES ---
    promedia_en_boletin = models.BooleanField(default=True, verbose_name="¿Promedia en el Boletín?", help_text="Si se desmarca, no sumará al promedio general.")
    etiqueta_ser = models.CharField(max_length=30, default="SER", verbose_name="Nombre Componente 1 (Ser)")
    etiqueta_saber = models.CharField(max_length=30, default="SABER", verbose_name="Nombre Componente 2 (Saber)")
    etiqueta_hacer = models.CharField(max_length=30, default="HACER", verbose_name="Nombre Componente 3 (Hacer)")
    # {código: porcentaje} de cada componente del colegio. Los tres de siempre
    # también quedan en porcentaje_ser/saber/hacer (ver notas/componentes.py).
    pesos_componentes = models.JSONField(default=dict, blank=True, verbose_name="Porcentajes por componente")
    # Preescolar: la imagen que acompaña la dimensión en el boletín «por dimensiones».
    # Si no hay, sale un dibujo de la plataforma según el nombre (cognitiva, corporal…).
    imagen_boletin = models.ImageField(upload_to='dimensiones_boletin/', blank=True, null=True,
                                       verbose_name="Imagen en el boletín de preescolar",
                                       help_text="Opcional. Sale junto a la dimensión en el boletín por dimensiones.")
    # La que escogió el administrador en el banco (notas/boletin/banco_imagenes.py). Manda sobre la subida aquí.
    imagen_banco = models.CharField(max_length=60, blank=True, default='', verbose_name="Imagen del banco para el boletín")

    def __str__(self): return self.nombre
    def clean(self):
        super().clean()
        if not self.usar_ponderacion_equitativa and self.colegio_id:
            from ..componentes import suma_pesos
            total = suma_pesos(self)
            if total != 100:
                raise ValidationError(f"La suma de los porcentajes manuales debe ser 100 (va en {total}).")
    class Meta:
        unique_together = ('nombre', 'colegio')
        verbose_name = "Materia"; verbose_name_plural = "Materias"; ordering = ['nombre']

class PeriodoAcademico(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="periodos_academicos", null=True)
    nombre = models.CharField(max_length=20, choices=[('PRIMERO', 'Primer Periodo'), ('SEGUNDO', 'Segundo Periodo'), ('TERCERO', 'Tercer Periodo'), ('CUARTO', 'Cuarto Periodo')])
    # 1 a 4 según el nombre: los periodos siempre salen del primero al último, aunque las fechas
    # se hayan escrito mal (se llena solo al guardar).
    orden = models.PositiveSmallIntegerField(default=0, editable=False, db_index=True)
    # Función, no un número: se calcula al crear el periodo y no al arrancar el servidor (en enero seguía el año anterior).
    ano_lectivo = models.PositiveIntegerField(default=_ano_de_hoy)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    peso_porcentual = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal('25.00'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        verbose_name="Peso del periodo (%)",
        help_text="Solo se usa si el colegio activó la ponderación por periodos."
    )
    esta_activo = models.BooleanField(default=True, verbose_name="Ingreso de Notas Activo")
    reporte_parcial_activo = models.BooleanField(default=True, verbose_name="Reporte Parcial Activo")
    nivelaciones_activas = models.BooleanField(default=False, verbose_name="Nivelaciones Activas")
    # Cierre programado: a esa fecha y hora el plazo se cierra solo (ver notas/plazos.py).
    cierre_notas = models.DateTimeField(null=True, blank=True, verbose_name="Cierre programado del ingreso de notas")
    cierre_reporte_parcial = models.DateTimeField(null=True, blank=True,
                                                  verbose_name="Cierre programado del reporte parcial")
    cierre_nivelaciones = models.DateTimeField(null=True, blank=True,
                                               verbose_name="Cierre programado de las nivelaciones")
    class Meta:
        unique_together = ('nombre', 'ano_lectivo', 'colegio')
        verbose_name = "Periodo Académico"; verbose_name_plural = "Periodos Académicos"; ordering = ['-ano_lectivo', 'orden', 'fecha_inicio']
    ORDEN = {'PRIMERO': 1, 'SEGUNDO': 2, 'TERCERO': 3, 'CUARTO': 4}
    def __str__(self): return f"{self.get_nombre_display()} - {self.ano_lectivo}"
    def save(self, *args, **kwargs):
        self.orden = self.ORDEN.get(self.nombre, 9)
        if kwargs.get('update_fields') is not None and 'nombre' in kwargs['update_fields']:
            kwargs['update_fields'] = set(kwargs['update_fields']) | {'orden'}
        super().save(*args, **kwargs)
    def clean(self):
        if self.fecha_inicio >= self.fecha_fin: raise ValidationError("La fecha de inicio debe ser anterior a la fecha de fin.")

class AsignacionesDelAno(models.Manager):
    """La carga académica del año que se está trabajando (o del año pasado que se está consultando).
    Para recorrer todos los años: AsignacionDocente.todas. Ver notas/anos.py."""
    def get_queryset(self):
        from ..anos import ano_consulta
        qs = super().get_queryset()
        ano = ano_consulta()
        if ano:
            return qs.filter(ano_lectivo=ano)
        return qs.filter(Q(ano_lectivo=F('colegio__ano_vigente')) | Q(colegio__isnull=True))


class ImagenBoletin(models.Model):
    """Banco de imágenes del colegio para el boletín de preescolar: cada una sirve para las dimensiones o materias que quiera."""
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name='imagenes_boletin')
    nombre = models.CharField(max_length=60)
    categorias = models.JSONField(default=list, blank=True)
    archivo = models.ImageField(upload_to='dimensiones_boletin/banco/')
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creada']
        verbose_name = 'Imagen del boletín de preescolar'
        verbose_name_plural = 'Imágenes del boletín de preescolar'

    def __str__(self):
        return self.nombre


class AsignacionDocente(models.Model):
    objects = AsignacionesDelAno()
    todas = models.Manager()
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="asignaciones_docentes", null=True)
    docente = models.ForeignKey(Docente, on_delete=models.CASCADE, verbose_name="Docente")
    materia = models.ForeignKey(Materia, on_delete=models.CASCADE, verbose_name="Materia")
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE, verbose_name="Curso")
    intensidad_horaria_semanal = models.PositiveSmallIntegerField(default=0, verbose_name="Intensidad Horaria (IH)")
    usar_ponderacion_equitativa = models.BooleanField(default=True, verbose_name="Usar ponderación equitativa")
    porcentaje_ser = models.PositiveIntegerField(default=30, validators=[MinValueValidator(0), MaxValueValidator(100)])
    porcentaje_saber = models.PositiveIntegerField(default=40, validators=[MinValueValidator(0), MaxValueValidator(100)])
    porcentaje_hacer = models.PositiveIntegerField(default=30, validators=[MinValueValidator(0), MaxValueValidator(100)])
    pesos_componentes = models.JSONField(default=dict, blank=True, verbose_name="Porcentajes por componente")
    # Nodos (si el colegio los habilita): partes de un componente, cada una con su porcentaje
    # de la definitiva, p. ej. {"C4": [{"nombre": "Tareas", "peso": 40},
    #                                  {"nombre": "Evaluaciones", "peso": 30}]}   (el componente pesa 70)
    # A qué nodo va cada columna de notas queda en PlanNotas.nodos. Ver notas/componentes.py.
    nodos = models.JSONField(default=dict, blank=True, verbose_name="Nodos de evaluación")
    # Año lectivo de esta carga. Se pone solo al crearla (el vigente, o el que se consulta).
    ano_lectivo = models.PositiveIntegerField(null=True, blank=True, db_index=True, verbose_name="Año lectivo")
    class Meta:
        unique_together = ('docente', 'materia', 'curso', 'colegio', 'ano_lectivo')
        base_manager_name = 'todas'
        verbose_name = "Asignación Académica"; verbose_name_plural = "Asignaciones Académicas"; ordering = ['curso__nombre', 'materia__nombre']
    def __str__(self): return f"{self.docente} - {self.materia} en {self.curso}"

    def save(self, *args, **kwargs):
        if self.ano_lectivo is None:
            from ..anos import ano_consulta, ano_vigente
            colegio = self.colegio if self.colegio_id else None
            self.ano_lectivo = ano_consulta() or ano_vigente(colegio)
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()
        if not self.usar_ponderacion_equitativa:
            from ..componentes import suma_pesos
            total_porcentaje = suma_pesos(self)
            if total_porcentaje != 100 and total_porcentaje != 0:
                raise ValidationError(f"La suma de porcentajes debe ser 100 (o 0 si no promedia). Actualmente es {total_porcentaje}.")
    
    # Se conservan por compatibilidad: el porcentaje real lo calcula notas/componentes.py
    # para todos los componentes del colegio (pueden ser 1, 3, 5…).
    @property
    def ser_calc(self):
        from ..componentes import pesos
        return pesos(self).get('SER', Decimal('0'))

    @property
    def saber_calc(self):
        from ..componentes import pesos
        return pesos(self).get('SABER', Decimal('0'))

    @property
    def hacer_calc(self):
        from ..componentes import pesos
        return pesos(self).get('HACER', Decimal('0'))

class Calificacion(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="calificaciones", null=True)
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE)
    materia = models.ForeignKey(Materia, on_delete=models.CASCADE)
    periodo = models.ForeignKey(PeriodoAcademico, on_delete=models.CASCADE)
    docente = models.ForeignKey(Docente, on_delete=models.SET_NULL, null=True)
    TIPO_NOTA_CHOICES = ([('SER', 'Promedio Ser'), ('SABER', 'Promedio Saber'), ('HACER', 'Promedio Hacer')]
                         + [(c, f'Promedio componente {c[1:]}') for c in CODIGOS_EXTRA]
                         + [('PROM_PERIODO', 'Promedio del Periodo'), ('NIVELACION', 'Nota de Nivelación')])
    tipo_nota = models.CharField(max_length=12, choices=TIPO_NOTA_CHOICES)
    valor_nota = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('100'))])  # el rango real lo pone la escala del colegio
    es_recuperada = models.BooleanField(default=False, help_text="Indica si esta calificación de periodo fue recuperada con una nivelación.")
    
    # NUEVO CAMPO AÑADIDO PARA INCLUSIÓN
    observacion_inclusion = models.TextField(blank=True, null=True, verbose_name="Indicador de Inclusión", help_text="Indicador personalizado para estudiantes de inclusión")
    # Observación libre del docente sobre el estudiante en la asignatura (opcional).
    # Se guarda en la definitiva del periodo (PROM_PERIODO) y sale en el boletín.
    observacion = models.TextField(blank=True, default='', verbose_name="Observación de la asignatura")
    
    class Meta:
        unique_together = ('estudiante', 'materia', 'periodo', 'tipo_nota', 'colegio')
        verbose_name = "Calificación (Promedio)"; verbose_name_plural = "Calificaciones (Promedios)"
    def __str__(self): return f"{self.estudiante} | {self.materia} | {self.periodo.nombre} - {self.get_tipo_nota_display()}: {self.valor_nota}"

class NotaDetallada(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="notas_detalladas", null=True)
    calificacion_promedio = models.ForeignKey(Calificacion, on_delete=models.CASCADE, related_name='notas_detalladas')
    descripcion = models.CharField(max_length=100, help_text="Descripción de la nota (ej: 'Examen 1', 'Taller en clase')")
    valor_nota = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('100'))])  # el rango real lo pone la escala del colegio
    class Meta:
        verbose_name = "Nota Detallada"; verbose_name_plural = "Notas Detalladas"
    def __str__(self): return f"{self.descripcion}: {self.valor_nota}"

class IndicadorLogroPeriodo(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="indicadores_logro", null=True)
    asignacion = models.ForeignKey(AsignacionDocente, on_delete=models.CASCADE)
    periodo = models.ForeignKey(PeriodoAcademico, on_delete=models.CASCADE)
    descripcion = models.TextField()
    def __str__(self): return f"Indicador para {self.asignacion.materia} en {self.asignacion.curso}"

class ReporteParcial(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="reportes_parciales", null=True)
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE)
    asignacion = models.ForeignKey(AsignacionDocente, on_delete=models.CASCADE)
    periodo = models.ForeignKey(PeriodoAcademico, on_delete=models.CASCADE)
    presenta_dificultades = models.BooleanField(default=False)
    sugerencia = models.TextField(blank=True, default='', verbose_name='Qué le falta o qué debe entregar para mejorar')
    class Meta:
        unique_together = ('estudiante', 'asignacion', 'periodo', 'colegio')
        verbose_name = "Reporte Parcial"; verbose_name_plural = "Reportes Parciales"

class Observacion(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="observaciones", null=True)
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE)
    docente_reporta = models.ForeignKey(Docente, on_delete=models.SET_NULL, null=True)
    asignacion = models.ForeignKey(AsignacionDocente, on_delete=models.SET_NULL, null=True, blank=True)
    periodo = models.ForeignKey(PeriodoAcademico, on_delete=models.CASCADE, null=True, blank=True)
    TIPO_OBSERVACION_CHOICES = [('ACADEMICA', 'Académica'), ('CONVIVENCIA', 'Convivencia'), ('AUTOMATICA', 'Automática')]
    tipo_observacion = models.CharField(max_length=15, choices=TIPO_OBSERVACION_CHOICES, default='ACADEMICA')
    descripcion = models.TextField()
    fecha_reporte = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-fecha_reporte']; verbose_name = "Observación del Estudiante"; verbose_name_plural = "Observaciones del Estudiante"

class PlanDeMejoramiento(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="planes_mejoramiento", null=True)
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE)
    asignacion = models.ForeignKey(AsignacionDocente, on_delete=models.CASCADE)
    periodo_recuperado = models.ForeignKey(PeriodoAcademico, on_delete=models.CASCADE)
    descripcion_plan = models.TextField()
    nota_recuperacion = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True)
    finalizado_por_admin = models.BooleanField(default=False, help_text="Marcar si la nota ya fue actualizada por el administrador.")
    class Meta:
        unique_together = ('estudiante', 'asignacion', 'periodo_recuperado', 'colegio')
        verbose_name = "Plan de Mejoramiento"; verbose_name_plural = "Planes de Mejoramiento"

class Asistencia(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="asistencias", null=True)
    ESTADO_CHOICES = [('P', 'Presente'), ('A', 'Ausente'), ('T', 'Tarde')]
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE)
    asignacion = models.ForeignKey(AsignacionDocente, on_delete=models.CASCADE)
    fecha = models.DateField(default=datetime.date.today)
    estado = models.CharField(max_length=1, choices=ESTADO_CHOICES, default='P')
    justificada = models.BooleanField(default=False)
    # La excusa aprobada que justificó esta falla: mientras exista, el docente no la cambia.
    excusa = models.ForeignKey('notas.Excusa', on_delete=models.SET_NULL, null=True, blank=True, related_name='asistencias')
    class Meta:
        unique_together = ('estudiante', 'asignacion', 'fecha', 'colegio')
        verbose_name = "Registro de Asistencia"; verbose_name_plural = "Registros de Asistencia"; ordering = ['-fecha', 'estudiante__user__last_name']

class InasistenciasManualesPeriodo(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="inasistencias_manuales", null=True)
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE)
    asignacion = models.ForeignKey(AsignacionDocente, on_delete=models.CASCADE)
    periodo = models.ForeignKey(PeriodoAcademico, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=0)
    class Meta:
        unique_together = ('estudiante', 'asignacion', 'periodo', 'colegio')
        verbose_name = "Inasistencia Manual por Periodo"; verbose_name_plural = "Inasistencias Manuales por Periodo"

class ConfiguracionSistema(models.Model):
    colegio = models.OneToOneField(Colegio, on_delete=models.CASCADE, related_name="configuracion", null=True)
    max_areas_reprobadas = models.PositiveSmallIntegerField(default=2, verbose_name="Máximo de áreas reprobadas para ser promovido")
    # Opcional: quien pierde áreas (sin pasar del máximo) solo se promueve si su promedio general llega a esta nota.
    promedio_minimo_promocion = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        verbose_name="Promedio general mínimo cuando pierde áreas")
    
    def __str__(self):
        if self.colegio:
            return f"Configuración de Promoción para {self.colegio.nombre}"
        return "Configuración de Promoción (sin colegio)"
    class Meta:
        verbose_name = "Configuración del Sistema"; verbose_name_plural = "Configuraciones del Sistema"

class NotaComision(models.Model):
    """La nota del año que pone la comisión de evaluación y promoción en una asignatura.

    No borra la definitiva original: el boletín final muestra las dos («2,8 (3,0 Comisión)»).
    """
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="notas_comision")
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE, related_name="notas_comision")
    materia = models.ForeignKey('Materia', on_delete=models.CASCADE)
    ano_lectivo = models.PositiveIntegerField()
    valor_nota = models.DecimalField(max_digits=5, decimal_places=2)
    acta = models.CharField(max_length=120, blank=True, default='', help_text="Acta de la comisión (número o fecha)")
    registrado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    registrado = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('colegio', 'estudiante', 'materia', 'ano_lectivo')
        verbose_name = "Nota de comisión"; verbose_name_plural = "Notas de comisión"

    def __str__(self):
        return f"{self.estudiante} · {self.materia} · {self.ano_lectivo}: {self.valor_nota}"


class PermisoComision(models.Model):
    """El docente pide permiso para ajustar, en la pantalla de la comisión, la nota de su asignatura a un estudiante.

    El administrador lo aprueba o lo rechaza (y puede quitarlo después). Aprobado, el docente entra a la pantalla de
    la comisión solo para esa asignatura de ese estudiante; el administrador sigue pudiendo cambiar todo.
    """
    ESTADOS = [('PENDIENTE', 'Pendiente'), ('APROBADO', 'Aprobado'), ('RECHAZADO', 'Rechazado'),
               ('REVOCADO', 'Quitado')]
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="permisos_comision")
    estudiante = models.ForeignKey(Estudiante, on_delete=models.CASCADE, related_name="permisos_comision")
    materia = models.ForeignKey('Materia', on_delete=models.CASCADE)
    ano_lectivo = models.PositiveIntegerField()
    docente = models.ForeignKey(Docente, on_delete=models.CASCADE, related_name="permisos_comision")
    motivo = models.CharField(max_length=300, blank=True, default='')
    estado = models.CharField(max_length=10, choices=ESTADOS, default='PENDIENTE')
    respuesta = models.CharField(max_length=300, blank=True, default='')
    revisado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    revisado_en = models.DateTimeField(null=True, blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creado']
        verbose_name = "Permiso para ajustar notas (comisión)"
        verbose_name_plural = "Permisos para ajustar notas (comisión)"

    def __str__(self):
        return f"{self.docente} · {self.estudiante} · {self.materia} · {self.get_estado_display()}"


class PublicacionBoletin(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="publicaciones_boletines", null=True)
    periodo = models.OneToOneField(PeriodoAcademico, on_delete=models.CASCADE, verbose_name="Periodo Publicado")
    publicado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name="Publicado por")
    fecha_publicacion = models.DateTimeField(auto_now_add=True)
    esta_visible = models.BooleanField(default=False, verbose_name="¿Visible para Estudiantes?")
    def __str__(self): return f"Publicación del {self.periodo} - Visible: {self.esta_visible}"
    class Meta:
        verbose_name = "Publicación de Boletín de Periodo"; verbose_name_plural = "Publicaciones de Boletines de Periodo"; ordering = ['-periodo__ano_lectivo', '-periodo__orden']

class PublicacionBoletinFinal(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="publicaciones_finales", null=True)
    ano_lectivo = models.PositiveIntegerField(unique=True, verbose_name="Año Lectivo Publicado")
    publicado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name="Publicado por")
    fecha_publicacion = models.DateTimeField(auto_now_add=True)
    esta_visible = models.BooleanField(default=False, verbose_name="¿Visible para Estudiantes?")
    def __str__(self): return f"Publicación del Boletín Final {self.ano_lectivo} - Visible: {self.esta_visible}"
    class Meta:
        verbose_name = "Publicación de Boletín Final"; verbose_name_plural = "Publicaciones de Boletines Finales"; ordering = ['-ano_lectivo']

class ConfiguracionCalificaciones(models.Model):
    colegio = models.OneToOneField(Colegio, on_delete=models.CASCADE, related_name="configuracion_calificaciones", null=True)
    docente_puede_modificar = models.BooleanField(default=False, verbose_name="Permitir que los docentes modifiquen los porcentajes de calificación")
    docente_puede_usar_nodos = models.BooleanField(
        default=False, verbose_name="Permitir que los docentes partan los componentes en nodos",
        help_text="Cada docente parte un componente en nodos con su porcentaje (p. ej. Académico 70 % = Tareas 40 % + Evaluaciones 30 %).")
    # Cómo se ve la planilla (en pantalla y en el PDF): lo decide el colegio o cada docente.
    ESTILOS_PLANILLA = [('docente', 'Cada docente escoge'),
                        ('junto', 'Todos: el promedio de cada componente junto a sus notas'),
                        ('final', 'Todos: los promedios de los componentes al final')]
    estilo_planilla = models.CharField(max_length=7, choices=ESTILOS_PLANILLA, default='docente',
                                       verbose_name="Estilo de la planilla de notas")

    # --- Ponderación de periodos ---
    ponderar_periodos = models.BooleanField(
        default=False,
        verbose_name="Cada periodo vale un porcentaje distinto",
        help_text="Si se deja apagado, todos los periodos pesan igual, como hasta ahora."
    )
    exigir_periodos_completos = models.BooleanField(
        default=False,
        verbose_name="No calcular la definitiva si falta algún periodo",
        help_text="En vez de promediar lo que haya, avisa cuáles periodos faltan. "
                  "Se activa solo cuando se ponderan los periodos."
    )

    # --- Nombres de las tres columnas del boletín ---
    etiqueta_ser = models.CharField(max_length=30, default="SER", verbose_name="Nombre de la columna 1")
    etiqueta_saber = models.CharField(max_length=30, default="SABER", verbose_name="Nombre de la columna 2")
    etiqueta_hacer = models.CharField(max_length=30, default="HACER", verbose_name="Nombre de la columna 3")
    # Para las columnas angostas del boletín (vacío = el nombre completo).
    abreviatura_ser = models.CharField(max_length=10, blank=True, default='', verbose_name="Abreviatura de la columna 1")
    abreviatura_saber = models.CharField(max_length=10, blank=True, default='', verbose_name="Abreviatura de la columna 2")
    abreviatura_hacer = models.CharField(max_length=10, blank=True, default='', verbose_name="Abreviatura de la columna 3")

    # --- Planilla de notas ---
    notas_por_componente = models.PositiveSmallIntegerField(
        default=5, validators=[MinValueValidator(1), MaxValueValidator(15)],
        verbose_name="Notas por componente cuando el docente no elige",
        help_text="Cuántas columnas trae cada componente (SER, SABER, HACER) en la planilla "
                  "en línea y en el Excel, si el docente no configuró las suyas."
    )

    # --- Presentación ---
    colapsar_area_unica = models.BooleanField(
        default=True,
        verbose_name="Unir área y asignatura cuando el área tiene una sola",
        help_text="Evita que la sábana y el boletín repitan la misma nota en dos filas."
    )

    # --- Estudiantes de inclusión ---
    PUESTO_INCLUSION = [
        ('GENERAL', 'Compiten por el puesto con todo el curso'),
        ('APARTE', 'Tienen su propio puesto, entre los estudiantes de inclusión del curso'),
        ('SIN', 'No se les asigna puesto'),
    ]
    inclusion_en_promedio_curso = models.BooleanField(
        default=True,
        verbose_name="Los estudiantes de inclusión cuentan en el promedio del curso",
        help_text="Si se apaga, el promedio del curso, el ranking de cursos y las estadísticas generales se "
                  "calculan sin ellos. Sus notas y su boletín no cambian."
    )
    inclusion_puesto = models.CharField(
        max_length=10, choices=PUESTO_INCLUSION, default='GENERAL',
        verbose_name="Puesto de los estudiantes de inclusión",
        help_text="En el boletín, el boletín final y la sábana."
    )

    @property
    def pide_todos_los_periodos(self):
        """La ponderación obliga a tener todos los periodos para que el cálculo tenga sentido."""
        return self.exigir_periodos_completos or self.ponderar_periodos

    
    def __str__(self):
        if self.colegio:
            return f"Configuración de Calificaciones para {self.colegio.nombre}"
        return "Configuración de Calificaciones (sin colegio asignado)"
    class Meta:
        verbose_name = "Configuración de Permisos de Calificación"; verbose_name_plural = "Configuración de Permisos de Calificación"

class PlanNotas(models.Model):
    """Las columnas de notas que un docente decidió para un componente.

    Una fila por asignación, periodo y componente: «SABER de Matemáticas 601
    en el primer periodo tiene Taller 1, Quiz y Evaluación». Lo usan la
    planilla en línea y el Excel, así las dos muestran las mismas columnas con
    los mismos nombres. Las notas siguen guardándose en NotaDetallada; su
    descripción es la que las amarra a su columna.
    """
    COMPONENTES = CHOICES_COMPONENTE

    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="planes_notas", null=True)
    asignacion = models.ForeignKey('AsignacionDocente', on_delete=models.CASCADE, related_name='planes_notas')
    periodo = models.ForeignKey('PeriodoAcademico', on_delete=models.CASCADE, related_name='planes_notas')
    componente = models.CharField(max_length=6, choices=COMPONENTES)
    columnas = models.JSONField(default=list, blank=True,
                                help_text="Nombres de las notas, en orden: [\"Taller 1\", \"Quiz\"…]")
    # Si el componente tiene nodos: el nodo de cada columna, en el mismo orden («Tareas», «Tareas», «Evaluaciones»).
    nodos = models.JSONField(default=list, blank=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('asignacion', 'periodo', 'componente')
        verbose_name = "Plan de notas"; verbose_name_plural = "Planes de notas"

    def __str__(self):
        return f"{self.asignacion} · {self.periodo} · {self.componente}: {len(self.columnas or [])} nota(s)"


class PonderacionAreaMateria(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="ponderaciones", null=True)
    area = models.ForeignKey('AreaConocimiento', on_delete=models.CASCADE)
    materia = models.ForeignKey('Materia', on_delete=models.CASCADE)
    peso_porcentual = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))], verbose_name="Peso Porcentual (%)")
    class Meta:
        unique_together = ('area', 'materia', 'colegio')
        verbose_name = "Ponderación de Materia en Área"; verbose_name_plural = "Ponderaciones de Materias en Áreas"
    def __str__(self): return f"{self.materia.nombre} en {self.area.nombre} ({self.peso_porcentual}%)"


class PonderacionGrado(models.Model):
    """El peso de una materia en su área para UN grado, cuando no es el general.

    Ej.: Ciencias Naturales en 6.° es Biología 60 %, Química 20 %, Física 20 %, y
    en 10.° Biología 20 %, Química 40 %, Física 40 %. Un grado sin filas aquí usa
    los porcentajes generales (PonderacionAreaMateria). Ver notas/pesos_area.py.
    """
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name='ponderaciones_grado')
    area = models.ForeignKey('AreaConocimiento', on_delete=models.CASCADE)
    materia = models.ForeignKey('Materia', on_delete=models.CASCADE)
    grado = models.SmallIntegerField()
    peso_porcentual = models.DecimalField(max_digits=5, decimal_places=2,
                                          validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))])

    class Meta:
        unique_together = ('colegio', 'area', 'materia', 'grado')
        verbose_name = 'Ponderación por grado'
        verbose_name_plural = 'Ponderaciones por grado'

    def __str__(self):
        return f'{self.materia.nombre} en {self.area.nombre}, grado {self.grado} ({self.peso_porcentual}%)'

class EscalaValoracion(models.Model):
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name="escala_valoracion")
    nombre_desempeno = models.CharField(max_length=50, verbose_name="Nombre del Desempeño (e.g., Bajo, Superior)")
    valor_minimo = models.DecimalField(max_digits=4, decimal_places=1, verbose_name="Valor Mínimo")
    valor_maximo = models.DecimalField(max_digits=4, decimal_places=1, verbose_name="Valor Máximo")
    mensaje_boletin = models.TextField(blank=True, help_text="Mensaje opcional para mostrar en el boletín para este rango de notas.")

    def __str__(self):
        return f"{self.nombre_desempeno} ({self.valor_minimo} - {self.valor_maximo}) para {self.colegio.nombre}"

    def clean(self):
        if self.valor_minimo >= self.valor_maximo:
            raise ValidationError("El valor mínimo debe ser menor que el valor máximo.")
        
        superposiciones = EscalaValoracion.objects.filter(
            colegio=self.colegio,
            valor_maximo__gte=self.valor_minimo,
            valor_minimo__lte=self.valor_maximo
        ).exclude(pk=self.pk)
        
        if superposiciones.exists():
            raise ValidationError(f"El rango de notas se superpone con otra escala ya definida: '{superposiciones.first()}'.")

    def save(self, *args, **kwargs):
        self.nombre_desempeno = self.nombre_desempeno.upper()
        super().save(*args, **kwargs)

    class Meta:
        unique_together = ('colegio', 'nombre_desempeno')
        ordering = ['valor_minimo']
        verbose_name = "Escala de Valoración"
        verbose_name_plural = "Escalas de Valoración"


class EscalaEspecial(models.Model):
    """Una escala distinta a la del colegio para algunas materias, y si se quiere solo en algunos grados.

    Ej.: en Inglés el BAJO va hasta 3.4, y en Matemáticas de 10.° y 11.° otra escala.
    Las materias que no estén en ninguna escala especial usan la del colegio
    (EscalaValoracion). Ver notas/escalas.py.
    """
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name='escalas_especiales')
    nombre = models.CharField(max_length=80, verbose_name='Nombre de la escala',
                              help_text='Ej.: «Escala de Inglés» o «Media técnica».')
    materias = models.ManyToManyField('Materia', related_name='escalas_especiales', blank=True,
                                      verbose_name='Materias que la usan')
    # Lista de grados (números, como Curso.grado). Vacía = todos los grados.
    grados = models.JSONField(default=list, blank=True, verbose_name='Grados (vacío = todos)')

    class Meta:
        ordering = ['nombre']
        verbose_name = 'Escala especial'
        verbose_name_plural = 'Escalas especiales'

    def __str__(self):
        return f'{self.nombre} ({self.colegio.nombre})'


class NivelEscalaEspecial(models.Model):
    """Un desempeño de una escala especial: mismos campos que EscalaValoracion."""
    escala = models.ForeignKey(EscalaEspecial, on_delete=models.CASCADE, related_name='niveles')
    nombre_desempeno = models.CharField(max_length=50, verbose_name='Desempeño')
    valor_minimo = models.DecimalField(max_digits=4, decimal_places=1, verbose_name='Valor mínimo')
    valor_maximo = models.DecimalField(max_digits=4, decimal_places=1, verbose_name='Valor máximo')
    mensaje_boletin = models.TextField(blank=True)

    class Meta:
        ordering = ['valor_minimo']
        unique_together = ('escala', 'nombre_desempeno')
        verbose_name = 'Nivel de escala especial'
        verbose_name_plural = 'Niveles de escala especial'

    def save(self, *args, **kwargs):
        self.nombre_desempeno = (self.nombre_desempeno or '').strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.nombre_desempeno} ({self.valor_minimo} - {self.valor_maximo})'


class ComponenteEvaluacion(models.Model):
    """Un componente de evaluación del colegio: «Saber», «Cognitivo», «Nota»…

    El colegio decide cuántos tiene (de 1 en adelante), cómo se llaman, su
    abreviatura para el boletín y en qué orden salen. El código no cambia
    nunca: es con lo que se guardan las notas (Calificacion.tipo_nota).
    """
    colegio = models.ForeignKey(Colegio, on_delete=models.CASCADE, related_name='componentes_evaluacion')
    codigo = models.CharField(max_length=6, choices=CHOICES_COMPONENTE)
    nombre = models.CharField(max_length=30)
    abreviatura = models.CharField(max_length=10, blank=True, default='')
    orden = models.PositiveSmallIntegerField(default=1)

    class Meta:
        unique_together = ('colegio', 'codigo')
        ordering = ['orden', 'id']
        verbose_name = 'Componente de evaluación'
        verbose_name_plural = 'Componentes de evaluación'

    def __str__(self):
        return f'{self.nombre} ({self.codigo})'

    @property
    def encabezado(self):
        return (self.abreviatura or self.nombre).upper()
