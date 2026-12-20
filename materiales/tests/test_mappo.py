"""Mappo: mapas conceptuales y organizadores (programa aparte, dentro de las presentaciones y en los documentos)."""
import base64
import io
import json

from django.contrib.auth.models import User
from django.test import Client, SimpleTestCase, TestCase
from PIL import Image as PILImage

from materiales import mappo as MP
from materiales import presentaciones as P
from materiales.models import Documento, Imagen, Mapa, Presentacion
from notas.tests.base import ColegioDePrueba
from salon_digital.models import Cuenta

MAPA = {'tipo': 'conceptual', 'nodos': [
    {'id': 'n1', 'x': 600, 'y': 40, 'w': 300, 'h': 80, 'texto': 'Ecosistema', 'forma': 'redondeado', 'negrita': True},
    {'id': 'n2', 'x': 230, 'y': 300, 'w': 320, 'h': 80, 'texto': 'Factores bióticos'},
    {'id': 'n3', 'x': 950, 'y': 300, 'w': 320, 'h': 80, 'texto': 'Factores abióticos', 'titulo': 'Lo que no vive'}],
    'enlaces': [{'id': 'l1', 'de': 'n1', 'a': 'n2', 'texto': 'está formado por'},
                {'id': 'l2', 'de': 'n1', 'a': 'n3', 'texto': 'y por', 'estilo': 'llave'}]}


def png(ancho=300, alto=200):
    b = io.BytesIO()
    PILImage.new('RGB', (ancho, alto), (255, 255, 255)).save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


class LimpiarMapa(SimpleTestCase):
    def test_limpia_lo_que_llega(self):
        m = MP.limpiar({'tipo': 'raro', 'fuente': 'Comic', 'fondo': 'red', 'nodos': [
            {'id': '<x>', 'x': 1e9, 'w': -5, 'texto': 'A' * 5000, 'forma': 'pentagono', 'relleno': 'javascript:1', 'tam': 999},
            {'id': 'b', 'texto': 'B', 'forma': 'rombo', 'relleno': '#ABCDEF'}, 'no-es-nodo'],
            'enlaces': [{'id': 'e1', 'de': 'b', 'a': 'nadie'}, {'id': 'e2', 'de': 'b', 'a': 'b'},
                        {'id': 'e3', 'de': 'b', 'a': 'n0', 'estilo': 'zigzag', 'flecha': 'doble', 'texto': 'x' * 500}]}, P.FUENTES)
        self.assertEqual(m['tipo'], 'libre')
        self.assertEqual((m['fuente'], m['fondo']), ('', '#ffffff'))
        a, b = m['nodos']
        self.assertEqual(a['id'], 'n0')
        self.assertEqual(a['x'], 20000)
        self.assertGreaterEqual(a['w'], 6)
        self.assertEqual(len(a['texto']), MP.MAX_TEXTO_NODO)
        self.assertEqual((a['forma'], a['relleno'], a['tam']), ('redondeado', '', 140))
        self.assertEqual((b['forma'], b['relleno']), ('rombo', '#abcdef'))
        self.assertEqual(len(m['enlaces']), 1)                  # sin destino o a sí mismo: fuera
        e = m['enlaces'][0]
        self.assertEqual((e['estilo'], e['flecha'], len(e['texto'])), ('recta', 'fin', MP.MAX_TEXTO_ENLACE))

    def test_proposiciones(self):
        self.assertEqual(MP.proposiciones(MP.limpiar(MAPA)), [
            'Ecosistema → está formado por → Factores bióticos', 'Ecosistema → y por → Lo que no vive: Factores abióticos'])

    def test_organizador_en_una_presentacion(self):
        c = P.limpiar({'escenas': [{'elementos': [
            {'tipo': 'organizador', 'x': 100, 'y': 50, 'w': 1400, 'h': 700, 'mapa': MAPA, 'entrada': {'efecto': 'partes', 'dur': 4}},
            {'tipo': 'organizador', 'x': 0, 'y': 0, 'w': 10, 'h': 10, 'mapa': {'nodos': []}}]}]}, 'diapositivas')
        els = c['escenas'][0]['elementos']
        self.assertEqual(len(els), 1)                           # el mapa vacío no queda
        self.assertEqual(els[0]['tipo'], 'organizador')
        self.assertEqual(els[0]['entrada']['efecto'], 'partes')
        self.assertEqual([n['id'] for n in els[0]['mapa']['nodos']], ['n1', 'n2', 'n3'])


class ProgramaMappo(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.u = User.objects.create_user('profe', password='x', first_name='Ana')
        Cuenta.objects.create(usuario=cls.u, slug='ana', nombre_publico='Ana', estado='verificada', plan='ilimitado')
        cls.otro = User.objects.create_user('otro', password='x', first_name='Beto')
        Cuenta.objects.create(usuario=cls.otro, slug='beto', nombre_publico='Beto', estado='verificada', plan='ilimitado')

    def setUp(self):
        self.c = Client(HTTP_HOST='localhost')
        self.c.force_login(self.u)

    def crear(self, titulo='Ecosistemas', datos=MAPA, tipo='conceptual'):
        r = self.c.post('/materiales/mappo/crear/', {'titulo': titulo, 'tipo': tipo, 'datos': json.dumps(datos)})
        m = Mapa.objects.filter(propietario=self.u).latest('pk')
        self.assertRedirects(r, f'/materiales/mappo/{m.pk}/', fetch_redirect_response=False)
        return m

    def test_lista_crear_y_editor(self):
        r = self.c.get('/materiales/mappo/')
        self.assertContains(r, 'Mappo')
        self.assertContains(r, 'materiales/mappo/nucleo.js')
        m = self.crear()
        self.assertEqual((m.titulo, m.tipo, len(m.datos['nodos'])), ('Ecosistemas', 'conceptual', 3))
        r = self.c.get(f'/materiales/mappo/{m.pk}/')
        self.assertContains(r, 'mappo-datos')
        self.assertContains(r, 'materiales/mappo/editor.js')
        self.assertContains(self.c.get('/materiales/mappo/'), 'Mapa conceptual')
        # Otro docente no lo ve ni lo cambia
        otro = Client(HTTP_HOST='localhost'); otro.force_login(self.otro)
        self.assertEqual(otro.get(f'/materiales/mappo/{m.pk}/').status_code, 404)
        self.assertEqual(otro.post(f'/materiales/mappo/{m.pk}/guardar/', '{}', content_type='application/json').status_code, 404)

    def test_guardar_con_version(self):
        m = self.crear()
        datos = dict(MAPA, nodos=MAPA['nodos'][:2], enlaces=MAPA['enlaces'][:1])
        r = self.c.post(f'/materiales/mappo/{m.pk}/guardar/', json.dumps({'titulo': 'Nuevo', 'datos': datos, 'version': 0}),
                        content_type='application/json').json()
        self.assertTrue(r['ok'])
        m.refresh_from_db()
        self.assertEqual((m.titulo, len(m.datos['nodos']), m.version), ('Nuevo', 2, 1))
        r = self.c.post(f'/materiales/mappo/{m.pk}/guardar/', json.dumps({'datos': MAPA, 'version': 0}), content_type='application/json')
        self.assertEqual(r.status_code, 409)
        r = self.c.post(f'/materiales/mappo/{m.pk}/guardar/', 'no es json', content_type='application/json')
        self.assertEqual(r.status_code, 400)

    def test_duplicar_eliminar_y_mis_mapas(self):
        m = self.crear()
        self.c.post(f'/materiales/mappo/{m.pk}/duplicar/')
        self.assertEqual(Mapa.objects.filter(propietario=self.u).count(), 2)
        j = self.c.get('/materiales/mappo/mis-mapas/').json()
        self.assertEqual(len(j['mapas']), 2)
        self.assertEqual(j['mapas'][0]['datos']['nodos'][0]['texto'], 'Ecosistema')
        self.c.post(f'/materiales/mappo/{m.pk}/eliminar/')
        self.assertEqual(Mapa.objects.filter(propietario=self.u).count(), 1)

    def test_copia_desde_una_presentacion(self):
        j = self.c.post('/materiales/mappo/copia/', json.dumps({'titulo': 'Del tablero', 'datos': MAPA}), content_type='application/json').json()
        self.assertTrue(j['ok'])
        self.assertEqual(Mapa.objects.get(pk=j['id']).titulo, 'Del tablero')
        j = self.c.post('/materiales/mappo/copia/', json.dumps({'datos': {'nodos': []}}), content_type='application/json')
        self.assertEqual(j.status_code, 400)

    def test_llevar_a_una_presentacion(self):
        m = self.crear()
        # A una presentación nueva de TrazoVivo: portada + la escena del mapa, que la mano dibuja
        r = self.c.post(f'/materiales/mappo/{m.pk}/a-presentacion/', {'presentacion': 'nueva', 'estilo': 'pizarra'})
        p = Presentacion.objects.get(propietario=self.u)
        self.assertEqual(p.estilo, 'pizarra')
        self.assertIn(f'/materiales/presentaciones/{p.pk}/', r['Location'])
        org = p.contenido['escenas'][-1]['elementos'][-1]
        self.assertEqual((org['tipo'], org['entrada']['efecto']), ('organizador', 'dibujar'))
        self.assertEqual(len(org['mapa']['nodos']), 3)
        self.assertLessEqual(org['x'] + org['w'], P.ANCHO)
        self.assertLessEqual(org['y'] + org['h'], P.ALTO)
        # A una existente de diapositivas: una escena más al final, por partes
        self.c.post('/materiales/presentaciones/crear/', {'titulo': 'Clase', 'estilo': 'diapositivas', 'plantilla': 'clase'})
        q = Presentacion.objects.filter(propietario=self.u).latest('pk')
        antes = len(q.contenido['escenas'])
        self.c.post(f'/materiales/mappo/{m.pk}/a-presentacion/', {'presentacion': q.pk})
        q.refresh_from_db()
        self.assertEqual(len(q.contenido['escenas']), antes + 1)
        self.assertEqual(q.contenido['escenas'][-1]['elementos'][-1]['entrada']['efecto'], 'partes')
        # El editor de presentaciones trae el botón «Mapa» y Mappo
        r = self.c.get(f'/materiales/presentaciones/{q.pk}/')
        self.assertContains(r, 'id="pe-add-mapa"')
        self.assertContains(r, 'materiales/mappo/nucleo.js')
        self.assertContains(self.c.get(f'/materiales/presentaciones/{q.pk}/presentar/'), 'materiales/mappo/nucleo.js')
        # Word: las proposiciones del mapa; PowerPoint: el mapa como imagen
        w = self.c.get(f'/materiales/presentaciones/{q.pk}/word/')
        import docx
        texto = '\n'.join(par.text for par in docx.Document(io.BytesIO(w.content)).paragraphs)
        self.assertIn('Ecosistema → está formado por → Factores bióticos', texto)
        esc = q.contenido['escenas'][-1]
        from django.core.files.uploadedfile import SimpleUploadedFile
        archivo = SimpleUploadedFile('o.png', base64.b64decode(png().split(',', 1)[1]), content_type='image/png')
        r = self.c.post(f'/materiales/presentaciones/{q.pk}/pptx/', {f'icono_{esc["id"]}__{esc["elementos"][-1]["id"]}': archivo})
        self.assertEqual(r.status_code, 200)
        from pptx import Presentation as PPT
        ultima = PPT(io.BytesIO(r.content)).slides[-1]
        self.assertTrue(any(s.shape_type == 13 for s in ultima.shapes))           # 13 = imagen
        # Otro docente no puede llevar mapas ajenos ni a presentaciones ajenas
        otro = Client(HTTP_HOST='localhost'); otro.force_login(self.otro)
        self.assertEqual(otro.post(f'/materiales/mappo/{m.pk}/a-presentacion/', {'presentacion': 'nueva'}).status_code, 404)


class MapaEnLosDocumentos(ColegioDePrueba):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.a.modulos_activos = list(cls.a.modulos_activos) + ['salon']
        cls.a.save(update_fields=['modulos_activos'])

    def post(self, c, datos):
        return c.post('/materiales/mappo/imagen/', json.dumps(datos), content_type='application/json')

    def test_insertar_y_editar_en_una_guia(self):
        profe = self.cliente(self.u_docente)
        j = self.post(profe, {'png': png(), 'mapa': MAPA}).json()
        self.assertTrue(j['ok'])
        img = Imagen.objects.get(pk=j['id'])
        self.assertEqual((img.propietario, img.ancho), (self.u_docente, 300))
        self.assertEqual(len(img.mapa['nodos']), 3)
        # Editar: la misma imagen
        j2 = self.post(profe, {'png': png(500, 300), 'mapa': dict(MAPA, nodos=MAPA['nodos'][:1], enlaces=[]), 'imagen': img.pk}).json()
        self.assertEqual(j2['id'], img.pk)
        img.refresh_from_db()
        self.assertEqual((len(img.mapa['nodos']), img.ancho), (1, 500))
        # Otro docente no la sobrescribe
        j3 = self.post(self.cliente(self.rectora), {'png': png(), 'mapa': MAPA, 'imagen': img.pk}).json()
        self.assertNotEqual(j3['id'], img.pk)
        # Rechaza lo que no sirve
        self.assertEqual(self.post(profe, {'png': 'data:image/gif;base64,AAAA', 'mapa': MAPA}).status_code, 400)
        self.assertEqual(self.post(profe, {'png': png(), 'mapa': {'nodos': []}}).status_code, 400)
        # En la guía: el botón «Mapa» y la imagen se reconoce como mapa (para «Editar mapa»)
        profe.post('/materiales/nuevo/', {'tipo': 'cuadernillo', 'titulo': 'Guía con mapa'})
        doc = Documento.objects.get()
        contenido = {'bloques': [{'id': 'm1', 'tipo': 'imagen', 'imagen': img.pk, 'ancho': 90, 'pie': ''}],
                     'opciones': dict(doc.contenido.get('opciones') or {}, portada=False)}
        profe.post(f'/materiales/{doc.pk}/guardar/', json.dumps({'titulo': doc.titulo, 'contenido': contenido}), content_type='application/json')
        r = profe.get(f'/materiales/{doc.pk}/')
        self.assertContains(r, 'data-ins="mapa"')
        self.assertContains(r, 'data-nuevo="mapa"')
        self.assertContains(r, 'materiales/mappo/editor.js')
        self.assertEqual(r.context['mapas'][img.pk]['nodos'][0]['texto'], 'Ecosistema')
        self.assertTrue(profe.get(f'/materiales/{doc.pk}/pdf/').content.startswith(b'%PDF'))
