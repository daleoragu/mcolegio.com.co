"""Prueba de la ventana (se corre en Windows antes de empaquetar).

Abre la app con el archivo de ejemplo, pone reglas, arrastra fichas, genera,
completa, cambia de vista y exporta, sin que nadie toque nada.
"""
import faulthandler
import os
import sys
import tempfile

# Si algo se queda esperando, a los 8 minutos muestra dónde y termina (para verlo en GitHub)
faulthandler.dump_traceback_later(480, exit=True)

# La consola de Windows no siempre es UTF-8: que los avisos con ✔ / ✖ no rompan la prueba.
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except AttributeError:
    pass

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

os.environ['MCOLEGIO_RECUPERACION'] = tempfile.mkdtemp()   # la copia de recuperación, aparte
import generador_horarios as g                      # noqa: E402
from horarios.proyecto import Proyecto               # noqa: E402



def prueba():
    g.messagebox.showwarning = lambda *a, **k: print('aviso:', a[1:])
    g.messagebox.showinfo = lambda *a, **k: print('info:', a[1:])
    g.messagebox.askyesno = lambda *a, **k: True
    g.messagebox.askyesnocancel = lambda *a, **k: True
    errores = []
    g.messagebox.showerror = lambda *a, **k: errores.append(a[1:])

    app = g.App()
    app.en_prueba = True
    app.withdraw()
    app.cargar(Proyecto.abrir_datos(os.path.join(AQUI, 'ejemplo_datos.mch')))
    assert len(app.nb.tabs()) == len(app.PAGINAS) and set(app.paginas) >= {'marco', 'salones', 'bloques', 'horario'}, app.nb.tabs()
    for clave, _, _ in app.PAGINAS:                 # el menú lateral lleva a cada página (el horario también: es una pestaña)
        app.ir(clave)
        assert app.pagina_actual == clave
    assert app.ventana_horario is app.paginas['horario']
    assert str(app.nb.select()) == str(app.ventana_horario)
    app.plegar_menu()                               # menú solo con íconos (y letrero al pasar el mouse)
    assert app.menu_plegado and app.items_menu
    app.plegar_menu()
    assert not app.menu_plegado
    app.ir('materias')
    p = app.p
    D = p.datos
    assert p.disponibilidad_plataforma(), 'el ejemplo trae disponibilidad'
    did_disp = list(p.disponibilidad_plataforma())[0]
    assert p.docente(did_disp)['no_puede'] and p.docente(did_disp).get('nota')
    # 1. Datos: horas extra y bloques
    a0 = sorted(D.asignaciones)[0]
    p.asig(a0)['extra'] = True
    p.asig(a0)['bloques'] = '2+1'
    app._llenar_datos()
    assert app.tv_asig.get_children()
    # Filtros de la tabla de clases (grado, área, docente y buscar)
    total = len(app.tv_asig.get_children())
    primera = D.asignaciones[sorted(D.asignaciones)[0]]
    assert app.filtro_datos(primera)
    assert total == len(D.asignaciones)
    # Botón de dividir en bloques automáticamente
    app._dividir_bloques()
    assert any(p.asig(x).get('bloques') for x in D.asignaciones), 'no dividió ninguna clase'
    # 2. Reglas
    p.cond['permanencia_horas'] = 6
    p.cond['espacios'].append({'nombre': 'Sala de sistemas', 'capacidad': 1})
    mid = sorted(D.materias)[0]
    p.regla(mid)['bloques'] = '2+2'
    app._llenar_materias()
    p.cond['pesos']['hueco'] = 8
    p.cond['pesos']['equilibrio'] = 7
    # Si tiene la 7.ª no tiene la 1.ª (como preferencia: el ejemplo no tiene docentes para que sea obligatoria)
    assert p.cond['excluyente']['activa'] is False
    p.cond['excluyente'].update(activa=True, a=1, b=7, obligatoria=False)
    # Prioridad a los bloques (2+2+1…) para las materias sin bloques propios
    p.cond['bloques_general'].update(activa=True, desde=2)
    app._llenar_materias()
    assert p.cond['bloques_general']['activa']
    # 3. Docentes: casillas de tres estados y día completo
    app.lb_doc.selection_set(0)
    app._ver_docente()
    d = app.docs[0]
    j = p.jornadas_de_docente(d['id'])[0]
    fr = [f for f in D.franjas_de(j['id']) if not f['descanso']][0]
    p.poner_celda(d['id'], j['dias'][0], fr['id'], 'libre')
    assert p.siguiente_estado(d['id'], j['dias'][0], fr['id']) == 'no_puede'
    assert p.siguiente_estado(d['id'], j['dias'][0], fr['id']) == 'prefiere_no'
    assert p.siguiente_estado(d['id'], j['dias'][0], fr['id']) == 'evitar'
    assert p.siguiente_estado(d['id'], j['dias'][0], fr['id']) == 'preferida'
    assert p.siguiente_estado(d['id'], j['dias'][0], fr['id']) == 'libre'
    app._dia_docente(d['id'], j['dias'][-1])
    app._dia_docente(d['id'], j['dias'][-1])
    # Hora completa (todos los días) y semana completa: no puede ↔ libre
    app._grupo_docente(d['id'], fid=fr['id'])
    assert all(p.estado_celda(d['id'], x, fr['id']) == 'no_puede' for x in j['dias'])
    app._grupo_docente(d['id'], fid=fr['id'])
    assert all(p.estado_celda(d['id'], x, fr['id']) == 'libre' for x in j['dias'])
    app._grupo_docente(d['id'], todo=True)
    assert all(p.estado_celda(d['id'], x, y) == 'no_puede' for x, y in p.casillas_docente(d['id'], todo=True))
    app._grupo_docente(d['id'], todo=True)
    assert all(p.estado_celda(d['id'], x, y) == 'libre' for x, y in p.casillas_docente(d['id'], todo=True))
    p.docente(d['id'])['dia_libre'] = True
    app._ver_docente()
    p.docente(d['id'])['sin_excluyente'] = False
    # Cursos: horas sin clase (página 3)
    app.lb_cur.selection_set(0)
    app._ver_curso_sel()
    assert app.panel_cur.winfo_children()
    c0 = app.cursos_l[0]
    jc0 = D.jornadas[D.jornada_de_curso[c0['id']]]
    ult = [f for f in D.franjas_de(jc0['id']) if not f['descanso']][-1]
    assert p.alternar_celda_curso(c0['id'], jc0['dias'][-1], ult['id'])
    p.alternar_celda_curso(c0['id'], jc0['dias'][-1], ult['id'])
    # Botones de la cuadrícula: «Todo», el día (columna) y la hora (fila) cambian el grupo completo

    def botones(w, texto):
        out = [w] if isinstance(w, g.tk.Button) and w.cget('text') == texto else []
        for h in w.winfo_children():
            out += botones(h, texto)
        return out
    todas_c = [(x, f['id']) for x in jc0['dias'] for f in D.franjas_de(jc0['id']) if not f['descanso']]
    botones(app.panel_cur, 'Todo')[0].invoke()
    assert all(p.celda_curso(c0['id'], x, y) for x, y in todas_c)
    botones(app.panel_cur, 'Todo')[0].invoke()
    assert not any(p.celda_curso(c0['id'], x, y) for x, y in todas_c)
    botones(app.panel_cur, g.nucleo.DIAS[jc0['dias'][0]])[0].invoke()
    assert all(p.celda_curso(c0['id'], jc0['dias'][0], y) for x, y in todas_c)
    assert not any(p.celda_curso(c0['id'], x, y) for x, y in todas_c if x != jc0['dias'][0])
    botones(app.panel_cur, g.nucleo.DIAS[jc0['dias'][0]])[0].invoke()
    botones(app.panel_cur, ult['inicio'])[0].invoke()
    assert all(p.celda_curso(c0['id'], x, ult['id']) for x in jc0['dias'])
    botones(app.panel_cur, ult['inicio'])[0].invoke()
    assert not any(p.celda_curso(c0['id'], x, y) for x, y in todas_c)
    p.alternar_celda_curso(c0['id'], jc0['dias'][-1], ult['id'])
    # 1. Marco: horas sin clase para todo el colegio
    jm = D.jornadas[sorted(D.jornadas)[0]]
    fm = [x for x in D.franjas_de(jm['id']) if not x['descanso']][0]
    assert p.alternar_celda_marco(jm['dias'][0], fm['id']) and p.celda_marco(jm['dias'][0], fm['id'])
    p.alternar_celda_marco(jm['dias'][0], fm['id'])
    # 2. Materias: salón y horas bloqueadas de una materia
    mid0 = sorted(D.materias)[0]
    app._ver_materia(mid0)
    assert app.panel_mat.winfo_children()
    assert p.siguiente_estado_materia(mid0, jm['dias'][0], fm['id']) == 'no_puede'
    p.siguiente_estado_materia(mid0, jm['dias'][0], fm['id'])
    p.siguiente_estado_materia(mid0, jm['dias'][0], fm['id'])
    # 2. Materias por grado: cada materia en cada curso con su profesor, y horas solo para ese curso
    app.ir('materias')
    assert not app._modo_curso_mat() and app.marco_mat.winfo_manager()
    # Escoger el grado en el filtro (la 2.ª caja de la fila de filtros)
    def cajas(w):
        out = []
        for h in w.winfo_children():
            if isinstance(h, g.ttk.Combobox):
                out.append(h)
            out += cajas(h)
        return out
    combos = [c for c in cajas(app.lbl_modo_mat.master) if 'Todos los grados' in c.cget('values')]
    assert combos, 'no está el filtro por grado'
    combos[0].current(1)
    app._llenar_materias()
    assert app._modo_curso_mat() and app.marco_mat_c.winfo_manager(), 'no pasó a la vista por curso'
    filas = app.tv_mat_c.get_children()
    assert filas
    aid0 = int(filas[0])
    assert app.tv_mat_c.item(filas[0], 'values')[2], 'falta el profesor'
    app._ver_asig_mat(aid0)
    jx = D.jornadas[D.jornada_de_curso[D.asignaciones[aid0]['curso']]]
    fx = [x for x in D.franjas_de(jx['id']) if not x['descanso']][-1]
    assert p.siguiente_estado_asig(aid0, jx['dias'][0], fx['id']) == 'no_puede'
    app._refrescar_fila_asig(aid0)
    assert app.tv_mat_c.item(str(aid0), 'values')[-1] == '1'
    assert p.estado_celda_materia(D.asignaciones[aid0]['materia'], jx['dias'][0], fx['id']) == 'libre'
    p.cond['asignaciones'][str(aid0)].pop('no_puede')
    combos[0].current(0)
    app._llenar_materias()
    assert not app._modo_curso_mat()
    # 5 y 6. Salones y agrupaciones
    p.nueva_agrupacion('Salas especiales', 'especial')
    sis = p.nuevo_salon('Sala de sistemas', 1, ['Salas especiales'])
    app._llenar_salones()
    assert str(sis['id']) in app.tv_sal.get_children()
    app._ver_salon(sis['id'])
    assert app.panel_sal.winfo_children()
    assert p.alternar_celda_salon(sis['id'], jm['dias'][0], fm['id']) == 'no_puede'
    p.alternar_celda_salon(sis['id'], jm['dias'][0], fm['id'])
    app._salon_por_curso()
    assert p.cond['modo_salones'] == 'curso' and all(p.curso(c['id']).get('salon') for c in D.crudo['cursos']
                                                      if c['id'] in D.jornada_de_curso)
    p.regla(mid0)['salon'] = f'S:{sis["id"]}'
    app._llenar_bloques()
    assert app.cont_bloques.winfo_children()
    alt_sal = p.generar(cuantas=1, segundos=6)[0]
    assert not alt_sal['choques'], alt_sal['choques']
    assert all(x.get('salon') for x in alt_sal['sesiones']), 'quedaron clases sin salón'
    p.alternativas.remove(alt_sal)
    p.cond['modo_salones'] = 'apagado'
    # Mínimo de clases por día (general y por profesor)
    p.cond['min_dia_docente'] = 2
    p.docente(app.docs[0]['id'])['min_dia'] = 3
    assert p.minimo_docente(app.docs[0]['id']) == 3
    app.lb_doc.selection_set(0)
    app._ver_docente()
    p.cond['min_dia_docente'] = 0
    p.docente(app.docs[0]['id']).pop('min_dia', None)
    # 4. Reuniones y clases simultáneas
    app._reuniones_area()
    if p.cond['reuniones']:
        p.cond['reuniones'][0]['jefe'] = p.cond['reuniones'][0]['docentes'][0]
    app._llenar_grupos()
    # Multigrado (Escuela Nueva): dos cursos que ven clase juntos
    cs = [c['id'] for c in D.crudo['cursos'] if c['id'] in D.jornada_de_curso][:2]
    assert p.agregar_multigrado('Sede rural', cs) is None
    app._llenar_grupos()
    assert app.tv_mg.get_children()
    del p.cond['multigrado'][0]
    app._llenar_grupos()
    # 5. Actividades complementarias y descansos
    p.cond['actividades'].append({'nombre': 'Atención a padres', 'horas': 1, 'max_dia': 1, 'docentes': []})
    p.cond['acompanamiento']['zonas'].append({'nombre': 'Patio', 'cuantos': 1})
    app._llenar_tareas()
    assert app.tv_act.get_children() and app.tv_zon.get_children()
    app.tv_act.focus('0')
    app._horas_actividad()                       # escoger la hora a mano (reunión de padres)
    fr0 = [f for f in D.franjas_de(D.jornada_de_curso[cs[0]]) if not f['descanso']][-1]
    p.cond['actividades'][0]['fijas'] = [f'4-{fr0["id"]}']
    app._llenar_tareas()
    # 6. Horario: en blanco, arrastrar fichas, generar y completar
    app.ir('horario')
    app._en_blanco()
    app.update()
    alt = app._alt()
    assert alt and alt.get('manual')
    cid = app.quien_l[0][1]
    pend = p.pendientes(alt, cid)
    assert pend, 'no hay fichas por ubicar'
    jc = D.jornadas[D.jornada_de_curso[cid]]
    clase = [f for f in D.franjas_de(jc['id']) if not f['descanso']]
    app.soltar({'tipo': 'nueva', 'asig': pend[0][0]['id']}, ('celda', jc['dias'][1], clase[0]['id']))
    assert len(alt['sesiones']) == 1, alt['sesiones']
    app.soltar({'tipo': 'puesta', 'i': 0}, ('celda', jc['dias'][2], clase[1]['id']))
    assert alt['sesiones'][0]['dia'] == jc['dias'][2]
    # Colores al escoger una ficha: verde libre, amarillo ocupada (se puede reemplazar), rojo no se puede
    otra = pend[1][0]['id'] if len(pend) > 1 else pend[0][0]['id']
    app.escoger({'tipo': 'nueva', 'asig': otra})
    assert app._mapa[(jc['dias'][2], clase[1]['id'])] == 'ocupado', app._mapa[(jc['dias'][2], clase[1]['id'])]
    assert 'libre' in app._mapa.values()
    assert app.rejilla.winfo_children()
    app.tocar_celda(('celda', jc['dias'][3], clase[2]['id']))         # tocar una casilla con la ficha escogida
    assert len(alt['sesiones']) == 2, alt['sesiones']
    # Amarillo: reemplazar (la que estaba vuelve a «por ubicar»)
    app.soltar({'tipo': 'nueva', 'asig': otra}, ('celda', jc['dias'][2], clase[1]['id']))
    assert 'reemplazada' in app.estado.cget('text') or 'intercambiadas' in app.estado.cget('text'), app.estado.cget('text')
    # Rojo: si la ficha está fijada 🔒 no se puede
    k = next(k for k, x in enumerate(alt['sesiones']) if x['dia'] == jc['dias'][2] and x['franja'] == clase[1]['id'])
    p.alternar_fijada(alt, k) if not alt['sesiones'][k].get('fijada') else None
    app.escoger({'tipo': 'nueva', 'asig': pend[0][0]['id']})
    assert app._mapa[(jc['dias'][2], clase[1]['id'])] == 'imposible'
    app.soltar({'tipo': 'nueva', 'asig': pend[0][0]['id']}, ('celda', jc['dias'][2], clase[1]['id']))
    assert 'fijada' in app.estado.cget('text'), app.estado.cget('text')
    # Ficha de bloque de 2 horas: se ubica completa, en cualquier orden respecto a la hora suelta
    con_bloque = next((x for x, _ in p.pendientes(alt, cid) if 2 in p.piezas_pendientes(alt, x['id'])), None)
    if con_bloque:
        app.escoger({'tipo': 'nueva', 'asig': con_bloque['id'], 'largo': 2})
        inicio = next(((d, f) for (d, f), e in app._mapa.items() if e == 'libre'), None)
        if inicio:
            antes_b = len(alt['sesiones'])
            app.soltar({'tipo': 'nueva', 'asig': con_bloque['id'], 'largo': 2}, ('celda', inicio[0], inicio[1]))
            print('bloque:', app.estado.cget('text'))
            assert len(alt['sesiones']) == antes_b + 2, app.estado.cget('text')
    # «Ubicar de a una hora» (lo que hace el menú del clic derecho; el menú no se abre en la prueba
    # porque en Windows se queda esperando un clic)
    app.sueltas.add(pend[0][0]['id'])
    app._ver()
    app.sueltas.discard(pend[0][0]['id'])
    # ¿Bloques partidos por el descanso? Se pregunta una vez
    p.cond['bloque_descanso'] = None
    app._preguntar_descanso()
    assert p.cond['bloque_descanso'] is True
    # Varias pestañas y una ventana aparte: todas muestran el mismo horario
    v2 = app.nueva_pestana(tipo=1)
    v3 = app.nueva_ventana()
    assert len(app.vistas) == 3 and v2.rejilla.winfo_children() and v3.rejilla.winfo_children()
    app.escoger({'tipo': 'nueva', 'asig': pend[0][0]['id']})
    # Cada pestaña puede mostrar otro horario (para compararlos)
    if len(p.alternativas) > 1:
        v2.cb_alt.current(1)
        v2._cambio_alt()
        assert v2.alt() is p.alternativas[1] and app.vistas[0].alt() is p.alternativas[0]
    # Filtro por grado en la vista
    v2.cb_ver.current(0)
    v2.opciones()
    if len(v2.filtros) > 1:
        v2.cb_filtro.current(1)
        v2.opciones(conservar_filtro=True)
        assert v2.quien_l
    app.cerrar_vista(v2)
    assert len(app.vistas) == 2
    app.quitar_seleccion()
    nuevo = p.completar(alt, segundos=8)
    app._llenar_alternativas()
    app.update()
    assert nuevo['horas_sin_ubicar'] == 0, nuevo['sin_ubicar']
    assert not nuevo['choques'], nuevo['choques']
    p.generar(cuantas=2, segundos=8, base=nuevo)
    app._llenar_alternativas()
    app.update()
    app._ver()
    app.cb_ver.current(1)
    app._opciones_ver()
    assert app.rejilla.winfo_children()
    alt = app._alt()
    assert alt and alt['horas_sin_ubicar'] == 0 and not alt['choques'], alt.get('sin_ubicar')
    tmp = tempfile.mkdtemp()
    p.exportar_resultado(alt, os.path.join(tmp, 'h.mchr'))
    p.exportar_excel(alt, os.path.join(tmp, 'h.xlsx'))
    assert alt['actividades'] and alt['acompanamientos'], (alt['actividades'], alt['acompanamientos'])
    assert not any(s for s in alt['sesiones'] if D.asignaciones[s['asignacion']]['curso'] == c0['id']
                   and s['dia'] == jc0['dias'][-1] and s['franja'] == ult['id'])
    # Armar desde la vista del docente: sus fichas pendientes se arrastran a su cuadrícula
    blanco = p.en_blanco()
    app._llenar_alternativas()
    app.cb_ver.current(1)
    app._opciones_ver()
    did = app.quien_l[app.cb_quien.current()][1]
    pd = p.pendientes_docente(blanco, did)
    assert pd, 'el docente no tiene fichas por ubicar'
    a1 = pd[0][0]
    jd = D.jornadas[D.jornada_de_curso[a1['curso']]]
    hora = [f for f in D.franjas_de(jd['id']) if not f['descanso']][2]
    antes_n = len(blanco['sesiones'])
    app.soltar({'tipo': 'nueva', 'asig': a1['id']}, ('celda', jd['dias'][0], hora['id']))
    print('docente:', app.estado.cget('text'))
    assert len(blanco['sesiones']) == antes_n + 1, blanco['sesiones']
    assert app.paleta.winfo_children()
    p.alternativas.remove(blanco)
    app._llenar_alternativas()
    # Intercambiar dos fichas del mismo curso arrastrando una sobre la otra
    app.cb_ver.current(0)
    app._opciones_ver()
    cid = app.quien_l[app.cb_quien.current()][1]
    mias = [k for k, s in enumerate(alt['sesiones']) if D.asignaciones[s['asignacion']]['curso'] == cid]
    k1 = mias[0]
    k2 = next(k for k in mias if alt['sesiones'][k]['asignacion'] != alt['sesiones'][k1]['asignacion'])
    antes = (alt['sesiones'][k1]['asignacion'], alt['sesiones'][k2]['asignacion'])
    app.soltar({'tipo': 'puesta', 'i': k1}, ('celda', alt['sesiones'][k2]['dia'], alt['sesiones'][k2]['franja']))
    print('intercambio:', app.estado.cget('text'))
    app.update()
    app.cb_ver.current(1)
    app._opciones_ver()
    app.update()
    print('paso:', 'Asistente cuando fal', flush=True)
    # Asistente cuando faltan horas: más tiempo, cambiar condiciones, consejos
    vacio = p.en_blanco()
    app._llenar_alternativas()
    assert vacio['horas_sin_ubicar'] > 0
    w = app.asistente(vacio)
    assert w is not None and app.sug_asistente, 'el asistente no sugirió nada'
    for _, var in app.sug_asistente:
        var.set(False)
    app.sug_asistente[0][1].set(True)
    app.generando = True                     # que no lance el generador en la prueba
    app._asistente_aplicar()
    app.generando = False
    assert app.ventana_asistente is None and len(app.nb.tabs()) == len(app.PAGINAS), app.nb.tabs()
    assert 'cambio' in app.estado.cget('text'), app.estado.cget('text')
    app.asistente(vacio)
    app._asistente_a_mano()
    p.alternativas.remove(vacio)
    app._llenar_alternativas()
    print('paso:', 'Zoom: agranda', flush=True)
    # Zoom: agranda y achica la cuadrícula
    v0 = app.vista_actual()
    app.zoom_todas(0.3)
    assert abs(v0.zoom - 1.3) < 1e-9 and v0._necesario > 600, (v0.zoom, v0._necesario)
    v0.cambiar_zoom(-2)
    assert v0.zoom == 0.5
    app.zoom_todas(None)
    assert v0.zoom == 1.0
    print('paso:', 'Varias cuadrículas e', flush=True)
    # Varias cuadrículas en una ventana (4): cada una con un curso distinto
    antes_v = len(app.vistas)
    mos = app.mosaico(4)
    assert len(mos) == 4 and len(app.vistas) == antes_v + 4
    cursos_m = [m.quien_l[m.cb_quien.current()] for m in mos]
    assert len(set(cursos_m)) == min(4, len(mos[0].quien_l)), cursos_m
    assert all(m.rejilla.winfo_children() for m in mos)
    mos[0].ventana.cerrar()
    assert len(app.vistas) == antes_v
    print('paso:', 'Deshacer un cambio', flush=True)
    # Deshacer un cambio a mano
    alt = app._alt()
    k = next(k for k, x in enumerate(alt['sesiones']) if not x.get('fijada'))
    antes_s = [dict(x) for x in alt['sesiones']]
    app.soltar({'tipo': 'puesta', 'i': k}, ('paleta',))
    assert len(alt['sesiones']) == len(antes_s) - 1
    app.deshacer()
    assert alt['sesiones'] == antes_s, 'no deshizo'
    print('paso:', 'Generar de verdad', flush=True)
    # Bloquear horas por área (en la lista de la pestaña 3, después de los cursos)
    app._llenar_areas()
    assert app.areas_l, 'el ejemplo no tiene áreas'
    app.lb_areas.selection_set(0)
    app._ver_area_sel()
    assert app.panel_mat.winfo_children()
    area = app.areas_l[0]
    j_area = p.jornadas_de_area(area)[0]
    f_area = [f for f in D.franjas_de(j_area['id']) if not f['descanso']][0]
    app._celda_area(area, j_area['dias'][0], f_area['id'], g.tk.Label(app))
    assert p.estado_celda_area(area, j_area['dias'][0], f_area['id']) == 'no_puede'
    p.cond['areas'] = {}
    # Docente que viaja: escoge lunes, viernes o cualquiera
    app.lb_doc.selection_clear(0, 'end')
    app.lb_doc.selection_set(0)
    app._ver_docente()
    p.docente(app.docs[0]['id'])['viaja'] = 'viernes'
    app._llenar_lista_docentes()
    p.docente(app.docs[0]['id'])['viaja'] = False
    # Filtros de la pestaña 3: grado, área, materia y docente
    assert app.filtro_doc.valor('materia') == '' and app.filtro_doc.valor('docente') == ''
    app._llenar_lista_docentes()
    # Colores por área y por docente en la cuadrícula (con leyenda)
    vc = app.vista_actual()
    for k in (1, 2, 3, 4, 0):
        vc.cb_color.current(k)
        vc.dibujar()
        assert bool(vc.leyenda.winfo_children()) == (k != 0), k
    a_col = app._alt()['sesiones'][0]['asignacion']
    vc.cb_color.current(1)
    assert vc.color_de(a_col) in g.PALETA
    vc.cb_color.current(0)
    # Reuniones: jefes de área y buscar la hora en el horario armado
    p.cond['reuniones'] = []
    app._reuniones_area()
    assert p.cond['reuniones'] and app.cb_jefes
    r0, miembros0, cb0 = app.cb_jefes[0]
    cb0.current(1)
    app.guardar_jefes()
    assert r0['jefe'] == miembros0[0]
    # Reunión de cada docente (una sola) y participantes de una reunión
    app._reunion_de_cada()
    did0, cb_r = app.cb_reunion_doc[0]
    cb_r.current(0)                                  # (ninguna)
    app.guardar_reunion_doc()
    assert p.reunion_de(did0) is None
    todos_r = [d for r in p.cond['reuniones'] for d in r['docentes']]
    assert len(todos_r) == len(set(todos_r)), 'un docente quedó en dos reuniones'
    w_reu = app.reuniones_horario()
    assert w_reu is not None and app.propuestas_reu
    app.generando = True                     # que «Acomodar» no lance el generador en la prueba
    app._acomodar_reuniones()
    app.generando = False
    assert r0['modo'] == 'fija' or app.propuestas_reu[1][0]['dia'] is None
    p.cond['reuniones'] = []
    # Marcar varias fichas (Ctrl + clic) y soltarlas o fijarlas; soltar todo
    vm = app.vista_actual()
    alt_m = vm.alt()
    app.marcar({'tipo': 'puesta', 'i': 0, 'vista': vm})
    app.marcar({'tipo': 'puesta', 'i': 1, 'vista': vm})
    assert app.marcadas == {0, 1}
    app.fijar_marcadas(True)
    assert alt_m['sesiones'][0]['fijada'] and alt_m['sesiones'][1]['fijada'] and not app.marcadas
    app.soltar_todo()
    assert not any(x.get('fijada') for x in alt_m['sesiones'])
    app.deshacer()
    assert alt_m['sesiones'][0]['fijada']
    app.soltar_todo()
    # PDF: uno por uno en un zip, y todo junto
    import zipfile
    g.filedialog.asksaveasfilename = lambda *a, **k: os.path.join(tmp, 'horarios.zip')
    g.filedialog.askdirectory = lambda *a, **k: tmp
    app._pdf_zip()
    nombres = zipfile.ZipFile(os.path.join(tmp, 'horarios.zip')).namelist()
    assert any(x.startswith('Cursos/') for x in nombres) and any(x.startswith('Docentes/') for x in nombres), nombres
    app._pdf_todo()
    assert [x for x in os.listdir(tmp) if x.startswith('Horarios de cursos')], os.listdir(tmp)
    # Reuniones todas a la misma hora
    p.cond['reuniones'] = []
    p.reuniones_por_area()
    p.cond['reuniones_juntas'] = True
    app._llenar_grupos()
    horas_reu = {(r.get('dia'), r.get('inicio')) for r in p.ver_reuniones() if r.get('ubicada')}
    assert len(horas_reu) <= 1, horas_reu
    p.cond['reuniones'] = []
    p.cond['reuniones_juntas'] = False
    # Docentes que viven fuera: se pregunta una vez (y lleva a la pestaña 3 para marcarlos)
    p.cond['compensar'] = {'activa': True, 'max': 1}
    p.cond.pop('preguntado_viajan', None)
    assert app._preguntar_viajan() is True and p.cond['preguntado_viajan']
    assert app._preguntar_viajan() is False                      # ya no vuelve a preguntar
    p.docente(D.asignaciones[a0]['docente'])['viaja'] = True
    app._llenar_lista_docentes()
    p.cond['compensar']['activa'] = False
    # Generar de verdad (en otro hilo), viendo lo que acomoda, y detener
    import time as _t
    app.var_alt.set(2)
    app.var_seg.set(30)
    app.var_vivo.set(True)
    app.generar()
    assert app.generando
    t0 = _t.monotonic()
    vio = False
    while app.generando and _t.monotonic() - t0 < 60:
        _t.sleep(0.3)
        app._revisar_cola()
        if app.alt_vivo is not None:
            vio = True
            assert app._alt() is app.alt_vivo and app._alt()['vivo']
            app.escoger({'tipo': 'nueva', 'asig': a0})          # mientras genera, solo se mira
            assert 'Espere' in app.estado.cget('text'), app.estado.cget('text')
            app.detener()
    assert not errores, errores
    assert vio, ('no mostró lo que iba acomodando', app.estado.cget('text'), app.lbl_prog.cget('text'))
    assert not app.generando and app.alt_vivo is None
    assert p.alternativas[0].get('detenido'), 'no se detuvo'
    assert _t.monotonic() - t0 < 25, _t.monotonic() - t0
    print('detenido:', app.lbl_prog.cget('text'))
    # Compensar días largos (docentes sin horas extra): se ve en los avisos
    p.cond['compensar'] = {'activa': True, 'max': 1}
    p.revisar(app._alt())
    app._avisos(app._alt())
    p.cond['compensar']['activa'] = False
    # Avisos con enlaces: el nombre de un docente o curso abre su horario
    app._enlazar_avisos()
    con = sorted({x.get('docente') for x in D.asignaciones.values() if x.get('docente')})
    app._ir_a('d', con[0])
    assert app.vista_actual().quien_l[app.vista_actual().cb_quien.current()] == ('d', con[0])
    app._ir_a('c', cs[0])
    # Horarios especiales: día con ausencias, semana de dirección de grado
    app._dialogo_ausencias()
    app._dialogo_direccion()
    from horarios import especiales
    for c in D.crudo['cursos'][:3]:
        p.curso(c['id'])['director'] = con[0]
    nuevo, _, _ = especiales.semana_direccion(p, app._alt())
    p.alternativas.insert(0, nuevo)
    app._llenar_alternativas(0)
    app._avisos(app._alt())
    del p.alternativas[0]
    app._llenar_alternativas(0)
    # Filtro por nivel (docentes y cursos)
    app._llenar_lista_docentes()
    app._llenar_cursos()
    p.guardar(os.path.join(tmp, 'p.mchp'))
    Proyecto.abrir(os.path.join(tmp, 'p.mchp'))
    print('paso:', 'Portería, semáforo, comparar, año anterior, recuperación', flush=True)
    import copy
    p.cond['porteria']['turnos'] = [{'nombre': 'Entrada', 'tipo': 'entrada', 'minutos': 15, 'cuantos': 2, 'sede': ''},
                                    {'nombre': 'Salida', 'tipo': 'salida', 'minutos': 15, 'cuantos': 1, 'sede': ''}]
    app.ir('actividades')
    app._recalcular_porteria()
    assert len(app.tv_por.get_children()) == 2
    assert app._alt().get('porteria'), 'no repartió la portería'
    app.ir('horario')
    app._ver_porteria()
    impresion_ruta = os.path.join(tmp, 'porteria.pdf')
    from horarios import impresion
    assert impresion.cartel_porteria(p, app._alt(), impresion_ruta) and os.path.getsize(impresion_ruta) > 1000
    app._semaforo()
    cal = p.calidad_docentes(app._alt())
    assert cal and {c['color'] for c in cal} <= {'verde', 'amarillo', 'rojo'}
    while len([a for a in p.alternativas if a.get('sesiones') is not None]) < 2:
        p.alternativas.append(copy.deepcopy(p.alternativas[0]))
        app._llenar_alternativas(0)
    app._comparar()
    filas, cambian = p.comparar(p.alternativas[0], p.alternativas[1])
    assert len(filas) == len(p.COMPARAR)
    assert app._revision_rapida(False) is False
    viejo = Proyecto.abrir(os.path.join(tmp, 'p.mchp'))
    nuevo_alt, puestas, no = p.desde_anterior(viejo)
    assert puestas > 0 and nuevo_alt is p.alternativas[0], (puestas, no[:3])
    app._llenar_alternativas(0)
    rp, rm = app._rutas_recuperacion()
    app._huella_guardada = None
    app._copia_automatica()
    assert os.path.exists(rp) and os.path.exists(rm), 'no hizo la copia de recuperación'
    assert Proyecto.abrir(rp).alternativas
    p.ruta = os.path.join(tmp, 'p2.mchp')
    app.guardar()
    assert not os.path.exists(rp) and not app.hay_cambios()
    for w in list(app.winfo_children()):
        if isinstance(w, g.tk.Toplevel):
            w.destroy()
    if os.environ.get('CAPTURA'):
        _captura(app)
    app.destroy()
    print('VENTANA OK')


def _cortados(app, ancho):
    """Avisa (en GitHub) qué botones de la barra quedan cortados o por fuera con ese ancho de pantalla."""
    fuera = []
    for k, fila in enumerate(app.filas_barra, start=1):
        w = fila.winfo_width()
        for h in fila.winfo_children():
            x, a = h.winfo_x(), h.winfo_width()
            texto = ''
            try:
                texto = h.cget('text')
            except Exception:
                pass
            if h.winfo_class() in ('TSeparator', 'TLabel') and a > 0:
                continue                         # rayitas divisorias y el texto de avance no cuentan
            if a <= 1 or x + a > w + 1:
                fuera.append(f'fila {k}: {texto or h.winfo_class()}')
    print(f'::notice::{ancho}px (ventana {app.ventana_horario.winfo_width()}): ' + ('nada cortado' if not fuera else 'cortados -> ' + '; '.join(fuera)), flush=True)


def _captura(app):
    """Foto de la pestaña 6 en una pantalla de 1366 × 768 (para revisar que no se corten botones)."""
    try:
        import time
        from PIL import ImageGrab
        w = app
        w.deiconify()
        w.state('normal')
        w.geometry('1366x768+0+0')
        app.ir('horario')
        for _ in range(10):
            app.update()
            time.sleep(0.2)
        _cortados(app, 1366)
        ImageGrab.grab(bbox=(0, 0, 1366, 768)).save(os.path.join(AQUI, 'captura_horario.png'))
        w.geometry('1024x700+0+0')
        for _ in range(10):
            app.update()
            time.sleep(0.2)
        _cortados(app, 1024)
        ImageGrab.grab(bbox=(0, 0, 1024, 700)).save(os.path.join(AQUI, 'captura_1024.png'))
        print('captura lista')
    except Exception as e:                      # la foto es solo para revisar; no tumba la prueba
        print('sin captura:', e)


if __name__ == '__main__':                     # el cálculo corre en otro proceso que importa este archivo
    try:
        prueba()
    except BaseException:
        import traceback
        t = traceback.format_exc()
        print(t)
        # En GitHub sale como anotación del error (se ve sin abrir el registro completo).
        print('::error::' + t.replace('%', '%25').replace('\r', '').replace('\n', '%0A'))
        sys.exit(1)
