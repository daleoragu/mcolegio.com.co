"""Entrenador de ajedrez: página, progreso guardado y limpio, y menú."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from unittest import skipUnless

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
        vacio = limpiar('basura')
        self.assertEqual({k: vacio[k] for k in ('lineas', 'ejercicios', 'plan', 'propios')}, {'lineas': {}, 'ejercicios': {}, 'plan': {}, 'propios': []})
        self.assertEqual(vacio['tactica']['rating'], 1200)
        self.assertEqual(vacio['juego']['cuenta'], {})
        self.assertEqual(limpiar({'plan': {'p1': '2026-12-13', 'p2': 'no', '<x>': '2026-12-13'}})['plan'], {'p1': '2026-12-13'})

    def test_reto_guarda_solo_lo_valido(self):
        reto = {'modo': 'reto', 'ini': '2027-01-01', 'dias': {'1': {'h': [2, 0, 0], 'b': [0, 3, 5], 'r': 2, 'ok': True, 'f': '2027-01-01'}, '2': {'h': [], 'b': [], 'r': None, 'ok': False}},
                'auto': {'1': [1, 2, 3, 3, 3]}, 'rep': {'b': 'italiana', 'e4': 'caro_kann'}}
        limpio = limpiar({'reto': reto})['reto']
        self.assertEqual(limpio['dias']['1'], {'h': [0, 2], 'b': [0, 3, 5], 'r': 2, 'ok': True, 'f': '2027-01-01'})
        self.assertEqual(limpio['dias']['2'], {'h': [], 'b': [], 'r': None, 'ok': False})
        self.assertEqual((limpio['modo'], limpio['ini'], limpio['auto'], limpio['rep']), ('reto', '2027-01-01', {'1': [1, 2, 3, 3, 3]}, {'b': 'italiana', 'e4': 'caro_kann'}))
        self.assertEqual(limpiar(limpiar({'reto': reto}))['reto'], limpio)          # lo guardado vuelve igual
        malo = limpiar({'reto': {'modo': '<b>', 'ini': 'ayer', 'dias': {'45': {}, 'x': {}, '3': 'no', '4': {'h': 'no', 'f': 'hoy'}}, 'auto': {'9': [1], '2': 'no'}, 'rep': {'b': '<script>', 'z': 'x'}}})['reto']
        self.assertEqual(malo, {'modo': '', 'ini': None, 'dias': {'4': {'h': [], 'b': [], 'r': None, 'ok': False}}, 'auto': {}, 'rep': {}})
        self.assertEqual(limpiar({'reto': ['no']})['reto']['dias'], {})

    def test_respuestas_de_las_tareas(self):
        r = limpiar({'respuestas': {'p1_t1': {'texto': '  e4, d5 y Cf3 ', 'fecha': '2026-12-13'}, 'p1_t2': {'texto': '   '},
                                    '<b>': {'texto': 'x'}, 'p2_t1': {'texto': 'a' * 5000, 'fecha': 'mal'}}})['respuestas']
        self.assertEqual(r['p1_t1'], {'texto': 'e4, d5 y Cf3', 'fecha': '2026-12-13'})
        self.assertNotIn('p1_t2', r); self.assertNotIn('<b>', r)
        self.assertEqual(len(r['p2_t1']['texto']), 2000); self.assertIsNone(r['p2_t1']['fecha'])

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
        self.assertEqual(len(limpiar({'propios': [dict(bien[2], id=f'mp_{k}') for k in range(1700)]})['propios']), 1500)
        # Ramas de un repertorio con variantes
        rama = limpiar({'propios': [dict(bien[0], id='mp_r1', grupo='Mi <siciliana>' + 'x' * 80, rama='2...Nc6 3.d4')]})['propios'][0]
        self.assertEqual((rama['grupo'][:12], len(rama['grupo']), rama['rama']), ('Mi siciliana', 60, '2...Nc6 3.d4'))
        self.assertNotIn('grupo', limpiar({'propios': [dict(bien[1], grupo='x')]})['propios'][0])

    def test_partidas_jugadas_tactica_y_cuenta(self):
        partida = {'id': 'mp_j1', 'tipo': 'partida', 'titulo': 'vs rival77', 'lado': 'b', 'jugadas': [['e4', ''], ['e5', '']],
                   'origen': 'chesscom', 'fecha': '2026-12-10', 'rival': '<b>rival77</b>', 'elo_rival': '1310', 'mi_elo': 1290,
                   'resultado': 'gane', 'ritmo': 'rápida', 'url': 'https://www.chess.com/game/live/111', 'precision': 91.234,
                   'errores': [1, 0, 2], 'raro': 'x'}
        error = {'id': 'mp_e1', 'tipo': 'ejercicio', 'tema': 'errores', 'de': 'mp_j1', 'fen': '6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1', 'sol': ['Rd8#']}
        malo = dict(partida, id='mp_j2', url='javascript:alert(1)', origen='otro', resultado='x', precision='a')
        d = limpiar({'propios': [partida, error, malo],
                     'tactica': {'rating': 99999, 'rd': 10, 'historia': [['2026-12-13', 1350], ['mal', 1]], 'temas': {'fork': [3, 5], '<x>': [1, 1]},
                                 'recientes': ['abc12', '<script>'], 'racha': 4},
                     'juego': {'nivel': 1550, 'color': 'b', 'cuenta': {'sitio': 'chesscom', 'usuario': 'Mi_Usuario'},
                               'historial': [['2026-12-13', 1550, 'gane'], ['2026-12-13', 1550, 'trampa']]}})
        p, e, m = d['propios']
        self.assertEqual((p['origen'], p['rival'], p['elo_rival'], p['resultado'], p['precision'], p['errores']), ('chesscom', 'brival77/b', 1310, 'gane', 91.2, [1, 0, 2]))
        self.assertEqual(p['url'], 'https://www.chess.com/game/live/111')
        self.assertNotIn('raro', p)
        self.assertEqual((e['tema'], e['de']), ('errores', 'mp_j1'))
        self.assertNotIn('url', m); self.assertNotIn('origen', m); self.assertNotIn('resultado', m); self.assertNotIn('precision', m)
        t = d['tactica']
        self.assertEqual((t['rating'], t['rd'], t['historia'], t['temas'], t['recientes'], t['racha']), (3500, 40, [['2026-12-13', 1350]], {'fork': [3, 5]}, ['abc12'], 4))
        j = d['juego']
        self.assertEqual((j['nivel'], j['color'], j['cuenta'], j['historial']), (1550, 'b', {'sitio': 'chesscom', 'usuario': 'Mi_Usuario'}, [['2026-12-13', 1550, 'gane']]))
        self.assertEqual(limpiar({'juego': {'cuenta': {'sitio': 'chesscom', 'usuario': 'a b/../x'}}})['juego']['cuenta'], {})
        self.assertNotIn('elo', j)
        j = limpiar({'juego': {'elo': '99999', 'partidas_elo': -3, 'adaptar': True}})['juego']
        self.assertEqual((j['elo'], j['partidas_elo'], j['adaptar']), (3200, 0, True))
        self.assertFalse(limpiar({'juego': {'adaptar': 'si'}})['juego']['adaptar'])
        est = limpiar({'juego': {'estilo': {'casillas': 'propio', 'claro': '#ffeecc', 'oscuro': 'red', 'piezas': 'animales', 'coords': False}}})['juego']['estilo']
        self.assertEqual(est, {'casillas': 'verde', 'piezas': 'animales', 'coords': False, 'destinos': True, 'sonido': True,
                               'sonido_jaque': True, 'sonido_entreno': True, 'sonido_juego': 'madera', 'volumen': 70, 'silencio': False,
                               'voz': False, 'entrenador': 'ana', 'voz_nombre': '', 'voz_vel': 100, 'voz_jugadas': False,
                               'ultima': True, 'celebrar': True})
        vis = limpiar({'juego': {'estilo': {'ultima': False, 'celebrar': 'no'}, 'ayuda_avisos': False}})['juego']
        self.assertEqual((vis['estilo']['ultima'], vis['estilo']['celebrar'], vis['ayuda_avisos']), (False, True, False))
        vz = limpiar({'juego': {'estilo': {'voz': True, 'entrenador': 'hacker', 'voz_nombre': '<b>Sabina</b>' * 30, 'voz_vel': 999}}})['juego']['estilo']
        self.assertEqual((vz['voz'], vz['entrenador'], vz['voz_vel'], len(vz['voz_nombre']) <= 100), (True, 'ana', 160, True))
        son = limpiar({'juego': {'estilo': {'sonido': False, 'sonido_juego': 'electronico', 'volumen': '250', 'silencio': 'si'}}})['juego']['estilo']
        self.assertEqual((son['sonido'], son['sonido_juego'], son['volumen'], son['silencio']), (False, 'electronico', 100, False))
        self.assertEqual(limpiar({'juego': {'estilo': {'sonido_juego': '<x>', 'silencio': True}}})['juego']['estilo']['sonido_juego'], 'madera')
        est2 = limpiar({'juego': {'estilo': {'casillas': 'caoba', 'piezas': 'merida'}}})['juego']['estilo']
        self.assertEqual((est2['casillas'], est2['piezas']), ('caoba', 'merida'))
        self.assertEqual(limpiar({'juego': {'estilo': {'piezas': 'chessnut'}}})['juego']['estilo']['piezas'], 'chessnut')
        est = limpiar({'juego': {'estilo': {'casillas': 'propio', 'claro': '#ffeecc', 'oscuro': '#336699', 'piezas': '../x'}}})['juego']['estilo']
        self.assertEqual((est['casillas'], est['oscuro'], est['piezas']), ('propio', '#336699', 'clasicas'))
        act = limpiar({'actividad': {'dias': {'2026-12-13': {'t': '15', 'l': 2, 'x': 9, 'a': -1}, 'malo': {'t': 1}, '2026-12-12': 'x'},
                                     'metas': {'t': 100, 'j': '3', 'z': 1, 'l': 99999}}})['actividad']
        self.assertEqual(act, {'dias': {'2026-12-13': {'t': 15, 'l': 2}}, 'metas': {'t': 100, 'j': 3, 'l': 2000}})
        self.assertEqual(len(limpiar({'actividad': {'dias': {f'2026-{m:02d}-{d:02d}': {'t': 1} for m in range(1, 13) for d in range(1, 28)}}})['actividad']['dias']), 120)

    @skipUnless(shutil.which('node'), 'Necesita node para revisar las jugadas')
    def test_reloj_clases_y_entrenamientos(self):
        base = {'id': 'mp_r1', 'tipo': 'partida', 'titulo': 'x', 'lado': 'w', 'jugadas': [['e4', ''], ['e5', ''], ['Nf3', '']], 'origen': 'lichess'}
        p = limpiar({'propios': [dict(base, relojes=[599, 'x', 99999, 5, 7], inc=9999, clases='mb?g<script>')]})['propios'][0]
        self.assertEqual((p['relojes'], p['inc']), ([599, -1, 36000], 600))
        self.assertNotIn('clases', p)
        p = limpiar({'propios': [dict(base, relojes=['a', None], clases='mbgoooo')]})['propios'][0]
        self.assertNotIn('relojes', p)
        self.assertEqual(p['clases'], 'mbg')
        self.assertEqual(limpiar({'propios': [dict(base, motivos='tcmrx')]})['propios'][0]['motivos'], 'tcmrx')
        self.assertNotIn('motivos', limpiar({'propios': [dict(base, motivos='t<z>')]})['propios'][0])
        self.assertEqual(limpiar({'propios': [dict(base, brillantes=3)]})['propios'][0]['brillantes'], 3)
        self.assertNotIn('brillantes', limpiar({'propios': [dict(base, brillantes=True)]})['propios'][0])
        err = {'id': 'mp_e9', 'tipo': 'ejercicio', 'tema': 'errores', 'fen': '6k1/5ppp/8/8/8/8/5PPP/3R2K1 w - - 0 1', 'sol': ['Rd8#']}
        self.assertEqual(limpiar({'propios': [dict(err, motivo='r')]})['propios'][0]['motivo'], 'r')
        self.assertNotIn('motivo', limpiar({'propios': [dict(err, motivo='rr')]})['propios'][0])
        self.assertEqual(limpiar({'juego': {'logros': ['ini', 'racha7', '<b>', 5]}})['juego']['logros'], ['ini', 'racha7'])
        j = limpiar({'juego': {'ayuda_libro': False, 'ayuda_eval': 'si', 'finales': {'dama': [3, 2, 9], '<x>': [1, 1, 1], 'torre': [1, 2]},
                               'ventaja': [5, '2', -1], 'adivina': [1, 2]}})['juego']
        self.assertFalse(j['ayuda_libro']); self.assertNotIn('ayuda_eval', j)
        self.assertEqual(j['finales'], {'dama': [3, 2, 9]})
        self.assertEqual(j['ventaja'], [5, 2, 0]); self.assertNotIn('adivina', j)
        e = limpiar({'ejercicios': {'mp_e1': {'resuelto': True, 'intentos': 2, 'caja': 3, 'proxima': '2026-12-20'}, 'mp_e2': {'resuelto': False, 'intentos': 1}}})['ejercicios']
        self.assertEqual((e['mp_e1']['caja'], e['mp_e1']['proxima']), (3, '2026-12-20'))
        self.assertNotIn('caja', e['mp_e2'])

    def test_jugadas_del_repertorio_son_legales(self):
        with tempfile.TemporaryDirectory() as d:
            chess = Path(d) / 'chess.mjs'
            shutil.copy(ESTATICOS / 'chess.js', chess)
            r = subprocess.run(['node', str(Path(__file__).parent / 'revisar_repertorio.mjs'), str(chess), str(ESTATICOS / 'repertorio.js'),
                                str(ESTATICOS / 'variantes.js')], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        datos = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertGreaterEqual(datos['variantes'], 30)
        self.assertGreaterEqual(datos['ejercicios'], 29)

    def test_reto_de_30_dias(self):
        """Posiciones, soluciones, preguntas y prácticas del reto (con chess.js, si hay node)."""
        if not shutil.which('node'):
            self.skipTest('sin node')
        with tempfile.TemporaryDirectory() as tmp:
            chess = Path(tmp) / 'chess.mjs'
            shutil.copy(ESTATICOS / 'chess.js', chess)
            r = subprocess.run(['node', str(Path(__file__).parent / 'revisar_plan30.mjs'), str(chess), *(str(ESTATICOS / f) for f in
                                ('entrenador.js', 'plan30.js', 'repertorio.js', 'variantes.js'))], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('"dias":30', r.stdout)

    def test_archivos_y_licencia(self):
        for e in ('madera', 'caricatura', 'plano', 'marmol', 'animales'):
            for c in 'wb':
                for t in 'kqrbnp':
                    self.assertTrue((ESTATICOS / 'piezas' / e / f'{c}{t}.webp').exists(), (e, c, t))
        rep = (ESTATICOS / 'repertorio.js').read_text()
        for id_ in ('italiana', 'siciliana', 'india_rey', 'contra_pastor'):
            self.assertIn(f"id: '{id_}'", rep)
        var = (ESTATICOS / 'variantes.js').read_text()
        for id_ in ('italiana_dos_caballos', 'espanola_marshall', 'siciliana_alapin', 'trampa_legal', 't1'):
            self.assertIn(f"'{id_}'", var)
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
        # Táctica: 24 archivos (400-2799) con problemas de Lichess (CC0)
        tactica = ESTATICOS / 'tactica'
        for b in range(4, 28):
            filas = json.loads((tactica / f'r{b:02d}.json').read_text())
            self.assertGreater(len(filas), 1000)
            pid, fen, jugadas, dificultad, temas = filas[0]
            self.assertTrue(b * 100 <= dificultad < b * 100 + 100)
            self.assertEqual(len(fen.split(' ')), 6)
        self.assertIn('CC0', (tactica / 'LEEME-tactica.txt').read_text())
        # Base de maestros: árbol de aperturas, nombres, posiciones, lotes de partidas y clásicas con su licencia
        ma = ESTATICOS / 'maestros'
        arbol = json.loads((ma / 'arbol.json').read_text())
        self.assertGreater(len(arbol['nodos']), 20000)
        self.assertGreater(arbol['total'], 30000)
        lotes = sorted(ma.glob('p*.json'))
        self.assertEqual(len(lotes), -(-arbol['mostradas'] // arbol['lote']))
        fila = json.loads(lotes[0].read_text())[0]
        self.assertEqual(len(fila), 10)
        self.assertEqual((ma / 'estructuras.bin').stat().st_size % 19, 0)
        self.assertGreater(len(json.loads((ma / 'nombres.json').read_text())), 3000)
        clasicas = json.loads((ma / 'clasicas.json').read_text())
        self.assertIn('opera', [c['id'] for c in clasicas])
        leeme = (ma / 'LEEME-maestros.txt').read_text()
        self.assertIn('CC BY-SA 4.0', leeme)
        self.assertIn('CC0', leeme)
        self.assertIn('export const Maestros', (ESTATICOS / 'maestros.js').read_text())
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
        self.assertContains(r, 'ajedrez/plan30.js')
        self.assertContains(r, 'Reto de 30 días')
        self.assertContains(r, 'Plan de entrenamiento')
        self.assertContains(r, 'id="aj-p-subir"')
        self.assertContains(r, 'ajedrez/lector.js')
        self.assertContains(r, 'id="aj-p-analizar"')
        self.assertContains(r, 'ajedrez/motor/stockfish.wasm')
        self.assertContains(r, 'id="aj-completa"')
        self.assertContains(r, 'id="aj-p-jugar"')
        self.assertContains(r, 'id="aj-cu-traer"')
        self.assertContains(r, 'id="aj-p-tactica"')
        self.assertContains(r, 'ajedrez/tactica/r12.json')
        self.assertContains(r, 'data-ia="/materiales/ia/ajedrez/"')
        self.assertContains(r, 'ajedrez/maestros/arbol.json')
        self.assertContains(r, 'ajedrez/maestros/p000.json')
        self.assertContains(r, 'id="aj-maestros"')
        datos = {'lineas': {'escandinava': {'caja': 1, 'proxima': '2026-12-13', 'aciertos': 1, 'intentos': 1}},
                 'ejercicios': {'e8': {'resuelto': True, 'intentos': 1, 'fecha': '2026-12-12'}}, 'plan': {'p1': '2026-12-13'}, 'propios': []}
        r = self.c.post('/ajedrez/guardar/', json.dumps(datos), content_type='application/json')
        self.assertTrue(r.json()['ok'])
        guardado = ProgresoAjedrez.objects.get(usuario=self.u).datos
        self.assertEqual({k: guardado[k] for k in datos}, datos)
        self.assertIn('tactica', guardado)
        r = self.c.get('/ajedrez/')
        self.assertContains(r, '"escandinava"')                      # vuelve a la página
        self.assertEqual(self.c.post('/ajedrez/guardar/', 'no es json', content_type='application/json').status_code, 400)

    def test_sin_sesion_no(self):
        anonimo = Client(HTTP_HOST='localhost')
        self.assertEqual(anonimo.get('/ajedrez/').status_code, 302)
        self.assertEqual(anonimo.post('/ajedrez/guardar/', '{}', content_type='application/json').status_code, 302)
