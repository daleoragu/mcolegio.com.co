"""Mis presentaciones: diapositivas, TrazoVivo y Presentación Órbita (crear, guardar, compartir, enviar, exportar)."""
import io
import json

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, SimpleTestCase, TestCase

from aula.models import Aula, Material
from materiales import presentaciones as P
from materiales.models import AudioPresentacion, Imagen, Presentacion
from salon_digital.models import Cuenta, Grupo


def png(ancho=40, alto=30, color='#2563eb'):
    from PIL import Image
    b = io.BytesIO()
    Image.new('RGB', (ancho, alto), color).save(b, 'PNG')
    return b.getvalue()


class Limpiar(SimpleTestCase):
    def test_limpia_todo_lo_que_llega(self):
        c = P.limpiar({'tema': {'papel': 'raro', 'color': 'javascript:alert(1)', 'fuente': 'Comic'},
                       'mano': 'garra', 'escenas': [
                           {'id': '<x>', 'x': 1e12, 'transicion': 'explota', 'espera': -5, 'elementos': [
                               {'tipo': 'texto', 'texto': 'Hola' * 2000, 'tam': 9999, 'x': 10, 'y': 10, 'w': 300, 'h': 100,
                                'entrada': {'efecto': 'magia', 'dur': 99}},
                               {'tipo': 'script', 'x': 0},
                               {'tipo': 'icono', 'icono': 'libro', 'x': 0, 'y': 0, 'w': 100, 'h': 100},
                               {'tipo': 'forma', 'forma': 'pentagrama', 'x': 0, 'y': 0, 'w': 100, 'h': 100},
                               {'tipo': 'imagen', 'imagen': 'abc', 'x': 0, 'y': 0, 'w': 100, 'h': 100}]}]}, 'pizarra')
        self.assertEqual(c['estilo'], 'pizarra')
        self.assertEqual(c['tema']['papel'], 'blanco')
        self.assertNotIn('javascript', json.dumps(c))
        self.assertIn(c['mano'], P.MANOS)
        s = c['escenas'][0]
        self.assertIn(s['transicion'], P.TRANSICIONES)
        self.assertGreaterEqual(s['espera'], 0)
        tipos = [e['tipo'] for e in s['elementos']]
        self.assertNotIn('script', tipos)
        self.assertNotIn('imagen', tipos)                       # sin un id de imagen válido no queda
        t = s['elementos'][0]
        self.assertLessEqual(len(t['texto']), 5000)
        self.assertLessEqual(t['tam'], 400)
        self.assertIn(t['entrada']['efecto'], P.EFECTOS)
        self.assertLessEqual(t['entrada']['dur'], 30)
        forma = next(e for e in s['elementos'] if e['tipo'] == 'forma')
        self.assertIn(forma['forma'], P.FORMAS)

    def test_voltear_imagenes_y_textos(self):
        c = P.limpiar({'escenas': [{'elementos': [
            {'tipo': 'imagen', 'imagen': 1, 'x': 0, 'y': 0, 'w': 100, 'h': 80, 'espejo_h': True, 'giro': 30},
            {'tipo': 'texto', 'texto': 'Hola', 'espejo_v': 1},
            {'tipo': 'forma', 'forma': 'rect', 'espejo_h': 'no-es-bool-pero-cuenta'}]}]}, 'pizarra')
        a, b, f = c['escenas'][0]['elementos']
        self.assertEqual((a['espejo_h'], a['espejo_v'], a['giro']), (True, False, 30))
        self.assertEqual((b['espejo_h'], b['espejo_v']), (False, True))
        self.assertIs(f['espejo_h'], True)

    def test_camara_al_grabar(self):
        base = {'tipo': 'forma', 'forma': 'rect', 'x': 0, 'y': 0, 'w': 100, 'h': 100}
        c = P.limpiar({'escenas': [{'elementos': [
            dict(base, camara={'modo': 'elemento', 'cerca': 99, 'volver': False}),
            dict(base, camara={'modo': 'parte', 'x': 10, 'y': 20, 'w': 480, 'h': 270}),
            dict(base, camara={'modo': 'escena'}),
            dict(base, camara={'modo': '<script>'}), dict(base, camara='nada')]}]}, 'pizarra')
        a, b, sin, mala, rara = c['escenas'][0]['elementos']
        self.assertEqual(a['camara'], {'modo': 'elemento', 'cerca': 4, 'volver': False})
        self.assertEqual(b['camara'], {'modo': 'parte', 'cerca': 1.6, 'volver': True, 'x': 10, 'y': 20, 'w': 480, 'h': 270})
        for e in (sin, mala, rara):
            self.assertNotIn('camara', e)

    def test_estilos_de_mano_letra_papel_y_pintado(self):
        base = {'tipo': 'forma', 'forma': 'rect', 'x': 0, 'y': 0, 'w': 100, 'h': 100}
        c = P.limpiar({'tema': {'papel': 'corcho', 'fuente': 'Kalam', 'fuente_titulo': 'Permanent Marker'},
                       'mano': 'pincel', 'piel': 'morena', 'escenas': [{'elementos': [
                           dict(base, pintado='crayon', entrada={'efecto': 'mano', 'desde': 'izquierda'}),
                           dict(base, pintado='fuego', entrada={'efecto': 'contorno', 'desde': 'atras'}),
                           {'tipo': 'icono', 'icono': 'libro', 'x': 0, 'y': 0, 'w': 50, 'h': 50, 'pintado': 'acuarela',
                            'entrada': {'efecto': 'revelar'}},
                           {'tipo': 'texto', 'texto': 'Hola', 'fuente': 'Dancing Script', 'entrada': {'efecto': 'maquina'}}]}]},
                      'pizarra')
        self.assertEqual((c['tema']['papel'], c['tema']['fuente'], c['tema']['fuente_titulo']), ('corcho', 'Kalam', 'Permanent Marker'))
        self.assertEqual((c['mano'], c['piel']), ('pincel', 'morena'))
        a, b, ic, t = c['escenas'][0]['elementos']
        self.assertEqual((a['pintado'], a['entrada']['efecto'], a['entrada']['desde']), ('crayon', 'mano', 'izquierda'))
        self.assertEqual((b['pintado'], b['entrada']['efecto'], b['entrada']['desde']), ('liso', 'contorno', 'abajo'))
        self.assertEqual((ic['pintado'], ic['entrada']['efecto']), ('acuarela', 'revelar'))
        self.assertEqual((t['fuente'], t['entrada']['efecto']), ('Dancing Script', 'maquina'))
        self.assertEqual(P.limpiar({'piel': 'verde'})['piel'], 'clara')
        modos = P.limpiar({'movimiento': 'loco', 'pizarra_modo': 'paginas', 'escenas': [{'transicion': 'borrar'}]})
        self.assertEqual((modos['movimiento'], modos['pizarra_modo']), ('natural', 'paginas'))
        self.assertEqual(modos['escenas'][0]['transicion'], 'borrar')
        # TrazoVivo: plano secuencia y panorámica final vienen encendidos y se pueden apagar.
        self.assertEqual((modos['secuencia'], modos['panoramica']), (True, True))
        apagado = P.limpiar({'secuencia': False, 'panoramica': False})
        self.assertEqual((apagado['secuencia'], apagado['panoramica']), (False, False))
        self.assertEqual(P.limpiar({'mano_img': 'gatico-naranja-marcador'})['mano_img'], 'gatico-naranja-marcador')
        self.assertEqual(P.limpiar({'mano_img': '../../etc/passwd'})['mano_img'], '')
        import os
        from django.conf import settings
        carpeta = os.path.join(settings.BASE_DIR, 'materiales', 'static', 'materiales', 'presentaciones', 'manos')
        import re
        banco = os.path.join(carpeta, '..', 'banco')
        claves = re.findall(r"'(banco-[a-z]+-[a-z0-9-]+)'", open(os.path.join(carpeta, '..', 'iconos.js'), encoding='utf-8').read())
        self.assertGreaterEqual(len(claves), 10)
        for clave in claves:                   # cada dibujo ilustrado tiene su imagen
            self.assertTrue(os.path.exists(os.path.join(banco, clave + '.webp')), clave)
            self.assertEqual(P.limpiar({'escenas': [{'elementos': [{'tipo': 'icono', 'icono': clave}]}]})['escenas'][0]['elementos'][0]['icono'], clave)
        for clave in P.MANOS_IMAGEN:           # cada mano del menú tiene su imagen
            self.assertTrue(os.path.exists(os.path.join(carpeta, f'mano-{clave}.webp')), clave)
        solo = P.limpiar({'escenas': [{'elementos': [dict(base, entrada={'efecto': 'trazo'})]}]})
        self.assertEqual(solo['escenas'][0]['elementos'][0]['entrada']['efecto'], 'trazo')
        # Cada papel oscuro tiene su fondo para PowerPoint
        for papel in P.PAPELES_OSCUROS:
            self.assertIn(papel, P.FONDOS_PAPEL)

    def test_banco_de_dibujos_tiene_sus_imagenes(self):
        import re
        from pathlib import Path
        base = Path(P.__file__).resolve().parent / 'static' / 'materiales' / 'presentaciones'
        claves = re.findall(r"'(banco-[a-z0-9-]+)': \{t:", (base / 'iconos.js').read_text())
        self.assertGreaterEqual(len([c for c in claves if c.startswith('banco-c2-')]), 40)
        for c in claves:
            self.assertTrue(P._ICONO.match(c), c)
            self.assertTrue((base / 'banco' / f'{c}.webp').exists(), c)

    def test_mano_de_cada_objeto(self):
        el = lambda m: {'tipo': 'forma', 'forma': 'rect', 'x': 0, 'y': 0, 'w': 100, 'h': 100, 'mano_el': m}
        c = P.limpiar({'escenas': [{'elementos': [el('abierta'), el('pinza'), el('<x>'), el('')]}]})
        manos = [e.get('mano_el') for e in c['escenas'][0]['elementos']]
        self.assertEqual(manos, ['abierta', 'pinza', None, None])

    def test_personaje_que_habla(self):
        base = {'tipo': 'personaje', 'x': 10, 'y': 10, 'w': 400, 'h': 400}
        c = P.limpiar({'escenas': [{'elementos': [
            dict(base, personaje='docente-mujer', habla='Hola <b>' + 'a' * 900, boca='ilustrada', gesto='sonrisa',
                 labios='oscuro', globo=1, voz_escena=False, bx=2, by=0.4, bw='nada',
                 voz_eq='Microsoft Salome Online (Natural)' + 'x' * 200, voz_tono='nino'),
            dict(base, personaje='docente-mujer', boca='rara', gesto='enojo', labios='verde', voz_eq={'a': 1}, voz_tono='chillona'),
            dict(base, personaje='../../etc/passwd'),
            dict(base)]}]})
        els = c['escenas'][0]['elementos']
        self.assertEqual(len(els), 2)                      # personaje desconocido o sin personaje: fuera
        a, b = els
        self.assertEqual((a['boca'], a['gesto'], a['labios'], a['globo'], a['voz_escena']), ('ilustrada', 'sonrisa', 'oscuro', True, False))
        self.assertEqual(len(a['habla']), P.MAX_HABLA)
        self.assertEqual((a['bx'], a['by']), (1, 0.4))
        self.assertNotIn('bw', a)                          # inválido: se usa el del personaje
        self.assertEqual((b['boca'], b['gesto'], b['labios'], b['globo'], b['voz_escena']), ('caricatura', 'reposo', '', False, True))
        self.assertNotIn('bx', b)
        self.assertEqual((len(a['voz_eq']), a['voz_tono']), (100, 'nino'))     # voz del equipo
        self.assertEqual((b['voz_eq'], b['voz_tono']), ('', 'normal'))
        # Cada personaje y cada boca tienen su imagen; la tabla de bocas del motor coincide con la del servidor.
        import re
        from pathlib import Path
        raiz = Path(P.__file__).resolve().parent / 'static' / 'materiales' / 'presentaciones'
        for k in P.PERSONAJES:
            self.assertTrue((raiz / 'personajes' / f'personaje-{k}.webp').exists(), k)
            self.assertIn(k, P.BOCA_PERSONAJE)
        for estilo in P.BOCAS:
            for v in P.VISEMAS:
                self.assertTrue((raiz / 'bocas' / f'boca-{estilo}-{v}.webp').exists(), (estilo, v))
        motor = (raiz / 'motor.js').read_text()
        for k, (bx, by, bw) in P.BOCA_PERSONAJE.items():
            self.assertRegex(motor, re.escape(f"'{k}': {{n: ") + r"[^}]*" + re.escape(f"b: [{bx}, {by}, {bw}]"))
        # Para PowerPoint: el personaje con la boca quieta
        from PIL import Image
        datos = P.imagen_personaje(a)
        self.assertEqual(Image.open(io.BytesIO(datos)).mode, 'RGBA')

    def test_plantillas_de_los_tres_estilos(self):
        for estilo in P.ESTILOS:
            for nombre in P.PLANTILLAS:
                c = P.plantilla(estilo, nombre, 'El agua')
                self.assertEqual(c['estilo'], estilo)
                self.assertEqual(c['escenas'][0]['elementos'][0]['texto'], 'El agua')
                self.assertEqual(c, P.limpiar(c, estilo))         # ya sale limpia
        pizarra = P.plantilla('pizarra', 'clase', 'x')
        self.assertTrue(all(e['entrada']['efecto'] == 'dibujar' for s in pizarra['escenas'] for e in s['elementos']))
        # En el lienzo todo se ve desde el principio y la portada es grande en el centro
        lienzo = P.plantilla('lienzo', 'mapa', 'x')
        self.assertTrue(all(e['entrada']['efecto'] == 'ninguno' for s in lienzo['escenas'] for e in s['elementos']))
        self.assertEqual(lienzo['escenas'][0]['escala'], 3)
        self.assertTrue(all(s['escala'] == 1 for s in lienzo['escenas'][1:]))


class MisPresentaciones(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.u = User.objects.create_user('profe', password='x', first_name='Ana')
        cls.cuenta = Cuenta.objects.create(usuario=cls.u, slug='ana', nombre_publico='Ana', estado='verificada', plan='ilimitado')
        cls.otro = User.objects.create_user('otro', password='x', first_name='Beto')
        Cuenta.objects.create(usuario=cls.otro, slug='beto', nombre_publico='Beto', estado='verificada', plan='ilimitado')

    def setUp(self):
        self.c = Client(HTTP_HOST='localhost')
        self.c.force_login(self.u)

    def crear(self, estilo='diapositivas', plantilla='clase', titulo='Las plantas'):
        self.c.post('/materiales/presentaciones/crear/', {'titulo': titulo, 'estilo': estilo, 'plantilla': plantilla})
        return Presentacion.objects.filter(propietario=self.u).latest('pk')

    def guardar(self, p, contenido, cliente=None, **extra):
        return (cliente or self.c).post(f'/materiales/presentaciones/{p.pk}/guardar/',
                                        json.dumps({'contenido': contenido, 'estilo': contenido.get('estilo'), **extra}),
                                        content_type='application/json')

    def imagen(self, usuario):
        img = Imagen(propietario=usuario, ancho=40, alto=30, peso=100)
        img.archivo.save('f.png', ContentFile(png()), save=False)
        img.save()
        return img

    def test_crear_editar_presentar_duplicar_y_eliminar(self):
        r = self.c.get('/materiales/presentaciones/')
        self.assertContains(r, 'Mis presentaciones')
        self.assertContains(self.c.get('/materiales/'), '/materiales/presentaciones/')
        p = self.crear('lienzo', 'mapa', 'Los ecosistemas')
        self.assertEqual((p.estilo, p.titulo), ('lienzo', 'Los ecosistemas'))
        r = self.c.get(f'/materiales/presentaciones/{p.pk}/')
        self.assertContains(r, 'presentaciones/editor.js')
        self.assertContains(r, 'id="pe-datos"')
        r = self.c.get(f'/materiales/presentaciones/{p.pk}/presentar/')
        self.assertContains(r, 'presentaciones/motor.js')
        self.assertContains(r, 'id="abrir-grabar"')                 # el docente puede descargar el video
        self.c.post(f'/materiales/presentaciones/{p.pk}/duplicar/')
        self.assertEqual(Presentacion.objects.filter(propietario=self.u).count(), 2)
        self.c.post(f'/materiales/presentaciones/{p.pk}/eliminar/')
        self.assertFalse(Presentacion.objects.filter(pk=p.pk).exists())
        # Las de otro docente no se ven
        ajena = Presentacion.objects.create(propietario=self.otro, titulo='Ajena', contenido=P.plantilla('diapositivas', 'en_blanco', 'A'))
        for url in ('', 'presentar/'):
            self.assertEqual(self.c.get(f'/materiales/presentaciones/{ajena.pk}/{url}').status_code, 404)
        self.assertEqual(self.guardar(ajena, ajena.contenido).status_code, 404)

    def test_guardar_con_version_y_conflicto(self):
        p = self.crear()
        c = dict(p.contenido)
        c['escenas'][0]['elementos'][0]['texto'] = 'Cambiado'
        j = self.guardar(p, c, version=p.version, titulo='Nuevo título').json()
        self.assertTrue(j['ok'])
        p.refresh_from_db()
        self.assertEqual((p.titulo, p.contenido['escenas'][0]['elementos'][0]['texto']), ('Nuevo título', 'Cambiado'))
        # Otra ventana con la versión vieja: conflicto (409), salvo que fuerce
        r = self.guardar(p, c, version=p.version - 1)
        self.assertEqual(r.status_code, 409)
        self.assertTrue(r.json()['conflicto'])
        self.assertTrue(self.guardar(p, c, version=p.version - 1, forzar=True).json()['ok'])
        # Cambiar de estilo con el mismo contenido
        c['estilo'] = 'pizarra'
        self.guardar(p, c)
        p.refresh_from_db()
        self.assertEqual(p.estilo, 'pizarra')

    def test_solo_imagenes_y_audios_propios(self):
        p = self.crear()
        mia, ajena = self.imagen(self.u), self.imagen(self.otro)
        audio_ajeno = AudioPresentacion(propietario=self.otro, tipo_mime='audio/webm', peso=10, duracion=2)
        audio_ajeno.archivo.save('a.webm', ContentFile(b'x' * 10), save=False)
        audio_ajeno.save()
        c = dict(p.contenido)
        c['escenas'][0]['elementos'] += [
            {'tipo': 'imagen', 'imagen': mia.pk, 'x': 0, 'y': 0, 'w': 100, 'h': 80},
            {'tipo': 'imagen', 'imagen': ajena.pk, 'x': 0, 'y': 0, 'w': 100, 'h': 80}]
        c['escenas'][0]['voz'] = audio_ajeno.pk
        c['musica'] = {'audio': audio_ajeno.pk, 'volumen': 0.5}
        self.guardar(p, c)
        p.refresh_from_db()
        self.assertEqual(P.imagenes_usadas(p.contenido), {mia.pk})
        self.assertIsNone(p.contenido['escenas'][0]['voz'])
        self.assertIsNone(p.contenido['musica']['audio'])
        # La imagen se sirve desde mcolegio (para que el video se pueda grabar), solo al dueño
        r = self.c.get(f'/materiales/presentaciones/{p.pk}/img/{mia.pk}/')
        self.assertEqual((r.status_code, r['Content-Type']), (200, 'image/png'))
        self.assertEqual(self.c.get(f'/materiales/presentaciones/{p.pk}/img/{ajena.pk}/').status_code, 404)

    def test_subir_audio_y_voz_de_la_escena(self):
        p = self.crear()
        r = self.c.post('/materiales/presentaciones/audio/', {'audio': SimpleUploadedFile('voz.webm', b'\x1aE\xdf\xa3' + b'0' * 500, 'audio/webm'),
                                                               'duracion': '3.4'})
        j = r.json()
        self.assertTrue(j['ok'], j)
        self.assertAlmostEqual(j['duracion'], 3.4, places=1)
        x = AudioPresentacion.objects.get(pk=j['id'])
        self.assertEqual(x.propietario, self.u)
        c = dict(p.contenido)
        c['escenas'][1]['voz'] = x.pk
        self.guardar(p, c)
        p.refresh_from_db()
        self.assertEqual(p.contenido['escenas'][1]['voz'], x.pk)
        r = self.c.get(f'/materiales/presentaciones/{p.pk}/audio/{x.pk}/')
        self.assertEqual(r.status_code, 200)
        self.assertIn(f'"{x.pk}": 3.4', self.c.get(f'/materiales/presentaciones/{p.pk}/').content.decode())
        # Lo que no es audio, no
        r = self.c.post('/materiales/presentaciones/audio/', {'audio': SimpleUploadedFile('x.txt', b'hola', 'text/plain')})
        self.assertEqual(r.status_code, 400)

    def test_enlace_publico(self):
        p = self.crear()
        img = self.imagen(self.u)
        c = dict(p.contenido)
        c['escenas'][0]['elementos'].append({'tipo': 'imagen', 'imagen': img.pk, 'x': 0, 'y': 0, 'w': 100, 'h': 80})
        self.guardar(p, c)
        j = self.c.post(f'/materiales/presentaciones/{p.pk}/compartir/', {'activar': '1'}).json()
        self.assertTrue(j['publica'])
        p.refresh_from_db()
        self.assertIn(f'/materiales/p/{p.token}/', j['enlace'])
        anonimo = Client(HTTP_HOST='localhost')
        r = anonimo.get(f'/materiales/p/{p.token}/')
        self.assertContains(r, 'Las plantas')
        self.assertNotContains(r, 'id="abrir-grabar"')              # sin cuenta: solo verla
        self.assertEqual(anonimo.get(f'/materiales/p/{p.token}/img/{img.pk}/').status_code, 200)
        otra = self.imagen(self.u)                                   # suya, pero no está en la presentación
        self.assertEqual(anonimo.get(f'/materiales/p/{p.token}/img/{otra.pk}/').status_code, 404)
        # Apagar el enlace
        self.c.post(f'/materiales/presentaciones/{p.pk}/compartir/', {'activar': '0'})
        self.assertEqual(anonimo.get(f'/materiales/p/{p.token}/').status_code, 404)
        self.assertEqual(anonimo.get('/materiales/p/no-existe/').status_code, 404)

    def test_enviar_a_las_clases(self):
        g1 = Grupo.objects.create(propietario=self.cuenta, nombre='7-01')
        a1 = Aula.objects.create(grupo=g1)
        p = self.crear()
        self.c.post(f'/materiales/presentaciones/{p.pk}/enviar/', {'aulas': [a1.pk]})
        m = Material.objects.get(aula=a1)
        p.refresh_from_db()
        self.assertTrue(p.publica)
        self.assertEqual(m.tipo, 'enlace')
        self.assertIn(p.token, m.enlace)
        self.assertEqual(p.enviados, {str(a1.pk): m.pk})
        # Enviarla otra vez no repite el material: lo actualiza
        p.titulo = 'Las plantas II'
        p.save()
        self.c.post(f'/materiales/presentaciones/{p.pk}/enviar/', {'aulas': [a1.pk]})
        self.assertEqual(Material.objects.filter(aula=a1).count(), 1)
        self.assertEqual(Material.objects.get(aula=a1).titulo, 'Las plantas II')

    def test_powerpoint_y_pdf(self):
        from pptx import Presentation as Pptx
        p = self.crear()
        img = self.imagen(self.u)
        c = dict(p.contenido)
        c['escenas'][0]['elementos'].append({'tipo': 'imagen', 'imagen': img.pk, 'x': 100, 'y': 100, 'w': 400, 'h': 300})
        c['escenas'][0]['notas'] = 'Saludar al curso'
        c['escenas'][0]['elementos'].append({'tipo': 'personaje', 'personaje': 'robot', 'habla': 'Hola', 'x': 900, 'y': 100, 'w': 300, 'h': 400})
        self.guardar(p, c)
        p.refresh_from_db()
        s1 = p.contenido['escenas'][1]
        icono = next(e for e in s1['elementos'] if e['tipo'] == 'icono')
        r = self.c.post(f'/materiales/presentaciones/{p.pk}/pptx/',
                        {f'icono_{s1["id"]}__{icono["id"]}': SimpleUploadedFile('i.png', png(), 'image/png')})
        self.assertEqual(r.status_code, 200)
        self.assertIn('las-plantas.pptx', r['Content-Disposition'])
        prs = Pptx(io.BytesIO(r.content))
        self.assertEqual(len(prs.slides), len(p.contenido['escenas']))
        textos = [sh.text_frame.text for sh in prs.slides[0].shapes if sh.has_text_frame]
        self.assertIn('Las plantas', textos)
        self.assertEqual(prs.slides[0].notes_slide.notes_text_frame.text, 'Saludar al curso')
        fotos = [sh for sl in prs.slides for sh in sl.shapes if sh.shape_type == 13]
        self.assertEqual(len(fotos), 3)                              # la imagen, el personaje y el ícono dibujado
        # PDF: una página por escena dibujada en el navegador
        paginas = {f'pagina_{k}': SimpleUploadedFile(f'p{k}.png', png(160, 90), 'image/png') for k in range(3)}
        r = self.c.post(f'/materiales/presentaciones/{p.pk}/pdf/', paginas)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.content.startswith(b'%PDF'))
        self.assertEqual(r.content.count(b'/Type /Page\n') + r.content.count(b'/Type /Page '), 3)
        self.assertEqual(self.c.post(f'/materiales/presentaciones/{p.pk}/pdf/', {}).status_code, 400)
