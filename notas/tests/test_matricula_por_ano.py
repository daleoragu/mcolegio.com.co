"""El sistema sabe qué grado hizo cada estudiante en cada año: promoción normal, anticipada y certificados."""
import datetime

from django.urls import reverse

from certificados import logica
from notas import matriculas
from notas.models import Curso, Estudiante, PromocionAnticipada

from .base import ColegioDePrueba


class MatriculaPorAno(ColegioDePrueba):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.a.ano_vigente = 2026
        cls.a.save()
        cls.segundo = Curso.objects.create(colegio=cls.a, nombre='201', grado=2, subgrupo='1')
        cls.tercero = Curso.objects.create(colegio=cls.a, nombre='301', grado=3, subgrupo='1')
        cls.nina = cls.crear_estudiante('lina', curso=cls.segundo)

    def promover(self, resultado='PROMOVIDO'):
        datos = {'ano': '2026', 'accion': 'promover'}
        for c in Curso.objects.filter(colegio=self.a):
            datos[f'destino_{c.id}'] = str(self.tercero.id if c == self.segundo else '')
        datos[f'destino_{self.curso.id}'] = 'GRADUAR'
        for e in Estudiante.objects.filter(colegio=self.a, is_active=True):
            datos[f'resultado_{e.id}'] = resultado if e == self.nina else 'PROMOVIDO'
        r = self.cliente(self.rectora).post(reverse('notas:promocion_anual'), datos)
        self.assertEqual(r.status_code, 302)
        self.nina.refresh_from_db()

    def test_el_estudiante_nuevo_queda_en_el_ano_vigente(self):
        self.assertEqual(self.nina.ano_curso, 2026)
        m = matriculas.matricula_en(self.nina, 2026)
        self.assertEqual((m.grado, m.estado), (2, matriculas.CURSA))

    def test_tras_la_promocion_2026_sigue_siendo_segundo_y_2027_tercero(self):
        self.promover()
        self.assertEqual(self.nina.curso, self.tercero)
        self.assertEqual(self.nina.ano_curso, 2027)
        m26, m27 = matriculas.matricula_en(self.nina, 2026), matriculas.matricula_en(self.nina, 2027)
        self.assertEqual((m26.grado, m26.estado, m26.resultado), (2, matriculas.CURSO, 'PROMOVIDO'))
        self.assertEqual((m27.grado, m27.estado), (3, matriculas.MATRICULADO))
        # Certificado de estudio de 2026: segundo, cursado y promovido. De 2027: matriculada en tercero.
        c26 = logica.contenido_estudio(self.nina, ano=2026)
        self.assertIn('Segundo', c26['grado'])
        self.assertIn('PROMOVIDO', c26['resultado'])
        c27 = logica.contenido_estudio(self.nina, siguiente=True)
        self.assertEqual((c27['ano'], c27['estado']), (2027, 'MATRICULADO'))
        self.assertIn('Tercero', c27['grado'])
        # Sin año: el vigente (2026), y ya no dice tercero.
        self.assertIn('Segundo', logica.contenido_estudio(self.nina)['grado'])
        # El de calificaciones no ofrece 2027 (no ha empezado).
        self.assertNotIn(2027, logica.anos_disponibles(self.nina))

    def test_el_pdf_dice_curso_o_matriculado(self):
        self.promover()
        cert = logica.emitir(self.nina, 'ESTUDIO', 2026, self.rectora)
        from django.template.loader import render_to_string
        html = render_to_string('certificados/pdf_estudio.html', {'c': cert.contenido, 'cert': cert})
        self.assertIn('cursó en', html)
        self.assertIn('SEGUNDO', html)
        cert = logica.emitir(self.nina, 'ESTUDIO', 2027, self.rectora)
        html = render_to_string('certificados/pdf_estudio.html', {'c': cert.contenido, 'cert': cert})
        self.assertIn('para cursar el grado', html)

    def test_no_promovido_repite_el_mismo_grado_el_ano_siguiente(self):
        self.promover('NO_PROMOVIDO')
        self.assertEqual(self.nina.curso, self.segundo)
        self.assertEqual(matriculas.matricula_en(self.nina, 2027).estado, matriculas.MATRICULADO)
        self.assertEqual(matriculas.matricula_en(self.nina, 2026).resultado, 'NO_PROMOVIDO')

    def test_deshacer_la_promocion_devuelve_el_ano(self):
        self.promover()
        self.cliente(self.rectora).post(reverse('notas:promocion_anual'), {'ano': '2026', 'accion': 'deshacer'})
        self.nina.refresh_from_db()
        self.assertEqual((self.nina.curso, self.nina.ano_curso), (self.segundo, 2026))

    def test_matriculado_despues_de_la_promocion_es_del_ano_siguiente_y_no_se_promueve(self):
        self.promover()
        nuevo = self.crear_estudiante('nuevo', curso=self.segundo)
        self.assertEqual(nuevo.ano_curso, 2027)
        self.assertIsNone(matriculas.matricula_en(nuevo, 2026))

    def test_promocion_anticipada(self):
        c = self.cliente(self.rectora)
        url = reverse('notas:promocion_anticipada', args=[self.nina.id])
        r = c.get(url)
        self.assertContains(r, '301')
        r = c.post(url, {'destino': self.tercero.id, 'fecha': '2026-03-10', 'acta': 'Acta 03'})
        self.assertEqual(r.status_code, 302)
        self.nina.refresh_from_db()
        self.assertEqual((self.nina.curso, self.nina.ano_curso), (self.tercero, 2026))
        m = matriculas.matricula_en(self.nina, 2026)
        self.assertEqual(m.grado, 3)
        self.assertEqual(m.grado_matriculado, 'Segundo')
        cont = logica.contenido_estudio(self.nina, ano=2026)
        self.assertIn('anticipadamente del grado segundo al grado tercero el 10 de marzo de 2026 (Acta 03)', cont['anticipada'])
        # Solo una por año, y se puede deshacer mientras no se haya hecho la promoción de fin de año.
        with self.assertRaises(matriculas.NoSePuede):
            matriculas.promover_anticipadamente(self.nina, self.segundo, datetime.date(2026, 3, 11))
        c.post(url, {'accion': 'deshacer'})
        self.nina.refresh_from_db()
        self.assertEqual(self.nina.curso, self.segundo)
        self.assertFalse(PromocionAnticipada.objects.exists())

    def test_anticipada_nunca_ofrece_un_grado_menor(self):
        """Sin curso del grado siguiente se ofrecen los mayores; nunca uno menor (ni preescolar)."""
        self.assertEqual(list(matriculas.cursos_para_anticipada(self.nina)), [self.tercero])
        Curso.objects.create(colegio=self.a, nombre='TRANSICIÓN A', grado=0, subgrupo='1')
        Curso.objects.create(colegio=self.a, nombre='101', grado=1, subgrupo='1')
        tercer = Estudiante.objects.get(pk=self.crear_estudiante('pedro', curso=self.tercero).pk)
        self.assertEqual(list(matriculas.cursos_para_anticipada(tercer)),
                         list(Curso.objects.filter(colegio=self.a, grado__gt=3).order_by('grado', 'orden', 'nombre')))
        self.assertTrue(all(c.grado > 3 for c in matriculas.cursos_para_anticipada(tercer)))

    def test_anticipada_y_luego_fin_de_ano(self):
        matriculas.promover_anticipadamente(self.nina, self.tercero, datetime.date(2026, 3, 10))
        cuarto = Curso.objects.create(colegio=self.a, nombre='401', grado=4, subgrupo='1')
        datos = {'ano': '2026', 'accion': 'promover', f'destino_{self.tercero.id}': cuarto.id,
                 f'destino_{self.curso.id}': 'GRADUAR', f'resultado_{self.nina.id}': 'PROMOVIDO'}
        for e in self.estudiantes:
            datos[f'resultado_{e.id}'] = 'PROMOVIDO'
        self.cliente(self.rectora).post(reverse('notas:promocion_anual'), datos)
        self.nina.refresh_from_db()
        m26 = matriculas.matricula_en(self.nina, 2026)
        self.assertEqual((m26.grado, m26.grado_matriculado, m26.resultado), (3, 'Segundo', 'PROMOVIDO'))
        self.assertEqual(matriculas.matricula_en(self.nina, 2027).grado, 4)

    def test_pagina_del_estudiante_muestra_el_grado_por_ano(self):
        self.promover()
        r = self.cliente(self.rectora).get(reverse('certificados:estudiante', args=[self.nina.id]))
        self.assertContains(r, 'Grado por año')
        self.assertContains(r, '2027 · Tercero (301) · matriculado')
        self.assertContains(r, '2026 · Segundo (201) · cursado')


class AnoConPromocionParcial(MatriculaPorAno):
    """Solo un curso se promovió: el año 2026 no debe quedar «truncado» en libros ni en certificados."""

    def promover_solo_segundo(self):
        otro = self.crear_estudiante('tomas', curso=self.tercero)          # 301 aún sin promover
        datos = {'ano': '2026', 'accion': 'promover', f'destino_{self.segundo.id}': str(self.tercero.id),
                 f'resultado_{self.nina.id}': 'PROMOVIDO'}
        datos[f'destino_{self.tercero.id}'] = ''
        r = self.cliente(self.rectora).post(reverse('notas:promocion_anual'), datos)
        self.assertEqual(r.status_code, 302)
        self.nina.refresh_from_db()
        return otro

    def test_libro_lee_todos_los_cursos_del_ano(self):
        from certificados import libro
        from notas.boletin.logic import estudiantes_del_curso_en
        otro = self.promover_solo_segundo()
        self.assertEqual((self.nina.curso, self.nina.ano_curso), (self.tercero, 2027))
        cursos = libro.cursos_del_ano(self.a, 2026)
        self.assertIn(self.segundo, cursos)
        self.assertIn(self.tercero, cursos)
        # 301 de 2026: el que sigue ahí, no la que llegó promovida para 2027.
        en_301 = list(estudiantes_del_curso_en(self.a, self.tercero, 2026))
        self.assertEqual(en_301, [otro])
        self.assertEqual(list(estudiantes_del_curso_en(self.a, self.segundo, 2026)), [self.nina])
        self.assertEqual(list(estudiantes_del_curso_en(self.a, self.tercero, 2027)), [self.nina])

    def test_certificados_buscan_el_curso_de_ese_ano(self):
        self.promover_solo_segundo()
        c = self.cliente(self.rectora)
        r = c.get(reverse('certificados:panel'), {'ano': '2026', 'curso_id': self.segundo.id})
        self.assertContains(r, 'Lina')
        self.assertContains(r, 'Curso en 2026')
        self.assertContains(r, '(hoy 301)')
        r = c.get(reverse('certificados:panel'), {'ano': '2026', 'curso_id': self.tercero.id})
        self.assertNotContains(r, 'Lina')
        self.assertContains(r, 'Tomas')


class PromocionConElAnoSiguienteCreado(MatriculaPorAno):
    """Ya existen los periodos de 2027: la promoción debe ser la de 2026, y si quedó en 2027 se corrige."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        from notas.models import PeriodoAcademico
        for p in list(PeriodoAcademico.objects.filter(colegio=cls.a, ano_lectivo=2026)):
            p.pk = None
            p.ano_lectivo = 2027
            p.fecha_inicio = p.fecha_inicio.replace(year=2027)
            p.fecha_fin = p.fecha_fin.replace(year=2027)
            p.save()

    def test_propone_el_ano_que_cursan(self):
        r = self.cliente(self.rectora).get(reverse('notas:promocion_anual'))
        self.assertEqual(r.context['ano'], 2026)

    def test_no_promueve_en_un_ano_que_no_cursan_y_corrige_el_ano(self):
        from notas.models import HistorialMatricula
        c = self.cliente(self.rectora)
        r = c.get(reverse('notas:promocion_anual') + '?ano=2027')
        self.assertContains(r, 'todavía están cursando')
        self.assertEqual(r.context['total_estudiantes'], 0)
        # Una promoción que quedó escrita como 2027 (como pasó antes de este arreglo).
        self.promover()
        HistorialMatricula.objects.filter(colegio=self.a).update(ano_lectivo=2027)
        Estudiante.objects.filter(pk=self.nina.pk).update(ano_curso=2028)
        r = c.get(reverse('notas:promocion_anual') + '?ano=2027')
        self.assertContains(r, 'Corregir el año')
        r = c.post(reverse('notas:promocion_anual'), {'ano': '2027', 'accion': 'cambiar_ano', 'ano_nuevo': '2026'})
        self.assertEqual(r.status_code, 302)
        self.nina.refresh_from_db()
        self.assertEqual(self.nina.ano_curso, 2027)
        m26 = matriculas.matricula_en(self.nina, 2026)
        self.assertEqual((m26.grado, m26.estado), (2, matriculas.CURSO))
        self.assertEqual(matriculas.matricula_en(self.nina, 2027).estado, matriculas.MATRICULADO)
        self.assertFalse(HistorialMatricula.objects.filter(colegio=self.a, ano_lectivo=2027).exists())

    def test_aviso_visible_y_matriculado_si_el_ano_nuevo_no_empieza(self):
        import datetime as dt
        from notas.models import Calificacion, HistorialMatricula, PeriodoAcademico
        Calificacion.objects.create(colegio=self.a, estudiante=self.nina, materia=self.materia, periodo=self.p1,
                                    tipo_nota='PROM_PERIODO', valor_nota=4)
        self.promover()
        HistorialMatricula.objects.filter(colegio=self.a).update(ano_lectivo=2027)
        Estudiante.objects.filter(pk=self.nina.pk).update(ano_curso=2028)
        r = self.cliente(self.rectora).get(reverse('notas:promocion_anual') + '?ano=2026')
        self.assertContains(r, 'parece ser la de 2026')
        self.cliente(self.rectora).post(reverse('notas:promocion_anual'),
                                        {'ano': '2027', 'accion': 'cambiar_ano', 'ano_nuevo': '2026'})
        # El colegio abrió 2027, pero sus clases empiezan después de hoy: matriculada, no «cursa».
        self.a.ano_vigente = 2027
        self.a.save()
        PeriodoAcademico.objects.filter(colegio=self.a, ano_lectivo=2027).update(
            fecha_inicio=dt.date.today() + dt.timedelta(days=30))
        self.nina.refresh_from_db()
        self.assertEqual(matriculas.matricula_en(self.nina, 2027).estado, matriculas.MATRICULADO)
