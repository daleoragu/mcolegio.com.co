"""Mis presentaciones: diapositivas, TrazoVivo y Presentación Órbita (crear, guardar, compartir, enviar, exportar)."""
import io
import json

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, SimpleTestCase, TestCase

from aula.models import Aula, Material
from materiales import presentaciones as P
from materiales.models import AudioPresentacion, Imagen, Presentacion, VozGuardada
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
        self.assertIn('banco-c-con-mazo', claves)
        self.assertGreaterEqual(len([c for c in claves if c.startswith('banco-c-')]), 140)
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

    def test_crear_escogiendo_solo_el_tipo_y_nombrar_dentro(self):
        r = self.c.get('/materiales/presentaciones/')
        self.assertContains(r, '¿Qué tipo de presentación quiere hacer?')
        self.assertContains(r, 'Crear presentación')
        r = self.c.post('/materiales/presentaciones/crear/', {'estilo': 'lienzo'})
        p = Presentacion.objects.filter(propietario=self.u).latest('pk')
        self.assertRedirects(r, f'/materiales/presentaciones/{p.pk}/?nueva=1', fetch_redirect_response=False)
        self.assertEqual((p.titulo, p.estilo), ('Presentación sin título', 'lienzo'))
        otra = self.crear(titulo='Las plantas')
        r = self.c.get(f'/materiales/presentaciones/{p.pk}/?nueva=1')
        self.assertContains(r, 'pe-nombrar')                                # el nombre se escribe arriba
        self.assertContains(r, f'/materiales/presentaciones/{otra.pk}/')     # «Abrir» otra presentación
        self.assertContains(r, 'Las plantas')
        self.assertNotContains(self.c.get(f'/materiales/presentaciones/{otra.pk}/'), 'pe-nombrar')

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


class EscenaPlayYMixta(SimpleTestCase):
    """Entradas, énfasis, salidas, sonidos, escenarios y forma de cada escena: solo pasa lo conocido."""

    def test_linea_de_tiempo(self):
        el = {'tipo': 'personaje', 'personaje': 'robot', 'habla': 'Hola', 'voz': 7, 'voz_h': 1234, 'voz_pack': 'nina', 'globo': True, 'globo_fin': True,
              'entrada': {'efecto': 'entrar', 'desde': 'izquierda', 'dur': 0.9, 't': 2.5},
              'enfasis': [{'efecto': 'saltar', 'tras': 1, 'dur': 0.5, 'veces': 3}, {'efecto': 'mover', 'dx': 200, 'dy': -40, 'zoom': 1.5},
                          {'efecto': 'pose', 'personaje': 'no-existe'}, {'efecto': 'explotar'}, 'x'],
              'salida': {'efecto': 'corte', 'tras': 4}, 'oculto': True, 'bloqueado': 1}
        s = P.limpiar({'estilo': 'mixta', 'escenas': [{'forma': 'escenaplay', 'escenario': 'salon', 'libre': True, 'elementos': [el],
                                                       'sonidos': [{'audio': 9, 't': 1.5, 'nombre': 'Campana'}, {'audio': 'x'}, 5]}]})['escenas'][0]
        e = s['elementos'][0]
        self.assertEqual((s['forma'], s['escenario'], s['libre']), ('escenaplay', 'salon', True))
        self.assertEqual((e['entrada']['t'], e['voz'], e['voz_h'], e['voz_pack'], e['globo_fin'], e['oculto'], e['bloqueado']), (2.5, 7, 1234, 'nina', True, True, True))
        self.assertEqual([x['efecto'] for x in e['enfasis']], ['saltar', 'mover'])
        self.assertEqual((e['enfasis'][0]['veces'], e['enfasis'][1]['dx'], e['enfasis'][1]['zoom']), (3, 200, 1.5))
        self.assertEqual((e['salida']['efecto'], e['salida']['tras']), ('corte', 4))
        self.assertEqual([(x['audio'], x['t'], x['nombre']) for x in s['sonidos']], [(9, 1.5, 'Campana')])
        self.assertEqual(P.audios_usados({'escenas': [s]}), {7, 9})

    def test_lo_desconocido_no_entra(self):
        s = P.limpiar({'escenas': [{'forma': 'otra', 'escenario': '<svg>', 'sonidos': 'x', 'elementos': [
            {'tipo': 'forma', 'salida': {'efecto': 'alert(1)'}, 'enfasis': {'a': 1}, 'entrada': {'t': 'nada'}}]}]})['escenas'][0]
        self.assertFalse({'forma', 'escenario', 'sonidos', 'libre'} & set(s))
        self.assertFalse({'salida', 'enfasis', 'oculto'} & set(s['elementos'][0]))

    def test_plantillas_de_todas_las_formas(self):
        for estilo in P.ESTILOS:
            for nombre, _t in P.PLANTILLAS if isinstance(P.PLANTILLAS, (list, tuple)) else P.PLANTILLAS.items():
                with self.subTest(estilo=estilo, plantilla=nombre):
                    c = P.plantilla(estilo, nombre, 'El agua')
                    self.assertEqual(P.limpiar(c, estilo), P.limpiar(P.limpiar(c, estilo), estilo))
                    self.assertTrue(c['escenas'])
        formas = {s.get('forma') for s in P.plantilla('mixta', 'clase', 'El agua')['escenas']}
        self.assertEqual(formas, set(P.FORMAS_ESCENA))
        self.assertTrue(all(s.get('escenario') for s in P.plantilla('escenaplay', 'clase', 'El agua')['escenas']))

    def test_los_nombres_coinciden_con_los_del_navegador(self):
        import re
        from pathlib import Path
        from materiales import views_presentaciones as V
        base = Path(P.__file__).parent / 'static/materiales/presentaciones'
        esc = (base / 'escenarios.js').read_text(encoding='utf-8')
        self.assertEqual(set(re.findall(r"^        (\w+): \{n: '", esc, re.M)), set(P.ESCENARIOS))
        ed = (base / 'editor.js').read_text(encoding='utf-8')
        claves = lambda nombre: set(re.findall(r"\['(\w+)'", re.search(r'const ' + nombre + r' = \[(.*?)\];', ed, re.S).group(1)))
        self.assertEqual(claves('TRANSICIONES'), set(P.TRANSICIONES))
        self.assertEqual(claves('SALIDAS'), set(P.SALIDAS))
        self.assertEqual(claves('ENFASIS') | {'pose'}, set(P.ENFASIS))
        voz = (base / 'voz_gratis.js').read_text(encoding='utf-8')
        bloque = re.search(r'const BASES = \{(.*?)\n    \};', voz, re.S).group(1)
        self.assertEqual(set(re.findall(r"^        '?([\w-]+)'?: \{ruta", bloque, re.M)), set(V.BASES_VOZ))


class VocesGuardadas(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.u = User.objects.create_user('vocero', password='x', first_name='Vi')
        cls.otro = User.objects.create_user('ajeno', password='x', first_name='Al')
        for n, u in (('vi', cls.u), ('al', cls.otro)):
            Cuenta.objects.create(usuario=u, slug=n, nombre_publico=n, estado='verificada', plan='ilimitado')

    def setUp(self):
        self.c = Client(HTTP_HOST='localhost')
        self.c.force_login(self.u)

    def guardar(self, **d):
        return self.c.post('/materiales/presentaciones/voces/', json.dumps(d), content_type='application/json')

    def test_guardar_y_eliminar(self):
        r = self.guardar(nombre='  Don   Ramón ', base='ald', tono=0.8, vel=9, efecto='radio')
        v = VozGuardada.objects.get()
        self.assertEqual((v.propietario, v.nombre, v.base, v.tono, v.vel, v.efecto), (self.u, 'Don Ramón', 'ald', 0.8, 1.6, 'radio'))
        self.assertEqual(r.json()['voz']['id'], f'mia-{v.pk}')
        self.assertEqual(self.guardar(nombre='').status_code, 400)
        self.guardar(nombre='Rara', base='clonada', efecto='<b>')
        self.assertEqual(VozGuardada.objects.filter(nombre='Rara').values_list('base', 'efecto')[0], ('claude', ''))
        # Cada quien ve y borra solo las suyas
        self.c.post('/materiales/presentaciones/crear/', {'titulo': 'X', 'estilo': 'escenaplay', 'plantilla': 'clase'})
        p = Presentacion.objects.latest('pk')
        self.assertContains(self.c.get(f'/materiales/presentaciones/{p.pk}/'), 'Don Ram\\u00f3n')
        ajeno = Client(HTTP_HOST='localhost')
        ajeno.force_login(self.otro)
        self.assertEqual(ajeno.post(f'/materiales/presentaciones/voces/{v.pk}/eliminar/').status_code, 404)
        self.assertEqual(self.c.post(f'/materiales/presentaciones/voces/{v.pk}/eliminar/').status_code, 200)
        self.assertFalse(VozGuardada.objects.filter(pk=v.pk).exists())

    def test_tope(self):
        from materiales.views_presentaciones import MAX_VOCES
        VozGuardada.objects.bulk_create([VozGuardada(propietario=self.u, nombre=str(k)) for k in range(MAX_VOCES)])
        self.assertEqual(self.guardar(nombre='Otra').status_code, 400)

    def test_editor_y_reproductor_de_cada_tipo(self):
        for estilo in P.ESTILOS:
            with self.subTest(estilo=estilo):
                self.c.post('/materiales/presentaciones/crear/', {'titulo': 'El agua', 'estilo': estilo, 'plantilla': 'clase'})
                p = Presentacion.objects.latest('pk')
                self.assertEqual(p.estilo, estilo)
                r = self.c.get(f'/materiales/presentaciones/{p.pk}/')
                for texto in ('linea_tiempo.js', 'menu_contextual.js', 'escenarios.js', 'pe-modal-voces', 'pe-modal-escenario', 'data-voz-guardar'):
                    self.assertContains(r, texto)
                self.assertContains(self.c.get(f'/materiales/presentaciones/{p.pk}/presentar/'), 'escenarios.js')
        r = self.c.get('/materiales/presentaciones/')
        self.assertContains(r, 'value="escenaplay"')
        self.assertContains(r, 'value="mixta"')

    def test_powerpoint_con_escenario(self):
        from pptx import Presentation as Pptx
        self.c.post('/materiales/presentaciones/crear/', {'titulo': 'El agua', 'estilo': 'escenaplay', 'plantilla': 'clase'})
        p = Presentacion.objects.latest('pk')
        s = p.contenido['escenas'][0]
        sin = Pptx(io.BytesIO(self.c.post(f'/materiales/presentaciones/{p.pk}/pptx/', {}).content))
        con = Pptx(io.BytesIO(self.c.post(f'/materiales/presentaciones/{p.pk}/pptx/', {f'fondo_{s["id"]}': SimpleUploadedFile('f.png', png(160, 90), 'image/png')}).content))
        fotos = lambda prs: [x for x in prs.slides[0].shapes if x.shape_type == 13]
        self.assertEqual(len(fotos(con)), len(fotos(sin)) + 1)
        self.assertEqual((fotos(con)[0].left, fotos(con)[0].width), (0, con.slide_width))       # cubre toda la diapositiva, detrás


class Narracion(TestCase):
    """La presentación se lee sola: guion por escena, voz gratis (navegador) y voz premium (ElevenLabs con cupo)."""

    @classmethod
    def setUpTestData(cls):
        cls.u = User.objects.create_user('lectora', password='x', first_name='Lu')
        Cuenta.objects.create(usuario=cls.u, slug='lu', nombre_publico='Lu', estado='verificada', plan='ilimitado')

    def setUp(self):
        self.c = Client(HTTP_HOST='localhost')
        self.c.force_login(self.u)

    def narrar(self, texto='La Ley 1278 de 2002 es el estatuto.', voz='narradora'):
        return self.c.post('/materiales/presentaciones/narrar/', json.dumps({'texto': texto, 'voz': voz}), content_type='application/json')

    def test_guion_y_quien_lee(self):
        c = P.limpiar({'escenas': [{'narracion': 'Hola a todos.', 'voz_rol': 'profesor'}, {'voz_rol': 'pirata'}, {}]})
        self.assertEqual([(s['narracion'], s['voz_rol']) for s in c['escenas']], [('Hola a todos.', 'profesor'), ('', 'auto'), ('', 'auto')])
        self.assertTrue(c['ajustar_voz'])
        self.assertFalse(P.limpiar({'ajustar_voz': False})['ajustar_voz'])
        self.assertEqual(len(P.limpiar({'escenas': [{'narracion': 'x' * 9000}]})['escenas'][0]['narracion']), P.MAX_NARRACION)

    def test_texto_para_la_voz(self):
        from materiales.voz_texto import para_voz
        self.assertEqual(para_voz('La Ley 1278 de 2002 y el Decreto 1290.'), 'La Ley doce setenta y ocho de 2002 y el Decreto doce noventa.')
        self.assertIn('Ley 115 de 1994', para_voz('Ley 115 de 1994'))             # tres cifras: completa
        self.assertIn('Decreto diez setenta y cinco', para_voz('Decreto 1075 de 2015'))
        self.assertIn('Ley dieciséis cero uno', para_voz('Ley 1601'))
        self.assertEqual(para_voz('art. 23 (el 80%)'), 'artículo 23, el 80 por ciento')

    def test_editor_ofrece_narrar_con_voz_gratis(self):
        p = Presentacion.objects.create(propietario=self.u, titulo='T', contenido=P.plantilla('pizarra', 'en_blanco', 'T'), estilo='pizarra')
        r = self.c.get(f'/materiales/presentaciones/{p.pk}/')
        self.assertContains(r, 'id="pe-modal-narrar"')
        self.assertContains(r, 'presentaciones/voz_gratis.js')
        self.assertContains(r, 'no habilitada para su cuenta')                     # sin clave ni permiso, solo la gratis
        self.assertContains(r, '"activo": false')

    def test_premium_sin_clave_no_narra(self):
        import os
        from unittest import mock
        with mock.patch.dict(os.environ, {'ELEVENLABS_API_KEY': ''}):
            r = self.narrar()
        self.assertEqual(r.status_code, 400)
        self.assertIn('no está configurada', r.json()['error'])

    def test_premium_con_cupo(self):
        import os
        from unittest import mock
        from materiales.models import VozPremium
        respuesta = mock.Mock(status_code=200, content=b'\xff\xfb' + b'0' * 7998)      # 8000 bytes a 64 kbps = 1 s
        with mock.patch.dict(os.environ, {'ELEVENLABS_API_KEY': 'k-prueba'}), mock.patch('materiales.narracion.requests.post', return_value=respuesta) as post:
            self.assertIn('no tiene voz premium', self.narrar().json()['error'])        # sin permiso
            self.assertEqual(post.call_count, 0)
            vp = VozPremium.objects.create(usuario=self.u, caracteres_mes=100)
            editor = self.c.get(f'/materiales/presentaciones/{Presentacion.objects.create(propietario=self.u, titulo="T", contenido=P.plantilla("diapositivas", "en_blanco", "T")).pk}/')
            self.assertContains(editor, 'le quedan <span id="pn-quedan">100</span> caracteres')
            j = self.narrar().json()
            self.assertTrue(j['ok'], j)
            self.assertAlmostEqual(j['duracion'], 1.0, places=2)
            enviado = post.call_args.kwargs['json']['text']
            self.assertEqual(enviado, 'La Ley doce setenta y ocho de 2002 es el estatuto.')     # la norma por pares
            self.assertEqual(post.call_args.kwargs['headers']['xi-api-key'], 'k-prueba')
            self.assertIn('zl1Ut8dvwcVSuQSB9XkG', post.call_args.args[0])                         # la voz de la narradora
            x = AudioPresentacion.objects.get(pk=j['id'])
            self.assertEqual((x.propietario, x.tipo_mime, x.peso), (self.u, 'audio/mpeg', 8000))
            vp.refresh_from_db()
            self.assertEqual(vp.usados, len(enviado))
            self.assertEqual(j['quedan'], 100 - len(enviado))
            # No alcanza el cupo: no se llama a ElevenLabs
            n = post.call_count
            self.assertIn('No alcanza el cupo', self.narrar('x' * 90).json()['error'])
            self.assertEqual(post.call_count, n)
            # Voz desconocida
            self.assertIn('no está disponible', self.narrar('Hola', 'pirata').json()['error'])
            # Si ElevenLabs falla, el cupo se devuelve
            antes = VozPremium.objects.get(pk=vp.pk).usados
            post.return_value = mock.Mock(status_code=401, content=b'', json=lambda: {'detail': {'message': 'invalid key'}})
            self.assertIn('clave de ElevenLabs', self.narrar('Hola').json()['error'])
            self.assertEqual(VozPremium.objects.get(pk=vp.pk).usados, antes)
            # Mes nuevo: el cupo vuelve a empezar
            VozPremium.objects.filter(pk=vp.pk).update(mes='2000-01', usados=100)
            post.return_value = respuesta
            self.assertTrue(self.narrar('Hola').json()['ok'])

    def test_superusuario_sin_cupo_y_voces_extra(self):
        import os
        from unittest import mock
        from materiales import narracion
        jefe = User.objects.create_superuser('jefe', 'jefe@example.com', 'x')
        extra = {'ELEVENLABS_API_KEY': 'k', 'ELEVENLABS_VOCES_EXTRA': 'Mi voz:abc123'}
        with mock.patch.dict(os.environ, extra):
            self.assertIn('extra0', narracion.voces(jefe))
            self.assertNotIn('extra0', narracion.voces(self.u))                    # la voz propia no queda para otros
            self.assertIsNone(narracion.estado(jefe)['quedan'])


class GuionDocumentos(TestCase):
    """De un Word, PDF, texto o Excel a una presentación con guion, y de la presentación a Word y Excel (ida y vuelta)."""

    @classmethod
    def setUpTestData(cls):
        cls.u = User.objects.create_user('guionista', password='x', first_name='Gu')
        Cuenta.objects.create(usuario=cls.u, slug='gu', nombre_publico='Gu', estado='verificada', plan='ilimitado')

    def setUp(self):
        self.c = Client(HTTP_HOST='localhost')
        self.c.force_login(self.u)

    def docx(self):
        import docx
        d = docx.Document()
        d.add_heading('Los ecosistemas', 0)
        d.add_heading('Qué es un ecosistema', 1)
        d.add_paragraph('Un ecosistema es el conjunto de seres vivos y el lugar donde viven. Incluye el agua, el suelo y el aire.')
        d.add_paragraph('Los seres vivos se relacionan entre sí y con su entorno.')
        d.add_heading('Cadenas alimentarias', 1)
        d.add_paragraph('Productores', style='List Bullet')
        d.add_paragraph('Consumidores', style='List Bullet')
        b = io.BytesIO()
        d.save(b)
        return b.getvalue()

    def test_desde_word(self):
        r = self.c.post('/materiales/presentaciones/desde-documento/', {'estilo': 'pizarra', 'archivo': SimpleUploadedFile('eco.docx', self.docx())})
        p = Presentacion.objects.get(propietario=self.u)
        self.assertRedirects(r, f'/materiales/presentaciones/{p.pk}/', fetch_redirect_response=False)
        self.assertEqual((p.titulo, p.estilo), ('Los ecosistemas', 'pizarra'))
        esc = p.contenido['escenas']
        self.assertEqual([s['titulo'] for s in esc], ['Los ecosistemas', 'Qué es un ecosistema', 'Cadenas alimentarias'])
        self.assertIn('Un ecosistema es el conjunto de seres vivos y el lugar donde viven.', esc[1]['elementos'][1]['texto'])
        self.assertNotIn('Incluye el agua', esc[1]['elementos'][1]['texto'])                   # en pantalla, lo corto
        self.assertIn('Incluye el agua, el suelo y el aire.', esc[1]['narracion'])            # en el guion, todo
        self.assertEqual(esc[2]['narracion'], 'Cadenas alimentarias. Productores. Consumidores.')
        self.assertEqual((esc[1]['x'], esc[2]['x']), (1900, 3800))                             # tablero infinito

    def test_desde_texto_pegado_y_errores(self):
        self.c.post('/materiales/presentaciones/desde-documento/', {'estilo': 'diapositivas', 'titulo': 'Repaso',
                    'texto': '# La célula\nEs la unidad básica de la vida.\n\n# Sus partes\n- Membrana\n- Núcleo'})
        p = Presentacion.objects.get(propietario=self.u)
        self.assertEqual([s['titulo'] for s in p.contenido['escenas']], ['Repaso', 'La célula', 'Sus partes'])
        r = self.c.post('/materiales/presentaciones/desde-documento/', {'archivo': SimpleUploadedFile('virus.exe', b'MZ')}, follow=True)
        self.assertContains(r, 'Suba un Word')
        r = self.c.post('/materiales/presentaciones/desde-documento/', {}, follow=True)
        self.assertContains(r, 'Suba un archivo o pegue un texto')
        self.assertEqual(Presentacion.objects.filter(propietario=self.u).count(), 1)

    def test_plantilla_excel_crea_presentacion_con_quien_lee(self):
        r = self.c.get('/materiales/presentaciones/plantilla-guion/')
        self.assertEqual(r.status_code, 200)
        self.assertIn('spreadsheetml', r['Content-Type'])
        self.c.post('/materiales/presentaciones/desde-documento/', {'archivo': SimpleUploadedFile('g.xlsx', r.content)})
        p = Presentacion.objects.get(propietario=self.u)
        self.assertEqual((p.titulo, p.estilo), ('El ciclo del agua', 'pizarra'))                 # de la hoja «Ajustes»
        self.assertEqual([(s['titulo'], s['voz_rol']) for s in p.contenido['escenas']],
                         [('El ciclo del agua', 'narradora'), ('Evaporación', 'profesora'), ('Condensación', 'profesor'), ('Precipitación', 'narradora')])
        self.assertEqual(p.contenido['escenas'][3]['espera'], 3)
        self.assertEqual(p.contenido['escenas'][0]['elementos'][0]['tam'], 104)                 # la primera fila es portada

    def test_word_y_excel_de_ida_y_vuelta(self):
        from openpyxl import load_workbook
        self.c.post('/materiales/presentaciones/desde-documento/', {'archivo': SimpleUploadedFile('eco.docx', self.docx())})
        p = Presentacion.objects.get(propietario=self.u)
        w = self.c.get(f'/materiales/presentaciones/{p.pk}/word/')
        self.assertEqual(w.status_code, 200)
        import docx
        texto = '\n'.join(x.text for x in docx.Document(io.BytesIO(w.content)).paragraphs)
        self.assertIn('2. Qué es un ecosistema', texto)
        self.assertIn('Incluye el agua, el suelo y el aire.', texto)
        x = self.c.get(f'/materiales/presentaciones/{p.pk}/excel/')
        libro = load_workbook(io.BytesIO(x.content))
        h = libro['Guion']
        self.assertEqual(h['B3'].value, 'Qué es un ecosistema')
        self.assertEqual(h['H3'].value, p.contenido['escenas'][1]['id'])
        # Se edita en Excel: guion y quién lee de la escena 2, texto en pantalla, y una fila nueva al final
        h['D3'] = 'Nuevo guion para los ecosistemas.'
        h['E3'] = 'Profesor'
        h['C3'] = '• Seres vivos\n• Su entorno'
        h.append([4, 'Para cerrar', 'Gracias', 'Esto fue todo por hoy.', 'Narradora', 1, '', ''])
        b = io.BytesIO()
        libro.save(b)
        r = self.c.post(f'/materiales/presentaciones/{p.pk}/guion/', {'archivo': SimpleUploadedFile('g.xlsx', b.getvalue())})
        self.assertEqual(r.json()['cambiadas'], 3)
        self.assertEqual(r.json()['nuevas'], 1)
        p.refresh_from_db()
        e = p.contenido['escenas']
        self.assertEqual((e[1]['narracion'], e[1]['voz_rol']), ('Nuevo guion para los ecosistemas.', 'profesor'))
        self.assertEqual(e[1]['elementos'][1]['texto'], '• Seres vivos\n• Su entorno')
        self.assertEqual((e[3]['titulo'], e[3]['narracion'], e[3]['espera']), ('Para cerrar', 'Esto fue todo por hoy.', 1))
        self.assertEqual(len({s['id'] for s in e}), 4)
        # Solo el dueño
        otro = User.objects.create_user('otro2', password='x')
        Cuenta.objects.create(usuario=otro, slug='otro2', nombre_publico='O', estado='verificada', plan='ilimitado')
        c2 = Client(HTTP_HOST='localhost')
        c2.force_login(otro)
        for url in ('word/', 'excel/'):
            self.assertEqual(c2.get(f'/materiales/presentaciones/{p.pk}/{url}').status_code, 404)

    def test_presentacion_del_concurso_trae_guion(self):
        from concurso import normas as N
        from concurso.normas_a_presentacion import contenido
        c = contenido(N.presentacion('ley-1651-2013'), 'pizarra')
        self.assertTrue(all(s['narracion'] for s in c['escenas']))
        self.assertTrue(c['escenas'][0]['narracion'].startswith('Hoy repasamos Ley 1651 de 2013.'))
        pregunta = next(s for s in c['escenas'] if s['titulo'] == 'Póngase a prueba')
        self.assertIn('Opción A:', pregunta['narracion'])
        self.assertTrue(any(s['narracion'].startswith('La respuesta es la ') for s in c['escenas']))

    def test_desde_pdf(self):
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        b = io.BytesIO()
        c = canvas.Canvas(b, pagesize=letter)
        y = 740
        for linea in ('La fotosíntesis', 'Las plantas fabrican su alimento con la luz del sol. Para eso usan el',
                      'agua, el dióxido de carbono y la clorofila de sus hojas verdes.', 'Así crecen.', 'Qué produce',
                      'Produce oxígeno y glucosa, que la planta usa para crecer y vivir', 'durante el día y la noche.'):
            c.drawString(72, y, linea)
            y -= 18
        c.save()
        self.c.post('/materiales/presentaciones/desde-documento/', {'archivo': SimpleUploadedFile('f.pdf', b.getvalue())})
        p = Presentacion.objects.get(propietario=self.u)
        self.assertEqual(p.titulo, 'La fotosíntesis')
        self.assertEqual(p.contenido['escenas'][-1]['titulo'], 'Qué produce')
        self.assertIn('durante el día y la noche.', p.contenido['escenas'][-1]['narracion'])
