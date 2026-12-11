"""Diseño del carné de cada colegio: colores, datos que salen y el reverso."""
from django.db import models

from .perfiles import Colegio

TEXTO_REVERSO = ('Este carné es personal e intransferible e identifica a su portador como miembro de la '
                 'institución. Si lo encuentra, por favor devuélvalo al colegio.')


class ConfiguracionCarne(models.Model):
    DISENOS = [
        ('CLASICO', 'Clásico: franja de color arriba y foto redonda'),
        ('MODERNO', 'Moderno: cabecera alta de color y la foto encima'),
        ('SOBRIO', 'Sobrio: fondo blanco con líneas de color'),
    ]
    FORMAS_FOTO = [('REDONDA', 'Redonda'), ('CUADRADA', 'Cuadrada (tipo documento)')]

    colegio = models.OneToOneField(Colegio, on_delete=models.CASCADE, related_name='config_carne')
    diseno = models.CharField(max_length=8, choices=DISENOS, default='CLASICO', verbose_name='Diseño')
    color_principal = models.CharField(max_length=7, blank=True, verbose_name='Color principal',
                                       help_text='Vacío = el color del colegio.')
    color_texto = models.CharField(max_length=7, blank=True, verbose_name='Color del texto sobre el color principal',
                                   help_text='Vacío = el del colegio.')
    forma_foto = models.CharField(max_length=8, choices=FORMAS_FOTO, default='REDONDA', verbose_name='Foto')
    titulo_estudiante = models.CharField(max_length=40, default='CARNÉ ESTUDIANTIL', verbose_name='Título (estudiantes)')
    titulo_docente = models.CharField(max_length=40, default='CARNÉ DOCENTE', verbose_name='Título (docentes)')
    mostrar_documento = models.BooleanField(default=True, verbose_name='Documento de identidad')
    mostrar_curso = models.BooleanField(default=True, verbose_name='Curso (o cargo del docente)')
    mostrar_rh = models.BooleanField(default=False, verbose_name='Grupo sanguíneo y RH')
    mostrar_eps = models.BooleanField(default=False, verbose_name='EPS')
    mostrar_vigencia = models.BooleanField(default=True, verbose_name='Vigencia')
    vigencia = models.CharField(max_length=30, blank=True, verbose_name='Texto de la vigencia',
                                help_text='Por ejemplo «2026» o «Hasta dic. 2026». Vacío = el año actual.')
    con_reverso = models.BooleanField(default=False, verbose_name='Imprimir también el reverso',
                                      help_text='Para imprimir por las dos caras (voltear por el borde largo).')
    texto_reverso = models.TextField(blank=True, default=TEXTO_REVERSO, verbose_name='Texto del reverso')
    reverso_firma = models.BooleanField(default=True, verbose_name='Firma y nombre del rector(a) en el reverso')
    reverso_contacto = models.BooleanField(default=True, verbose_name='Dirección y teléfono del colegio en el reverso')

    class Meta:
        verbose_name = 'Diseño del carné'
        verbose_name_plural = 'Diseño de los carnés'

    def __str__(self):
        return f'Carné de {self.colegio}'

    @classmethod
    def de(cls, colegio):
        conf, _ = cls.objects.get_or_create(colegio=colegio)
        return conf

    @property
    def color(self):
        return self.color_principal or self.colegio.color_primario or '#0D6EFD'

    @property
    def color_sobre(self):
        return self.color_texto or self.colegio.color_texto_primario or '#FFFFFF'

    def texto_vigencia(self):
        if not self.mostrar_vigencia:
            return ''
        from django.utils import timezone
        return self.vigencia.strip() or str(timezone.localdate().year)
