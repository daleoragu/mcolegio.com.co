from django.conf import settings
from django.db import models

# Rutas de estudio y sus componentes. Para agregar otra ruta (por ejemplo, otra área o rector),
# basta con sumarla aquí y cargar sus preguntas en el banco.
RUTAS = {
    'matematicas': {'nombre': 'Docente de matemáticas', 'icono': 'fa-square-root-variable',
                    'componentes': ['basicas', 'lectura', 'pedagogica', 'disciplinar']},
    'coordinador': {'nombre': 'Directivo docente: coordinador', 'icono': 'fa-user-tie',
                    'componentes': ['basicas', 'lectura', 'gestion', 'convivencia']},
}
COMPONENTES = {
    'basicas': 'Competencias básicas: razonamiento cuantitativo',
    'lectura': 'Competencias básicas: lectura crítica',
    'pedagogica': 'Competencias pedagógicas',
    'disciplinar': 'Saberes de matemáticas',
    'gestion': 'Gestión escolar',
    'convivencia': 'Convivencia escolar',
}


class Pregunta(models.Model):
    """Una pregunta de práctica de selección múltiple con única respuesta."""
    clave = models.CharField(max_length=20, unique=True, null=True, blank=True,
                             help_text='Solo para las preguntas que trae la plataforma.')
    rutas = models.CharField(max_length=200, help_text='Rutas separadas por espacio, p. ej. «matematicas coordinador».')
    componente = models.CharField(max_length=30, choices=list(COMPONENTES.items()))
    tema = models.CharField(max_length=80, blank=True)
    contexto = models.TextField(blank=True, help_text='Texto o situación común (opcional).')
    enunciado = models.TextField()
    opcion_a = models.TextField()
    opcion_b = models.TextField()
    opcion_c = models.TextField()
    opcion_d = models.TextField()
    correcta = models.CharField(max_length=1, choices=[(x, x) for x in 'ABCD'])
    explicacion = models.TextField(blank=True)
    dificultad = models.PositiveSmallIntegerField(default=2, choices=[(1, 'Fácil'), (2, 'Media'), (3, 'Difícil')])
    activa = models.BooleanField(default=True)
    creada = models.DateTimeField(auto_now_add=True)
    actualizada = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['componente', 'tema', 'id']

    def __str__(self):
        return self.enunciado[:80]

    def lista_rutas(self):
        return [r for r in self.rutas.split() if r in RUTAS]

    def como_dict(self):
        return {'id': self.id, 'c': self.componente, 't': self.tema, 'x': self.contexto, 'e': self.enunciado,
                'o': [self.opcion_a, self.opcion_b, self.opcion_c, self.opcion_d], 'k': 'ABCD'.index(self.correcta),
                'ex': self.explicacion, 'd': self.dificultad}


class ProgresoConcurso(models.Model):
    """Lo que cada docente lleva: cómo le va en cada pregunta (repaso espaciado) y sus simulacros."""
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='progreso_concurso')
    datos = models.JSONField(default=dict, blank=True)
    actualizado = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Concurso de {self.usuario}'


# --- Guías de estudio y documentos --------------------------------------------------------------------------------
SECCIONES_GUIA = {'general': 'Cómo es el concurso', **COMPONENTES}

CATEGORIAS_DOC = {
    'convocatoria': 'Acuerdo de convocatoria y sus anexos',
    'guia': 'Guías de orientación de las pruebas',
    'ejes': 'Ejes temáticos y contenidos',
    'normativa': 'Normas que conviene conocer',
    'resultados': 'Resultados, reclamaciones y listas',
    'otro': 'Otros documentos',
}
EXT_DOC = ('.pdf', '.docx', '.xlsx', '.pptx')
MAX_DOC = 20 * 1024 * 1024


def _privado():
    from aula.almacen import privado
    return privado()


def _ruta_doc(instancia, nombre):
    from aula.almacen import _ruta
    return _ruta('concurso/documentos', nombre)


class Guia(models.Model):
    """Una explicación de estudio: qué es el tema, lo que se suele preguntar, un ejemplo resuelto y errores comunes."""
    clave = models.CharField(max_length=20, unique=True, null=True, blank=True,
                             help_text='Solo para las guías que trae la plataforma.')
    rutas = models.CharField(max_length=200, blank=True, help_text='Vacío = todas las rutas.')
    seccion = models.CharField(max_length=30, choices=list(SECCIONES_GUIA.items()))
    tema = models.CharField(max_length=80, blank=True, help_text='Igual al tema de las preguntas, para enlazarlas.')
    titulo = models.CharField(max_length=160)
    resumen = models.CharField(max_length=300, blank=True)
    contenido = models.TextField(help_text='Texto con ## títulos, - listas y **negrita**.')
    orden = models.PositiveSmallIntegerField(default=50)
    activa = models.BooleanField(default=True)
    actualizada = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['seccion', 'orden', 'titulo']

    def __str__(self):
        return self.titulo

    def lista_rutas(self):
        return [r for r in self.rutas.split() if r in RUTAS] or list(RUTAS)


class Documento(models.Model):
    """Un documento de la convocatoria (o una norma) con la explicación en palabras sencillas."""
    clave = models.CharField(max_length=20, unique=True, null=True, blank=True,
                             help_text='Solo para los documentos que trae la plataforma.')
    titulo = models.CharField(max_length=200)
    categoria = models.CharField(max_length=20, choices=list(CATEGORIAS_DOC.items()), default='convocatoria')
    rutas = models.CharField(max_length=200, blank=True, help_text='Vacío = todas las rutas.')
    explicacion = models.TextField(blank=True, help_text='Qué es, para qué sirve y qué mirar. Admite ## títulos, - listas y **negrita**.')
    enlace = models.URLField(blank=True, help_text='Enlace a la fuente oficial.')
    archivo = models.FileField(upload_to=_ruta_doc, storage=_privado, blank=True)
    nombre_archivo = models.CharField(max_length=200, blank=True)
    fecha = models.DateField(null=True, blank=True, help_text='Fecha del documento (opcional).')
    orden = models.PositiveSmallIntegerField(default=50)
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['categoria', 'orden', '-fecha', 'titulo']

    def __str__(self):
        return self.titulo

    def lista_rutas(self):
        return [r for r in self.rutas.split() if r in RUTAS] or list(RUTAS)
