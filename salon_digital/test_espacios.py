"""Rediseño de Mi Salón Virtual: Inicio, Sala de Profesores, Mi Espacio, Mis Estudiantes y Planeación."""
from django.contrib.auth.models import User
from django.test import TestCase

from .models import Cuenta, Grupo, PaginaPublicada


class Espacios(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.u = User.objects.create_user('profe', password='x', first_name='David')
        cls.cuenta = Cuenta.objects.create(usuario=cls.u, slug='davidramos', nombre_publico='Prof. David Leonardo',
                                           estado='verificada', plan='ilimitado')
        cls.grupo = Grupo.objects.create(propietario=cls.cuenta, nombre='7-01 Matemáticas')
        cls.pagina = PaginaPublicada.objects.create(propietario=cls.cuenta, titulo='Funciones cuadráticas', slug='funciones',
                                                    identificacion='libre', listar_en_perfil=False)

    def setUp(self):
        self.client.force_login(self.u)

    def test_inicio_con_los_cuatro_espacios(self):
        r = self.client.get('/salon_digital/inicio/')
        self.assertContains(r, 'Hola, Profe David')
        for nombre in ('Sala de Profesores', 'Mi Espacio de Profe', 'Mis Estudiantes', 'Planeación', 'Evaluaciones', 'Mis clases activas',
                       'Actividad de la comunidad', '7-01 Matemáticas'):
            self.assertContains(r, nombre)
        self.assertContains(r, 'class="esp-abajo"')                 # barra de abajo en el celular
        self.assertContains(r, 'aria-current="page">Pizarra</a>')

    def test_el_menu_del_nombre_muestra_la_foto_de_perfil(self):
        r = self.client.get('/salon_digital/inicio/')
        self.assertContains(r, '<span class="esp-av">P</span>', html=False)         # sin foto: la inicial
        from chat.views_colegas import perfil_de
        p = perfil_de(self.u)
        p.foto = 'colegas/david.jpg'
        p.save(update_fields=['foto'])
        r = self.client.get('/salon_digital/inicio/')
        self.assertContains(r, '<img class="esp-av" src="/media/colegas/david.jpg"', html=False)
        self.assertNotContains(r, '<span class="esp-av">P</span>', html=False)

    def test_el_menu_marca_el_espacio_de_cada_pagina(self):
        casos = [('/chat/colegas/muro/', 'Sala de Profesores'), ('/salon_digital/mi-espacio/', 'Mi Espacio'),
                 ('/salon_digital/panel/', 'Mi Espacio'), ('/chat/colegas/muro/?ver=guardados', 'Mi Espacio'),
                 ('/aula/', 'Mis Estudiantes'), ('/salon_digital/grupos/', 'Mis Estudiantes'),
                 ('/materiales/', 'Planeación'), ('/aula/instrumentos/', 'Planeación'), ('/aula/banco/', 'Planeación'),
                 ('/puntoexacto/', 'Evaluaciones'), ('/puntoexacto/nuevo/', 'Evaluaciones'),
                 ('/concurso/', 'Capacitaciones'), ('/concurso/guias/', 'Capacitaciones'), ('/concurso/normas/', 'Capacitaciones')]
        for url, espacio in casos:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            self.assertContains(r, f'aria-current="page">{espacio}</a>', msg_prefix=url)

    def test_un_modulo_sin_instalar_no_tumba_el_menu(self):
        # Si a config/urls.py le falta la línea de un módulo (como pasó con el concurso), su espacio no sale
        # y las demás páginas siguen funcionando (antes daba «Server Error 500»).
        from unittest import mock
        from salon_digital import espacios as E
        extra = E.ESPACIOS + [('fantasma', 'Módulo fantasma', 'fa-ghost', 'noinstalado:inicio')]
        with mock.patch.object(E, 'ESPACIOS', extra):
            r = self.client.get('/salon_digital/inicio/')
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, 'Módulo fantasma')
        self.assertContains(r, 'Capacitaciones')

    def test_los_dibujos_de_los_menus_existen(self):
        """Con el almacenamiento de producción, un dibujo que falte tumba la página."""
        import re
        from pathlib import Path
        from django.contrib.staticfiles import finders
        from .espacios import FICHAS, LATERAL, SECCIONES
        dibujos = {d for d, _ in FICHAS.values()}
        raiz = Path(__file__).resolve().parent.parent
        for f in ('salon_digital/templates/salon_digital/inicio.html', 'aula/templates/aula/portada.html',
                  'aula/templates/aula/portada_docente.html', 'materiales/templates/materiales/lista.html'):
            dibujos |= set(re.findall(r'salon_digital/iconos/([a-z-]+)\.webp', (raiz / f).read_text(encoding='utf-8')))
        from materiales.views import DIBUJO_TIPO
        dibujos |= set(DIBUJO_TIPO.values())
        for d in dibujos:
            self.assertTrue(finders.find(f'salon_digital/iconos/{d}.webp'), d)
        enlaces = {x[0] for l in SECCIONES.values() for x in l if l is not SECCIONES['planeacion']}
        enlaces |= {x[0] for grupos in LATERAL.values() for _, l in grupos for x in l}
        self.assertEqual(enlaces - set(FICHAS), set())

    def test_sala_de_profesores_reacomodada(self):
        from django.utils import timezone
        from chat.views_colegas import perfil_de
        p = perfil_de(self.u)
        p.normas_aceptadas = timezone.now()
        p.save()
        r = self.client.get('/chat/colegas/muro/')
        for texto in ('Navegación', 'Filtros', 'Guía pedagógica', 'Juego o actividad interactiva'):
            self.assertContains(r, texto)
        self.assertNotContains(r, 'Eventos activos')             # sin eventos propios ni invitaciones, no sale

    def test_colegas_invitados_al_evento(self):
        """El organizador invita desde «Mis colegas»: solo ellos ven el evento en su Sala de Profesores, con acceso al ranking."""
        from django.test import Client
        from django.utils import timezone
        from aula.models import Evento
        from chat.models import Colega
        from chat.views_colegas import perfil_de
        from notas.models import Notificacion
        invitado = User.objects.create_user('ana_profe', password='x', first_name='Ana', last_name='Ruiz')
        otro = User.objects.create_user('otro_profe', password='x', first_name='Otro')
        for u, slug in ((invitado, 'ana'), (otro, 'otro')):
            Cuenta.objects.create(usuario=u, slug=slug, nombre_publico=u.first_name, estado='verificada')
            perfil = perfil_de(u); perfil.normas_aceptadas = timezone.now(); perfil.save()
        Colega.objects.create(de=self.u, para=invitado, estado='aceptada')
        Colega.objects.create(de=self.u, para=otro, estado='aceptada')
        extrano = User.objects.create_user('extrano', password='x')     # no es colega: no se puede invitar
        self.client.post('/aula/eventos/', {'titulo': 'Olimpiada nodo norte'})
        ev = Evento.objects.get(titulo='Olimpiada nodo norte')
        Evento.objects.filter(pk=ev.pk).update(activo=True)
        conf = f'/aula/eventos/{ev.pk}/configurar/'
        self.assertContains(self.client.get(conf), 'Invitar desde «Mis colegas»')
        self.client.post(conf, {'accion': 'veedor_colegas', 'colegas': [str(invitado.pk), str(extrano.pk)]})
        ev.refresh_from_db()
        vs = ev.config['veedores']
        self.assertEqual([v['usuario'] for v in vs], [invitado.pk])
        self.assertTrue(Notificacion.objects.filter(destinatario=invitado, mensaje__contains='Olimpiada nodo norte').exists())
        # Invitarlo otra vez no lo duplica
        self.client.post(conf, {'accion': 'veedor_colegas', 'colegas': [str(invitado.pk)]})
        ev.refresh_from_db(); self.assertEqual(len(ev.config['veedores']), 1)
        tok = vs[0]['token']
        ana = Client(); ana.force_login(invitado)
        r = ana.get('/chat/colegas/muro/')
        self.assertContains(r, 'Eventos activos'); self.assertContains(r, 'Olimpiada nodo norte')
        self.assertContains(r, f'href="/aula/eventos/v/{tok}/en-vivo/"')
        self.assertContains(ana.get(f'/aula/eventos/v/{tok}/en-vivo/'), 'vista de veedor')
        # El colega no invitado no lo ve
        o = Client(); o.force_login(otro)
        self.assertNotContains(o.get('/chat/colegas/muro/'), 'Olimpiada nodo norte')
        # Si el organizador lo quita, desaparece de su Sala de Profesores
        self.client.post(conf, {'accion': 'veedor_quitar', 'token': tok})
        self.assertNotContains(ana.get('/chat/colegas/muro/'), 'Olimpiada nodo norte')

    def test_eventos_activos_llevan_al_ranking_en_vivo(self):
        """«Ver ranking en vivo» en la Sala de Profesores abre el ranking del organizador, no la inscripción."""
        from django.utils import timezone
        from aula.models import Evento
        from chat.views_colegas import perfil_de
        p = perfil_de(self.u)
        p.normas_aceptadas = timezone.now()
        p.save()
        self.client.post('/aula/eventos/', {'titulo': 'Olimpiada nodo norte'})
        ev = Evento.objects.get(titulo='Olimpiada nodo norte')
        Evento.objects.filter(pk=ev.pk).update(activo=True)
        r = self.client.get('/chat/colegas/muro/')
        self.assertContains(r, f'href="/aula/eventos/{ev.pk}/en-vivo/"')
        self.assertContains(r, f'href="/aula/eventos/{ev.pk}/resultados/"')
        self.assertNotContains(r, f'href="/aula/eventos/{ev.pk}/"')
        vivo = self.client.get(f'/aula/eventos/{ev.pk}/en-vivo/')
        self.assertEqual(vivo.status_code, 200)
        self.assertContains(vivo, 'Olimpiada nodo norte')

    def test_mi_espacio_perfil_qr_y_paginas(self):
        r = self.client.get('/salon_digital/mi-espacio/')
        self.assertContains(r, 'Prof. David Leonardo')
        self.assertContains(r, '/p/davidramos')
        self.assertContains(r, 'Visitas a /p/davidramos')
        self.assertEqual(self.client.get('/salon_digital/mi-espacio/qr.png')['Content-Type'], 'image/png')
        r = self.client.get('/salon_digital/mi-espacio/?tab=paginas')
        self.assertContains(r, 'Funciones cuadráticas')
        self.assertContains(r, 'Solo con enlace')
        # el interruptor: pública en mi perfil / solo con enlace
        self.client.post('/salon_digital/mi-espacio/pagina/funciones/visibilidad/', {'publica': '1'}, HTTP_X_REQUESTED_WITH='fetch')
        self.pagina.refresh_from_db()
        self.assertTrue(self.pagina.listar_en_perfil)
        self.client.post('/salon_digital/mi-espacio/pagina/funciones/visibilidad/', {})
        self.pagina.refresh_from_db()
        self.assertFalse(self.pagina.listar_en_perfil)
        # la página de otro docente no se toca
        otro = Cuenta.objects.create(usuario=User.objects.create_user('otro'), slug='otro', nombre_publico='Otro', estado='verificada')
        ajena = PaginaPublicada.objects.create(propietario=otro, titulo='Ajena', slug='ajena', identificacion='libre')
        self.assertEqual(self.client.post('/salon_digital/mi-espacio/pagina/ajena/visibilidad/', {'publica': '1'}).status_code, 404)

    def test_para_hoy_en_el_inicio(self):
        from datetime import timedelta
        from django.utils import timezone
        from aula.models import Aula, ClaseInvertida, Entrega, Tarea
        from salon_digital.models import Integrante
        aula = Aula.objects.create(grupo=self.grupo)
        ana = Integrante.objects.create(grupo=self.grupo, nombres='Ana', apellidos='Ruiz')
        t = Tarea.objects.create(aula=aula, titulo='Taller 1', fecha_limite=timezone.now() + timedelta(hours=2))
        Entrega.objects.create(tarea=t, integrante=ana, entregada=timezone.now())
        ClaseInvertida.objects.create(aula=aula, titulo='Regla de tres', video='https://youtu.be/abcdefghijk')
        r = self.client.get('/salon_digital/inicio/')
        self.assertContains(r, 'Para hoy')
        self.assertContains(r, '1 entrega por calificar')
        self.assertContains(r, '«Taller 1» cierra')
        self.assertContains(r, '1 estudiante no ha visto «Regla de tres»')

    def test_mis_estudiantes_y_planeacion(self):
        from aula.models import Aula
        aula = Aula.objects.create(grupo=self.grupo)
        r = self.client.get(f'/aula/{aula.pk}/')
        self.assertNotContains(r, 'class="me-grupos"')                # los grupos van solo en el menú lateral
        self.assertNotContains(r, 'class="esp-sub')
        self.assertContains(r, 'Mis grupos')
        self.assertContains(r, f'<small>{self.grupo.codigo}</small>')
        self.assertContains(r, f'href="/aula/grupo/{self.grupo.pk}/" class="on')
        self.assertContains(r, f'<span class="ficha" style="--c:{aula.tema["color"]}"><img src="{aula.tema["dibujo"]}"')
        self.assertContains(r, 'salon_digital/iconos/esc-tablero.webp')
        self.assertContains(r, 'salon_digital/iconos/con-candado.webp')
        self.assertContains(r, f'Código <span class="codigo">{self.grupo.codigo}</span>')
        self.assertContains(r, 'Panel del Aula')
        r = self.client.get('/materiales/')
        self.assertContains(r, 'Estudio de Planeación')
        self.assertContains(r, 'Importar material')
        self.assertContains(r, 'class="esp-lat"')              # Mis juegos, Rúbricas… en el menú lateral
        self.assertNotContains(r, 'class="esp-sub')
        self.assertNotContains(r, 'class="esp-herr-btn"')
        self.assertContains(r, '/materiales/juegos/')

    def test_menu_lateral_por_espacio(self):
        def lateral(url):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            return r.context['lateral_menu']

        def activos(grupos):
            return [x['nombre'] for g in grupos for x in g['items'] if x['on']]

        g = lateral('/materiales/')
        self.assertEqual([x['titulo'] for x in g], ['Crear', 'Lo mío', 'Pruebas tipo Icfes', 'Compartir', 'Ajustes'])
        self.assertEqual(activos(lateral('/materiales/?ver=banco&abrir=1')), ['Mis documentos'])
        self.assertEqual(activos(lateral('/materiales/?ver=crear')), [])    # los atajos de Crear no se marcan
        self.assertEqual(activos(lateral('/aula/instrumentos/')), ['Rúbricas'])
        self.assertEqual(activos(lateral('/aula/banco/')), ['Banco de preguntas'])
        self.assertEqual(activos(lateral('/puntoexacto/')), ['Mis exámenes'])
        self.assertEqual(activos(lateral('/puntoexacto/?archivados=1')), ['Archivados'])
        items = [(x['nombre'], x.get('codigo')) for gr in lateral('/aula/') for x in gr['items']]
        self.assertIn(('7-01 Matemáticas', self.grupo.codigo), items)       # los grupos, a un clic
        self.assertIn(('Nuevo grupo', None), items)
        self.assertEqual(activos(lateral('/chat/colegas/muro/')), ['Muro'])
        self.assertEqual(lateral('/concurso/'), [])                         # el curso ya tiene su barra de unidades
        r = self.client.get('/materiales/')
        self.assertContains(r, 'data-esp-lat="encoger"')                    # se puede encoger (y se recuerda)
        self.assertContains(r, "localStorage.getItem('esp-lat')")
        self.assertContains(r, 'data-esp-lat="abrir"')                      # en el celular, botón «Menú»

    def test_editar_perfil_desde_mi_espacio(self):
        r = self.client.get('/salon_digital/mi-espacio/')
        self.assertContains(r, '/chat/colegas/?tab=perfil&volver=/salon_digital/mi-espacio/')
        r = self.client.get('/chat/colegas/?tab=perfil&volver=/salon_digital/mi-espacio/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'name="volver" value="/salon_digital/mi-espacio/"')
        self.assertRedirects(self.client.get('/chat/colegas/ajustes/'), '/chat/colegas/?tab=perfil', fetch_redirect_response=False)
        r = self.client.post('/chat/colegas/ajustes/', {'presentacion': 'Apasionado por la geometría', 'visible': 'on',
                                                        'volver': '/salon_digital/mi-espacio/'})
        self.assertRedirects(r, '/salon_digital/mi-espacio/', fetch_redirect_response=False)
        self.assertContains(self.client.get('/salon_digital/mi-espacio/'), 'Apasionado por la geometría')
        r = self.client.post('/chat/colegas/ajustes/', {'volver': '//otro-sitio.com/'})
        self.assertRedirects(r, '/chat/colegas/?tab=perfil', fetch_redirect_response=False)

    def test_pizarra_notas_y_tablero(self):
        r = self.client.get('/salon_digital/inicio/')
        self.assertContains(r, 'aria-current="page">Pizarra</a>')
        self.assertContains(r, 'Mi pizarra')
        j = self.client.post('/salon_digital/pizarra/nota/', {'accion': 'crear', 'texto': 'Calificar 7-01', 'color': 'verde'}).json()
        nid = j['nota']['id']
        self.client.post('/salon_digital/pizarra/nota/', {'accion': 'editar', 'id': nid, 'hecha': '1', 'texto': 'Calificar 7-01 y 7-02'})
        from salon_digital.models import NotaPizarra
        n = NotaPizarra.objects.get(pk=nid)
        self.assertEqual((n.texto, n.color, n.hecha), ('Calificar 7-01 y 7-02', 'verde', True))
        self.assertContains(self.client.get('/salon_digital/inicio/'), 'Calificar 7-01 y 7-02')
        # Las notas de otro docente no se tocan
        otro = User.objects.create_user('otro2')
        ajena = NotaPizarra.objects.create(usuario=otro, texto='Ajena')
        self.assertEqual(self.client.post('/salon_digital/pizarra/nota/', {'accion': 'borrar', 'id': ajena.pk}).status_code, 404)
        self.client.post('/salon_digital/pizarra/nota/', {'accion': 'borrar', 'id': nid})
        self.assertFalse(NotaPizarra.objects.filter(pk=nid).exists())
        self.assertContains(self.client.get('/salon_digital/pizarra/tablero/'), 'Mis tableros')

    def test_al_entrar_llega_al_inicio(self):
        self.client.logout()
        r = self.client.post('/salon_digital/entrar/', {'username': 'profe', 'password': 'x'})
        self.assertRedirects(r, '/salon_digital/inicio/', fetch_redirect_response=False)
