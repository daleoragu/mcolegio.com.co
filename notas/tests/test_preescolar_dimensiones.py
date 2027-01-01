"""Boletín de preescolar «por dimensiones» y marca de agua en los PDF."""
import base64
import os
from io import BytesIO
from unittest import mock

from django.core.files.uploadedfile import SimpleUploadedFile
from django.template.loader import render_to_string
from django.utils import timezone
from django.urls import reverse
from PIL import Image

from notas.boletin import dimensiones
from notas.models import (AreaConocimiento, AsignacionDocente, Curso, IndicadorLogroPeriodo, Materia,
                          PonderacionAreaMateria)

from .base import ColegioDePrueba


def png(color=(200, 30, 40, 255), tam=(60, 60)):
    salida = BytesIO()
    Image.new('RGBA', tam, color).save(salida, format='PNG')
    return salida.getvalue()


class DibujosDeLasDimensiones(ColegioDePrueba):

    def test_el_nombre_escoge_el_dibujo(self):
        self.assertEqual(dimensiones.tipo_de_dimension('DIMENSIÓN COGNITIVA'), 'cognitiva')
        self.assertEqual(dimensiones.tipo_de_dimension('Socio-afectiva'), 'socioafectiva')
        self.assertEqual(dimensiones.tipo_de_dimension('ESTÉTICA'), 'estetica')
        self.assertEqual(dimensiones.tipo_de_dimension('Ética y valores'), 'etica')
        self.assertEqual(dimensiones.tipo_de_dimension('Comportamiento'), 'comportamiento')
        self.assertEqual(dimensiones.tipo_de_dimension('Corporal'), 'corporal')
        self.assertEqual(dimensiones.tipo_de_dimension('Exploración del medio'), 'otra')
        self.assertTrue(dimensiones.es_comportamiento('CONVIVENCIA'))

    def test_la_imagen_subida_manda_sobre_el_dibujo(self):
        m = Materia.objects.create(colegio=self.a, nombre='Cognitiva')
        self.assertTrue(dimensiones.imagen_de(m).startswith('data:image/jpeg;base64,'))    # la de fábrica
        m.imagen_boletin = SimpleUploadedFile('cog.png', png(), content_type='image/png')
        m.save()
        self.assertTrue(dimensiones.imagen_de(m).startswith('data:image/png;base64,'))

    def test_la_ilustracion_de_fabrica_manda_sobre_el_svg(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as carpeta:
            with open(f'{carpeta}/socioafectiva.png', 'wb') as f:
                f.write(png())
            dimensiones._ilustracion.cache_clear()
            try:
                with mock.patch.object(dimensiones, '_CARPETA_FABRICA', carpeta):
                    self.assertTrue(dimensiones.dibujo('socioafectiva').startswith('data:image/png;base64,'))
                    self.assertTrue(dimensiones.dibujo('cognitiva').startswith('data:image/svg+xml'))
            finally:
                dimensiones._ilustracion.cache_clear()

    def test_hay_ilustracion_de_fabrica_para_cada_dimension(self):
        for tipo in dimensiones._DIBUJOS:
            self.assertTrue(dimensiones._ilustracion(tipo).startswith('data:image/jpeg;base64,'), tipo)

    def test_el_dibujo_socioafectivo_es_un_abrazo(self):
        svg = dimensiones._DIBUJOS['socioafectiva']
        self.assertIn('M48 46q18-8 40 0', svg)        # el brazo que rodea al compañero


class BoletinPorDimensiones(ColegioDePrueba):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.transicion = Curso.objects.create(colegio=cls.a, nombre='Transición A', grado=0, nivel='PRE',
                                              director_grado=cls.docente)
        area = AreaConocimiento.objects.create(colegio=cls.a, nombre='Dimensiones')
        cls.asigs = []
        for nombre in ('Cognitiva', 'Comunicativa', 'Comportamiento'):
            m = Materia.objects.create(colegio=cls.a, nombre=nombre)
            PonderacionAreaMateria.objects.create(colegio=cls.a, area=area, materia=m, peso_porcentual=0)
            asig = AsignacionDocente.objects.create(colegio=cls.a, docente=cls.docente, materia=m, curso=cls.transicion,
                                                    intensidad_horaria_semanal=6)
            IndicadorLogroPeriodo.objects.create(colegio=cls.a, asignacion=asig, periodo=cls.p1,
                                                 descripcion=f'Indicador de {nombre.lower()}')
            cls.asigs.append(asig)
        cls.nino = cls.crear_estudiante('nico', curso=cls.transicion)

    def pdf(self, formato):
        self.a.formato_boletin_preescolar = formato
        self.a.save()
        capturado = {}

        def falso_render(plantilla, contexto, *a, **k):
            capturado['plantilla'], capturado['contexto'] = plantilla, contexto
            return render_to_string(plantilla, contexto)

        with mock.patch('notas.views.boletin_views.render_to_string', side_effect=falso_render), \
                mock.patch('notas.views.boletin_views.HTML') as html:
            html.return_value.write_pdf.return_value = b'%PDF-falso'
            r = self.cliente(self.rectora).get('/reportes/generar-boletin/',
                                               {'curso_id': self.transicion.id, 'reporte_id': self.p1.id})
        self.assertEqual(r.status_code, 200, r.content[:300])
        capturado['html'] = html.call_args.kwargs.get('string') if html.call_args else ''
        return capturado

    def test_marca_de_agua_por_nivel(self):
        self.a.marca_agua = 'IMAGEN'
        self.a.marca_agua_imagen = SimpleUploadedFile('m.png', png(), content_type='image/png')
        self.a.marca_agua_documentos = {'boletin_preescolar': True, 'boletin_secundaria': False}
        self.a.save()
        self.assertIn('z-index: -1', self.pdf('DIMENSIONES')['html'])
        self.assertIn('z-index: -1', self.pdf('CLASICO')['html'])
        self.a.marca_agua_documentos = {'boletin_preescolar': False, 'boletin_primaria': True}
        self.a.save()
        self.assertNotIn('z-index: -1', self.pdf('DIMENSIONES')['html'])
        self.assertNotIn('z-index: -1', self.pdf('CLASICO')['html'])

    def test_formato_de_siempre(self):
        c = self.pdf('CLASICO')
        self.assertEqual(c['plantilla'], 'notas/boletin/boletin_prescolar_pdf.html')

    def test_formato_por_dimensiones(self):
        c = self.pdf('DIMENSIONES')
        self.assertEqual(c['plantilla'], 'notas/boletin/boletin_prescolar_dimensiones_pdf.html')
        html = c['html']
        for texto in ('COGNITIVA', 'COMUNICATIVA', 'FALLAS', 'HRS', 'Indicador de cognitiva', 'OBSERVACIONES',
                      'Desempeño Superior', 'Desempeño Bajo', 'Pedro Profe', 'data:image/jpeg;base64,'):
            self.assertIn(texto.lower(), html.lower(), texto)
        # Comportamiento: sin fallas ni horas, solo docente y desempeño.
        bloque = html.lower().split('comportamiento</td>')[0].rsplit('<table class="dim">', 1)[1]
        self.assertNotIn('fallas', bloque)
        if os.environ.get('GUARDAR_PDF_PRUEBA'):
            from weasyprint import HTML
            HTML(string=html, base_url='/').write_pdf(os.environ['GUARDAR_PDF_PRUEBA'])

    def test_nota_y_puesto_opcional(self):
        from decimal import Decimal
        from notas.models import Calificacion
        sara = self.crear_estudiante('sara', curso=self.transicion)
        for est, valor in ((self.nino, '4.8'), (sara, '3.5')):
            for asig in self.asigs[:2]:
                Calificacion.objects.create(colegio=self.a, estudiante=est, materia=asig.materia, periodo=self.p1,
                                            tipo_nota='PROM_PERIODO', valor_nota=Decimal(valor), docente=self.docente)
        html = self.pdf('DIMENSIONES')['html']
        self.assertNotIn('PUESTO:', html)
        self.assertNotIn('>NOTA<', html)
        self.a.diseno_preescolar = {'puesto': True}
        self.a.save()
        html = self.pdf('DIMENSIONES')['html']
        for texto in ('>NOTA<', '4,8', '3,5', 'PROMEDIO DEL PERIODO:', 'PUESTO:</strong> 1', 'PUESTO:</strong> 2'):
            self.assertIn(texto, html, texto)
        self.assertTrue(dimensiones.diseno(self.a)['puesto'])
        self.assertFalse(dimensiones.limpiar_diseno({})['puesto'])


class MarcaDeAgua(ColegioDePrueba):

    def test_sin_marca_no_sale(self):
        self.assertFalse(any(self.a.marca_agua_para.values()))
        html = render_to_string('notas/fragmentos/marca_agua_pdf.html', {'colegio': self.a})
        self.assertNotIn('<img', html)

    def test_imagen_propia_aclarada(self):
        self.a.marca_agua = 'IMAGEN'
        self.a.marca_agua_opacidad = 10
        self.a.marca_agua_imagen = SimpleUploadedFile('m.png', png(), content_type='image/png')
        self.a.save()
        uri = self.a.marca_agua_imagen_png
        self.assertTrue(uri.startswith('data:image/png;base64,'))
        img = Image.open(BytesIO(base64.b64decode(uri.split(',', 1)[1])))
        self.assertEqual(img.getpixel((5, 5))[3], 25)          # 255 × 10 %
        self.assertTrue(self.a.marca_agua_para['boletin_secundaria'])
        self.assertFalse(self.a.marca_agua_para['observador'])

    def test_sale_en_el_certificado_y_respeta_los_documentos(self):
        self.a.marca_agua = 'IMAGEN'
        self.a.marca_agua_imagen = SimpleUploadedFile('m.png', png(), content_type='image/png')
        self.a.save()
        from certificados.logica import emitir
        cert = emitir(self.estudiantes[0], 'ESTUDIO')
        contexto = {'cert': cert, 'c': cert.contenido, 'colegio': self.a, 'qr': '', 'url_verificar': ''}
        self.assertIn('z-index: -1', render_to_string('certificados/pdf_estudio.html', contexto))
        self.a.marca_agua_documentos = {'certificado': False}
        self.a.save()
        self.assertNotIn('z-index: -1', render_to_string('certificados/pdf_estudio.html', contexto))

    def test_se_configura_en_encabezado(self):
        r = self.cliente(self.rectora).post(reverse('notas:encabezado_documentos'), {
            'alto_logos_pdf': 65, 'marca_agua': 'IMAGEN', 'marca_agua_opacidad': 15, 'marca_agua_tamano': 60,
            'marca_agua_imagen': SimpleUploadedFile('m.png', png(), content_type='image/png'),
            'formato_boletin_preescolar': 'DIMENSIONES', 'mostrar_foto_estudiante_boletin': 'on',
            **{f'linea_encabezado_{k}_fuente': 'Helvetica' for k in range(1, 6)},
            **{f'linea_encabezado_{k}_tamano': 9 for k in range(1, 6)},
        })
        self.assertEqual(r.status_code, 302, r.content.decode()[:2000])
        self.a.refresh_from_db()
        self.assertEqual(self.a.marca_agua, 'IMAGEN')
        self.assertEqual(self.a.marca_agua_opacidad, 15)
        self.assertEqual(self.a.formato_boletin_preescolar, 'DIMENSIONES')
        self.assertTrue(self.a.mostrar_foto_estudiante_boletin)
        # En qué documentos sale ya no se escoge aquí sino en «Documentos»: quedan los de fábrica.
        self.assertTrue(self.a.marca_agua_para['boletin_primaria'])
        self.assertFalse(self.a.marca_agua_para['observador'])

    def test_escudo_sin_escudo_no_se_acepta(self):
        r = self.cliente(self.rectora).post(reverse('notas:encabezado_documentos'), {
            'alto_logos_pdf': 65, 'marca_agua': 'ESCUDO', 'marca_agua_opacidad': 15, 'marca_agua_tamano': 60,
            'formato_boletin_preescolar': 'CLASICO',
            **{f'linea_encabezado_{k}_fuente': 'Helvetica' for k in range(1, 6)},
            **{f'linea_encabezado_{k}_tamano': 9 for k in range(1, 6)},
        })
        self.assertEqual(r.status_code, 200)
        self.a.refresh_from_db()
        self.assertEqual(self.a.marca_agua, '')


class CertificadoEstiloCertifica(ColegioDePrueba):

    def test_estilo_certifica_con_solicitante_y_ano_siguiente(self):
        from certificados.logica import emitir
        from certificados.models import ConfiguracionCertificados
        conf = ConfiguracionCertificados.de(self.a)
        conf.estilo_estudio = 'CERTIFICA'
        conf.encabezado_certifica = 'La suscrita rectora del Colegio A'
        conf.save()
        self.a.ciudad = 'Honda'
        self.a.save()
        cert = emitir(self.estudiantes[0], 'ESTUDIO', solicitante='la madre de familia, Sra. Marta Prueba',
                      siguiente=True)
        self.assertEqual(cert.ano_lectivo, cert.contenido['ano'])
        self.assertEqual(cert.contenido['grado'], 'Séptimo')
        html = render_to_string('certificados/pdf_estudio.html', {
            'cert': cert, 'c': cert.contenido, 'colegio': self.a, 'qr': '', 'url_verificar': ''})
        self.assertIn('LA SUSCRITA RECTORA DEL COLEGIO A', html)
        self.assertIn('CERTIFICA:', html)
        self.assertIn('se expide a solicitud de la madre de familia, Sra. Marta Prueba', html)
        mes = ('enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'
               .split()[timezone.localdate().month - 1])
        self.assertIn(f'Honda, {mes}', html)
        self.assertNotIn('Se expide en', html)

    def test_por_defecto_sigue_igual(self):
        from certificados.logica import emitir
        cert = emitir(self.estudiantes[0], 'ESTUDIO')
        html = render_to_string('certificados/pdf_estudio.html', {
            'cert': cert, 'c': cert.contenido, 'colegio': self.a, 'qr': '', 'url_verificar': ''})
        self.assertIn('HACE CONSTAR', html)
        self.assertIn('Se expide en', html)
        self.assertNotIn('a solicitud de', html)

    def test_desde_la_pantalla(self):
        est = self.estudiantes[1]
        r = self.cliente(self.rectora).post(reverse('certificados:generar', args=[est.id]),
                                            {'tipo': 'ESTUDIO', 'siguiente': '0', 'solicitante': 'el acudiente'})
        self.assertEqual(r.status_code, 302)
        cert = est.certificados.get()
        self.assertEqual(cert.contenido['solicitante'], 'el acudiente')


class DocumentosDelColegio(ColegioDePrueba):
    """La página «Documentos»: marca de agua por documento (boletines por nivel) y firma del director."""

    def test_la_clave_vieja_vale_para_los_tres_niveles(self):
        self.a.marca_agua = 'ESCUDO'
        self.a.marca_agua_documentos = {'boletin': False, 'certificado': True}
        self.assertEqual(self.a.marca_agua_boletin, {'PRE': False, 'PRI': False, 'BAS': False, 'MED': False})
        self.a.marca_agua_documentos = {'boletin': False, 'boletin_primaria': True}
        self.assertEqual(self.a.marca_agua_boletin, {'PRE': False, 'PRI': True, 'BAS': False, 'MED': False})
        self.a.marca_agua = ''
        self.assertFalse(any(self.a.marca_agua_boletin.values()))
        self.assertTrue(self.a.marca_agua_elegida['boletin_primaria'])     # lo escogido se conserva

    def test_la_pagina_lista_los_documentos(self):
        r = self.cliente(self.rectora).get(reverse('notas:documentos_colegio'))
        self.assertEqual(r.status_code, 200)
        for texto in ('Boletín de preescolar', 'Boletín de básica primaria', 'Boletín de básica secundaria y media',
                      'Informe parcial', 'Observador del estudiante', 'Carné estudiantil',
                      'name="marca_doc_boletin_preescolar"', 'name="firma_director_boletin"',
                      'Todavía no ha escogido la imagen'):
            self.assertContains(r, texto)
        self.assertContains(r, 'name="firma_director_boletin"', count=1)    # primaria y secundaria comparten
        self.assertEqual(self.cliente(self.u_docente).get(reverse('notas:documentos_colegio')).status_code, 403)

    def test_guardar(self):
        self.a.firmas_director = {'libro': True}
        self.a.save()
        r = self.cliente(self.rectora).post(reverse('notas:documentos_colegio'), {
            'marca_doc_boletin_preescolar': 'on', 'marca_doc_observador': 'on', 'firma_director_preescolar': 'on'})
        self.assertEqual(r.status_code, 302)
        self.a.refresh_from_db()
        elegida = self.a.marca_agua_elegida
        self.assertTrue(elegida['boletin_preescolar'])
        self.assertFalse(elegida['boletin_primaria'])
        self.assertFalse(elegida['boletin_secundaria'])
        self.assertTrue(elegida['observador'])
        self.assertFalse(elegida['certificado'])
        self.assertTrue(self.a.firma_director['preescolar'])
        self.assertFalse(self.a.firma_director['boletin'])

    def test_plantillas_con_marca(self):
        from django.template.loader import get_template
        for plantilla in ('certificados/libro_pdf.html', 'actas/acta_pdf.html', 'piar/_pdf_base.html',
                          'acuerdos/pdf.html', 'notas/boletin/boletin_pdf.html', 'notas/boletin/boletin_final_pdf.html',
                          'notas/boletin/boletin_prescolar_final_pdf.html'):
            get_template(plantilla)
        self.assertIn('marca_agua_pdf', open(get_template('certificados/libro_pdf.html').origin.name).read())


class RectorORectora(ColegioDePrueba):

    def test_el_certificado_dice_rectora(self):
        from certificados.logica import emitir
        from certificados.models import ConfiguracionCertificados
        self.a.trato_rector = 'F'
        self.a.save()
        conf = ConfiguracionCertificados.de(self.a)
        conf.firma_nombre = 'Marta Gómez'
        conf.save()
        cert = emitir(self.estudiantes[0], 'ESTUDIO')
        self.assertEqual(cert.contenido['firma_cargo'], 'Rectora')
        self.assertEqual(cert.contenido['suscrito'], 'La suscrita rectora')
        contexto = {'cert': cert, 'c': cert.contenido, 'colegio': self.a, 'qr': '', 'url_verificar': ''}
        html = render_to_string('certificados/pdf_estudio.html', contexto)
        self.assertIn('La suscrita rectora de', html)
        self.assertNotIn('suscrito(a)', html)

    def test_sin_especificar_y_otro_cargo(self):
        from certificados.logica import cargo_y_suscrito
        from certificados.models import ConfiguracionCertificados
        conf = ConfiguracionCertificados.de(self.a)
        self.assertEqual(cargo_y_suscrito(conf, self.a), ('Rector(a)', 'El(la) suscrito(a) rector(a)'))
        self.a.trato_rector = 'M'
        self.assertEqual(cargo_y_suscrito(conf, self.a), ('Rector', 'El suscrito rector'))
        conf.firma_cargo = 'Secretaria académica'
        self.assertEqual(cargo_y_suscrito(conf, self.a)[0], 'Secretaria académica')

    def test_se_guarda_desde_documentos(self):
        r = self.cliente(self.rectora).post(reverse('notas:documentos_colegio'),
                                            {'accion': 'rectoria', 'nombre_rector': 'Marta Gómez', 'trato_rector': 'F'})
        self.assertEqual(r.status_code, 302)
        self.a.refresh_from_db()
        self.assertEqual((self.a.nombre_rector, self.a.cargo_rector), ('Marta Gómez', 'Rectora'))

    def test_se_guarda_desde_certificados(self):
        c = self.cliente(self.rectora)
        r = c.get('/certificados/configuracion/')
        self.assertContains(r, 'name="trato_rector"')
        from certificados.models import ConfiguracionCertificados
        form = r.context['form']
        datos = {k: v for k, v in form.initial.items() if v is not None and not isinstance(v, bool)}
        datos.update({k: 'on' for k, v in form.initial.items() if v is True})
        datos['trato_rector'] = 'M'
        r = c.post('/certificados/configuracion/', datos)
        self.assertEqual(r.status_code, 302, r.content.decode()[:1500])
        self.a.refresh_from_db()
        self.assertEqual(self.a.trato_rector, 'M')
        self.assertTrue(ConfiguracionCertificados.objects.filter(colegio=self.a).exists())
