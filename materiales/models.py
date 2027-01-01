"""Mis materiales: guías, talleres, evaluaciones y fichas que el docente arma por bloques.

El contenido del documento es un JSON (ver bloques.py). Las imágenes que el docente pega se
guardan en el Space privado, comprimidas, y cuentan en su nube.
"""
import os
import uuid

from django.contrib.auth.models import User
from django.db import models

from aula import almacen


def _ruta_imagen(instancia, nombre):
    ext = os.path.splitext(nombre or '')[1].lower()[:6] or '.jpg'
    return f'materiales/{instancia.propietario_id}/img/{uuid.uuid4().hex[:16]}{ext}'


def _ruta_logo(instancia, nombre):
    ext = os.path.splitext(nombre or '')[1].lower()[:6] or '.png'
    return f'materiales/{instancia.usuario_id}/logo/{uuid.uuid4().hex[:12]}{ext}'


class Documento(models.Model):
    TIPOS = [
        ('guia_momentos', 'Guía por momentos'),
        ('escuela_nueva', 'Guía Escuela Nueva'),
        ('institucional', 'Guía con el formato del colegio'),
        ('taller', 'Taller'),
        ('evaluacion', 'Evaluación'),
        ('ficha', 'Ficha de lectura'),
        ('cuadernillo', 'Cuadernillo tipo Saber'),
        ('ficha_pdf', 'Ficha sobre un PDF'),
        # Modelos pedagógicos
        ('abp', 'Proyecto (ABP)'),
        ('retos', 'Aprendizaje basado en retos'),
        ('caso', 'Estudio de caso'),
        ('invertida', 'Guía de aula invertida'),
        ('cooperativo', 'Aprendizaje cooperativo'),
        # Formatos (tablas que el colegio o el docente adapta a su forma y llena a mano o con IA)
        ('planeacion', 'Planeación de clase'),
        ('plan_aula', 'Plan de aula del periodo'),
        ('piar', 'PIAR · ajustes razonables'),
        ('dua', 'Matriz DUA'),
        ('libre', 'Documento en blanco'),
    ]
    propietario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='materiales')
    colegio = models.ForeignKey('notas.Colegio', on_delete=models.CASCADE, null=True, blank=True,
                                related_name='materiales')
    titulo = models.CharField(max_length=150)
    tipo = models.CharField(max_length=16, choices=TIPOS, default='libre')
    area = models.CharField(max_length=80, blank=True, verbose_name='Área',
                            help_text='Una de la lista fija (materiales/areas.py); lo que el docente escriba se clasifica solo.')
    asignatura = models.CharField(max_length=80, blank=True, help_text='Con el nombre que quiera el docente: Danzas, Química, Geometría…')
    grado = models.CharField(max_length=40, blank=True)
    periodo = models.CharField(max_length=40, blank=True)
    contenido = models.JSONField(default=dict, blank=True)
    # Plantilla del colegio: el rector o coordinador la marca y los docentes la usan como modelo.
    plantilla_colegio = models.BooleanField(default=False)
    # El examen de PuntoExacto que se creó con este cuadernillo (su clave sale de aquí).
    examen = models.ForeignKey('puntoexacto.Examen', on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='materiales')
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)
    # Trabajo colaborativo: sube en cada guardado; si dos docentes guardan sobre la misma versión, el segundo
    # recibe aviso en vez de borrar lo del primero.
    version = models.PositiveIntegerField(default=0)
    editado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='+')

    class Meta:
        ordering = ['-actualizado']

    def __str__(self):
        return self.titulo

    def save(self, *args, **kwargs):
        """El área siempre queda en la lista fija: «artistica» o «Danzas» pasan a Educación Artística y lo
        específico («Danzas») se conserva como asignatura."""
        from .areas import NOMBRES, clasificar
        if self.area and self.area not in NOMBRES:
            area, asignatura = clasificar(self.area)
            self.area = area
            if asignatura and not self.asignatura:
                self.asignatura = asignatura[:80]
        super().save(*args, **kwargs)

    def equipo_ids(self):
        """El dueño y los colaboradores que aceptaron (sus imágenes pueden ir en el documento)."""
        if self.pk is None:          # documento armado al vuelo (vista previa de la biblioteca): sin equipo
            return {self.propietario_id}
        return {self.propietario_id} | set(self.colaboradores.filter(estado='aceptada').values_list('usuario_id', flat=True))


class Colaborador(models.Model):
    """Un docente invitado a construir un material con su dueño. En el colegio: compañeros del mismo colegio.
    En el plan individual: sus colegas (Mis colegas)."""
    PERMISOS = [('editar', 'Puede editar'), ('ver', 'Solo puede ver')]
    ESTADOS = [('pendiente', 'Invitado'), ('aceptada', 'Aceptó')]
    documento = models.ForeignKey(Documento, on_delete=models.CASCADE, related_name='colaboradores')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='materiales_colaborando')
    permiso = models.CharField(max_length=6, choices=PERMISOS, default='editar')
    estado = models.CharField(max_length=10, choices=ESTADOS, default='pendiente')
    invitado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='+')
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['creado']
        constraints = [models.UniqueConstraint(fields=['documento', 'usuario'], name='materiales_un_colaborador')]


class Imagen(models.Model):
    propietario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='imagenes_materiales')
    archivo = models.FileField(upload_to=_ruta_imagen, storage=almacen.privado)
    ancho = models.PositiveIntegerField(default=0)
    alto = models.PositiveIntegerField(default=0)
    peso = models.PositiveIntegerField(default=0, help_text='Bytes, para la nube del docente.')
    grafica = models.JSONField(null=True, blank=True, help_text='Si la hizo el graficador: su descripción, para volver a editarla.')
    dibujo = models.JSONField(null=True, blank=True, help_text='Si se dibujó a mano alzada: los trazos (y la imagen de fondo), para volver a editarlo.')
    personaje = models.JSONField(null=True, blank=True,
                                 help_text='Si es «Mi personaje»: {look, escena} (cómo se ve, pose y globo), para volver a editarlo.')
    mapa = models.JSONField(null=True, blank=True,
                            help_text='Si es un mapa u organizador de Mappo: el mapa (ver mappo.py), para volver a editarlo.')
    recorte = models.JSONField(null=True, blank=True,
                               help_text='Si es un recorte: {origen: id de la imagen original, x, y, w, h (0..1), giro}, para volver a recortar.')
    creada = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Imagen {self.pk}'


class PreguntaBanco(models.Model):
    """Una pregunta guardada para volver a usarla. Si el docente la comparte, la ven los demás docentes
    de su colegio (la comunidad abierta llega después)."""
    propietario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='banco_preguntas')
    colegio = models.ForeignKey('notas.Colegio', on_delete=models.CASCADE, null=True, blank=True,
                                related_name='banco_preguntas')
    compartida = models.BooleanField(default=False)
    area = models.CharField(max_length=80, blank=True)
    grado = models.CharField(max_length=40, blank=True)
    tema = models.CharField(max_length=120, blank=True)
    modo = models.CharField(max_length=12, blank=True)
    bloque = models.JSONField(default=dict)
    texto = models.TextField(blank=True, help_text='Lo que se busca: enunciado, opciones y tema.')
    usos = models.PositiveIntegerField(default=0)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creada']

    def __str__(self):
        return self.texto[:60] or f'Pregunta {self.pk}'


class EncabezadoDocente(models.Model):
    """El encabezado y el pie de página del docente del plan individual (en el colegio se usa el del colegio).

    config = {
      'lineas': [{'texto', 'negrilla': bool, 'tam': 'grande'|'normal'|'pequena'}, …]  (las que quiera, hasta MAX_LINEAS)
      'alinear': 'centro'|'izquierda'|'derecha',
      'logo_pos': 'izquierda'|'derecha'|'arriba',  'logo2_pos': igual,
      'borde': bool (línea bajo el encabezado),
      'pie': {'lineas': [texto, …], 'alinear': …, 'numero': bool (Página X de Y)},
    }
    linea1–3 quedan de la versión anterior: si config no tiene líneas, se usan esas.
    """
    MAX_LINEAS = 8
    MAX_PIE = 4
    POSICIONES = [('izquierda', 'A la izquierda'), ('derecha', 'A la derecha'), ('arriba', 'Arriba, en el centro')]
    TAMANOS = {'grande': 13, 'normal': 10.5, 'pequena': 8.5}

    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='encabezado_materiales')
    logo = models.FileField(upload_to=_ruta_logo, storage=almacen.privado, blank=True)
    logo2 = models.FileField(upload_to=_ruta_logo, storage=almacen.privado, blank=True)
    linea1 = models.CharField(max_length=120, blank=True)
    linea2 = models.CharField(max_length=120, blank=True)
    linea3 = models.CharField(max_length=120, blank=True)
    config = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f'Encabezado de {self.usuario}'

    @property
    def filas(self):
        """[{'texto', 'negrilla', 'tam', 'pt'}] listas para pintar."""
        filas = (self.config or {}).get('lineas')
        if filas is None:
            filas = [{'texto': x, 'negrilla': i == 0, 'tam': 'grande' if i == 0 else 'normal'}
                     for i, x in enumerate((self.linea1, self.linea2, self.linea3)) if x]
        return [dict(f, pt=self.TAMANOS.get(f.get('tam'), 10.5)) for f in filas if (f.get('texto') or '').strip()]

    @property
    def lineas(self):
        return [f['texto'] for f in self.filas]

    def opcion(self, clave, defecto):
        return (self.config or {}).get(clave) or defecto

    @property
    def alinear(self):
        return self.opcion('alinear', 'centro')

    @property
    def alinear_css(self):
        return {'izquierda': 'left', 'derecha': 'right'}.get(self.alinear, 'center')

    @property
    def pie_css(self):
        return {'izquierda': 'left', 'derecha': 'right'}.get(self.pie['alinear'], 'center')

    @property
    def logo_pos(self):
        return self.opcion('logo_pos', 'izquierda')

    @property
    def logo2_pos(self):
        return self.opcion('logo2_pos', 'derecha')

    @property
    def borde(self):
        return (self.config or {}).get('borde', True)

    @property
    def pie(self):
        p = (self.config or {}).get('pie') or {}
        return {'lineas': [x for x in p.get('lineas', []) if x.strip()], 'alinear': p.get('alinear') or 'centro',
                'numero': p.get('numero', True)}

    @property
    def color(self):
        from .bloques import color_valido
        return color_valido((self.config or {}).get('color'))

    @property
    def por_area(self):
        return [x for x in (self.config or {}).get('por_area') or [] if x.get('area')]

    def color_para(self, area='', grado=''):
        """El color de un documento de esa área (o grado): la primera regla que coincida, o el color general."""
        from .bloques import color_valido, comparable
        texto = comparable(f'{area} {grado}')
        for x in self.por_area:
            clave = comparable(x['area'])
            if clave and (clave in texto or (comparable(area) and comparable(area) in clave)):
                return color_valido(x.get('color'))
        return self.color

    @property
    def tiene_algo(self):
        return bool(self.filas or self.logo or self.logo2)


# ---------------------------------------------------------------------------
# Créditos de IA y saldo prepago
# ---------------------------------------------------------------------------
class CuentaIA(models.Model):
    """Saldo en pesos y ajustes del docente para la IA y la nube. Los créditos se calculan de los movimientos."""
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cuenta_ia')
    saldo = models.PositiveIntegerField(default=0, help_text='Pesos. No vence.')
    # Plan individual «con IA» (200 créditos al mes + 8 diarios) activo hasta esta fecha.
    ia_hasta = models.DateField(null=True, blank=True)
    # Usar el saldo sin preguntar cada vez, hasta este tope de pesos al mes.
    saldo_sin_preguntar = models.BooleanField(default=False)
    tope_mes = models.PositiveIntegerField(default=3000)
    # Nube ampliada (GB) hasta esta fecha.
    nube_extra_gb = models.PositiveSmallIntegerField(default=0)
    nube_extra_hasta = models.DateField(null=True, blank=True)

    def __str__(self):
        return f'IA de {self.usuario}'


class MovimientoIA(models.Model):
    TIPOS = [('uso', 'Uso de la IA'), ('paquete', 'Paquete de créditos'), ('regalo', 'Créditos de regalo'),
             ('recarga', 'Recarga de saldo'), ('ajuste', 'Ajuste del administrador'), ('nube', 'Ampliación de la nube'),
             ('plan_ia', 'Plan con IA')]
    BOLSAS = [('dia', 'Recarga diaria'), ('mes', 'Bolsa del mes'), ('extra', 'Paquete o regalo'), ('saldo', 'Saldo')]
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='movimientos_ia')
    colegio = models.ForeignKey('notas.Colegio', on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    tipo = models.CharField(max_length=8, choices=TIPOS)
    accion = models.CharField(max_length=20, blank=True)
    bolsa = models.CharField(max_length=5, choices=BOLSAS, blank=True)
    creditos = models.IntegerField(default=0, help_text='Gastados en un uso; ganados en un paquete o regalo.')
    pesos = models.IntegerField(default=0, help_text='Cambio del saldo: + recarga, − gasto.')
    devuelto = models.BooleanField(default=False, help_text='La IA falló y se devolvió lo cobrado.')
    tokens_entrada = models.PositiveIntegerField(default=0)
    tokens_salida = models.PositiveIntegerField(default=0)
    costo_usd = models.DecimalField(max_digits=8, decimal_places=5, default=0)
    detalle = models.CharField(max_length=200, blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creado']

    def __str__(self):
        return f'{self.get_tipo_display()} · {self.usuario}'


class Recarga(models.Model):
    """Una recarga de saldo con Wompi (o a mano, si el pago llegó por transferencia)."""
    ESTADOS = [('pendiente', 'Pendiente'), ('aprobada', 'Aprobada'), ('rechazada', 'Rechazada')]
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recargas_ia')
    referencia = models.CharField(max_length=40, unique=True)
    monto = models.PositiveIntegerField(help_text='Pesos que paga.')
    bono = models.PositiveIntegerField(default=0)
    estado = models.CharField(max_length=10, choices=ESTADOS, default='pendiente')
    transaccion = models.CharField(max_length=60, blank=True)
    metodo = models.CharField(max_length=30, blank=True)
    creada = models.DateTimeField(auto_now_add=True)
    resuelta = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-creada']

    def __str__(self):
        return self.referencia


# ---------------------------------------------------------------------------
# Biblioteca: banco libre, comunidad y mi colegio
# ---------------------------------------------------------------------------
class MaterialCompartido(models.Model):
    ALCANCES = [('libre', 'Banco libre de mcolegio'), ('comunidad', 'Comunidad mcolegio'), ('colegio', 'Mi colegio')]
    ESTADOS = [('revision', 'En revisión'), ('publicado', 'Publicado'), ('rechazado', 'Rechazado'),
               ('oculto', 'Oculto por reportes')]
    documento = models.ForeignKey(Documento, on_delete=models.SET_NULL, null=True, blank=True, related_name='compartidos')
    autor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='materiales_compartidos')
    colegio = models.ForeignKey('notas.Colegio', on_delete=models.CASCADE, null=True, blank=True, related_name='+')
    alcance = models.CharField(max_length=10, choices=ALCANCES, default='comunidad')
    estado = models.CharField(max_length=10, choices=ESTADOS, default='revision')
    motivo = models.CharField(max_length=300, blank=True, help_text='Por qué se rechazó.')
    titulo = models.CharField(max_length=150)
    tipo = models.CharField(max_length=16, choices=Documento.TIPOS, default='libre')
    area = models.CharField(max_length=80, blank=True)
    grado = models.CharField(max_length=40, blank=True)
    tema = models.CharField(max_length=120, blank=True)
    dba = models.CharField(max_length=200, blank=True, verbose_name='DBA o competencia')
    dba_codigo = models.CharField(max_length=12, blank=True, db_index=True, help_text='DBA oficial del catálogo: «MAT-6-3».')
    municipio_dane = models.CharField(max_length=5, blank=True, db_index=True, help_text='De dónde es el autor (DANE).')
    regional = models.BooleanField(default=False, help_text='Usa contexto de la región: lugares, cultivos, ríos, costumbres…')
    descripcion = models.CharField(max_length=300, blank=True)
    contenido = models.JSONField(default=dict)
    preguntas = models.PositiveSmallIntegerField(default=0)
    usos = models.PositiveIntegerField(default=0)
    estrellas_suma = models.PositiveIntegerField(default=0)
    estrellas_n = models.PositiveIntegerField(default=0)
    puntos = models.PositiveIntegerField(default=0, db_index=True,
                                         help_text='Usos × 3 + estrellas recibidas + comentarios (ver materiales/reputacion.py).')
    regalo_dado = models.BooleanField(default=False)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-actualizado']

    def __str__(self):
        return self.titulo

    @property
    def estrellas(self):
        return round(self.estrellas_suma / self.estrellas_n, 1) if self.estrellas_n else None


class Valoracion(models.Model):
    material = models.ForeignKey(MaterialCompartido, on_delete=models.CASCADE, related_name='valoraciones')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='+')
    estrellas = models.PositiveSmallIntegerField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=['material', 'usuario'], name='materiales_una_valoracion')]


class ComentarioMaterial(models.Model):
    """Lo que otros docentes dicen del material de la biblioteca (cómo les fue en clase, qué ajustaron…)."""
    material = models.ForeignKey(MaterialCompartido, on_delete=models.CASCADE, related_name='comentarios')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='+')
    texto = models.CharField(max_length=500)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creado']

    def __str__(self):
        return self.texto[:40]


class Reporte(models.Model):
    material = models.ForeignKey(MaterialCompartido, on_delete=models.CASCADE, related_name='reportes')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='+')
    motivo = models.CharField(max_length=300)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['material', 'usuario'], name='materiales_un_reporte')]


# ---------------------------------------------------------------------------
# Mis juegos: los juegos con preguntas viven en Planeación (sin grupo) y se envían a las clases
# ---------------------------------------------------------------------------
class JuegoMaterial(models.Model):
    """Un juego del docente con sus preguntas (laberinto, tanques, penaltis…). Se prueba aquí mismo, sin grupo,
    y se envía a una o varias clases: allá queda como juego del aula (JuegoAula) con sus resultados y su nota.

    enviados = {'<aula_id>': <juego_aula_id>, …}: al editarlo, las copias que nadie ha jugado se actualizan.
    """
    propietario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='juegos_materiales')
    tipo = models.CharField(max_length=10, default='laberinto')
    titulo = models.CharField(max_length=60)
    texto_preguntas = models.TextField(blank=True)
    preguntas = models.JSONField(default=list, blank=True)
    segundos = models.PositiveSmallIntegerField(default=20)
    minutos = models.PositiveSmallIntegerField(default=5)
    velocidad = models.CharField(max_length=6, default='normal')
    enviados = models.JSONField(default=dict, blank=True)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-actualizado']

    def __str__(self):
        return self.titulo

    @property
    def nombre_tipo(self):
        from aula.models import JuegoAula
        return dict(JuegoAula.TIPOS).get(self.tipo, self.tipo)


# ---------------------------------------------------------------------------
# Mis presentaciones: diapositivas, TrazoVivo (pizarra animada a mano) y Presentación Órbita
# ---------------------------------------------------------------------------
def _ruta_audio(instancia, nombre):
    ext = os.path.splitext(nombre or '')[1].lower()[:6] or '.webm'
    return f'materiales/{instancia.propietario_id}/audio/{uuid.uuid4().hex[:16]}{ext}'


class Presentacion(models.Model):
    """Una presentación del docente. El contenido es un JSON (ver presentaciones.py): escenas con sus elementos
    (textos, imágenes, íconos y formas) y cómo entra cada uno. El mismo contenido se ve de varias formas:

    - diapositivas: una tras otra, con transiciones, como las de siempre;
    - pizarra: una mano dibuja cada elemento y la cámara recorre el tablero;
    - lienzo («Presentación Órbita»): todas las ideas en un lienzo grande y la cámara vuela de una a otra con zoom;
    - escenaplay («EscenaPlay»): escenas animadas, con personajes que hablan, escenarios, voces y sonidos;
    - mixta: cada escena escoge una de las cuatro formas.
    """
    ESTILOS = [('diapositivas', 'Diapositivas'), ('pizarra', 'TrazoVivo'), ('lienzo', 'Presentación Órbita'),
               ('escenaplay', 'EscenaPlay'), ('mixta', 'Mixta')]
    propietario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='presentaciones')
    colegio = models.ForeignKey('notas.Colegio', on_delete=models.CASCADE, null=True, blank=True,
                                related_name='presentaciones')
    titulo = models.CharField(max_length=120)
    estilo = models.CharField(max_length=12, choices=ESTILOS, default='diapositivas')
    contenido = models.JSONField(default=dict, blank=True)
    # Enlace para verla sin cuenta (lo que se envía al aula usa el mismo enlace).
    token = models.CharField(max_length=32, unique=True, null=True, blank=True)
    publica = models.BooleanField(default=False, help_text='Si el enlace para compartir está activo.')
    enviados = models.JSONField(default=dict, blank=True, help_text="{'<aula_id>': <material_id>}")
    version = models.PositiveIntegerField(default=0)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-actualizado']

    def __str__(self):
        return self.titulo

    def asegurar_token(self):
        if not self.token:
            import secrets
            self.token = secrets.token_urlsafe(16)
        return self.token


class AudioPresentacion(models.Model):
    """La voz grabada de una escena o la música de fondo. Cuenta en la nube del docente."""
    propietario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='audios_presentaciones')
    archivo = models.FileField(upload_to=_ruta_audio, storage=almacen.privado)
    tipo_mime = models.CharField(max_length=40, default='audio/webm')
    peso = models.PositiveIntegerField(default=0)
    duracion = models.FloatField(default=0, help_text='Segundos.')
    creado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Audio {self.pk}'


class VozGuardada(models.Model):
    """Una voz que armó el docente («Mis voces»): parte de una voz gratuita y le cambia el tono, el ritmo y el efecto.
    Solo guarda la receta; el audio lo hace el navegador (static/materiales/presentaciones/voz_gratis.js)."""
    propietario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='voces_guardadas')
    nombre = models.CharField(max_length=40)
    base = models.CharField(max_length=20, default='claude')
    tono = models.FloatField(default=1, help_text='1 = igual; más, más aguda; menos, más grave.')
    vel = models.FloatField(default=1, help_text='1 = normal.')
    efecto = models.CharField(max_length=12, blank=True)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nombre', 'pk']
        verbose_name = 'voz guardada'
        verbose_name_plural = 'voces guardadas'

    def __str__(self):
        return self.nombre

    def datos(self):
        return {'id': f'mia-{self.pk}', 'pk': self.pk, 'paquete': 'mias', 'nombre': self.nombre, 'base': self.base,
                'tono': self.tono, 'vel': self.vel, 'efecto': self.efecto}


class VozPremium(models.Model):
    """Cuenta habilitada para narrar sus presentaciones con ElevenLabs. Gasta los créditos de la cuenta de ElevenLabs
    de la plataforma (variable de entorno ELEVENLABS_API_KEY), con un cupo de caracteres por mes. Los superusuarios
    pueden narrar sin cupo. Unos 1000 caracteres son, más o menos, un minuto de voz."""
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='voz_premium')
    activo = models.BooleanField(default=True)
    caracteres_mes = models.PositiveIntegerField(default=20000, help_text='Cupo de caracteres por mes (20 000 ≈ 20 minutos de voz).')
    mes = models.CharField(max_length=7, blank=True, help_text='Mes de lo usado (AAAA-MM).')
    usados = models.PositiveIntegerField(default=0, help_text='Caracteres usados en ese mes.')
    nota = models.CharField(max_length=200, blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'voz premium (ElevenLabs)'
        verbose_name_plural = 'voces premium (ElevenLabs)'

    def __str__(self):
        return f'Voz premium de {self.usuario}'

    def usados_mes(self, mes):
        return self.usados if self.mes == mes else 0

    def quedan(self, mes):
        return max(0, self.caracteres_mes - self.usados_mes(mes))


class Mapa(models.Model):
    """Un mapa de Mappo: mapa conceptual u organizador gráfico (cuadro sinóptico, red de ideas, matriz DOFA, flujo,
    línea de tiempo…). Los datos son un JSON (ver mappo.py); el mismo mapa se puede llevar a una presentación."""
    propietario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mapas')
    colegio = models.ForeignKey('notas.Colegio', on_delete=models.CASCADE, null=True, blank=True, related_name='mapas')
    titulo = models.CharField(max_length=120)
    tipo = models.CharField(max_length=20, default='libre')
    datos = models.JSONField(default=dict, blank=True)
    version = models.PositiveIntegerField(default=0)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-actualizado']
        verbose_name = 'mapa (Mappo)'
        verbose_name_plural = 'mapas (Mappo)'

    def __str__(self):
        return self.titulo

    @property
    def nombre_tipo(self):
        from .mappo import NOMBRES_TIPO
        return NOMBRES_TIPO.get(self.tipo, 'Mapa')
