"""En enero el colegio puede seguir en el año anterior (cierres, comisiones, boletines finales):
las pantallas usan el año vigente del colegio, no el del reloj."""
import datetime

from django.urls import reverse

from notas.models import PeriodoAcademico

from .base import ColegioDePrueba

ANO = 2021  # uno que nunca sea el del reloj


class AnoDelColegio(ColegioDePrueba):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.a.ano_vigente = ANO
        cls.a.save()
        cls.viejo = PeriodoAcademico.objects.create(colegio=cls.a, nombre='TERCERO', ano_lectivo=ANO,
                                                    fecha_inicio=datetime.date(ANO, 7, 1), fecha_fin=datetime.date(ANO, 9, 1))

    def test_la_sabana_muestra_los_periodos_del_ano_vigente(self):
        r = self.cliente(self.rectora).get(reverse('notas:selector_sabana'))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(list(r.context['periodos']), [self.viejo])
        self.assertContains(r, f'Final del Año Actual ({ANO})')

    def test_el_observador_en_pdf_y_en_pantalla(self):
        from unittest import mock
        with mock.patch('notas.views.observador_views.render_to_string', return_value='<p>x</p>') as m:
            self.cliente(self.rectora).get(reverse('notas:generar_observador_pdf', args=[self.estudiantes[0].pk]))
        self.assertEqual(m.call_args[0][1]['ano'], ANO)
        r = self.cliente(self.estudiantes[0].user).get(reverse('notas:mi_observador'))
        self.assertContains(r, f'OBSERVADOR DEL ESTUDIANTE {ANO}')

    def test_el_periodo_nuevo_toma_el_ano_al_crearse(self):
        campo = PeriodoAcademico._meta.get_field('ano_lectivo')
        self.assertTrue(callable(campo.default))
        self.assertEqual(campo.get_default(), datetime.date.today().year)
