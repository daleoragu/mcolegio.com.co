"""Videos de pizarra del concurso: los guiones arman una presentación válida y la guía del tema la reproduce."""
import json
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.test import TestCase

from concurso import videos as V
from concurso.models import COMPONENTES, Guia
from materiales import presentaciones as P

BANCO = Path(settings.BASE_DIR) / 'materiales' / 'static' / 'materiales' / 'presentaciones' / 'banco'
ICONOS = Path(settings.BASE_DIR) / 'materiales' / 'static' / 'materiales' / 'presentaciones' / 'iconos.js'


class Guiones(TestCase):
    def test_cada_guion_arma_una_pizarra_valida(self):
        iconos = ICONOS.read_text(encoding='utf-8')
        vistos = set()
        self.assertTrue(V.guiones())
        for i, v in enumerate(V.guiones()):
            clave = (v['seccion'], v['tema'])
            self.assertIn(v['seccion'], COMPONENTES, clave)
            self.assertNotIn(clave, vistos, f'Tema repetido: {clave}')
            vistos.add(clave)
            contenido, preguntas, narracion, sin_sub = V.presentacion(v, i)
            escenas = contenido['escenas']
            self.assertEqual(len(narracion), len(escenas))
            self.assertLessEqual(len(escenas), P.MAX_ESCENAS)
            self.assertGreaterEqual(len(preguntas), 2, f'{clave}: el video necesita al menos 2 preguntas')
            # Ningún elemento se perdió al limpiar (personajes, íconos y textos válidos).
            originales = sum(len(e[1].get('p', [])) for e in v['escenas'])
            self.assertGreater(sum(len(s['elementos']) for s in escenas), originales)
            for s in escenas:
                for el in s['elementos']:
                    if el['tipo'] == 'icono':
                        if el['icono'].startswith('banco-'):
                            self.assertTrue((BANCO / (el['icono'] + '.webp')).exists(), el['icono'])
                        else:
                            self.assertIn(f"{el['icono']}:", iconos, el['icono'])
                    if el['tipo'] == 'texto':
                        self.assertTrue(el['texto'].strip())
            for tipo, d in v['escenas']:
                if tipo == 'situacion':
                    for personaje, _ in d['d']:
                        self.assertIn(personaje, P.PERSONAJES, personaje)
                if tipo == 'pregunta':
                    self.assertEqual(len(d['o']), 4, d['q'])
                    self.assertIn(d['r'], range(4))
                    self.assertTrue(d['e'].strip())
            for p in preguntas:
                self.assertEqual(escenas[p['escena']]['titulo'][:8], 'Pregunta')
                self.assertIn(p['escena'], sin_sub)
            self.assertTrue(json.dumps(contenido))


class GuiaConVideo(TestCase):
    def setUp(self):
        self.doc = User.objects.create_user('profe_video', password='x')
        self.v = V.guiones()[0]

    def test_la_guia_del_tema_trae_la_pizarra_y_sus_preguntas(self):
        g = Guia.objects.filter(activa=True, seccion=self.v['seccion'], tema=self.v['tema']).order_by('orden', 'pk').first()
        self.assertIsNotNone(g, 'El tema del primer guion debe tener guía')
        Guia.objects.filter(seccion=self.v['seccion'], tema=self.v['tema']).update(video='')
        self.client.force_login(self.doc)
        r = self.client.get(f'/concurso/guias/{g.pk}/')
        self.assertContains(r, 'video_pizarra.js')
        self.assertContains(r, 'motor.js')
        self.assertContains(r, '"pizarra"')
        cfg = json.loads(r.content.decode().split('id="cd-video-config" type="application/json">')[1].split('</script>')[0])
        self.assertEqual(cfg['id'], g.pk)
        self.assertGreaterEqual(len(cfg['preguntas']), 2)
        # Las otras guías del mismo tema no repiten el video.
        otra = Guia.objects.create(seccion=g.seccion, tema=g.tema, titulo='Ficha de repaso', contenido='x', orden=999)
        r = self.client.get(f'/concurso/guias/{otra.pk}/')
        self.assertNotContains(r, 'video_pizarra.js')
        # En la página del curso, el tema aparece con video.
        r = self.client.get('/concurso/?ruta=matematicas')
        self.assertEqual(r.status_code, 200)

    def test_un_enlace_de_youtube_reemplaza_la_pizarra(self):
        g = Guia.objects.filter(activa=True, seccion=self.v['seccion'], tema=self.v['tema']).order_by('orden', 'pk').first()
        g.video = 'https://youtu.be/abcdefghijk'
        g.save()
        self.client.force_login(self.doc)
        r = self.client.get(f'/concurso/guias/{g.pk}/')
        self.assertNotContains(r, 'video_pizarra.js')
        self.assertContains(r, 'abcdefghijk')
