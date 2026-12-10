# -*- coding: utf-8 -*-
"""Acuerdo pedagógico: sale de la planilla, el docente escribe al lado, la administración aprueba."""
from django.contrib.auth.models import User

from notas.models import AsignacionDocente, Docente, IndicadorLogroPeriodo, Materia
from notas.models.academicos import ConfiguracionCalificaciones
from notas.planillas.columnas import guardar_plan
from notas.planillas.guardar import cambiar_nodos
from notas.tests.base import CLAVE, ColegioDePrueba

from . import logica
from .models import AcuerdoPedagogico


class Acuerdos(ColegioDePrueba):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        ConfiguracionCalificaciones.objects.update_or_create(colegio=cls.a, defaults={'docente_puede_usar_nodos': True})
        cambiar_nodos(cls.asig, 'SABER', [{'nombre': 'Tareas', 'peso': 20}, {'nombre': 'Evaluaciones', 'peso': 20}])
        cls.asig.refresh_from_db()
        guardar_plan(cls.asig, cls.p1, 'SABER', ['Taller 1', 'Quiz', 'Examen'], ['Tareas', 'Tareas', 'Evaluaciones'])
        cls.u_otro = User.objects.create_user('otra', password=CLAVE)
        cls.otro = Docente.objects.create(colegio=cls.a, user=cls.u_otro)
        cls.asig_otro = AsignacionDocente.objects.create(
            colegio=cls.a, docente=cls.otro, materia=Materia.objects.create(colegio=cls.a, nombre='Inglés'), curso=cls.curso)

    def _url(self, asig=None, periodo=None, extra=''):
        return f'/acuerdos/{(asig or self.asig).id}/{(periodo or self.p1).id}/{extra}'

    def test_la_estructura_sale_de_la_planilla(self):
        comps = {c['codigo']: c for c in logica.estructura(self.asig, self.p1)}
        saber = comps['SABER']
        self.assertEqual([(n['nombre'], n['peso']) for n in saber['nodos']], [('Tareas', '20'), ('Evaluaciones', '20')])
        self.assertEqual([x['nombre'] for x in saber['nodos'][0]['notas']], ['Taller 1', 'Quiz'])
        self.assertEqual([x['nombre'] for x in saber['nodos'][1]['notas']], ['Examen'])
        total = sum(float(c['peso']) for c in comps.values())
        self.assertAlmostEqual(total, 100)

    def test_el_docente_escribe_al_lado_de_cada_cosa(self):
        profe = self.cliente(self.u_docente)
        self.assertContains(profe.get(self._url()), 'Taller 1')
        profe.post(self._url(), {'sec_competencias': 'Resuelve problemas.', 'comp|SABER': 'Lo conceptual',
                                 'nodo|SABER|Tareas': 'Tareas de la guía', 'nota|SABER|Quiz': 'Semana 3',
                                 'ind_nuevo': ['Opera con fracciones.', ''], 'accion': 'guardar'})
        ac = AcuerdoPedagogico.objects.get()
        self.assertEqual(ac.textos['competencias'], 'Resuelve problemas.')
        self.assertEqual(ac.detalle['nota|SABER|Quiz'], 'Semana 3')
        # El indicador es el mismo del boletín.
        ind = IndicadorLogroPeriodo.objects.get(asignacion=self.asig, periodo=self.p1, descripcion='Opera con fracciones.')
        self.assertEqual(profe.get(self._url(extra='pdf/')).status_code, 200)
        nodo = next(c for c in logica.estructura(self.asig, self.p1, ac.detalle) if c['codigo'] == 'SABER')['nodos'][0]
        self.assertEqual(nodo['texto'], 'Tareas de la guía')
        # Vaciar un indicador lo quita.
        profe.post(self._url(), {f'ind_{ind.id}': '', 'accion': 'guardar'})
        self.assertFalse(IndicadorLogroPeriodo.objects.filter(id=ind.id).exists())

    def test_cada_estilo_y_encabezado_da_un_pdf(self):
        profe = self.cliente(self.u_docente)
        profe.post(self._url(), {'sec_metodologia': 'Trabajo en grupo.', 'accion': 'guardar'})
        config = logica.config_de(self.a)
        for encabezado in ('colegio', 'calidad', 'sencillo'):
            config.encabezado = encabezado
            config.save()
            for estilo in ('tabla', 'tarjetas', 'acta', 'compacto'):
                r = profe.get(self._url(extra='pdf/') + f'?estilo={estilo}&bn=1')
                self.assertEqual(r.status_code, 200, (encabezado, estilo))
                self.assertTrue(r.content.startswith(b'%PDF'))

    def test_no_ve_ni_cambia_el_de_otro_docente(self):
        profe = self.cliente(self.u_docente)
        self.assertEqual(profe.get(self._url(self.asig_otro)).status_code, 403)
        self.assertEqual(profe.get(self._url(self.asig_otro, extra='pdf/')).status_code, 403)
        self.assertEqual(profe.get('/acuerdos/revision/').status_code, 403)

    def test_aprobacion_opcional(self):
        config = logica.config_de(self.a)
        config.requiere_aprobacion = True
        config.save()
        profe, rectora = self.cliente(self.u_docente), self.cliente(self.rectora)
        profe.post(self._url(), {'sec_competencias': 'Algo', 'accion': 'enviar'})
        ac = AcuerdoPedagogico.objects.get()
        self.assertEqual(ac.estado, AcuerdoPedagogico.ENVIADO)
        # En revisión no se puede cambiar.
        profe.post(self._url(), {'sec_competencias': 'Otra cosa', 'accion': 'guardar'})
        ac.refresh_from_db()
        self.assertEqual(ac.textos['competencias'], 'Algo')
        # La rectora lo devuelve y luego lo aprueba.
        rectora.post(f'/acuerdos/revision/{ac.id}/', {'accion': 'devolver', 'comentario': 'Falta la metodología'})
        ac.refresh_from_db()
        self.assertEqual((ac.estado, ac.comentario), (AcuerdoPedagogico.DEVUELTO, 'Falta la metodología'))
        self.assertContains(profe.get(self._url()), 'Falta la metodología')
        rectora.post(f'/acuerdos/revision/{ac.id}/', {'accion': 'aprobar'})
        ac.refresh_from_db()
        self.assertEqual((ac.estado, ac.revisado_por), (AcuerdoPedagogico.APROBADO, self.rectora))
        datos = logica.datos_pdf(self.asig, self.p1, ac, config)
        self.assertFalse(datos['borrador'])
        # Si el docente lo cambia después, vuelve a elaboración.
        profe.post(self._url(), {'sec_competencias': 'Nueva', 'accion': 'guardar'})
        ac.refresh_from_db()
        self.assertEqual(ac.estado, AcuerdoPedagogico.BORRADOR)
        self.assertTrue(logica.datos_pdf(self.asig, self.p1, ac, config)['borrador'])

    def test_el_estudiante_lo_ve_cuando_corresponde(self):
        config = logica.config_de(self.a)
        config.requiere_aprobacion = True
        config.save()
        ana = self.cliente(self.estudiantes[0].user)
        self.cliente(self.u_docente).post(self._url(), {'sec_competencias': 'Algo', 'accion': 'guardar'})
        ac = AcuerdoPedagogico.objects.get()
        self.assertNotContains(ana.get(f'/acuerdos/mis-acuerdos/?periodo={self.p1.id}'), 'Ver acuerdo')
        self.assertEqual(ana.get(f'/acuerdos/mis-acuerdos/{ac.id}/pdf/').status_code, 403)
        logica.aprobar(ac, self.rectora)
        self.assertContains(ana.get(f'/acuerdos/mis-acuerdos/?periodo={self.p1.id}'), 'Ver acuerdo')
        self.assertEqual(ana.get(f'/acuerdos/mis-acuerdos/{ac.id}/pdf/').status_code, 200)
        # Un estudiante de otro curso no.
        from notas.models import Curso
        otro = self.crear_estudiante('zoe', curso=Curso.objects.create(colegio=self.a, nombre='701', grado=7))
        self.assertEqual(self.cliente(otro.user).get(f'/acuerdos/mis-acuerdos/{ac.id}/pdf/').status_code, 403)

    def test_pdf_del_curso_y_configuracion(self):
        rectora = self.cliente(self.rectora)
        self.cliente(self.u_docente).post(self._url(), {'sec_competencias': 'Algo', 'accion': 'guardar'})
        r = rectora.get(f'/acuerdos/curso/{self.curso.id}/{self.p1.id}/pdf/')
        self.assertEqual(r.status_code, 200)
        r = rectora.post('/acuerdos/configuracion/', {
            'titulo': 'ACUERDO DE AULA', 'estilo': 'acta', 'encabezado': 'calidad', 'codigo': 'GA-F-07', 'version': '2',
            'proceso': 'Gestión académica', 'activa_indicadores': 'on', 'activa_metodologia': 'on',
            'orden': ['metodologia', 'indicadores'], 'nombre_metodologia': 'Cómo trabajamos',
            'defecto_metodologia': 'Clases prácticas.', 'mostrar_notas': 'on'})
        self.assertEqual(r.status_code, 302)
        config = logica.config_de(self.a)
        self.assertEqual(config.secciones_activas(), [('metodologia', 'Cómo trabajamos'), ('indicadores', 'Indicadores de desempeño')])
        # Un acuerdo nuevo arranca con el texto por defecto.
        self.cliente(self.u_otro).get(self._url(self.asig_otro))
        self.assertEqual(AcuerdoPedagogico.objects.get(asignacion=self.asig_otro).textos, {'metodologia': 'Clases prácticas.'})

    def test_cuadros_secciones_propias_y_formas(self):
        rectora = self.cliente(self.rectora)
        r = rectora.post('/acuerdos/configuracion/', {
            'titulo': 'ACUERDO PEDAGÓGICO', 'estilo': 'tabla', 'encabezado': 'colegio', 'mostrar_notas': 'on',
            'orden': ['cronograma', 'nueva1', 'compromisos', 'indicadores'],
            'activa_cronograma': 'on', 'forma_cronograma': 'tabla', 'columnas_cronograma': 'Semana, Tema, Entrega',
            'activa_nueva1': 'on', 'nombre_nueva1': 'Plan lector', 'forma_nueva1': 'texto',
            'defecto_nueva1': 'Un libro por periodo.',
            'activa_compromisos': 'on', 'forma_compromisos': 'lista', 'activa_indicadores': 'on',
            'cuadro': ['Qué se evalúa', 'Fecha', ''], 'nivel_comp': 'on', 'nivel_nota': 'on',
            'fijo_SABER': 'Lo que el estudiante conoce.'})
        self.assertEqual(r.status_code, 302)
        config = logica.config_de(self.a)
        self.assertEqual(config.secciones_activas(), [('cronograma', 'Cronograma'), ('p1', 'Plan lector'),
                                                      ('compromisos', 'Compromisos'),
                                                      ('indicadores', 'Indicadores de desempeño')])
        self.assertEqual(config.forma_de('cronograma'), ('tabla', ['Semana', 'Tema', 'Entrega']))
        self.assertEqual(config.lista_cuadros(), [('', 'Qué se evalúa'), ('c2', 'Fecha')])
        self.assertEqual(config.textos_por_defecto, {'p1': 'Un libro por periodo.'})
        self.assertContains(rectora.get('/acuerdos/configuracion/'), 'Plan lector')

        profe = self.cliente(self.u_docente)
        pagina = profe.get(self._url())
        self.assertContains(pagina, 'name="c2~nota|SABER|Quiz"')
        self.assertNotContains(pagina, 'name="nodo|SABER|Tareas"')      # los nodos no se escriben en este colegio
        self.assertContains(pagina, 'Lo que el estudiante conoce.')
        profe.post(self._url(), {
            'comp|SABER': 'Lo conceptual', 'nota|SABER|Quiz': 'Fracciones', 'c2~nota|SABER|Quiz': 'Semana 3',
            'c9~nota|SABER|Quiz': 'no existe', 'nodo|SABER|Tareas': 'no se escribe',
            'tab_cronograma__0': ['1', '2', ''], 'tab_cronograma__1': ['Fracciones', 'Decimales', ''],
            'tab_cronograma__2': ['Taller', '', ''],
            'sec_compromisos': '- Traer el cuaderno\nLlegar puntual\n', 'sec_p1': 'El principito', 'accion': 'guardar'})
        ac = AcuerdoPedagogico.objects.get(asignacion=self.asig)
        self.assertEqual(ac.detalle, {'comp|SABER': 'Lo conceptual', 'nota|SABER|Quiz': 'Fracciones',
                                      'c2~nota|SABER|Quiz': 'Semana 3'})
        self.assertEqual(ac.textos['cronograma'], [['1', 'Fracciones', 'Taller'], ['2', 'Decimales', '']])
        pieza = logica.datos_pdf(self.asig, self.p1, ac, config)
        secs = {s['clave']: s for s in pieza['secciones']}
        self.assertEqual(secs['compromisos']['items'], ['Traer el cuaderno', 'Llegar puntual'])
        self.assertEqual(secs['p1']['texto'], 'El principito')
        quiz = pieza['componentes'][0]['nodos'][0]['notas'][1]
        self.assertEqual([t['texto'] for t in quiz['textos']], ['Fracciones', 'Semana 3'])
        for estilo in ('tabla', 'tarjetas', 'acta', 'compacto'):
            r = profe.get(self._url(extra=f'pdf/?estilo={estilo}'))
            self.assertTrue(r.content.startswith(b'%PDF'), estilo)
        # Si el colegio cambia la forma, lo escrito se convierte.
        self.assertEqual(logica.contenido(ac.textos['cronograma'], 'lista', []), ['1 · Fracciones · Taller', '2 · Decimales'])
        # Quitar la sección propia.
        rectora.post('/acuerdos/configuracion/', {'titulo': 'X', 'estilo': 'tabla', 'encabezado': 'colegio',
                                                  'orden': ['p1', 'indicadores'], 'activa_p1': 'on',
                                                  'nombre_p1': 'Plan lector', 'quitar_p1': 'on',
                                                  'activa_indicadores': 'on', 'nivel_comp': 'on'})
        config.refresh_from_db()
        self.assertEqual(config.secciones_propias, [])
        self.assertEqual(config.secciones, ['indicadores'])

    def test_el_docente_decide_si_salen_las_notas(self):
        from acuerdos.models import ConfiguracionAcuerdo
        profe = self.cliente(self.u_docente)
        self.assertContains(profe.get(self._url()), 'Taller 1')
        profe.post(self._url(), {'notas': 'no', 'accion': 'guardar'})
        ac = AcuerdoPedagogico.objects.get()
        self.assertIs(ac.mostrar_notas, False)
        self.assertNotContains(profe.get(self._url()), 'Taller 1')
        self.assertFalse(logica.datos_pdf(self.asig, self.p1, ac, logica.config_de(self.a))['ver_notas'])
        self.assertEqual(profe.get(self._url(extra='pdf/')).status_code, 200)
        # Si el colegio no deja decidir al docente, manda lo del colegio.
        ConfiguracionAcuerdo.objects.filter(colegio=self.a).update(docente_escoge_notas=False)
        self.assertContains(profe.get(self._url()), 'Taller 1')
        profe.post(self._url(), {'notas': 'si', 'accion': 'guardar'})
        self.assertIs(AcuerdoPedagogico.objects.get().mostrar_notas, False)

    def test_sin_notas_dice_cuantas_notas_aproximadas(self):
        from acuerdos.models import ConfiguracionAcuerdo
        profe = self.cliente(self.u_docente)
        profe.post(self._url(), {'notas': 'no', 'accion': 'guardar'})
        r = profe.get(self._url())
        self.assertContains(r, 'name="cant|SABER|Tareas"')
        self.assertContains(r, 'notas aprox.')
        # Sin escribir nada, sale lo de la planilla: Tareas tiene 2 notas y Evaluaciones 1.
        ac = AcuerdoPedagogico.objects.get()
        saber = next(c for c in logica.estructura(self.asig, self.p1, ac.detalle) if c['codigo'] == 'SABER')
        self.assertEqual([n['cant_texto'] for n in saber['nodos']], ['aprox. 2 notas', 'aprox. 1 nota'])
        # El docente lo cambia por un aproximado.
        profe.post(self._url(), {'notas': 'no', 'cant|SABER|Tareas': '3 a 4', 'nodo|SABER|Tareas': 'Talleres en clase',
                                 'accion': 'guardar'})
        ac.refresh_from_db()
        self.assertEqual(ac.detalle['cant|SABER|Tareas'], '3 a 4')
        p = logica.datos_pdf(self.asig, self.p1, ac, logica.config_de(self.a))
        self.assertTrue(p['ver_cantidad'])
        saber = next(c for c in p['componentes'] if c['codigo'] == 'SABER')
        self.assertEqual(saber['nodos'][0]['cant_texto'], 'aprox. 3 a 4 notas')
        for estilo in ('tabla', 'tarjetas', 'acta', 'compacto'):
            self.assertTrue(profe.get(self._url(extra=f'pdf/?estilo={estilo}')).content.startswith(b'%PDF'))
        # Si se vacía, vuelve a lo de la planilla; y el colegio puede apagarlo.
        profe.post(self._url(), {'notas': 'no', 'cant|SABER|Tareas': '', 'accion': 'guardar'})
        ac.refresh_from_db()
        self.assertNotIn('cant|SABER|Tareas', ac.detalle)
        ConfiguracionAcuerdo.objects.filter(colegio=self.a).update(cantidad_notas=False)
        self.assertNotContains(profe.get(self._url()), 'notas aprox.')
        self.assertFalse(logica.datos_pdf(self.asig, self.p1, ac, logica.config_de(self.a))['ver_cantidad'])
