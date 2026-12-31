"""Cada docente ve y cambia solo lo de sus asignaciones, aunque escriba en la dirección el número de la de un colega."""
from django.contrib.auth.models import User
from django.urls import reverse

from notas.models import Docente, ReporteParcial

from .base import ColegioDePrueba


class AsignacionesAjenas(ColegioDePrueba):

    def setUp(self):
        self.colega_u = User.objects.create_user('colega', password='x', first_name='Colega')
        Docente.objects.create(colegio=self.a, user=self.colega_u)
        self.q = f'?asignacion_id={self.asig.id}&periodo_id={self.p1.id}'
        self.nombre = self.estudiantes[0].user.last_name or self.estudiantes[0].user.first_name

    def test_planilla(self):
        url = reverse('notas:ingresar_notas_periodo') + self.q
        r = self.cliente(self.colega_u).get(url)
        self.assertContains(r, 'Esa asignación no es suya', status_code=403)
        self.assertEqual(r.context['estudiantes_data_json'], '[]')
        self.assertIsNone(r.context['asignacion_seleccionada'])
        for quien in (self.u_docente, self.rectora):
            r = self.cliente(quien).get(url)
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.context['asignacion_seleccionada'], self.asig)
        self.assertEqual(self.cliente(self.colega_u).get(reverse('notas:ingresar_notas_periodo')).status_code, 200)

    def test_excel_y_pdf(self):
        for nombre in ('descargar_planilla', 'descargar_planilla_pdf'):
            r = self.cliente(self.colega_u).get(reverse(f'notas:{nombre}', args=[self.p1.id, self.asig.id]))
            self.assertNotIn(r.get('Content-Type', '').split(';')[0],
                             ('application/pdf', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'), nombre)

    def test_reporte_parcial_plan_y_consulta(self):
        for nombre in ('reporte_parcial', 'plan_mejoramiento', 'consulta_asistencia'):
            url = reverse(f'notas:{nombre}')
            r = self.cliente(self.colega_u).get(url + self.q)
            self.assertRedirects(r, url, msg_prefix=nombre)
            for quien in (self.u_docente, self.rectora):
                self.assertEqual(self.cliente(quien).get(url + self.q).status_code, 200, nombre)

    def test_no_guarda_el_reporte_parcial_de_un_colega(self):
        self.p1.reporte_parcial_activo = True
        self.p1.save()
        url, datos = reverse('notas:reporte_parcial'), {'asignacion_id': self.asig.id, 'periodo_id': self.p1.id,
                                                        f'reporte_{self.estudiantes[0].id}': 'si'}
        self.cliente(self.colega_u).post(url, datos)
        self.assertFalse(ReporteParcial.objects.exists())
        self.cliente(self.u_docente).post(url, datos)
        self.assertTrue(ReporteParcial.objects.filter(estudiante=self.estudiantes[0], presenta_dificultades=True).exists())

    def test_contador_de_fallas(self):
        url = reverse('notas:get_inasistencias_auto') + self.q + f'&estudiante_id={self.estudiantes[0].id}'
        for quien, codigo in ((self.colega_u, 403), (self.estudiantes[1].user, 403), (self.u_docente, 200), (self.rectora, 200)):
            self.assertEqual(self.cliente(quien).get(url).status_code, codigo)
