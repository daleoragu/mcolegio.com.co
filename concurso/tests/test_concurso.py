"""Concurso docente: quién entra, preguntas por ruta, progreso limpio, banco e importación."""
import io
import json
import re

from django.contrib.auth.models import User
from django.test import TestCase

from concurso.banco import BASE, cargar_base, plantilla_excel
from concurso.models import RUTAS, Pregunta, ProgresoConcurso
from concurso.views import limpiar


class BaseDePreguntas(TestCase):
    def test_preguntas_base_bien_formadas(self):
        datos = json.loads(BASE.read_text(encoding='utf-8'))
        self.assertGreaterEqual(len(datos), 60)
        for p in datos:
            self.assertEqual(len(p['opciones']), 4, p['clave'])
            self.assertIn(p['correcta'], range(4))
            self.assertTrue(set(p['rutas']) <= set(RUTAS), p['clave'])
            for r in p['rutas']:
                self.assertIn(p['componente'], RUTAS[r]['componentes'], p['clave'])

    def test_la_migracion_las_cargo_y_no_se_duplican(self):
        n = Pregunta.objects.count()
        self.assertGreaterEqual(n, 60)
        self.assertEqual(cargar_base(), 0)
        self.assertEqual(Pregunta.objects.count(), n)

    def test_guias_ampliadas_con_practica(self):
        from concurso.models import Guia
        from concurso.texto import a_html
        g = Guia.objects.get(clave='bas01')
        self.assertIn('## Practique', g.contenido)
        html = a_html(g.contenido)
        self.assertIn('<details class="cd-practica">', html)
        self.assertNotIn('<script', a_html('?? <script>x</script> || y'))

    def test_banco_de_unidades_comunes(self):
        import json
        from concurso.banco import COMUNES
        from concurso.models import fuentes
        datos = json.loads(COMUNES.read_text(encoding='utf-8'))
        self.assertGreaterEqual(len(datos), 160)
        for q in datos:
            self.assertEqual(len(set(q['opciones'])), 4, q['clave'])
            self.assertEqual(len(q['por_que']), 4, q['clave'])
            self.assertTrue(all(q['por_que']) and q['pistas'] and q['explicacion'], q['clave'])
        self.assertEqual(Pregunta.objects.filter(clave__in=[q['clave'] for q in datos]).count(), len(datos))
        # Las heredan los demás cursos: un docente de lenguaje ve los casos situacionales del docente de aula.
        fu = set(fuentes('lenguaje', 'situacional'))
        nuevas = [p for p in Pregunta.objects.filter(clave__startswith='si2-') if set(p.lista_rutas()) & fu]
        self.assertGreaterEqual(len(nuevas), 20)

    def test_banco_de_areas_segundo_lote(self):
        import json
        from collections import Counter
        from concurso.banco import AREAS_2, AREAS_3
        datos = [q for a in (AREAS_2, AREAS_3) for q in json.loads(a.read_text(encoding='utf-8'))]
        for q in datos:
            self.assertEqual(len(set(q['opciones'])), 4, q['clave'])
            self.assertTrue(all(q['por_que']) and q['pistas'], q['clave'])
        por_area = Counter(p.componente for p in Pregunta.objects.filter(clave__in=[q['clave'] for q in datos]))
        self.assertEqual(set(por_area.values()), {20})
        for comp in por_area:
            self.assertGreaterEqual(Pregunta.objects.filter(componente=comp, activa=True).count(), 68, comp)

    def test_banco_pedagogico_segundo_lote(self):
        import json
        from collections import Counter
        from concurso.banco import PEDAGOGICA_2
        from concurso.models import fuentes
        datos = json.loads(PEDAGOGICA_2.read_text(encoding='utf-8'))
        self.assertEqual(Pregunta.objects.filter(clave__in=[q['clave'] for q in datos]).count(), len(datos))
        # Ningún tema de la unidad queda con menos de 5 preguntas.
        temas = Counter(Pregunta.objects.filter(componente='pedagogica', activa=True).values_list('tema', flat=True))
        self.assertGreaterEqual(min(temas.values()), 5, temas)
        # La respuesta correcta no se delata por ser la opción más larga.
        largas = sum(1 for q in datos if len(q['opciones'][q['correcta']]) > max(len(o) for i, o in enumerate(q['opciones']) if i != q['correcta']))
        self.assertLessEqual(largas, len(datos) // 3)
        # Las ven también los docentes de las demás áreas.
        fu = set(fuentes('sociales', 'pedagogica'))
        self.assertTrue(all(set(q['rutas']) & fu for q in datos))

    def test_la_correcta_no_es_siempre_la_mas_larga(self):
        import json
        from concurso.banco import AREAS_2, AREAS_3, BANCO_4, BANCO_5, BANCO_6, COMUNES, PEDAGOGICA_2
        for archivo in (COMUNES, AREAS_2, AREAS_3, PEDAGOGICA_2, BANCO_4, BANCO_5, BANCO_6):
            datos = json.loads(archivo.read_text(encoding='utf-8'))
            largas = [q for q in datos if len(q['opciones'][q['correcta']]) > max(len(o) for i, o in enumerate(q['opciones']) if i != q['correcta'])]
            self.assertLessEqual(len(largas), len(datos) // 3, archivo.name)
            # Y en la base quedan las opciones del archivo.
            q = datos[-1]
            self.assertEqual(Pregunta.objects.get(clave=q['clave']).opcion_a, q['opciones'][0])

    def test_cada_tema_con_preguntas_tiene_su_guia(self):
        # Ningún tema debe quedar «En preparación»: si hay preguntas de un tema, hay una guía de ese tema en su unidad.
        from concurso.models import Guia
        temas = set(Guia.objects.filter(activa=True).values_list('seccion', 'tema'))
        faltan = {(c, t) for c, t in Pregunta.objects.values_list('componente', 'tema') if (c, t) not in temas}
        self.assertEqual(faltan, set())


class Acceso(TestCase):
    def setUp(self):
        self.doc = User.objects.create_user('profe', password='x')

    def test_docente_entra_y_ve_las_rutas(self):
        self.client.force_login(self.doc)
        r = self.client.get('/concurso/')
        self.assertContains(r, 'Concurso docente')
        self.assertContains(r, 'Docente de matemáticas')
        self.assertContains(r, 'Capacitaciones</a>')       # la miga del espacio Capacitaciones
        self.assertNotContains(r, 'Banco de preguntas</a>')
        d = self.client.get('/concurso/preguntas/matematicas/').json()['preguntas']
        comps = {q['c'] for q in d}
        self.assertEqual(comps, {'basicas', 'lectura', 'pedagogica', 'disciplinar', 'normativa', 'situacional'})
        self.assertEqual(self.client.get('/concurso/preguntas/inventada/').status_code, 404)

    def test_cuadernillo_de_la_unidad(self):
        from django.urls import reverse
        self.client.force_login(self.doc)
        r = self.client.get(reverse('concurso:cuadernillo', args=['coordinador', 'gestion']), {'n': 3})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Clave de respuestas')
        self.assertContains(r, 'Fondos de Servicios Educativos y gratuidad')
        self.assertContains(r, 'class="cq-pr"')            # la práctica de la guía, con su respuesta, en papel
        self.assertNotContains(r, '<details')
        bloques, clave = r.context['unidades'][0]['bloques'], r.context['clave']
        self.assertEqual(len(clave), sum(len(b['practica']) for b in bloques))
        self.assertTrue(all(len(b['practica']) <= 3 for b in bloques))
        # La unidad debe ser de la capacitación pedida.
        self.assertEqual(self.client.get(reverse('concurso:cuadernillo', args=['matematicas', 'gestion'])).status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get(reverse('concurso:cuadernillo', args=['coordinador', 'gestion'])).status_code, 302)

    def test_cuadernillo_del_curso_completo(self):
        from django.urls import reverse
        from concurso.models import RUTAS
        self.client.force_login(self.doc)
        r = self.client.get(reverse('concurso:cuadernillo_curso', args=['coordinador']), {'n': 1})
        self.assertEqual(r.status_code, 200)
        us = r.context['unidades']
        self.assertGreater(len(us), 3)
        self.assertTrue({u['id'] for u in us} <= set(RUTAS['coordinador']['componentes']))
        self.assertEqual(len(r.context['clave']), sum(len(b['practica']) for u in us for b in u['bloques']))
        self.assertEqual([c['num'] for c in r.context['clave']], list(range(1, len(r.context['clave']) + 1)))
        self.assertContains(r, 'Cuadernillo del curso completo')
        self.assertNotContains(r, '<details')
        self.assertEqual(self.client.get(reverse('concurso:cuadernillo_curso', args=['inventada'])).status_code, 404)

    def test_sin_sesion_va_al_login(self):
        self.assertEqual(self.client.get('/concurso/').status_code, 302)

    def test_estudiante_no_entra(self):
        from notas.models import Colegio, Estudiante
        col = Colegio.objects.create(nombre='Colegio Prueba', slug='prueba')
        u = User.objects.create_user('alumno', password='x')
        Estudiante.objects.create(colegio=col, user=u)
        self.client.force_login(u)
        self.assertEqual(self.client.get('/concurso/').status_code, 404)

    def test_banco_solo_superusuario(self):
        self.client.force_login(self.doc)
        self.assertEqual(self.client.get('/concurso/banco/').status_code, 404)
        jefe = User.objects.create_superuser('jefe', password='x')
        self.client.force_login(jefe)
        self.assertContains(self.client.get('/concurso/banco/'), 'Banco de preguntas del concurso')


class Progreso(TestCase):
    def test_limpiar(self):
        d = limpiar({'p': {'5': {'c': 9, 'n': '2026-12-20', 'a': 50, 'i': 3}, 'x': {'c': 1}, '7': 'mal'},
                     'sim': [{'f': '2026-12-19', 'r': 'matematicas', 'n': 40, 'a': 99, 's': 1800, 'comp': {'disciplinar': [9, 5], 'otro': [1, 1]}},
                             {'r': 'hacker'}],
                     'dias': {'2026-12-19': 12, 'nada': 3}, 'ruta': 'coordinador', 'extra': 1})
        self.assertEqual(d['p'], {'5': {'c': 5, 'n': '2026-12-20', 'a': 3, 'i': 3}})
        self.assertEqual(d['sim'], [{'f': '2026-12-19', 'r': 'matematicas', 'n': 40, 'a': 40, 's': 1800, 'comp': {'disciplinar': [5, 5]}}])
        self.assertEqual(d['dias'], {'2026-12-19': 12})
        self.assertEqual(d['ruta'], 'coordinador')
        self.assertEqual(limpiar('basura')['p'], {})

    def test_guardar(self):
        u = User.objects.create_user('profe2', password='x')
        self.client.force_login(u)
        r = self.client.post('/concurso/guardar/', json.dumps({'p': {'1': {'c': 1, 'n': '2026-12-21', 'a': 1, 'i': 1}}}), content_type='application/json')
        self.assertTrue(r.json()['ok'])
        self.assertEqual(ProgresoConcurso.objects.get(usuario=u).datos['p']['1']['a'], 1)


class Banco(TestCase):
    def setUp(self):
        self.jefe = User.objects.create_superuser('jefe', password='x')
        self.client.force_login(self.jefe)

    def test_crear_y_editar(self):
        datos = {'rutas': ['coordinador'], 'componente': 'gestion', 'tema': 'Prueba', 'contexto': '', 'enunciado': '¿Pregunta nueva?',
                 'opcion_a': 'a', 'opcion_b': 'b', 'opcion_c': 'c', 'opcion_d': 'd', 'correcta': 'C', 'dificultad': '1',
                 'activa': '1', 'explicacion': 'Porque sí.', 'accion': 'guardar'}
        self.assertEqual(self.client.post('/concurso/banco/nueva/', datos).status_code, 302)
        p = Pregunta.objects.get(enunciado='¿Pregunta nueva?')
        self.assertEqual((p.rutas, p.correcta, p.dificultad), ('coordinador', 'C', 1))
        datos['opcion_d'] = ''
        r = self.client.post(f'/concurso/banco/{p.pk}/', datos)
        self.assertContains(r, 'Revise')

    def test_importar_plantilla(self):
        from openpyxl import load_workbook
        wb = load_workbook(io.BytesIO(plantilla_excel()))
        ws = wb['Preguntas']
        ws.append(['coordinador matematicas', 'Competencias básicas: lectura crítica', 'Tema', '', '¿Otra?', '1', '2', '3', '4', 'd', '', 3])
        ws.append(['matematicas', 'nada', '', '', '¿Mala?', '1', '2', '3', '4', 'A', '', 1])
        salida = io.BytesIO()
        wb.save(salida)
        salida.seek(0)
        salida.name = 'preguntas.xlsx'
        r = self.client.post('/concurso/banco/importar/', {'archivo': salida}, follow=True)
        self.assertContains(r, '2 pregunta(s) agregadas')
        self.assertContains(r, 'Fila 4')
        p = Pregunta.objects.get(enunciado='¿Otra?')
        self.assertEqual((p.componente, p.correcta, p.rutas), ('lectura', 'D', 'coordinador matematicas'))


class GuiasYDocumentos(TestCase):
    def setUp(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        self.Subir = SimpleUploadedFile
        self.doc = User.objects.create_user('profe2', password='x')
        self.jefe = User.objects.create_superuser('jefe2', password='x')

    def test_guias_base_cubren_todos_los_temas(self):
        from concurso.banco import GUIAS_BASE, cargar_guias
        from concurso.models import Guia
        datos = json.loads(GUIAS_BASE.read_text(encoding='utf-8'))
        temas = {(g['seccion'], g['tema']) for g in datos}
        for p in json.loads(BASE.read_text(encoding='utf-8')):
            self.assertIn((p['componente'], p['tema']), temas, p['clave'])
        self.assertEqual(Guia.objects.filter(clave__in=[g['clave'] for g in datos]).count(), len(datos))
        self.assertEqual(cargar_guias(), 0)

    def test_ningun_tema_de_matematicas_queda_sin_guia(self):
        """Todos los temas del curso de matemáticas tienen guía (ya ninguno sale «En preparación»)."""
        from concurso.models import Guia
        from concurso.views import _resumen_rutas
        con_guia = {f'{g.seccion}|{g.tema}' for g in Guia.objects.filter(activa=True).exclude(tema='')}
        mat = next(r for r in _resumen_rutas() if r['id'] == 'matematicas')
        faltan = [f"{c['id']}|{t}" for c in mat['componentes'] for t in c['temas'] if f"{c['id']}|{t}" not in con_guia]
        self.assertEqual(faltan, [])
        self.assertTrue(Guia.objects.filter(clave='cmn04', tema='Evaluación y promoción (Decreto 1290)').exists())

    def test_tablas_en_las_guias(self):
        from concurso.texto import a_html
        h = a_html('Antes\n| Tipo | Qué es |\n|---|---|\n| I | **leve** <b>x</b> |\n| II | repetida |\n\nDespués')
        self.assertIn('<div class="cd-tabla"><table><thead><tr><th>Tipo</th><th>Qué es</th></tr></thead>', h)
        self.assertIn('<td><strong>leve</strong> &lt;b&gt;x&lt;/b&gt;</td>', h)
        self.assertEqual(h.count('<tr>'), 3)
        self.assertIn('<p>Antes</p>', h)
        self.assertIn('<p>Después</p>', h)
        self.assertNotIn('<table>', a_html('Un | suelto | en el texto'))

    def test_texto_seguro(self):
        from concurso.texto import a_html
        h = a_html('## Hola\n<script>alert(1)</script> **fuerte**\n\n- uno\n- dos\n\n> nota')
        self.assertNotIn('<script>', h)
        self.assertIn('&lt;script&gt;', h)
        self.assertIn('<h3>Hola</h3>', h)
        self.assertIn('<strong>fuerte</strong>', h)
        self.assertIn('<ul><li>uno</li><li>dos</li></ul>', h)
        self.assertIn('cd-destacado', h)
        # enlaces: externos en pestaña nueva; internos solo dentro de /concurso/ (nunca a otro sitio)
        h = a_html('[PDF](https://www.mineducacion.gov.co/a.pdf) · [Ley 1732](/concurso/normas/ley-1732-2014/)')
        self.assertIn('<a href="https://www.mineducacion.gov.co/a.pdf" target="_blank"', h)
        self.assertIn('<a href="/concurso/normas/ley-1732-2014/">Ley 1732</a>', h)
        for malo in ('[x](//otro.com/concurso/)', '[x](/concurso//otro.com)', '[x](/\\otro.com)', '[x](javascript:alert(1))',
                     '[x](/cuentas/salir/)', '[x](/concurso/a"onclick="b)'):
            self.assertNotIn('<a ', a_html(malo), malo)

    def test_docente_ve_guias_de_su_ruta(self):
        from concurso.models import Guia
        self.client.force_login(self.doc)
        r = self.client.get('/concurso/guias/?ruta=coordinador')
        self.assertContains(r, 'El rol del coordinador')
        self.assertNotContains(r, 'Didáctica de las matemáticas')
        r = self.client.get('/concurso/guias/?ruta=matematicas')
        self.assertContains(r, 'Didáctica de las matemáticas')
        g = Guia.objects.get(clave='mat04')
        r = self.client.get(f'/concurso/guias/{g.pk}/')
        self.assertContains(r, 'Teorema de Pitágoras')
        self.assertContains(r, 'Hacer el reto del tema')
        self.assertEqual(self.client.get(f'/concurso/guias/{g.pk}/editar/').status_code, 404)
        # el inicio lleva el mapa de guías para enlazarlas desde las preguntas
        self.assertContains(self.client.get('/concurso/'), 'disciplinar|Geometr')

    def test_guias_como_libro_estante_indice_y_paginas(self):
        import json as _json
        from concurso.models import Guia, ProgresoConcurso
        self.client.force_login(self.doc)
        r = self.client.get('/concurso/guias/?ruta=etica')
        self.assertContains(r, 'class="lb-estante"')
        self.assertContains(r, 'Saberes de ética y valores humanos')
        self.assertContains(r, '0 de 8 leídas')
        self.assertNotContains(r, 'cd-guia-tarjeta')
        g1, g2 = Guia.objects.get(clave='eti01'), Guia.objects.get(clave='eti02')
        self.assertContains(r, f'href="/concurso/guias/{g1.pk}/?ruta=etica" aria-label="Abrir el libro Saberes de')
        # leer una lección: el estante la cuenta y el libro abre en la siguiente sin leer
        self.client.post('/concurso/tiempo/', _json.dumps({'guia': g1.pk}), content_type='application/json')
        self.assertIn(str(g1.pk), ProgresoConcurso.objects.get(usuario=self.doc).datos['g'])
        r = self.client.get('/concurso/guias/?ruta=etica')
        self.assertContains(r, '1 de 8 leídas')
        self.assertContains(r, f'href="/concurso/guias/{g2.pk}/?ruta=etica" aria-label="Abrir el libro Saberes de')
        # la página: índice del libro, apartados con anclas, página N de M y pasar página
        r = self.client.get(f'/concurso/guias/{g2.pk}/?ruta=etica')
        self.assertContains(r, 'Índice del libro')
        self.assertContains(r, 'Página 2 de 8')
        self.assertContains(r, '<h3 id="ap-1">')
        self.assertContains(r, 'href="#ap-1"')
        self.assertContains(r, f'data-anterior="/concurso/guias/{g1.pk}/?ruta=etica"')
        self.assertContains(r, 'rel="next"')
        self.assertContains(r, 'Marcar como leída')
        self.assertContains(self.client.get(f'/concurso/guias/{g1.pk}/?ruta=etica'), 'aria-pressed="true"')
        ultima = Guia.objects.get(clave='eti08')
        self.assertContains(self.client.get(f'/concurso/guias/{ultima.pk}/?ruta=etica'), 'Fin del libro')

    def test_simulacro_tipo_prueba_escrita_y_simulacros_externos(self):
        from concurso.models import Documento
        self.client.force_login(self.doc)
        r = self.client.get('/concurso/?ruta=matematicas')
        self.assertContains(r, 'data-accion="sim-cnsc"')
        self.assertContains(r, 'Son preguntas propias de mcolegio, no de la CNSC')
        ej = Documento.objects.get(clave='d-ejemplos-cnsc')
        self.assertTrue(ej.enlace.startswith('https://historico.cnsc.gov.co/'))
        web = Documento.objects.get(clave='d-simulacros-web')
        self.assertIn('Ninguna es oficial', web.explicacion)
        self.assertIn('SIMO', web.explicacion)
        self.assertIn('21 de diciembre de 2026', Documento.objects.get(clave='d26-guia-pend').explicacion)
        r = self.client.get('/concurso/documentos/')
        self.assertContains(r, 'Otros simulacros gratuitos en la web (no oficiales)')
        self.assertContains(r, 'Ejemplos oficiales de preguntas de concursos docentes anteriores')
        # convocatorias pasadas: modelo 2016 (Decreto 915) y 2009 (guía CNSC-ICFES)
        r = self.client.get('/concurso/?ruta=matematicas')
        self.assertContains(r, 'value="2016"')
        self.assertContains(r, 'value="2009"')
        d16 = Documento.objects.get(clave='d-conv-2016')
        self.assertIn('70/100 para docentes', d16.explicacion)
        self.assertIn('funcionpublica.gov.co', d16.enlace)
        self.assertTrue(Documento.objects.get(clave='d-conv-2009').enlace.startswith('https://www.mineducacion.gov.co/'))

    def test_documentos_admin_sube_y_docente_abre(self):
        from concurso.models import Documento
        self.client.force_login(self.doc)
        self.assertContains(self.client.get('/concurso/documentos/'), 'Anexo Técnico')
        self.assertEqual(self.client.get('/concurso/documentos/nuevo/').status_code, 404)
        self.client.force_login(self.jefe)
        malo = self.client.post('/concurso/documentos/nuevo/', {'titulo': 'X', 'categoria': 'convocatoria',
                                'archivo': self.Subir('x.svg', b'<svg/>')})
        self.assertContains(malo, 'debe ser PDF')
        r = self.client.post('/concurso/documentos/nuevo/', {
            'titulo': 'Acuerdo de prueba', 'categoria': 'convocatoria', 'rutas': ['matematicas'], 'activo': '1',
            'explicacion': '## Qué es\nLas reglas del concurso.', 'enlace': 'javascript:alert(1)',
            'archivo': self.Subir('acuerdo.pdf', b'%PDF-1.4 prueba', content_type='application/pdf')})
        self.assertEqual(r.status_code, 302)
        d = Documento.objects.get(titulo='Acuerdo de prueba')
        self.assertEqual(d.enlace, '')
        self.client.force_login(self.doc)
        r = self.client.get('/concurso/documentos/?ruta=matematicas')
        self.assertContains(r, 'Acuerdo de prueba')
        self.assertContains(r, '<h3>Qué es</h3>')
        self.assertNotContains(self.client.get('/concurso/documentos/?ruta=coordinador'), 'Acuerdo de prueba')
        a = self.client.get(f'/concurso/documentos/{d.pk}/archivo/')
        self.assertEqual(a.status_code, 200)
        self.assertEqual(b''.join(a.streaming_content), b'%PDF-1.4 prueba')
        d.archivo.delete(save=False)


class CursosTipoKhan(TestCase):
    def setUp(self):
        self.doc = User.objects.create_user('profe3', password='x')
        self.client.force_login(self.doc)

    def test_catalogo_y_modulo_rector(self):
        r = self.client.get('/concurso/')
        self.assertContains(r, 'Docente de aula')
        self.assertContains(r, 'Muy pronto')
        self.assertContains(r, 'Directivo docente: rector')
        self.assertContains(r, 'concurso/tiempo.js')
        self.assertTrue(Pregunta.objects.filter(rutas__contains='rector').exists())
        datos = self.client.get('/concurso/preguntas/rector/').json()['preguntas']
        self.assertTrue(datos)

    def test_limpiar_dominio_tiempo_y_meta(self):
        d = limpiar({'t': {'basicas|Porcentajes': {'h': [50, 300, 'x', 85], 'f': '2026-12-01'}, 'malo': {'h': [1]}},
                     'seg': {'2026-12-01': 999999, 'ayer': 5}, 'meta': 1000, 'v': {'7': 1, 'x': 1}})
        self.assertEqual(d['t'], {'basicas|Porcentajes': {'h': [50, 100, 85], 'f': '2026-12-01'}})
        self.assertEqual(d['seg'], {'2026-12-01': 86400})
        self.assertEqual(d['meta'], 240)
        self.assertEqual(d['v'], {'7': 1})
        self.assertEqual(limpiar({})['meta'], 20)

    def test_tiempo_suma_y_guardar_no_lo_pisa(self):
        from concurso.models import Guia
        g = Guia.objects.filter(activa=True).first()
        r = self.client.post('/concurso/tiempo/', json.dumps({'seg': 500, 'video': str(g.pk)}), content_type='application/json')
        self.assertEqual(r.json()['hoy'], 120)
        self.client.post('/concurso/tiempo/', json.dumps({'seg': 30}), content_type='application/json')
        # una pestaña vieja que guarda su progreso no borra el tiempo ni los videos vistos
        self.client.post('/concurso/guardar/', json.dumps({'p': {}, 'seg': {}, 'v': {}}), content_type='application/json')
        d = ProgresoConcurso.objects.get(usuario=self.doc).datos
        self.assertEqual(sum(d['seg'].values()), 150)
        self.assertEqual(d['v'], {str(g.pk): 1})

    def test_video_con_preguntas_youtube_y_drive(self):
        from concurso.models import Guia
        g = Guia.objects.get(clave='mat04')
        g.video_preguntas = ('1:30 | ¿Qué hace usted? | A1 | B1 | C1 | D1 | b | Porque sí.\n'
                             'línea mala\n0:20 | Otra | a | b | c | d | A |')
        g.video = 'https://youtu.be/abcdefghijk'
        g.save()
        p = g.preguntas_video()
        self.assertEqual([x['t'] for x in p], [20, 90])
        self.assertEqual(p[1]['k'], 1)
        self.assertEqual(g.video_youtube(), 'abcdefghijk')
        g.video = 'https://drive.google.com/file/d/1AbCdEfGhIjKlMnOp_-q/view?usp=sharing'
        g.save()
        self.assertEqual(g.video_drive(), '1AbCdEfGhIjKlMnOp_-q')
        self.assertEqual(g.video_youtube(), '')
        r = self.client.get(f'/concurso/guias/{g.pk}/')
        self.assertContains(r, 'cd-video-config')
        self.assertContains(r, '1AbCdEfGhIjKlMnOp_-q')
        self.assertContains(r, 'concurso/video.js')


class PlanesDeEstudio(TestCase):
    """Preguntas y fichas traídas de los planes de estudio diarios (matemáticas y coordinador)."""
    def test_bien_formadas_y_cargadas(self):
        from concurso.banco import ESTUDIO_GUIAS, ESTUDIO_PREGUNTAS, cargar_base, cargar_guias
        from concurso.models import COMPONENTES, Guia
        datos = json.loads(ESTUDIO_PREGUNTAS.read_text(encoding='utf-8'))
        self.assertGreaterEqual(len(datos), 600)
        for p in datos:
            self.assertEqual(len(p['opciones']), 4, p['clave'])
            self.assertIn(p['componente'], COMPONENTES, p['clave'])
            for r in p['rutas']:
                self.assertIn(p['componente'], RUTAS[r]['componentes'], p['clave'])
            self.assertNotIn('Ibagu', json.dumps(p, ensure_ascii=False))
        self.assertEqual(Pregunta.objects.filter(clave__in=[p['clave'] for p in datos]).count(), len(datos))
        self.assertEqual(cargar_base(archivo=ESTUDIO_PREGUNTAS), 0)
        guias = json.loads(ESTUDIO_GUIAS.read_text(encoding='utf-8'))
        self.assertEqual(Guia.objects.filter(clave__in=[g['clave'] for g in guias]).count(), len(guias))
        self.assertEqual(cargar_guias(archivo=ESTUDIO_GUIAS), 0)
        # cada tema de una guía de repaso tiene preguntas para su reto
        temas = set(Pregunta.objects.values_list('componente', 'tema'))
        for g in guias:
            self.assertIn((g['seccion'], g['tema']), temas, g['clave'])


class Normas(TestCase):
    """Texto oficial de las normas y una presentación por norma (con citas tomadas del texto oficial)."""

    def setUp(self):
        self.doc = User.objects.create_user('profe3', password='x')
        self.client.force_login(self.doc)

    def test_cada_norma_tiene_su_texto_y_las_citas_existen(self):
        from concurso import normas as N
        for slug in N.NORMAS:
            d = N.texto(slug)
            self.assertTrue(d['url'].startswith(('https://www.funcionpublica.gov.co/',
                                                 'http://www.secretariasenado.gov.co/senado/basedoc/')), slug)
            self.assertTrue(any(b[0] == 'a' for b in d['b']), slug)
            self.assertFalse(any(b[1].startswith('(Ver') for b in d['b']), slug)
        for slug, diapos in N.PRESENTACIONES.items():
            self.assertIn(slug, N.COMPONENTES_NORMA)
            for x in diapos:
                if x.get('art'):
                    self.assertTrue(N.articulo(slug, x['art']), f'{slug} art. {x["art"]}')
                    if x.get('cita'):
                        self.assertTrue(N.cita(slug, x['art'], x['cita']), f'{slug} art. {x["art"]}: {x["cita"][:40]}')
                if x.get('q'):
                    self.assertIn(x['r'], range(len(x['o'])))
        self.assertIn('Los derechos de los niños prevalecen', N.cita('constitucion-1991', '44',
                      'Los derechos de los niños prevalecen sobre los derechos de los demás.'))

    def test_paginas(self):
        r = self.client.get('/concurso/normas/?ruta=coordinador')
        self.assertContains(r, 'Ley 1620 de 2013')
        self.assertContains(r, 'Convivencia escolar')
        r = self.client.get('/concurso/normas/ley-115-1994/')
        self.assertContains(r, 'id="art-94"')
        self.assertContains(r, 'Personero de los estudiantes')
        r = self.client.get('/concurso/normas/decreto-1290-2009/presentacion/')
        self.assertContains(r, 'Promoci\\u00f3n anticipada')
        self.assertEqual(self.client.get('/concurso/normas/inventada/').status_code, 404)
        self.assertEqual(self.client.get('/concurso/normas/d1075-pei/presentacion/').status_code, 404)

    def test_el_panel_trae_las_lecciones_de_normas(self):
        r = self.client.get('/concurso/')
        self.assertContains(r, 'cd-normas-unidad')
        self.assertContains(r, '/concurso/normas/ley-1620-2013/presentacion/')

    def test_menciones_en_guias(self):
        from concurso.normas import menciones
        self.assertEqual(menciones('Ver la Ley 115 de 1994, el Decreto 1290 de 2009 y la Ley 9999 de 2000.'),
                         ['ley-115-1994', 'decreto-1290-2009'])

    def test_copiar_a_mis_presentaciones_genera_contenido_valido(self):
        from concurso import normas as N
        from concurso.normas_a_presentacion import contenido
        for estilo in ('pizarra', 'diapositivas', 'lienzo'):
            c = contenido(N.presentacion('ley-1620-2013'), estilo)
            self.assertEqual(c['estilo'], estilo)
            self.assertGreaterEqual(len(c['escenas']), 8)
        # Sin acceso a Mis presentaciones (no es docente de colegio ni tiene Mi Salón): avisa y no crea nada.
        r = self.client.post('/concurso/normas/ley-1620-2013/copiar/', {'estilo': 'pizarra'})
        self.assertRedirects(r, '/concurso/normas/ley-1620-2013/presentacion/', fetch_redirect_response=False)


class ReferentesMEN(TestCase):
    """Documentos del MEN: solo enlace oficial + presentación propia con citas breves (no se copia el documento)."""

    def setUp(self):
        self.doc = User.objects.create_user('profe4', password='x')
        self.client.force_login(self.doc)

    def test_datos(self):
        from concurso import referentes as R
        for slug, r in R.REFERENTES.items():
            self.assertTrue(r['pdf'].startswith(('https://www.mineducacion.gov.co/', 'https://www.colombiaaprende.edu.co/',
                                                 'https://eco.colombiaaprende.edu.co/')), slug)
            self.assertIn(slug, R.PRESENTACIONES)
            for x in R.PRESENTACIONES[slug]:
                if x.get('cita'):
                    self.assertLessEqual(len(x['cita']), 300, 'las citas deben ser breves')
                    self.assertTrue(x.get('pag'), f'{slug}: cita sin página')
                if x.get('q'):
                    self.assertIn(x['r'], range(len(x['o'])))
        d = R.presentacion('dba-matematicas')
        self.assertEqual(d[0]['tipo'], 'portada')
        self.assertTrue(any(x.get('href', '').endswith('#page=6') for x in d))

    def test_paginas_y_panel(self):
        r = self.client.get('/concurso/normas/?ruta=matematicas')
        self.assertContains(r, 'Referentes de calidad del MEN')
        self.assertContains(r, '/concurso/men/dba-matematicas/presentacion/')
        r = self.client.get('/concurso/men/lineamientos-matematicas/presentacion/')
        self.assertContains(r, 'Documento oficial (PDF)')
        self.assertContains(r, 'articles-339975_matematicas.pdf')
        self.assertEqual(self.client.get('/concurso/men/inventado/presentacion/').status_code, 404)
        r = self.client.get('/concurso/')
        self.assertContains(r, 'cd-men-unidad')
        self.assertContains(r, '/concurso/men/guia-34/presentacion/')

    def test_copiar(self):
        from concurso import referentes as R
        from concurso.normas_a_presentacion import contenido
        c = contenido(R.presentacion('guia-34'), 'diapositivas')
        self.assertIn('pág. 45', str(c))
        r = self.client.post('/concurso/men/guia-34/copiar/', {'estilo': 'pizarra'})
        self.assertRedirects(r, '/concurso/men/guia-34/presentacion/', fetch_redirect_response=False)


class PaginaDeUnidad(TestCase):
    """Página de cada unidad con sus lecciones en orden y el avance de cada paso."""

    def setUp(self):
        self.doc = User.objects.create_user('profe5', password='x')
        self.client.force_login(self.doc)

    def test_mapa_de_lecciones(self):
        from concurso import lecciones as L
        for tema, claves in L.TEMA_LECCIONES.items():
            for c in claves:
                self.assertTrue(L.existe(c), f'{tema}: {c}')
        d = L.para_inicio()
        self.assertIn('n:ley-1620-2013', d['tema']['Convivencia escolar (Ley 1620)'])
        self.assertTrue(d['fichas']['m:guia-34']['pdf'])
        self.assertIn('m:dba-matematicas', d['unidad']['disciplinar'])

    def test_pagina(self):
        r = self.client.get('/concurso/unidad/matematicas/normativa/')
        self.assertContains(r, 'data-unidad-ini="normativa"')
        self.assertContains(r, 'data-ruta-ini="matematicas"')
        self.assertContains(r, 'cd-lecciones')
        self.assertEqual(self.client.get('/concurso/unidad/matematicas/gestion/').status_code, 404)
        self.assertEqual(self.client.get('/concurso/unidad/inventada/normativa/').status_code, 404)

    def test_avance_de_lecciones(self):
        from concurso.models import Guia
        g = Guia.objects.create(titulo='Guía', seccion='normativa', tema='Derecho de petición', contenido='x', rutas='matematicas')
        enviar = lambda d: self.client.post('/concurso/tiempo/', json.dumps(d), content_type='application/json')
        enviar({'guia': str(g.pk)})
        enviar({'texto': 'ley-1755-2015'})
        enviar({'texto': 'inventada'})
        enviar({'pres': 'n:ley-1755-2015', 'pct': 60})
        enviar({'pres': 'n:ley-1755-2015', 'pct': 40})
        enviar({'pres': 'm:guia-34', 'pct': 0})
        enviar({'pres': 'x:otra', 'pct': 90})
        d = ProgresoConcurso.objects.get(usuario=self.doc).datos
        self.assertEqual(d['g'], {str(g.pk): 1})
        self.assertEqual(d['x'], {'ley-1755-2015': 1})
        self.assertEqual(d['pr'], {'n:ley-1755-2015': 60, 'm:guia-34': 0})
        # Una pestaña vieja que guarda el progreso no borra lo que marcó el servidor; la prueba de la unidad sí se guarda.
        self.client.post('/concurso/guardar/', json.dumps({'p': {}, 'u': {'normativa': [70, 85], 'inventado': [1]}}),
                         content_type='application/json')
        d = ProgresoConcurso.objects.get(usuario=self.doc).datos
        self.assertEqual(d['pr'], {'n:ley-1755-2015': 60, 'm:guia-34': 0})
        self.assertEqual(d['g'], {str(g.pk): 1})
        self.assertEqual(d['u'], {'normativa': [70, 85]})
        # La guía enlaza de vuelta a su unidad.
        r = self.client.get(f'/concurso/guias/{g.pk}/?ruta=matematicas')
        self.assertContains(r, '/concurso/unidad/matematicas/normativa/')


class PlanDeCuestionarios(TestCase):
    """Plan progresivo (sugerido: 10 diarias, 30 el día 6, ×1,5 cada dos semanas) o programado por cada docente."""

    def test_limpiar_plan(self):
        d = limpiar({'plan': {
            'matematicas': {'ini': '2026-12-01', 'base': 999, 'f': 9, 'cada': 0, 'dl': 6, 'xl': 3, 'des': 7, 'sl': 120,
                            'h': {'2026-12-01': [12, 10], 'malo': [1, 2], '2026-12-02': 'x'}},
            'inventada': {'ini': '2026-12-01'},
            'coordinador': {'ini': 'ayer'},
        }})
        pl = d['plan']['matematicas']
        self.assertEqual(list(d['plan']), ['matematicas'])
        self.assertEqual((pl['base'], pl['f'], pl['cada'], pl['dl'], pl['des'], pl['sl']), (100, 3.0, 2, 6, 7, 120))
        self.assertEqual(pl['h'], {'2026-12-01': [10, 10]})
        # Plan sin datos de programación: queda el sugerido.
        pl = limpiar({'plan': {'rector': {'ini': '2026-12-01'}}})['plan']['rector']
        self.assertEqual((pl['base'], pl['f'], pl['cada'], pl['dl'], pl['xl'], pl['des'], pl['tope']), (10, 1.5, 2, 6, 3, 7, 0))
        # Sin cuestionario largo ni descanso.
        pl = limpiar({'plan': {'rector': {'ini': '2026-12-01', 'dl': 0, 'des': 0}}})['plan']['rector']
        self.assertEqual((pl['dl'], pl['des']), (0, 0))


class PistasYPorQue(TestCase):
    """Pistas tipo Khan, explicación de cada opción y nivel experto."""

    def test_separar_por_que(self):
        from concurso.banco import separar_por_que
        ops = ['Uno', 'Dos opciones largas que se recortan', 'Tres', 'Cuatro']
        ex = ('Es la A por esto.\nPor qué no las otras:\n- «Dos opciones…»: no aplica.\n- «Tres»: es otra cosa.\n'
              '- «Cuatro»: tampoco.\n\nFuente: Ley 115 de 1994, art. 1.')
        texto, pq = separar_por_que(ex, ops)
        self.assertNotIn('Por qué no las otras', texto)
        self.assertIn('Fuente: Ley 115', texto)
        self.assertEqual(pq, ['', 'no aplica.', 'es otra cosa.', 'tampoco.'])
        self.assertEqual(separar_por_que('Sin detalle.', ops), ('Sin detalle.', []))

    def test_la_migracion_separo_las_preguntas_de_estudio(self):
        p = Pregunta.objects.filter(clave__startswith='em-').first()
        self.assertIsNotNone(p)
        self.assertNotIn('Por qué no las otras', p.explicacion)
        letras = 'ABCD'
        razones = p.lista_por_que()
        self.assertEqual(len(razones), 4)
        self.assertEqual(sum(1 for i, r in enumerate(razones) if r and letras[i] != p.correcta), 3)
        d = p.como_dict()
        self.assertEqual(d['pq'], razones)
        self.assertEqual(d['pi'], [])

    def test_pistas_maximo_tres(self):
        p = Pregunta(enunciado='x', pistas='una\n\n dos \ntres\ncuatro')
        self.assertEqual(p.lista_pistas(), ['una', 'dos', 'tres'])
        self.assertEqual(Pregunta(enunciado='x').lista_por_que(), [])

    def test_limpiar_nivel(self):
        d = limpiar({'niv': {'matematicas': 9, 'rector': 'x', 'coordinador': 3, 'inventada': 2}})
        self.assertEqual(d['niv'], {'matematicas': 4, 'rector': 1, 'coordinador': 3})

    def test_editar_guarda_pistas_por_que_y_experto(self):
        self.client.force_login(User.objects.create_superuser('jefe', password='x'))
        datos = {'rutas': ['rector'], 'componente': 'gestion', 'tema': 'Prueba', 'contexto': '', 'enunciado': '¿Experta?',
                 'opcion_a': 'a', 'opcion_b': 'b', 'opcion_c': 'c', 'opcion_d': 'd', 'correcta': 'B', 'dificultad': '4',
                 'activa': '1', 'explicacion': 'Porque sí.', 'pistas': 'Mire el verbo.\nCompare b y c.',
                 'por_que_a': 'No es a.', 'por_que_b': 'Es b.', 'por_que_c': 'No es c.', 'por_que_d': '', 'accion': 'guardar'}
        self.assertEqual(self.client.post('/concurso/banco/nueva/', datos).status_code, 302)
        p = Pregunta.objects.get(enunciado='¿Experta?')
        self.assertEqual(p.dificultad, 4)
        self.assertEqual(p.lista_pistas(), ['Mire el verbo.', 'Compare b y c.'])
        self.assertEqual(p.lista_por_que(), ['No es a.', 'Es b.', 'No es c.', ''])
        self.assertContains(self.client.get(f'/concurso/banco/{p.pk}/'), 'Mire el verbo.')

    def test_importar_con_pistas_y_por_que(self):
        from openpyxl import load_workbook
        self.client.force_login(User.objects.create_superuser('jefe', password='x'))
        wb = load_workbook(io.BytesIO(plantilla_excel()))
        ws = wb['Preguntas']
        ws.append(['rector', 'gestion', 'Tema', '', '¿Importada experta?', '1', '2', '3', '4', 'C', 'Expl.', 4,
                   'Pista uno', 'Pista dos', '', 'no 1', 'no 2', 'sí 3', 'no 4'])
        salida = io.BytesIO()
        wb.save(salida)
        salida.seek(0)
        salida.name = 'preguntas.xlsx'
        self.client.post('/concurso/banco/importar/', {'archivo': salida}, follow=True)
        p = Pregunta.objects.get(enunciado='¿Importada experta?')
        self.assertEqual((p.dificultad, p.lista_pistas(), p.lista_por_que()), (4, ['Pista uno', 'Pista dos'], ['no 1', 'no 2', 'sí 3', 'no 4']))

    def test_ampliacion_bien_formada(self):
        from concurso.banco import (AMPLIACION, ARTISTICA, DEPORTE, ECONOMIA, FILOSOFIA, FISICA, INGLES, LENGUAJE,
                                    NATURALES, ORIENTACION, PREESCOLAR, PRIMARIA, QUIMICA, SOCIALES, TECNOLOGIA, ETICA, RELIGION)
        datos = [p for a in (AMPLIACION, ORIENTACION, LENGUAJE, PREESCOLAR, PRIMARIA, INGLES, NATURALES, FISICA, QUIMICA,
                             SOCIALES, FILOSOFIA, ECONOMIA, DEPORTE, ARTISTICA, TECNOLOGIA, ETICA, RELIGION)
                 for p in json.loads(a.read_text(encoding='utf-8'))]
        claves = set()
        for p in datos:
            self.assertNotIn(p['clave'], claves)
            claves.add(p['clave'])
            self.assertEqual(len(p['opciones']), 4, p['clave'])
            self.assertEqual(len(set(p['opciones'])), 4, p['clave'])
            self.assertIn(p['correcta'], range(4))
            self.assertIn(p.get('dificultad', 2), (1, 2, 3, 4))
            self.assertTrue(set(p['rutas']) <= set(RUTAS), p['clave'])
            for r in p['rutas']:
                self.assertIn(p['componente'], RUTAS[r]['componentes'], p['clave'])
            pq = p.get('por_que', [])
            self.assertEqual(len(pq), 4, p['clave'])
            self.assertTrue(all(x.strip() for x in pq), p['clave'])
            self.assertTrue(1 <= len(p.get('pistas', [])) <= 3, p['clave'])
            self.assertIn('Fuente:', p['explicacion'], p['clave'])
            # Las pistas no pueden copiar la opción correcta.
            ok = p['opciones'][p['correcta']].lower()
            for pi in p['pistas']:
                if len(ok) >= 5:
                    self.assertNotIn(ok, pi.lower(), p['clave'])
                else:  # respuestas cortas (números): que no aparezcan como palabra suelta
                    self.assertIsNone(re.search(r'(?<![\w,.])' + re.escape(ok) + r'(?![\w,])', pi.lower()), p['clave'])


class EscogerCapacitacion(TestCase):
    """«Escoja qué capacitación quiere tomar»: cada curso con su enlace propio."""
    def setUp(self):
        self.doc = User.objects.create_user('profe_escoge', password='x')
        self.client.force_login(self.doc)

    def test_pagina_para_escoger_con_enlaces(self):
        r = self.client.get('/concurso/capacitaciones/')
        self.assertContains(r, 'Escoja qué capacitación quiere tomar')
        for cargo in ('Docente de aula', 'Docente orientador', 'Directivos docentes', '¿A qué cargo se presenta?'):
            self.assertContains(r, cargo)
        for ruta, nombre in (('matematicas', 'Docente de matemáticas'), ('coordinador', 'Directivo docente: coordinador'),
                             ('rector', 'Directivo docente: rector'), ('rural', 'Directivo docente: director rural'),
                             ('orientador', 'Docente orientador'), ('ingles', 'Docente de inglés'),
                             ('primaria', 'Docente de básica primaria')):
            self.assertContains(r, f'title="{nombre}"')
            self.assertContains(r, f'href="/concurso/curso/{ruta}/" data-ruta="{ruta}"')
            self.assertContains(r, f'data-copiar="/concurso/curso/{ruta}/"')
        self.assertContains(r, 'Copiar el enlace')
        self.assertContains(r, 'Muy pronto')

    def test_sin_curso_elegido_muestra_el_selector(self):
        r = self.client.get('/concurso/')
        self.assertContains(r, 'class="cd sin-elegir"')
        self.assertContains(r, 'id="cd-elegir"')
        self.assertContains(r, 'data-esc-buscar')

    def test_el_enlace_del_curso_lo_abre_y_lo_deja_elegido(self):
        from concurso.models import ProgresoConcurso
        r = self.client.get('/concurso/curso/coordinador/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'data-ruta-ini="coordinador"')
        self.assertContains(r, '<b id="cd-exp-actual">Directivo docente: coordinador</b>', html=False)
        self.assertEqual(ProgresoConcurso.objects.get(usuario=self.doc).datos['ruta'], 'coordinador')
        # De vuelta al inicio ya no pregunta: entra a su capacitación, y el menú trae el enlace de cada una.
        r = self.client.get('/concurso/')
        self.assertNotContains(r, 'sin-elegir')
        self.assertNotContains(r, 'id="cd-elegir"')
        self.assertContains(r, '¿Qué capacitación quiere tomar?')
        self.assertContains(r, 'href="/concurso/curso/rector/" data-ruta="rector"')
        self.assertContains(r, 'data-copiar="/concurso/curso/matematicas/"')
        r = self.client.get('/concurso/capacitaciones/')
        self.assertContains(r, 'La que está tomando')
        self.assertEqual(self.client.get('/concurso/curso/inventada/').status_code, 404)

    def test_estudiante_no_entra(self):
        from notas.models import Colegio, Estudiante
        col = Colegio.objects.create(nombre='Colegio Escoge', slug='escoge')
        u = User.objects.create_user('alumno_escoge', password='x')
        Estudiante.objects.create(colegio=col, user=u)
        self.client.force_login(u)
        self.assertEqual(self.client.get('/concurso/capacitaciones/').status_code, 404)
        self.assertEqual(self.client.get('/concurso/curso/matematicas/').status_code, 404)


class CapacitacionesPorCargo(TestCase):
    """Docente de aula (preescolar, primaria y áreas), docente orientador y directivos: todos con capacitación."""
    def setUp(self):
        self.doc = User.objects.create_user('profe_cargo', password='x')
        self.client.force_login(self.doc)

    def test_ningun_id_de_ruta_esta_dentro_de_otro(self):
        # Las preguntas guardan sus rutas como texto («matematicas coordinador»): un id no puede contener a otro.
        from concurso.models import CATALOGO, COMPONENTES, RUTAS
        ids = list(RUTAS)
        for a in ids:
            for b in ids:
                self.assertFalse(a != b and a in b, f'{a} está dentro de {b}')
        en_catalogo = [m for g in CATALOGO for c in g['cursos'] for m in c['modulos']]
        self.assertEqual(sorted(en_catalogo), sorted(ids))          # cada capacitación sale una vez en el catálogo
        for r in RUTAS.values():
            self.assertTrue(all(c in COMPONENTES for c in r['componentes']))

    def test_todas_las_areas_traen_unidades_comunes_y_la_propia(self):
        comunes = {'basicas', 'lectura', 'pedagogica', 'normativa', 'situacional'}
        mat = self.client.get('/concurso/preguntas/matematicas/').json()['preguntas']
        n_comunes = len([q for q in mat if q['c'] != 'disciplinar'])
        for ruta, r in RUTAS.items():
            propias = [c for c in r['componentes'] if c.startswith('disc_')]
            if not propias:
                continue
            d = self.client.get(f'/concurso/preguntas/{ruta}/').json()['preguntas']
            self.assertEqual({q['c'] for q in d}, comunes | set(propias), ruta)
            self.assertEqual(len([q for q in d if q['c'] in comunes]), n_comunes, ruta)
        r = self.client.get('/concurso/curso/religion/')
        self.assertContains(r, 'Saberes de educaci')
        self.assertContains(r, 'muchos ejemplos de esta unidad son de clases de matem')   # nota honesta en pedagogía

    def test_orientador_y_director_rural(self):
        d = self.client.get('/concurso/preguntas/orientador/').json()['preguntas']
        self.assertIn('convivencia', {q['c'] for q in d})          # la convivencia la comparte con coordinación
        self.assertNotIn('gestion', {q['c'] for q in d})
        rural = self.client.get('/concurso/preguntas/rural/').json()['preguntas']
        rector = self.client.get('/concurso/preguntas/rector/').json()['preguntas']
        self.assertEqual(len(rural), len(rector))                   # director rural: completa desde ya
        r = self.client.get('/concurso/capacitaciones/')
        self.assertContains(r, 'Completa')
        self.assertNotContains(r, 'unidades listas')                # todas las capacitaciones ya están completas

    def test_unidad_de_orientacion_completa(self):
        from concurso.banco import AREAS_3, BANCO_5, BANCO_6, ORIENTACION, cargar_base, cargar_guias
        from concurso.models import Guia
        datos = json.loads(ORIENTACION.read_text(encoding='utf-8'))
        self.assertGreaterEqual(len(datos), 40)
        self.assertEqual(cargar_base(archivo=ORIENTACION), 0)              # la migración ya las cargó
        self.assertEqual(cargar_guias(), 0)
        d = self.client.get('/concurso/preguntas/orientador/').json()['preguntas']
        propias = [q for q in d if q['c'] == 'orientacion']
        extra = sum(1 for a in (AREAS_3, BANCO_5, BANCO_6) for q in json.loads(a.read_text(encoding='utf-8')) if q['componente'] == 'orientacion')
        self.assertEqual(len(propias), len(datos) + extra)
        # cada tema de la unidad tiene su guía y sus lecciones de normas
        from concurso.lecciones import TEMA_LECCIONES
        temas = {p['tema'] for p in datos}
        guias = set(Guia.objects.filter(seccion='orientacion', rutas__contains='orientador').values_list('tema', flat=True))
        self.assertEqual(temas, guias)
        self.assertTrue(temas <= set(TEMA_LECCIONES))
        # la unidad propia no se cuela en las demás capacitaciones
        mat = self.client.get('/concurso/preguntas/matematicas/').json()['preguntas']
        self.assertNotIn('orientacion', {q['c'] for q in mat})
        r = self.client.get('/concurso/curso/orientador/')
        self.assertContains(r, 'Saberes de orientaci')
        from concurso.views import _resumen_rutas
        ori = next(x for x in _resumen_rutas() if x['id'] == 'orientador')
        self.assertTrue(ori['completa'])                                    # ya no sale «5 de 6 listas»
        temas_u = next(c for c in ori['componentes'] if c['id'] == 'orientacion')['temas']
        self.assertEqual(len(temas_u), 8)
        self.assertEqual(temas_u[0], 'El servicio de orientación escolar')   # orden de la unidad, no alfabético
        r = self.client.get('/concurso/guias/?ruta=orientador')
        self.assertContains(r, 'El orientador en la convivencia escolar')
        self.assertNotContains(self.client.get('/concurso/guias/?ruta=matematicas'), 'El orientador en la convivencia escolar')

    def test_unidad_de_lenguaje_completa(self):
        from concurso import lecciones as L
        from concurso.banco import AREAS_2, BANCO_5, BANCO_6, LENGUAJE, cargar_base, cargar_guias
        from concurso.models import Guia
        datos = json.loads(LENGUAJE.read_text(encoding='utf-8'))
        self.assertGreaterEqual(len(datos), 40)
        self.assertEqual(cargar_base(archivo=LENGUAJE), 0)                 # la migración ya las cargó
        self.assertEqual(cargar_guias(), 0)
        d = self.client.get('/concurso/preguntas/lenguaje/').json()['preguntas']
        extra = sum(1 for a in (AREAS_2, BANCO_5, BANCO_6) for q in json.loads(a.read_text(encoding='utf-8')) if q['componente'] == 'disc_lenguaje')
        self.assertEqual(len([q for q in d if q['c'] == 'disc_lenguaje']), len(datos) + extra)
        # cada tema tiene su guía y sus lecciones con los referentes del MEN
        temas = {p['tema'] for p in datos}
        guias = set(Guia.objects.filter(seccion='disc_lenguaje', rutas__contains='lenguaje').values_list('tema', flat=True))
        self.assertEqual(temas, guias)
        self.assertTrue(temas <= set(L.TEMA_LECCIONES))
        self.assertEqual(set(L.ORDEN_TEMAS['disc_lenguaje']), temas)
        self.assertIn('m:dba-lenguaje', L.para_inicio()['unidad']['disc_lenguaje'])
        # las respuestas correctas no se amontonan en una sola letra
        from collections import Counter
        self.assertLess(max(Counter(p['correcta'] for p in datos).values()), len(datos) / 2)
        # no se cuela en otras capacitaciones
        for otra in ('matematicas', 'ingles', 'orientador'):
            comps = {q['c'] for q in self.client.get(f'/concurso/preguntas/{otra}/').json()['preguntas']}
            self.assertNotIn('disc_lenguaje', comps, otra)
        from concurso.views import _resumen_rutas
        len_ = next(x for x in _resumen_rutas() if x['id'] == 'lenguaje')
        self.assertTrue(len_['completa'])
        temas_u = next(c for c in len_['componentes'] if c['id'] == 'disc_lenguaje')['temas']
        self.assertEqual(temas_u[0], 'Referentes del área de lenguaje')
        self.assertEqual(len(temas_u), 8)
        r = self.client.get('/concurso/curso/lenguaje/')
        self.assertContains(r, 'Saberes de lengua castellana')
        r = self.client.get('/concurso/men/dba-lenguaje/presentacion/')
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(self.client.get('/concurso/guias/?ruta=matematicas'), 'Sistemas de significación y metacognición')

    def test_unidades_por_area_completas(self):
        from collections import Counter
        from concurso import lecciones as L
        from concurso import normas as N
        from concurso import referentes as R
        from concurso.banco import (ARTISTICA, DEPORTE, ECONOMIA, ETICA, FILOSOFIA, FISICA, INGLES, NATURALES, PREESCOLAR,
                                    PRIMARIA, QUIMICA, RELIGION, SOCIALES, TECNOLOGIA, AREAS_2, AREAS_3, BANCO_5, BANCO_6, cargar_base)
        from concurso.models import COMPONENTES, Guia
        from concurso.views import _resumen_rutas
        resumen = {x['id']: x for x in _resumen_rutas()}
        for ruta, comp, archivo, primero in (
                ('preescolar', 'disc_preescolar', PREESCOLAR, 'El preescolar en la ley y la educación inicial'),
                ('primaria', 'disc_primaria', PRIMARIA, 'La básica primaria en la Ley General de Educación'),
                ('ingles', 'disc_ingles', INGLES, 'Referentes y política de bilingüismo'),
                ('naturales', 'disc_naturales', NATURALES, 'Referentes y sentido del área de ciencias naturales'),
                ('fisica', 'disc_fisica', FISICA, 'La física en el currículo y sus referentes'),
                ('quimica', 'disc_quimica', QUIMICA, 'La química en el currículo y sus referentes'),
                ('sociales', 'disc_sociales', SOCIALES, 'Referentes y sentido del área de ciencias sociales'),
                ('filosofia', 'disc_filosofia', FILOSOFIA, 'La filosofía en la media y sus referentes'),
                ('economia', 'disc_economia', ECONOMIA, 'Las ciencias económicas y políticas en la media'),
                ('deporte', 'disc_deporte', DEPORTE, 'La educación física en la ley y sus referentes'),
                ('artistica', 'disc_artistica', ARTISTICA, 'La educación artística en la ley y sus referentes'),
                ('tecnologia', 'disc_tecnologia', TECNOLOGIA, 'La tecnología e informática en la ley y sus referentes'),
                ('etica', 'disc_etica', ETICA, 'La ética y los valores en la ley y sus referentes'),
                ('religion', 'disc_religion', RELIGION, 'La educación religiosa en la Constitución y la ley')):
            datos = json.loads(archivo.read_text(encoding='utf-8'))
            self.assertGreaterEqual(len(datos), 40, ruta)
            self.assertEqual(cargar_base(archivo=archivo), 0)               # la migración ya las cargó
            d = self.client.get(f'/concurso/preguntas/{ruta}/').json()['preguntas']
            extra = sum(1 for a in (AREAS_2, AREAS_3, BANCO_5, BANCO_6) for q in json.loads(a.read_text(encoding='utf-8')) if q['componente'] == comp)   # lotes nuevos
            self.assertEqual(len([q for q in d if q['c'] == comp]), len(datos) + extra, ruta)
            temas = {p['tema'] for p in datos}
            guias = set(Guia.objects.filter(seccion=comp, rutas__contains=ruta).values_list('tema', flat=True))
            self.assertEqual(temas, guias, ruta)
            self.assertTrue(temas <= set(L.TEMA_LECCIONES), ruta)
            self.assertEqual(set(L.ORDEN_TEMAS[comp]), temas, ruta)
            self.assertTrue(all(L.existe(c) for t in temas for c in L.TEMA_LECCIONES[t]), ruta)
            self.assertLess(max(Counter(p['correcta'] for p in datos).values()), len(datos) / 2, ruta)
            self.assertTrue(resumen[ruta]['completa'], ruta)
            temas_u = next(c for c in resumen[ruta]['componentes'] if c['id'] == comp)['temas']
            self.assertEqual((temas_u[0], len(temas_u)), (primero, 8), ruta)
            # la página lleva el nombre de la unidad en sus datos JSON (con los acentos escapados)
            self.assertContains(self.client.get(f'/concurso/curso/{ruta}/'), json.dumps(COMPONENTES[comp])[1:-1])
            for otra in ('matematicas', 'lenguaje', 'orientador'):
                comps = {q['c'] for q in self.client.get(f'/concurso/preguntas/{otra}/').json()['preguntas']}
                self.assertNotIn(comp, comps, otra)
        # el decreto de educación inicial, con su presentación y citas que están en el texto oficial
        self.assertIn('d1075-preescolar', N.por_componente()['disc_preescolar'])
        for d in N.PRESENTACIONES['d1075-preescolar']:
            if d.get('cita'):
                self.assertTrue(N.cita('d1075-preescolar', d['art'], d['cita']), d['cita'])
        self.assertEqual(self.client.get('/concurso/normas/d1075-preescolar/presentacion/').status_code, 200)
        r = self.client.get('/concurso/normas/d1075-preescolar/')
        self.assertContains(r, 'derecho impostergable')
        for slug in ('lineamientos-preescolar', 'bases-curriculares', 'dba-transicion', 'dba-naturales'):
            self.assertEqual(self.client.get(f'/concurso/men/{slug}/presentacion/').status_code, 200, slug)
        self.assertNotContains(self.client.get('/concurso/guias/?ruta=matematicas'), 'Actividades rectoras')
        # inglés: la Ley 1651 de 2013 (bilingüismo) y los referentes MEN de inglés
        self.assertIn('ley-1651-2013', N.por_componente()['disc_ingles'])
        for d in N.PRESENTACIONES['ley-1651-2013']:
            if d.get('cita'):
                self.assertTrue(N.cita('ley-1651-2013', d['art'], d['cita']), d['cita'])
        self.assertEqual(self.client.get('/concurso/normas/ley-1651-2013/presentacion/').status_code, 200)
        self.assertContains(self.client.get('/concurso/normas/ley-1651-2013/'), 'pueblos indígenas y tribales')
        for slug in ('estandares-ingles', 'dba-ingles-primaria', 'curriculo-ingles'):
            self.assertIn('disc_ingles', R.REFERENTES[slug]['comps'])
            self.assertEqual(self.client.get(f'/concurso/men/{slug}/presentacion/').status_code, 200, slug)
        self.assertNotContains(self.client.get('/concurso/guias/?ruta=matematicas'), 'bilingüismo')
        # ciencias naturales: Ley 1549 de 2012, el PRAE en el Decreto 1075 y los referentes MEN de ciencias
        por_comp = N.por_componente()
        for slug, frase in (('ley-1549-2012', 'personas críticas y reflexivas'),
                            ('d1075-ambiental', 'responsabilidad compartida')):
            self.assertIn(slug, por_comp['disc_naturales'])
            for d in N.PRESENTACIONES[slug]:
                if d.get('cita'):
                    self.assertTrue(N.cita(slug, d['art'], d['cita']), d['cita'])
            self.assertEqual(self.client.get(f'/concurso/normas/{slug}/presentacion/').status_code, 200, slug)
            self.assertContains(self.client.get(f'/concurso/normas/{slug}/'), frase)
        self.assertTrue({'ley-115-1994', 'decreto-1290-2009'} <= set(por_comp['disc_naturales']))
        for slug in ('estandares-naturales', 'lineamientos-naturales', 'dba-naturales'):
            self.assertIn('disc_naturales', R.REFERENTES[slug]['comps'])
            self.assertEqual(self.client.get(f'/concurso/men/{slug}/presentacion/').status_code, 200, slug)
            self.assertEqual(self.client.get(f'/concurso/men/{slug}/orbita/').status_code, 200, slug)
        self.assertNotContains(self.client.get('/concurso/guias/?ruta=matematicas'), 'Proyectos Ambientales Escolares')
        # física y química: los referentes de ciencias y las normas comunes también llegan a esas unidades
        for comp in ('disc_fisica', 'disc_quimica'):
            self.assertTrue({'ley-115-1994', 'decreto-1290-2009'} <= set(por_comp[comp]), comp)
            for slug in ('estandares-naturales', 'lineamientos-naturales', 'dba-naturales'):
                self.assertIn(comp, R.REFERENTES[slug]['comps'])
        self.assertNotContains(self.client.get('/concurso/guias/?ruta=naturales'), 'Dinámica: fuerzas y leyes de Newton')
        self.assertContains(self.client.get('/concurso/guias/?ruta=fisica'), 'Dinámica: fuerzas y leyes de Newton')
        # ciencias sociales: Ley 1874 (historia), Cátedra de la Paz, Cátedra de Estudios Afrocolombianos y referentes MEN
        for slug, frase in (('ley-1874-2017', 'Historia de Colombia'), ('ley-1732-2014', 'pénsum académico flexible'),
                            ('d1075-catedra-paz', 'al menos dos (2)'),
                            ('d1075-afrocolombianos', 'Cátedra de Estudios Afrocolombianos')):
            self.assertIn(slug, por_comp['disc_sociales'])
            for d in N.PRESENTACIONES[slug]:
                if d.get('cita'):
                    self.assertTrue(N.cita(slug, d['art'], d['cita']), d['cita'])
            self.assertEqual(self.client.get(f'/concurso/normas/{slug}/presentacion/').status_code, 200, slug)
            self.assertContains(self.client.get(f'/concurso/normas/{slug}/'), frase)
        self.assertTrue({'ley-115-1994', 'decreto-1290-2009', 'constitucion-1991'} <= set(por_comp['disc_sociales']))
        self.assertIn('ley-1732-2014', por_comp['convivencia'])
        for slug in ('lineamientos-sociales', 'estandares-sociales', 'dba-sociales', 'competencias-ciudadanas'):
            self.assertIn('disc_sociales', R.REFERENTES[slug]['comps'])
            self.assertEqual(self.client.get(f'/concurso/men/{slug}/presentacion/').status_code, 200, slug)
            self.assertEqual(self.client.get(f'/concurso/men/{slug}/orbita/').status_code, 200, slug)
        self.assertNotContains(self.client.get('/concurso/guias/?ruta=matematicas'), 'Cátedra de Estudios Afrocolombianos')
        self.assertContains(self.client.get('/concurso/guias/?ruta=sociales'), 'Historia de Colombia y pensamiento histórico')
        # filosofía: el Documento N.° 14 del MEN y las normas comunes (Ley 115, Decreto 1290, Constitución)
        self.assertTrue({'ley-115-1994', 'decreto-1290-2009', 'constitucion-1991'} <= set(por_comp['disc_filosofia']))
        for slug in ('orientaciones-filosofia', 'competencias-ciudadanas'):
            self.assertIn('disc_filosofia', R.REFERENTES[slug]['comps'])
            self.assertEqual(self.client.get(f'/concurso/men/{slug}/presentacion/').status_code, 200, slug)
            self.assertEqual(self.client.get(f'/concurso/men/{slug}/orbita/').status_code, 200, slug)
        self.assertTrue(all(d.get('pag') for d in R.PRESENTACIONES['orientaciones-filosofia']))
        self.assertNotContains(self.client.get('/concurso/guias/?ruta=sociales'), 'Lógica, argumentación y falacias')
        r = self.client.get('/concurso/guias/?ruta=filosofia')
        self.assertContains(r, 'Lógica, argumentación y falacias')
        g = Guia.objects.get(clave='fil07')
        self.assertIn('/concurso/normas/constitucion-1991/', g.contenido)
        # economía y política: Documento N.° 26 (educación económica y financiera) y referentes de sociales
        self.assertTrue({'ley-115-1994', 'decreto-1290-2009', 'constitucion-1991'} <= set(por_comp['disc_economia']))
        for slug in ('orientaciones-eef', 'estandares-sociales', 'lineamientos-sociales', 'competencias-ciudadanas'):
            self.assertIn('disc_economia', R.REFERENTES[slug]['comps'])
            self.assertEqual(self.client.get(f'/concurso/men/{slug}/presentacion/').status_code, 200, slug)
            self.assertEqual(self.client.get(f'/concurso/men/{slug}/orbita/').status_code, 200, slug)
        # educación física: Ley 181 de 1995 y Ley 934 de 2004 (texto oficial de la Secretaría del Senado) y Documento N.° 15
        for slug, frase in (('ley-181-1995', 'Deporte formativo'), ('ley-934-2004', 'plan integral del área')):
            self.assertIn(slug, por_comp['disc_deporte'])
            for d in N.PRESENTACIONES[slug]:
                if d.get('cita'):
                    self.assertTrue(N.cita(slug, d['art'], d['cita']), d['cita'])
            self.assertEqual(self.client.get(f'/concurso/normas/{slug}/presentacion/').status_code, 200, slug)
            self.assertContains(self.client.get(f'/concurso/normas/{slug}/'), frase)
        self.assertNotIn('<', ' '.join(b[1] for b in N.texto('ley-181-1995')['b']))   # sin notas editoriales
        self.assertEqual(self.client.get('/concurso/men/orientaciones-edfisica/orbita/').status_code, 200)
        self.assertNotContains(self.client.get('/concurso/guias/?ruta=filosofia'), 'Competencia motriz')
        self.assertContains(self.client.get('/concurso/guias/?ruta=deporte'), 'Competencia motriz')
        self.assertContains(self.client.get('/concurso/guias/?ruta=economia'), 'Mercado, oferta, demanda y precios')
        # educación artística: Ley 397 de 1997 (Ley General de Cultura, Secretaría del Senado) y Documento N.° 16
        self.assertTrue({'ley-115-1994', 'ley-397-1997', 'decreto-1290-2009'} <= set(por_comp['disc_artistica']))
        for d in N.PRESENTACIONES['ley-397-1997']:
            if d.get('cita'):
                self.assertTrue(N.cita('ley-397-1997', d['art'], d['cita']), d['cita'])
        self.assertContains(self.client.get('/concurso/normas/ley-397-1997/'), 'Educación artística y cultural')
        self.assertEqual(self.client.get('/concurso/normas/ley-397-1997/presentacion/').status_code, 200)
        for slug in ('orientaciones-artistica', 'competencias-ciudadanas'):
            self.assertIn('disc_artistica', R.REFERENTES[slug]['comps'])
            self.assertEqual(self.client.get(f'/concurso/men/{slug}/presentacion/').status_code, 200, slug)
            self.assertEqual(self.client.get(f'/concurso/men/{slug}/orbita/').status_code, 200, slug)
        self.assertContains(self.client.get('/concurso/guias/?ruta=artistica'), 'Competencia: apreciación estética')
        self.assertNotContains(self.client.get('/concurso/guias/?ruta=deporte'), 'Competencia: sensibilidad')
        # tecnología e informática: Ley 1341 de 2009 (art. 39) y Serie Guías N.° 30
        self.assertTrue({'ley-115-1994', 'ley-1341-2009', 'decreto-1290-2009'} <= set(por_comp['disc_tecnologia']))
        for d in N.PRESENTACIONES['ley-1341-2009']:
            if d.get('cita'):
                self.assertTrue(N.cita('ley-1341-2009', d['art'], d['cita']), d['cita'])
        self.assertContains(self.client.get('/concurso/normas/ley-1341-2009/'), 'alfabetización digital')
        self.assertEqual(self.client.get('/concurso/normas/ley-1341-2009/presentacion/').status_code, 200)
        self.assertIn('disc_tecnologia', R.REFERENTES['orientaciones-tecnologia']['comps'])
        self.assertEqual(self.client.get('/concurso/men/orientaciones-tecnologia/presentacion/').status_code, 200)
        self.assertEqual(self.client.get('/concurso/men/orientaciones-tecnologia/orbita/').status_code, 200)
        self.assertContains(self.client.get('/concurso/guias/?ruta=tecnologia'), 'Alfabetización tecnológica')
        # ética y valores humanos: Lineamientos Curriculares (MEN, 1998) y normas comunes
        self.assertTrue({'constitucion-1991', 'ley-115-1994', 'decreto-1290-2009', 'ley-1620-2013'}
                        <= set(por_comp['disc_etica']))
        self.assertIn('disc_etica', R.REFERENTES['lineamientos-etica']['comps'])
        self.assertIn('disc_etica', R.REFERENTES['competencias-ciudadanas']['comps'])
        self.assertEqual(self.client.get('/concurso/men/lineamientos-etica/presentacion/').status_code, 200)
        self.assertEqual(self.client.get('/concurso/men/lineamientos-etica/orbita/').status_code, 200)
        self.assertContains(self.client.get('/concurso/guias/?ruta=etica'), 'Juicio y razonamiento moral')
        self.assertNotContains(self.client.get('/concurso/guias/?ruta=tecnologia'), 'Juicio y razonamiento moral')
        # educación religiosa: Ley 133 de 1994 y Decreto 1075 (sección 2.3.3.4.4, antes Decreto 4500 de 2006)
        self.assertTrue({'constitucion-1991', 'ley-115-1994', 'ley-133-1994', 'd1075-religion', 'decreto-1290-2009'}
                        <= set(por_comp['disc_religion']))
        for slug in ('ley-133-1994', 'd1075-religion'):
            for d in N.PRESENTACIONES[slug]:
                if d.get('cita'):
                    self.assertTrue(N.cita(slug, d['art'], d['cita']), d['cita'])
            self.assertEqual(self.client.get(f'/concurso/normas/{slug}/presentacion/').status_code, 200, slug)
        self.assertContains(self.client.get('/concurso/normas/ley-133-1994/'), 'Ninguna Iglesia o confesión religiosa')
        self.assertContains(self.client.get('/concurso/normas/d1075-religion/'), 'programa alternativo')
        self.assertContains(self.client.get('/concurso/guias/?ruta=religion'), 'Libertad de optar y programa alternativo')

    def test_material_al_inicio_del_curso_y_de_cada_unidad(self):
        # Guías de estudio, normas y documentos a la mano al abrir la unidad (no solo en las pestañas de arriba).
        from concurso.models import Documento
        r = self.client.get('/concurso/unidad/ingles/disc_ingles/')
        self.assertContains(r, 'id="cd-material-datos"')
        self.assertContains(r, 'data-url-documentos="/concurso/documentos/"')
        m = r.context['material']
        guias_ing = [g for g in m['guias']['disc_ingles'] if 'ingles' in g['rutas']]
        self.assertEqual(len(guias_ing), 8)
        self.assertTrue(all(g['u'].startswith('/concurso/guias/') and g['t'] for g in guias_ing))
        self.assertFalse(any('matematicas' in g['rutas'] for g in m['guias']['disc_ingles']))   # no se cruzan
        self.assertTrue(any('ingles' in g['rutas'] for g in m['guias']['general']))            # «Cómo es el concurso»
        self.assertTrue(m['docs'] and all('ingles' in d['rutas'] for d in m['docs']))          # documentos para todas
        # el documento pedido desde la unidad llega abierto en la página de documentos
        d = Documento.objects.filter(activo=True).order_by('-pk').first()
        r = self.client.get(f'/concurso/documentos/?ruta=ingles&doc={d.pk}')
        self.assertContains(r, f'id="doc-{d.pk}" open')
        self.assertContains(self.client.get('/concurso/documentos/?ruta=ingles&doc=999999'), 'open>', count=1)
        self.assertContains(self.client.get('/concurso/guias/?ruta=ingles'), 'id="sec-disc_ingles"')

    def test_presentacion_orbita_de_normas_y_documentos_men(self):
        # La misma presentación, vista como «Presentación Órbita» (estilo Prezi) con el reproductor de Mis presentaciones.
        r = self.client.get('/concurso/normas/ley-1651-2013/presentacion/')
        self.assertContains(r, 'href="/concurso/normas/ley-1651-2013/orbita/"')
        r = self.client.get('/concurso/normas/ley-1651-2013/orbita/')
        self.assertEqual(r.status_code, 200)
        motor = r.context['motor']
        self.assertEqual(motor['contenido']['estilo'], 'lienzo')
        self.assertGreater(len(motor['contenido']['escenas']), 5)
        self.assertContains(r, 'href="/concurso/normas/ley-1651-2013/presentacion/"')
        self.assertNotContains(r, 'id="abrir-grabar"')                 # solo verla: sin grabar ni editar
        r = self.client.get('/concurso/men/estandares-ingles/orbita/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(self.client.get('/concurso/men/estandares-ingles/presentacion/'), '/concurso/men/estandares-ingles/orbita/')
        self.assertEqual(self.client.get('/concurso/normas/no-existe/orbita/').status_code, 404)
        self.assertEqual(self.client.get('/concurso/men/no-existe/orbita/').status_code, 404)
        self.assertContains(self.client.get('/concurso/normas/ley-1651-2013/presentacion/'), 'Presentación Órbita')
        from materiales.models import Presentacion
        self.assertEqual(dict(Presentacion.ESTILOS)['lienzo'], 'Presentación Órbita')
        self.assertEqual(dict(Presentacion.ESTILOS)['pizarra'], 'TrazoVivo')
        self.assertContains(self.client.get('/concurso/normas/ley-1651-2013/presentacion/'), 'TrazoVivo')

    def test_guias_y_documentos_comunes_llegan_a_las_areas_nuevas(self):
        r = self.client.get('/concurso/guias/?ruta=lenguaje')
        self.assertContains(r, 'Competencias básicas: lectura crítica')
        self.assertContains(r, '<optgroup label="Docente de aula">', html=False)
        self.assertContains(r, '<option value="lenguaje" selected>Docente de lengua castellana</option>', html=False)
        self.assertContains(self.client.get('/concurso/documentos/?ruta=lenguaje'), 'Anexo Técnico')
        self.assertContains(self.client.get('/concurso/documentos/?ruta=rural'), 'Anexo Técnico')
        self.assertEqual(self.client.get('/concurso/unidad/ingles/disc_ingles/').status_code, 200)
        self.assertEqual(self.client.get('/concurso/unidad/ingles/disciplinar/').status_code, 404)


class MisCapacitaciones(TestCase):
    """Portada de Capacitaciones: bienvenida y «Mis capacitaciones» guardadas."""
    def setUp(self):
        self.doc = User.objects.create_user('profe_mias', password='x')
        self.client.force_login(self.doc)

    def _mias(self):
        from concurso.models import ProgresoConcurso
        return ProgresoConcurso.objects.get(usuario=self.doc).datos.get('mias')

    def test_portada_con_bienvenida_y_vacia(self):
        r = self.client.get('/concurso/capacitaciones/')
        self.assertContains(r, 'Le damos la bienvenida a este espacio de mcolegio')
        self.assertContains(r, 'Queremos y creemos en su mejora constante.')
        self.assertContains(r, 'Todavía no ha guardado ninguna capacitación.')
        self.assertContains(r, 'Guardar Docente de inglés en Mis capacitaciones')

    def test_guardar_quitar_y_abrir(self):
        r = self.client.post('/concurso/capacitaciones/mias/', {'ruta': 'ingles', 'accion': 'guardar'})
        self.assertRedirects(r, '/concurso/capacitaciones/#mias', fetch_redirect_response=False)
        self.assertEqual(self._mias(), ['ingles'])
        # Abrir una capacitación también la guarda, y el progreso del navegador no la borra.
        self.client.get('/concurso/curso/coordinador/')
        self.assertEqual(self._mias(), ['ingles', 'coordinador'])
        self.client.post('/concurso/guardar/', '{"ruta": "coordinador"}', content_type='application/json')
        self.assertEqual(self._mias(), ['ingles', 'coordinador'])
        r = self.client.get('/concurso/capacitaciones/')
        self.assertContains(r, 'Quitar Docente de inglés de Mis capacitaciones')
        self.assertContains(r, 'La última que abrió')
        self.client.post('/concurso/capacitaciones/mias/', {'ruta': 'ingles', 'accion': 'quitar'})
        self.assertEqual(self._mias(), ['coordinador'])
        self.assertEqual(self.client.post('/concurso/capacitaciones/mias/', {'ruta': 'nada', 'accion': 'guardar'}).status_code, 404)

    def test_el_menu_capacitar_lleva_a_la_portada(self):
        from salon_digital.espacios import ESPACIOS
        self.assertIn(('capacitaciones', 'Capacitaciones', 'fa-graduation-cap', 'concurso:escoger'), ESPACIOS)
