from django.conf import settings
from django.db import models

# Rutas de estudio y sus componentes. Para agregar otra ruta (por ejemplo, otra área o rector),
# basta con sumarla aquí y cargar sus preguntas en el banco.
# --- Capacitaciones del concurso docente -------------------------------------------------------------------------
# Cada ruta es una capacitación con sus unidades (los componentes de la prueba escrita). Las unidades comunes
# (razonamiento cuantitativo, lectura crítica, pedagogía, normas y juicio situacional) son las mismas para todos los
# docentes de aula: las áreas nuevas usan el material de «base» y solo su unidad propia («propias») queda por llenar.
_COMUNES_AULA = ['basicas', 'lectura', 'pedagogica']
_CIERRE_AULA = ['normativa', 'situacional']
_NOTA_PEDAGOGIA = ('Por ahora muchos ejemplos de esta unidad son de clases de matemáticas: lo que se evalúa (planear, '
                   'evaluar, incluir, usar los resultados) es igual en todas las áreas.')


def _aula(nombre, corto, icono, comp, claves='', personaje=''):
    return {'nombre': nombre, 'corto': corto, 'icono': icono, 'componentes': _COMUNES_AULA + [comp] + _CIERRE_AULA,
            'base': 'matematicas', 'propias': [comp], 'claves': claves, 'personaje': personaje,
            'notas': {'pedagogica': _NOTA_PEDAGOGIA}}


RUTAS = {
    'matematicas': {'nombre': 'Docente de matemáticas', 'corto': 'Matemáticas', 'icono': 'fa-square-root-variable',
                    'componentes': ['basicas', 'lectura', 'pedagogica', 'disciplinar', 'normativa', 'situacional'],
                    'claves': 'aritmetica algebra geometria estadistica', 'personaje': 'docente-matematicas'},
    'coordinador': {'nombre': 'Directivo docente: coordinador', 'corto': 'Coordinador', 'icono': 'fa-user-tie',
                    'componentes': ['basicas', 'lectura', 'gestion', 'convivencia', 'normativa', 'situacional'],
                    'claves': 'coordinadora coordinacion directivo', 'personaje': 'coordinadora'},
    'rector': {'nombre': 'Directivo docente: rector', 'corto': 'Rector', 'icono': 'fa-school',
               'componentes': ['basicas', 'lectura', 'gestion', 'convivencia', 'normativa', 'situacional'],
               'claves': 'rectora rectoria directivo', 'personaje': 'rector'},
    'rural': {'nombre': 'Directivo docente: director rural', 'corto': 'Director rural', 'icono': 'fa-mountain-sun',
              'componentes': ['basicas', 'lectura', 'gestion', 'convivencia', 'normativa', 'situacional'],
              'base': 'rector', 'claves': 'directora rural campo sede directivo', 'personaje': 'docente-rural'},
    'orientador': {'nombre': 'Docente orientador', 'corto': 'Docente orientador', 'icono': 'fa-hands-holding-child',
                   'componentes': ['basicas', 'lectura', 'orientacion', 'convivencia', 'normativa', 'situacional'],
                   'base': 'matematicas', 'propias': ['orientacion'], 'comparte': {'convivencia': 'coordinador'},
                   'claves': 'orientadora orientacion escolar psicologia psicoorientador trabajo social',
                   'personaje': 'orientadora'},
    'preescolar': _aula('Docente de preescolar', 'Preescolar', 'fa-shapes', 'disc_preescolar',
                        'transicion jardin educacion inicial infancia'),
    'primaria': _aula('Docente de básica primaria', 'Básica primaria', 'fa-pencil', 'disc_primaria',
                      'primaria basica primero quinto'),
    'lenguaje': _aula('Docente de lengua castellana', 'Lengua castellana', 'fa-book', 'disc_lenguaje',
                      'espanol castellano humanidades lectura escritura literatura'),
    'ingles': _aula('Docente de inglés', 'Inglés', 'fa-language', 'disc_ingles',
                    'ingles idioma extranjero bilinguismo english humanidades'),
    'naturales': _aula('Docente de ciencias naturales', 'Ciencias naturales', 'fa-leaf', 'disc_naturales',
                       'biologia ciencias naturales educacion ambiental'),
    'fisica': _aula('Docente de física', 'Física', 'fa-atom', 'disc_fisica', 'fisica ciencias naturales'),
    'quimica': _aula('Docente de química', 'Química', 'fa-flask', 'disc_quimica', 'quimica ciencias naturales'),
    'sociales': _aula('Docente de ciencias sociales', 'Ciencias sociales', 'fa-earth-americas', 'disc_sociales',
                      'historia geografia constitucion democracia'),
    'filosofia': _aula('Docente de filosofía', 'Filosofía', 'fa-scroll', 'disc_filosofia', 'filosofia media'),
    'economia': _aula('Docente de ciencias económicas y políticas', 'Ciencias económicas y políticas', 'fa-chart-line',
                      'disc_economia', 'economia politica media'),
    'deporte': _aula('Docente de educación física', 'Educación física', 'fa-person-running', 'disc_deporte',
                     'educacion fisica recreacion deportes deporte'),
    'artistica': _aula('Docente de educación artística', 'Educación artística', 'fa-palette', 'disc_artistica',
                       'artes musica danza teatro artes plasticas cultura'),
    'tecnologia': _aula('Docente de tecnología e informática', 'Tecnología e informática', 'fa-laptop-code',
                        'disc_tecnologia', 'tecnologia informatica sistemas computacion'),
    'etica': _aula('Docente de ética y valores', 'Ética y valores', 'fa-hand-holding-heart', 'disc_etica',
                   'etica valores humanos'),
    'religion': _aula('Docente de educación religiosa', 'Educación religiosa', 'fa-dove', 'disc_religion',
                      'religion educacion religiosa'),
}
# Dibujo de cada capacitación (salon_digital/static/salon_digital/iconos/<clave>.webp).
for _r, _d in {
        'matematicas': 'mat-compas', 'coordinador': 'cap-coordinador', 'rector': 'cap-rector', 'rural': 'cap-rural',
        'orientador': 'cap-orientador', 'preescolar': 'cap-preescolar', 'primaria': 'esc-mochila', 'lenguaje': 'cap-lenguaje',
        'ingles': 'ing-dialogo', 'naturales': 'cie-hoja', 'fisica': 'cie-atomo', 'quimica': 'cie-matraz',
        'sociales': 'soc-globo', 'filosofia': 'fil-pensador', 'economia': 'con-monedas', 'deporte': 'dep-balon',
        'artistica': 'art-paleta', 'tecnologia': 'tec-robot', 'etica': 'eti-espejo', 'religion': 'con-paloma'}.items():
    RUTAS[_r]['dibujo'] = _d
RUTA_INICIAL = 'matematicas'


def fuentes(ruta, comp=None):
    """Rutas cuyo material (preguntas, guías, documentos) sirve también para esta ruta en este componente: la suya
    y, si comparte, la de base (salvo en sus unidades propias). Sin componente: lo general (p. ej. documentos)."""
    r = RUTAS[ruta]
    salida = [ruta]
    otra = r.get('comparte', {}).get(comp) or (r.get('base') if comp not in r.get('propias', []) else None)
    if otra:
        salida.append(otra)
    return salida


# Catálogo, como en Khan Academy: grupos (el cargo al que se presenta) -> cursos -> módulos (cada uno una ruta).
# «Cursos del colegio» queda listo para ir agregando grados y áreas.
CATALOGO = [
    {'id': 'aula', 'nombre': 'Docente de aula', 'icono': 'fa-chalkboard-user', 'dibujo': 'cap-docente-aula',
     'descripcion': 'El grupo con más vacantes de la convocatoria. Por lo general no pide experiencia previa: '
                    'revise el perfil de su área.',
     'paso': 'Escoja su nivel o su área', 'cursos': [
         {'id': 'niveles', 'nombre': 'Preescolar y básica primaria', 'icono': 'fa-shapes', 'dibujo': 'cap-preescolar',
          'descripcion': 'Docentes de un grado, con todas sus áreas', 'modulos': ['preescolar', 'primaria']},
         {'id': 'areas', 'nombre': 'Secundaria y media, por área', 'icono': 'fa-book-open', 'dibujo': 'len-libro',
          'descripcion': 'Docentes de un área en los grados 6.° a 11.°',
          'modulos': ['matematicas', 'lenguaje', 'ingles', 'naturales', 'fisica', 'quimica', 'sociales', 'filosofia',
                      'economia', 'deporte', 'artistica', 'tecnologia', 'etica', 'religion']},
     ]},
    {'id': 'orientacion', 'nombre': 'Docente orientador', 'icono': 'fa-hands-holding-child', 'dibujo': 'cap-orientador',
     'descripcion': 'Acompañamiento y orientación escolar. Admite licenciaturas y otras profesiones afines, según el '
                    'manual de funciones vigente.',
     'paso': 'Entre a su capacitación', 'cursos': [
         {'id': 'orientador', 'nombre': 'Orientación escolar', 'icono': 'fa-hands-holding-child', 'dibujo': 'cap-orientador',
          'descripcion': 'Convivencia, acompañamiento a estudiantes y familias', 'modulos': ['orientador']},
     ]},
    {'id': 'directivos', 'nombre': 'Directivos docentes', 'icono': 'fa-user-tie', 'dibujo': 'cap-rector',
     'descripcion': 'Rector, coordinador y director rural: son los cargos que exigen experiencia previa en docencia, '
                    'dirección o gestión educativa.',
     'paso': 'Escoja su cargo', 'cursos': [
         {'id': 'directivos', 'nombre': 'Directivos docentes', 'icono': 'fa-user-tie', 'dibujo': 'cap-rector',
          'descripcion': 'Gestión escolar, convivencia y normas', 'modulos': ['rector', 'coordinador', 'rural']},
     ]},
    {'id': 'colegio', 'nombre': 'Cursos del colegio', 'icono': 'fa-school', 'dibujo': 'len-biblioteca', 'cursos': [],
     'descripcion': 'Cursos por grado y por área para estudiantes.',
     'pronto': 'Muy pronto: cursos por grado y por área (matemáticas, lenguaje, ciencias…).'},
]
# Para los selectores de las páginas de guías, documentos y normas: las capacitaciones agrupadas por cargo.
MENU_RUTAS = [{'nombre': g['nombre'], 'rutas': [{'id': m, 'nombre': RUTAS[m]['nombre']}
                                                for c in g['cursos'] for m in c['modulos']]}
              for g in CATALOGO if g['cursos']]

COMPONENTES = {
    'basicas': 'Competencias básicas: razonamiento cuantitativo',
    'lectura': 'Competencias básicas: lectura crítica',
    'pedagogica': 'Competencias pedagógicas',
    'disciplinar': 'Saberes de matemáticas',
    'gestion': 'Gestión escolar',
    'convivencia': 'Convivencia escolar',
    'normativa': 'Normatividad educativa',
    'situacional': 'Juicio situacional',
    'orientacion': 'Saberes de orientación escolar',
    'disc_preescolar': 'Saberes de educación preescolar',
    'disc_primaria': 'Saberes de básica primaria',
    'disc_lenguaje': 'Saberes de lengua castellana',
    'disc_ingles': 'Saberes de inglés',
    'disc_naturales': 'Saberes de ciencias naturales y educación ambiental',
    'disc_fisica': 'Saberes de física',
    'disc_quimica': 'Saberes de química',
    'disc_sociales': 'Saberes de ciencias sociales',
    'disc_filosofia': 'Saberes de filosofía',
    'disc_economia': 'Saberes de ciencias económicas y políticas',
    'disc_deporte': 'Saberes de educación física, recreación y deportes',
    'disc_artistica': 'Saberes de educación artística',
    'disc_tecnologia': 'Saberes de tecnología e informática',
    'disc_etica': 'Saberes de ética y valores humanos',
    'disc_religion': 'Saberes de educación religiosa',
}
# Dibujo de cada unidad; la unidad propia de un área usa el de su capacitación.
DIBUJOS_UNIDAD = {
    'general': 'cap-conozca', 'basicas': 'cap-razonamiento', 'lectura': 'cap-lectura', 'pedagogica': 'cap-pedagogica',
    'disciplinar': 'mat-compas', 'gestion': 'cap-gestion', 'convivencia': 'cap-convivencia', 'normativa': 'cap-normativa',
    'situacional': 'cap-situacional', 'orientacion': 'cap-orientador',
    **{c: RUTAS[c[5:]]['dibujo'] for c in COMPONENTES if c.startswith('disc_')},
}


DIFICULTADES = [(1, 'Fácil'), (2, 'Media'), (3, 'Difícil'), (4, 'Experto')]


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
    # Por qué cada opción es o no es la respuesta (lista de 4 textos, en el orden A-D; el de la correcta puede ir vacío
    # porque lo dice la explicación) y pistas para estudiar (una por línea), como en Khan Academy.
    por_que = models.JSONField(default=list, blank=True)
    pistas = models.TextField(blank=True, help_text='Una pista por línea (máximo 3). No deben revelar la respuesta.')
    # 4 = experto: las opciones se parecen mucho y cambia una palabra clave (un verbo, un plazo, un órgano).
    dificultad = models.PositiveSmallIntegerField(default=2, choices=DIFICULTADES)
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
                'ex': self.explicacion, 'd': self.dificultad, 'pq': self.lista_por_que(), 'pi': self.lista_pistas()}

    def lista_por_que(self):
        pq = self.por_que if isinstance(self.por_que, list) else []
        return [str(x or '') for x in pq[:4]] + [''] * (4 - len(pq[:4])) if any(pq) else []

    def lista_pistas(self):
        return [x.strip() for x in (self.pistas or '').splitlines() if x.strip()][:3]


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
    video = models.URLField(blank=True, help_text='Enlace de YouTube, de Google Drive (compartido con el enlace) o de un archivo .mp4.')
    video_preguntas = models.TextField(blank=True, help_text='Una por línea: 1:30 | pregunta | A | B | C | D | correcta | explicación')
    orden = models.PositiveSmallIntegerField(default=50)
    activa = models.BooleanField(default=True)
    actualizada = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['seccion', 'orden', 'titulo']

    def preguntas_video(self):
        """Las pausas del video: [{t: segundos, e, o: [A..D], k: índice correcto, ex}] ordenadas por tiempo."""
        salida = []
        for linea in (self.video_preguntas or '').splitlines():
            partes = [x.strip() for x in linea.split('|')]
            if len(partes) < 7:
                continue
            try:
                trozos = [int(x) for x in partes[0].split(':')]
            except ValueError:
                continue
            seg = 0
            for x in trozos:
                seg = seg * 60 + x
            k = partes[6].upper()[:1]
            if k not in 'ABCD' or not partes[1] or not all(partes[2:6]):
                continue
            salida.append({'t': seg, 'e': partes[1][:600], 'o': [x[:300] for x in partes[2:6]], 'k': 'ABCD'.index(k),
                           'ex': (partes[7] if len(partes) > 7 else '')[:800]})
        return sorted(salida, key=lambda x: x['t'])[:40]

    def video_youtube(self):
        import re
        m = re.search(r'(?:youtube\.com/(?:watch\?v=|embed/|shorts/)|youtu\.be/)([\w-]{11})', self.video or '')
        return m.group(1) if m else ''

    def video_drive(self):
        """Id de un archivo de Google Drive (compartido con «cualquier persona con el enlace»), o ''."""
        import re
        if 'drive.google.com' not in (self.video or ''):
            return ''
        m = re.search(r'/file/d/([\w-]{10,})|[?&]id=([\w-]{10,})', self.video)
        return (m.group(1) or m.group(2)) if m else ''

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


# ------------------------------------------------------------------------------------------------------------------------
# Mi camino al saber: preparación de los estudiantes, de 1.° a 11.°, en las áreas de las pruebas Saber del ICFES.
ETAPAS_CAMINO = {
    'e12': {'nombre': '1.° y 2.°', 'grados': [1, 2], 'meta': 'Bases para llegar listo a 3.°',
            'areas': ['lectura', 'matematicas']},
    'e3': {'nombre': '3.°', 'grados': [3], 'meta': 'Quiero Ser, Quiero Saber de 3.°',
           'areas': ['lectura', 'matematicas']},
    'e5': {'nombre': '4.° y 5.°', 'grados': [4, 5], 'meta': 'Quiero Ser, Quiero Saber de 5.°',
           'areas': ['lectura', 'matematicas', 'ciencias', 'ciudadanas']},
    'e7': {'nombre': '6.° y 7.°', 'grados': [6, 7], 'meta': 'Quiero Ser, Quiero Saber de 7.°',
           'areas': ['lectura', 'matematicas', 'ciencias', 'ciudadanas']},
    'e9': {'nombre': '8.° y 9.°', 'grados': [8, 9], 'meta': 'Quiero Ser, Quiero Saber de 9.°',
           'areas': ['lectura', 'matematicas', 'ciencias', 'ciudadanas']},
    'e11': {'nombre': '10.° y 11.°', 'grados': [10, 11], 'meta': 'Saber 11',
            'areas': ['lectura', 'matematicas', 'sociales', 'ciencias', 'ingles']},
}
AREAS_CAMINO = {
    'lectura': {'nombre': 'Lectura', 'icono': 'fa-book-open', 'color': '#2563eb',
              'dibujo': 'cap-lectura'},
    'matematicas': {'nombre': 'Matemáticas', 'icono': 'fa-square-root-variable', 'color': '#dc2626',
                  'dibujo': 'mat-compas'},
    'ciencias': {'nombre': 'Ciencias naturales', 'icono': 'fa-flask', 'color': '#16a34a',
               'dibujo': 'cie-microscopio'},
    'ciudadanas': {'nombre': 'Competencias ciudadanas', 'icono': 'fa-people-group', 'color': '#ea580c',
                 'dibujo': 'pru-ciudadanas'},
    'sociales': {'nombre': 'Sociales y ciudadanas', 'icono': 'fa-landmark', 'color': '#ea580c',
               'dibujo': 'pru-sociales'},
    'ingles': {'nombre': 'Inglés', 'icono': 'fa-language', 'color': '#7c3aed',
             'dibujo': 'ing-dialogo'},
}
# En Saber 11 el puntaje global (0 a 500) pondera con 3 las cuatro primeras pruebas y con 1 la de inglés.
PESOS_SABER11 = {'lectura': 3, 'matematicas': 3, 'sociales': 3, 'ciencias': 3, 'ingles': 1}


def etapa_de_grado(grado):
    for clave, e in ETAPAS_CAMINO.items():
        if grado in e['grados']:
            return clave
    return ''


ALCANCES_CAMINO = [('general', 'General'), ('nacional', 'Colombia'), ('region', 'Región'),
                   ('departamento', 'Departamento'), ('municipio', 'Municipio')]


class PreguntaCamino(models.Model):
    clave = models.CharField(max_length=20, unique=True)
    etapa = models.CharField(max_length=4, choices=[(k, v['nombre']) for k, v in ETAPAS_CAMINO.items()], db_index=True)
    area = models.CharField(max_length=12, choices=[(k, v['nombre']) for k, v in AREAS_CAMINO.items()])
    competencia = models.CharField(max_length=60, blank=True)
    contexto = models.TextField(blank=True)
    enunciado = models.TextField()
    opciones = models.JSONField(default=list)
    correcta = models.PositiveSmallIntegerField(default=0)
    explicacion = models.TextField(blank=True)
    activa = models.BooleanField(default=True)
    tema = models.CharField(max_length=80, blank=True)
    # De dónde es el contexto: general (sin lugar), nacional (Colombia, para todos), o de una región, un departamento o
    # un municipio (zona = 'caribe', 'atlantico' o 'atlantico:barranquilla').
    alcance = models.CharField(max_length=12, default='general', choices=ALCANCES_CAMINO)
    zona = models.CharField(max_length=80, blank=True, db_index=True)
    # Nombre base de la ilustración (sin extensión) en concurso/static/concurso/camino/img/; se muestra si existe.
    imagen = models.CharField(max_length=60, blank=True)
    imagen_alt = models.CharField(max_length=200, blank=True)
    # Gráfica o tabla de la situación, dibujada en el navegador: {'tipo': 'barras'|'linea'|'puntos'|'tabla', ...}.
    grafica = models.JSONField(default=dict, blank=True)
    # Pistas como en Khan Academy: textos o {'t': texto, 'graf': gráfica}. Si no hay, se arman con la estrategia de
    # la competencia y la explicación (la última pista muestra la respuesta).
    pistas = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ['etapa', 'area', 'clave']
        verbose_name = 'pregunta de Mi camino al saber'
        verbose_name_plural = 'preguntas de Mi camino al saber'

    def __str__(self):
        return self.clave


class IntentoCamino(models.Model):
    """Una práctica de un área o un simulacro completo de una etapa."""
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='intentos_camino',
                                null=True, blank=True)
    # Plan individual: el estudiante de un grupo de Mi Salón Virtual (entra con el código del grupo, sin usuario).
    integrante = models.ForeignKey('salon_digital.Integrante', on_delete=models.CASCADE, null=True, blank=True,
                                   related_name='intentos_camino')
    etapa = models.CharField(max_length=4)
    modo = models.CharField(max_length=10, choices=[('practica', 'Práctica'), ('simulacro', 'Simulacro'), ('armado', 'Simulacro armado')])
    area = models.CharField(max_length=12, blank=True)
    areas = models.JSONField(default=dict, blank=True)  # {area: [correctas, total]}
    puntaje = models.PositiveSmallIntegerField(default=0)  # 0 a 100
    puntaje_global = models.PositiveSmallIntegerField(null=True, blank=True)  # 0 a 500, solo simulacro Saber 11
    segundos = models.PositiveIntegerField(default=0)
    creado = models.DateTimeField(auto_now_add=True, db_index=True)
    detalle = models.JSONField(default=dict, blank=True)  # {id de la pregunta: 1 si acertó, 0 si no}
    respuestas = models.JSONField(default=dict, blank=True)  # {id de la pregunta: opción marcada (0, 1, 2…) o None}
    # Preguntas en las que pidió pista: como en Khan Academy, no suman al dominio aunque las acierte.
    con_pista = models.JSONField(default=list, blank=True)
    simulacro = models.ForeignKey('SimulacroCamino', on_delete=models.SET_NULL, null=True, blank=True, related_name='intentos')

    class Meta:
        ordering = ['-creado']

    def __str__(self):
        return f'{self.usuario} {self.etapa} {self.modo}'


class SimulacroCamino(models.Model):
    """Un simulacro que arma un docente con preguntas fijas y asigna a uno o varios cursos de su colegio."""
    colegio = models.ForeignKey('notas.Colegio', on_delete=models.CASCADE, null=True, blank=True, related_name='simulacros_camino')
    creador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='simulacros_camino')
    titulo = models.CharField(max_length=120)
    etapa = models.CharField(max_length=4)
    preguntas = models.JSONField(default=list)  # ids, en el orden en que salen
    minutos = models.PositiveSmallIntegerField(default=0)  # 0 = sin tiempo
    cursos = models.ManyToManyField('notas.Curso', blank=True, related_name='simulacros_camino')
    # Plan individual (Mi Salón Virtual): los grupos del docente, para imprimir el cuadernillo y las hojas.
    grupos = models.ManyToManyField('salon_digital.Grupo', blank=True, related_name='simulacros_camino')
    # El examen de PuntoExacto con su cuadernillo y sus hojas de respuesta, si el docente lo quiere aplicar en papel.
    examen_pe = models.ForeignKey('puntoexacto.Examen', on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creado']

    def __str__(self):
        return self.titulo


class ZonaCamino(models.Model):
    """La zona que escoge quien no tiene colegio (o no tiene el departamento en la ficha del colegio)."""
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='zona_camino')
    departamento = models.CharField(max_length=30, blank=True)
    municipio = models.CharField(max_length=80, blank=True)

    def __str__(self):
        return f'{self.usuario}: {self.departamento} {self.municipio}'
