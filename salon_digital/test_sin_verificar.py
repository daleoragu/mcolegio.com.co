"""Plan individual: las páginas HTML y los sitios .zip solo se publican con la cuenta verificada."""
from django.contrib.auth.models import User
from django.test import TestCase

from .models import Cuenta, PaginaPublicada


class PaginasSinVerificar(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.u = User.objects.create_user('profe_nuevo', password='x', first_name='Ana')
        cls.cuenta = Cuenta.objects.create(usuario=cls.u, slug='ananueva', nombre_publico='Prof. Ana',
                                           estado='pendiente', plan='ilimitado')
        cls.pagina = PaginaPublicada.objects.create(propietario=cls.cuenta, titulo='Taller', slug='taller',
                                                    identificacion='libre', listar_en_perfil=True)
        cls.visitante = User.objects.create_user('visita', password='x')

    def test_sin_verificar_no_hay_botones_de_subir(self):
        self.client.force_login(self.u)
        r = self.client.get('/salon_digital/mi-espacio/?tab=paginas')
        self.assertNotContains(r, 'Subir .html / .zip')
        self.assertContains(r, 'estarán disponibles cuando confirmemos que es docente')
        self.assertContains(r, 'Sin publicar hasta verificar su cuenta')
        r = self.client.get('/salon_digital/panel/')
        self.assertNotContains(r, 'Publicar una página')
        self.assertContains(r, 'confirmemos que es docente')

    def test_el_servidor_bloquea_la_subida(self):
        self.client.force_login(self.u)
        for url in ('/salon_digital/panel/nueva/', '/salon_digital/panel/taller/editar/', '/salon_digital/panel/varias/'):
            r = self.client.get(url)
            self.assertRedirects(r, '/salon_digital/panel/cuenta/', fetch_redirect_response=False)

    def test_las_paginas_existentes_no_se_ven(self):
        self.client.force_login(self.visitante)
        self.assertEqual(self.client.get('/p/ananueva/taller/').status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get('/p/ananueva/taller/').status_code, 404)

    def test_al_verificar_vuelven_a_verse(self):
        Cuenta.objects.filter(pk=self.cuenta.pk).update(estado='verificada')
        self.client.force_login(self.u)
        r = self.client.get('/salon_digital/mi-espacio/?tab=paginas')
        self.assertContains(r, 'Subir .html / .zip')
        self.assertNotContains(r, 'confirmemos que es docente')
