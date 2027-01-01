"""Los dibujos (íconos propios) que piden las pantallas tienen que existir: con el manejo de
estáticos de producción, un archivo que falta tumba la página entera."""
import re
from pathlib import Path

from django.conf import settings
from django.template import Context, Template
from django.test import SimpleTestCase

from salon_digital import dibujos


class Dibujos(SimpleTestCase):
    def _faltan(self, claves):
        return sorted({c for c in claves if c and not dibujos.existe(c)})

    def test_los_que_nombran_las_plantillas(self):
        claves = set()
        for p in Path(settings.BASE_DIR).glob('*/templates/**/*.html'):
            claves |= set(re.findall(r"\{%\s*dibujo(?:_app)?\s+'([a-z0-9-]+)'", p.read_text(encoding='utf-8')))
        self.assertGreater(len(claves), 50)
        self.assertEqual(self._faltan(claves), [])

    def test_los_de_capacitaciones_y_mi_camino(self):
        from concurso import models as m, views as v
        claves = {r['dibujo'] for r in m.RUTAS.values()} | set(m.DIBUJOS_UNIDAD.values())
        claves |= {a['dibujo'] for a in m.AREAS_CAMINO.values()} | {f'pru-etapa-{n}' for n in range(1, 7)}
        claves |= set(re.findall(r"'dibujo': '([a-z0-9-]+)'", Path(m.__file__).read_text(encoding='utf-8')))
        claves |= set(v.DIBUJOS_JS)
        self.assertEqual(self._faltan(claves), [])

    def test_los_de_las_fichas_del_salon(self):
        from salon_digital.espacios import FICHAS
        for clave, ficha in FICHAS.items():
            with self.subTest(ficha=clave):
                usados = [ficha[0]] if "-" in ficha[0] and not ficha[0].startswith("fa-") else []
                self.assertEqual(self._faltan(usados), [])

    def test_uno_que_no_existe_no_rompe_la_pagina(self):
        self.assertEqual(dibujos.url('no-existe'), '')
        t = Template("{% load dibujos %}[{% dibujo 'no-existe' 24 %}]{% dibujo 'pla-compartir' 24 'me-1' %}")
        html = t.render(Context())
        self.assertTrue(html.startswith('[]<img'))
        self.assertIn('width="24"', html)

    def test_en_el_panel_del_colegio_sale_el_icono_de_siempre_si_falta_el_dibujo(self):
        t = Template("{% load dibujos %}{% dibujo_app 'no-existe' 'fa-table' %}|{% dibujo_app 'col-sabana' 'fa-table' %}")
        icono, dibujo = t.render(Context()).split('|')
        self.assertEqual(icono, '<i class="fas fa-table"></i>')
        self.assertIn('col-sabana', dibujo)
