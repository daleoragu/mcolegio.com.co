"""Entrenador de ajedrez: página, progreso guardado y limpio, y menú."""
import json
from pathlib import Path

from django.contrib.auth.models import User
from django.test import Client, SimpleTestCase, TestCase

from ajedrez.models import ProgresoAjedrez
from ajedrez.views import limpiar

ESTATICOS = Path(__file__).resolve().parent.parent / 'static' / 'ajedrez'


class Limpiar(SimpleTestCase):
    def test_solo_lo_valido(self):
        d = limpiar({'lineas': {'italiana': {'caja': 99, 'proxima': '2026-12-20xyz', 'aciertos': '3', 'intentos': -5},
                                '<script>': {'caja': 1}, 'mala': 'x'},
                     'ejercicios': {'e1': {'resuelto': 1, 'intentos': 2, 'fecha': 'nada'}}, 'otro': 1})
        self.assertEqual(d['lineas'], {'italiana': {'caja': 5, 'proxima': '2026-12-20', 'aciertos': 3, 'intentos': 0}})
        self.assertEqual(d['ejercicios'], {'e1': {'resuelto': True, 'intentos': 2, 'fecha': None}})
        self.assertEqual(limpiar('basura'), {'lineas': {}, 'ejercicios': {}, 'plan': {}})
        self.assertEqual(limpiar({'plan': {'p1': '2026-12-13', 'p2': 'no', '<x>': '2026-12-13'}})['plan'], {'p1': '2026-12-13'})

    def test_archivos_y_licencia(self):
        rep = (ESTATICOS / 'repertorio.js').read_text()
        for id_ in ('italiana', 'siciliana', 'india_rey', 'contra_pastor'):
            self.assertIn(f"id: '{id_}'", rep)
        self.assertIn('export {', (ESTATICOS / 'chess.js').read_text())
        plan = (ESTATICOS / 'plan.js').read_text()
        for n in range(1, 25):
            self.assertIn(f"id: 'p{n}'", plan)
        self.assertTrue((ESTATICOS / 'LICENCIA-chess.js.txt').exists())


class Entrenador(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.u = User.objects.create_user('estudiante', password='x')

    def setUp(self):
        self.c = Client(HTTP_HOST='localhost')
        self.c.force_login(self.u)

    def test_pagina_y_progreso(self):
        r = self.c.get('/ajedrez/')
        self.assertContains(r, 'Entrenador de ajedrez')
        self.assertContains(r, 'ajedrez/entrenador.js')
        self.assertContains(r, 'id="aj-tablero"')
        self.assertContains(r, 'ajedrez/plan.js')
        self.assertContains(r, 'Plan de entrenamiento')
        datos = {'lineas': {'escandinava': {'caja': 1, 'proxima': '2026-12-13', 'aciertos': 1, 'intentos': 1}},
                 'ejercicios': {'e8': {'resuelto': True, 'intentos': 1, 'fecha': '2026-12-12'}}, 'plan': {'p1': '2026-12-13'}}
        r = self.c.post('/ajedrez/guardar/', json.dumps(datos), content_type='application/json')
        self.assertTrue(r.json()['ok'])
        self.assertEqual(ProgresoAjedrez.objects.get(usuario=self.u).datos, datos)
        r = self.c.get('/ajedrez/')
        self.assertContains(r, '"escandinava"')                      # vuelve a la página
        self.assertEqual(self.c.post('/ajedrez/guardar/', 'no es json', content_type='application/json').status_code, 400)

    def test_sin_sesion_no(self):
        anonimo = Client(HTTP_HOST='localhost')
        self.assertEqual(anonimo.get('/ajedrez/').status_code, 302)
        self.assertEqual(anonimo.post('/ajedrez/guardar/', '{}', content_type='application/json').status_code, 302)
