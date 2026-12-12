"""Años lectivos: carga académica por año, abrir el año nuevo, deshacerlo y consultar años pasados."""
import datetime
from decimal import Decimal

from notas import anos
from notas.models import AsignacionDocente, Calificacion, Colegio, IndicadorLogroPeriodo, PeriodoAcademico

from .base import ColegioDePrueba


class AbrirAnoNuevo(ColegioDePrueba):

    def setUp(self):
        self.ano = self.a.ano_vigente

    def test_la_carga_nace_en_el_ano_vigente(self):
        self.assertEqual(self.asig.ano_lectivo, self.ano)
        self.assertEqual(AsignacionDocente.objects.filter(colegio=self.a).count(), 1)

    def test_abrir_copia_periodos_carga_e_indicadores(self):
        hecho = anos.abrir_ano(self.a)
        nuevo = self.ano + 1
        self.assertEqual((hecho['periodos'], hecho['carga'], hecho['indicadores']), (2, 1, 1))
        self.a.refresh_from_db()
        self.assertEqual(self.a.ano_vigente, nuevo)
        p1 = PeriodoAcademico.objects.get(colegio=self.a, ano_lectivo=nuevo, nombre='PRIMERO')
        self.assertEqual(p1.fecha_inicio, datetime.date(self.p1.fecha_inicio.year + 1, 2, 1))
        # La carga «de trabajo» ahora es la del año nuevo; la vieja sigue guardada.
        actual = AsignacionDocente.objects.get(colegio=self.a)
        self.assertEqual(actual.ano_lectivo, nuevo)
        self.assertNotEqual(actual.pk, self.asig.pk)
        self.assertEqual(AsignacionDocente.todas.filter(colegio=self.a).count(), 2)
        self.assertEqual(IndicadorLogroPeriodo.objects.get(asignacion=actual).descripcion, 'Resuelve problemas')
        self.assertEqual(IndicadorLogroPeriodo.objects.get(asignacion=self.asig).periodo, self.p1)
        # Quitar la asignación del año nuevo no toca lo del año anterior.
        actual.delete()
        self.assertTrue(IndicadorLogroPeriodo.objects.filter(asignacion=self.asig).exists())
        # Consultar el año pasado devuelve su carga.
        with anos.en_ano(self.ano):
            self.assertEqual(list(AsignacionDocente.objects.filter(colegio=self.a)), [self.asig])

    def test_se_puede_escoger_que_copiar(self):
        hecho = anos.abrir_ano(self.a, periodos=True, carga=False, indicadores=True)
        self.assertEqual((hecho['periodos'], hecho['carga'], hecho['indicadores']), (2, 0, 0))
        self.assertFalse(AsignacionDocente.objects.filter(colegio=self.a).exists())

    def test_otro_colegio_no_cambia(self):
        b_antes = self.b.ano_vigente
        anos.abrir_ano(self.a)
        self.assertEqual(Colegio.objects.get(pk=self.b.pk).ano_vigente, b_antes)

    def test_deshacer_solo_si_no_hay_trabajo(self):
        anos.abrir_ano(self.a)
        nuevo = self.ano + 1
        p = PeriodoAcademico.objects.get(colegio=self.a, ano_lectivo=nuevo, nombre='PRIMERO')
        c = Calificacion.objects.create(colegio=self.a, estudiante=self.estudiantes[0], materia=self.materia,
                                        periodo=p, tipo_nota='PROM_PERIODO', valor_nota=Decimal('4'))
        ok, motivo = anos.puede_deshacer(self.a)
        self.assertFalse(ok)
        self.assertIn('nota', motivo)
        c.delete()
        self.assertEqual(anos.deshacer_apertura(self.a), self.ano)
        self.a.refresh_from_db()
        self.assertEqual(self.a.ano_vigente, self.ano)
        self.assertFalse(PeriodoAcademico.objects.filter(colegio=self.a, ano_lectivo=nuevo).exists())
        self.assertEqual(list(AsignacionDocente.objects.filter(colegio=self.a)), [self.asig])

    def test_documentos_de_un_ano_usan_su_carga(self):
        @anos.con_carga_del_ano
        def contar(colegio, curso, ano):
            return [a.ano_lectivo for a in AsignacionDocente.objects.filter(colegio=colegio, curso=curso)]
        anos.abrir_ano(self.a)
        self.assertEqual(contar(self.a, self.curso, self.ano), [self.ano])
        self.assertEqual(contar(self.a, self.curso, self.p1), [self.ano])
        self.assertEqual(contar(self.a, self.curso, self.ano + 1), [self.ano + 1])
        self.assertEqual(contar(self.a, self.curso, 2015), [self.ano + 1])     # sin carga guardada: la de hoy


class MenuDeAnos(ColegioDePrueba):

    def setUp(self):
        self.ano = self.a.ano_vigente
        anos.abrir_ano(self.a)

    def test_ir_a_un_ano_pasado_es_solo_consulta(self):
        c = self.cliente(self.rectora)
        r = c.get('/admin/documentos/')
        self.assertContains(r, f'{self.ano} · consultar')
        c.post('/ano-lectivo/cambiar/', {'ano': self.ano, 'volver': '/admin/documentos/'})
        r = c.get('/admin/documentos/')
        self.assertEqual(r.context['ano_consulta'], self.ano)
        self.assertContains(r, 'solo consulta')
        # Guardar algo queda bloqueado
        r = c.post('/admin/documentos/', {'accion': 'rectoria', 'nombre_rector': 'Otro', 'trato_rector': 'M'})
        self.assertEqual(r.status_code, 302)
        self.a.refresh_from_db()
        self.assertNotEqual(self.a.nombre_rector, 'Otro')
        # Volver al vigente
        c.post('/ano-lectivo/cambiar/', {'ano': self.ano + 1})
        r = c.get('/admin/documentos/')
        self.assertIsNone(r.context['ano_consulta'])
        c.post('/admin/documentos/', {'accion': 'rectoria', 'nombre_rector': 'Otro', 'trato_rector': 'M'})
        self.a.refresh_from_db()
        self.assertEqual(self.a.nombre_rector, 'Otro')

    def test_controles_y_filtros_solo_del_ano_vigente(self):
        from django.urls import reverse
        c = self.cliente(self.rectora)
        r = c.get(reverse('notas:panel_control_periodos'))
        self.assertEqual({p.ano_lectivo for p in r.context['periodos']}, {self.ano + 1})
        self.assertEqual({p.ano_lectivo for p in anos.periodos_del_ano(self.a)}, {self.ano + 1})
        viejo = self.p1
        self.assertIn(viejo, list(anos.periodos_del_ano(self.a, incluir=viejo.id)))
        # Consultando el año pasado: los de ese año.
        c.post('/ano-lectivo/cambiar/', {'ano': self.ano})
        r = c.get(reverse('notas:panel_control_periodos'))
        self.assertEqual({p.ano_lectivo for p in r.context['periodos']}, {self.ano})

    def test_el_docente_ve_su_carga_del_ano_consultado(self):
        c = self.cliente(self.u_docente)
        c.post('/ano-lectivo/cambiar/', {'ano': self.ano})
        self.assertEqual(c.session.get(anos.clave_sesion(self.a)), self.ano)

    def test_estudiante_no_cambia_de_ano(self):
        c = self.cliente(self.estudiantes[0].user)
        r = c.post('/ano-lectivo/cambiar/', {'ano': self.ano})
        self.assertEqual(r.status_code, 403)

    def test_pagina_de_anos_y_confirmacion(self):
        c = self.cliente(self.rectora)
        r = c.get('/admin/anos-lectivos/')
        self.assertContains(r, f'Abrir el año {self.ano + 2}')
        self.assertContains(r, 'vigente')
        c.post('/admin/anos-lectivos/', {'accion': 'abrir', 'periodos': 'on', 'carga': 'on', 'confirmar': 'x'})
        self.a.refresh_from_db()
        self.assertEqual(self.a.ano_vigente, self.ano + 1)
        c.post('/admin/anos-lectivos/', {'accion': 'deshacer'})
        self.a.refresh_from_db()
        self.assertEqual(self.a.ano_vigente, self.ano)
        self.assertEqual(self.cliente(self.u_docente).get('/admin/anos-lectivos/').status_code, 403)
