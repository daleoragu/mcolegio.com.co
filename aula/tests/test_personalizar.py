"""Personalizar la clase: color, grado y área; y los bancos por grado de los juegos."""
from django.contrib.auth.models import User
from django.test import Client, TestCase

from aula import bancos_grado, bancos_juegos, temas
from aula.models import Aula, PreguntaBanco
from salon_digital.models import Cuenta, Grupo


class BancosPorGrado(TestCase):

    def test_todos_los_bancos_bien_formados(self):
        for g in range(-2, 12):
            for area in bancos_grado.areas_de(g):
                clave = f'g{g}-{area}'
                self.assertTrue(bancos_juegos.nombre(clave))
                lista = bancos_juegos.preguntas(clave, 40)
                self.assertGreaterEqual(len(lista), 12, clave)
                self.assertEqual(len({p['texto'] for p in lista}), len(lista), clave)
                for p in lista + bancos_grado.fijas(g, area):
                    textos = [o['texto'] for o in p['opciones']]
                    self.assertEqual(sum(1 for o in p['opciones'] if o['correcta']), 1, p)
                    self.assertTrue(2 <= len(textos) <= 4, p)
                    self.assertEqual(len(set(textos)), len(textos), p)
        for mala in ('g12-matematicas', 'g7-otra', 'g0-sociales', 'g', 'profe'):
            self.assertIsNone(bancos_juegos.nombre(mala))

    def test_reconoce_el_grado_y_el_area(self):
        for nombre, g in {'7-01': 7, '1104': 11, '601': 6, 'Séptimo B': 7, 'Demo 7°': 7, '9.º B': 9, 'Transición A': 0,
                          '10': 10, 'Club de ajedrez': None, 'Curso 2026': None}.items():
            self.assertEqual(temas.grado_de_nombre(nombre), g, nombre)
        for nombre, a in {'Física': 'naturales', 'Educación Física': '', 'Ciencias Sociales': 'sociales', 'Lengua Castellana': 'lenguaje'}.items():
            self.assertEqual(temas.area_de_nombre(nombre), a, nombre)


class PersonalizarClase(TestCase):

    def setUp(self):
        self.u = User.objects.create_user('ana', password='x')
        Cuenta.objects.create(usuario=self.u, slug='ana', nombre_publico='Prof. Ana', estado='verificada', plan='ilimitado')
        self.c = Client(HTTP_HOST='localhost')
        self.c.force_login(self.u)
        self.c.post('/salon_digital/grupos/nuevo/', {'nombre': '7-01', 'activo': 'on', 'grado': '', 'area': 'naturales'})
        self.g = Grupo.objects.get()
        self.aula = Aula.objects.get(grupo=self.g)
        self.base = f'/aula/{self.aula.pk}'

    def test_el_grupo_nuevo_sabe_su_grado_y_area(self):
        self.assertEqual((self.aula.grado, self.aula.grado_clase, self.aula.area), (None, 7, 'naturales'))
        r = self.c.get(f'{self.base}/gamificacion/')
        self.assertEqual(r.context['primer_banco'], 'g7-naturales')
        self.assertIn('olimpiada7', r.context['bancos'])
        self.assertNotIn('olimpiada11', r.context['bancos'])
        # Al editar el grupo se puede fijar otro grado
        self.c.post(f'/salon_digital/grupos/{self.g.pk}/editar/', {'nombre': '7-01', 'activo': 'on', 'grado': '9', 'area': ''})
        self.aula.refresh_from_db()
        self.assertEqual((self.aula.grado_clase, self.aula.area), (9, ''))

    def test_color_nivel_y_preguntas_del_docente(self):
        PreguntaBanco.objects.create(propietario=self.u, tema='Célula', grado=6, texto='¿Dónde está el ADN?',
                                     opciones=[{'texto': 'Núcleo', 'correcta': True}, {'texto': 'Pared', 'correcta': False}])
        self.assertEqual(self.c.get(f'{self.base}/personalizar/').status_code, 200)
        self.assertEqual(self.c.get(f'{self.base}/gamificacion/practica/laberinto/profe/').status_code, 404)
        self.c.post(f'{self.base}/personalizar/', {'color': '#b91c1c', 'grado': '6', 'area': 'naturales', 'usar_mi_banco': 'on', 'portada': '../x'})
        self.aula.refresh_from_db()
        self.assertEqual((self.aula.tema['color'], self.aula.portada, self.aula.grado_clase), ('#b91c1c', '', 6))
        self.assertContains(self.c.get('/aula/'), 'background-color:#b91c1c')
        r = self.c.get(f'{self.base}/gamificacion/practica/laberinto/profe/')
        self.assertEqual([p['texto'] for p in r.context['preguntas']], ['¿Dónde está el ADN?'])
        self.assertEqual(self.c.get(f'{self.base}/gamificacion/practica/tanques/g6-naturales/').status_code, 200)
        self.c.post(f'{self.base}/personalizar/', {'color': 'red;x', 'grado': '40', 'area': 'x'})
        self.aula.refresh_from_db()
        self.assertEqual((self.aula.color, self.aula.grado, self.aula.area, self.aula.usar_mi_banco), ('', None, '', False))

    def test_solo_el_docente_y_editor_trae_bancos(self):
        self.assertNotEqual(Client(HTTP_HOST='localhost').get(f'{self.base}/personalizar/').status_code, 200)
        r = self.c.get('/aula/banco/json/').json()
        self.assertEqual(len(r['mcolegio']), 14)
        r = self.c.get('/aula/banco/json/?tema=mcolegio:g7-naturales&q=ox%C3%ADgeno').json()
        self.assertTrue(r['preguntas'])
        self.assertTrue(all('ox' in str(p).lower() for p in r['preguntas']))
