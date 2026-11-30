"""Horas difíciles (la última de cada día): que les toquen parejo a todos los docentes."""
from django.test import SimpleTestCase

from . import nucleo
from .motor import Estado


class HorasDificiles(SimpleTestCase):
    def _datos(self):
        from .test_motor import datos
        return datos()

    def test_son_la_ultima_hora_de_cada_dia(self):
        D = self._datos()
        cond = nucleo.condiciones_vacias()
        dif = nucleo.horas_dificiles(D, cond)
        self.assertTrue(dif)
        for jid, j in D.jornadas.items():
            ultima = [f for f in D.franjas_de(jid) if not f['descanso']][-1]['id']
            for dia in j['dias']:
                self.assertIn((dia, ultima), dif)
        cond['pesos'] = {'dificiles': 0}
        self.assertEqual(nucleo.horas_dificiles(D, cond), set())

    def test_cuesta_mas_tenerlas_todas_uno_solo(self):
        D = self._datos()
        cond = nucleo.condiciones_vacias()
        p = nucleo.armar(D, cond)
        self.assertTrue(p.dificiles)
        est = Estado(p)
        for u in p.unidades:
            est.u[u['id']] = u
        dias = sorted({d for d, _ in p.dificiles})
        ultima = {d: f for d, f in p.dificiles}
        docs = sorted({u['partes'][0]['docente'] for u in p.unidades})
        self.assertGreaterEqual(len(docs), 2)
        a = [u for u in p.unidades if u['partes'][0]['docente'] == docs[0] and u['largo'] == 1][:2]
        b = [u for u in p.unidades if u['partes'][0]['docente'] == docs[1] and u['largo'] == 1][:2]
        # Uno con las dos últimas horas
        est.poner(a[0], dias[0], ultima[dias[0]])
        est.poner(a[1], dias[1], ultima[dias[1]])
        todas_uno = est.costo_docente_semana(docs[0]) + est.costo_docente_semana(docs[1])
        # Parejo: una cada uno
        est.quitar(a[1]['id'])
        est.poner(b[0], dias[1], ultima[dias[1]])
        parejo = est.costo_docente_semana(docs[0]) + est.costo_docente_semana(docs[1])
        self.assertLess(parejo, todas_uno)
