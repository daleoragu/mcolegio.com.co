"""Banco de imágenes del boletín de preescolar: escoger, ordenar, subir y borrar."""
import io
import shutil
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from PIL import Image

from notas.boletin import banco_imagenes as banco
from notas.boletin import dimensiones
from notas.boletin.logic import get_datos_boletin_curso
from notas.models import AreaConocimiento, AsignacionDocente, ImagenBoletin, Materia, PonderacionAreaMateria

from .test_valoracion_preescolar import MontajePreescolar

MEDIA = tempfile.mkdtemp(prefix='banco-boletin-')


def png(nombre='dibujo.png'):
    b = io.BytesIO()
    Image.new('RGBA', (900, 500), (200, 30, 30, 255)).save(b, 'PNG')
    return SimpleUploadedFile(nombre, b.getvalue(), content_type='image/png')


@override_settings(MEDIA_ROOT=MEDIA)
class BancoDeImagenes(MontajePreescolar):

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        area = AreaConocimiento.objects.create(colegio=cls.a, nombre='Convivencia')
        cls.comp = Materia.objects.create(colegio=cls.a, nombre='Comportamiento')
        PonderacionAreaMateria.objects.create(colegio=cls.a, area=area, materia=cls.comp, peso_porcentual=0)
        AsignacionDocente.objects.create(colegio=cls.a, docente=cls.docente, materia=cls.comp, curso=cls.transicion)
        cls.pagina = reverse('notas:diseno_preescolar')
        cls.banco = reverse('notas:imagenes_preescolar')

    def test_todas_las_imagenes_del_banco_existen(self):
        lista = banco.galeria(self.a)
        self.assertGreater(len(lista), 100)
        self.assertEqual(len({g['k'] for g in lista}), len(lista))
        for cat, _ in banco.CATEGORIAS:
            self.assertTrue(any(cat in g['c'] for g in lista), cat)
        self.assertTrue(any(len(g['c']) > 2 for g in lista))            # una imagen, varias dimensiones o materias
        # Las escenas de preescolar: todas con su nombre, y cada nombre con su archivo
        escenas = {g['k'][2:]: g for g in lista if g['k'].startswith('n-')}
        self.assertEqual(set(banco._ESCENAS), set(escenas))
        self.assertEqual(escenas['socioafectiva-familia']['n'], 'Mi familia')
        self.assertEqual(escenas['socioafectiva-familia']['c'], ['socioafectiva', 'sociales', 'religion'])
        for clave in ('f-cognitiva', 'b-mat-abaco', 'n-corporal+edfisica-saltar'):
            self.assertTrue(banco.datos(clave, self.a.pk).startswith('data:image/'))
        for mala in ('b-no-existe', '../x', 's-999', ''):
            self.assertEqual(banco.datos(mala, self.a.pk), '')

    def test_escoger_y_ordenar_sale_en_el_boletin(self):
        rectora = self.cliente(self.rectora)
        r = rectora.get(self.pagina)
        self.assertEqual([b['pk'] for b in r.context['bloques']], [self.cognitiva.pk, self.comp.pk])
        self.assertContains(r, 'id="dp-galeria"')
        r = rectora.post(self.pagina, {'formato': 'DIMENSIONES', 'imagen': 'NORMAL', 'orden': [self.comp.pk, self.cognitiva.pk],
                                       f'img_{self.cognitiva.pk}': 'b-mat-abaco', f'img_{self.comp.pk}': 'b-inventada'})
        self.assertEqual(r.status_code, 302)
        self.cognitiva.refresh_from_db(), self.comp.refresh_from_db(), self.a.refresh_from_db()
        self.assertEqual((self.cognitiva.imagen_banco, self.comp.imagen_banco), ('b-mat-abaco', ''))
        orden = dimensiones.diseno(self.a)['orden']
        self.assertEqual(orden, [self.comp.pk, self.cognitiva.pk])
        for e, m in ((self.nico, self.cognitiva), (self.nico, self.comp)):
            from notas.models import Calificacion
            Calificacion.objects.create(colegio=self.a, estudiante=e, materia=m, periodo=self.p1, tipo_nota='PROM_PERIODO', valor_nota=4)
        b = dimensiones.preparar(get_datos_boletin_curso(self.a, self.transicion, self.p1, self.nico), orden)[0]
        self.assertEqual([d['nombre'] for d in b['dimensiones']], ['Comportamiento', 'Dimensión Cognitiva'])
        self.assertEqual(b['dimensiones'][1]['imagen'], banco.datos('b-mat-abaco', self.a.pk))
        # Sin orden guardado, el de siempre
        b = dimensiones.preparar(get_datos_boletin_curso(self.a, self.transicion, self.p1, self.nico))[0]
        self.assertEqual(b['dimensiones'][-1]['nombre'], 'Comportamiento')
        # Volver a la automática
        rectora.post(self.pagina, {f'img_{self.cognitiva.pk}': ''})
        self.cognitiva.refresh_from_db()
        self.assertEqual(self.cognitiva.imagen_banco, '')

    def test_la_muestra_usa_lo_que_se_esta_escogiendo(self):
        r = self.cliente(self.rectora).post(self.pagina, {'accion': 'muestra', 'imagen': 'NORMAL', f'img_{self.cognitiva.pk}': 'n-cognitiva+matematicas-bloques'})
        self.assertEqual(r['Content-Type'], 'application/pdf')
        self.cognitiva.refresh_from_db()
        self.assertEqual(self.cognitiva.imagen_banco, '')               # la muestra no guarda

    def test_subir_usar_y_borrar_una_del_colegio(self):
        rectora = self.cliente(self.rectora)
        r = rectora.post(self.banco, {'archivo': png(), 'nombre': ' Niños   pintando ', 'categorias': ['estetica', 'artistica', 'x']}).json()
        imagen = ImagenBoletin.objects.get()
        self.assertEqual((imagen.nombre, imagen.categorias), ('Niños pintando', ['estetica', 'artistica']))
        self.assertEqual(r['imagen']['k'], f's-{imagen.pk}')
        self.assertLessEqual(Image.open(imagen.archivo.open()).width, 700)
        rectora.post(self.pagina, {f'img_{self.cognitiva.pk}': f's-{imagen.pk}'})
        self.cognitiva.refresh_from_db()
        self.assertTrue(dimensiones.imagen_de(self.cognitiva).startswith('data:image/webp'))
        self.assertFalse(banco.existe(f's-{imagen.pk}', self.b))       # otro colegio no la puede usar
        self.assertEqual(banco.datos(f's-{imagen.pk}', self.b.pk), '')
        self.assertTrue(rectora.post(self.banco, {'accion': 'borrar', 'clave': f's-{imagen.pk}'}).json()['ok'])
        self.cognitiva.refresh_from_db()
        self.assertEqual((ImagenBoletin.objects.count(), self.cognitiva.imagen_banco), (0, ''))

    def test_no_acepta_otra_cosa(self):
        rectora = self.cliente(self.rectora)
        svg = SimpleUploadedFile('x.svg', b'<svg xmlns="http://www.w3.org/2000/svg"><script>1</script></svg>', content_type='image/svg+xml')
        for malo in ({'archivo': svg}, {'archivo': SimpleUploadedFile('x.png', b'no soy png')}, {}):
            self.assertEqual(rectora.post(self.banco, malo).status_code, 400)
        self.assertFalse(ImagenBoletin.objects.exists())
        self.assertNotEqual(self.cliente(self.u_docente).post(self.banco, {'archivo': png()}).status_code, 200)
        self.assertFalse(ImagenBoletin.objects.exists())
