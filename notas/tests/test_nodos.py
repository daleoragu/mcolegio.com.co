"""Nodos de evaluación: el colegio los habilita y cada docente agrupa sus componentes
(p. ej. Académico 70 %: SABER y HACER; Formativo 30 %: SER)."""
import json
from decimal import Decimal

from notas import componentes as comp
from notas.models import AsignacionDocente, Calificacion
from notas.models.academicos import ConfiguracionCalificaciones
from notas.planillas.guardar import guardar_estudiante

from .base import ColegioDePrueba

URL = '/docente/ingresar-notas/nodos/'
NODOS = [{'nombre': 'Académico', 'peso': 70, 'componentes': {'SABER': 60, 'HACER': 40}},
         {'nombre': 'Formativo', 'peso': 30, 'componentes': {'SER': 100}}]


class Nodos(ColegioDePrueba):

    def habilitar(self, si=True):
        ConfiguracionCalificaciones.objects.update_or_create(colegio=self.a, defaults={'docente_puede_usar_nodos': si})

    def fresca(self):
        return AsignacionDocente.objects.get(pk=self.asig.pk)

    def enviar(self, nodos, usuario=None):
        return self.cliente(usuario or self.u_docente).post(
            URL, json.dumps({'asignacion_id': self.asig.id, 'nodos': nodos}), content_type='application/json')

    def ingreso(self):
        return self.cliente(self.u_docente).get(
            f'/docente/ingresar-notas/?asignacion_id={self.asig.id}&periodo_id={self.p1.id}')

    def test_pesos_efectivos(self):
        self.assertEqual(comp.pesos_por_nodos(NODOS, ['SER', 'SABER', 'HACER']),
                         {'SER': Decimal('30'), 'SABER': Decimal('42'), 'HACER': Decimal('28')})

    def test_validacion(self):
        cods = ['SER', 'SABER', 'HACER']
        self.assertEqual(comp.validar_nodos(NODOS, cods), [])
        malos = [{'nombre': 'A', 'peso': 60, 'componentes': {'SABER': 50, 'HACER': 40}},
                 {'nombre': 'B', 'peso': 30, 'componentes': {'SABER': 100}}]
        errores = ' '.join(comp.validar_nodos(malos, cods))
        self.assertIn('suman 90', errores)          # componentes de A
        self.assertIn('más de un nodo', errores)    # SABER repetido
        self.assertIn('Los nodos deben sumar 100', errores)
        self.assertIsNone(comp.pesos_por_nodos(malos, cods))

    def test_sin_permiso_no_aplica(self):
        AsignacionDocente.objects.filter(pk=self.asig.pk).update(nodos=NODOS)
        self.assertEqual(comp.pesos(self.fresca()), {'SER': 0, 'SABER': 60, 'HACER': 40})
        self.assertEqual(self.enviar(NODOS).status_code, 403)
        self.assertNotContains(self.ingreso(), 'id="panel-nodos"')

    def test_docente_guarda_nodos_y_recalcula(self):
        self.habilitar()
        comp.fijar_pesos(self.materia, {'SER': 20, 'SABER': 40, 'HACER': 40}, equitativa=False)
        self.materia.save()
        ana = self.estudiantes[0]
        notas = {'SER': [('N1', '5')], 'SABER': [('N1', '4')], 'HACER': [('N1', '3')]}
        # 5*0.20 + 4*0.40 + 3*0.40
        self.assertEqual(guardar_estudiante(self.a, self.fresca(), self.p1, ana, notas), Decimal('3.80'))
        self.assertContains(self.ingreso(), 'id="panel-nodos"')

        r = self.enviar(NODOS)
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.json()['pesos'], {'SER': 30.0, 'SABER': 42.0, 'HACER': 28.0})
        # 5*0.30 + 4*0.42 + 3*0.28 = 4.02, ya recalculada sin volver a guardar notas
        prom = Calificacion.objects.get(estudiante=ana, periodo=self.p1, tipo_nota='PROM_PERIODO')
        self.assertEqual(prom.valor_nota, Decimal('4.02'))
        self.assertEqual(guardar_estudiante(self.a, self.fresca(), self.p1, ana, notas), Decimal('4.02'))
        # La planilla ya no ofrece el panel viejo de porcentajes y muestra los nodos
        html = self.ingreso().content.decode()
        self.assertNotIn('id="panel-ponderacion"', html)
        self.assertIn('Formativo', html)

        # Quitar nodos: vuelve a los porcentajes de la materia
        self.assertEqual(self.enviar([]).status_code, 200)
        self.assertEqual(comp.pesos(self.fresca()), {'SER': 20, 'SABER': 40, 'HACER': 40})
        prom.refresh_from_db()
        self.assertEqual(prom.valor_nota, Decimal('3.80'))

    def test_rechaza_nodos_mal_armados(self):
        self.habilitar()
        r = self.enviar([{'nombre': 'Único', 'peso': 100, 'componentes': {'SABER': 50}}])
        self.assertEqual(r.status_code, 400)
        self.assertIn('deben sumar 100', r.json()['message'])
        self.assertEqual(self.fresca().nodos, [])

    def test_otro_docente_no_puede(self):
        self.habilitar()
        from django.contrib.auth.models import User
        from notas.models import Docente
        otro = User.objects.create_user('otro', password='x')
        Docente.objects.create(colegio=self.a, user=otro)
        self.assertEqual(self.enviar(NODOS, usuario=otro).status_code, 403)

    def test_admin_habilita_en_configuracion(self):
        r = self.cliente(self.rectora).get('/admin/configuracion-calificaciones/')
        self.assertContains(r, 'trabajen por nodos')
