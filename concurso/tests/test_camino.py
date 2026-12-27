"""Mi camino al saber: banco propio por etapa, práctica, simulacro calificado en el servidor e informe."""
import json

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from concurso.camino import cargar_camino
from concurso.datos.camino_preguntas import PREGUNTAS
from concurso.models import AREAS_CAMINO, ETAPAS_CAMINO, IntentoCamino, PreguntaCamino, etapa_de_grado


class Banco(TestCase):
    def test_preguntas_bien_formadas_y_areas_de_cada_etapa(self):
        self.assertEqual(set(PREGUNTAS), set(ETAPAS_CAMINO))
        for etapa, areas in PREGUNTAS.items():
            self.assertEqual(list(areas), ETAPAS_CAMINO[etapa]['areas'], etapa)
            for area, lista in areas.items():
                self.assertIn(area, AREAS_CAMINO)
                self.assertGreaterEqual(len(lista), 5, (etapa, area))
                for comp, ctx, enun, ops, ok, expl in lista:
                    self.assertEqual(len(ops), 4, enun)
                    self.assertEqual(len(set(ops)), 4, enun)
                    self.assertIn(ok, range(4))
                    self.assertTrue(enun and expl)

    def test_la_migracion_las_cargo_sin_duplicar(self):
        n = PreguntaCamino.objects.count()
        self.assertGreaterEqual(n, 100)
        self.assertEqual(cargar_camino(), 0)
        self.assertEqual(PreguntaCamino.objects.count(), n)

    def test_etapa_de_cada_grado(self):
        self.assertEqual([etapa_de_grado(g) for g in (0, 1, 3, 5, 7, 9, 11)], ['', 'e12', 'e3', 'e5', 'e7', 'e9', 'e11'])


class Uso(TestCase):
    def setUp(self):
        self.u = User.objects.create_user('alumno', password='x')
        self.client.login(username='alumno', password='x')

    def test_portada_y_preguntas(self):
        r = self.client.get(reverse('concurso:camino') + '?etapa=e5')
        self.assertContains(r, 'Mi camino al saber')
        self.assertContains(r, 'Quiero Ser, Quiero Saber de 5.°')
        self.assertContains(r, 'Competencias ciudadanas')
        d = self.client.get(reverse('concurso:camino_preguntas', args=['e5'])).json()
        self.assertEqual(len(d['preguntas']), PreguntaCamino.objects.filter(etapa='e5').count())
        self.assertEqual(self.client.get(reverse('concurso:camino_preguntas', args=['x'])).status_code, 404)

    def _enviar(self, etapa, modo, respuestas, area=''):
        return self.client.post(reverse('concurso:camino_guardar'), json.dumps(
            {'etapa': etapa, 'modo': modo, 'area': area, 'respuestas': respuestas, 'segundos': 40}),
            content_type='application/json').json()

    def test_practica_se_califica_en_el_servidor(self):
        qs = list(PreguntaCamino.objects.filter(etapa='e3', area='matematicas'))
        resp = [{'id': p.id, 'r': p.correcta if i < 3 else (p.correcta + 1) % 4} for i, p in enumerate(qs[:5])]
        d = self._enviar('e3', 'practica', resp, 'matematicas')
        self.assertEqual(d['puntaje'], 60)
        it = IntentoCamino.objects.get(usuario=self.u)
        self.assertEqual((it.area, it.areas), ('matematicas', {'matematicas': [3, 5]}))

    def test_simulacro_saber11_da_puntaje_global(self):
        resp = [{'id': p.id, 'r': p.correcta} for p in PreguntaCamino.objects.filter(etapa='e11')]
        d = self._enviar('e11', 'simulacro', resp)
        self.assertEqual((d['global'], d['puntaje']), (500, 100))
        # Inglés pesa 1 y las demás 3: todo bien menos inglés da 5 · 12·100/13 ≈ 462.
        resp = [{'id': p.id, 'r': p.correcta if p.area != 'ingles' else None} for p in PreguntaCamino.objects.filter(etapa='e11')]
        self.assertEqual(self._enviar('e11', 'simulacro', resp)['global'], 462)

    def test_datos_invalidos(self):
        r = self.client.post(reverse('concurso:camino_guardar'), '{"etapa":"zz"}', content_type='application/json')
        self.assertEqual(r.status_code, 400)

    def test_informe_solo_para_el_colegio(self):
        self.assertEqual(self.client.get(reverse('concurso:camino_informe')).status_code, 403)
        User.objects.create_superuser('jefe', password='x')
        self.client.login(username='jefe', password='x')
        self.assertContains(self.client.get(reverse('concurso:camino_informe')), 'desde la cuenta del colegio')
