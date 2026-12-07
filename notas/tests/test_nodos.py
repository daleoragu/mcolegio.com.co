"""Nodos de evaluación: el docente parte un componente en nodos con su porcentaje
(p. ej. SABER 60 % = Tareas 40 % + Evaluaciones 20 %). El boletín sigue mostrando
el componente; solo cambia cómo se calcula su promedio."""
import io
import json
from decimal import Decimal

import openpyxl

from notas import componentes as comp
from notas.models import AsignacionDocente, Calificacion, PlanNotas
from notas.models.academicos import ConfiguracionCalificaciones
from notas.planillas.columnas import columnas_del_plan, guardar_plan, nodos_de_columnas, plan_completo
from notas.planillas.excel import a_sesion, aplicar, generar_libro, leer_libro
from notas.planillas.guardar import guardar_estudiante
from notas.planillas.pdf import datos_planilla

from .base import ColegioDePrueba

URL = '/docente/ingresar-notas/nodos/'
NODOS_SABER = [{'nombre': 'Tareas', 'peso': 40}, {'nombre': 'Evaluaciones', 'peso': 20}]


def definitiva(est, periodo):
    return Calificacion.objects.get(estudiante=est, periodo=periodo, tipo_nota='PROM_PERIODO').valor_nota


class Calculo(ColegioDePrueba):

    def test_promedio_componente(self):
        nodos = [('Tareas', Decimal('40')), ('Evaluaciones', Decimal('20'))]
        # Tareas 4 y 5 → 4,5; Evaluaciones 3 → (4,5·40 + 3·20) / 60 = 4
        self.assertEqual(comp.promedio_componente({'Tareas': [Decimal(4), Decimal(5)], 'Evaluaciones': [Decimal(3)]},
                                                  nodos), Decimal('4.00'))
        # Un nodo sin notas cuenta 0
        self.assertEqual(comp.promedio_componente({'Tareas': [Decimal(3)]}, nodos), Decimal('2.00'))
        # Sin nodos, la media simple
        self.assertEqual(comp.promedio_componente({None: [Decimal(4), Decimal(5)]}, []), Decimal('4.50'))

    def test_validacion(self):
        self.assertEqual(comp.validar_nodos(comp.limpiar_nodos(NODOS_SABER), Decimal('60'), 'SABER'), [])
        errores = ' '.join(comp.validar_nodos(
            comp.limpiar_nodos([{'nombre': 'Tareas', 'peso': 40}, {'nombre': 'tareas', 'peso': 30}]), Decimal('60'), 'SABER'))
        self.assertIn('repetido', errores)
        errores = ' '.join(comp.validar_nodos(
            comp.limpiar_nodos([{'nombre': 'Tareas', 'peso': 40}, {'nombre': 'Quiz', 'peso': 30}]), Decimal('60'), 'SABER'))
        self.assertIn('70', errores)
        self.assertTrue(comp.validar_nodos(comp.limpiar_nodos([{'nombre': 'Solo', 'peso': 60}]), Decimal('60'), 'SABER'))


class Nodos(ColegioDePrueba):

    def habilitar(self, si=True):
        ConfiguracionCalificaciones.objects.update_or_create(colegio=self.a, defaults={'docente_puede_usar_nodos': si})

    def fresca(self):
        return AsignacionDocente.objects.get(pk=self.asig.pk)

    def enviar(self, nodos, componente='SABER', usuario=None):
        return self.cliente(usuario or self.u_docente).post(
            URL, json.dumps({'asignacion_id': self.asig.id, 'componente': componente, 'nodos': nodos}),
            content_type='application/json')

    def ingreso(self):
        return self.cliente(self.u_docente).get(
            f'/docente/ingresar-notas/?asignacion_id={self.asig.id}&periodo_id={self.p1.id}')

    def test_sin_permiso_no_aplica(self):
        AsignacionDocente.objects.filter(pk=self.asig.pk).update(nodos={'SABER': NODOS_SABER})
        self.assertEqual(comp.nodos_de(self.fresca(), 'SABER'), [])
        self.assertEqual(self.enviar(NODOS_SABER).status_code, 403)
        self.assertNotContains(self.ingreso(), 'id="panel-nodos"')

    def test_rechaza_si_no_suman_el_componente(self):
        self.habilitar()
        r = self.enviar([{'nombre': 'Tareas', 'peso': 40}, {'nombre': 'Evaluaciones', 'peso': 30}])
        self.assertEqual(r.status_code, 400)
        self.assertIn('60', r.json()['message'])
        self.assertEqual(self.fresca().nodos, {})

    def test_otro_docente_no_puede(self):
        self.habilitar()
        from django.contrib.auth.models import User
        from notas.models import Docente
        otro = User.objects.create_user('otro', password='x')
        Docente.objects.create(colegio=self.a, user=otro)
        self.assertEqual(self.enviar(NODOS_SABER, usuario=otro).status_code, 403)

    def test_docente_guarda_nodos_y_recalcula(self):
        self.habilitar()
        ana = self.estudiantes[0]
        # SABER 60 / HACER 40. Sin nodos: SABER = (4+2)/2 = 3 → 0,6·3 + 0,4·5 = 3,80
        notas = {'SABER': [('Nota 1', '4'), ('Nota 2', '2')], 'HACER': [('Nota 1', '5')]}
        self.assertEqual(guardar_estudiante(self.a, self.fresca(), self.p1, ana, notas), Decimal('3.80'))
        self.assertContains(self.ingreso(), 'id="panel-nodos"')

        r = self.enviar(NODOS_SABER)
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(self.fresca().nodos['SABER'][0]['nombre'], 'Tareas')
        # Las columnas se reparten: Nota 1… en Tareas, las últimas en Evaluaciones
        asig = self.fresca()
        columnas = columnas_del_plan(asig, self.p1, 'SABER')
        por_columna = dict(zip(columnas, nodos_de_columnas(asig, self.p1, 'SABER', columnas)))
        self.assertEqual(por_columna['Nota 1'], 'Tareas')
        self.assertEqual(por_columna[columnas[-1]], 'Evaluaciones')
        nodo_2 = por_columna['Nota 2']
        # Promedio de SABER según en qué nodo quedó cada nota, ya recalculado sin volver a guardar
        if nodo_2 == 'Tareas':
            saber = Decimal('3') * 40 / 60          # Tareas 3, Evaluaciones sin notas (0)
        else:
            saber = (Decimal('4') * 40 + Decimal('2') * 20) / 60
        esperado = (saber.quantize(Decimal('0.01')) * Decimal('0.6') + Decimal('5') * Decimal('0.4')).quantize(Decimal('0.01'))
        self.assertEqual(definitiva(ana, self.p1), esperado)
        cal = Calificacion.objects.get(estudiante=ana, periodo=self.p1, tipo_nota='SABER')
        self.assertEqual(cal.valor_nota, saber.quantize(Decimal('0.01')))

        # La planilla muestra los nodos
        html = self.ingreso().content.decode()
        self.assertIn('Evaluaciones', html)
        self.assertIn('plan-nodos-json', html)

        # Quitar nodos: vuelve a la media simple
        self.assertEqual(self.enviar([]).status_code, 200)
        self.assertEqual(self.fresca().nodos, {})
        self.assertEqual(definitiva(ana, self.p1), Decimal('3.80'))

    def test_guardar_plan_con_nodos(self):
        self.habilitar()
        AsignacionDocente.objects.filter(pk=self.asig.pk).update(nodos={'SABER': NODOS_SABER})
        asig = self.fresca()
        guardar_plan(asig, self.p1, 'SABER', ['Quiz', 'Taller 1', 'Taller 2'], ['Evaluaciones', 'Tareas', 'Tareas'])
        plan = PlanNotas.objects.get(asignacion=asig, periodo=self.p1, componente='SABER')
        # Agrupadas por nodo, en el orden de los nodos
        self.assertEqual(plan.columnas, ['Taller 1', 'Taller 2', 'Quiz'])
        self.assertEqual(plan.nodos, ['Tareas', 'Tareas', 'Evaluaciones'])
        ana = self.estudiantes[0]
        # Tareas (4+5)/2 = 4,5; Evaluaciones 3 → SABER = (4,5·40 + 3·20)/60 = 4 → 0,6·4 + 0,4·5 = 4,40
        notas = {'SABER': [('Taller 1', '4'), ('Taller 2', '5'), ('Quiz', '3')], 'HACER': [('Nota 1', '5')]}
        self.assertEqual(guardar_estudiante(self.a, asig, self.p1, ana, notas), Decimal('4.40'))
        # El PDF calcula lo mismo y trae los nodos para el encabezado
        datos = datos_planilla(self.a, self.p1, asig)
        self.assertTrue(datos['hay_nodos'])
        saber = next(c for c in datos['componentes'] if c['codigo'] == 'SABER')
        self.assertEqual([n['nombre'] for n in saber['nodos']], ['Tareas', 'Evaluaciones'])
        fila = next(f for f in datos['filas'] if f['nombre'].startswith(ana.user.last_name.upper()))
        self.assertEqual(fila['final'], Decimal('4.40'))

    def test_excel_ida_y_vuelta_con_nodos(self):
        self.habilitar()
        AsignacionDocente.objects.filter(pk=self.asig.pk).update(nodos={'SABER': NODOS_SABER})
        asig = self.fresca()
        guardar_plan(asig, self.p1, 'SABER', ['Taller 1', 'Taller 2', 'Quiz'], ['Tareas', 'Tareas', 'Evaluaciones'])
        libro = openpyxl.load_workbook(io.BytesIO(generar_libro(self.a, self.p1, [asig])))
        ws = libro[libro.sheetnames[1]]
        meta = next(json.loads(c.value) for c in ws[4] if isinstance(c.value, str) and 'mcolegio' in c.value)
        self.assertEqual(meta['nodos']['SABER'], ['Tareas', 'Tareas', 'Evaluaciones'])
        textos = [c.value for c in ws[4] if isinstance(c.value, str)]
        self.assertTrue(any(t.startswith('Tareas (40') for t in textos), textos)
        primera, _, def_saber = meta['comp']['SABER']
        self.assertIn('AVERAGEIFS', ws.cell(meta['fila'], def_saber).value)

        fila = meta['fila']
        ws.cell(fila, primera, 4)          # Taller 1
        ws.cell(fila, primera + 1, 5)      # Taller 2
        ws.cell(fila, primera + 2, 3)      # Quiz
        ws.cell(fila, meta['comp']['HACER'][0], 5)
        salida = io.BytesIO()
        libro.save(salida)
        salida.seek(0)
        resultado = leer_libro(salida, self.a, self.u_docente)
        hoja = resultado['hojas'][0]
        self.assertEqual(hoja['estado'], 'ok', hoja)
        ana = self.estudiantes[0]
        self.assertEqual(next(e['definitiva'] for e in hoja['estudiantes'] if e['id'] == ana.id), Decimal('4.40'))
        aplicar(a_sesion(resultado), self.a, self.u_docente)
        self.assertEqual(definitiva(ana, self.p1), Decimal('4.40'))

    def test_excel_viejo_si_cambian_los_nodos(self):
        self.habilitar()
        AsignacionDocente.objects.filter(pk=self.asig.pk).update(nodos={'SABER': NODOS_SABER})
        libro = openpyxl.load_workbook(io.BytesIO(generar_libro(self.a, self.p1, [self.fresca()])))
        AsignacionDocente.objects.filter(pk=self.asig.pk).update(
            nodos={'SABER': [{'nombre': 'Talleres', 'peso': 30}, {'nombre': 'Quices', 'peso': 30}]})
        salida = io.BytesIO()
        libro.save(salida)
        salida.seek(0)
        hoja = leer_libro(salida, self.a, self.u_docente)['hojas'][0]
        self.assertNotEqual(hoja['estado'], 'ok')
        self.assertIn('nodos', json.dumps(hoja, default=str))

    def test_plan_completo_agrega_columna_a_nodo_vacio(self):
        self.habilitar()
        AsignacionDocente.objects.filter(pk=self.asig.pk).update(nodos={'SABER': NODOS_SABER})
        asig = self.fresca()
        guardar_plan(asig, self.p1, 'SABER', ['Taller 1'], ['Tareas'])
        d = plan_completo(asig, self.p1, list(self.estudiantes))['SABER']
        self.assertIn('Evaluaciones', d['nodos_columnas'])

    def test_admin_habilita_en_configuracion(self):
        r = self.cliente(self.rectora).get('/admin/configuracion-calificaciones/')
        self.assertContains(r, 'trabajen por nodos')


class NodosEnMisPlanillas(ColegioDePrueba):
    """En Mis planillas («Configurar notas») también se parten los componentes y se escoge el nodo de cada columna."""

    def setUp(self):
        ConfiguracionCalificaciones.objects.update_or_create(colegio=self.a, defaults={'docente_puede_usar_nodos': True})

    def url(self):
        return f'/docente/planillas/{self.asig.id}/{self.p1.id}/columnas/'

    def datos(self, **extra):
        d = {'col_SABER': ['Taller 1', 'Taller 2', 'Quiz'], 'col_HACER': ['Nota 1'],
             'nodos_SABER': '1', 'nodo_nombre_SABER': ['Tareas', 'Evaluaciones'], 'nodo_peso_SABER': ['40', '20'],
             'colnodo_SABER': ['0', '0', '1']}
        d.update(extra)
        return d

    def test_la_pagina_trae_el_editor(self):
        r = self.cliente(self.u_docente).get(f'/docente/planillas/?periodo={self.p1.id}')
        self.assertContains(r, 'data-nodos="[]"')
        self.assertContains(r, 'class="mp-nodos"')

    def test_guarda_nodos_y_columnas(self):
        ana = self.estudiantes[0]
        guardar_estudiante(self.a, self.asig, self.p1, ana,
                           {'SABER': [('Taller 1', '4'), ('Taller 2', '5'), ('Quiz', '3')], 'HACER': [('Nota 1', '5')]})
        self.assertEqual(definitiva(ana, self.p1), Decimal('4.40'))     # sin nodos: SABER = 4
        r = self.cliente(self.u_docente).post(self.url(), self.datos(colnodo_SABER=['0', '1', '1']))
        self.assertEqual(r.status_code, 302)
        asig = AsignacionDocente.objects.get(pk=self.asig.pk)
        self.assertEqual([n['nombre'] for n in asig.nodos['SABER']], ['Tareas', 'Evaluaciones'])
        plan = PlanNotas.objects.get(asignacion=asig, periodo=self.p1, componente='SABER')
        self.assertEqual(plan.columnas, ['Taller 1', 'Taller 2', 'Quiz'])
        self.assertEqual(plan.nodos, ['Tareas', 'Evaluaciones', 'Evaluaciones'])
        # Tareas 4; Evaluaciones (5+3)/2 = 4 → SABER 4 → igual 4,40; ahora Taller 2 a Tareas: (4,5·40 + 3·20)/60 = 4
        r = self.cliente(self.u_docente).post(self.url(), self.datos(colnodo_SABER=['1', '0', '1']))
        plan.refresh_from_db()
        self.assertEqual(plan.columnas, ['Taller 2', 'Taller 1', 'Quiz'])     # agrupadas por nodo
        # Tareas 5; Evaluaciones (4+3)/2 = 3,5 → SABER (5·40 + 3,5·20)/60 = 4,5 → 0,6·4,5 + 0,4·5 = 4,70
        self.assertEqual(definitiva(ana, self.p1), Decimal('4.70'))
        r = self.cliente(self.u_docente).get(f'/docente/planillas/?periodo={self.p1.id}')
        self.assertContains(r, 'SABER 60% = Tareas 40% + Evaluaciones 20%')

    def test_no_guarda_si_no_suman(self):
        r = self.cliente(self.u_docente).post(self.url(), self.datos(nodo_peso_SABER=['40', '30']), follow=True)
        self.assertContains(r, 'No se guardó')
        self.assertEqual(AsignacionDocente.objects.get(pk=self.asig.pk).nodos, {})
        self.assertFalse(PlanNotas.objects.filter(asignacion=self.asig, periodo=self.p1, componente='SABER').exists())

    def test_quitar_nodos(self):
        self.cliente(self.u_docente).post(self.url(), self.datos())
        self.cliente(self.u_docente).post(self.url(), self.datos(nodo_nombre_SABER=[], nodo_peso_SABER=[], colnodo_SABER=[]))
        self.assertEqual(AsignacionDocente.objects.get(pk=self.asig.pk).nodos, {})
        self.assertEqual(PlanNotas.objects.get(asignacion=self.asig, periodo=self.p1, componente='SABER').nodos, [])
