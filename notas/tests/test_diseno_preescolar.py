"""Diseño del boletín de preescolar: opciones del colegio y diseño propio."""
import os
from unittest import mock

from django.urls import reverse

from notas.boletin import dimensiones

from .base import ColegioDePrueba
from .test_preescolar_dimensiones import BoletinPorDimensiones


class OpcionesDelDiseno(ColegioDePrueba):

    def test_por_defecto_es_como_antes(self):
        dz = dimensiones.diseno(self.a)
        self.assertTrue(dz['docente'] and dz['fallas'] and dz['horas'] and dz['carita'] and dz['texto'])
        self.assertEqual((dz['n_columnas'], dz['colspan_texto'], dz['alto_imagen']), (6, 5, 88))

    def test_limpia_lo_que_no_conoce(self):
        d = dimensiones.limpiar_diseno({'desempeno': 'RARO', 'color': 'red;x', 'por_fila': '9', 'titulo': ' a  b ',
                                        'otra': 1})
        self.assertEqual((d['desempeno'], d['color'], d['por_fila'], d['titulo']), ('CARITA_TEXTO', '', 1, 'a b'))
        self.assertNotIn('otra', d)

    def test_columnas_y_sin_imagen(self):
        self.a.diseno_preescolar = {'docente': False, 'horas': False, 'fallas': True, 'desempeno': 'TEXTO',
                                    'imagen': 'NINGUNA'}
        dz = dimensiones.diseno(self.a)
        self.assertEqual((dz['n_columnas'], dz['colspan_texto'], dz['con_imagen']), (3, 3, False))

    def test_pantalla_guarda_y_muestra(self):
        c = self.cliente(self.rectora)
        url = reverse('notas:diseno_preescolar')
        self.assertContains(c.get(url), 'Qué columnas salen')
        r = c.post(url, {'accion': 'guardar', 'formato': 'DIMENSIONES', 'fallas': 'on', 'desempeno': 'LETRA',
                         'imagen': 'PEQUENA', 'por_fila': '2', 'indicadores': 'REDACTADOS', 'color': '#1F3A68',
                         'titulo': 'Informe descriptivo', 'leyenda': 'on'})
        self.assertEqual(r.status_code, 302)
        self.a.refresh_from_db()
        self.assertEqual(self.a.formato_boletin_preescolar, 'DIMENSIONES')
        dz = dimensiones.diseno(self.a)
        self.assertEqual((dz['docente'], dz['fallas'], dz['letra'], dz['por_fila'], dz['color'], dz['redactar']),
                         (False, True, True, 2, '#1f3a68', True))
        with mock.patch('weasyprint.HTML') as html:
            html.return_value.write_pdf.return_value = b'%PDF-muestra'
            r = c.post(url, {'accion': 'muestra', 'desempeno': 'CARITA', 'imagen': 'GRANDE', 'por_fila': '1'})
        self.assertEqual(r['Content-Type'], 'application/pdf')
        cuerpo = html.call_args.kwargs['string']
        self.assertIn('Dimensión Socioafectiva', cuerpo)
        self.assertIn('max-height: 120px', cuerpo)
        self.a.refresh_from_db()
        self.assertEqual(dimensiones.diseno(self.a)['desempeno'], 'LETRA')     # la muestra no guarda
        if os.environ.get('GUARDAR_MUESTRA'):
            from weasyprint import HTML
            HTML(string=cuerpo, base_url='/').write_pdf(os.environ['GUARDAR_MUESTRA'])

    def test_por_areas_sin_imagenes(self):
        self.assertEqual(dimensiones.diseno(self.a)['nombre_bloque'], 'Dimensión')
        c = self.cliente(self.rectora)
        url = reverse('notas:diseno_preescolar')
        self.assertContains(c.get(url), 'Por áreas, sin imágenes')
        c.post(url, {'accion': 'guardar', 'formato': 'DIMENSIONES', 'etiqueta': 'AREA', 'imagen': 'NINGUNA',
                     'desempeno': 'TEXTO', 'por_fila': '1'})
        self.a.refresh_from_db()
        dz = dimensiones.diseno(self.a)
        self.assertEqual((dz['etiqueta'], dz['nombre_bloque'], dz['con_imagen']), ('AREA', 'Área', False))
        self.assertEqual(dimensiones.limpiar_diseno({'etiqueta': 'RARA'})['etiqueta'], 'DIMENSION')

    def test_solo_administracion(self):
        self.assertEqual(self.cliente(self.u_docente).get(reverse('notas:diseno_preescolar')).status_code, 403)

    def test_diseno_propio_del_colegio(self):
        self.assertEqual(dimensiones.plantilla(self.a), 'notas/boletin/boletin_prescolar_dimensiones_pdf.html')
        from django.template import TemplateDoesNotExist
        with mock.patch('django.template.loader.get_template') as gt:
            gt.return_value = object()
            self.assertEqual(dimensiones.plantilla(self.a), 'notas/boletin/colegios/a/boletin_prescolar_dimensiones_pdf.html')
            gt.side_effect = TemplateDoesNotExist('x')
            self.assertEqual(dimensiones.plantilla(self.a), 'notas/boletin/boletin_prescolar_dimensiones_pdf.html')


class BoletinConDiseno(BoletinPorDimensiones):
    """El boletín real respeta el diseño."""

    def test_sin_docente_ni_horas_con_letras_y_dos_por_fila(self):
        self.a.diseno_preescolar = {'docente': False, 'horas': False, 'desempeno': 'LETRA', 'por_fila': 2,
                                    'color': '#0a7d3b', 'titulo': 'Informe descriptivo'}
        self.a.save()
        html = self.pdf('DIMENSIONES')['html']
        self.assertNotIn('>DOCENTE<', html)
        self.assertNotIn('>HRS<', html)
        self.assertIn('class="rejilla"', html)
        self.assertIn('INFORME DESCRIPTIVO', html)
        self.assertIn('#0a7d3b', html)
        self.assertIn('Bj</strong> =', html)

    def test_por_areas_sin_imagen(self):
        self.a.diseno_preescolar = {'etiqueta': 'AREA', 'imagen': 'NINGUNA'}
        self.a.save()
        html = self.pdf('DIMENSIONES')['html']
        self.assertIn('>ÁREA<', html)
        self.assertNotIn('>DIMENSIÓN<', html)
        self.assertNotIn('class="col-img"', html)

    # Las pruebas heredadas ya corren en su clase.
    test_marca_de_agua_por_nivel = test_formato_de_siempre = test_formato_por_dimensiones = None
