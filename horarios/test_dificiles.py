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


class SinHuecos(SimpleTestCase):
    def test_pesa_mas_que_todo_y_genera_con_menos_huecos(self):
        from .test_motor import datos
        D = datos()
        cond = nucleo.condiciones_vacias()
        normal = nucleo.pesos_de(cond).get('hueco', nucleo.PESOS['hueco'])
        cond['sin_huecos'] = True
        w = nucleo.pesos_de(cond)
        self.assertGreater(w['hueco'], normal)
        self.assertGreater(w['hueco'], max(v for k, v in nucleo.PESOS.items() if k != 'hueco'))
        # Aunque el coordinador baje el control de huecos, «Sin huecos» manda
        cond['pesos'] = {'hueco': 0}
        self.assertEqual(nucleo.pesos_de(cond)['hueco'], w['hueco'])
        r = nucleo.generar(D, cond, segundos=3, semilla=1)
        self.assertEqual(r['sin_ubicar'], [])


class MateriaPorCurso(SimpleTestCase):
    """Horas marcadas para una materia solo en un curso (la asignación), desde «2. Materias» por grado."""

    def test_el_generador_las_respeta_y_no_toca_otros_cursos(self):
        from .test_motor import datos
        from .proyecto import Proyecto
        D = datos()
        a = next(x for x in D.asignaciones.values() if x.get('docente'))
        otras = [x for x in D.asignaciones.values() if x['materia'] == a['materia'] and x['id'] != a['id']]
        jid = D.jornada_de_curso[a['curso']]
        clases = [f['id'] for f in D.franjas_de(jid) if not f['descanso']]
        p = Proyecto(D.crudo)
        # Solo puede ir en las dos primeras horas
        for dia in D.jornadas[jid]['dias']:
            for fid in clases[2:]:
                self.assertEqual(p.siguiente_estado_asig(a['id'], dia, fid), 'no_puede')
        self.assertEqual(p.estado_celda_asig(a['id'], D.jornadas[jid]['dias'][0], clases[3]), 'no_puede')
        r = nucleo.generar(D, p.cond, segundos=3, semilla=2)
        mias = [s for s in r['sesiones'] if s['asignacion'] == a['id']]
        self.assertTrue(mias)
        self.assertTrue(all(s['franja'] in clases[:2] for s in mias), mias)
        # La misma materia en otro curso no quedó amarrada
        if otras:
            self.assertEqual(p.horas_marcadas_asig(otras[0]['id']), 0)
        # A mano: no deja ponerla en una hora bloqueada para ese curso
        alt = p.en_blanco()
        dia = D.jornadas[jid]['dias'][0]
        self.assertIn('por curso', p.motivo(alt, a['id'], dia, clases[4]))
