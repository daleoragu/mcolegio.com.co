"""Mi camino al saber · informes tipo Icfes y paso de la nota a la planilla, para los simulacros que asigna el docente.

Los informes son los mismos de PuntoExacto (puntaje por área de 0 a 100, global de 0 a 500, niveles de desempeño,
percentiles, análisis por pregunta y por competencia, conclusiones por estudiante): aquí solo se traducen los intentos
del simulacro a los datos que usa puntoexacto.informes.completar.

La nota que se pasa a la planilla sale del porcentaje de aciertos en la escala del colegio (de la mínima a la máxima),
y entra como una columna más del componente que escoja el docente, igual que en PuntoExacto.
"""
from decimal import ROUND_HALF_UP, Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404, HttpResponseForbidden
from django.shortcuts import redirect, render
from django.utils import timezone

from .models import AREAS_CAMINO, ETAPAS_CAMINO, PreguntaCamino, SimulacroCamino

LETRAS = 'ABCDEFG'
PRUEBA_DE_AREA = {'lectura': 'LC', 'matematicas': 'MAT', 'sociales': 'SOC', 'ciudadanas': 'SOC', 'ciencias': 'CN',
                  'ingles': 'ING'}


class _Pregunta:
    """Lo que los informes de PuntoExacto le piden a una pregunta."""

    def __init__(self, p, numero):
        self.id, self.numero, self.correcta, self.p = p.id, numero, p.correcta, p
        self.etiquetas = [p.competencia] if p.competencia else []

    def acierta(self, marca):
        return bool(marca) and marca == LETRAS[self.correcta]

    def rotulo_correctas(self):
        return LETRAS[self.correcta]

    def rotulo_marcada(self, marca):
        return marca or 'sin marcar'

    def lista_etiquetas(self):
        return self.etiquetas


class _Prueba:
    def __init__(self, sim):
        self.pk, self.titulo, self.fecha = sim.pk, sim.titulo, timezone.localtime(sim.creado).date()


def simulacro_de(request, pk):
    """El simulacro, si quien lo pide es quien lo creó, un directivo del colegio o un superusuario."""
    sim = SimulacroCamino.objects.filter(pk=pk).prefetch_related('cursos').first()
    if sim is None:
        raise Http404
    u = request.user
    if sim.creador_id == u.id or u.is_superuser:
        return sim
    colegio = getattr(request, 'colegio', None)
    if colegio is not None and sim.colegio_id == colegio.id and getattr(u, 'es_admin_colegio', False):
        return sim
    raise Http404


def primeros_intentos(sim):
    """El primer intento de cada estudiante (es el que cuenta)."""
    primeros = {}
    for it in sim.intentos.select_related('usuario').order_by('creado'):
        primeros.setdefault(it.usuario_id, it)
    return primeros


def _cursos_de(usuarios):
    from notas.models import Estudiante
    return {e.user_id: e.curso for e in Estudiante.objects.filter(user_id__in=usuarios).select_related('curso')}


def construir(sim, curso=None):
    """Los datos del informe (los de puntoexacto.informes.construir) para un simulacro asignado."""
    from puntoexacto import informes as INF
    prueba = _Prueba(sim)
    por_id = {p.id: p for p in PreguntaCamino.objects.filter(id__in=sim.preguntas)}
    orden = [a for a in ETAPAS_CAMINO[sim.etapa]['areas'] if any(p.area == a for p in por_id.values())]
    preguntas = [_Pregunta(por_id[pid], i) for i, pid in enumerate([x for x in sim.preguntas if x in por_id], 1)]
    areas, por_area = [], {}
    for a in orden:
        ps = [q for q in preguntas if q.p.area == a]
        cod = PRUEBA_DE_AREA.get(a, '')
        areas.append({'clave': a, 'nombre': AREAS_CAMINO[a]['nombre'], 'examen': prueba, 'prueba': cod, 'n': len(ps),
                      'peso': INF.PRUEBAS[cod]['peso'] if cod else 1})
        por_area[a] = ps
    intentos = primeros_intentos(sim)
    cursos = _cursos_de(intentos.keys())
    personas = {}
    for uid, it in intentos.items():
        c = cursos.get(uid)
        if curso is not None and (c is None or c.pk != curso):
            continue
        marcas = {}
        for q in preguntas:
            k = str(q.id)
            r = (it.respuestas or {}).get(k)
            if isinstance(r, int) and 0 <= r < len(q.p.opciones):
                marcas[q.id] = LETRAS[r]
            elif k in (it.detalle or {}):
                # Intentos anteriores a guardar la opción: se sabe si acertó, no cuál marcó.
                marcas[q.id] = LETRAS[q.correcta] if it.detalle[k] else '?'
            else:
                marcas[q.id] = ''
        n = INF.numero_de_grado(getattr(c, 'grado', None)) if c else None
        personas[f'u{uid}'] = {'clave': f'u{uid}', 'nombre': it.usuario.get_full_name() or it.usuario.username,
                               'documento': '', 'curso': c.nombre if c else 'Sin curso',
                               'grado': f'Grado {n}' if n is not None else (c.nombre if c else 'Sin curso'),
                               'hojas': {prueba.pk: it}, 'marcas': marcas, 'intento': it}
    return INF.completar(areas, por_area, personas, sim.titulo, [prueba])


def _pdf_general(request, sim, datos, nombre):
    from puntoexacto import views_informes as VI
    return VI._pdf(request, 'puntoexacto/informe_general_pdf.html', VI._ctx_general(request, datos), nombre)


@login_required
def informe_general(request, pk):
    sim = simulacro_de(request, pk)
    curso = _curso_pedido(request)
    datos = construir(sim, curso)
    if not datos['personas']:
        messages.info(request, 'Todavía nadie ha presentado el simulacro.')
        return redirect('concurso:camino_simulacro', pk=sim.pk)
    from puntoexacto.views_informes import _nombre_archivo
    return _pdf_general(request, sim, datos, f'Informe general - {_nombre_archivo(sim.titulo)}')


@login_required
def informes_estudiantes(request, pk, clave=None):
    """Un PDF con el informe de cada estudiante (o de uno solo), uno tras otro."""
    from puntoexacto import views_informes as VI
    sim = simulacro_de(request, pk)
    datos = construir(sim, _curso_pedido(request))
    tema = VI._tema(request)
    personas = sorted(datos['personas'], key=lambda p: (p['curso'], p['nombre']))
    if clave:
        personas = [p for p in personas if p['clave'] == clave]
    if not personas:
        messages.info(request, 'Todavía nadie ha presentado el simulacro.')
        return redirect('concurso:camino_simulacro', pk=sim.pk)
    lista = [VI._ctx_estudiante(datos, p['clave'], tema) for p in personas]
    nombre = lista[0]['persona']['nombre'] if clave else sim.titulo
    return VI._pdf(request, 'puntoexacto/informe_estudiantes_pdf.html',
                   {'d': datos, 'lista': lista, 'institucion': VI._institucion(request), 'hoy': timezone.localdate(),
                    'tema': tema, **VI._fechas(datos)},
                   f'Informe - {VI._nombre_archivo(nombre)}')


def _curso_pedido(request):
    try:
        return int(request.GET.get('curso') or 0) or None
    except ValueError:
        return None


# ------------------------------------------------------------------------------------------------- pasar a la planilla
def asignaciones_para(request, sim):
    """Las asignaturas (asignaciones) a las que el docente puede pasar la nota: las suyas en los cursos del simulacro.
    Un directivo o un superusuario ve todas las de esos cursos."""
    from notas.models.academicos import AsignacionDocente
    cursos = [c.pk for c in sim.cursos.all()]
    qs = AsignacionDocente.objects.filter(curso_id__in=cursos).select_related('materia', 'curso', 'docente__user')
    u = request.user
    if not (u.is_superuser or getattr(u, 'es_admin_colegio', False)):
        qs = qs.filter(docente__user=u)
    return list(qs.order_by('curso__nombre', 'materia__nombre'))


def escala(colegio, asignacion):
    """(mínima, máxima) de la escala de esa asignatura en ese grado."""
    from notas.planillas.excel import escala_de
    filas = escala_de(colegio, asignacion)
    return Decimal(filas[0][0]), Decimal(filas[-1][1])


def nota_de(pct, minima, maxima):
    """Del porcentaje de aciertos a la escala del colegio: 0 % es la mínima y 100 % la máxima."""
    return (minima + (maxima - minima) * Decimal(pct) / 100).quantize(Decimal('0.01'), ROUND_HALF_UP)


@login_required
def pasar_nota(request, pk):
    from notas import componentes as COMP
    from notas.models.academicos import Calificacion, NotaDetallada, PeriodoAcademico
    from puntoexacto.views import _recalcular_componente
    sim = simulacro_de(request, pk)
    colegio = getattr(request, 'colegio', None) or sim.colegio
    if colegio is None:
        return HttpResponseForbidden('La nota solo se puede pasar en la cuenta de un colegio.')
    asignaciones = asignaciones_para(request, sim)
    periodos = list(PeriodoAcademico.objects.filter(colegio=colegio, ano_lectivo=colegio.ano_vigente)
                    .order_by('orden')) or list(PeriodoAcademico.objects.filter(colegio=colegio).order_by('-ano_lectivo', 'orden')[:4])
    componentes = [(c, COMP.nombre(colegio, c)) for c in COMP.codigos(colegio)]
    intentos = primeros_intentos(sim)
    cursos = _cursos_de(intentos.keys())

    def _elegido(nombre, opciones, clave=lambda x: str(x.pk)):
        v = request.POST.get(nombre) or request.GET.get(nombre)
        return next((o for o in opciones if clave(o) == v), None)

    asig = _elegido('asignacion', asignaciones) or (asignaciones[0] if len(asignaciones) == 1 else None)
    periodo = _elegido('periodo', periodos) or next((p for p in periodos if p.esta_activo), None)
    comp = request.POST.get('componente') or request.GET.get('componente') or ''
    if comp not in dict(componentes):
        comp = 'SABER' if 'SABER' in dict(componentes) else (componentes[0][0] if componentes else '')
    etiqueta = (request.POST.get('etiqueta') or request.GET.get('etiqueta') or sim.titulo)[:100]

    filas = []
    if asig is not None:
        minima, maxima = escala(colegio, asig)
        from notas.models import Estudiante
        estudiantes = {e.user_id: e for e in Estudiante.objects.filter(curso=asig.curso, is_active=True).select_related('user')}
        for uid, it in sorted(intentos.items(), key=lambda x: (x[1].usuario.last_name, x[1].usuario.first_name)):
            if uid in estudiantes:
                pct = it.puntaje if it.puntaje_global is None else round(it.puntaje_global / 5)
                filas.append({'est': estudiantes[uid], 'pct': pct, 'nota': nota_de(pct, minima, maxima)})
        sin_presentar = sorted((e for uid, e in estudiantes.items() if uid not in intentos),
                               key=lambda e: (e.user.last_name, e.user.first_name))
    else:
        minima = maxima = None
        sin_presentar = []

    if request.method == 'POST' and request.POST.get('accion') == 'pasar':
        if asig is None or periodo is None or not comp:
            messages.error(request, 'Escoja la asignatura, el periodo y el componente.')
        elif not periodo.esta_activo:
            messages.error(request, f'El periodo {periodo} tiene el ingreso de notas cerrado. Pida al administrador que lo abra.')
        elif not filas:
            messages.error(request, 'Ningún estudiante de ese curso ha presentado el simulacro.')
        else:
            with transaction.atomic():
                for f in filas:
                    cal, _ = Calificacion.objects.get_or_create(
                        colegio=colegio, estudiante=f['est'], materia=asig.materia, periodo=periodo, tipo_nota=comp,
                        defaults={'valor_nota': Decimal('0.00'), 'docente': asig.docente})
                    NotaDetallada.objects.filter(calificacion_promedio=cal, descripcion=etiqueta).delete()
                    NotaDetallada.objects.create(colegio=colegio, calificacion_promedio=cal, descripcion=etiqueta,
                                                 valor_nota=f['nota'])
                    _recalcular_componente(cal, asig)
            messages.success(request, f'Se agregó la columna «{etiqueta}» con {len(filas)} nota(s) en {asig.materia.nombre} '
                                      f'({asig.curso.nombre}). Abra la planilla, revísela y guárdela para que el promedio '
                                      f'del periodo se actualice.')
            return redirect('concurso:camino_simulacro', pk=sim.pk)

    return render(request, 'concurso/camino_pasar_nota.html', {
        'base': 'notas/base.html' if getattr(request, 'colegio', None) is not None else 'aula/base_salon.html',
        'sim': sim, 'asignaciones': asignaciones, 'asig': asig, 'periodos': periodos, 'periodo': periodo,
        'componentes': componentes, 'comp': comp, 'etiqueta': etiqueta, 'filas': filas, 'minima': minima,
        'maxima': maxima, 'sin_presentar': sin_presentar, 'cursos_sim': [c.nombre for c in sim.cursos.all()],
    })


# ------------------------------------------------------------------------------------------------- aplicarlo en papel
def ruta_imagen(nombre):
    """Ruta estática de la ilustración de una pregunta ('' si aún no se ha subido)."""
    from django.contrib.staticfiles import finders
    for ext in ('webp', 'png', 'jpg') if nombre else ():
        ruta = f'concurso/camino/img/{nombre}.{ext}'
        if finders.find(ruta):
            return ruta
    return ''


def grafica_texto(g):
    """La gráfica de una pregunta como tabla de texto, para el cuadernillo impreso."""
    if g.get('tipo') == 'tabla':
        filas = ([g['cols']] if g.get('cols') else []) + list(g.get('filas') or [])
    elif g.get('tipo') == 'puntos':
        pts = g.get('pts') or []
        con_nombre = any(len(p) > 2 for p in pts)
        filas = [([''] if con_nombre else []) + [g.get('ejeX') or 'x', g.get('ejeY') or 'y']]
        filas += [([str(p[2]) if len(p) > 2 else ''] if con_nombre else []) + [str(p[0]), str(p[1])] for p in pts]
    else:
        series = g.get('series') or [{'nombre': g.get('ejeY') or 'Valor', 'v': g.get('y') or []}]
        fmt = lambda v: str(v).replace('.', ',')
        filas = [[g.get('ejeX') or ''] + [s.get('nombre', '') for s in series]]
        filas += [[str(x)] + [fmt(s['v'][i]) + (g.get('unidad') or '') for s in series] for i, x in enumerate(g.get('x') or [])]
    lineas = [g.get('titulo') or 'Datos'] + [' | '.join(str(c) for c in f) for f in filas]
    return '\n'.join(lineas)


def contenido_cuadernillo(sim):
    """El cuadernillo de PuntoExacto con las preguntas del simulacro: el contexto va como texto antes de sus preguntas
    (una sola vez si varias seguidas lo comparten) y un título por área."""
    from puntoexacto.cuadernillo import limpiar
    por_id = {p.id: p for p in PreguntaCamino.objects.filter(id__in=sim.preguntas)}
    items, area, ctx = [], None, None
    for pid in sim.preguntas:
        p = por_id.get(pid)
        if p is None:
            continue
        if p.area != area:
            area, ctx = p.area, None
            items.append({'tipo': 'texto', 'texto': AREAS_CAMINO[p.area]['nombre'].upper()})
        if p.contexto and p.contexto != ctx:
            items.append({'tipo': 'texto', 'texto': p.contexto})
        if p.grafica:
            items.append({'tipo': 'texto', 'texto': grafica_texto(p.grafica)})
        ctx = p.contexto or ctx
        img = ruta_imagen(p.imagen)
        imagenes = [{'id': f'cam{p.id}', 'proveedor': 'plataforma', 'ref': img, 'nombre': p.imagen_alt, 'ancho': 60}] if img else []
        items.append({'tipo': 'pregunta', 'enunciado': p.enunciado, 'imagenes': imagenes, 'opciones': [{'texto': o} for o in p.opciones],
                      'correcta': LETRAS[p.correcta]})
    return limpiar({'items': items, 'instrucciones': (
        'Lea cada pregunta con atención y marque una sola respuesta en la hoja de respuestas, rellenando completamente '
        'el círculo. Algunas preguntas comparten un texto o una situación: léalo antes de responderlas.'),
        'columnas': 1, 'nombre': 'linea'})


def crear_examen(sim, colegio, docente, cuenta=None):
    """Crea en PuntoExacto el examen del simulacro: clave, cuadernillo, un bloque por área (para los informes por área),
    la competencia del Icfes como etiqueta de cada pregunta y una hoja de respuestas por estudiante de sus cursos."""
    from puntoexacto.cuadernillo import sincronizar_clave
    from puntoexacto.models import Bloque, Cuadernillo, Examen
    from puntoexacto.views import _crear_hojas, _crear_hojas_grupos, _sincronizar_preguntas
    contenido = contenido_cuadernillo(sim)
    por_id = {p.id: p for p in PreguntaCamino.objects.filter(id__in=sim.preguntas)}
    orden = [por_id[i] for i in sim.preguntas if i in por_id]
    with transaction.atomic():
        ex = Examen.objects.create(colegio=colegio, docente=docente, cuenta=cuenta, titulo=sim.titulo[:160], fecha=timezone.localdate(),
                                   numero_preguntas=len(orden), numero_opciones=max(len(p.opciones) for p in orden),
                                   hojas_por_pagina=1)
        _sincronizar_preguntas(ex)
        Cuadernillo.objects.create(examen=ex, contenido=contenido)
        sincronizar_clave(ex, contenido)
        bloques = {}
        for i, a in enumerate(dict.fromkeys(p.area for p in orden), 1):
            bloques[a] = Bloque.objects.create(examen=ex, orden=i, nombre=AREAS_CAMINO[a]['nombre'])
        for n, p in enumerate(orden, 1):
            ex.preguntas.filter(numero=n).update(bloque=bloques[p.area], etiquetas=(p.competencia or '')[:200])
        if cuenta is not None:
            _crear_hojas_grupos(ex, cuenta, [g.pk for g in sim.grupos.all()], 0)
        else:
            _crear_hojas(ex, [c.pk for c in sim.cursos.all()], 0)
        sim.examen_pe = ex
        sim.save(update_fields=['examen_pe'])
    return ex


@login_required
def en_papel(request, pk):
    """Imprimir el cuadernillo y las hojas de respuesta: se hace en PuntoExacto (que también lee las hojas con la
    cámara y saca los informes). La primera vez se crea el examen; después se abre el mismo."""
    from notas.models import Docente
    from .camino import _cuenta_individual
    sim = simulacro_de(request, pk)
    colegio = getattr(request, 'colegio', None)
    cuenta = _cuenta_individual(request)
    if colegio is None and cuenta is None:
        return HttpResponseForbidden('Para imprimir, entre por la cuenta de su colegio o por Mi Salón Virtual.')
    if colegio is not None and sim.colegio_id not in (None, colegio.id):
        return HttpResponseForbidden('Este simulacro es de otro colegio.')
    if request.method != 'POST':
        return redirect('concurso:camino_simulacro', pk=sim.pk)
    ex = sim.examen_pe
    if ex is None or request.POST.get('rehacer'):
        docente = Docente.objects.filter(user=request.user, colegio=colegio).first() if colegio else None
        ex = crear_examen(sim, colegio, docente, cuenta)
        messages.success(request, f'Se creó el examen «{ex.titulo}» en PuntoExacto con su cuadernillo, la clave, un bloque '
                                  f'por área y una hoja de respuestas por estudiante. Desde aquí lo imprime y, al '
                                  f'escanear las hojas, salen los informes.')
    destino = request.POST.get('destino')
    if destino == 'hojas':
        return redirect('puntoexacto:hojas', examen_id=ex.pk)
    return redirect('puntoexacto:cuadernillo', examen_id=ex.pk)
