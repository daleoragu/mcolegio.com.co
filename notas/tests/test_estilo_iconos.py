"""Estilo de los íconos: cada persona escoge el suyo, el colegio deja uno de inicio y nunca falta un dibujo."""
from unittest import mock

from salon_digital import dibujos, temas_iconos as T
from salon_digital.models import EstiloIconos

from .base import ColegioDePrueba

URL = '/estilo-de-iconos/'


class EstiloDeIconos(ColegioDePrueba):
    def panel(self, usuario):
        return self.cliente(usuario).get('/dashboard/', follow=True)

    def test_los_estilos_listos_traen_todos_los_dibujos(self):
        claves = {p.stem for p in dibujos.CARPETA.glob('*.webp')}
        self.assertGreater(len(claves), 150)
        for tema in ('minimalista', 'institucional', 'tresd', 'neorretro', 'ciberpunk', 'tiza'):
            with self.subTest(tema=tema):
                self.assertEqual(claves - {p.stem for p in (dibujos.CARPETA / tema).glob('*.webp')}, set())
                self.assertIn(tema, T.disponibles())

    def test_los_ilustrados_cubren_los_paneles(self):
        import re
        from pathlib import Path
        from django.conf import settings
        raiz = Path(settings.BASE_DIR) / 'notas' / 'templates' / 'notas'
        del_panel = set()
        for f in ('admin_tools/_iconos_admin.html', 'docente/_iconos_docente.html', 'estudiante/_iconos_estudiante.html'):
            del_panel |= set(re.findall(r"dibujo(?:_app)? '([a-z0-9-]+)'", (raiz / f).read_text(encoding='utf-8')))
        self.assertGreater(len(del_panel), 40)
        for tema in sorted(T.LLENOS):
            with self.subTest(tema=tema):
                self.assertIn(tema, T.disponibles())
                fuera = {c for c in del_panel if f'/iconos/{tema}/' not in dibujos.url(c, tema)}
                self.assertEqual(fuera, set())

    def test_los_ilustrados_usan_el_equivalente_y_si_no_el_clasico(self):
        propias = {p.stem for p in dibujos.CARPETA.glob('*.webp')}
        for clave, parecido in T.PARECIDOS.items():
            self.assertIn(clave, propias)
            self.assertTrue(dibujos.existe(parecido, 'realista'), (clave, parecido))
        real = dibujos.existe
        faltan = ('cap-normativa', 'dep-trofeo')
        with mock.patch.object(dibujos, 'existe', lambda c, t='': real(c, t) and not (c in faltan and t == 'realista')):
            self.assertTrue(dibujos.url('cap-normativa', 'realista').endswith('/iconos/realista/con-mazo.webp'))
            self.assertTrue(dibujos.url('dep-trofeo', 'realista').endswith('/iconos/dep-trofeo.webp'))
        self.assertTrue(dibujos.url('cap-normativa', 'tiza').endswith('/iconos/tiza/cap-normativa.webp'))

    def test_sin_escoger_salen_los_clasicos(self):
        r = self.panel(self.u_docente)
        self.assertContains(r, '/iconos/len-lapiz.webp')
        self.assertContains(r, 'Cambiar íconos')
        self.assertNotContains(r, 'ico-tema')

    def test_cada_quien_escoge_el_suyo(self):
        c = self.cliente(self.u_docente)
        r = c.post(URL, {'tema': 'minimalista', 'volver': '/dashboard/'})
        self.assertRedirects(r, URL + '?volver=%2Fdashboard%2F')
        r = self.panel(self.u_docente)
        self.assertContains(r, '/iconos/minimalista/len-lapiz.webp')
        self.assertContains(r, 'classList.add("ico-tema","ico-minimalista","ico-trazo")')
        self.assertNotContains(r, '/iconos/len-lapiz.webp')
        self.assertNotContains(self.panel(self.rectora), 'ico-tema')        # a los demás no les cambia nada
        c.post(URL, {'tema': 'tiza'})
        self.assertEqual(EstiloIconos.objects.get(usuario=self.u_docente).tema, 'tiza')

    def test_los_ilustrados_llenan_el_cuadro(self):
        self.cliente(self.u_docente).post(URL, {'tema': 'realista'})
        r = self.panel(self.u_docente)
        self.assertContains(r, 'classList.add("ico-tema","ico-realista","ico-lleno")')
        self.assertContains(r, '/iconos/realista/len-lapiz.webp')

    def test_el_colegio_deja_uno_de_inicio(self):
        self.cliente(self.rectora).post(URL, {'tema': 'institucional', 'todos': '1'})
        self.assertEqual(EstiloIconos.objects.get(colegio=self.a).tema, 'institucional')
        self.assertContains(self.panel(self.u_docente), '/iconos/institucional/len-lapiz.webp')
        c = self.cliente(self.u_docente)
        c.post(URL, {'tema': 'clasico'})                                    # el propio manda sobre el del colegio
        self.assertNotContains(self.panel(self.u_docente), 'ico-tema')
        self.assertContains(c.get(URL), 'Usar el estilo que tenga el colegio')
        c.post(URL, {'tema': ''})
        self.assertContains(self.panel(self.u_docente), '/iconos/institucional/len-lapiz.webp')

    def test_un_docente_no_cambia_el_del_colegio(self):
        c = self.cliente(self.u_docente)
        self.assertNotContains(c.get(URL), 'estilo inicial de todo el colegio')
        c.post(URL, {'tema': 'ciberpunk', 'todos': '1'})
        self.assertFalse(EstiloIconos.objects.filter(colegio=self.a).exists())

    def test_lo_que_no_existe_no_se_guarda(self):
        c = self.cliente(self.u_docente)
        for malo in ('inventado', '../..', 'anime' if not T.disponible('anime') else 'otro'):
            c.post(URL, {'tema': malo})
        self.assertFalse(EstiloIconos.objects.filter(usuario=self.u_docente).exists())
        r = c.post(URL, {'tema': 'tiza', 'volver': 'https://otro-sitio.com/'})
        self.assertRedirects(r, URL)

    def test_pide_entrar(self):
        self.client.logout()
        self.assertEqual(self.client.get(URL).status_code, 302)

    def test_si_al_estilo_le_falta_un_dibujo_sale_el_clasico(self):
        real = dibujos.existe
        with mock.patch.object(dibujos, 'existe', lambda c, t='': real(c, t) and not (c == 'len-lapiz' and t == 'tiza')):
            self.assertTrue(dibujos.url('len-lapiz', 'tiza').endswith('/iconos/len-lapiz.webp'))
            self.assertTrue(dibujos.url('len-libro', 'tiza').endswith('/iconos/tiza/len-libro.webp'))

    def test_sin_la_tabla_la_pagina_sale(self):
        with mock.patch.object(T, 'elegido', side_effect=RuntimeError('sin migrar')), self.assertLogs('mcolegio.iconos', 'ERROR'):
            self.assertContains(self.panel(self.u_docente), '/iconos/len-lapiz.webp')

    def test_el_blanco_se_lee_sobre_el_color_del_colegio(self):
        self.a.color_topbar, self.a.color_primario = '#FFFFFF', '#1F7A3D'
        self.assertEqual(T.color_institucional(self.a), '#1F7A3D')
        self.a.color_primario = self.a.color_secundario = '#FFE066'
        self.assertEqual(T.color_institucional(self.a), '#193661')
        self.assertEqual(T.color_institucional(None), '#193661')
