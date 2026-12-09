import re
# notas/tests/test_planillas.py
"""Plan de notas, cálculo de la definitiva y el Excel de ida y vuelta."""
import io
from decimal import Decimal

import openpyxl

from notas.models import Calificacion, PlanNotas
from notas.models.comunicaciones import Notificacion
from notas.planillas.columnas import columnas_del_plan, ubicar
from notas.planillas.excel import generar_libro, leer_libro, aplicar, a_sesion
from notas.planillas.guardar import guardar_estudiante

from .base import ColegioDePrueba


def definitiva(est, periodo):
    return Calificacion.objects.get(estudiante=est, periodo=periodo, tipo_nota='PROM_PERIODO').valor_nota


class Calculo(ColegioDePrueba):

    def test_definitiva_igual_que_la_plataforma(self):
        ana = self.estudiantes[0]
        guardar_estudiante(self.a, self.asig, self.p1, ana,
                           {'SABER': [('Nota 1', '4'), ('Nota 3', '2')], 'HACER': [('Nota 1', '5')]})
        self.assertEqual(definitiva(ana, self.p1), Decimal('3.80'))     # 0,6·3 + 0,4·5

    def test_notas_fuera_de_rango_no_cuentan(self):
        beto = self.estudiantes[1]
        guardar_estudiante(self.a, self.asig, self.p1, beto,
                           {'SABER': [('N1', '7'), ('N2', '4'), ('N3', 'aus')], 'HACER': []})
        self.assertEqual(definitiva(beto, self.p1), Decimal('2.40'))    # solo el 4 cuenta

    def test_cada_nota_va_a_la_columna_de_su_nombre(self):
        self.assertEqual(ubicar([('Nota 1', 4), ('Nota 3', 2)], ['Nota 1', 'Nota 2', 'Nota 3']), [4, None, 2])

    def test_sin_plan_salen_las_del_colegio(self):
        self.assertEqual(len(columnas_del_plan(self.asig, self.p1, 'SABER')), 5)


class ExcelIdaYVuelta(ColegioDePrueba):

    def bajar(self):
        return openpyxl.load_workbook(io.BytesIO(generar_libro(self.a, self.p1, [self.asig])))

    def subir(self, libro, usuario=None):
        salida = io.BytesIO()
        libro.save(salida)
        salida.seek(0)
        return leer_libro(salida, self.a, usuario or self.u_docente)

    def test_formulas_sirven_con_coma_decimal(self):
        # En un Excel en español, ">=1.0" entre comillas no es un número y la
        # definitiva salía vacía; el límite tiene que ir fuera de las comillas.
        libro = self.bajar()
        ws = libro[libro.sheetnames[1]]
        formulas = [c.value for fila in ws.iter_rows() for c in fila
                    if isinstance(c.value, str) and 'COUNTIFS' in c.value]
        self.assertTrue(formulas)
        for f in formulas:
            self.assertNotRegex(f, r'"[<>]=\d')
            self.assertIn('">="&', f)
        self.assertTrue(libro.calculation.fullCalcOnLoad)

    def test_lo_que_se_sube_es_lo_que_queda(self):
        import json
        libro = self.bajar()
        ws = libro[libro.sheetnames[1]]
        meta = next(json.loads(c.value) for c in ws[4] if isinstance(c.value, str) and 'mcolegio' in c.value)
        fila_ana = meta['fila']                               # ana es la primera por apellido y nombre
        ws.cell(fila_ana, meta['comp']['SABER'][0], 4.5)      # SABER, nota 1
        ws.cell(fila_ana, meta['comp']['HACER'][0], 3)        # HACER, nota 1
        resultado = self.subir(libro)
        hoja = resultado['hojas'][0]
        self.assertEqual(hoja['estado'], 'ok')
        aplicar(a_sesion(resultado), self.a, self.u_docente)
        ana = self.estudiantes[0]
        esperado = next(e['definitiva'] for e in hoja['estudiantes'] if e['id'] == ana.id)
        self.assertEqual(definitiva(ana, self.p1), esperado)

    def test_estilo_al_final_se_sube_igual(self):
        """Con los promedios de los componentes al final, el Excel se llena y se sube igual que el de siempre."""
        import json
        libro = openpyxl.load_workbook(io.BytesIO(generar_libro(self.a, self.p1, [self.asig], estilo='final')))
        ws = libro[libro.sheetnames[1]]
        meta = next(json.loads(c.value) for c in ws[4] if isinstance(c.value, str) and 'mcolegio' in c.value)
        defs = sorted(m[2] for m in meta['comp'].values())
        notas = max(m[1] for m in meta['comp'].values())
        self.assertEqual(defs, list(range(notas + 1, notas + 1 + len(defs))))          # todos los «Def» al final
        self.assertIn('Promedios', [c.value for c in ws[3]])
        fila_ana = meta['fila']
        ws.cell(fila_ana, meta['comp']['SABER'][0], 4.5)
        ws.cell(fila_ana, meta['comp']['HACER'][0], 3)
        resultado = self.subir(libro)
        hoja = resultado['hojas'][0]
        self.assertEqual(hoja['estado'], 'ok')
        aplicar(a_sesion(resultado), self.a, self.u_docente)
        ana = self.estudiantes[0]
        self.assertEqual(definitiva(ana, self.p1), next(e['definitiva'] for e in hoja['estudiantes'] if e['id'] == ana.id))

    def _meta(self, ws):
        import json
        return next(json.loads(c.value) for c in ws[4] if isinstance(c.value, str) and 'mcolegio' in c.value)

    def test_titulos_con_codigos_y_nombres_en_convenciones(self):
        """Como la planilla de muestra: N1, N2… arriba y el nombre de cada nota abajo, en Convenciones."""
        for estilo in ('junto', 'final'):
            libro = openpyxl.load_workbook(io.BytesIO(generar_libro(self.a, self.p1, [self.asig], estilo=estilo)))
            ws = libro[libro.sheetnames[1]]
            meta = self._meta(ws)
            ini, fin, _ = meta['comp']['SABER']
            codigos = [ws.cell(meta['nombres'], c).value for c in range(ini, fin + 1)]
            self.assertTrue(all(re.fullmatch(r'N\d+', x) for x in codigos), codigos)
            filas = meta['conv']['SABER']
            self.assertEqual(len(filas), fin - ini + 1)
            self.assertEqual([ws.cell(r, 1).value for r in filas], codigos)
            self.assertTrue(all(ws.cell(r, 2).value for r in filas))
            self.assertIn('Convenciones', [ws.cell(r, 1).value for r in range(1, ws.max_row + 1)])
            # Cada componente con su color en el título
            colores = {ws.cell(3, meta['comp'][c][0]).fill.start_color.rgb for c in meta['comp']}
            self.assertEqual(len(colores), len(meta['comp']))

    def test_renombrar_en_convenciones(self):
        libro = self.bajar()
        ws = libro[libro.sheetnames[1]]
        meta = self._meta(ws)
        ws.cell(meta['conv']['SABER'][0], meta['conv_col'], 'Quiz de fracciones')
        ws.cell(meta['fila'], meta['comp']['SABER'][0], 4.5)
        hoja = self.subir(libro)['hojas'][0]
        self.assertEqual(hoja['estado'], 'ok')
        self.assertEqual(hoja['columnas']['SABER'][0], 'Quiz de fracciones')

    def test_excel_de_antes_sin_convenciones(self):
        """Un archivo descargado antes (nombres en la fila de títulos, sin Convenciones) se sigue leyendo."""
        import json
        libro = self.bajar()
        ws = libro[libro.sheetnames[1]]
        meta = self._meta(ws)
        ini, fin, _ = meta['comp']['SABER']
        for k, c in enumerate(range(ini, fin + 1)):
            ws.cell(meta['nombres'], c, f'Nota vieja {k + 1}')
        for c in ws[4]:
            if isinstance(c.value, str) and 'mcolegio' in c.value:
                m = json.loads(c.value); m.pop('conv'); m.pop('conv_col')
                c.value = json.dumps(m)
        hoja = self.subir(libro)['hojas'][0]
        self.assertEqual(hoja['estado'], 'ok')
        self.assertEqual(hoja['columnas']['SABER'][0], 'Nota vieja 1')

    def test_otro_docente_no_puede_subir_la_planilla(self):
        from django.contrib.auth.models import User
        from notas.models import Docente
        otra = User.objects.create_user('otra', password='x')
        Docente.objects.create(colegio=self.a, user=otra)
        hoja = self.subir(self.bajar(), usuario=otra)['hojas'][0]
        self.assertEqual(hoja['estado'], 'error')

    def test_avisa_estudiantes_que_llegaron_despues(self):
        libro = self.bajar()
        nuevo = self.crear_estudiante('dani')
        hoja = self.subir(libro)['hojas'][0]
        self.assertIn('PRUEBA DANI', hoja['faltan'])

    def test_estudiante_nuevo_avisa_al_docente(self):
        Notificacion.objects.all().delete()       # los de la preparación ya avisaron
        self.crear_estudiante('eva')
        self.crear_estudiante('fer')
        avisos = Notificacion.objects.filter(destinatario=self.u_docente, tipo='PLANILLA')
        self.assertEqual(avisos.count(), 1)
        self.assertTrue(avisos.first().mensaje.startswith('2 estudiantes nuevos'))


class ObservacionDeLaAsignatura(ColegioDePrueba):

    def obs(self, est):
        return Calificacion.objects.get(estudiante=est, periodo=self.p1, tipo_nota='PROM_PERIODO').observacion

    def test_se_guarda_y_es_opcional(self):
        ana, beto, _ = self.estudiantes
        guardar_estudiante(self.a, self.asig, self.p1, ana, {'SABER': [('Nota 1', '4')]},
                           observacion='  Muy   participativa ')
        guardar_estudiante(self.a, self.asig, self.p1, beto, {'SABER': [('Nota 1', '4')]})
        self.assertEqual(self.obs(ana), 'Muy participativa')
        self.assertEqual(self.obs(beto), '')

    def test_subir_el_excel_no_la_borra(self):
        ana = self.estudiantes[0]
        guardar_estudiante(self.a, self.asig, self.p1, ana, {}, observacion='Refuerzo en casa')
        libro = openpyxl.load_workbook(io.BytesIO(generar_libro(self.a, self.p1, [self.asig])))
        salida = io.BytesIO(); libro.save(salida); salida.seek(0)
        aplicar(a_sesion(leer_libro(salida, self.a, self.u_docente)), self.a, self.u_docente)
        self.assertEqual(self.obs(ana), 'Refuerzo en casa')

    def test_la_planilla_en_linea_la_guarda(self):
        import json
        from django.urls import reverse
        ana = self.estudiantes[0]
        c = self.cliente(self.u_docente)
        r = c.post(reverse('notas:ingresar_notas_periodo'), json.dumps({'asignacion_id': self.asig.id, 'periodo_id': self.p1.id,
                                    'estudiantes': [{'id': str(ana.id), 'notas': {'saber': [{'descripcion': 'Nota 1', 'valor': '4'}]},
                                                     'inasistencias': '0', 'observacion': 'Excelente trabajo'}]}),
                   content_type='application/json')
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(self.obs(ana), 'Excelente trabajo')


class BoletinConNotasDelExcel(ColegioDePrueba):

    def test_el_boletin_no_se_cae_con_inclusion_vacia(self):
        """Una definitiva guardada sin indicador de inclusión (NULL) no debe tumbar el boletín."""
        from notas.boletin.logic import get_datos_boletin_curso
        ana = self.estudiantes[0]
        guardar_estudiante(self.a, self.asig, self.p1, ana, {'SABER': [('Nota 1', '4')]})
        Calificacion.objects.filter(estudiante=ana, tipo_nota='PROM_PERIODO').update(observacion_inclusion=None)
        get_datos_boletin_curso(self.a, self.curso, self.p1)     # antes: AttributeError

    def test_guardar_no_deja_inclusion_en_null(self):
        beto = self.estudiantes[1]
        guardar_estudiante(self.a, self.asig, self.p1, beto, {'SABER': [('Nota 1', '4')]})
        self.assertEqual(Calificacion.objects.get(estudiante=beto, tipo_nota='PROM_PERIODO').observacion_inclusion, '')


class PlanillasPDFyAsistencia(ColegioDePrueba):
    """Mis planillas: notas y asistencia, cada una en línea, Excel y PDF."""

    def test_mis_planillas_trae_notas_y_asistencia(self):
        h = self.cliente(self.u_docente).get(f'/docente/planillas/?periodo={self.p1.id}').content.decode()
        a = self.asig.id
        self.assertIn(f'/docente/planillas/{self.p1.id}/pdf/{a}/', h)                       # notas PDF
        self.assertIn(f'asistencia/?asignacion_id={a}', h)                                    # asistencia en línea
        self.assertIn(f'reportes/asistencia/excel/?asignacion_id={a}', h)                     # asistencia Excel
        self.assertIn(f'reportes/asistencia/pdf/?asignacion_id={a}', h)                       # asistencia PDF
        self.assertIn(f'/docente/planillas/{self.p1.id}/pdf/', h)                             # todas en PDF

    def test_datos_del_pdf_de_notas(self):
        from decimal import Decimal
        from notas.planillas import pdf as pdf_mod
        est = self.estudiantes[0]
        guardar_estudiante(self.a, self.asig, self.p1, est, {'SABER': [('Taller', '4'), ('Quiz', '3')],
                                                             'HACER': [('Proyecto', '5')]})
        d = pdf_mod.datos_planilla(self.a, self.p1, self.asig)
        fila = next(f for f in d['filas'] if f['nombre'].startswith('PRUEBA ANA'))
        # SABER 60 % (prom. 3.5) + HACER 40 % (5.0) = 4.1
        self.assertEqual(fila['final'], Decimal('4.10'))
        self.assertEqual(fila['desempeno'], 'ALTO')
        self.assertEqual([c['nombre'] for c in d['componentes']][:2], ['SABER', 'HACER'][:2])
        # Convenciones con N1, N2… de corrido y el nombre de cada nota; un color por componente
        conv = d['convenciones']
        self.assertEqual([n['codigo'] for n in conv], [f'N{k}' for k in range(1, len(conv) + 1)])
        self.assertIn('Taller', [n['nombre'] for n in conv])
        self.assertEqual(len({c['color'] for c in d['componentes']}), len(d['componentes']))
        # Un nombre muy largo sale con letra más pequeña, completo
        from notas.planillas.pdf import _tam_nombre
        self.assertLess(float(_tam_nombre('HERNANDEZ MUÑOZ VALERIN ALEJANDRA DE LOS ANGELES')), 8)
        self.assertEqual(_tam_nombre('ARIAS LUIS'), '8.0')

    def test_pdf_de_otro_docente_no(self):
        from notas.models import Docente
        from django.contrib.auth.models import User
        otro = User.objects.create_user('otro', password='x')
        Docente.objects.create(colegio=self.a, user=otro)
        r = self.cliente(otro).get(f'/docente/planillas/{self.p1.id}/pdf/{self.asig.id}/')
        self.assertEqual(r.status_code, 403)


class EstiloDeLaPlanilla(ColegioDePrueba):
    """El docente escoge si ve el promedio de cada componente junto a sus notas o todos al final (también en el PDF)."""

    def test_guardar_estilo_y_pdf(self):
        from unittest import mock
        from notas.models import Docente
        from notas.planillas import pdf as pdf_mod
        profe = self.cliente(self.u_docente)
        h = profe.get(f'/docente/ingresar-notas/?asignacion_id={self.asig.id}&periodo_id={self.p1.id}').content.decode()
        self.assertIn('Estilo de la planilla', h); self.assertIn('data-estilo="junto"', h)
        r = profe.post('/docente/planillas/estilo/', {'estilo': 'final'}).json()
        self.assertEqual(r, {'ok': True, 'estilo': 'final'})
        self.assertEqual(Docente.objects.get(user=self.u_docente).estilo_planilla, 'final')
        h = profe.get(f'/docente/ingresar-notas/?asignacion_id={self.asig.id}&periodo_id={self.p1.id}').content.decode()
        self.assertIn('data-estilo="final"', h)
        # El PDF se arma con el estilo del docente
        capturado = {}
        real = pdf_mod.render_to_string

        def espiar(plantilla, ctx, *a, **k):
            capturado.update(ctx)
            return real(plantilla, ctx, *a, **k)
        with mock.patch.object(pdf_mod, 'render_to_string', espiar):
            r = profe.get(f'/docente/planillas/{self.p1.id}/pdf/{self.asig.id}/')
        self.assertEqual(capturado.get('estilo'), 'final')
        self.assertIn(b'%PDF', r.content[:8])
        self.assertIn('Promedios', real('notas/planillas/planilla_notas_pdf.html', capturado))
        # Blanco y negro: sin rellenos de color (y la opción en Mis planillas)
        with mock.patch.object(pdf_mod, 'render_to_string', espiar):
            r = profe.get(f'/docente/planillas/{self.p1.id}/pdf/{self.asig.id}/?bn=1')
        self.assertTrue(capturado.get('bn'))
        self.assertIn('background: #fff !important', real('notas/planillas/planilla_notas_pdf.html', capturado))
        self.assertIn(b'%PDF', r.content[:8])
        h = profe.get(f'/docente/planillas/?periodo={self.p1.id}').content.decode()
        self.assertIn('Blanco y negro', h); self.assertIn('pdf-notas', h)

    def test_celdas_angostas_que_no_cortan_el_titulo(self):
        from notas.planillas.pdf import ANCHO_NOTA, anchos_columnas
        # Varias notas: el ancho justo para la nota
        self.assertEqual(anchos_columnas({'nombre': 'SABER', 'peso': '50', 'columnas': ['a', 'b', 'c'], 'nodos': []}), [ANCHO_NOTA] * 3)
        # Una sola nota con un título largo: la columna se ensancha lo necesario
        una = anchos_columnas({'nombre': 'CONVIVENCIA', 'peso': '20', 'columnas': ['a'], 'nodos': []}, al_final=True)
        self.assertGreater(una[0], ANCHO_NOTA)
        # Un nodo de una columna con nombre largo
        n = anchos_columnas({'nombre': 'SABER', 'peso': '50', 'columnas': ['a', 'b', 'c'],
                             'nodos': [{'nombre': 'Tareas', 'peso': '20', 'columnas': 2}, {'nombre': 'Evaluaciones', 'peso': '30', 'columnas': 1}]})
        self.assertGreater(n[2], ANCHO_NOTA)

    def test_la_tabla_llena_el_ancho_de_la_hoja(self):
        from notas.planillas.pdf import ANCHO_FIJAS, ANCHO_HOJA, ANCHO_MINIMO, a_la_hoja, ajustar_a_hoja
        def comp(n):
            return {'anchos': [24] * n}
        # Pocas notas: se ensanchan hasta llenar la hoja, en proporción
        pocas = [comp(2), comp(1)]
        ajustar_a_hoja(pocas)
        total = sum(sum(c['anchos']) + c['ancho_prom'] for c in pocas)
        self.assertAlmostEqual(total, ANCHO_HOJA - ANCHO_FIJAS, delta=1)
        self.assertGreater(pocas[0]['anchos'][0], 24)
        # Muchas notas: se angostan para caber, sin bajar del mínimo
        muchas = [comp(15), comp(15)]
        ajustar_a_hoja(muchas)
        total = sum(sum(c['anchos']) + c['ancho_prom'] for c in muchas)
        self.assertAlmostEqual(total, ANCHO_HOJA - ANCHO_FIJAS, delta=1)
        self.assertLess(muchas[0]['anchos'][0], 24)
        self.assertGreaterEqual(min(muchas[0]['anchos']), ANCHO_MINIMO)
        # Una columna que necesita más (un título largo) sigue siendo más ancha
        r = a_la_hoja([24, 24, 60], 300, 18)
        self.assertGreater(r[2], r[0]); self.assertAlmostEqual(sum(r), 300)

    def test_el_administrador_fija_el_estilo_para_todos(self):
        from notas.models.academicos import ConfiguracionCalificaciones
        from notas.planillas.columnas import estilo_de
        admin = self.cliente(self.rectora)
        h = admin.get('/admin/configuracion-calificaciones/').content.decode()
        self.assertIn('Estilo de la Planilla de Notas', h); self.assertIn('Cada docente escoge', h)
        config, _ = ConfiguracionCalificaciones.objects.get_or_create(colegio=self.a)
        config.estilo_planilla = 'final'
        config.save()
        self.assertEqual(estilo_de(self.a, self.u_docente), ('final', True))
        profe = self.cliente(self.u_docente)
        h = profe.get(f'/docente/ingresar-notas/?asignacion_id={self.asig.id}&periodo_id={self.p1.id}').content.decode()
        self.assertIn('lo definió el colegio', h); self.assertIn('data-estilo="final"', h)
        self.assertNotIn('name="estilo-planilla"', h)
        self.assertEqual(profe.post('/docente/planillas/estilo/', {'estilo': 'junto'}).status_code, 403)
        h = profe.get(f'/docente/planillas/?periodo={self.p1.id}').content.decode()
        self.assertIn('los promedios de los componentes al final', h); self.assertIn('lo definió el colegio', h)
        # El Excel que descarga ya viene con los promedios al final
        import io, openpyxl
        r = profe.get(f'/docente/planillas/{self.p1.id}/excel/{self.asig.id}/')
        ws = [h for h in openpyxl.load_workbook(io.BytesIO(r.content)).worksheets if h.sheet_state == 'visible'][0]
        self.assertIn('Promedios', [c.value for c in ws[3]])
        # «Cada docente escoge»: vuelve a la preferencia del docente
        config.estilo_planilla = 'docente'
        config.save()
        self.assertEqual(estilo_de(self.a, self.u_docente), ('junto', False))
