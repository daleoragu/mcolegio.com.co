"""Ingresar desde el dominio principal (Mi Salón Virtual) con https detrás de un proxy, y la página del 403."""
from django.conf import settings
from django.test import Client, TestCase


class Csrf(TestCase):
    def test_dominio_principal_confiable(self):
        for origen in ('https://mcolegio.com.co', 'https://www.mcolegio.com.co', 'https://*.mcolegio.com.co'):
            self.assertIn(origen, settings.CSRF_TRUSTED_ORIGINS)

    def test_ingresar_con_origen_https_aunque_el_servidor_vea_http(self):
        c = Client(enforce_csrf_checks=True, HTTP_HOST='mcolegio.com.co')
        r = c.get('/salon_digital/entrar/')
        token = r.cookies['csrftoken'].value
        r = c.post('/salon_digital/entrar/', {'username': 'nadie', 'password': 'x', 'csrfmiddlewaretoken': token},
                   HTTP_ORIGIN='https://mcolegio.com.co')
        self.assertEqual(r.status_code, 200)          # llega al formulario (usuario mal), no 403

    def test_pagina_clara_si_se_rechaza(self):
        c = Client(enforce_csrf_checks=True, HTTP_HOST='mcolegio.com.co')
        r = c.post('/salon_digital/entrar/', {'username': 'x'})
        self.assertEqual(r.status_code, 403)
        self.assertContains(r, 'Volver a intentar', status_code=403)
        self.assertContains(r, 'href="/salon_digital/entrar/"', status_code=403)
