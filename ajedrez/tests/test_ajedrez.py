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
        self.assertEqual(limpiar('basura'), {'lineas': {}, 'ejercicios': {}, 'plan': {}, 'propios': []})
        self.assertEqual(limpiar({'plan': {'p1': '2026-12-13', 'p2': 'no', '<x>': '2026-12-13'}})['plan'], {'p1': '2026-12-13'})

    def test_propios(self):
        bien = [
            {'id': 'mp_a1', 'tipo': 'partida', 'titulo': 'Ana – Luis', 'lado': 'b', 'fen': '',
             'jugadas': [['e4', 'Al centro'], ['e5', ''], ['<b>', 'x']], 'nota': 'Partida de clase'},
            {'id': 'mp_a2', 'tipo': 'ejercicio', 'titulo': 'Pasillo', 'fen': '6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1',
             'sol': ['Rd8#'], 'mate': 1},
            {'id': 'mp_a3', 'tipo': 'posicion', 'fen': '4k3/8/8/8/8/8/4P3/4K3 w - - 0 1'},
        ]
        malos = [
            {'id': 'mp_a1', 'tipo': 'partida', 'jugadas': [['d4', '']]},            # id repetido
            {'id': 'mp_b1', 'tipo': 'ejercicio', 'fen': '6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1'},   # sin solución
            {'id': 'mp_b2', 'tipo': 'posicion', 'fen': '<script>alert(1)</script>'},
            {'id': 'mp_b3', 'tipo': 'otro', 'fen': '4k3/8/8/8/8/8/4P3/4K3 w - - 0 1'},
            {'id': 'MP B4', 'tipo': 'posicion', 'fen': '4k3/8/8/8/8/8/4P3/4K3 w - - 0 1'},
            {'id': 'mp_b5', 'tipo': 'partida', 'jugadas': [['<img>', '']]},
            'nada',
        ]
        d = limpiar({'propios': bien + malos})['propios']
        self.assertEqual([p['id'] for p in d], ['mp_a1', 'mp_a2', 'mp_a3'])
        self.assertEqual(d[0]['jugadas'], [['e4', 'Al centro'], ['e5', '']])
        self.assertEqual(d[0]['lado'], 'b')
        self.assertEqual(d[1]['sol'], ['Rd8#'])
        self.assertTrue(d[1]['mate'])
        self.assertEqual(d[2]['titulo'], 'Sin título')
        self.assertEqual(len(limpiar({'propios': [dict(bien[2], id=f'mp_{k}') for k in range(400)]})['propios']), 300)

    def test_archivos_y_licencia(self):
        rep = (ESTATICOS / 'repertorio.js').read_text()
        for id_ in ('italiana', 'siciliana', 'india_rey', 'contra_pastor'):
            self.assertIn(f"id: '{id_}'", rep)
        self.assertIn('export {', (ESTATICOS / 'chess.js').read_text())
        plan = (ESTATICOS / 'plan.js').read_text()
        for n in range(1, 25):
            self.assertIn(f"id: 'p{n}'", plan)
        self.assertTrue((ESTATICOS / 'LICENCIA-chess.js.txt').exists())
        lector = (ESTATICOS / 'lector.js').read_text()
        self.assertIn('LECTOR_AJEDREZ', lector)
        self.assertIn('buscarMate', lector)
        # Motor de análisis (Stockfish, GPL v3) con su licencia y el código que lo usa
        motor = ESTATICOS / 'motor'
        self.assertGreater((motor / 'stockfish.wasm').stat().st_size, 1_000_000)
        self.assertIn('Stockfish', (motor / 'stockfish.js').read_text()[:600])
        self.assertIn('GNU GENERAL PUBLIC LICENSE', (motor / 'LICENCIA-stockfish.txt').read_text())
        analisis = (ESTATICOS / 'analisis.js').read_text()
        for x in ('class Motor', 'export function clasificar', "grave: {nombre: 'Error grave'", 'imprecision'):
            self.assertIn(x, analisis)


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
        self.assertContains(r, 'id="aj-p-subir"')
        self.assertContains(r, 'ajedrez/lector.js')
        self.assertContains(r, 'id="aj-p-analizar"')
        self.assertContains(r, 'ajedrez/motor/stockfish.wasm')
        self.assertContains(r, 'id="aj-completa"')
        self.assertContains(r, 'data-ia="/materiales/ia/ajedrez/"')
        datos = {'lineas': {'escandinava': {'caja': 1, 'proxima': '2026-12-13', 'aciertos': 1, 'intentos': 1}},
                 'ejercicios': {'e8': {'resuelto': True, 'intentos': 1, 'fecha': '2026-12-12'}}, 'plan': {'p1': '2026-12-13'}, 'propios': []}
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
