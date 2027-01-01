"""Mis materiales: crear desde plantillas, guardar, imágenes, PDF, Word, páginas y publicar en el aula."""
import io
import json
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, SimpleTestCase, override_settings

from aula.models import Aula, Material
from materiales import bloques as B
from materiales.models import Documento, EncabezadoDocente, Imagen
from notas.tests.base import CLAVE, ColegioDePrueba

MEDIA = tempfile.mkdtemp(prefix='materiales-')


def png(nombre='dibujo.png', ancho=2400, alto=1200):
    from PIL import Image
    salida = io.BytesIO()
    Image.new('RGB', (ancho, alto), (200, 220, 240)).save(salida, format='PNG')
    return SimpleUploadedFile(nombre, salida.getvalue(), content_type='image/png')


class Bloques(SimpleTestCase):

    def test_limpia_y_acota(self):
        sucio = {'bloques': [
            {'tipo': 'texto', 'html': '<p onclick="x()">Hola <b>mundo</b><script>alert(1)</script><a href="http://x">enlace</a></p>'},
            {'tipo': 'virus', 'html': 'x'},
            {'tipo': 'imagen', 'imagen': 99, 'ancho': 500},
            {'tipo': 'imagen', 'imagen': 7, 'ancho': 500},
            {'tipo': 'pregunta', 'enunciado': '¿2+2?', 'opciones': ['3', '4', '', '5'], 'correcta': 1},
            {'tipo': 'lineas', 'n': 999},
        ], 'opciones': {'columnas': 2, 'modo': 'raro', 'letra': 40}}
        limpio = B.limpiar(sucio, {7})
        tipos = [b['tipo'] for b in limpio['bloques']]
        self.assertEqual(tipos, ['texto', 'imagen', 'pregunta', 'lineas'])
        texto = limpio['bloques'][0]['html']
        self.assertNotIn('script', texto)
        self.assertNotIn('onclick', texto)
        self.assertNotIn('href', texto)
        self.assertIn('<b>mundo</b>', texto)
        self.assertEqual(limpio['bloques'][1]['ancho'], 100)
        self.assertEqual(limpio['bloques'][2]['opciones'], ['3', '4', '5'])
        self.assertEqual(limpio['bloques'][3]['n'], 30)
        self.assertEqual({k: limpio['opciones'][k] for k in ('columnas', 'letra', 'modo', 'nombre_estudiante', 'datos')},
                         {'columnas': 2, 'letra': 14, 'modo': 'normal', 'nombre_estudiante': True, 'datos': True})
        self.assertFalse(limpio['opciones']['portada'])

    def test_opciones_cortas_en_una_linea(self):
        self.assertEqual(B.disposicion_opciones(['3', '2', '4', '1'], 'normal'), 'fila')
        self.assertEqual(B.disposicion_opciones(['Triángulo 1', 'Triángulo 2'], 'normal'), 'lista')
        self.assertEqual(B.disposicion_opciones(['Triángulo 1', 'Triángulo 2'], 'compacto'), 'fila')
        self.assertEqual(B.disposicion_opciones(['Porque hacía mucho sol en la mañana'] * 4, 'compacto'), 'dos')
        self.assertEqual(B.disposicion_opciones(['x' * 80] * 4, 'maximo'), 'lista')

    def test_opciones_en_las_columnas_que_escoja_el_docente(self):
        ops = ['Que hay que prepararse a tiempo'] * 4
        self.assertEqual(B.disposicion_opciones(ops, 'normal', 2), 'cols')
        self.assertEqual(B.columnas_opciones(ops, 2), 2)
        self.assertEqual(B.columnas_opciones(ops, 9), 4)        # una columna por opción
        self.assertEqual(B.columnas_opciones(['a', 'b'], 4), 2)  # no más columnas que opciones
        self.assertEqual(B.disposicion_opciones(['3', '2'], 'normal', 1), 'lista')
        self.assertEqual(B.disposicion_opciones(['3', '2'], 'normal', 0), 'fila')
        limpio = B.limpiar({'bloques': [{'id': 'p', 'tipo': 'pregunta', 'modo': 'unica', 'opciones': ['a', 'b'], 'columnas_op': 7},
                                        {'id': 'q', 'tipo': 'pregunta', 'modo': 'unica', 'opciones': ['a', 'b'], 'columnas_op': 9}]}, set())
        self.assertEqual([b['columnas_op'] for b in limpio['bloques']], [0, 9])


@override_settings(MEDIA_ROOT=MEDIA)
class EnElColegio(ColegioDePrueba):

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.a.modulos_activos = list(cls.a.modulos_activos) + ['salon']
        cls.a.save(update_fields=['modulos_activos'])

    def setUp(self):
        self.profe = self.cliente(self.u_docente)

    def crear(self, tipo='guia_momentos', **extra):
        r = self.profe.post('/materiales/nuevo/', dict(tipo=tipo, titulo='Fracciones', **extra))
        doc = Documento.objects.latest('pk')
        self.assertRedirects(r, f'/materiales/{doc.pk}/', fetch_redirect_response=False)
        return doc

    def test_nuevo_por_enlace_abre_las_plantillas(self):
        # Entrar a /materiales/nuevo/ desde un enlace o marcador no deja una página en blanco ni crea nada
        antes = Documento.objects.count()
        r = self.profe.get('/materiales/nuevo/')
        self.assertRedirects(r, '/materiales/?ver=crear', fetch_redirect_response=False)
        self.assertEqual(Documento.objects.count(), antes)

    def test_cambiar_de_plantilla_en_el_editor(self):
        doc = self.crear()
        pagina = self.profe.get(f'/materiales/{doc.pk}/')
        self.assertContains(pagina, 'id="mm-plantillas-btn"')
        self.assertContains(pagina, 'Estudio de caso')
        # Pedir la plantilla no cambia nada todavía: solo trae sus secciones
        r = self.profe.post(f'/materiales/{doc.pk}/plantilla/', {'tipo': 'taller'})
        self.assertEqual(r.status_code, 200)
        p = r.json()
        self.assertTrue(p['ok'])
        self.assertEqual(p['nombre'], 'Taller')
        self.assertTrue(p['bloques'])
        doc.refresh_from_db()
        self.assertEqual(doc.tipo, 'guia_momentos')
        # El editor la pone en la hoja y la guarda con el tipo nuevo
        r = self.profe.post(f'/materiales/{doc.pk}/guardar/', json.dumps({
            'titulo': doc.titulo, 'area': '', 'grado': '', 'periodo': '', 'version': doc.version, 'tipo': 'taller',
            'contenido': {'bloques': p['bloques'], 'opciones': p['opciones']}}), content_type='application/json')
        self.assertTrue(r.json()['ok'])
        doc.refresh_from_db()
        self.assertEqual(doc.tipo, 'taller')
        self.assertEqual(doc.titulo, 'Fracciones')
        # Un tipo que no existe no se guarda ni se sirve
        self.profe.post(f'/materiales/{doc.pk}/guardar/', json.dumps({
            'titulo': doc.titulo, 'version': doc.version, 'tipo': 'otra_cosa', 'contenido': doc.contenido}),
            content_type='application/json')
        doc.refresh_from_db()
        self.assertEqual(doc.tipo, 'taller')
        self.assertEqual(self.profe.post(f'/materiales/{doc.pk}/plantilla/', {'tipo': 'otra_cosa'}).status_code, 400)
        # Un formato del colegio que no existe tampoco
        self.assertEqual(self.profe.post(f'/materiales/{doc.pk}/plantilla/', {'tipo': 'institucional', 'base': 999999}).status_code, 404)

    def test_mi_personaje(self):
        import base64
        import io as _io

        from PIL import Image as PILImage

        from materiales.models import EncabezadoDocente, Imagen
        doc = self.crear()
        pagina = self.profe.get(f'/materiales/{doc.pk}/')
        self.assertContains(pagina, 'data-nuevo="personaje"')
        self.assertContains(pagina, 'id="mm-personaje-opciones"')
        buf = _io.BytesIO()
        PILImage.new('RGBA', (60, 40), (255, 0, 0, 0)).save(buf, 'PNG')
        png = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
        cuerpo = {'png': png, 'look': {'cabello': 'afro', 'piel': '#5E3A22', 'ropa': 'no-existe', 'c_ropa': 'red;x'},
                  'escena': {'pose': 'pensar', 'globo': 'idea', 'texto': '  ¿Qué   pasaría si…? ', 'lado': 'otro'}}
        r = self.profe.post('/materiales/personaje/guardar/', json.dumps(cuerpo), content_type='application/json')
        j = r.json()
        self.assertTrue(j['ok'], j)
        img = Imagen.objects.get(pk=j['id'])
        look, escena = img.personaje['look'], img.personaje['escena']
        self.assertEqual((look['cabello'], look['piel'], look['ropa'], look['c_ropa']), ('afro', '#5e3a22', 'saco', '#1f3a68'))
        self.assertEqual((escena['pose'], escena['globo'], escena['lado'], escena['texto']), ('pensar', 'idea', 'derecha', '¿Qué pasaría si…?'))
        self.assertIn(self.profe.get(f'/materiales/imagen/{img.pk}/').status_code, (200, 302))
        # Cómo se ve queda guardado para la próxima vez, y el editor lo trae
        self.assertEqual(EncabezadoDocente.objects.get(usuario=self.u_docente).config['personaje']['cabello'], 'afro')
        self.assertContains(self.profe.get(f'/materiales/{doc.pk}/'), '"cabello": "afro"')
        # Editarlo reemplaza la misma imagen
        cuerpo['imagen'] = img.pk
        cuerpo['escena']['globo'] = 'dialogo'
        j2 = self.profe.post('/materiales/personaje/guardar/', json.dumps(cuerpo), content_type='application/json').json()
        self.assertEqual(j2['id'], img.pk)
        img.refresh_from_db()
        self.assertEqual(img.personaje['escena']['globo'], 'dialogo')
        # Lo que no es un PNG no entra
        malo = self.profe.post('/materiales/personaje/guardar/', json.dumps({'png': 'data:image/png;base64,AAAA'}), content_type='application/json')
        self.assertEqual(malo.status_code, 400)

    def test_personaje_prendas_y_personajes_listos(self):
        from materiales import personaje as P
        look = P.limpiar_look({'por_dentro': 'dentro', 'abajo': 'falda', 'zapatos': 'tenis', 'sombrero': 'gorra',
                               'manga': 'corta', 'c_zapatos': '#FFFFFF', 'c_sombrero': 'azul'})
        self.assertEqual((look['por_dentro'], look['abajo'], look['zapatos'], look['sombrero'], look['manga']),
                         ('dentro', 'falda', 'tenis', 'gorra', 'corta'))
        self.assertEqual((look['c_zapatos'], look['c_sombrero']), ('#ffffff', P.LOOK_DEFECTO['c_sombrero']))
        # Un look guardado antes (sin las prendas nuevas) se completa con lo de siempre
        viejo = P.limpiar_look({'cabello': 'afro'})
        self.assertEqual((viejo['zapatos'], viejo['por_dentro'], viejo['sombrero']), ('formales', 'fuera', 'no'))
        self.assertEqual(P.limpiar_escena({'quien': 'buho'})['quien'], 'buho')
        self.assertEqual(P.limpiar_escena({'quien': 'dragon'})['quien'], 'yo')
        self.assertEqual(P.limpiar_escena({'pose': 'parado'})['pose'], 'parado')
        esc = P.limpiar_escena({'nombre': '  Profe   Ana  ' + 'x' * 40, 'nombre_en': 'carne', 'fondo': 'salon', 'adorno': 'estrellas',
                                'encuadre': 'cara', 'mira': 'otro', 'objeto': 'globo', 'gesto': 'triste'})
        self.assertTrue(esc['nombre'].startswith('Profe Ana x'))
        self.assertEqual(len(esc['nombre']), P.MAX_NOMBRE)
        self.assertEqual((esc['nombre_en'], esc['fondo'], esc['adorno'], esc['encuadre'], esc['mira'], esc['objeto'], esc['gesto']),
                         ('carne', 'salon', 'estrellas', 'cara', 'otro', 'globo', 'triste'))
        malo = P.limpiar_escena({'fondo': 'marte', 'encuadre': 'pies', 'objeto': 'espada'})
        self.assertEqual((malo['fondo'], malo['encuadre'], malo['objeto'], malo['nombre']), ('no', 'entero', 'no', ''))
        self.assertEqual(P.limpiar_look({'genero': 'mujer', 'zapatos': 'tacones'})['zapatos'], 'tacones')
        self.assertEqual(P.limpiar_look({'genero': 'otro'})['genero'], 'hombre')
        for g, base in P.INICIO_GENERO.items():
            self.assertEqual(P.limpiar_look(base), dict(P.limpiar_look(base), **base), g)
        self.assertEqual(set(P.NOMBRES), {k for k, _, v in P.PERSONAJES if v})
        self.assertEqual(set(P.COLORES_LISTOS), {k for k, _, v in P.PERSONAJES if v})
        heroe = P.limpiar_escena({'quien': 'superheroe', 'c1': '#7C3AED', 'c2': 'rojo'})
        self.assertEqual((heroe['c1'], heroe['c2']), ('#7c3aed', ''))
        self.assertEqual(P.limpiar_escena({'quien': 'yo', 'c1': '#7c3aed'})['c1'], '')   # en el suyo, los colores van en el look
        listos = P.opciones()['personajes']
        self.assertNotIn('yo', listos)
        self.assertTrue(listos['nina']['nino'])
        # Los rasgos de los personajes listos existen de verdad
        for k, rasgos in listos.items():
            for clave, v in rasgos.items():
                if clave in P.RASGOS:
                    self.assertIn(v, dict(P.RASGOS[clave]), (k, clave))

    def test_imagen_con_texto_al_lado_en_word_y_pdf(self):
        import io as _io
        import zipfile
        doc = self.crear(tipo='libre')
        img = self.profe.post('/materiales/imagen/', {'imagen': png()}).json()['id']
        bloques = [{'id': 'a', 'tipo': 'imagen', 'imagen': img, 'ancho': 40, 'ajuste': 'cuadrado', 'alinear': 'izquierda', 'pie': ''},
                   {'id': 'b', 'tipo': 'texto', 'html': '<p>Texto al lado derecho</p>'},
                   {'id': 'c', 'tipo': 'imagen', 'imagen': img, 'ancho': 40, 'ajuste': 'cuadrado', 'alinear': 'derecha', 'pie': ''},
                   {'id': 'd', 'tipo': 'texto', 'html': '<p>Texto al lado izquierdo</p>'}]
        self.profe.post(f'/materiales/{doc.pk}/guardar/', json.dumps({'titulo': 'Plantas', 'version': doc.version,
                        'contenido': {'bloques': bloques, 'opciones': doc.contenido['opciones']}}), content_type='application/json')
        r = self.profe.get(f'/materiales/{doc.pk}/word/')
        xml = zipfile.ZipFile(_io.BytesIO(r.content)).read('word/document.xml').decode()
        # Cada imagen pegada a su margen, con el texto alrededor, y la segunda empieza debajo de la primera
        self.assertEqual(xml.count('<wp:wrapSquare'), 2)
        self.assertIn('<wp:align>left</wp:align>', xml)
        self.assertIn('<wp:align>right</wp:align>', xml)
        self.assertEqual(xml.count('w:clear="all"'), 1)
        self.assertLess(xml.index('Texto al lado derecho'), xml.index('w:clear="all"'))
        self.assertEqual(self.profe.get(f'/materiales/{doc.pk}/pdf/?descargar=1').status_code, 200)

    def test_opciones_en_columnas_en_word_y_pdf(self):
        import io as _io
        import zipfile
        doc = self.crear(tipo='libre')
        bloques = [{'id': 'p', 'tipo': 'pregunta', 'modo': 'unica', 'enunciado': '¿Cuál?', 'columnas_op': 3,
                    'opciones': ['Primera opción', 'Segunda opción', 'Tercera opción'], 'correcta': 0}]
        self.profe.post(f'/materiales/{doc.pk}/guardar/', json.dumps({'titulo': 'Columnas', 'version': doc.version,
                        'contenido': {'bloques': bloques, 'opciones': doc.contenido['opciones']}}), content_type='application/json')
        doc.refresh_from_db()
        self.assertEqual(doc.contenido['bloques'][0]['columnas_op'], 3)
        xml = zipfile.ZipFile(_io.BytesIO(self.profe.get(f'/materiales/{doc.pk}/word/').content)).read('word/document.xml').decode()
        tabla = [t for t in xml.split('<w:tbl>') if 'Tercera opción' in t][0].split('</w:tbl>')[0]
        self.assertEqual(tabla.count('<w:tc>'), 3)            # una tabla de una fila y tres celdas, una por opción
        self.assertEqual(self.profe.get(f'/materiales/{doc.pk}/pdf/?descargar=1').status_code, 200)

    def test_pdf_sin_color_y_para_colorear(self):
        from PIL import Image
        from materiales import exportar
        doc = self.crear(tipo='libre')
        img = self.profe.post('/materiales/imagen/', {'imagen': png()}).json()['id']
        bloques = [{'id': 'a', 'tipo': 'imagen', 'imagen': img, 'ancho': 40, 'pie': ''}]
        self.profe.post(f'/materiales/{doc.pk}/guardar/', json.dumps({'titulo': 'Pintar', 'version': doc.version,
                        'contenido': {'bloques': bloques, 'opciones': doc.contenido['opciones']}}), content_type='application/json')
        for tinta, nombre in (('gris', 'sin-color'), ('colorear', 'para-colorear')):
            r = self.profe.get(f'/materiales/{doc.pk}/pdf/?tinta={tinta}&descargar=1')
            self.assertEqual(r.status_code, 200)
            self.assertIn(f'-{nombre}.pdf', r['Content-Disposition'])
        # Una imagen a color queda sin color: en gris, y en contornos negros sobre blanco para pintar
        rojo = io.BytesIO(); Image.new('RGB', (60, 60), (220, 30, 30)).save(rojo, 'PNG')
        for tinta in ('gris', 'colorear'):
            im = Image.open(io.BytesIO(exportar.tinta_imagen(rojo.getvalue(), tinta))).convert('RGB')
            self.assertTrue(all(r == g == b for r, g, b in im.getdata()))
        cuadro = Image.open(io.BytesIO(exportar.tinta_imagen(rojo.getvalue(), 'colorear'))).convert('L')
        self.assertEqual(cuadro.getpixel((30, 30)), 255)       # por dentro, blanco para pintar
        self.assertEqual(exportar.tinta_imagen(b'no es imagen', 'gris'), b'no es imagen')

    def test_crear_guardar_imagen_y_exportar(self):
        self.assertContains(self.profe.get('/materiales/'), 'Guía por momentos')
        doc = self.crear()
        self.assertEqual(doc.colegio, self.a)
        secciones = [b['titulo'] for b in doc.contenido['bloques'] if b['tipo'] == 'seccion']
        self.assertEqual(secciones[0], '1. Exploración')
        self.assertEqual(self.profe.get(f'/materiales/{doc.pk}/').status_code, 200)

        # Imagen pegada: se reduce a 1600 px y cuenta en la nube
        r = self.profe.post('/materiales/imagen/', {'imagen': png()})
        img = Imagen.objects.get()
        self.assertTrue(r.json()['ok'])
        self.assertEqual((img.ancho, img.alto), (1600, 800))
        self.assertGreater(img.peso, 0)
        self.assertEqual(self.profe.post('/materiales/imagen/', {'imagen': SimpleUploadedFile('a.png', b'no')}).status_code, 400)
        # La imagen de otro docente no se puede usar
        otro = User.objects.create_user('otro_profe', password=CLAVE)
        ajena = Imagen.objects.create(propietario=otro, archivo='x.jpg', peso=10)

        contenido = {'bloques': [
            {'id': 'a', 'tipo': 'titulo', 'texto': 'Fracciones equivalentes', 'nivel': 1},
            {'id': 'b', 'tipo': 'texto', 'html': '<p>Una <b>fracción</b> es parte de un todo.</p>'},
            {'id': 'c', 'tipo': 'imagen', 'imagen': img.pk, 'ancho': 50, 'pie': 'Una pizza'},
            {'id': 'd', 'tipo': 'imagen', 'imagen': ajena.pk},
            {'id': 'e', 'tipo': 'pregunta', 'enunciado': '¿Cuál es equivalente a 1/2?', 'opciones': ['2/4', '1/3', '3/4', '2/3'], 'correcta': 0},
            {'id': 'f', 'tipo': 'tabla', 'filas': [['Fracción', 'Decimal'], ['1/2', '0,5']], 'encabezado': True},
            {'id': 'g', 'tipo': 'recuadro', 'estilo': 'recuerda', 'titulo': 'Recuerda', 'html': '<p>Multiplica arriba y abajo.</p>'},
            {'id': 'h', 'tipo': 'lineas', 'n': 3},
        ], 'opciones': {'columnas': 2, 'modo': 'compacto', 'letra': 11}}
        r = self.profe.post(f'/materiales/{doc.pk}/guardar/', json.dumps({
            'titulo': 'Fracciones 4.º', 'area': 'Matemáticas', 'grado': '4.º', 'periodo': 'Periodo 3', 'contenido': contenido}),
            content_type='application/json')
        self.assertTrue(r.json()['ok'])
        doc.refresh_from_db()
        self.assertEqual(doc.titulo, 'Fracciones 4.º')
        self.assertEqual([b['id'] for b in doc.contenido['bloques']], ['a', 'b', 'c', 'e', 'f', 'g', 'h'])

        r = self.profe.get(f'/materiales/{doc.pk}/pdf/')
        self.assertEqual(r['Content-Type'], 'application/pdf')
        self.assertTrue(r.content.startswith(b'%PDF'))
        r = self.profe.get(f'/materiales/{doc.pk}/paginas/')
        self.assertEqual(set(r.json()), {'normal', 'compacto', 'maximo'})
        self.assertGreaterEqual(r.json()['normal'], r.json()['maximo'])

        r = self.profe.get(f'/materiales/{doc.pk}/word/')
        from docx import Document
        w = Document(io.BytesIO(r.content))
        textos = '\n'.join(p.text for p in w.paragraphs)
        self.assertIn('Fracciones 4.º', textos)
        self.assertIn('Matemáticas', textos)
        self.assertIn('A. 2/4', textos)
        self.assertEqual(len(w.inline_shapes), 1)

    def test_publicar_en_el_aula_y_permisos(self):
        doc = self.crear('taller')
        self.profe.get(f'/aula/asignacion/{self.asig.id}/')
        aula = Aula.objects.get(asignacion=self.asig)
        self.assertContains(self.profe.get(f'/materiales/{doc.pk}/'), 'Enviar a mis grupos')
        self.profe.post(f'/materiales/{doc.pk}/accion/', {'accion': 'publicar', 'aula': aula.pk, 'modo': 'compacto'})
        m = Material.objects.get(aula=aula)
        self.assertEqual(m.titulo, 'Fracciones')
        self.assertTrue(m.nombre_archivo.endswith('.pdf'))
        with m.archivo.open('rb') as f:
            self.assertTrue(f.read(4) == b'%PDF')
        # El estudiante no entra; otro docente no ve el documento
        self.assertEqual(self.cliente(self.estudiantes[0].user).get('/materiales/').status_code, 403)
        from notas.models import Docente
        otro = Docente.objects.create(colegio=self.a, user=User.objects.create_user('docente2', password=CLAVE))
        self.assertEqual(self.cliente(otro.user).get(f'/materiales/{doc.pk}/').status_code, 404)
        self.assertEqual(self.cliente(otro.user).get('/materiales/').status_code, 200)
        # Sin el módulo, no hay Mis materiales
        self.a.modulos_activos = [x for x in self.a.modulos_activos if x != 'salon']
        self.a.save(update_fields=['modulos_activos'])
        self.assertEqual(self.profe.get('/materiales/').status_code, 403)

    def test_formato_del_colegio(self):
        rectora = self.cliente(self.rectora)
        r = rectora.post('/materiales/nuevo/', {'tipo': 'escuela_nueva', 'titulo': 'Formato institucional'})
        modelo = Documento.objects.get(titulo='Formato institucional')
        # El docente no marca formatos del colegio
        doc = self.crear('libre')
        self.profe.post(f'/materiales/{doc.pk}/accion/', {'accion': 'formato'})
        doc.refresh_from_db()
        self.assertFalse(doc.plantilla_colegio)
        rectora.post(f'/materiales/{modelo.pk}/accion/', {'accion': 'formato'})
        self.assertContains(self.profe.get('/materiales/?ver=crear'), 'Formato institucional')
        # Pestañas: «Mi banco» (por defecto si hay documentos) en miniatura o en lista; «Crear» con las plantillas
        r = self.profe.get('/materiales/')
        self.assertEqual(r.context['ver'], 'banco'); self.assertNotContains(r, 'class="mm-carta f-')   # abre limpio
        self.assertContains(r, 'Ver mis documentos'); self.assertContains(r, 'md-buscar-cerrado')
        # La portada guía con dibujos: accesos con cuántos hay, lo último en que trabajó y los tipos que tiene
        self.assertContains(r, 'Siga donde quedó'); self.assertContains(r, 'class="bk-acceso"')
        portada = r.context['portada']
        self.assertIn(doc.pk, [d.pk for d in portada['recientes']]); self.assertLessEqual(len(portada['recientes']), 5)
        self.assertEqual(sum(t['n'] for t in portada['tipos']), r.context['filtro']['total'])
        r = self.profe.get('/materiales/?abrir=1')
        self.assertContains(r, 'class="mm-carta f-')
        self.assertIn('abrir=1', r.context['filtro']['url_todas'])          # los filtros siguen abiertos
        r = self.profe.get('/materiales/?vista=lista')
        self.assertContains(r, 'class="mm-fila"'); self.assertNotContains(r, 'class="mm-carta f-')
        self.assertEqual(self.profe.get('/materiales/').context['vista'], 'lista')      # se recuerda
        self.assertContains(self.profe.get('/materiales/biblioteca/'), 'Mi banco')
        nuevo = self.crear('institucional', base=modelo.pk)
        self.assertEqual(nuevo.tipo, 'institucional')
        self.assertEqual([b['tipo'] for b in nuevo.contenido['bloques']], [b['tipo'] for b in modelo.contenido['bloques']])
        self.assertNotEqual(nuevo.contenido['bloques'][0]['id'], modelo.contenido['bloques'][0]['id'])
        # Duplicar y eliminar
        self.profe.post(f'/materiales/{nuevo.pk}/accion/', {'accion': 'duplicar'})
        self.assertTrue(Documento.objects.filter(titulo='Fracciones (copia)').exists())
        self.profe.post(f'/materiales/{nuevo.pk}/accion/', {'accion': 'eliminar'})
        self.assertFalse(Documento.objects.filter(pk=nuevo.pk).exists())


@override_settings(MEDIA_ROOT=MEDIA)
class PlanIndividual(ColegioDePrueba):

    def test_encabezado_libre_dos_logos_y_pie(self):
        from salon_digital.models import Cuenta
        u = User.objects.create_user('libre2', password=CLAVE, first_name='Lu', last_name='Libre')
        Cuenta.objects.create(usuario=u, slug='lu', nombre_publico='Lu Libre', estado='verificada', plan='premium')
        c = Client(HTTP_HOST='localhost'); c.force_login(u)
        cfg = {'lineas': [{'texto': f'Línea {i}', 'tam': 'pequena'} for i in range(12)], 'logo_pos': 'arriba', 'logo2_pos': 'otra',
               'pie': {'lineas': ['Lema del colegio', 'Uso exclusivo'], 'numero': False, 'alinear': 'izquierda'}}
        c.post('/materiales/encabezado/', {'config': json.dumps(cfg), 'logo': png('a.png', 200, 200), 'logo2': png('b.png', 200, 200)})
        enc = EncabezadoDocente.objects.get(usuario=u)
        self.assertEqual(len(enc.filas), EncabezadoDocente.MAX_LINEAS)             # máximo 8
        self.assertEqual((enc.logo_pos, enc.logo2_pos), ('arriba', 'derecha'))      # una posición inválida queda en la de siempre
        self.assertTrue(enc.logo and enc.logo2)
        self.assertEqual(enc.pie, {'lineas': ['Lema del colegio', 'Uso exclusivo'], 'alinear': 'izquierda', 'numero': False})
        self.assertEqual(c.get('/materiales/encabezado/logo/2/').status_code, 200)
        self.assertTrue(c.get('/materiales/encabezado/?muestra=1').content.startswith(b'%PDF'))
        c.post('/materiales/nuevo/', {'tipo': 'taller', 'titulo': 'Taller'})
        doc = Documento.objects.get(propietario=u)
        self.assertTrue(c.get(f'/materiales/{doc.pk}/pdf/').content.startswith(b'%PDF'))
        from docx import Document
        w = Document(io.BytesIO(c.get(f'/materiales/{doc.pk}/word/').content))
        self.assertIn('Lema del colegio', '\n'.join(p.text for p in w.sections[0].footer.paragraphs))
        self.assertIn('Línea 7', '\n'.join(cell.text for t in w.tables for row in t.rows for cell in row.cells))

    def test_encabezado_propio_y_nube_llena(self):
        from salon_digital.models import Cuenta
        u = User.objects.create_user('libre', password=CLAVE, first_name='Lina', last_name='Libre')
        cuenta = Cuenta.objects.create(usuario=u, slug='lina', nombre_publico='Lina Libre', estado='verificada')
        c = Client(HTTP_HOST='localhost')
        c.force_login(u)
        self.assertContains(c.get('/materiales/'), 'Mi encabezado')
        c.post('/materiales/encabezado/', {'config': json.dumps({'lineas': [{'texto': 'Prof. Lina Libre', 'negrilla': True, 'tam': 'grande'},
                                                                      {'texto': 'Matemáticas'}]}), 'logo': png('logo.png', 300, 300)})
        enc = EncabezadoDocente.objects.get(usuario=u)
        self.assertEqual(enc.lineas, ['Prof. Lina Libre', 'Matemáticas'])
        self.assertTrue(enc.logo)
        c.post('/materiales/nuevo/', {'tipo': 'evaluacion', 'titulo': 'Quiz'})
        doc = Documento.objects.get(propietario=u)
        self.assertIsNone(doc.colegio)
        r = c.get(f'/materiales/{doc.pk}/pdf/')
        self.assertTrue(r.content.startswith(b'%PDF'))
        r = c.get(f'/materiales/{doc.pk}/word/')
        from docx import Document
        self.assertIn('Prof. Lina Libre', '\n'.join(cell.text for t in Document(io.BytesIO(r.content)).tables
                                                   for row in t.rows for cell in row.cells))
        # Plan Gratis: 300 MB; si se llena, no deja subir más
        cuenta.plan = 'gratis'
        cuenta.save(update_fields=['plan'])
        Imagen.objects.create(propietario=u, archivo='lleno.jpg', peso=300 * 1024 * 1024)
        r = c.post('/materiales/imagen/', {'imagen': png()})
        self.assertEqual(r.status_code, 400)
        self.assertIn('nube está llena', r.json()['error'])
        # Una persona sin cuenta de docente no entra
        nadie = User.objects.create_user('nadie', password=CLAVE)
        c2 = Client(HTTP_HOST='localhost')
        c2.force_login(nadie)
        self.assertEqual(c2.get('/materiales/').status_code, 403)
