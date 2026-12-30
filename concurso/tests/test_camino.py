"""Mi camino al saber: banco propio por etapa, práctica, simulacro calificado en el servidor e informe."""
import json

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from concurso.camino import cargar_camino
from concurso.datos.camino_preguntas import PREGUNTAS
from concurso.models import AREAS_CAMINO, ETAPAS_CAMINO, PESOS_SABER11, IntentoCamino, PreguntaCamino, etapa_de_grado


class Banco(TestCase):
    def test_preguntas_bien_formadas_y_areas_de_cada_etapa(self):
        self.assertEqual(set(PREGUNTAS), set(ETAPAS_CAMINO))
        for etapa, areas in PREGUNTAS.items():
            self.assertEqual(list(areas), ETAPAS_CAMINO[etapa]['areas'], etapa)
            for area, lista in areas.items():
                self.assertIn(area, AREAS_CAMINO)
                self.assertGreaterEqual(len(lista), 5, (etapa, area))
                for comp, ctx, enun, ops, ok, expl in lista:
                    self.assertEqual(len(ops), 4, enun)
                    self.assertEqual(len(set(ops)), 4, enun)
                    self.assertIn(ok, range(4))
                    self.assertTrue(enun and expl)

    def test_la_migracion_las_cargo_sin_duplicar(self):
        n = PreguntaCamino.objects.count()
        self.assertGreaterEqual(n, 100)
        self.assertEqual(cargar_camino(), 0)
        self.assertEqual(PreguntaCamino.objects.count(), n)

    def test_etapa_de_cada_grado(self):
        self.assertEqual([etapa_de_grado(g) for g in (0, 1, 3, 5, 7, 9, 11)], ['', 'e12', 'e3', 'e5', 'e7', 'e9', 'e11'])


class Uso(TestCase):
    def setUp(self):
        self.u = User.objects.create_user('alumno', password='x')
        self.client.login(username='alumno', password='x')

    def test_portada_y_preguntas(self):
        r = self.client.get(reverse('concurso:camino') + '?etapa=e5')
        self.assertContains(r, 'Mi camino al saber')
        self.assertContains(r, 'Quiero Ser, Quiero Saber de 5.°')
        self.assertContains(r, 'Competencias ciudadanas')
        d = self.client.get(reverse('concurso:camino_preguntas', args=['e5'])).json()  # simulacro: 10 por área como máximo
        self.assertEqual(len(d['preguntas']), sum(min(10, PreguntaCamino.objects.filter(etapa='e5', area=a).count())
                                                  for a in ETAPAS_CAMINO['e5']['areas']))
        d = self.client.get(reverse('concurso:camino_preguntas', args=['e5']) + '?area=ciencias').json()
        self.assertEqual({p['area'] for p in d['preguntas']}, {'ciencias'})
        self.assertEqual(len(d["preguntas"]), 10)  # reto de la unidad
        self.assertEqual(self.client.get(reverse('concurso:camino_preguntas', args=['x'])).status_code, 404)

    def _enviar(self, etapa, modo, respuestas, area=''):
        return self.client.post(reverse('concurso:camino_guardar'), json.dumps(
            {'etapa': etapa, 'modo': modo, 'area': area, 'respuestas': respuestas, 'segundos': 40}),
            content_type='application/json').json()

    def test_practica_se_califica_en_el_servidor(self):
        qs = list(PreguntaCamino.objects.filter(etapa='e3', area='matematicas'))
        resp = [{'id': p.id, 'r': p.correcta if i < 3 else (p.correcta + 1) % 4} for i, p in enumerate(qs[:5])]
        d = self._enviar('e3', 'practica', resp, 'matematicas')
        self.assertEqual(d['puntaje'], 60)
        it = IntentoCamino.objects.get(usuario=self.u)
        self.assertEqual((it.area, it.areas), ('matematicas', {'matematicas': [3, 5]}))

    def test_simulacro_saber11_da_puntaje_global(self):
        # Un simulacro trae unas cuantas preguntas por área (el servidor califica hasta 200 respuestas).
        qs = [p for a in PESOS_SABER11 for p in PreguntaCamino.objects.filter(etapa='e11', area=a)[:10]]
        resp = [{'id': p.id, 'r': p.correcta} for p in qs]
        d = self._enviar('e11', 'simulacro', resp)
        self.assertEqual((d['global'], d['puntaje']), (500, 100))
        # Inglés pesa 1 y las demás 3: todo bien menos inglés da 5 · 12·100/13 ≈ 462.
        resp = [{'id': p.id, 'r': p.correcta if p.area != 'ingles' else None} for p in qs]
        self.assertEqual(self._enviar('e11', 'simulacro', resp)['global'], 462)

    def test_datos_invalidos(self):
        r = self.client.post(reverse('concurso:camino_guardar'), '{"etapa":"zz"}', content_type='application/json')
        self.assertEqual(r.status_code, 400)

    def test_informe_solo_para_el_colegio(self):
        self.assertEqual(self.client.get(reverse('concurso:camino_informe')).status_code, 403)
        User.objects.create_superuser('jefe', password='x')
        self.client.login(username='jefe', password='x')
        self.assertContains(self.client.get(reverse('concurso:camino_informe')), 'desde la cuenta del colegio')


class Zonas(TestCase):
    def setUp(self):
        self.u = User.objects.create_user('lejos', password='x')
        self.client.login(username='lejos', password='x')
        base = dict(etapa='e9', area='ciencias', competencia='Contexto', enunciado='¿?', opciones=['a', 'b', 'c', 'd'])
        PreguntaCamino.objects.create(clave='t-col', alcance='nacional', **base)
        PreguntaCamino.objects.create(clave='t-car', alcance='region', zona='caribe', **base)
        PreguntaCamino.objects.create(clave='t-atl', alcance='departamento', zona='atlantico', **base)
        PreguntaCamino.objects.create(clave='t-sol', alcance='municipio', zona='atlantico:soledad', **base)
        PreguntaCamino.objects.create(clave='t-ama', alcance='region', zona='amazonia', **base)

    def test_departamentos_escritos_a_mano(self):
        from concurso.zonas import DEPARTAMENTOS, REGIONES, departamento_de
        self.assertEqual(len(DEPARTAMENTOS), 33)
        self.assertTrue({r for _, r in DEPARTAMENTOS.values()} == set(REGIONES))
        casos = {'Atlántico': 'atlantico', 'BOGOTA D.C.': 'bogota', 'Valle': 'valle-del-cauca', 'Guajira': 'la-guajira',
                 'Departamento del Meta': 'meta', 'San Andrés y Providencia': 'san-andres', 'Narnia': '', '': ''}
        for txt, dep in casos.items():
            self.assertEqual(departamento_de(txt), dep, txt)

    def _claves(self):
        from concurso.camino import filtro_zona, zona_de
        from django.test import RequestFactory
        r = RequestFactory().get('/')
        r.user, r.colegio = self.u, None
        dep, mun, _ = zona_de(r)
        return set(PreguntaCamino.objects.filter(filtro_zona(dep, mun), clave__startswith='t-').values_list('clave', flat=True))

    def test_sin_zona_solo_colombia_y_con_zona_las_de_su_lugar(self):
        self.assertEqual(self._claves(), {'t-col'})
        r = self.client.post(reverse('concurso:camino_zona'), {'departamento': 'atlantico', 'municipio': 'Soledad', 'etapa': 'e9'})
        self.assertRedirects(r, reverse('concurso:camino') + '?etapa=e9', fetch_redirect_response=False)
        self.assertEqual(self._claves(), {'t-col', 't-car', 't-atl', 't-sol'})
        self.assertContains(self.client.get(reverse('concurso:camino') + '?etapa=e9'), 'Región Caribe · Atlántico · Soledad')
        self.client.post(reverse('concurso:camino_zona'), {'departamento': 'inventado'})
        self.assertEqual(self._claves(), {'t-col'})

    def test_colegio_con_departamento_en_la_ficha(self):
        from types import SimpleNamespace
        from concurso.camino import zona_de
        from django.test import RequestFactory
        r = RequestFactory().get('/')
        r.user, r.colegio = self.u, SimpleNamespace(departamento='Amazonas', ciudad='Leticia')
        self.assertEqual(zona_de(r), ('amazonas', 'Leticia', 'colegio'))
        r.colegio = SimpleNamespace(departamento=None, ciudad='Ibagué')  # solo la ciudad capital
        self.assertEqual(zona_de(r), ('tolima', 'Ibagué', 'colegio'))

    def test_imagenes_asignadas_y_sin_archivo_no_se_muestran(self):
        from concurso.camino import url_imagen
        from concurso.datos.camino_imagenes import IMAGENES
        p = PreguntaCamino.objects.get(clave='e5-lec-01')
        self.assertEqual(p.imagen, 'e5-colibri')
        self.assertEqual(url_imagen('no-existe'), '')
        claves = {c for cl, _, _ in IMAGENES.values() for c in cl}
        self.assertEqual(PreguntaCamino.objects.filter(clave__in=claves).count(), len(claves))


class HabilidadesYSimulacros(TestCase):
    def setUp(self):
        self.u = User.objects.create_user('est', password='x')
        self.client.login(username='est', password='x')

    def _enviar(self, d):
        return self.client.post(reverse('concurso:camino_guardar'), json.dumps(d), content_type='application/json').json()

    def test_dominio_por_habilidad(self):
        from concurso.camino import dominio, nivel_de
        self.assertEqual([nivel_de(x) for x in ([], [0, 0], [1, 0], [1, 1, 1, 0], [1, 1, 1, 1], [1, 1, 1])], [0, 1, 2, 3, 4, 3])
        qs = list(PreguntaCamino.objects.filter(etapa='e9', area='matematicas'))
        self._enviar({'etapa': 'e9', 'modo': 'practica', 'area': 'matematicas', 'respuestas': [{'id': p.id, 'r': p.correcta} for p in qs]})
        dom = dominio(self.u, 'e9')
        self.assertTrue(all(v and all(v) for k, v in dom.items() if k[0] == 'matematicas'))
        r = self.client.get(reverse('concurso:camino_area', args=['e9', 'matematicas']))
        self.assertContains(r, 'Reto de la unidad')
        self.assertContains(r, 'Retos de la unidad')
        self.assertContains(r, 'cd-cu n4')  # todo bien: habilidades dominadas
        self.assertContains(r, 'Resolución')
        self.assertEqual(self.client.get(reverse('concurso:camino_area', args=['e9', 'ingles'])).status_code, 404)

    def test_banco_saber11_matematicas_por_competencia_y_tematica(self):
        from collections import Counter
        qs = PreguntaCamino.objects.filter(etapa='e11', area='matematicas', activa=True)
        por_comp = Counter(qs.values_list('competencia', flat=True))
        por_tema = Counter(qs.values_list('competencia', 'tema'))
        self.assertTrue(all(n >= 25 for n in por_comp.values()), por_comp)
        self.assertEqual(len(por_tema), 9)
        self.assertTrue(all(n >= 10 for n in por_tema.values()), por_tema)
        self.assertGreaterEqual(qs.exclude(grafica={}).count(), 30)
        ventas = qs.get(clave='e11-mat-i01')
        self.assertEqual(ventas.grafica['tipo'], 'barras')

    def test_banco_matematicas_de_1_a_9_por_competencia_y_componente(self):
        from collections import Counter
        for etapa in ['e12', 'e3', 'e5', 'e7', 'e9']:
            qs = PreguntaCamino.objects.filter(etapa=etapa, area='matematicas', activa=True)
            por_comp = Counter(qs.values_list('competencia', flat=True))
            por_tema = Counter(qs.filter(clave__contains='-b').values_list('competencia', 'tema'))
            self.assertEqual(len(por_comp), 3, etapa)
            self.assertTrue(all(n >= 30 for n in por_comp.values()), (etapa, por_comp))
            self.assertEqual(len(por_tema), 9, etapa)
            self.assertTrue(all(n == 10 for n in por_tema.values()), (etapa, por_tema))
            for p in qs.filter(clave__contains='-b'):
                self.assertEqual(len(set(p.opciones)), 4, p.clave)
                self.assertTrue(0 <= p.correcta < 4 and len(p.pistas) >= 2, p.clave)
        # Las preguntas que ya existían quedan en su componente, y el plano cartesiano trae sus puntos con nombre.
        self.assertFalse(PreguntaCamino.objects.filter(etapa='e5', area='matematicas', tema='Fracciones').exists())
        plano = PreguntaCamino.objects.filter(etapa='e5', grafica__tipo='puntos').first()
        self.assertEqual(len(plano.grafica['pts'][0]), 3)
        # La página de la unidad muestra los componentes como temáticas.
        r = self.client.get(reverse('concurso:camino_area', args=['e7', 'matematicas']))
        self.assertContains(r, 'Geométrico-métrico')

    def test_banco_lectura_de_1_a_11_por_competencia_y_tipo_de_texto(self):
        from collections import Counter
        for etapa in ['e12', 'e3', 'e5', 'e7', 'e9', 'e11']:
            qs = PreguntaCamino.objects.filter(etapa=etapa, area='lectura', activa=True)
            por_comp = Counter(qs.values_list('competencia', flat=True))
            banco = qs.filter(clave__contains='-b')
            por_tema = Counter(banco.values_list('competencia', 'tema'))
            self.assertEqual(len(por_comp), 3, etapa)
            self.assertTrue(all(n >= 30 for n in por_comp.values()), (etapa, por_comp))
            self.assertEqual(len(por_tema), 9, etapa)
            self.assertTrue(all(n == 10 for n in por_tema.values()), (etapa, por_tema))
            for p in banco:
                self.assertEqual(len(set(p.opciones)), 4, p.clave)
                self.assertTrue(0 <= p.correcta < 4 and len(p.pistas) >= 2, p.clave)
                self.assertTrue(p.contexto.startswith('### '), p.clave)
            # La respuesta correcta no se delata por ser siempre la opción más larga.
            mas_larga = sum(len(p.opciones[p.correcta]) > max(len(o) for i, o in enumerate(p.opciones) if i != p.correcta)
                            for p in banco)
            self.assertLess(mas_larga, 45, etapa)
        self.assertFalse(PreguntaCamino.objects.filter(etapa='e5', area='lectura', tema='Carta').exists())
        r = self.client.get(reverse('concurso:camino_area', args=['e3', 'lectura']))
        self.assertContains(r, 'Textos informativos')

    def test_banco_ciencias_de_4_a_11_por_competencia_y_componente(self):
        from collections import Counter
        for etapa in ['e5', 'e7', 'e9', 'e11']:
            qs = PreguntaCamino.objects.filter(etapa=etapa, area='ciencias', activa=True)
            banco = qs.filter(clave__contains='-b')
            por_comp = Counter(qs.values_list('competencia', flat=True))
            por_tema = Counter(banco.values_list('competencia', 'tema'))
            self.assertEqual(len(por_comp), 3, etapa)
            self.assertTrue(all(n >= 30 for n in por_comp.values()), (etapa, por_comp))
            self.assertEqual(len(por_tema), 9, etapa)
            self.assertTrue(all(n == 10 for n in por_tema.values()), (etapa, por_tema))
            for p in banco:
                self.assertEqual(len(set(p.opciones)), 4, p.clave)
                self.assertTrue(0 <= p.correcta < 4 and len(p.pistas) >= 2, p.clave)
            mas_larga = sum(len(p.opciones[p.correcta]) > max(len(o) for i, o in enumerate(p.opciones) if i != p.correcta)
                            for p in banco)
            self.assertLess(mas_larga, 40, etapa)
            self.assertTrue(banco.exclude(grafica={}).count() >= 10, etapa)
        self.assertFalse(PreguntaCamino.objects.filter(etapa='e11', area='ciencias', tema='Cinemática').exists())
        r = self.client.get(reverse('concurso:camino_area', args=['e9', 'ciencias']))
        self.assertContains(r, 'Entorno físico')
        r = self.client.get(reverse('concurso:camino_area', args=['e11', 'ciencias']))
        self.assertContains(r, 'Química')

    def test_banco_ciudadanas_de_4_a_9_por_competencia_y_eje(self):
        from collections import Counter
        for etapa in ['e5', 'e7', 'e9']:
            qs = PreguntaCamino.objects.filter(etapa=etapa, area='ciudadanas', activa=True)
            banco = qs.filter(clave__contains='-b')
            por_comp = Counter(qs.values_list('competencia', flat=True))
            por_tema = Counter(banco.values_list('competencia', 'tema'))
            self.assertEqual(set(por_comp), {'Conocimientos', 'Multiperspectivismo', 'Pensamiento sistémico', 'Argumentación'})
            self.assertTrue(all(n >= 30 for n in por_comp.values()), (etapa, por_comp))
            self.assertEqual(len(por_tema), 12, etapa)
            self.assertTrue(all(n == 10 for n in por_tema.values()), (etapa, por_tema))
            for p in banco:
                self.assertEqual(len(set(p.opciones)), 4, p.clave)
                self.assertTrue(0 <= p.correcta < 4 and len(p.pistas) >= 2, p.clave)
            mas_larga = sum(len(p.opciones[p.correcta]) > max(len(o) for i, o in enumerate(p.opciones) if i != p.correcta)
                            for p in banco)
            self.assertLess(mas_larga, 45, etapa)
            self.assertTrue(banco.exclude(grafica={}).count() >= 4, etapa)
            self.assertEqual(set(qs.values_list('tema', flat=True)),
                             {'Convivencia y paz', 'Participación y democracia', 'Pluralidad e identidad'}, etapa)
        r = self.client.get(reverse('concurso:camino_area', args=['e7', 'ciudadanas']))
        self.assertContains(r, 'Convivencia y paz')
        # Ilustraciones de los bancos ampliados: una por texto de lectura y 20 por etapa en ciudadanas
        self.assertEqual(PreguntaCamino.objects.get(clave='e5-lec-b001').imagen, 'e5-lec-t01')
        from concurso.camino import url_imagen
        from concurso.datos.camino_imagenes_b import IMAGENES
        self.assertTrue(all(url_imagen(n) for n in IMAGENES))  # las 410 ilustraciones de los bancos ampliados ya están
        self.assertEqual(PreguntaCamino.objects.filter(etapa='e11', area__in=['sociales', 'ingles'], clave__contains='-b').exclude(imagen='').count(), 37)
        self.assertEqual(PreguntaCamino.objects.filter(etapa='e9', area='ciudadanas', clave__contains='-b').exclude(imagen='').count(), 20)

    def test_banco_sociales_e_ingles_de_saber11(self):
        from collections import Counter
        from concurso.datos.camino_bancos import PARTES_INGLES
        soc = PreguntaCamino.objects.filter(etapa='e11', area='sociales', activa=True)
        banco = soc.filter(clave__contains='-b')
        self.assertEqual(banco.count(), 90)
        self.assertEqual(Counter(banco.values_list('competencia', 'tema')).most_common()[-1][1], 10)
        self.assertEqual(len(set(banco.values_list('competencia', 'tema'))), 9)
        self.assertEqual(set(soc.values_list('tema', flat=True)),
                         {'Historia y memoria', 'Estado, Constitución y ciudadanía', 'Economía, ambiente y territorio'})
        self.assertTrue(banco.exclude(grafica={}).count() >= 4)
        ing = PreguntaCamino.objects.filter(etapa='e11', area='ingles', activa=True)
        self.assertEqual(ing.filter(clave__contains='-b').count(), 90)
        self.assertEqual(set(ing.values_list('tema', flat=True)), set(PARTES_INGLES))
        self.assertTrue(all(n >= 12 for n in Counter(ing.values_list('competencia', flat=True)).values()))
        for qs in (banco, ing.filter(clave__contains='-b')):
            for p in qs:
                self.assertEqual(len(set(p.opciones)), 4, p.clave)
                self.assertTrue(0 <= p.correcta < 4 and len(p.pistas) >= 2, p.clave)
            self.assertEqual(len(set(qs.values_list('correcta', flat=True))), 4)
            mas_larga = sum(len(p.opciones[p.correcta]) > max(len(o) for i, o in enumerate(p.opciones) if i != p.correcta)
                            for p in qs)
            self.assertLess(mas_larga, 45)
        r = self.client.get(reverse('concurso:camino_area', args=['e11', 'sociales']))
        self.assertContains(r, 'Historia y memoria')
        r = self.client.get(reverse('concurso:camino_area', args=['e11', 'ingles']))
        self.assertContains(r, 'Parte 2: avisos')

    def test_contextos_regionales(self):
        from concurso.camino import etiqueta_contexto, filtro_zona
        reg = PreguntaCamino.objects.filter(clave__contains='-r', alcance='region')
        self.assertEqual(reg.count(), 108)
        self.assertEqual(set(reg.values_list('zona', flat=True)),
                         {'caribe', 'andina', 'pacifica', 'orinoquia', 'amazonia', 'insular'})
        self.assertEqual(reg.exclude(imagen='').count(), 108)
        caribe = PreguntaCamino.objects.filter(filtro_zona('atlantico', ''), clave__contains='-r')
        self.assertEqual(set(caribe.values_list('zona', flat=True)), {'caribe'})
        self.assertEqual(caribe.count(), 18)
        p = caribe.filter(etapa='e5', area='matematicas').first()
        self.assertEqual(etiqueta_contexto(p), 'Región Caribe')
        self.assertTrue(p.competencia in ('Resolución de problemas', 'Comunicación y representación') and p.tema)
        for q in reg:
            self.assertEqual(len(set(q.opciones)), 4, q.clave)
            self.assertTrue(len(q.pistas) == 2, q.clave)
        # Sin zona, no salen
        self.assertFalse(PreguntaCamino.objects.filter(filtro_zona('', ''), clave__contains='-r').exists())

    def test_pistas_en_la_practica_y_no_en_el_simulacro(self):
        url = reverse('concurso:camino_preguntas', args=['e11'])
        d = self.client.get(url, {'area': 'matematicas', 'comp': 'Interpretación y representación'}).json()
        self.assertEqual(len(d['preguntas']), 7)
        for p in d['preguntas']:
            self.assertTrue(p['pistas'])
            self.assertTrue(p['pistas'][-1].get('final'))
        self.assertEqual(len(self.client.get(url, {'area': 'matematicas'}).json()['preguntas']), 10)
        sim = self.client.get(url).json()
        self.assertTrue(all(p['pistas'] == [] for p in sim['preguntas']))
        # Una pregunta sin pistas propias arma la primera con la estrategia de su competencia.
        from concurso.camino import pistas_de
        p = PreguntaCamino.objects.filter(etapa='e5', area='lectura', competencia='Literal', pistas=[]).first()
        self.assertIn('texto', pistas_de(p)[0]['t'])

    def test_con_pista_no_sube_el_dominio(self):
        from concurso.camino import dominio
        qs = list(PreguntaCamino.objects.filter(etapa='e11', area='matematicas', competencia='Argumentación')[:6])
        r = self._enviar({'etapa': 'e11', 'modo': 'practica', 'area': 'matematicas',
                          'respuestas': [{'id': p.id, 'r': p.correcta, 'p': 1} for p in qs]})
        self.assertEqual(r['puntaje'], 100)
        self.assertEqual(r['con_pista'], 6)
        self.assertEqual(dominio(self.u, 'e11')[('matematicas', 'Argumentación')], [0] * 6)
        # En «Repasar mis errores» vuelven las que se respondieron con pista.
        d = self.client.get(reverse('concurso:camino_preguntas', args=['e11']), {'repaso': 1}).json()
        self.assertEqual({p['id'] for p in d['preguntas']}, {p.id for p in qs})
        self._enviar({'etapa': 'e11', 'modo': 'practica', 'area': 'matematicas',
                      'respuestas': [{'id': p.id, 'r': p.correcta} for p in qs]})
        self.assertEqual(dominio(self.u, 'e11')[('matematicas', 'Argumentación')][-6:], [1] * 6)

    def test_cuadernillo_trae_la_grafica_como_tabla(self):
        from concurso.camino_informes import grafica_texto
        g = PreguntaCamino.objects.get(clave='e11-mat-i01').grafica
        txt = grafica_texto(g)
        self.assertIn('Ventas de la tienda', txt)
        self.assertIn('Marzo | 2,5', txt)

    def test_portada_estilo_khan_y_crear_simulacro(self):
        r = self.client.get(reverse('concurso:camino') + '?etapa=e9')
        self.assertContains(r, 'cd-lado')
        self.assertContains(r, 'Desafío de la etapa')
        self.assertContains(r, 'data-accion="practicar" data-area="matematicas" data-comp=')
        r = self.client.get(reverse('concurso:camino_crear') + '?etapa=e9')
        self.assertContains(r, 'Ensayos listos')
        self.assertContains(r, 'Ensayo de Matemáticas')
        self.assertContains(r, 'Refuerza lo que más te cuesta')
        self.assertContains(r, 'id="cm-armar"')

    def test_practica_por_habilidad_y_simulacro_armado(self):
        url = reverse('concurso:camino_preguntas', args=['e11'])
        d = self.client.get(url + '?area=lectura&comp=Reflexión y evaluación').json()
        self.assertTrue(d['preguntas'] and all(p['comp'] == 'Reflexión y evaluación' for p in d['preguntas']))
        d = self.client.get(url + '?armar=1&areas=matematicas,ingles&comps=ingles|Parte 4: gramática en texto&n=6').json()
        areas = [p['area'] for p in d['preguntas']]
        self.assertEqual(len(areas), 6)
        self.assertEqual(areas, sorted(areas, key=['matematicas', 'ingles'].index))  # agrupadas en el orden de la prueba
        self.assertTrue(all(p['comp'] == 'Parte 4: gramática en texto' for p in d['preguntas'] if p['area'] == 'ingles'))
        res = self._enviar({'etapa': 'e11', 'modo': 'armado', 'respuestas': [{'id': p['id'], 'r': p['ok']} for p in d['preguntas']]})
        self.assertEqual(res['puntaje'], 100)
        self.assertEqual(IntentoCamino.objects.get(usuario=self.u).modo, 'armado')

    def test_simulacro_del_docente_solo_para_sus_cursos(self):
        from concurso.models import SimulacroCamino
        self.assertEqual(self.client.get(reverse('concurso:camino_simulacros')).status_code, 403)
        jefe = User.objects.create_superuser('jefe3', password='x')
        sim = SimulacroCamino.objects.create(creador=jefe, titulo='Prueba', etapa='e5',
                                             preguntas=list(PreguntaCamino.objects.filter(etapa='e5').values_list('id', flat=True)[:4]))
        # Un estudiante sin ese curso no lo ve.
        self.assertEqual(self.client.get(reverse('concurso:camino_preguntas', args=['e5']) + f'?sim={sim.pk}').status_code, 404)
        self.assertEqual(self._enviar_sim(sim), 403)
        self.client.login(username='jefe3', password='x')
        r = self.client.post(reverse('concurso:camino_simulacros'), {'etapa': 'e7', 'titulo': 'Ensayo 7.°', 'areas': ['lectura', 'ciencias'],
                                                                     'n': '10', 'minutos': '30'})
        nuevo = SimulacroCamino.objects.get(titulo='Ensayo 7.°')
        self.assertRedirects(r, reverse('concurso:camino_simulacro', args=[nuevo.pk]))
        self.assertEqual(len(nuevo.preguntas), 10)
        self.assertEqual({PreguntaCamino.objects.get(pk=i).area for i in nuevo.preguntas}, {'lectura', 'ciencias'})
        d = self.client.get(reverse('concurso:camino_preguntas', args=['e7']) + f'?sim={nuevo.pk}').json()
        self.assertEqual([p['id'] for p in d['preguntas']], nuevo.preguntas)
        self.assertEqual(self._enviar_sim(nuevo, todas_bien=True), 200)
        r = self.client.get(reverse('concurso:camino_simulacro', args=[nuevo.pk]))
        self.assertContains(r, 'Acierto por pregunta')
        self.assertContains(r, '100/100')

    def _enviar_sim(self, sim, todas_bien=False):
        resp = [{'id': i, 'r': PreguntaCamino.objects.get(pk=i).correcta if todas_bien else None} for i in sim.preguntas]
        return self.client.post(reverse('concurso:camino_guardar'), json.dumps(
            {'etapa': sim.etapa, 'modo': 'armado', 'sim': sim.pk, 'respuestas': resp}), content_type='application/json').status_code


class MiAvance(TestCase):
    def setUp(self):
        self.u = User.objects.create_user('avanza', password='x')
        self.client.login(username='avanza', password='x')

    def test_mi_avance_del_estudiante(self):
        r = self.client.get(reverse('concurso:camino_avance') + '?etapa=e9')
        self.assertContains(r, 'Aún no has practicado en esta etapa')
        qs = list(PreguntaCamino.objects.filter(etapa='e9', area='matematicas'))
        resp = [{'id': p.id, 'r': p.correcta if i else (p.correcta + 1) % 4} for i, p in enumerate(qs)]  # falla la primera
        self.client.post(reverse('concurso:camino_guardar'), json.dumps({'etapa': 'e9', 'modo': 'practica', 'area': 'matematicas',
                                                                        'respuestas': resp, 'segundos': 120}), content_type='application/json')
        r = self.client.get(reverse('concurso:camino_avance') + '?etapa=e9')
        for txt in ('Qué estudiar ahora', 'En qué fallas', 'Repasar mis errores', 'Por área', 'Evolución en los simulacros',
                    qs[0].enunciado, 'sin empezar'):
            self.assertContains(r, txt)
        self.assertEqual(r.context['x']['total'], len(qs))
        self.assertEqual(r.context['x']['racha'], 1)
        d = self.client.get(reverse('concurso:camino_preguntas', args=['e9']) + '?repaso=1').json()
        self.assertEqual([p['id'] for p in d['preguntas']], [qs[0].id])

    def test_informe_por_curso_solo_docentes(self):
        self.assertEqual(self.client.get(reverse('concurso:camino_informe_curso', args=[1])).status_code, 403)


class MiAvanceConcurso(TestCase):
    def test_mi_avance_del_docente(self):
        from concurso.models import Pregunta, ProgresoConcurso
        u = User.objects.create_user('profe9', password='x')
        self.client.login(username='profe9', password='x')
        r = self.client.get(reverse('concurso:avance') + '?ruta=matematicas')
        self.assertContains(r, 'Aún no ha practicado')
        self.assertContains(r, 'Mi avance')
        q = Pregunta.objects.filter(rutas__contains='matematicas', componente='disciplinar').first()
        ProgresoConcurso.objects.create(usuario=u, datos={'p': {str(q.id): {'c': 0, 'a': 1, 'i': 3}},
                                                          'sim': [{'f': '2026-12-01', 'r': 'matematicas', 'n': 10, 'a': 6},
                                                                  {'f': '2026-12-08', 'r': 'matematicas', 'n': 10, 'a': 8}]})
        r = self.client.get(reverse('concurso:avance') + '?ruta=matematicas')
        self.assertContains(r, 'Qué estudiar ahora')
        self.assertContains(r, q.tema)
        self.assertContains(r, 'fallada 2 veces')
        self.assertEqual(r.context['x']['pct'], 33)
        self.assertContains(r, 'class="cm-linea"')


class FormatoIcfes(TestCase):
    def test_competencias_oficiales_y_reparto(self):
        from concurso.camino import muestra_icfes, reparto
        from concurso.datos.camino_icfes import COMPETENCIAS
        for p in PreguntaCamino.objects.all():
            self.assertIn(p.competencia, [c for c, _, _ in COMPETENCIAS[p.etapa][p.area]], p.clave)
        self.assertEqual(reparto(10, {'a': 34, 'b': 43, 'c': 23}), {'a': 4, 'b': 4, 'c': 2})
        self.assertEqual(sum(reparto(50, {'a': 34, 'b': 43, 'c': 23}).values()), 50)
        qs = PreguntaCamino.objects.filter(etapa='e11', area='matematicas')
        self.assertEqual(len(muestra_icfes(qs, 10, 'e11', 'matematicas')), 10)

    def test_portada_muestra_formato_y_guias(self):
        User.objects.create_user('lector', password='x')
        self.client.login(username='lector', password='x')
        r = self.client.get(reverse('concurso:camino') + '?etapa=e11')
        self.assertContains(r, 'Formato de la prueba del Icfes')
        self.assertContains(r, 'guia-orientacion-saber-11-2026-2.pdf')
        r = self.client.get(reverse('concurso:camino_area', args=['e11', 'matematicas']))
        self.assertContains(r, 'Formulación y ejecución')
        self.assertContains(r, '43 % de la prueba')


from notas.tests.base import ColegioDePrueba  # noqa: E402


class DocenteInformesYNota(ColegioDePrueba):
    def setUp(self):
        from concurso.models import SimulacroCamino
        ids = list(PreguntaCamino.objects.filter(etapa='e7', area='lectura').values_list('id', flat=True)[:3]) + \
            list(PreguntaCamino.objects.filter(etapa='e7', area='matematicas').values_list('id', flat=True)[:3])
        self.sim = SimulacroCamino.objects.create(colegio=self.a, creador=self.u_docente, titulo='Ensayo 7', etapa='e7', preguntas=ids)
        self.sim.cursos.set([self.curso])
        ana, beto = self.estudiantes[0], self.estudiantes[1]
        for est, bien in ((ana, True), (beto, False)):
            c = self.cliente(est.user)
            resp = [{'id': i, 'r': PreguntaCamino.objects.get(pk=i).correcta if bien else (PreguntaCamino.objects.get(pk=i).correcta + 1) % 3}
                    for i in ids]
            r = c.post(reverse('concurso:camino_guardar'), json.dumps({'etapa': 'e7', 'modo': 'armado', 'sim': self.sim.pk,
                                                                       'respuestas': resp}), content_type='application/json')
            self.assertEqual(r.status_code, 200)

    def test_informes_tipo_icfes(self):
        from concurso.camino_informes import construir
        d = construir(self.sim)
        self.assertEqual(len(d['personas']), 2)
        self.assertEqual([a['nombre'] for a in d['areas']], ['Lectura', 'Matemáticas'])
        self.assertEqual(d['personas'][0]['global'], 500)
        self.assertTrue(all(m for m in d['personas'][1]['marcas'].values()))  # se guardó la opción marcada
        c = self.cliente(self.u_docente)
        r = c.get(reverse('concurso:camino_simulacro', args=[self.sim.pk]))
        self.assertContains(r, 'Informes tipo Icfes')
        self.assertContains(r, 'Pasar nota')
        for url in (reverse('concurso:camino_sim_informe', args=[self.sim.pk]),
                    reverse('concurso:camino_sim_estudiantes', args=[self.sim.pk]),
                    reverse('concurso:camino_sim_estudiante', args=[self.sim.pk, f'u{self.estudiantes[0].user_id}'])):
            r = c.get(url)
            self.assertEqual(r['Content-Type'], 'application/pdf', url)
        # Un estudiante no puede ver los informes.
        self.assertEqual(self.cliente(self.estudiantes[0].user).get(reverse('concurso:camino_sim_informe', args=[self.sim.pk])).status_code, 404)

    def test_pasar_nota_a_la_planilla(self):
        from notas.models.academicos import NotaDetallada
        c = self.cliente(self.u_docente)
        url = reverse('concurso:camino_sim_nota', args=[self.sim.pk])
        r = c.get(url + f'?asignacion={self.asig.pk}&periodo={self.p1.pk}&componente=SABER')
        self.assertContains(r, '<b>5,00</b>')
        self.assertContains(r, '<b>1,00</b>')
        self.assertContains(r, 'Caro')  # no lo presentó
        r = c.post(url, {'accion': 'pasar', 'asignacion': self.asig.pk, 'periodo': self.p1.pk, 'componente': 'SABER',
                         'etiqueta': 'Simulacro 7'})
        self.assertRedirects(r, reverse('concurso:camino_simulacro', args=[self.sim.pk]), fetch_redirect_response=False)
        notas = {n.calificacion_promedio.estudiante.user.username: n.valor_nota
                 for n in NotaDetallada.objects.filter(descripcion='Simulacro 7')}
        self.assertEqual({k: str(v) for k, v in notas.items()}, {'ana': '5.00', 'beto': '1.00'})
        c.post(url, {'accion': 'pasar', 'asignacion': self.asig.pk, 'periodo': self.p1.pk, 'componente': 'SABER',
                     'etiqueta': 'Simulacro 7'})
        self.assertEqual(NotaDetallada.objects.filter(descripcion='Simulacro 7').count(), 2)  # no se duplica

    def test_imprimir_cuadernillo_y_hojas_en_puntoexacto(self):
        c = self.cliente(self.u_docente)
        r = c.post(reverse('concurso:camino_sim_papel', args=[self.sim.pk]), {'destino': 'cuadernillo'})
        self.sim.refresh_from_db()
        ex = self.sim.examen_pe
        self.assertRedirects(r, reverse('puntoexacto:cuadernillo', args=[ex.pk]), fetch_redirect_response=False)
        self.assertEqual(ex.numero_preguntas, 6)
        self.assertEqual([b.nombre for b in ex.bloques.all()], ['Lectura', 'Matemáticas'])
        claves = [PreguntaCamino.objects.get(pk=i) for i in self.sim.preguntas]
        self.assertEqual([p.correcta for p in ex.preguntas.order_by('numero')], ['ABCD'[q.correcta] for q in claves])
        self.assertEqual(ex.preguntas.get(numero=1).etiquetas, claves[0].competencia)
        self.assertEqual(ex.hojas.count(), 3)  # una por estudiante del 601
        self.assertEqual(c.get(reverse('puntoexacto:cuadernillo', args=[ex.pk])).status_code, 200)
        r = c.post(reverse('puntoexacto:cuadernillo_generar', args=[ex.pk]), {'formato': 'pdf'})
        self.assertEqual(r['Content-Type'], 'application/pdf')
        r = c.get(reverse('puntoexacto:imprimir', args=[ex.pk]))
        self.assertEqual(r['Content-Type'], 'application/pdf')
        # La segunda vez abre el mismo examen.
        c.post(reverse('concurso:camino_sim_papel', args=[self.sim.pk]), {'destino': 'hojas'})
        from puntoexacto.models import Examen
        self.assertEqual(Examen.objects.count(), 1)

    def test_el_cuadernillo_lleva_las_ilustraciones_del_banco(self):
        import io, os
        from PIL import Image
        from django.conf import settings
        from concurso import camino_informes as ci
        carpeta = os.path.join(settings.BASE_DIR, 'concurso', 'static', 'concurso', 'camino', 'img')
        ruta = os.path.join(carpeta, 'zz_prueba_cuadernillo.png')
        Image.new('RGB', (40, 30), (200, 30, 30)).save(ruta)
        self.addCleanup(os.remove, ruta)
        p = PreguntaCamino.objects.get(pk=self.sim.preguntas[0])
        p.imagen = 'zz_prueba_cuadernillo'
        p.save(update_fields=['imagen'])
        contenido = ci.contenido_cuadernillo(self.sim)
        img = next(it for it in contenido['items'] if it['tipo'] == 'pregunta')['imagenes'][0]
        self.assertEqual((img['proveedor'], img['ref']), ('plataforma', 'concurso/camino/img/zz_prueba_cuadernillo.png'))
        from puntoexacto import cuadernillo as cmod
        self.assertIn(img['id'], cmod.imagenes_de_plataforma(contenido))
        # Una ruta escrita a mano fuera de la carpeta del banco no se acepta.
        malo = cmod.limpiar({'items': [{'tipo': 'texto', 'texto': 'x', 'imagenes': [
            {'id': 'a', 'proveedor': 'plataforma', 'ref': '../../config/settings.py'}]}]})
        self.assertEqual(malo['items'][0]['imagenes'], [])
        c = self.cliente(self.u_docente)
        c.post(reverse('concurso:camino_sim_papel', args=[self.sim.pk]), {'destino': 'cuadernillo'})
        self.sim.refresh_from_db()
        r = c.post(reverse('puntoexacto:cuadernillo_generar', args=[self.sim.examen_pe.pk]), {'formato': 'docx'})
        import zipfile
        nombres = zipfile.ZipFile(io.BytesIO(r.content)).namelist()
        self.assertTrue(any(n.startswith('word/media/') for n in nombres))

    def test_docente_ve_el_avance_de_un_estudiante(self):
        c = self.cliente(self.u_docente)
        ana = self.estudiantes[0]
        r = c.get(reverse('concurso:camino_avance') + f'?etapa=e7&est={ana.user_id}')
        self.assertContains(r, 'Avance de Ana Prueba')
        self.assertEqual(r.context['x']['total'], 6)
        r = c.get(reverse('concurso:camino_informe_curso', args=[self.curso.pk]))
        self.assertContains(r, f'est={ana.user_id}')
        self.assertEqual(self.cliente(self.estudiantes[1].user).get(
            reverse('concurso:camino_avance') + f'?est={ana.user_id}').status_code, 403)


from django.test import Client  # noqa: E402


class CaminoPlanIndividual(TestCase):
    """El docente de Mi Salón Virtual (sin colegio) arma el simulacro para sus grupos y lo imprime con PuntoExacto."""

    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth.models import User
        from salon_digital.models import Cuenta, Grupo, Integrante
        from concurso.camino import cargar_camino
        cargar_camino()
        cls.u = User.objects.create_user('profe_ind', password='x')
        cls.cuenta = Cuenta.objects.create(usuario=cls.u, slug='profeind', nombre_publico='Profe', estado='verificada',
                                           plan='ilimitado')
        cls.grupo = Grupo.objects.create(propietario=cls.cuenta, nombre='11-01')
        for a, n in (('Rojas', 'Ana'), ('Pérez', 'Luis')):
            Integrante.objects.create(grupo=cls.grupo, apellidos=a, nombres=n)

    def test_simulacro_para_grupos_y_en_papel(self):
        c = Client()
        c.force_login(self.u)
        r = c.get(reverse('concurso:camino_simulacros') + '?etapa=e11')
        self.assertContains(r, 'Para mis grupos')
        self.assertContains(r, '11-01')
        c.post(reverse('concurso:camino_simulacros'), {'etapa': 'e11', 'titulo': 'Saber 11 · grupo', 'n': '10',
                                                       'grupos': [self.grupo.pk]})
        from concurso.models import SimulacroCamino
        sim = SimulacroCamino.objects.get(titulo='Saber 11 · grupo')
        self.assertEqual(list(sim.grupos.all()), [self.grupo])
        self.assertContains(c.get(reverse('concurso:camino_simulacro', args=[sim.pk])), 'Imprimir cuadernillo')
        r = c.post(reverse('concurso:camino_sim_papel', args=[sim.pk]), {'destino': 'hojas'})
        sim.refresh_from_db()
        ex = sim.examen_pe
        self.assertEqual((ex.cuenta, ex.colegio), (self.cuenta, None))
        self.assertEqual(ex.hojas.count(), 2)
        self.assertRedirects(r, reverse('puntoexacto:hojas', args=[ex.pk]), fetch_redirect_response=False)

    def test_planeacion_lleva_las_pruebas_tipo_icfes(self):
        c = Client()
        c.force_login(self.u)
        r = c.get(reverse('concurso:camino_simulacros'))
        self.assertEqual(r.context['espacio_actual'], 'planeacion')
        self.assertContains(r, 'Pruebas tipo Icfes')
        self.assertContains(c.get(reverse('materiales:lista')), reverse('concurso:camino_simulacros'))


class CaminoIntegrante(TestCase):
    """El estudiante de un grupo del plan individual entra con el código del grupo (sin usuario) y practica."""

    @classmethod
    def setUpTestData(cls):
        from django.contrib.auth.models import User
        from salon_digital.models import Cuenta, Grupo, Integrante
        from concurso.camino import cargar_camino
        cargar_camino()
        u = User.objects.create_user('profe_int', password='x')
        cuenta = Cuenta.objects.create(usuario=u, slug='profeint', nombre_publico='Profe', estado='verificada', plan='ilimitado')
        cls.grupo = Grupo.objects.create(propietario=cuenta, nombre='9-02')
        cls.integ = Integrante.objects.create(grupo=cls.grupo, apellidos='Rojas', nombres='Ana')
        cls.profe = u

    def _cliente(self):
        from salon_digital import identidad
        c = Client()
        s = c.session
        s[identidad.CLAVE_SESION] = {'integrante': self.integ.pk}
        s.save()
        return c

    def test_practica_y_avance_a_nombre_del_integrante(self):
        import json
        from concurso.models import IntentoCamino, SimulacroCamino
        c = self._cliente()
        self.assertEqual(c.get(reverse('concurso:camino') + '?etapa=e9').status_code, 200)
        d = c.get(reverse('concurso:camino_preguntas', args=['e9']) + '?area=matematicas').json()
        resp = [{'id': p['id'], 'r': 0} for p in d['preguntas']]
        r = c.post(reverse('concurso:camino_guardar'), json.dumps({'etapa': 'e9', 'modo': 'practica', 'area': 'matematicas',
                                                                     'respuestas': resp}), content_type='application/json')
        self.assertTrue(r.json()['ok'])
        it = IntentoCamino.objects.get()
        self.assertEqual((it.integrante, it.usuario), (self.integ, None))
        self.assertEqual(c.get(reverse('concurso:camino_avance') + '?etapa=e9').status_code, 200)
        # El simulacro del profe para su grupo le aparece y el profe ve el resultado con el nombre.
        sim = SimulacroCamino.objects.create(creador=self.profe, titulo='Sim 9', etapa='e9', preguntas=[p['id'] for p in d['preguntas']])
        sim.grupos.add(self.grupo)
        self.assertContains(c.get(reverse('concurso:camino') + '?etapa=e9'), 'Sim 9')
        c.post(reverse('concurso:camino_guardar'), json.dumps({'etapa': 'e9', 'modo': 'practica', 'sim': sim.pk,
                                                               'respuestas': resp}), content_type='application/json')
        p = Client()
        p.force_login(self.profe)
        self.assertContains(p.get(reverse('concurso:camino_simulacro', args=[sim.pk])), 'Ana')

    def test_sin_codigo_pide_entrar(self):
        self.assertEqual(Client().get(reverse('concurso:camino')).status_code, 302)


class MaterialExplicativo(TestCase):
    """Presentación explicativa por habilidad y cuadernillo para imprimir de cada área."""

    def setUp(self):
        User.objects.create_user('est2', password='x')
        self.client.login(username='est2', password='x')

    def test_cada_habilidad_y_tematica_tiene_su_texto(self):
        from concurso.datos.camino_lecciones import LECCIONES
        from concurso.datos.camino_tematicas import ideas
        habs = set(PreguntaCamino.objects.filter(activa=True).values_list('area', 'competencia'))
        self.assertEqual({h for h in habs if h not in LECCIONES}, set())
        for lec in LECCIONES.values():
            self.assertTrue(lec['idea'] and lec['que'] and lec['senales'] and len(lec['pasos']) >= 2 and lec['trampas'] and lec['consejo'])
        from collections import Counter
        temas = Counter(PreguntaCamino.objects.filter(activa=True).exclude(area='ingles').values_list('etapa', 'area', 'tema'))
        faltan = {(e, a, t) for (e, a, t), k in temas.items() if k >= 10 and not ideas(a, t, e)}
        self.assertEqual(faltan, set())

    def test_presentacion_de_cada_habilidad(self):
        for etapa, area in (('e3', 'lectura'), ('e5', 'ciencias'), ('e9', 'ciudadanas'), ('e11', 'matematicas'), ('e11', 'ingles')):
            r = self.client.get(reverse('concurso:camino_area', args=[etapa, area]))
            self.assertContains(r, reverse('concurso:camino_cuadernillo', args=[etapa, area]))
            n = len(r.context['habilidades'])
            for k in range(1, n + 1):
                r = self.client.get(reverse('concurso:camino_leccion', args=[etapa, area, k]))
                self.assertEqual(r.status_code, 200)
                tipos = [d['t'] for d in r.context['diapos']]
                self.assertEqual(tipos[0], 'portada')
                self.assertEqual(tipos[-1], 'cierre')
                self.assertIn('pasos', tipos)
                self.assertGreaterEqual(tipos.count('ejemplo'), 1)
            self.assertEqual(self.client.get(reverse('concurso:camino_leccion', args=[etapa, area, n + 1])).status_code, 404)
        self.assertEqual(self.client.get(reverse('concurso:camino_leccion', args=['e5', 'ingles', 1])).status_code, 404)

    def test_cuadernillo_con_practica_y_clave(self):
        r = self.client.get(reverse('concurso:camino_cuadernillo', args=['e11', 'matematicas']), {'n': 4})
        self.assertEqual(r.status_code, 200)
        habs = r.context['habs']
        self.assertEqual(len(r.context['clave']), 4 * len(habs))
        self.assertTrue(all(h['ejemplo'] for h in habs))
        # Las preguntas de práctica no repiten el ejemplo resuelto ni se repiten entre sí.
        ids = [p['id'] for h in habs for p in h['practica']]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertFalse({h['ejemplo']['id'] for h in habs} & set(ids))
        self.assertContains(r, 'Clave de respuestas')
        self.assertContains(r, 'Lo que debes saber')
        # El mismo cuadernillo cada vez que se imprime.
        r2 = self.client.get(reverse('concurso:camino_cuadernillo', args=['e11', 'matematicas']), {'n': 4})
        self.assertEqual(ids, [p['id'] for h in r2.context['habs'] for p in h['practica']])

    def test_cuadernillo_de_toda_la_etapa(self):
        from concurso.camino import ETAPAS_CAMINO
        r = self.client.get(reverse('concurso:camino', ) + '?etapa=e9')
        self.assertContains(r, reverse('concurso:camino_cuadernillo_etapa', args=['e9']))
        r = self.client.get(reverse('concurso:camino_cuadernillo_etapa', args=['e9']), {'n': 2})
        self.assertEqual(r.status_code, 200)
        areas = r.context['areas']
        self.assertEqual([a['id'] for a in areas], [a for a in ETAPAS_CAMINO['e9']['areas'] if a in {x['id'] for x in areas}])
        self.assertGreater(len(areas), 2)
        n = sum(len(h['practica']) for a in areas for h in a['habs'])
        self.assertEqual(len(r.context['clave']), n)
        self.assertEqual([c['num'] for c in r.context['clave']], list(range(1, n + 1)))
        self.assertContains(r, 'Todas las áreas')
        self.assertEqual(self.client.get(reverse('concurso:camino_cuadernillo_etapa', args=['e99'])).status_code, 404)
