"""Estudiantes que se retiran: se inactivan con fecha y motivo, no se borran sus notas."""
from decimal import Decimal

from django.contrib.auth.models import User

from notas.models import Calificacion, Estudiante

from .base import ColegioDePrueba


class RetiroDeEstudiantes(ColegioDePrueba):

    def test_retirar_conserva_las_notas_y_saca_de_la_lista(self):
        ana = self.estudiantes[0]
        Calificacion.objects.create(colegio=self.a, estudiante=ana, materia=self.materia, periodo=self.p1,
                                    tipo_nota='PROM_PERIODO', valor_nota=Decimal('4.2'))
        c = self.cliente(self.rectora)
        r = c.post(f'/admin/gestion-estudiantes/retirar/{ana.id}/',
                   {'fecha_retiro': '2026-09-15', 'motivo_retiro': 'TRASLADO', 'nota_retiro': 'Se va a  Tunja'})
        self.assertEqual(r.status_code, 302)
        ana.refresh_from_db()
        self.assertFalse(ana.is_active)
        self.assertEqual(str(ana.fecha_retiro), '2026-09-15')
        self.assertEqual(ana.motivo_retiro, 'TRASLADO')
        self.assertEqual(ana.nota_retiro, 'Se va a Tunja')
        self.assertEqual(Calificacion.objects.filter(estudiante=ana).count(), 1)
        nombre = f'<td>{ana.user.username}</td>'
        self.assertNotContains(c.get('/admin/gestion-estudiantes/'), nombre)
        r = c.get('/admin/gestion-estudiantes/?estado=retirados')
        self.assertContains(r, nombre)
        self.assertContains(r, 'Traslado a otro colegio')
        self.assertContains(r, '15/09/2026')
        # Reintegrar
        c.post(f'/admin/gestion-estudiantes/reintegrar/{ana.id}/')
        ana.refresh_from_db()
        self.assertTrue(ana.is_active)
        self.assertIsNone(ana.fecha_retiro)

    def test_no_se_elimina_si_tiene_notas(self):
        ana = self.estudiantes[0]
        Calificacion.objects.create(colegio=self.a, estudiante=ana, materia=self.materia, periodo=self.p1,
                                    tipo_nota='PROM_PERIODO', valor_nota=Decimal('3.0'))
        r = self.cliente(self.rectora).post(f'/admin/gestion-estudiantes/eliminar/{ana.id}/', follow=True)
        self.assertContains(r, 'No se eliminó')
        self.assertTrue(Estudiante.objects.filter(id=ana.id).exists())

    def test_se_elimina_si_se_creo_por_error(self):
        beto = self.estudiantes[1]
        uid = beto.user_id
        self.cliente(self.rectora).post(f'/admin/gestion-estudiantes/eliminar/{beto.id}/')
        self.assertFalse(Estudiante.objects.filter(id=beto.id).exists())
        self.assertFalse(User.objects.filter(id=uid).exists())

    def test_solo_administracion(self):
        ana = self.estudiantes[0]
        self.cliente(self.u_docente).post(f'/admin/gestion-estudiantes/retirar/{ana.id}/', {'motivo_retiro': 'OTRO'})
        ana.refresh_from_db()
        self.assertTrue(ana.is_active)
