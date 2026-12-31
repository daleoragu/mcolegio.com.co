"""Valoración de preescolar: carita, fallas y descripción por dimensión, y que salga así en el boletín."""
from decimal import Decimal

from django.urls import reverse

from notas.boletin.logic import get_datos_boletin_curso
from notas.models import (AreaConocimiento, AsignacionDocente, Calificacion, Curso, IndicadorLogroPeriodo,
                          InasistenciasManualesPeriodo, Materia, PonderacionAreaMateria)
from notas.planillas.guardar import guardar_estudiante, recalcular_definitivas
from notas.views.preescolar_views import valor_de_nivel

from .base import ColegioDePrueba


class MontajePreescolar(ColegioDePrueba):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.transicion = Curso.objects.create(colegio=cls.a, nombre='Transición A', grado=0, nivel='PRE',
                                              director_grado=cls.docente)
        area = AreaConocimiento.objects.create(colegio=cls.a, nombre='Dimensiones')
        cls.cognitiva = Materia.objects.create(colegio=cls.a, nombre='Dimensión Cognitiva')
        PonderacionAreaMateria.objects.create(colegio=cls.a, area=area, materia=cls.cognitiva, peso_porcentual=0)
        cls.asig_pre = AsignacionDocente.objects.create(colegio=cls.a, docente=cls.docente, materia=cls.cognitiva,
                                                        curso=cls.transicion, intensidad_horaria_semanal=5)
        IndicadorLogroPeriodo.objects.create(colegio=cls.a, asignacion=cls.asig_pre, periodo=cls.p1,
                                             descripcion='Clasifica objetos por color y forma')
        cls.nico = cls.crear_estudiante('nico', curso=cls.transicion)
        cls.sara = cls.crear_estudiante('sara', curso=cls.transicion)

    def url(self, modo='caritas'):
        """«Ingresar notas» en la dimensión de preescolar."""
        return (reverse('notas:ingresar_notas_periodo') + f'?asignacion_id={self.asig_pre.id}&periodo_id={self.p1.id}'
                + (f'&modo={modo}' if modo else ''))

    def url_guardar(self):
        return reverse('notas:valoracion_preescolar') + f'?asignacion_id={self.asig_pre.id}&periodo_id={self.p1.id}'


class ValoracionPreescolar(MontajePreescolar):

    def test_valor_dentro_del_rango_de_cada_desempeno(self):
        self.assertEqual(valor_de_nivel(self.a, 'SUPERIOR'), Decimal('4.8'))
        self.assertEqual(valor_de_nivel(self.a, 'ALTO'), Decimal('4.3'))
        self.assertEqual(valor_de_nivel(self.a, 'BASICO'), Decimal('3.5'))
        self.assertEqual(valor_de_nivel(self.a, 'BAJO'), Decimal('2.0'))

    def test_pantalla_muestra_estudiantes_indicadores_y_vista_previa(self):
        r = self.cliente(self.u_docente).get(self.url())
        self.assertEqual(r.status_code, 200)
        for texto in ('Nico', 'Sara', 'Clasifica objetos por color y forma', 'Así sale en el boletín',
                      'Descripción del estudiante', 'name="nivel_%d"' % self.nico.id):
            self.assertContains(r, texto)

    def test_sigue_el_diseno_del_colegio(self):
        r = self.cliente(self.u_docente).get(self.url())
        self.assertContains(r, '>DIMENSIÓN<')
        self.assertContains(r, 'class="vp-img"')
        self.a.diseno_preescolar = {'etiqueta': 'AREA', 'imagen': 'NINGUNA', 'docente': False, 'horas': False}
        self.a.save()
        r = self.cliente(self.u_docente).get(self.url())
        self.assertContains(r, '>ÁREA<')
        self.assertContains(r, 'Descripción del estudiante en esta área')
        for texto in ('class="vp-img"', '>DOCENTE<', '>HRS<', '<img src="data:'):
            self.assertNotContains(r, texto)

    def test_guardar_y_sale_en_el_boletin(self):
        r = self.cliente(self.u_docente).post(self.url_guardar(), {
            f'nivel_{self.nico.id}': 'SUPERIOR', f'obs_{self.nico.id}': '  Participa   con entusiasmo. ',
            f'fallas_{self.nico.id}': '2',
            f'obs_{self.sara.id}': 'Sin carita todavía',
        })
        self.assertEqual(r.status_code, 302)
        c = Calificacion.objects.get(estudiante=self.nico, materia=self.cognitiva, periodo=self.p1, tipo_nota='PROM_PERIODO')
        self.assertEqual((c.valor_nota, c.observacion), (Decimal('4.80'), 'Participa con entusiasmo.'))
        self.assertEqual(InasistenciasManualesPeriodo.objects.get(estudiante=self.nico, periodo=self.p1).cantidad, 2)
        self.assertFalse(Calificacion.objects.filter(estudiante=self.sara).exists())   # sin desempeño no se guarda
        boletines = get_datos_boletin_curso(self.a, self.transicion, self.p1, self.nico)
        m = boletines[0]['areas'][0]['materias'][0]
        self.assertEqual((m['v_n'], m['observacion'], m['inasistencias']), ('SUPERIOR', 'Participa con entusiasmo.', 2))
        # Al volver a abrir la pantalla, la carita queda marcada.
        r = self.cliente(self.u_docente).get(self.url())
        self.assertContains(r, f'id="n{self.nico.id}SUPERIOR" value="SUPERIOR" checked')
        # Recalcular definitivas (al cambiar nodos) no borra la valoración directa.
        recalcular_definitivas(self.asig_pre)
        c.refresh_from_db()
        self.assertEqual(c.valor_nota, Decimal('4.80'))

    def test_fallas_de_la_toma_de_asistencia(self):
        import datetime
        from notas.models import Asistencia
        for dia in (3, 4, 5):
            Asistencia.objects.create(colegio=self.a, estudiante=self.nico, asignacion=self.asig_pre,
                                      fecha=datetime.date(2026, 3, dia), estado='A')
        r = self.cliente(self.u_docente).get(self.url())
        self.assertContains(r, '3 tomadas en asistencia')
        self.assertContains(r, '<td class="vp-f">3</td>', html=False)
        boletin = get_datos_boletin_curso(self.a, self.transicion, self.p1, self.nico)[0]
        self.assertEqual(boletin['areas'][0]['materias'][0]['inasistencias'], 3)

    def test_periodo_cerrado_no_guarda(self):
        self.p1.esta_activo = False
        self.p1.save()
        self.cliente(self.u_docente).post(self.url_guardar(), {f'nivel_{self.nico.id}': 'ALTO'})
        self.assertFalse(Calificacion.objects.filter(estudiante=self.nico).exists())

    def test_otro_docente_no_ve_la_dimension(self):
        from django.contrib.auth.models import User
        from notas.models import Docente
        u = User.objects.create_user('otra', password='x')
        Docente.objects.create(colegio=self.a, user=u)
        r = self.cliente(u).get(self.url())
        self.assertNotContains(r, 'Descripción del estudiante', status_code=403)
        r = self.cliente(u).post(self.url_guardar(), {f'nivel_{self.nico.id}': 'ALTO'})
        self.assertFalse(Calificacion.objects.filter(estudiante=self.nico).exists())

    def test_ingresar_notas_lo_reconoce_solo(self):
        doc = self.cliente(self.u_docente)
        r = doc.get(self.url(modo=''))                       # sin nada todavía: caritas
        self.assertEqual(r.context['pre_modo'], 'caritas')
        self.assertContains(r, 'id="vp-form"')
        self.assertContains(r, 'form-indicador')             # los indicadores se agregan en la misma pantalla
        self.assertNotContains(r, 'ingresar_notas.js')
        self.a.diseno_preescolar = {'puesto': True}          # el colegio saca nota y puesto: planilla
        self.a.save()
        self.assertEqual(doc.get(self.url(modo='')).context['pre_modo'], 'notas')
        doc.post(self.url_guardar(), {f'nivel_{self.nico.id}': 'ALTO'})     # ya valoró con caritas
        self.assertEqual(doc.get(self.url(modo='')).context['pre_modo'], 'caritas')
        guardar_estudiante(self.a, self.asig_pre, self.p1, self.sara, {'SABER': [('Nota 1', '4,6')]})
        self.assertEqual(doc.get(self.url(modo='')).context['pre_modo'], 'notas')
        # En los demás cursos, la planilla de siempre
        r = doc.get(reverse('notas:ingresar_notas_periodo') + f'?asignacion_id={self.asig.id}&periodo_id={self.p1.id}')
        self.assertNotIn('pre_modo', r.context)
        self.assertNotContains(r, 'Curso de preescolar')

    def test_ya_no_es_una_opcion_del_menu(self):
        for quien in (self.u_docente, self.rectora):
            r = self.cliente(quien).get(reverse('notas:ingresar_notas_periodo'))
            self.assertNotContains(r, reverse('notas:valoracion_preescolar'))
            self.assertNotContains(r, 'Valoración de preescolar')

    def test_los_enlaces_viejos_llevan_a_ingresar_notas(self):
        r = self.cliente(self.u_docente).get(self.url_guardar())
        self.assertRedirects(r, self.url())
        r = self.cliente(self.rectora).get(reverse('notas:valoracion_preescolar') + f'?asignacion_id={self.asig_pre.id}')
        self.assertIn(f'docente_id={self.docente.id}', r['Location'])
        self.assertIn('periodo_id=', r['Location'])
        r = self.cliente(self.u_docente).get(reverse('notas:valoracion_preescolar'))
        self.assertRedirects(r, reverse('notas:ingresar_notas_periodo'))

    def test_las_caritas_y_la_planilla_no_se_danan(self):
        prom = lambda e: Calificacion.objects.get(estudiante=e, materia=self.cognitiva, periodo=self.p1, tipo_nota='PROM_PERIODO')
        doc = self.cliente(self.u_docente)
        doc.post(self.url_guardar(), {f'nivel_{self.nico.id}': 'SUPERIOR', f'obs_{self.nico.id}': 'Muy bien.'})
        # Guardar la planilla vacía no le borra la carita, ni después al recalcular
        guardar_estudiante(self.a, self.asig_pre, self.p1, self.nico, {'SER': [], 'SABER': [('Nota 1', '')]}, inasistencias=1)
        recalcular_definitivas(self.asig_pre)
        self.assertEqual((prom(self.nico).valor_nota, prom(self.nico).observacion), (Decimal('4.80'), 'Muy bien.'))
        self.assertEqual(InasistenciasManualesPeriodo.objects.get(estudiante=self.nico, periodo=self.p1).cantidad, 1)
        # Guardar las caritas sin cambiarlas no mueve la nota que salió de la planilla
        guardar_estudiante(self.a, self.asig_pre, self.p1, self.sara, {c: [('Nota 1', '4,1')] for c in ('SER', 'SABER', 'HACER')})
        antes = prom(self.sara).valor_nota
        nivel = [f['nivel'] for f in doc.get(self.url()).context['filas'] if f['e'] == self.sara][0]
        doc.post(self.url_guardar(), {f'nivel_{self.sara.id}': nivel, f'obs_{self.sara.id}': 'Comparte.'})
        self.assertEqual((prom(self.sara).valor_nota, prom(self.sara).observacion), (antes, 'Comparte.'))
        # Con notas, la planilla sí manda
        guardar_estudiante(self.a, self.asig_pre, self.p1, self.nico, {c: [('Nota 1', '3,2')] for c in ('SER', 'SABER', 'HACER')})
        self.assertEqual(prom(self.nico).valor_nota, Decimal('3.20'))


class PreescolarEnLaPlanilla(MontajePreescolar):
    """Las notas de la planilla normal (en línea o Excel) se ven como salen en el boletín de preescolar."""

    def test_en_boletin_sigue_el_diseno(self):
        from notas.boletin.dimensiones import diseno, en_boletin
        dz = diseno(self.a)
        self.assertEqual(en_boletin('BÁSICO', dz), '😐 Básico')
        self.assertEqual(en_boletin('SUPERIOR', {**dz, 'letra': True}), 'S · Superior')
        self.assertEqual(en_boletin('Alto', {**dz, 'carita': False, 'letra': False}), 'Alto')
        self.assertEqual(en_boletin('Excelente', dz), 'Excelente')    # nombre propio del colegio: tal cual

    def test_planilla_en_linea_trae_el_desempeno_del_boletin(self):
        r = self.cliente(self.u_docente).get(self.url(modo='notas'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'id="pre-boletin-json"')
        self.assertContains(r, 'id="pre-caritas"')
        self.assertContains(r, 'el sistema las convierte solo al desempeño del boletín')
        self.assertTrue(r.context['pre_boletin']['carita'])
        self.assertIn({'v': 'SUPERIOR', 'txt': 'Superior'}, r.context['pre_boletin']['niveles'].values())

    def test_planilla_de_otro_nivel_no_lo_trae(self):
        url = reverse('notas:ingresar_notas_periodo') + f'?asignacion_id={self.asig.id}&periodo_id={self.p1.id}'
        r = self.cliente(self.u_docente).get(url)
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, 'id="pre-boletin-json"')

    def test_excel_de_preescolar_muestra_en_el_boletin(self):
        import io
        import openpyxl
        from notas.planillas.excel import generar_libro
        libro = openpyxl.load_workbook(io.BytesIO(generar_libro(self.a, self.p1, [self.asig, self.asig_pre])))
        esc = libro['Escala']
        self.assertEqual(esc['D1'].value, 'En el boletín')
        self.assertIn('😄 Superior', [c.value for c in esc['D']])
        normal, pre = [h for h in libro.worksheets if h.sheet_state == 'visible'][:2]

        def encabezados(h):
            return {c.value: c.column for c in h[3] if c.value}
        self.assertIn('Desempeño', encabezados(normal))
        self.assertNotIn('En el boletín', encabezados(normal))
        col = encabezados(pre)['En el boletín']
        formula = pre.cell(pre.max_row, col).value
        formulas = [pre.cell(f, col).value for f in range(5, pre.max_row + 1)]
        self.assertTrue(any(isinstance(v, str) and '!$D$2:$D$' in v for v in formulas), formula)
        self.assertTrue(all('!$D$' not in str(normal.cell(f, encabezados(normal)['Desempeño']).value)
                            for f in range(5, normal.max_row + 1)))


class FallasYNotaEnLaValoracion(MontajePreescolar):

    def test_boton_para_traer_las_fallas_de_asistencia(self):
        r = self.cliente(self.u_docente).get(self.url())
        self.assertContains(r, 'class="btn btn-outline-secondary vp-sync"', count=2)
        self.assertContains(r, 'id="vp-sync-todas"')
        self.assertContains(r, reverse('notas:get_inasistencias_auto'))

    def test_nota_en_la_vista_previa_solo_con_nota_y_puesto(self):
        r = self.cliente(self.u_docente).get(self.url())
        self.assertNotContains(r, 'class="vp-nota"')
        self.assertEqual(r.context['valores']['SUPERIOR'], '4,8')
        self.a.diseno_preescolar = {'puesto': True}
        self.a.save()
        r = self.cliente(self.u_docente).get(self.url())
        self.assertContains(r, 'class="vp-nota"')
        self.assertContains(r, '<th>NOTA</th>')

    def test_diseno_guarda_nota_y_puesto(self):
        r = self.cliente(self.rectora).get(reverse('notas:diseno_preescolar'))
        self.assertContains(r, 'name="puesto"')
        r = self.cliente(self.rectora).post(reverse('notas:diseno_preescolar'), {'puesto': 'on', 'fallas': 'on'})
        self.assertIn(r.status_code, (200, 302))
        self.a.refresh_from_db()
        self.assertTrue(self.a.diseno_preescolar['puesto'])
        r = self.cliente(self.rectora).post(reverse('notas:diseno_preescolar'), {'puesto': 'on', 'accion': 'muestra'})
        self.assertEqual(r['Content-Type'], 'application/pdf')
