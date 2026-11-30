"""Turnos de portería: se reparten entre quienes ya están a esa hora, parejo y dentro de la permanencia."""
from django.test import SimpleTestCase

from . import nucleo
from .test_motor import datos


def ses(D, docente_franjas):
    """{docente: [(dia, orden_de_franja)]} -> sesiones de la jornada de la mañana (curso 1)."""
    franjas = [f for f in D.franjas_de(1) if not f['descanso']]
    salida = []
    for did, lista in docente_franjas.items():
        aid = next(a['id'] for a in D.asignaciones.values() if a['docente'] == did and a['curso'] == 1)
        for dia, k in lista:
            salida.append({'asignacion': aid, 'dia': dia, 'franja': franjas[k]['id']})
    return salida


class Porteria(SimpleTestCase):

    def cond(self, **po):
        c = nucleo.condiciones_vacias()
        c['porteria'] = {'turnos': [{'nombre': 'Entrada', 'tipo': 'entrada', 'minutos': 20, 'cuantos': 1},
                                    {'nombre': 'Salida', 'tipo': 'salida', 'minutos': 15, 'cuantos': 1}],
                         'max_semana': 0, 'excluir': [], 'cuenta_permanencia': True, **po}
        return c

    def test_prefiere_a_quien_ya_esta(self):
        D = datos()
        # Lunes: el docente 1 tiene la 1.ª hora; el 2, la última (6.ª clase); el 3, en el medio
        s = ses(D, {1: [(1, 0)], 2: [(1, 5)], 3: [(1, 2)]})
        turnos, avisos, carga = nucleo.asignar_porteria(D, self.cond(), s)
        lunes = {t['tipo']: t for t in turnos if t['dia'] == 1}
        self.assertEqual(lunes['entrada']['docentes'], [1])
        self.assertEqual(lunes['salida']['docentes'], [2])
        self.assertEqual((lunes['entrada']['inicio'], lunes['entrada']['fin']), (6 * 60 + 10, 6 * 60 + 30))
        self.assertFalse([a for a in avisos if a.startswith('Lunes') and 'no tiene clase' in a])

    def test_rotacion_justa(self):
        D = datos()
        # Los docentes 1 y 2 tienen la 1.ª hora toda la semana: se turnan la entrada
        s = ses(D, {1: [(d, 0) for d in range(1, 6)], 2: [(d, 0) for d in range(1, 6)]})
        c = self.cond()
        c['porteria']['turnos'] = c['porteria']['turnos'][:1]
        _, _, carga = nucleo.asignar_porteria(D, c, s)
        self.assertEqual(sorted(carga.values()), [2, 3])

    def test_excluidos_y_tope(self):
        D = datos()
        s = ses(D, {1: [(d, 0) for d in range(1, 6)], 2: [(d, 0) for d in range(1, 6)]})
        c = self.cond(excluir=[2], max_semana=2)
        c['porteria']['turnos'] = c['porteria']['turnos'][:1]
        turnos, avisos, carga = nucleo.asignar_porteria(D, c, s)
        self.assertEqual(carga, {1: 2})
        self.assertEqual(sum(1 for a in avisos if 'faltan 1' in a), 3)

    def test_no_a_quien_ese_dia_esta_en_otra_sede(self):
        D = datos(sedes={1: 'Principal', 2: 'Rural'})
        aid2 = next(a['id'] for a in D.asignaciones.values() if a['docente'] == 1 and a['curso'] == 2)
        franjas = [f for f in D.franjas_de(1) if not f['descanso']]
        s = ses(D, {1: [(1, 0)], 3: [(1, 1)]}) + [{'asignacion': aid2, 'dia': 1, 'franja': franjas[4]['id']}]
        c = self.cond()
        c['porteria']['turnos'] = [{'nombre': 'Entrada', 'tipo': 'entrada', 'minutos': 20, 'cuantos': 1, 'sede': 'Principal'}]
        turnos, _, _ = nucleo.asignar_porteria(D, c, s)
        self.assertEqual(turnos[0]['docentes'], [3])

    def test_cuenta_en_la_permanencia(self):
        from .proyecto import Proyecto
        D = datos()
        p = Proyecto(D.crudo, self.cond())
        p.cond['porteria']['turnos'] = p.cond['porteria']['turnos'][:1]
        alt = p.complementos({'sesiones': ses(D, {1: [(1, 0), (1, 1)]}), 'reuniones': []})
        self.assertEqual(alt['porteria'][0]['docentes'], [1])
        # Lunes: 2 clases de 55 min seguidas = 110 min, más 20 de portería = 130
        self.assertEqual(p.perfil_docente(alt, 1)[1][0], 130)
        self.assertTrue(any('Entrada' in l for l in p.texto_porteria(alt)))
        p.cond['porteria']['cuenta_permanencia'] = False
        self.assertEqual(p.perfil_docente(alt, 1)[1][0], 110)
