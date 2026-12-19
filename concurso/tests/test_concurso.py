"""Concurso docente: quién entra, preguntas por ruta, progreso limpio, banco e importación."""
import io
import json

from django.contrib.auth.models import User
from django.test import TestCase

from concurso.banco import BASE, cargar_base, plantilla_excel
from concurso.models import RUTAS, Pregunta, ProgresoConcurso
from concurso.views import limpiar


class BaseDePreguntas(TestCase):
    def test_preguntas_base_bien_formadas(self):
        datos = json.loads(BASE.read_text(encoding='utf-8'))
        self.assertGreaterEqual(len(datos), 60)
        for p in datos:
            self.assertEqual(len(p['opciones']), 4, p['clave'])
            self.assertIn(p['correcta'], range(4))
            self.assertTrue(set(p['rutas']) <= set(RUTAS), p['clave'])
            for r in p['rutas']:
                self.assertIn(p['componente'], RUTAS[r]['componentes'], p['clave'])

    def test_la_migracion_las_cargo_y_no_se_duplican(self):
        n = Pregunta.objects.count()
        self.assertGreaterEqual(n, 60)
        self.assertEqual(cargar_base(), 0)
        self.assertEqual(Pregunta.objects.count(), n)


class Acceso(TestCase):
    def setUp(self):
        self.doc = User.objects.create_user('profe', password='x')

    def test_docente_entra_y_ve_las_rutas(self):
        self.client.force_login(self.doc)
        r = self.client.get('/concurso/')
        self.assertContains(r, 'Concurso docente')
        self.assertContains(r, 'Docente de matemáticas')
        self.assertNotContains(r, 'Banco de preguntas</a>')
        d = self.client.get('/concurso/preguntas/matematicas/').json()['preguntas']
        comps = {q['c'] for q in d}
        self.assertEqual(comps, {'basicas', 'lectura', 'pedagogica', 'disciplinar'})
        self.assertEqual(self.client.get('/concurso/preguntas/rector/').status_code, 404)

    def test_sin_sesion_va_al_login(self):
        self.assertEqual(self.client.get('/concurso/').status_code, 302)

    def test_estudiante_no_entra(self):
        from notas.models import Colegio, Estudiante
        col = Colegio.objects.create(nombre='Colegio Prueba', slug='prueba')
        u = User.objects.create_user('alumno', password='x')
        Estudiante.objects.create(colegio=col, user=u)
        self.client.force_login(u)
        self.assertEqual(self.client.get('/concurso/').status_code, 404)

    def test_banco_solo_superusuario(self):
        self.client.force_login(self.doc)
        self.assertEqual(self.client.get('/concurso/banco/').status_code, 404)
        jefe = User.objects.create_superuser('jefe', password='x')
        self.client.force_login(jefe)
        self.assertContains(self.client.get('/concurso/banco/'), 'Banco de preguntas del concurso')


class Progreso(TestCase):
    def test_limpiar(self):
        d = limpiar({'p': {'5': {'c': 9, 'n': '2026-12-20', 'a': 50, 'i': 3}, 'x': {'c': 1}, '7': 'mal'},
                     'sim': [{'f': '2026-12-19', 'r': 'matematicas', 'n': 40, 'a': 99, 's': 1800, 'comp': {'disciplinar': [9, 5], 'otro': [1, 1]}},
                             {'r': 'hacker'}],
                     'dias': {'2026-12-19': 12, 'nada': 3}, 'ruta': 'coordinador', 'extra': 1})
        self.assertEqual(d['p'], {'5': {'c': 5, 'n': '2026-12-20', 'a': 3, 'i': 3}})
        self.assertEqual(d['sim'], [{'f': '2026-12-19', 'r': 'matematicas', 'n': 40, 'a': 40, 's': 1800, 'comp': {'disciplinar': [5, 5]}}])
        self.assertEqual(d['dias'], {'2026-12-19': 12})
        self.assertEqual(d['ruta'], 'coordinador')
        self.assertEqual(limpiar('basura')['p'], {})

    def test_guardar(self):
        u = User.objects.create_user('profe2', password='x')
        self.client.force_login(u)
        r = self.client.post('/concurso/guardar/', json.dumps({'p': {'1': {'c': 1, 'n': '2026-12-21', 'a': 1, 'i': 1}}}), content_type='application/json')
        self.assertTrue(r.json()['ok'])
        self.assertEqual(ProgresoConcurso.objects.get(usuario=u).datos['p']['1']['a'], 1)


class Banco(TestCase):
    def setUp(self):
        self.jefe = User.objects.create_superuser('jefe', password='x')
        self.client.force_login(self.jefe)

    def test_crear_y_editar(self):
        datos = {'rutas': ['coordinador'], 'componente': 'gestion', 'tema': 'Prueba', 'contexto': '', 'enunciado': '¿Pregunta nueva?',
                 'opcion_a': 'a', 'opcion_b': 'b', 'opcion_c': 'c', 'opcion_d': 'd', 'correcta': 'C', 'dificultad': '1',
                 'activa': '1', 'explicacion': 'Porque sí.', 'accion': 'guardar'}
        self.assertEqual(self.client.post('/concurso/banco/nueva/', datos).status_code, 302)
        p = Pregunta.objects.get(enunciado='¿Pregunta nueva?')
        self.assertEqual((p.rutas, p.correcta, p.dificultad), ('coordinador', 'C', 1))
        datos['opcion_d'] = ''
        r = self.client.post(f'/concurso/banco/{p.pk}/', datos)
        self.assertContains(r, 'Revise')

    def test_importar_plantilla(self):
        from openpyxl import load_workbook
        wb = load_workbook(io.BytesIO(plantilla_excel()))
        ws = wb['Preguntas']
        ws.append(['coordinador matematicas', 'Competencias básicas: lectura crítica', 'Tema', '', '¿Otra?', '1', '2', '3', '4', 'd', '', 3])
        ws.append(['matematicas', 'nada', '', '', '¿Mala?', '1', '2', '3', '4', 'A', '', 1])
        salida = io.BytesIO()
        wb.save(salida)
        salida.seek(0)
        salida.name = 'preguntas.xlsx'
        r = self.client.post('/concurso/banco/importar/', {'archivo': salida}, follow=True)
        self.assertContains(r, '2 pregunta(s) agregadas')
        self.assertContains(r, 'Fila 4')
        p = Pregunta.objects.get(enunciado='¿Otra?')
        self.assertEqual((p.componente, p.correcta, p.rutas), ('lectura', 'D', 'coordinador matematicas'))
