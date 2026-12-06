# -*- coding: utf-8 -*-
"""PuntoExacto · vistas.

Esta primera versión funciona SIN cámara: el docente crea el examen, imprime
las hojas, digita las respuestas y obtiene las notas y el análisis. El lector
de fotos se conecta después sin cambiar nada de lo que hay aquí.
"""
import datetime
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from django.contrib import messages
from django.core.cache import cache
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse, HttpResponseForbidden, Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.clickjacking import xframe_options_sameorigin

from notas.models.academicos import Materia
from notas.models.perfiles import Curso, Docente, Estudiante

from . import analisis as analisis_mod
from . import calificacion as calif
from . import formas as formas_mod
from . import hojas as hojas_mod
from .forms import ExamenForm
from .hojas import generar_pdf
from .models import (LETRAS, METODOS, Bloque, Examen, Forma, Hoja, Pregunta,
                     Respuesta, limpiar_rotulos)
from notas.permisos import es_admin


# ---------------------------------------------------------------------------
# Quién puede entrar
# ---------------------------------------------------------------------------

def _cuenta_de(request):
    """La cuenta de Mi Salón Virtual (plan individual) cuando no se está en un colegio."""
    if getattr(request, 'colegio', None) or not request.user.is_authenticated:
        return None
    return getattr(request.user, 'cuenta_salon', None)


def _docente_de(request):
    """El docente de la sesión, o None si es administrador."""
    if not request.colegio:
        return None
    return Docente.objects.filter(user=request.user, colegio=request.colegio).first()


def _cursos_dirigidos(request):
    """Los cursos de los que este usuario es director de grado."""
    docente = _docente_de(request)
    if docente is None:
        return Curso.objects.none()
    return Curso.objects.filter(colegio=request.colegio, director_grado=docente)


def puede_censales(request):
    """Quién puede armar una prueba por bloques (censal).

    Decisión del colegio: el director de grado. Un examen por bloques produce
    una nota por área y puede tocar la planilla de varias asignaturas, así que
    no es cosa de cualquier docente; pero tampoco hay que subirlo hasta rectoría,
    porque el que aplica la prueba en el salón es el director de grupo.
    """
    return es_admin(request) or _cursos_dirigidos(request).exists()


def _examenes_visibles(request):
    """Un docente ve los suyos; un administrador, los de todo el colegio.

    El director de grado ve además los exámenes por bloques de los cursos que
    dirige, aunque los haya creado otro: es quien responde por esa aplicación.
    """
    if not getattr(request, 'colegio', None):
        cuenta = _cuenta_de(request)
        return Examen.objects.filter(cuenta=cuenta) if cuenta is not None else Examen.objects.none()
    base = Examen.objects.filter(colegio=request.colegio)
    if es_admin(request):
        return base
    docente = _docente_de(request)
    if docente is None:
        # Ni administrador ni docente de este colegio (p. ej. un estudiante): nada.
        return base.none()
    dirigidos = _cursos_dirigidos(request)
    if dirigidos.exists():
        return base.filter(Q(docente=docente) | Q(cursos__in=dirigidos)).distinct()
    return base.filter(docente=docente)


def es_personal(request):
    """PuntoExacto es para docentes y administradores del colegio (o el docente del plan individual)."""
    if not getattr(request, 'colegio', None):
        return _cuenta_de(request) is not None
    return es_admin(request) or _docente_de(request) is not None


def personal_requerido(vista):
    from functools import wraps

    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        if not es_personal(request):
            return HttpResponseForbidden('PuntoExacto es para docentes y administradores del colegio.')
        return vista(request, *args, **kwargs)
    return envoltura


def _examen_o_404(request, examen_id):
    examen = get_object_or_404(_examenes_visibles(request), id=examen_id)
    return examen


# ---------------------------------------------------------------------------
# Lista y creación
# ---------------------------------------------------------------------------

@login_required
@personal_requerido
def lista(request):
    """Los exámenes, filtrados por grado, curso y materia (y por nombre), del más reciente al más antiguo.

    Un examen es de los cursos donde se aplica (y del de su asignatura); en el plan individual, de su grupo. Sus
    materias son la de la asignatura y las de sus bloques (los simulacros por áreas tienen varias)."""
    mostrar_archivados = request.GET.get('archivados') == '1'
    busqueda = (request.GET.get('q') or '').strip()
    sel_grado = (request.GET.get('grado') or '').strip()
    sel_curso = (request.GET.get('curso') or '').strip()
    sel_materia = (request.GET.get('materia') or '').strip()

    examenes = _examenes_visibles(request).filter(archivado=mostrar_archivados)
    if busqueda:
        examenes = examenes.filter(titulo__icontains=busqueda)
    from django.db.models import Count
    examenes = list(examenes.annotate(n_hojas=Count('hojas', distinct=True))
                    .select_related('asignacion__materia', 'asignacion__curso', 'periodo', 'grupo')
                    .prefetch_related('cursos', 'bloques__materia').order_by('-fecha', '-creado'))

    for e in examenes:
        cursos = {}
        for c in list(e.cursos.all()) + ([e.asignacion.curso] if e.asignacion_id and e.asignacion.curso_id else []):
            cursos[f'c{c.pk}'] = (c.nombre, c.grado if c.grado is not None else _grado_de_nombre(c.nombre))
        if e.grupo_id:
            cursos[f'g{e.grupo_id}'] = (e.grupo.nombre, _grado_de_nombre(e.grupo.nombre))
        e.lista_cursos = cursos
        materias = {e.asignacion.materia.nombre} if e.asignacion_id and e.asignacion.materia_id else set()
        materias |= {b.materia.nombre for b in e.bloques.all() if b.materia_id}
        e.lista_materias = sorted(materias)
        e.grados = sorted({g for _, g in cursos.values() if g is not None})

    def cuenta_por(lista, clave):
        conteo = {}
        for e in lista:
            for k in clave(e):
                conteo[k] = conteo.get(k, 0) + 1
        return conteo

    # Grados (con cuántos exámenes tiene cada uno)
    por_grado = cuenta_por(examenes, lambda e: e.grados)
    grados = [(str(g), _nombre_grado(g), n) for g, n in sorted(por_grado.items())]
    sin_curso = sum(1 for e in examenes if not e.lista_cursos)
    filtrados = examenes
    if sel_grado == 'sin':
        filtrados = [e for e in filtrados if not e.lista_cursos]
    elif sel_grado.lstrip('-').isdigit():
        filtrados = [e for e in filtrados if int(sel_grado) in e.grados]
    # Cursos del grado escogido
    cursos = []
    if sel_grado and sel_grado != 'sin':
        nombres = {}
        for e in filtrados:
            for k, (nombre, g) in e.lista_cursos.items():
                if g is not None and str(g) == sel_grado:
                    nombres.setdefault(k, [nombre, 0])[1] += 1
        cursos = sorted(((k, n, c) for k, (n, c) in nombres.items()), key=lambda x: x[1])
        if sel_curso:
            filtrados = [e for e in filtrados if sel_curso in e.lista_cursos]
    # Materias de lo que queda
    por_materia = cuenta_por(filtrados, lambda e: e.lista_materias)
    materias = sorted(por_materia.items())
    if sel_materia:
        filtrados = [e for e in filtrados if sel_materia in e.lista_materias]

    return render(request, 'puntoexacto/lista.html', {
        'examenes': filtrados, 'total': len(examenes), 'archivados': mostrar_archivados, 'busqueda': busqueda,
        'grados': grados, 'sin_curso': sin_curso, 'cursos': cursos, 'materias': materias,
        'sel_grado': sel_grado, 'sel_curso': sel_curso, 'sel_materia': sel_materia,
        'filtrando': bool(sel_grado or sel_materia or busqueda),
    })


def _grado_de_nombre(nombre):
    """«601» → 6, «1102» → 11, «7-01» → 7, «Grado 9» → 9; None si no se reconoce."""
    import re as _re
    m = _re.search(r'\d+', nombre or '')
    if not m:
        return None
    dig = m.group(0)
    if len(dig) >= 3:
        dig = dig[:-2]
    g = int(dig)
    return g if 0 <= g <= 13 else None


def _nombre_grado(g):
    return {0: 'Transición', -1: 'Jardín', -2: 'Prejardín'}.get(g, f'{g}.º')


@login_required
@personal_requerido
def crear(request):
    docente = _docente_de(request)
    cuenta = _cuenta_de(request)
    if cuenta is not None and docente is None and not cuenta.permite('examenes') and not request.user.is_superuser:
        from salon_digital.limites import a_planes
        return a_planes(request, 'examenes', 'estandar')
    inicial = {'fecha': datetime.date.today()}
    # Desde Mi Salón Virtual llega con la asignatura (o el grupo) ya escogida.
    for campo in ('asignacion', 'grupo'):
        valor = request.GET.get(campo, '')
        if valor.isdigit():
            inicial[campo] = int(valor)
    if inicial.get('asignacion') and request.colegio:
        from notas.models.academicos import PeriodoAcademico
        activo = next((p for p in PeriodoAcademico.objects.filter(colegio=request.colegio)
                       .order_by('-ano_lectivo', 'orden') if p.esta_activo), None)
        if activo:
            inicial['periodo'] = activo.pk
    form = ExamenForm(request.POST or None, colegio=request.colegio, docente=docente, cuenta=cuenta,
                      initial=inicial)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            examen = form.save(commit=False)
            examen.colegio = request.colegio
            examen.docente = docente
            examen.cuenta = cuenta
            examen.save()
            form.save_m2m()
            _sincronizar_preguntas(examen)
            _aplicar_opciones(examen, request.POST.get('opciones_por_pregunta'))
        messages.success(request, 'Examen creado. Ahora escriba las preguntas (botón «Escribir el examen») o defina la clave; '
                                  'la hoja se ajusta en «Datos y hoja».')
        return redirect('puntoexacto:clave', examen_id=examen.id)
    return render(request, 'puntoexacto/crear.html', {
        'form': form, 'examen': None, 'opciones_actuales': '{}'})


@login_required
def compartir(request, examen_id):
    """Le manda a otros docentes una copia del examen (clave, puntos, formas y cuadernillo)."""
    from notas.utils.notificaciones import crear_notificacion

    from . import compartir as compartir_mod

    examen = _examen_o_404(request, examen_id)
    yo = _docente_de(request)
    excluir = {d for d in (yo and yo.id, examen.docente_id) if d}
    docentes = (Docente.objects.filter(colegio=request.colegio, user__is_active=True)
                .exclude(id__in=excluir).select_related('user')
                .order_by('user__last_name', 'user__first_name'))
    if request.method == 'POST':
        elegidos = list(docentes.filter(id__in=[x for x in request.POST.getlist('docentes') if x.isdigit()]))
        if not elegidos:
            messages.error(request, 'Escoja al menos un docente.')
        else:
            nombre = (yo.user.get_full_name() if yo else '') or 'La administración'
            for d in elegidos:
                copia = compartir_mod.copiar(examen, d, quien=yo)
                try:
                    crear_notificacion(d.user, f'{nombre} le compartió el examen «{examen.titulo}» en PuntoExacto.',
                                       'GENERAL', request.colegio, 'puntoexacto:editar', {'examen_id': copia.id})
                except Exception:
                    pass   # la copia ya quedó; el aviso es lo de menos
            messages.success(request, f'Se le envió una copia a {len(elegidos)} docente(s). '
                                      'Cada uno la ve en su PuntoExacto y la aplica en sus cursos.')
            return redirect('puntoexacto:lista')
    return render(request, 'puntoexacto/compartir.html', {'examen': examen, 'docentes': docentes})


@login_required
def editar(request, examen_id):
    examen = _examen_o_404(request, examen_id)
    docente = _docente_de(request)
    form = ExamenForm(request.POST or None, instance=examen,
                      colegio=request.colegio, docente=docente, cuenta=_cuenta_de(request))
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            examen = form.save()
            _sincronizar_preguntas(examen)
            _aplicar_opciones(examen, request.POST.get('opciones_por_pregunta'))
            _avisar_formas_ajustadas(request, examen)
            calif.calificar_examen(examen)
        messages.success(request, 'Examen actualizado y notas recalculadas.')
        return redirect('puntoexacto:clave', examen_id=examen.id)
    import json
    actuales = {str(p.numero): p.numero_opciones
                for p in examen.preguntas.all() if p.numero_opciones}
    return render(request, 'puntoexacto/crear.html', {
        'form': form, 'examen': examen,
        'opciones_actuales': json.dumps(actuales)})


def _aplicar_opciones(examen, crudo):
    """Guarda las opciones que el docente fijó pregunta por pregunta.

    Llega como JSON {"6": 8, "7": 8} desde la pantalla de creación. Lo que
    venga igual a las opciones del examen se guarda como vacío: así, si después
    el docente cambia el examen de 4 a 5 opciones, las preguntas que nunca tocó
    lo siguen a él en vez de quedarse congeladas en 4.
    """
    import json
    if not crudo:
        return
    try:
        mapa = json.loads(crudo)
    except (ValueError, TypeError):
        return
    if not isinstance(mapa, dict):
        return
    por_numero = {p.numero: p for p in examen.preguntas.all()}
    cambiadas = []
    for clave, valor in mapa.items():
        try:
            numero, opciones = int(clave), int(valor)
        except (ValueError, TypeError):
            continue
        p = por_numero.get(numero)
        if p is None or not (2 <= opciones <= 10):
            continue
        nuevo = None if opciones == examen.numero_opciones else opciones
        if p.numero_opciones != nuevo:
            p.numero_opciones = nuevo
            cambiadas.append(p)
    if cambiadas:
        Pregunta.objects.bulk_update(cambiadas, ['numero_opciones'])


def _avisar_formas_ajustadas(request, examen):
    """Tras cambiar la clave o los bloques, deja las formas B, C, D coherentes."""
    cambiadas = formas_mod.ajustar_formas(examen)
    if cambiadas:
        lista = ', '.join(cambiadas)
        messages.warning(
            request, f'Cambió la estructura del examen y se ajustó la forma {lista}. '
                     f'Revise sus equivalencias en «Formas» y, si ya las imprimió, '
                     f'vuelva a imprimir esas hojas.')


def _sincronizar_preguntas(examen):
    """Crea o quita preguntas para que coincidan con el número configurado.

    Las que ya existen conservan su clave, puntaje y etiquetas: cambiar de 20 a
    25 preguntas no debe borrar el trabajo hecho.
    """
    existentes = {p.numero: p for p in examen.preguntas.all()}
    for n in range(1, examen.numero_preguntas + 1):
        if n not in existentes:
            Pregunta.objects.create(examen=examen, numero=n)
    sobrantes = [n for n in existentes if n > examen.numero_preguntas]
    if sobrantes:
        examen.preguntas.filter(numero__in=sobrantes).delete()


@login_required
def archivar(request, examen_id):
    examen = _examen_o_404(request, examen_id)
    examen.archivado = not examen.archivado
    examen.save(update_fields=['archivado'])
    messages.success(request, 'Examen archivado.' if examen.archivado else 'Examen restaurado.')
    return redirect('puntoexacto:lista')


# ---------------------------------------------------------------------------
# La clave
# ---------------------------------------------------------------------------

@login_required
def clave(request, examen_id):
    examen = _examen_o_404(request, examen_id)
    preguntas = list(examen.preguntas.select_related('bloque').order_by('numero'))
    bloques_del_examen = {b.id: b for b in examen.bloques.all()}

    if request.method == 'POST':
        accion = request.POST.get('accion') or ''
        ancla = ''
        validos = {c for c, _ in _componentes_del_examen(examen)}
        with transaction.atomic():
            # Cómo se puntúa: a mano, pregunta por pregunta, o con una fórmula.
            metodo = (request.POST.get('metodo') or '').strip()
            if metodo in {c for c, _ in METODOS} and metodo != examen.metodo:
                examen.metodo = metodo
                examen.save(update_fields=['metodo'])

            # Primero se guarda todo lo escrito, también cuando el botón fue
            # «agregar» o «eliminar»: así no se pierde lo que se iba llenando.
            for p in preguntas:
                bid = (request.POST.get(f'bloque_{p.numero}') or '').strip()
                p.bloque = bloques_del_examen.get(int(bid)) if bid.isdigit() else None

                # Opciones: el número que dejó el botón de más/menos. Si es el
                # mismo que heredaría del bloque o del examen se guarda vacío,
                # para que siga a esos si después cambian.
                op = (request.POST.get(f'opciones_{p.numero}') or '').strip()
                op = int(op) if op.isdigit() and 2 <= int(op) <= 10 else None
                p.numero_opciones = None if op in (None, p.opciones_heredadas()) else op

                p.rotulos = ','.join(limpiar_rotulos(request.POST.get(f'rotulos_{p.numero}')))[:40]
                letras_p = p.letras()
                correcta = (request.POST.get(f'correcta_{p.numero}') or '').strip().upper()[:1]
                # Si le bajaron opciones y la correcta quedó por fuera, se borra
                # en vez de calificar contra una burbuja que ya no existe.
                p.correcta = correcta if correcta in letras_p else ''

                p.etiquetas = (request.POST.get(f'etiquetas_{p.numero}') or '').strip()[:200]
                p.anulada = request.POST.get(f'anulada_{p.numero}') == 'on'
                p.es_control = request.POST.get(f'control_{p.numero}') == 'on'
                comp = (request.POST.get(f'componente_{p.numero}') or '').strip().upper()
                p.componente = comp if comp in validos else ''
                bruto = (request.POST.get(f'puntos_{p.numero}') or '').replace(',', '.')
                try:
                    p.puntos = Decimal(bruto) if bruto else Decimal('1.00')
                except InvalidOperation:
                    p.puntos = Decimal('1.00')
                p.parciales = _leer_parciales(request, p, letras_p)
                p.save()

            nueva = None
            if accion == 'nueva_clave':
                nueva = formas_mod.nueva_clave(examen)
                if nueva is None:
                    messages.warning(request, 'El examen ya tiene cuatro claves (A, B, C y D).')
            if accion == 'agregar':
                ancla = _agregar_pregunta(request, examen, preguntas)
            elif accion == 'quitar':
                ancla = _quitar_pregunta(request, examen, preguntas)

            if not examen.es_manual:
                # Con fórmula, cada pregunta vale lo mismo y el valor lo pone el
                # sistema: lo que se haya escrito en la casilla no cuenta.
                examen.preguntas.update(puntos=examen.puntos_automaticos())
            _avisar_formas_ajustadas(request, examen)
            calif.calificar_examen(examen)

        if nueva is not None:
            messages.success(request, f'Clave A guardada. Ahora marque la clave de la forma '
                                      f'{nueva.letra}.')
            return redirect('puntoexacto:clave_forma', examen_id=examen.id, letra=nueva.letra)
        if not accion:
            messages.success(request, 'Clave guardada y notas recalculadas.')
        destino = redirect('puntoexacto:clave', examen_id=examen.id)
        if ancla:
            destino['Location'] += f'#{ancla}'
        return destino

    return render(request, 'puntoexacto/clave.html', {
        'examen': examen, 'preguntas': preguntas,
        'letras_todas': list(LETRAS),
        'componentes': _componentes_del_examen(examen),
        'bloques': list(bloques_del_examen.values()),
        'sin_bloque': examen.preguntas_sin_bloque(),
        'bloques_partidos': [b for b in bloques_del_examen.values() if not b.es_continuo()],
        'avisos': calif.revisar_configuracion(examen),
        'metodos': METODOS,
        'puntos_auto': examen.puntos_automaticos(),
        'max_preguntas': 150,
        'formas': _pestanas_de_claves(examen),
    })


def _pestanas_de_claves(examen):
    """[(letra, faltan por marcar)] de las formas B, C, D para las pestañas."""
    return [(f.letra, formas_mod.faltantes(f.orden)) for f in examen.formas.all()]


@login_required
def clave_forma(request, examen_id, letra):
    """La clave de la forma B (o C, D): solo la respuesta correcta de cada pregunta.

    Puntos, temas, componente y bloque son los de la pregunta de la A a la que
    corresponde; por defecto, la del mismo número. Si en la B las preguntas
    van en otro orden, se puede decir cuál es en la columna de la derecha.
    """
    examen = _examen_o_404(request, examen_id)
    forma = get_object_or_404(examen.formas, letra=(letra or '').upper())
    preguntas = list(examen.preguntas.select_related('bloque').order_by('numero'))
    por_numero = {p.numero: p for p in preguntas}

    if request.method == 'POST':
        accion = request.POST.get('accion') or ''
        if accion == 'borrar':
            leidas = examen.hojas.filter(forma=forma.letra).exclude(lectura={}).count()
            if leidas:
                messages.error(request, f'La forma {forma.letra} ya tiene {leidas} hoja(s) '
                                        f'calificada(s); no se puede borrar.')
                return redirect('puntoexacto:clave_forma', examen_id=examen.id, letra=forma.letra)
            with transaction.atomic():
                forma.delete()
                examen.hojas.filter(forma=forma.letra).update(forma='A')
            messages.success(request, f'Se borró la clave {forma.letra}.')
            return redirect('puntoexacto:clave', examen_id=examen.id)

        orden = [dict(f) for f in forma.orden]
        for k, en_hoja in enumerate(preguntas, start=1):
            if k > len(orden):
                break
            crudo = (request.POST.get(f'a_{k}') or '').strip()
            numero = int(crudo) if crudo.isdigit() and int(crudo) in por_numero else None
            correcta = (request.POST.get(f'correcta_{k}') or '').strip().upper()[:1]
            orden[k - 1] = formas_mod.marcar_clave(orden, preguntas, k, correcta, numero)
        errores = formas_mod.problemas(orden, preguntas)
        if errores:
            for e in errores:
                messages.error(request, e)
        else:
            with transaction.atomic():
                forma.orden = orden
                forma.save(update_fields=['orden'])
                n = formas_mod.retraducir(forma, examen)
            faltan = formas_mod.faltantes(orden)
            texto = f'Clave {forma.letra} guardada.'
            if n:
                texto += f' Se recalificaron {n} hoja(s) de esa forma.'
            if faltan:
                messages.warning(request, texto + f' Faltan {faltan} respuesta(s) por marcar.')
            else:
                messages.success(request, texto)
            if accion == 'nueva_clave':
                nueva = formas_mod.nueva_clave(examen)
                if nueva is not None:
                    return redirect('puntoexacto:clave_forma', examen_id=examen.id,
                                    letra=nueva.letra)
        return redirect('puntoexacto:clave_forma', examen_id=examen.id, letra=forma.letra)

    filas = []
    for c in formas_mod.clave_de(forma.orden, preguntas):
        k = c['posicion']
        en_hoja = preguntas[k - 1]
        g = formas_mod.grupo(en_hoja)
        filas.append({
            'k': k, 'c': c,
            'opciones': list(zip(en_hoja.letras(), en_hoja.lista_rotulos())),
            'candidatas': [q.numero for q in preguntas if formas_mod.grupo(q) == g],
            'cambiada': c['pregunta'] is not None and c['pregunta'].numero != k,
        })
    return render(request, 'puntoexacto/clave_forma.html', {
        'examen': examen, 'forma': forma, 'filas': filas,
        'formas': _pestanas_de_claves(examen),
        'faltan': formas_mod.faltantes(forma.orden),
        'alguna_cambiada': any(f['cambiada'] for f in filas),
        'puede_nueva': formas_mod.siguiente_letra(examen) is not None,
    })


def _agregar_pregunta(request, examen, preguntas):
    """Agrega al final las preguntas que pida el docente (casilla «cuántas»), copiando la forma
    de la última.

    Copia opciones, etiquetas, bloque y componente porque casi siempre las que
    siguen son del mismo tipo: si la 20 era Verdadero/Falso, la 21 también.
    No copia la respuesta correcta ni lo que evalúa.
    """
    disponibles = 150 - examen.numero_preguntas
    if disponibles <= 0:
        messages.warning(request, 'El examen ya tiene 150 preguntas, que es el máximo.')
        return ''
    try:
        cantidad = int(request.POST.get('cantidad_agregar') or 1)
    except ValueError:
        cantidad = 1
    cantidad = max(1, min(cantidad, disponibles))
    ultima = preguntas[-1] if preguntas else None
    primera = examen.numero_preguntas + 1
    Pregunta.objects.bulk_create([Pregunta(
        examen=examen, numero=n,
        numero_opciones=ultima.numero_opciones if ultima else None,
        rotulos=ultima.rotulos if ultima else '',
        bloque=ultima.bloque if ultima else None,
        componente=ultima.componente if ultima else '',
        puntos=ultima.puntos if ultima else Decimal('1.00')) for n in range(primera, primera + cantidad)])
    examen.numero_preguntas += cantidad
    examen.save(update_fields=['numero_preguntas'])
    if cantidad == 1:
        messages.success(request, f'Se agregó la pregunta {primera}. Márquele la respuesta correcta.')
    else:
        messages.success(request, f'Se agregaron {cantidad} preguntas (de la {primera} a la '
                                  f'{examen.numero_preguntas}). Márqueles la respuesta correcta.')
    tope = hojas_mod.capacidad(examen.hojas_por_pagina or 1, examen.opciones_maximas())
    if examen.numero_preguntas > tope:
        messages.warning(
            request, f'Con {examen.hojas_por_pagina or 1} hoja(s) por página caben {tope} '
                     f'preguntas y ya van {examen.numero_preguntas}. Al imprimir escoja '
                     f'menos hojas por página.')
    if examen.hojas.filter(respuestas__isnull=False).exists():
        messages.warning(request, 'Este examen ya tiene hojas impresas o calificadas: la '
                                  'pregunta nueva no está en esas hojas. Vuelva a imprimirlas.')
    return f'p{primera}'


def _quitar_pregunta(request, examen, preguntas):
    """Elimina la última pregunta, con sus respuestas.

    Solo la última, para no renumerar: si se borrara la 7, la 8 pasaría a ser
    la 7 y todas las hojas ya impresas quedarían corridas.
    """
    if len(preguntas) <= 1:
        messages.warning(request, 'El examen tiene que tener al menos una pregunta.')
        return ''
    ultima = preguntas[-1]
    ultima.delete()
    examen.numero_preguntas = len(preguntas) - 1
    examen.save(update_fields=['numero_preguntas'])
    messages.success(request, f'Se eliminó la pregunta {ultima.numero}.')
    return f'p{examen.numero_preguntas}'


def _leer_parciales(request, pregunta, letras):
    """Lee los créditos parciales: '0.5' por cada opción que no sea la correcta."""
    salida = {}
    for letra in letras:
        if letra == pregunta.correcta:
            continue
        bruto = (request.POST.get(f'parcial_{pregunta.numero}_{letra}') or '').replace(',', '.')
        if not bruto:
            continue
        try:
            valor = Decimal(bruto)
        except InvalidOperation:
            continue
        if Decimal('0') < valor < Decimal('1'):
            salida[letra] = str(valor)
    # «Otra correcta»: vale lo mismo que la correcta (100 %).
    for letra in request.POST.getlist(f'tambien_{pregunta.numero}'):
        if letra in letras and letra != pregunta.correcta:
            salida[letra] = '1'
    return salida


# ---------------------------------------------------------------------------
# Hojas: generarlas e imprimirlas
# ---------------------------------------------------------------------------

@login_required
def hojas(request, examen_id):
    examen = _examen_o_404(request, examen_id)
    cursos = Curso.objects.filter(colegio=request.colegio).order_by('orden', 'nombre')
    cuenta = _cuenta_de(request)
    grupos = list(cuenta.grupos.filter(activo=True).order_by('nombre')) if cuenta is not None else []

    if request.method == 'POST':
        sueltas = int(request.POST.get('sueltas') or 0)
        if cuenta is not None:
            creadas = _crear_hojas_grupos(examen, cuenta, request.POST.getlist('grupo_ids'), sueltas)
        else:
            creadas = _crear_hojas(examen, request.POST.getlist('curso_ids'), sueltas)
        messages.success(request, f'Se prepararon {creadas} hoja(s).')
        return redirect('puntoexacto:hojas', examen_id=examen.id)

    from .hojas import sugerir_por_pagina, capacidad, REPARTO
    opciones_tope = examen.opciones_maximas()
    sugerido = sugerir_por_pagina(examen.numero_preguntas, opciones_tope)

    # Qué repartos aguantan este examen. Los que no, salen en la lista pero
    # desactivados y con el motivo: es más útil que esconderlos y que el
    # docente se pregunte por qué no está el de 8.
    repartos = []
    for n in sorted(REPARTO):
        tope = capacidad(n, opciones_tope)
        repartos.append({
            'n': n, 'tope': tope,
            'cabe': examen.numero_preguntas <= tope,
            'actual': n == (examen.hojas_por_pagina or 1),
            'sugerido': n == sugerido,
        })

    return render(request, 'puntoexacto/hojas.html', {
        'examen': examen, 'cursos': cursos, 'grupos': grupos, 'es_salon': cuenta is not None,
        'hojas': examen.hojas.select_related('estudiante__user').all(),
        'bloques': examen.secciones(),
        'repartos': repartos,
        'sugerido': sugerido,
        'sugerir': sugerido > (examen.hojas_por_pagina or 1) and not examen.secciones(),
        'con_formas': examen.formas.exists(),
    })


def _crear_hojas_grupos(examen, cuenta, grupo_ids, sueltas=0):
    """Plan individual: una hoja por integrante de los grupos escogidos (y las sueltas)."""
    from salon_digital.models import Integrante
    grupos = list(cuenta.grupos.filter(id__in=[g for g in grupo_ids if str(g).isdigit()]))
    creadas = 0
    with transaction.atomic():
        if grupos and examen.grupo_id is None:
            examen.grupo = grupos[0]
            examen.save(update_fields=['grupo'])
        ya = set(examen.hojas.filter(integrante__isnull=False).values_list('integrante_id', flat=True))
        integrantes = [i for i in Integrante.objects.filter(grupo__in=grupos, activo=True)
                       .order_by('apellidos', 'nombres') if i.id not in ya]
        siguiente = examen.hojas.count() + 1
        for i in integrantes + [None] * sueltas:
            Hoja.objects.create(examen=examen, integrante=i, nombre_libre=i.completo[:160] if i else '',
                                identificador=f'PE-{examen.id:05d}-{siguiente:04d}')
            siguiente += 1
            creadas += 1
    return creadas


def _crear_hojas(examen, curso_ids, sueltas=0):
    """Una hoja por estudiante, más las sueltas para quien no esté en lista."""
    creadas = 0
    with transaction.atomic():
        if curso_ids:
            examen.cursos.set(Curso.objects.filter(id__in=curso_ids,
                                                   colegio=examen.colegio))
        estudiantes = Estudiante.objects.filter(
            curso__id__in=curso_ids, colegio=examen.colegio, is_active=True
        ).select_related('user')
        ya = set(examen.hojas.filter(estudiante__isnull=False)
                 .values_list('estudiante_id', flat=True))
        nuevos = [est for est in estudiantes if est.id not in ya] + [None] * sueltas
        siguiente = examen.hojas.count() + 1
        # La forma no se decide aquí: si el examen tiene varias claves, el
        # estudiante la marca en su hoja y se sabe al leerla.
        for est in nuevos:
            Hoja.objects.create(examen=examen, estudiante=est,
                                identificador=f'PE-{examen.id:05d}-{siguiente:04d}')
            siguiente += 1
            creadas += 1
    return creadas


@login_required
def imprimir(request, examen_id):
    examen = _examen_o_404(request, examen_id)
    # Agrupadas por curso (y luego por apellido): en una prueba censal salen
    # en el orden en que se reparten, salón por salón.
    lista_hojas = list(examen.hojas.select_related('estudiante__user', 'estudiante__curso__sede')
                       .order_by('estudiante__curso__grado', 'estudiante__curso__nombre',
                                 'estudiante__user__last_name', 'estudiante__user__first_name',
                                 'nombre_libre', 'identificador'))
    if not lista_hojas:
        messages.error(request, 'Primero prepare las hojas de los estudiantes.')
        return redirect('puntoexacto:hojas', examen_id=examen.id)
    # El reparto se escoge al imprimir y no solo al crear el examen: el docente
    # decide cuánto papel gasta en el momento en que va a la impresora, que es
    # cuando sabe cuántas hojas tiene y si va a recortar.
    try:
        por_pagina = int(request.GET.get('por_pagina') or 0)
    except (TypeError, ValueError):
        por_pagina = 0
    if por_pagina not in hojas_mod.REPARTO:
        por_pagina = examen.hojas_por_pagina or 1

    try:
        pdf = generar_pdf(examen, lista_hojas, por_pagina=por_pagina)
    except ValueError as e:
        messages.error(request, str(e))
        return redirect('puntoexacto:hojas', examen_id=examen.id)
    # Lo que se imprime es lo que la cámara tiene que leer: el reparto queda
    # guardado en el examen. Antes se imprimía a 4 por página y el lector
    # seguía buscando las burbujas donde van en la hoja de 1 por página.
    if por_pagina != (examen.hojas_por_pagina or 1):
        examen.hojas_por_pagina = por_pagina
        examen.save(update_fields=['hojas_por_pagina'])

    respuesta = HttpResponse(pdf, content_type='application/pdf')
    respuesta['Content-Disposition'] = (
        f'inline; filename="hojas-{examen.id}-{por_pagina}porpagina.pdf"')
    return respuesta


# ---------------------------------------------------------------------------
# Digitar respuestas
# ---------------------------------------------------------------------------

def _hoja_digital(examen, preguntas):
    """La hoja de respuestas como está impresa (mismos bloques, columnas y burbujas), para marcar con el dedo.
    Sale del mismo mapa con que se imprime y se lee: en milímetros, con «y» hacia abajo para el SVG."""
    try:
        info = hojas_mod.mapa_de_examen(examen)
        geo = hojas_mod.geometria(examen.hojas_por_pagina or 1)
    except Exception:
        return None
    W, H, mapa, r = info['hoja_w_mm'], info['hoja_h_mm'], info['mapa'], info['radio_mm']
    burbujas, numeros = [], []
    for p in preguntas:
        primera = None
        for letra, rotulo in zip(p.letras(), p.lista_rotulos()):
            xy = mapa.get(f'{p.numero}{letra}')
            if not xy:
                continue
            x, y = xy[0], H - xy[1]
            primera = primera or (x, y)
            burbujas.append({'n': p.numero, 'l': letra, 'rot': rotulo, 'x': round(x, 2), 'y': round(y, 2)})
        if primera:
            numeros.append({'n': p.numero, 'x': round(primera[0] - r * 2.1, 2), 'y': round(primera[1], 2), 'anulada': p.anulada})
    formas = [{'l': k[1:], 'x': round(v[0], 2), 'y': round(H - v[1], 2)} for k, v in mapa.items() if k.startswith('F') and len(k) == 2]
    titulos = []
    for b in info.get('bloques') or []:
        if not b.get('nombre'):
            continue
        pts = [mapa[k] for k in mapa if k[:-1].isdigit() and b['desde'] <= int(k[:-1]) <= b['hasta']]
        if pts:
            titulos.append({'nombre': b['nombre'], 'desde': b['desde'], 'hasta': b['hasta'],
                            'x': round(min(x for x, _ in pts) - r * 3.2, 2), 'y': round(H - max(y for _, y in pts) - r * 2.6, 2)})
    mk = geo['marca_mm']
    marcas = [{'x': round(x - mk / 2, 2), 'y': round(H - y - mk / 2, 2), 'l': mk} for x, y in geo['marcas_mm']]
    return {'W': W, 'H': H, 'r': r, 'burbujas': burbujas, 'numeros': numeros, 'formas': formas,
            'titulos': titulos, 'marcas': marcas, 'letra': round(r * 1.15, 2), 'letra_num': round(r * 1.25, 2)}


@login_required
def digitar(request, examen_id, hoja_id):
    examen = _examen_o_404(request, examen_id)
    hoja = get_object_or_404(examen.hojas, id=hoja_id)
    preguntas = list(examen.preguntas.order_by('numero'))
    # Desde dónde se abrió (la lista de hojas o los resultados): ahí se vuelve
    desde = 'resultados' if (request.POST.get('desde') or request.GET.get('desde')) == 'resultados' else ''
    volver = (lambda: redirect('puntoexacto:resultados', examen_id=examen.id)) if desde else (lambda: redirect('puntoexacto:hojas', examen_id=examen.id))

    if request.method == 'POST':
        if request.POST.get('ausente') == 'on':
            hoja.estado = 'ausente'
            hoja.nota = None
            hoja.save(update_fields=['estado', 'nota', 'actualizada'])
            messages.success(request, f'{hoja.nombre} quedó marcado como que no presentó.')
            return volver()
        forma = (request.POST.get('forma') or hoja.forma).strip().upper()[:1]
        if forma in formas_mod.letras_del_examen(examen) and forma != hoja.forma:
            hoja.forma = forma
            hoja.save(update_fields=['forma'])
        with transaction.atomic():
            # Se guarda lo que dice la hoja impresa; formas_mod lo traduce a la
            # forma A, que es contra la que se califica.
            lectura = {str(p.numero): request.POST.get(f'p_{p.numero}') or ''
                       for p in preguntas}
            formas_mod.guardar_lectura(hoja, lectura, preguntas)
            hoja.calificar_en_blanco = request.POST.get('en_blanco') == 'on'
            if hoja.estado == 'ausente':
                hoja.estado = 'pendiente'
            hoja.save(update_fields=['estado', 'calificar_en_blanco'])
            r = calif.calificar_hoja(hoja)
        if r.get('ausente'):
            messages.info(request, f'{hoja.nombre}: la hoja no tiene nada marcado y quedó como «No presentó». '
                                   'Si sí la presentó en blanco, marque «Calificar aunque esté en blanco».')
        else:
            messages.success(request, f'Respuestas de {hoja.nombre} guardadas.')
        siguiente = examen.hojas.filter(estado='pendiente').exclude(id=hoja.id).first()
        if siguiente and request.POST.get('seguir') == 'on':
            r = redirect('puntoexacto:digitar', examen_id=examen.id, hoja_id=siguiente.id)
            if desde:
                r['Location'] += '?desde=resultados'
            return r
        return volver()

    # Las preguntas se muestran como están en la hoja del estudiante: si le
    # tocó la forma B, la 1 es la 1 de su hoja aunque sea la 7 de la A.
    marcadas = formas_mod.lectura_de(hoja, preguntas)
    filas = [{'pregunta': p, 'marcada': marcadas.get(str(p.numero), ''),
              # (letra interna, lo que se ve): se guarda la letra, se muestra V/F.
              'opciones': list(zip(p.letras(), p.lista_rotulos()))}
             for p in preguntas]
    return render(request, 'puntoexacto/digitar.html', {
        'examen': examen, 'hoja': hoja, 'filas': filas, 'hoja_digital': _hoja_digital(examen, preguntas), 'desde': desde,
        'con_formas': examen.formas.exists(),
        'letras_forma': formas_mod.letras_del_examen(examen),
    })


# ---------------------------------------------------------------------------
# Resultados
# ---------------------------------------------------------------------------

def _clave_informe(h):
    from .informes import _clave_persona
    return _clave_persona(h)


@login_required
def resultados(request, examen_id):
    examen = _examen_o_404(request, examen_id)
    datos = analisis_mod.analizar(examen)
    lista_hojas = list(examen.hojas.select_related('estudiante__user').prefetch_related('respuestas'))
    controles = list(examen.preguntas.filter(es_control=True).order_by('numero'))
    for h in lista_hojas:
        h.control = calif.control_de_hoja(h, controles) if h.estado in ('calificada', 'revisar') else None
        h.clave_informe = _clave_informe(h) if h.estado in ('calificada', 'revisar') else None
    from .views_informes import grupos_de
    grados, cursos = grupos_de([h for h in lista_hojas if h.estado in ('calificada', 'revisar')])
    # Los dos resúmenes: por nota (escala de valoración) y estilo ICFES. La página muestra el del tipo de informe escogido.
    resumen_nota = resumen_icfes = None
    if any(h.estado in ('calificada', 'revisar') for h in lista_hojas):
        from . import informes as INF
        from . import informes_nota as INFN
        try:
            resumen_nota = INFN.construir(examen)
        except Exception:
            resumen_nota = None
        try:
            resumen_icfes = INF.construir([examen])
        except Exception:
            resumen_icfes = None
    # Quién NO entra a los informes y por qué: así se ve de una vez si falta alguien (hoja en blanco, sin guardar…)
    fuera_informes = {'ausente': [h for h in lista_hojas if h.estado == 'ausente'],
                      'pendiente': [h for h in lista_hojas if h.estado not in ('calificada', 'revisar', 'ausente')]}
    from . import informes as INF_
    cursos_sin_grado = sorted({INF_.curso_de(h) for h in lista_hojas if h.estado in ('calificada', 'revisar')
                               and not INF_.grado_de(h).startswith('Grado ')})
    return render(request, 'puntoexacto/resultados.html', {
        'fuera_informes': fuera_informes, 'cursos_sin_grado': cursos_sin_grado,
        'n_en_informes': sum(1 for h in lista_hojas if h.estado in ('calificada', 'revisar')),
        'resumen_nota': resumen_nota, 'resumen_icfes': resumen_icfes,
        'grados': grados, 'cursos': cursos,
        'examen': examen, 'analisis': datos, 'hojas': lista_hojas,
        'controles': controles,
        'marcados_r': [h for h in lista_hojas if h.control and h.control['r']],
        'avisos': calif.revisar_configuracion(examen),
        'recortadas': [h for h in lista_hojas if h.nota_recortada],
        'resumen_bloques': _resumen_bloques(examen),
        'puede_censales': puede_censales(request),
    })


def _resumen_bloques(examen):
    """Promedio del curso en cada bloque, para la pantalla de resultados.

    Es el número que de verdad interesa de una censal: no cuánto sacó cada
    estudiante, sino en qué área está parado el grupo.
    """
    bloques = list(examen.bloques.all())
    if not bloques:
        return []
    from notas.boletin.ponderacion import nota_aprobacion
    minima = nota_aprobacion(examen.colegio)
    hojas_ok = list(examen.hojas.filter(estado='calificada').prefetch_related('respuestas'))
    preguntas = list(examen.preguntas.filter(anulada=False, es_control=False))
    acumulado = {b.id: [] for b in bloques}
    for h in hojas_ok:
        for bid, d in calif.notas_por_bloque(examen, h, preguntas).items():
            if bid in acumulado:
                acumulado[bid].append(d)

    salida = []
    for b in bloques:
        ds = acumulado[b.id]
        n = len(ds)
        promedio = sum((d['nota'] for d in ds), Decimal('0')) / n if n else None
        aciertos = sum(d['correctas'] for d in ds)
        posibles = sum(d['total'] for d in ds)
        salida.append({
            'bloque': b, 'hojas': n,
            'promedio': promedio.quantize(Decimal('0.01')) if promedio is not None else None,
            'acierto': round(100 * aciertos / posibles, 1) if posibles else None,
            'aprobados': sum(1 for d in ds if d['nota'] >= minima) if n else None,
        })
    return salida


@login_required
def exportar(request, examen_id):
    """Una fila por estudiante, con su respuesta en cada pregunta."""
    import openpyxl
    examen = _examen_o_404(request, examen_id)
    preguntas = list(examen.preguntas.order_by('numero'))

    libro = openpyxl.Workbook()
    hoja_x = libro.active
    hoja_x.title = 'Resultados'
    con_formas = examen.formas.exists()
    encabezado = ['Estudiante', 'Documento', 'Estado', 'Nota'] + (['Forma'] if con_formas else [])
    # Las respuestas van siempre en la numeración de la forma A.
    encabezado += [f'P{p.numero}' for p in preguntas]
    controles = [p for p in preguntas if p.es_control]
    encabezado += ['Correctas', 'Incorrectas', 'En blanco']
    if controles:
        encabezado += ['Control de lectura', 'Marca R']
    hoja_x.append(encabezado)

    for h in examen.hojas.select_related('estudiante__user').prefetch_related('respuestas'):
        marcadas = {r.pregunta_id: r.marcada for r in h.respuestas.all()}
        buenas = sum(1 for p in preguntas
                     if p.acierta(marcadas.get(p.id)))
        blancas = sum(1 for p in preguntas if not marcadas.get(p.id))
        fila = [h.nombre, h.documento, h.get_estado_display(),
                float(h.nota) if h.nota is not None else '']
        if con_formas:
            fila.append(h.forma)
        fila += [marcadas.get(p.id, '') for p in preguntas]
        fila += [buenas, len(preguntas) - buenas - blancas, blancas]
        if controles:
            ctl = calif.control_de_hoja(h, controles) if h.estado in ('calificada', 'revisar') else None
            fila += [f"{ctl['aciertos']}/{ctl['total']}" if ctl else '', 'R' if ctl and ctl['r'] else '']
        hoja_x.append(fila)

    respuesta = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    respuesta['Content-Disposition'] = f'attachment; filename="examen-{examen.id}.xlsx"'
    libro.save(respuesta)
    return respuesta


@login_required
def llevar_a_planilla(request, examen_id):
    """Agrega el examen como una columna más en la planilla de notas.

    CÓMO FUNCIONA, que es lo que lo hace seguro:
    La planilla carga sus columnas desde NotaDetallada (ingreso_notas_views,
    donde arma data['notas'][key] con las notas detalladas de cada componente).
    Así que escribir una NotaDetallada hace aparecer la columna la próxima vez
    que el docente abra la planilla, y al guardar se reconstruye desde el
    formulario, donde la columna ya está. Se conserva.

    Lo que NO se toca es PROM_PERIODO: esa la calcula la planilla con los pesos
    de SER, SABER y HACER cuando el docente guarda. Hasta que lo haga, la
    definitiva del periodo sigue mostrando el valor anterior, y así se le avisa.
    """
    from notas.models.academicos import Calificacion, NotaDetallada

    examen = _examen_o_404(request, examen_id)
    if not examen.asignacion_id or not examen.periodo_id:
        messages.error(request, 'El examen necesita asignatura y periodo para pasar '
                                'notas a la planilla.')
        return redirect('puntoexacto:resultados', examen_id=examen.id)

    hojas_ok = list(examen.hojas.filter(estado='calificada', estudiante__isnull=False)
                    .select_related('estudiante__user').prefetch_related('respuestas')
                    .order_by('estudiante__user__last_name', 'estudiante__user__first_name'))
    preguntas = list(examen.preguntas.filter(anulada=False, es_control=False))
    componentes = examen.componentes_usados()

    if request.method == 'POST':
        if not examen.periodo.esta_activo:
            messages.error(request, f'El periodo {examen.periodo} tiene el ingreso de notas '
                                    f'cerrado. Pida al administrador que lo abra.')
            return redirect('puntoexacto:planilla', examen_id=examen.id)

        etiqueta = (request.POST.get('etiqueta') or examen.titulo)[:100]
        creadas = 0
        with transaction.atomic():
            for h in hojas_ok:
                reparto = calif.notas_por_componente(examen, h, preguntas)
                for componente, datos in reparto.items():
                    cal, _ = Calificacion.objects.get_or_create(
                        colegio=examen.colegio, estudiante=h.estudiante,
                        materia=examen.asignacion.materia, periodo=examen.periodo,
                        tipo_nota=componente,
                        defaults={'valor_nota': Decimal('0.00'),
                                  'docente': examen.asignacion.docente})
                    # Si ya se había pasado este examen, se reemplaza su columna
                    # en vez de duplicarla.
                    NotaDetallada.objects.filter(
                        calificacion_promedio=cal, descripcion=etiqueta).delete()
                    NotaDetallada.objects.create(
                        colegio=examen.colegio, calificacion_promedio=cal,
                        descripcion=etiqueta, valor_nota=datos['nota'])
                    _recalcular_componente(cal, examen.asignacion)
                    creadas += 1
                h.enviada_a_planilla = True
                h.save(update_fields=['enviada_a_planilla'])

        messages.success(
            request,
            f'Se agregó la columna «{etiqueta}» con {creadas} nota(s). '
            f'Abra la planilla, revísela y guárdela para que el promedio del '
            f'periodo se actualice.')
        return redirect('puntoexacto:planilla', examen_id=examen.id)

    filas_previas = []
    for h in hojas_ok:
        reparto = calif.notas_por_componente(examen, h, preguntas)
        filas_previas.append({
            'hoja': h,
            'notas': [{'componente': c, 'nombre': examen.nombre_componente(c),
                       'nota': reparto.get(c, {}).get('nota')} for c in componentes],
        })

    return render(request, 'puntoexacto/planilla.html', {
        'examen': examen, 'filas': filas_previas,
        'componentes': [{'codigo': c, 'nombre': examen.nombre_componente(c),
                         'preguntas': sorted(
                             p.numero for p in preguntas
                             if (p.componente or examen.componente) == c)}
                        for c in componentes],
        'ausentes': examen.hojas.filter(estado='ausente'),
        'pendientes': examen.hojas.filter(estado__in=['pendiente', 'revisar']),
        'periodo_cerrado': not examen.periodo.esta_activo,
    })


def _componentes_del_examen(examen):
    """[(código, nombre)] que el docente puede elegir: los del colegio (y el del
    examen, si es uno que el colegio ya quitó)."""
    from notas.componentes import codigos as codigos_colegio
    lista = codigos_colegio(examen.colegio) if examen.colegio_id else ['SER', 'SABER', 'HACER']
    if examen.componente and examen.componente not in lista:
        lista = lista + [examen.componente]
    return [(c, examen.nombre_componente(c)) for c in lista]


def _recalcular_componente(calificacion, asignacion=None):
    """Deja el promedio del componente como lo dejaría la planilla.

    Misma cuenta que la planilla (notas/planillas/columnas.promedio_notas): media
    simple de sus notas detalladas, o por nodos si el docente partió el componente,
    a dos decimales. Si no coincidiera, el docente vería un número aquí y otro allá.
    """
    from notas.planillas.columnas import promedio_notas

    notas = [(n.descripcion, n.valor_nota) for n in calificacion.notas_detalladas.all()]
    if asignacion is not None:
        promedio = promedio_notas(asignacion, calificacion.periodo, calificacion.tipo_nota, notas,
                                  calificacion.estudiante_id)
    else:
        promedio = (sum(v for _, v in notas) / len(notas)) if notas else Decimal('0')
    calificacion.valor_nota = Decimal(promedio).quantize(Decimal('0.01'), ROUND_HALF_UP)
    calificacion.save(update_fields=['valor_nota'])


@login_required
def bloques(request, examen_id):
    """Arma la hoja por áreas: Lenguaje 1-15, Matemáticas 16-35, etc.

    Se piden rangos de preguntas y no se marca pregunta por pregunta, porque un
    censal de 60 son 60 menús desplegables y nadie hace eso dos veces. La
    asignación fina, si hace falta corregir una sola, queda en la pantalla de
    la clave.
    """
    examen = _examen_o_404(request, examen_id)
    if not puede_censales(request):
        return HttpResponseForbidden(
            'Las pruebas por bloques las arma el director de grado o un '
            'administrador del colegio.')

    materias = Materia.objects.filter(colegio=request.colegio).order_by('nombre')

    if request.method == 'POST':
        if request.POST.get('accion') == 'borrar':
            Bloque.objects.filter(examen=examen,
                                  id=request.POST.get('bloque_id')).delete()
            messages.success(request, 'Bloque eliminado. Sus preguntas quedaron sin área.')
            _avisar_formas_ajustadas(request, examen)
            return redirect('puntoexacto:bloques', examen_id=examen.id)

        errores = []
        with transaction.atomic():
            for b in examen.bloques.all():
                b.nombre = (request.POST.get(f'nombre_{b.id}') or b.nombre).strip()[:60]
                mid = (request.POST.get(f'materia_{b.id}') or '').strip()
                b.materia_id = int(mid) if mid.isdigit() else None
                op = (request.POST.get(f'opciones_{b.id}') or '').strip()
                b.numero_opciones = int(op) if op.isdigit() and 2 <= int(op) <= 10 else None
                b.orden = int(request.POST.get(f'orden_{b.id}') or b.orden)
                b.peso = _leer_peso(request.POST.get(f'peso_{b.id}'))
                b.save()
                desde = request.POST.get(f'desde_{b.id}') or ''
                hasta = request.POST.get(f'hasta_{b.id}') or ''
                if desde.isdigit() and hasta.isdigit():
                    d, h = int(desde), int(hasta)
                    if d > h:
                        errores.append(f'{b.nombre}: el rango {d}–{h} está al revés.')
                    else:
                        examen.preguntas.filter(numero__gte=d, numero__lte=h).update(bloque=b)

            nuevo = (request.POST.get('nuevo_nombre') or '').strip()
            if nuevo:
                mid = (request.POST.get('nuevo_materia') or '').strip()
                op = (request.POST.get('nuevo_opciones') or '').strip()
                b = Bloque.objects.create(
                    examen=examen, nombre=nuevo[:60],
                    materia_id=int(mid) if mid.isdigit() else None,
                    numero_opciones=int(op) if op.isdigit() and 2 <= int(op) <= 10 else None,
                    peso=_leer_peso(request.POST.get('nuevo_peso')),
                    orden=(examen.bloques.count() + 1))
                d = request.POST.get('nuevo_desde') or ''
                h = request.POST.get('nuevo_hasta') or ''
                if d.isdigit() and h.isdigit() and int(d) <= int(h):
                    examen.preguntas.filter(numero__gte=int(d),
                                            numero__lte=int(h)).update(bloque=b)

            # Las notas dependen de los bloques y sus pesos: se recalculan.
            _avisar_formas_ajustadas(request, examen)
            calif.calificar_examen(examen)

        for e in errores:
            messages.warning(request, e)
        if not errores:
            messages.success(request, 'Bloques guardados y notas recalculadas.')
        return redirect('puntoexacto:bloques', examen_id=examen.id)

    vigentes = list(examen.preguntas.filter(anulada=False, es_control=False))
    pesos, avisos_pesos = calif.pesos_de_bloques(examen, vigentes)
    filas = []
    for b in examen.bloques.all():
        d, h = b.rango()
        efectivo = pesos.get(b.id)
        filas.append({'b': b, 'desde': d, 'hasta': h,
                      'n': b.preguntas.count(), 'continuo': b.es_continuo(),
                      'peso_efectivo': (efectivo * 100).quantize(Decimal('0.1'))
                      if efectivo is not None else None})
    # Lo que necesita la pantalla para recalcular en vivo, sin guardar: cada
    # pregunta con sus puntos, sus opciones y el bloque en que está hoy.
    preguntas_js = [{'n': p.numero, 'pts': float(p.puntos), 'anulada': p.anulada or p.es_control,
                     'op': p.numero_opciones, 'b': p.bloque_id}
                    for p in examen.preguntas.order_by('numero')]
    return render(request, 'puntoexacto/bloques.html', {
        'examen': examen, 'materias': materias, 'filas': filas,
        'sin_bloque': examen.preguntas_sin_bloque(),
        'rango_opciones': range(2, 11),
        'peso_sin_bloque': ((pesos[None] * 100).quantize(Decimal('0.1'))
                            if None in pesos else None),
        'avisos_pesos': avisos_pesos,
        'preguntas_json': preguntas_js,
    })


def _leer_peso(crudo):
    """Un porcentaje entre 0 y 100, o None si viene vacío o no es número."""
    crudo = (crudo or '').strip().replace(',', '.').rstrip('%')
    if not crudo:
        return None
    try:
        valor = Decimal(crudo)
    except InvalidOperation:
        return None
    if valor < 0 or valor > 100:
        return None
    return valor.quantize(Decimal('0.01'))


@login_required
@xframe_options_sameorigin
def vista_previa_bloques(request, examen_id):
    """La hoja de un examen por bloques, con lo que hay escrito en la pantalla.

    Recibe en ?bloques= la lista de filas tal como están en el formulario, sin
    guardar: [{"clave": "12", "nombre": "Lenguaje", "orden": 1, "desde": 1,
    "hasta": 15, "opciones": 4}, ...]. Reparte las preguntas igual que lo haría
    el botón Guardar y dibuja con el mismo generador que imprime de verdad.
    Sin ?bloques= dibuja lo que ya está guardado. No guarda nada.
    """
    import io
    import json

    examen = _examen_o_404(request, examen_id)
    preguntas = list(examen.preguntas.order_by('numero'))
    asignada = {p.numero: (str(p.bloque_id) if p.bloque_id else None) for p in preguntas}

    filas = []
    crudo = request.GET.get('bloques')
    if crudo:
        try:
            filas = json.loads(crudo)
        except (ValueError, TypeError):
            filas = []
        if not isinstance(filas, list):
            filas = []
    if not filas:
        filas = [{'clave': str(b.id), 'nombre': b.nombre, 'orden': b.orden,
                  'opciones': b.numero_opciones} for b in examen.bloques.all()]

    def entero(valor, defecto=None):
        try:
            return int(valor)
        except (TypeError, ValueError):
            return defecto

    limpias = []
    for i, f in enumerate(filas):
        if not isinstance(f, dict):
            continue
        clave = str(f.get('clave') or f'nuevo{i}')
        nombre = (str(f.get('nombre') or '').strip() or 'Bloque')[:60]
        op = entero(f.get('opciones'))
        limpias.append({'clave': clave, 'nombre': nombre,
                        'orden': entero(f.get('orden'), 99),
                        'opciones': op if op and 2 <= op <= 10 else None,
                        'desde': entero(f.get('desde')), 'hasta': entero(f.get('hasta'))})
        d, h = limpias[-1]['desde'], limpias[-1]['hasta']
        if d and h and d <= h:
            for n in range(d, h + 1):
                if n in asignada:
                    asignada[n] = clave

    secciones = []
    for f in sorted(limpias, key=lambda x: x['orden']):
        suyas = [p for p in preguntas if asignada.get(p.numero) == f['clave']]
        if not suyas:
            continue
        base = f['opciones'] or examen.numero_opciones
        op_preg = [p.numero_opciones or base for p in suyas]
        rot_preg = []
        for p, o in zip(suyas, op_preg):
            propias = limpiar_rotulos(p.rotulos)
            rot_preg.append([propias[i] if i < len(propias) and propias[i] else LETRAS[i]
                             for i in range(o)])
        secciones.append({'nombre': f['nombre'], 'n': len(suyas),
                          'opciones': max([base] + op_preg), 'op_pregunta': op_preg,
                          'rot_pregunta': rot_preg})

    materia = curso = ''
    if examen.asignacion_id:
        materia = examen.asignacion.materia.nombre
        curso = examen.asignacion.curso.nombre
    datos = {
        'colegio': examen.colegio.nombre if examen.colegio_id else '',
        'materia': materia or 'Prueba por áreas', 'curso': curso or 'Curso',
        'periodo': str(examen.periodo) if examen.periodo_id else '',
        'titulo': examen.titulo,
        'estudiante': 'APELLIDOS Y NOMBRES DEL ESTUDIANTE', 'documento': '0000000000',
        'docente': '', 'fecha': '',
    }
    if not secciones:
        return _pdf_de_aviso('Todavía no hay ningún bloque con preguntas. Escriba un '
                             'nombre y el rango «Desde–Hasta» para ver la hoja.')
    try:
        por_pagina = examen.hojas_por_pagina or 1
        if por_pagina not in hojas_mod.REPARTO:
            por_pagina = 1
        buffer = io.BytesIO()
        hojas_mod.generar(buffer, [datos], opciones=max(x['opciones'] for x in secciones),
                          por_pagina=por_pagina, secciones=secciones,
                          identificadores=['PE-MUESTRA'], escudo=None)
    except ValueError as e:
        return _pdf_de_aviso(str(e))
    except Exception as e:
        return _pdf_de_aviso(f'{type(e).__name__}: {e}')

    respuesta = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    respuesta['Content-Disposition'] = 'inline; filename="vista-previa-bloques.pdf"'
    respuesta['Cache-Control'] = 'no-store'
    return respuesta


@login_required
def planilla_bloque(request, examen_id, bloque_id):
    """Lleva la nota de UN bloque a la planilla de su materia.

    Esto es lo que distingue una censal de un examen corriente: la nota de
    Matemáticas va a la planilla de Matemáticas y la de Lenguaje a la de
    Lenguaje, y cada una con el docente que de verdad dicta esa materia en el
    curso del estudiante. Por eso el bloque guarda una materia y no una
    asignación: la asignación se resuelve aquí, estudiante por estudiante.

    Nada de esto ocurre solo. La censal se califica y se analiza sin tocar
    ninguna planilla; este paso hay que pedirlo, bloque por bloque, y queda
    registrado en la columna que se crea.
    """
    from notas.models.academicos import AsignacionDocente, Calificacion, NotaDetallada

    examen = _examen_o_404(request, examen_id)
    bloque = get_object_or_404(Bloque, id=bloque_id, examen=examen)

    if not puede_censales(request):
        return HttpResponseForbidden(
            'Pasar notas de una prueba por bloques a la planilla lo hace el '
            'director de grado o un administrador del colegio.')
    if not bloque.materia_id:
        messages.error(request, f'El bloque «{bloque.nombre}» no tiene materia del '
                                f'colegio, así que no hay planilla a la cual llevarlo. '
                                f'Asígnele una materia en «Bloques».')
        return redirect('puntoexacto:resultados', examen_id=examen.id)
    if not examen.periodo_id:
        messages.error(request, 'El examen necesita un periodo para pasar notas.')
        return redirect('puntoexacto:resultados', examen_id=examen.id)

    hojas_ok = list(examen.hojas.filter(estado='calificada', estudiante__isnull=False)
                    .select_related('estudiante__user', 'estudiante__curso')
                    .prefetch_related('respuestas')
                    .order_by('estudiante__curso__nombre',
                              'estudiante__user__last_name',
                              'estudiante__user__first_name'))
    preguntas = list(examen.preguntas.filter(anulada=False, es_control=False, bloque=bloque))

    # Para cada curso presente, ¿quién dicta esta materia?
    asignaciones = {}
    for a in AsignacionDocente.objects.filter(colegio=examen.colegio,
                                              materia=bloque.materia).select_related('docente__user'):
        asignaciones[a.curso_id] = a

    filas, sin_asignacion = [], set()
    for h in hojas_ok:
        datos = calif.notas_por_bloque(examen, h, preguntas).get(bloque.id)
        if datos is None:
            continue
        curso = h.estudiante.curso
        asig = asignaciones.get(curso.id if curso else None)
        if asig is None and curso:
            sin_asignacion.add(curso.nombre)
        filas.append({'hoja': h, 'curso': curso, 'asignacion': asig,
                      'nota': datos['nota'], 'correctas': datos['correctas'],
                      'total': datos['total']})

    if request.method == 'POST':
        if not examen.periodo.esta_activo:
            messages.error(request, f'El periodo {examen.periodo} tiene el ingreso de '
                                    f'notas cerrado. Pida al administrador que lo abra.')
            return redirect('puntoexacto:planilla_bloque', examen_id=examen.id,
                            bloque_id=bloque.id)

        componente = (request.POST.get('componente') or examen.componente).strip().upper()
        if componente not in {c for c, _ in _componentes_del_examen(examen)}:
            componente = examen.componente
        etiqueta = (request.POST.get('etiqueta') or f'{examen.titulo} · {bloque.nombre}')[:100]
        creadas, saltadas = 0, 0
        with transaction.atomic():
            for f in filas:
                if f['asignacion'] is None:
                    saltadas += 1
                    continue
                cal, _ = Calificacion.objects.get_or_create(
                    colegio=examen.colegio, estudiante=f['hoja'].estudiante,
                    materia=bloque.materia, periodo=examen.periodo,
                    tipo_nota=componente,
                    defaults={'valor_nota': Decimal('0.00'),
                              'docente': f['asignacion'].docente})
                NotaDetallada.objects.filter(calificacion_promedio=cal,
                                             descripcion=etiqueta).delete()
                NotaDetallada.objects.create(
                    colegio=examen.colegio, calificacion_promedio=cal,
                    descripcion=etiqueta, valor_nota=f['nota'])
                _recalcular_componente(cal, f['asignacion'])
                creadas += 1

        messages.success(request, f'Se agregó la columna «{etiqueta}» con {creadas} '
                                  f'nota(s) en {bloque.materia.nombre}.')
        if saltadas:
            messages.warning(request, f'{saltadas} estudiante(s) quedaron por fuera: su '
                                      f'curso no tiene docente asignado en '
                                      f'{bloque.materia.nombre}.')
        return redirect('puntoexacto:resultados', examen_id=examen.id)

    return render(request, 'puntoexacto/planilla_bloque.html', {
        'examen': examen, 'bloque': bloque, 'filas': filas,
        'sin_asignacion': sorted(sin_asignacion),
        'componentes': _componentes_del_examen(examen),
        'etiqueta_sugerida': f'{examen.titulo} · {bloque.nombre}'[:100],
    })


@login_required
@personal_requerido
@xframe_options_sameorigin
def vista_previa(request):
    """Devuelve el PDF de UNA hoja de muestra con lo que hay en el formulario.

    El decorador xframe_options_sameorigin NO es decorativo. El proyecto tiene
    XFrameOptionsMiddleware activo y no define X_FRAME_OPTIONS, y desde Django
    3.0 ese valor por defecto es DENY: el navegador bloquea la página dentro de
    CUALQUIER marco, incluso uno de la misma página. Por eso la vista previa
    salía en blanco sin error visible. Esto lo permite solo para el mismo
    origen, sin tocar la configuración global del proyecto.

    No dibuja una maqueta en JavaScript: llama al mismo generador que imprime
    las hojas de verdad. Una vista previa hecha aparte se desincroniza del
    generador en la primera semana y entonces miente, que es peor que no tenerla.

    No guarda nada ni toca la base: solo lee parámetros y arma un PDF.
    """
    import json

    def entero(nombre, por_defecto, minimo, maximo):
        try:
            valor = int(request.GET.get(nombre, por_defecto))
        except (TypeError, ValueError):
            return por_defecto
        return max(minimo, min(maximo, valor))

    preguntas = entero('preguntas', 10, 1, 150)
    opciones = entero('opciones', 4, 2, 10)
    por_pagina = entero('por_pagina', 1, 1, 8)
    if por_pagina not in hojas_mod.REPARTO:
        por_pagina = 1

    por_pregunta = {}
    try:
        crudo = json.loads(request.GET.get('ops') or '{}')
        if isinstance(crudo, dict):
            for k, val in crudo.items():
                n, o = int(k), int(val)
                if 1 <= n <= preguntas and 2 <= o <= 10:
                    por_pregunta[n] = o
    except (ValueError, TypeError):
        por_pregunta = {}

    lista_op = [por_pregunta.get(n, opciones) for n in range(1, preguntas + 1)]
    seccion = {'nombre': None, 'n': preguntas,
               'opciones': max(lista_op), 'op_pregunta': lista_op}

    colegio = request.colegio.nombre if request.colegio else 'COLEGIO'
    docente = _docente_de(request)
    nombre_docente = ''
    if request.GET.get('docente') == '1' and docente:
        u = docente.user
        nombre_docente = (u.get_full_name() or u.username).strip()
    texto_fecha = (request.GET.get('fecha') or '') if request.GET.get('ver_fecha') == '1' else ''

    datos = {
        'colegio': colegio,
        'materia': request.GET.get('materia') or 'Asignatura',
        'curso': request.GET.get('curso') or 'Curso',
        'periodo': request.GET.get('periodo') or '',
        'titulo': (request.GET.get('titulo') or 'Examen sin nombre')[:160],
        'estudiante': 'APELLIDOS Y NOMBRES DEL ESTUDIANTE',
        'documento': '0000000000',
        'docente': nombre_docente, 'fecha': texto_fecha,
    }

    # El escudo va solo si lo piden. Leerlo puede significar bajarlo de
    # DigitalOcean Spaces, y una vista previa que se redibuja con cada tecla no
    # puede depender de una descarga remota: si el bucket tarda, el marco se
    # queda cargando y parece que la pantalla está rota.
    escudo = None
    if request.GET.get('escudo') == '1':
        escudo = hojas_mod._escudo_del_colegio(request.colegio)

    import io
    buffer = io.BytesIO()
    try:
        hojas_mod.generar(buffer, [datos], opciones=opciones, por_pagina=por_pagina,
                          secciones=[seccion], identificadores=['PE-MUESTRA'],
                          escudo=escudo)
    except ValueError as e:
        # No caben: se devuelve un PDF que lo dice, en vez de un error 500 que
        # deja el marco en blanco sin explicar nada.
        return _pdf_de_aviso(str(e))
    except Exception as e:
        # Cualquier otra falla al dibujar también se muestra dentro del marco.
        # Un 500 aquí deja la pantalla en blanco y sin pista de qué pasó.
        return _pdf_de_aviso(f'{type(e).__name__}: {e}')

    respuesta = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    respuesta['Content-Disposition'] = 'inline; filename="vista-previa.pdf"'
    respuesta['Cache-Control'] = 'no-store'
    return respuesta


def _pdf_de_aviso(mensaje):
    """Una página con el motivo por el que la hoja no se puede dibujar."""
    import io
    import textwrap
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas as rl_canvas

    buffer = io.BytesIO()
    c = rl_canvas.Canvas(buffer, pagesize=letter)
    ancho, alto = letter
    c.setFillColorRGB(.64, .09, .10)
    c.setFont('Helvetica-Bold', 14)
    c.drawString(20 * mm, alto - 30 * mm, 'Esta hoja no se puede imprimir así')
    c.setFillColorRGB(.2, .2, .2)
    c.setFont('Helvetica', 11)
    y = alto - 40 * mm
    for linea in textwrap.wrap(mensaje, 72):
        c.drawString(20 * mm, y, linea)
        y -= 6 * mm
    c.showPage(); c.save()
    respuesta = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    respuesta['Cache-Control'] = 'no-store'
    return respuesta


# ---------------------------------------------------------------------------
# Calificar con la cámara
# ---------------------------------------------------------------------------

@login_required
def escanear(request, examen_id):
    """Pantalla para tomar fotos de las hojas con el celular."""
    import json

    examen = _examen_o_404(request, examen_id)
    hojas_lista = list(examen.hojas.select_related('estudiante__user', 'estudiante__curso__sede')
                       .order_by('estudiante__curso__grado', 'estudiante__curso__nombre',
                                 'estudiante__user__last_name', 'identificador'))
    # La lista va al navegador para cuando el código de barras no se deje leer
    # y al docente le toque escoger al estudiante a mano.
    datos = [{'id': h.id, 'nombre': h.nombre, 'curso': _curso_y_sede(h),
              'calificada': h.estado == 'calificada'} for h in hojas_lista]
    # La cámara del navegador busca las cuatro marcas en vivo y necesita saber
    # dónde quedan en la hoja (y su tamaño) para dibujar los recuadros guía.
    # La cámara reconoce la hoja por sus proporciones; como pudo imprimirse con
    # otro reparto por página, recibe las de todos los que caben (primero el
    # del examen) y le dice al servidor cuál vio.
    ids = [h.identificador for h in hojas_lista]
    actual = examen.hojas_por_pagina or 1
    guia = []
    for pp in [actual] + [x for x in (1, 2, 4, 8) if x != actual]:
        if pp != actual and hojas_mod.capacidad(pp, examen.opciones_maximas()) < examen.numero_preguntas:
            continue
        geo = _geometria_de_examen(examen, ids, pp)
        guia.append(dict({k: geo[k] for k in ('ancho_mm', 'alto_mm', 'marca_mm', 'marcas_mm', 'barras_x_mm',
                                             'barras_grosor_mm', 'barras_y0_mm', 'barras_largo_max_mm', 'barras_ancho_pt')},
                          por_pagina=pp))
    return render(request, 'puntoexacto/escanear.html', {
        'examen': examen,
        'pendientes': sum(1 for h in hojas_lista if h.estado != 'calificada'),
        'total': len(hojas_lista),
        'hojas_json': json.dumps(datos, ensure_ascii=False),
        'geo_json': json.dumps(guia),
    })


def _curso_y_sede(hoja):
    """«601 · Sede Principal» del estudiante de la hoja, o '' si es una hoja suelta."""
    curso = hojas_mod.curso_de_hoja(hoja)
    if curso is None:
        return ''
    return curso.nombre + (' · ' + hojas_mod.nombre_sede(curso.sede.nombre) if curso.sede_id else '')


def _geometria_de_examen(examen, identificadores, por_pagina=None):
    # Todos los códigos tienen la misma forma (PE-00012-0007), así que el ancho
    # de las barras es el mismo; sin hojas todavía, se calcula con uno así.
    # Sin esto, un examen sin hojas no lograba leer ningún código (ni siquiera
    # para avisar que la hoja es de otro examen).
    return hojas_mod.geometria(por_pagina or examen.hojas_por_pagina or 1,
                               identificadores[0] if identificadores else f'PE-{examen.id:05d}-0001')


@login_required
def procesar_foto(request, examen_id):
    """Recibe una foto, la lee y devuelve lo que vio. NO guarda nada.

    La foto no se almacena: entra, se mide y se descarta. Son fotos de hojas de
    estudiantes y no hay ninguna razón para que se acumulen en el bucket del
    colegio; además, el repaso lo hace el navegador con la imagen que ya tiene
    en el teléfono, así que guardarla tampoco serviría de nada.
    """
    import json

    import numpy as np

    from . import lector as lector_mod

    examen = _examen_o_404(request, examen_id)
    if request.method == 'GET':
        # La cámara llama esto al abrirse: deja calculado el mapa de burbujas
        # de este examen en el servidor, para que la primera hoja no espere.
        hojas_mod.mapa_de_examen(examen)
        return JsonResponse({'ok': True})
    if request.method != 'POST' or 'foto' not in request.FILES:
        return JsonResponse({'ok': False, 'error': 'No llegó ninguna foto.'}, status=400)

    import time as _time
    t_inicio = _time.perf_counter()
    archivo = request.FILES['foto']
    if archivo.size > 25 * 1024 * 1024:
        return JsonResponse({'ok': False,
                             'error': 'La foto pesa demasiado. Baje la resolución '
                                      'de la cámara.'}, status=400)

    preguntas = list(examen.preguntas.order_by('numero'))
    opciones = {p.numero: p.opciones_efectivas() for p in preguntas}
    letras = lambda n: hojas_mod.LETRAS[:opciones.get(n, examen.numero_opciones)]
    identificadores = list(examen.hojas.values_list('identificador', flat=True))
    letras_forma = hojas_mod.letras_de_formas(examen)

    try:
        gris = lector_mod._a_gris(archivo)
    except Exception as e:
        return JsonResponse({'ok': False, 'error': f'No se pudo abrir la foto ({type(e).__name__}).'})

    # Dónde vio la cámara las cuatro marcas (en píxeles de esta foto): el lector las afina ahí.
    pistas = None
    try:
        crudo = json.loads(request.POST.get('marcas') or 'null')
        if isinstance(crudo, list) and len(crudo) == 4 and all(len(p) == 2 for p in crudo):
            pistas = [(float(p[0]), float(p[1])) for p in crudo]
    except (ValueError, TypeError):
        pistas = None

    def leer_con(por_pagina):
        """Lee la foto suponiendo que la hoja se imprimió con ese reparto por página."""
        info = hojas_mod.mapa_de_examen(examen, por_pagina)
        geo = _geometria_de_examen(examen, identificadores, por_pagina)
        H, centros = lector_mod.matriz_de_hoja(gris, geo, pistas)
        negro = lector_mod.nivel_de_negro(gris, centros, geo['marca_mm'], H)
        medidas, radio_px, posiciones = lector_mod.medir_burbujas(
            gris, H, info['mapa'], info['radio_mm'], geo['alto_mm'], negro)
        respuestas, dudas = lector_mod.decidir(medidas, examen.numero_preguntas, letras)
        leido, como = lector_mod.identificar_hoja(gris, H, geo, identificadores)
        # La forma se lee como una pregunta más, con las burbujas «FA», «FB»…
        forma, forma_duda = '', None
        if letras_forma:
            de_forma = {f'1{l}': medidas[f'F{l}'] for l in letras_forma if f'F{l}' in medidas}
            r_forma, d_forma = lector_mod.decidir(de_forma, 1, lambda n: letras_forma)
            forma = r_forma.get(1, '')
            if d_forma:
                forma_duda = d_forma[0]['motivo']
            elif not forma:
                forma_duda = 'no marcó la forma'
        # Claridad: cuánto le gana, en promedio, la burbuja más rellena a la segunda en cada pregunta. Con el mapa
        # de burbujas correcto las marcadas quedan llenas y las demás vacías; con el de otro reparto, a medias.
        por_pregunta = {}
        for clave_b, m in medidas.items():
            if clave_b[:1].isdigit():
                n_preg = ''.join(ch for ch in clave_b if ch.isdigit())
                por_pregunta.setdefault(n_preg, []).append(m['relleno'] if m else 0.0)
        difs = []
        for vals in por_pregunta.values():
            vals = sorted(vals, reverse=True) + [0.0]
            difs.append(vals[0] - vals[1])
        claridad = sum(difs) / len(difs) if difs else 0.0
        return {'por_pagina': por_pagina, 'respuestas': respuestas, 'dudas': dudas, 'leido': leido,
                'como': como, 'forma': forma, 'forma_duda': forma_duda, 'radio_px': radio_px,
                'posiciones': posiciones, 'claridad': claridad}

    def calidad(r):
        # Primero, que el código de barras se haya leído (confirma el reparto);
        # después, las menos dudas.
        return (0 if r['leido'] else 1, len(r['dudas']))

    # El reparto (1, 2, 4 u 8 hojas por página) se escoge al imprimir: una hoja
    # pudo salir con uno distinto del que tiene guardado el examen. Se lee con
    # el que sugiere la cámara (por la forma de la hoja) o el del examen, y si
    # no cuadra —el código no se lee o sobran dudas— se prueban los demás.
    sugerido = request.POST.get('por_pagina', '')
    orden = [int(sugerido)] if sugerido.isdigit() and int(sugerido) in hojas_mod.REPARTO else []
    for pp in [examen.hojas_por_pagina or 1, 1, 4, 2, 8]:
        if pp not in orden and hojas_mod.capacidad(pp, examen.opciones_maximas()) >= examen.numero_preguntas:
            orden.append(pp)
    # Hoja al revés (las de 4 por hoja, cortadas, llegan de cualquier lado): si el código de barras no se lee,
    # se prueba de una vez la foto girada 180° con el MISMO reparto, antes de pasar a los demás repartos.
    # Antes se leía con los cuatro repartos y solo después se giraba: unas cinco veces más lento.
    estado_giro = {'girada': False}

    def girar():
        nonlocal gris, pistas
        alto_f, ancho_f = gris.shape
        gris = np.ascontiguousarray(gris[::-1, ::-1])
        if pistas:
            gir = lambda q: (ancho_f - 1 - q[0], alto_f - 1 - q[1])
            pistas = [gir(pistas[2]), gir(pistas[3]), gir(pistas[0]), gir(pistas[1])]
        estado_giro['girada'] = not estado_giro['girada']

    def leer_derecha_o_girada(pp):
        """Lee con este reparto; si el código no sale, también girada. Deja la foto en la orientación que ganó."""
        r, fallo = None, None
        try:
            r = leer_con(pp)
        except Exception as e:
            fallo = e
        if r is not None and r['leido']:
            return r, None
        girar()
        try:
            r2 = leer_con(pp)
        except Exception as e:
            r2 = None
            fallo = fallo or e
        if r2 is not None and (r is None or calidad(r2) < calidad(r)):
            return r2, None
        girar()                                   # no sirvió: la foto vuelve como estaba
        if r is None:
            raise fallo
        return r, None

    def elegir():
        """Lee la foto con cada reparto posible y se queda con la mejor lectura (código leído y pocas dudas)."""
        mejor, error = None, None
        giro_mejor = estado_giro['girada']
        lecturas = []                      # todas las lecturas, con la orientación en que se hicieron
        for pp in orden:
            try:
                r, _ = leer_derecha_o_girada(pp)
            except lector_mod.LecturaFallida as e:
                error = error or str(e)
                continue
            except Exception as e:
                error = error or f'No se pudo leer la foto ({type(e).__name__}).'
                continue
            lecturas.append((r, estado_giro['girada']))
            if mejor is None or calidad(r) < calidad(mejor):
                mejor, giro_mejor = r, estado_giro['girada']
            if r['leido'] and len(r['dudas']) <= max(2, examen.numero_preguntas // 10):
                # Las hojas de 1 y 4 por página (y las de 2 y 8) tienen la misma forma: el código se lee con
                # cualquiera de las dos y la lectura equivocada puede quedar con pocas dudas. Se lee también con la
                # gemela y gana la más clara (antes se quedaba con la primera y elegía burbujas que no eran).
                gemela = {1: 4, 4: 1, 2: 8, 8: 2}.get(pp)
                # Si una hoja anterior de este examen ya ganó la comparación con este reparto y esta salió sin dudas,
                # no se vuelve a leer con la gemela: es la mitad del tiempo de cada foto.
                confirmado = cache.get(f'pe_reparto_{examen.id}') == pp and not r['dudas']
                if gemela in orden and gemela != pp and not confirmado:
                    try:
                        r2 = leer_con(gemela)
                    except Exception:
                        r2 = None
                    if r2 and (len(r2['dudas']), -r2['claridad']) < (len(r['dudas']), -r['claridad']) \
                            and r2['claridad'] > r['claridad']:
                        # Si con la gemela no se lee el código, el estudiante es el que dijo el código con este.
                        mejor = r2 if r2['leido'] else dict(r2, leido=r['leido'], como=r['como'])
                    else:
                        mejor = r
                    cache.set(f'pe_reparto_{examen.id}', mejor['por_pagina'], 6 * 3600)
                else:
                    mejor = r
                giro_mejor = estado_giro['girada']
                break                      # código leído y lectura limpia: es este reparto
        else:
            # Ningún reparto dio código y lectura limpia a la vez. Con poca resolución (la cámara del celular,
            # las esquinas marcadas a mano) el código puede no leerse con el reparto correcto y sí con otro, que
            # tiene las burbujas corridas: la nota salía con dudas y equivocada. Si otra lectura de la misma foto,
            # en la misma orientación, sale más limpia, las burbujas son las de esa; el estudiante, el del código
            # (lo que dice el código no depende del reparto).
            if mejor is not None and mejor['leido'] and mejor['dudas']:
                limpias = [(r, g) for r, g in lecturas
                           if not r['leido'] and g == giro_mejor and len(r['dudas']) < len(mejor['dudas'])
                           and r['claridad'] > mejor['claridad']]
                if limpias:
                    r, _ = min(limpias, key=lambda x: (len(x[0]['dudas']), -x[0]['claridad']))
                    mejor = dict(r, leido=mejor['leido'], como=mejor['como'])
        if estado_giro['girada'] != giro_mejor:
            girar()                        # la foto queda en la orientación de la mejor lectura
        return mejor, error

    mejor, error = elegir()
    girada = estado_giro['girada']
    if mejor is None:
        return JsonResponse({'ok': False, 'error': error or 'No se pudo leer la foto.'})
    if mejor['leido'] in identificadores and mejor['por_pagina'] != (examen.hojas_por_pagina or 1):
        # Las hojas de este examen se imprimieron con otro reparto: queda
        # guardado para que las siguientes se lean al primer intento.
        examen.hojas_por_pagina = mejor['por_pagina']
        examen.save(update_fields=['hojas_por_pagina'])
    respuestas, dudas, leido, como = mejor['respuestas'], mejor['dudas'], mejor['leido'], mejor['como']
    forma, forma_duda = mejor['forma'], mejor['forma_duda']
    radio_px, posiciones = mejor['radio_px'], mejor['posiciones']
    if girada:
        # las burbujas, en la foto tal como la tiene el celular (sin girar)
        alto_f, ancho_f = gris.shape
        posiciones = {k: [ancho_f - 1 - v[0], alto_f - 1 - v[1]] for k, v in posiciones.items()}

    # Cada hoja es de UN examen: el código de barras lleva el número del examen
    # (PE-00012-0007 = hoja 7 del examen 12). Si es de otro, no se califica
    # aquí aunque las burbujas se puedan leer: sería poner notas con otra clave.
    if leido and leido not in identificadores:
        m = re.match(r'^PE-(\d{5})-\d{4}$', leido)
        if m:
            otro = _examenes_visibles(request).filter(id=int(m.group(1))).first()
            if otro is not None:
                error = (f'Esta hoja es del examen «{otro.titulo}» (N.º {otro.id}), no de este '
                         f'(N.º {examen.id}). No se calificó: ábrala en ese examen.')
            else:
                error = (f'Esta hoja es de otro examen (N.º {int(m.group(1))}), no de este '
                         f'(N.º {examen.id}). No se calificó.')
            return JsonResponse({'ok': False, 'otro_examen': True, 'error': error,
                                 'url_otro': (reverse('puntoexacto:escanear', args=[otro.id])
                                              if otro is not None else '')})
        # Lo decodificado no tiene la forma de un código de PuntoExacto: es una
        # mala lectura, no una hoja ajena. Se trata como código ilegible.
        leido, como = None, 'el código de barras no se pudo leer'

    hoja = None
    if leido:
        hoja = examen.hojas.filter(identificador=leido).select_related(
            'estudiante__user', 'estudiante__curso__sede').first()

    respuestas_txt = {str(k): v for k, v in respuestas.items()}
    # Todo en una sola ida al servidor: lo leído, la nota y, si todo está claro
    # y la cámara lo pide, la hoja ya guardada.
    guardada = None
    todo_claro = hoja is not None and not dudas and (not letras_forma or (forma and not forma_duda))
    if request.POST.get('auto') == '1' and todo_claro:
        guardada = _guardar_hoja(examen, hoja, respuestas_txt, forma)
    # La nota con la clave de la forma, para pintar bien/mal sobre la foto. Si
    # ya se guardó no se vuelve a calcular: la clave sale sin calificar de nuevo.
    previa = _nota_sin_guardar(examen, respuestas_txt, forma or 'A', calificar=guardada is None)
    if guardada:
        previa.update({k: guardada[k] for k in ('nota', 'buenas', 'malas', 'blancas', 'recortada')})

    return JsonResponse({
        'ok': True,
        'nota_previa': previa,
        'guardada': guardada,
        'hoja_id': hoja.id if hoja else None,
        'hoja_nombre': hoja.nombre if hoja else None,
        'hoja_curso': _curso_y_sede(hoja) if hoja else '',
        'formas': letras_forma,
        'forma': forma,
        'forma_duda': forma_duda,
        'identificador': leido,
        'como_se_supo': como,
        'ya_calificada': bool(hoja and hoja.estado == 'calificada'),
        'respuestas': respuestas_txt,
        'dudas': dudas,
        'posiciones': posiciones,
        'radio_px': round(radio_px, 1),
        'ancho_foto': int(gris.shape[1]), 'alto_foto': int(gris.shape[0]),
        'opciones': {str(k): v for k, v in opciones.items()},
        'letras': hojas_mod.LETRAS,
        'girada': girada,
        'servidor_ms': round((_time.perf_counter() - t_inicio) * 1000),
    })


def _nota_sin_guardar(examen, respuestas, forma, calificar=True):
    """La nota que sacaría una hoja con estas respuestas, SIN guardar nada.

    Se califica de verdad (con los mismos bloques, formas y penalizaciones) en
    una hoja de paso dentro de una transacción que se deshace al terminar.
    """
    import uuid

    forma = (forma or 'A').strip().upper()[:1]
    if forma not in formas_mod.letras_del_examen(examen):
        forma = 'A'
    preguntas = list(examen.preguntas.order_by('numero'))
    orden = formas_mod.orden_de(examen, forma, preguntas)
    # Por posición: la correcta y las «otras correctas», ya traducidas a esta forma («AC»).
    clave = {}
    for c, fila in zip(formas_mod.clave_de(orden, preguntas), orden):
        if c['anulada'] or not c['pregunta'] or c['pregunta'].es_control or not c['correcta']:
            continue
        otras = [formas_mod.letra_en_hoja(fila, l) for l in c['pregunta'].letras_correctas()[1:]]
        clave[str(c['posicion'])] = c['correcta'] + ''.join(l for l in otras if l and l != c['correcta'])
    r = {'nota': '', 'buenas': 0, 'malas': 0, 'blancas': 0, 'parciales': 0, 'dobles': 0, 'recortada': False}
    if calificar:
        with transaction.atomic():
            de_paso = Hoja.objects.create(examen=examen, identificador=f'PREVIA-{uuid.uuid4().hex[:20]}',
                                          forma=forma)
            formas_mod.guardar_lectura(de_paso, respuestas, preguntas, orden)
            r = calif.calificar_hoja(de_paso, guardar=False)
            transaction.set_rollback(True)
    return {
        'ok': True, 'nota': str(r['nota']), 'buenas': r['buenas'], 'malas': r['malas'],
        'blancas': r['blancas'], 'parciales': r['parciales'], 'dobles': r['dobles'],
        'total': len(clave), 'nota_maxima': str(examen.nota_maxima), 'clave': clave,
        'forma': forma, 'recortada': r['recortada'],
    }


def _guardar_hoja(examen, hoja, respuestas, forma, en_blanco=None):
    """Guarda lo que se leyó (ya confirmado) y califica la hoja. Devuelve lo que ve el docente.

    en_blanco: True si el docente pidió calificar la hoja aunque no tenga nada marcado; si no, una hoja en blanco
    queda como «No presentó»."""
    forma = (forma or '').strip().upper()[:1]
    if en_blanco is not None:
        hoja.calificar_en_blanco = bool(en_blanco)
        hoja.save(update_fields=['calificar_en_blanco'])
    if forma and forma in formas_mod.letras_del_examen(examen):
        hoja.forma = forma
    elif not examen.formas.filter(letra=hoja.forma).exists():
        hoja.forma = 'A'
    with transaction.atomic():
        # Si llegan dos fotos de la misma hoja a la vez (la cámara manda dos en paralelo), se guardan una tras
        # otra: las dos borran y vuelven a crear las respuestas, y a la vez chocarían.
        # Sin el orden por defecto (por apellido, con JOIN): PostgreSQL no deja bloquear filas de un JOIN abierto.
        list(Hoja.objects.select_for_update().filter(pk=hoja.pk).order_by().values_list('pk', flat=True))
        hoja.save(update_fields=['forma'])
        # Las respuestas vienen por posición en la hoja impresa; si la hoja es
        # de la forma B se traducen a la A antes de guardarse.
        formas_mod.guardar_lectura(hoja, respuestas)
        hoja.estado = 'calificada'
        hoja.save(update_fields=['estado'])
        r = calif.calificar_hoja(hoja)
    hoja.refresh_from_db()
    if r.get('ausente'):
        return {'ok': True, 'ausente': True, 'nota': 'No presentó', 'forma': hoja.forma, 'recortada': False,
                'nombre': hoja.nombre, 'hoja_id': hoja.id, 'curso': _curso_y_sede(hoja), 'buenas': 0, 'malas': 0,
                'blancas': r['blancas']}
    return {'ok': True, 'nota': str(hoja.nota), 'forma': hoja.forma,
            'recortada': hoja.nota_recortada, 'nombre': hoja.nombre, 'hoja_id': hoja.id,
            'curso': _curso_y_sede(hoja),
            'buenas': r['buenas'], 'malas': r['malas'], 'blancas': r['blancas']}


@login_required
def nota_previa(request, examen_id):
    """La nota con las respuestas de ahora, sin guardar: la cámara la recalcula al corregir."""
    import json

    examen = _examen_o_404(request, examen_id)
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Método no permitido.'}, status=405)
    try:
        datos = json.loads(request.body.decode('utf-8'))
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'ok': False, 'error': 'Datos ilegibles.'}, status=400)
    respuestas = datos.get('respuestas') if isinstance(datos.get('respuestas'), dict) else {}
    return JsonResponse(_nota_sin_guardar(examen, respuestas, datos.get('forma')))


@login_required
def guardar_lectura(request, examen_id):
    """Guarda las respuestas que el docente confirmó en la pantalla."""
    import json

    examen = _examen_o_404(request, examen_id)
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Método no permitido.'}, status=405)
    try:
        datos = json.loads(request.body.decode('utf-8'))
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'ok': False, 'error': 'Datos ilegibles.'}, status=400)

    hoja = examen.hojas.filter(id=datos.get('hoja_id')).first()
    if hoja is None:
        return JsonResponse({'ok': False, 'error': 'No se indicó de quién es la hoja.'},
                            status=400)

    respuestas = datos.get('respuestas') or {}
    if not isinstance(respuestas, dict):
        respuestas = {}

    return JsonResponse(_guardar_hoja(examen, hoja, respuestas, datos.get('forma'),
                                      en_blanco=bool(datos.get('en_blanco')) if 'en_blanco' in datos else None))


# ---------------------------------------------------------------------------
# Formas del examen (A, B, C, D)
# ---------------------------------------------------------------------------

def _tabla_formas(examen, preguntas, lista_formas):
    """Filas de la tabla de equivalencias: una por posición de la hoja."""
    claves = {'A': formas_mod.clave_de(formas_mod.identidad(preguntas), preguntas)}
    for f in lista_formas:
        claves[f.letra] = formas_mod.clave_de(f.orden, preguntas)
    filas = []
    for k in range(len(preguntas)):
        filas.append({'posicion': k + 1,
                      'celdas': [claves[letra][k] if k < len(claves[letra]) else None
                                 for letra in ['A'] + [f.letra for f in lista_formas]]})
    return filas


@login_required
def formas(request, examen_id):
    examen = _examen_o_404(request, examen_id)
    preguntas = list(examen.preguntas.select_related('bloque').order_by('numero'))

    if request.method == 'POST':
        accion = request.POST.get('accion') or ''
        letra = (request.POST.get('letra') or '').strip().upper()[:1]
        with transaction.atomic():
            if accion in ('generar', 'manual'):
                nueva = formas_mod.siguiente_letra(examen)
                if nueva is None:
                    messages.warning(request, 'El examen ya tiene las formas A, B, C y D.')
                    return redirect('puntoexacto:formas', examen_id=examen.id)
                if accion == 'generar':
                    mezclar_p = request.POST.get('mezclar_preguntas') == 'on'
                    mezclar_o = request.POST.get('mezclar_opciones') == 'on'
                    if not (mezclar_p or mezclar_o):
                        messages.warning(request, 'Escoja si se mezclan las preguntas, '
                                                  'las opciones o ambas.')
                        return redirect('puntoexacto:formas', examen_id=examen.id)
                    orden = formas_mod.generar_orden(preguntas, mezclar_p, mezclar_o)
                else:
                    orden = formas_mod.identidad(preguntas)
                Forma.objects.create(examen=examen, letra=nueva, orden=orden)
                if accion == 'manual':
                    messages.info(request, f'Escriba la equivalencia de la forma {nueva}.')
                    return redirect('puntoexacto:forma_editar', examen_id=examen.id, letra=nueva)
                messages.success(request, f'Se creó la forma {nueva}. Las hojas ahora traen '
                                          f'burbujas para marcar la forma: imprímalas de nuevo '
                                          f'si ya lo había hecho.')
            elif accion == 'borrar':
                forma = examen.formas.filter(letra=letra).first()
                if forma is not None:
                    leidas = examen.hojas.filter(forma=letra).exclude(lectura={}).count()
                    if leidas:
                        messages.error(request, f'La forma {letra} ya tiene {leidas} hoja(s) '
                                                f'calificada(s); no se puede borrar.')
                        return redirect('puntoexacto:formas', examen_id=examen.id)
                    forma.delete()
                    examen.hojas.filter(forma=letra).update(forma='A')
                    messages.success(request, f'Se borró la forma {letra}. Si ya imprimió las '
                                              f'hojas, vuelva a imprimirlas: cambian las '
                                              f'burbujas de forma.')
        return redirect('puntoexacto:formas', examen_id=examen.id)

    lista_formas = list(examen.formas.all())
    for f in lista_formas:
        f.problemas = formas_mod.problemas(f.orden, preguntas)
    conteo = {}
    for letra in examen.hojas.exclude(lectura={}).values_list('forma', flat=True):
        conteo[letra] = conteo.get(letra, 0) + 1
    letras = ['A'] + [f.letra for f in lista_formas]
    return render(request, 'puntoexacto/formas.html', {
        'examen': examen, 'formas': lista_formas,
        'letras': letras,
        'conteo': [(letra, conteo.get(letra, 0)) for letra in letras],
        'filas': _tabla_formas(examen, preguntas, lista_formas),
        'total_hojas': examen.hojas.count(),
        'puede_crear': len(lista_formas) < formas_mod.MAX_FORMAS - 1,
        'hay_bloques': examen.bloques.exists(),
        'hay_rotulos': any(not formas_mod.se_mezclan_opciones(p) for p in preguntas),
    })


@login_required
def forma_editar(request, examen_id, letra):
    """La equivalencia de una forma, pregunta por pregunta.

    Sirve para dos cosas: revisar la que se sorteó, o escribir la de un examen
    B que el docente ya tenía hecho en Word.
    """
    examen = _examen_o_404(request, examen_id)
    forma = get_object_or_404(examen.formas, letra=(letra or '').upper())
    preguntas = list(examen.preguntas.select_related('bloque').order_by('numero'))
    por_numero = {p.numero: p for p in preguntas}
    errores = []
    orden = forma.orden

    if request.method == 'POST':
        if request.POST.get('accion') == 'sortear':
            orden = formas_mod.generar_orden(
                preguntas, request.POST.get('mezclar_preguntas') == 'on',
                request.POST.get('mezclar_opciones') == 'on')
        else:
            orden = []
            for k, en_hoja in enumerate(preguntas, start=1):
                crudo = (request.POST.get(f'p_{k}') or '').strip()
                numero = int(crudo) if crudo.isdigit() else en_hoja.numero
                p = por_numero.get(numero, en_hoja)
                letras_p = LETRAS[:p.opciones_efectivas()]
                ops = ''.join(ch for ch in (request.POST.get(f'o_{k}') or '').upper()
                              if ch.isalpha())
                correcta_aqui = (request.POST.get(f'c_{k}') or '').strip().upper()[:1]
                if not ops:
                    # El docente solo sabe la respuesta de su forma B: se arma un
                    # orden que la respete cambiando dos opciones de lugar.
                    lista = list(letras_p)
                    if correcta_aqui in lista and p.correcta in lista:
                        i, j = lista.index(correcta_aqui), lista.index(p.correcta)
                        lista[i], lista[j] = lista[j], lista[i]
                    ops = ''.join(lista)
                orden.append({'pregunta': numero, 'opciones': ops})
        errores = formas_mod.problemas(orden, preguntas)
        if not errores:
            with transaction.atomic():
                forma.orden = orden
                forma.save(update_fields=['orden'])
                n = formas_mod.retraducir(forma, examen)
            messages.success(request, f'Forma {forma.letra} guardada.'
                             + (f' Se recalificaron {n} hoja(s) de esa forma.' if n else ''))
            return redirect('puntoexacto:formas', examen_id=examen.id)

    # Qué preguntas de la A pueden ir en cada posición (mismo bloque, mismas opciones).
    filas = []
    for k, en_hoja in enumerate(preguntas, start=1):
        fila = orden[k - 1] if k - 1 < len(orden) else {'pregunta': en_hoja.numero, 'opciones': ''}
        p = por_numero.get(fila.get('pregunta'), en_hoja)
        g = formas_mod.grupo(en_hoja)
        filas.append({
            'k': k, 'fila': fila, 'pregunta': p,
            'candidatas': [q.numero for q in preguntas if formas_mod.grupo(q) == g],
            'letras': list(LETRAS[:en_hoja.opciones_efectivas()]),
            'correcta': formas_mod.letra_en_hoja(fila, p.correcta) if p.correcta else '',
            'fija': not formas_mod.se_mezclan_opciones(en_hoja),
            'bloque': en_hoja.bloque.nombre if en_hoja.bloque_id else '',
        })
    return render(request, 'puntoexacto/forma_editar.html', {
        'examen': examen, 'forma': forma, 'filas': filas, 'errores': errores,
        'hay_bloques': examen.bloques.exists(),
        'leidas': examen.hojas.filter(forma=forma.letra).exclude(lectura={}).count(),
    })


@login_required
def formas_exportar(request, examen_id):
    """Tabla de equivalencias y claves en Excel, para armar el examen en Word."""
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill

    examen = _examen_o_404(request, examen_id)
    preguntas = list(examen.preguntas.select_related('bloque').order_by('numero'))
    lista_formas = list(examen.formas.all())
    letras = ['A'] + [f.letra for f in lista_formas]
    claves = {'A': formas_mod.clave_de(formas_mod.identidad(preguntas), preguntas)}
    for f in lista_formas:
        claves[f.letra] = formas_mod.clave_de(f.orden, preguntas)

    negrita = Font(bold=True, color='FFFFFF')
    fondo = PatternFill('solid', fgColor='193661')
    centro = Alignment(horizontal='center', vertical='center', wrap_text=True)

    def encabezar(hoja_x, titulos, anchos):
        hoja_x.append(titulos)
        for i, celda in enumerate(hoja_x[hoja_x.max_row], start=1):
            celda.font, celda.fill, celda.alignment = negrita, fondo, centro
            hoja_x.column_dimensions[openpyxl.utils.get_column_letter(i)].width = anchos[i - 1] if i <= len(anchos) else 12
        hoja_x.freeze_panes = hoja_x.cell(row=hoja_x.max_row + 1, column=1)

    libro = openpyxl.Workbook()
    resumen = libro.active
    resumen.title = 'Claves'
    resumen.append([f'{examen.titulo} · respuestas correctas por forma'])
    resumen['A1'].font = Font(bold=True, size=13)
    encabezar(resumen, ['Pregunta'] + [f'Forma {letra}' for letra in letras], [11] + [11] * len(letras))
    for k in range(len(preguntas)):
        fila = [k + 1]
        for letra in letras:
            c = claves[letra][k]
            fila.append('ANULADA' if c['anulada'] else (c['pregunta'].rotulo(c['correcta']) if c['pregunta'] else ''))
        resumen.append(fila)
        for celda in resumen[resumen.max_row]:
            celda.alignment = centro

    max_op = max((p.opciones_efectivas() for p in preguntas), default=4)
    for letra in letras[1:]:
        hx = libro.create_sheet(f'Forma {letra}')
        hx.append([f'Cómo armar la forma {letra} a partir de la forma A'])
        hx['A1'].font = Font(bold=True, size=13)
        hx.append(['En cada pregunta de la forma ' + letra + ': copie la pregunta indicada de la A '
                   'y ponga sus opciones en el orden que dice la tabla.'])
        encabezar(hx, [f'Pregunta en la {letra}', 'Es la pregunta de la A']
                  + [f'Opción {LETRAS[i]} = opción de la A' for i in range(max_op)]
                  + [f'Correcta en la {letra}'], [13, 13] + [12] * max_op + [13])
        for c in claves[letra]:
            p = c['pregunta']
            ops = list(c['opciones'])
            hx.append([c['posicion'], p.numero if p else '']
                      + [p.rotulo(o) if p else o for o in ops] + [''] * (max_op - len(ops))
                      + ['ANULADA' if c['anulada'] else (p.rotulo(c['correcta']) if p else '')])
            for celda in hx[hx.max_row]:
                celda.alignment = centro

    respuesta = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    respuesta['Content-Disposition'] = f'attachment; filename="formas-examen-{examen.id}.xlsx"'
    libro.save(respuesta)
    return respuesta


@login_required
def formas_imprimir(request, examen_id):
    """La misma tabla de equivalencias, en una página lista para imprimir."""
    examen = _examen_o_404(request, examen_id)
    preguntas = list(examen.preguntas.select_related('bloque').order_by('numero'))
    lista_formas = list(examen.formas.all())
    detalle = [{'letra': f.letra, 'claves': formas_mod.clave_de(f.orden, preguntas)}
               for f in lista_formas]
    return render(request, 'puntoexacto/formas_imprimir.html', {
        'examen': examen, 'letras': ['A'] + [f.letra for f in lista_formas],
        'filas': _tabla_formas(examen, preguntas, lista_formas),
        'detalle': detalle,
    })


# ---------------------------------------------------------------------------
# Clave desde / hacia Excel o CSV
# ---------------------------------------------------------------------------

@login_required
def importar_clave(request, examen_id):
    """Sube la hoja de claves de un cuadernillo y arma el examen con ella."""
    from . import importar_clave as imp

    examen = _examen_o_404(request, examen_id)
    if request.method != 'POST':
        return redirect('puntoexacto:clave', examen_id=examen.id)
    archivo = request.FILES.get('archivo')
    if archivo is None:
        messages.error(request, 'Escoja el archivo con la clave.')
        return redirect('puntoexacto:clave', examen_id=examen.id)
    if archivo.size > 2 * 1024 * 1024:
        messages.error(request, 'El archivo pesa demasiado para ser una clave (máximo 2 MB).')
        return redirect('puntoexacto:clave', examen_id=examen.id)
    try:
        preguntas = imp.leer(archivo)
        with transaction.atomic():
            r = imp.aplicar(examen, preguntas,
                            control_cuenta=request.POST.get('control_cuenta') == 'on',
                            crear_bloques=request.POST.get('crear_bloques') == 'on')
            calif.calificar_examen(examen)
    except imp.ClaveInvalida as e:
        messages.error(request, f'No se cargó la clave: {e}')
        return redirect('puntoexacto:clave', examen_id=examen.id)

    partes = [f'Clave cargada: {r["preguntas"]} preguntas']
    if r['bloques']:
        partes.append('bloques ' + ', '.join(f'{a} ({n})' for a, n in r['bloques']))
    if r['temas']:
        partes.append(f'{r["temas"]} temas para el análisis')
    if r['control']:
        partes.append(f'{r["control"]} de control de lectura')
    if r['formas']:
        partes.append('claves de las formas ' + ', '.join(r['formas']))
    messages.success(request, '; '.join(partes) + '.')
    if r['sin_clave']:
        messages.warning(request, f'{r["sin_clave"]} pregunta(s) venían sin clave: márquelas abajo.')
    if examen.hojas.exclude(lectura={}).exists():
        messages.info(request, 'Las hojas ya calificadas se recalificaron con esta clave.')
    tope = hojas_mod.capacidad(examen.hojas_por_pagina or 1, examen.opciones_maximas())
    if examen.numero_preguntas > tope:
        messages.warning(request, f'Con {examen.hojas_por_pagina or 1} hoja(s) por página caben '
                                  f'{tope} preguntas: al imprimir escoja menos hojas por página.')
    return redirect('puntoexacto:clave', examen_id=examen.id)


@login_required
def exportar_clave(request, examen_id):
    """La clave del examen en Excel o CSV, en el mismo formato que se importa."""
    import csv
    from . import importar_clave as imp

    examen = _examen_o_404(request, examen_id)
    encabezado, filas = imp.filas_para_exportar(examen)
    nombre = f'clave-{examen.id}'
    if request.GET.get('formato') == 'csv':
        respuesta = HttpResponse(content_type='text/csv; charset=utf-8')
        respuesta['Content-Disposition'] = f'attachment; filename="{nombre}.csv"'
        respuesta.write('﻿')      # para que Excel abra bien las tildes
        escritor = csv.writer(respuesta)
        escritor.writerow(encabezado)
        escritor.writerows(filas)
        return respuesta

    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    libro = openpyxl.Workbook()
    hoja_x = libro.active
    hoja_x.title = 'Clave'
    hoja_x.append(encabezado)
    for celda in hoja_x[1]:
        celda.font = Font(bold=True, color='FFFFFF')
        celda.fill = PatternFill('solid', fgColor='193661')
        celda.alignment = Alignment(horizontal='center')
    for fila in filas:
        hoja_x.append(fila)
    for letra, ancho in zip('ABCDEFGHIJ', [10, 8, 24, 48, 9, 8, 9, 9, 9, 9]):
        hoja_x.column_dimensions[letra].width = ancho
    hoja_x.freeze_panes = 'A2'
    respuesta = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    respuesta['Content-Disposition'] = f'attachment; filename="{nombre}.xlsx"'
    libro.save(respuesta)
    return respuesta


# ---------------------------------------------------------------------------
# Cuadernillo: escribir el examen en la plataforma (ver cuadernillo.py)
# ---------------------------------------------------------------------------

def _nube_config(request):
    """Qué nubes hay configuradas y cuál se le sugiere a este docente según su correo."""
    from django.conf import settings
    google = getattr(settings, 'GOOGLE_CLIENT_ID', '') or ''
    microsoft = getattr(settings, 'MICROSOFT_CLIENT_ID', '') or ''
    correo = (request.user.email or '').lower()
    dominio = correo.split('@')[-1] if '@' in correo else ''
    if dominio in ('gmail.com', 'googlemail.com') and google:
        sugerida = 'google'
    elif microsoft:
        sugerida = 'onedrive'        # Office 365 institucional, Outlook, Hotmail…
    elif google:
        sugerida = 'google'
    else:
        sugerida = 'local'
    return {'google': bool(google), 'onedrive': bool(microsoft), 'sugerida': sugerida, 'correo': correo}


@login_required
def cuadernillo(request, examen_id):
    from . import cuadernillo as cmod
    from .models import Cuadernillo
    examen = _examen_o_404(request, examen_id)
    obj = Cuadernillo.objects.filter(examen=examen).first()
    en_editor = examen.materiales.exists()
    contenido = cmod.limpiar(obj.contenido) if obj else cmod.vacio(examen)
    return render(request, 'puntoexacto/cuadernillo.html', {
        'examen': examen, 'contenido': contenido, 'nube': _nube_config(request),
        'con_formas': examen.formas.exists(), 'letras_formas': ['A'] + [f.letra for f in examen.formas.all()],
        'con_hojas': examen.hojas.filter(estudiante__isnull=False).exists(),
        'tiene_bloques': examen.bloques.exists(), 'guardado': obj.actualizado if obj else None,
        'en_editor': en_editor,
    })


@login_required
def escribir(request, examen_id):
    """El examen se escribe en el editor completo de materiales (ecuaciones, gráficas, tablas, imágenes, banco,
    IA…). La respuesta que se marca en cada pregunta es la clave: se actualiza sola al guardar."""
    from materiales.models import Documento
    from materiales.puntoexacto import documento_para_examen
    from materiales.views import Acceso
    examen = _examen_o_404(request, examen_id)
    if not Acceso(request).ok:
        messages.warning(request, 'El editor de materiales es para los docentes.')
        return redirect('puntoexacto:clave', examen_id=examen.id)
    colegio = getattr(request, 'colegio', None)
    doc = (Documento.objects.filter(examen=examen, propietario=request.user, colegio=colegio).order_by('-actualizado').first())
    if doc is None:
        doc, sin_pasar = documento_para_examen(examen, request.user, colegio)
        messages.success(request, f'Escriba aquí el examen «{examen.titulo}». La respuesta que marque en cada pregunta es la '
                                  'clave de PuntoExacto: se actualiza sola cada vez que se guarda.'
                         + (f' Las {sin_pasar} imágenes del cuadernillo anterior siguen en su nube: vuelva a ponerlas aquí.'
                            if sin_pasar else ''))
    return redirect('materiales:editor', pk=doc.pk)


@login_required
def cuadernillo_guardar(request, examen_id):
    import json
    from . import cuadernillo as cmod
    from .models import Cuadernillo
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Use POST.'}, status=405)
    examen = _examen_o_404(request, examen_id)
    if examen.materiales.exists():
        return JsonResponse({'ok': False, 'error': 'Este examen ya se escribe en el editor completo y su clave sale de allá. '
                                                   'Los cambios de esta página no se guardan.'}, status=409)
    try:
        datos = json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'ok': False, 'error': 'No se entendió lo enviado.'}, status=400)
    contenido = cmod.limpiar(datos.get('contenido'))
    # Con hojas ya leídas, quitar o mover preguntas cambiaría la clave de respuestas que
    # ya existen y borraría las de las preguntas que sobran. Solo se puede agregar al final.
    previo = Cuadernillo.objects.filter(examen=examen).first()
    antes = [it['id'] for it in cmod.preguntas_de(cmod.limpiar(previo.contenido) if previo else cmod.vacio(examen))]
    ahora = [it['id'] for it in cmod.preguntas_de(contenido)]
    if ahora[:len(antes)] != antes and Respuesta.objects.filter(hoja__examen=examen).exists():
        return JsonResponse({'ok': False, 'error': (
            'Este examen ya tiene hojas leídas: no se pueden quitar ni cambiar de lugar preguntas, '
            'porque se dañarían las respuestas ya guardadas. Puede corregir textos, agregar preguntas al '
            'final o anular una pregunta en «Clave».')}, status=409)
    with transaction.atomic():
        obj, _ = Cuadernillo.objects.get_or_create(examen=examen)
        obj.contenido = contenido
        obj.save()
        cambio, ajustadas = cmod.sincronizar_clave(examen, contenido)
    from django.utils import timezone
    return JsonResponse({
        'ok': True, 'hora': timezone.localtime(obj.actualizado).strftime('%I:%M %p').lower(),
        'preguntas': len(cmod.preguntas_de(contenido)), 'cambio_numero': cambio, 'formas_ajustadas': ajustadas,
        'sin_correcta': [n for n, it in enumerate(cmod.preguntas_de(contenido), start=1) if not it['correcta']],
    })


@login_required
def cuadernillo_generar(request, examen_id):
    """Word o PDF. Las imágenes llegan en la misma petición y no se guardan."""
    from . import cuadernillo as cmod
    from .models import Cuadernillo
    if request.method != 'POST':
        return HttpResponse(status=405)
    examen = _examen_o_404(request, examen_id)
    obj = Cuadernillo.objects.filter(examen=examen).first()
    if obj is None:
        return HttpResponse('Primero guarde el cuadernillo.', status=400)
    contenido = cmod.limpiar(obj.contenido)
    modo = request.POST.get('nombre') if request.POST.get('nombre') in cmod.MODOS_NOMBRE else contenido['nombre']
    por_forma = request.POST.get('por_forma', '1') == '1'
    imagenes = cmod.leer_imagenes(request.FILES, contenido)
    versiones = cmod.versiones(examen, contenido, modo=modo, por_forma=por_forma)
    if not versiones:
        return HttpResponse('No hay estudiantes para poner los nombres: el examen no tiene cursos con estudiantes '
                            'activos. Escoja «línea para el nombre» o prepare las hojas del examen.', status=400)
    from unidecode import unidecode
    base = re.sub(r'[^A-Za-z0-9_-]+', '_', unidecode(examen.titulo)).strip('_')[:50] or 'examen'
    if request.POST.get('formato') == 'pdf':
        try:
            datos = cmod.generar_pdf(request, examen, contenido, imagenes, versiones)
        except ImportError:
            return HttpResponse('Falta WeasyPrint en el servidor.', status=500)
        r = HttpResponse(datos, content_type='application/pdf')
        r['Content-Disposition'] = f'attachment; filename="{base}.pdf"'
        return r
    datos = cmod.generar_docx(examen, contenido, imagenes, versiones)
    r = HttpResponse(datos, content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    r['Content-Disposition'] = f'attachment; filename="{base}.docx"'
    return r


@login_required
def nube_ayudante(request, proveedor):
    """Ventanita que conecta la nube del docente (Google Drive u OneDrive) y le pasa el permiso
    a la pestaña del editor por un canal del navegador (BroadcastChannel), en el mismo
    subdominio del colegio. El permiso nunca pasa por el servidor. Lo usa cualquier persona con
    sesión (la copia de seguridad también), en /nube/<proveedor>/ y en /puntoexacto/nube/<proveedor>/.

    Con NUBE_URL, el ida y vuelta con Google o Microsoft se hace por la página central
    (nube_central), que es la única dirección registrada allá: así un colegio nuevo no
    obliga a registrar nada."""
    from django.conf import settings
    if proveedor not in ('google', 'onedrive'):
        raise Http404
    return render(request, 'puntoexacto/nube_ayudante.html', {
        'proveedor': proveedor,
        'client_id': getattr(settings, 'GOOGLE_CLIENT_ID' if proveedor == 'google' else 'MICROSOFT_CLIENT_ID', ''),
        'correo': request.user.email or '',
        'central': (getattr(settings, 'NUBE_URL', '') or '') + f'/puntoexacto/nube-central/{proveedor}/'
                   if getattr(settings, 'NUBE_URL', '') else '',
    })


def _hosts_de_colegios():
    """Los dominios a los que la página central puede devolver el permiso: los de ALLOWED_HOSTS
    («.mcolegio.com.co» = cualquier subdominio). localhost solo en desarrollo."""
    from django.conf import settings
    salida = []
    for h in settings.ALLOWED_HOSTS:
        h = h.strip().lower()
        if h == '*':
            # Comodín: solo se acepta en desarrollo y solo para localhost.
            if settings.DEBUG:
                salida += ['localhost', '.localhost']
            continue
        if not h:
            continue
        if not settings.DEBUG and ('localhost' in h or h.startswith('127.')):
            continue
        salida.append(h)
    return salida


def nube_central(request, proveedor):
    """La única dirección registrada en Google y Azure. Recibe la respuesta de Google o
    Microsoft y la devuelve, por el fragmento de la dirección (que no llega a ningún
    servidor), a la ventanita del colegio que la pidió. Solo devuelve a dominios de la
    plataforma. No usa sesión ni guarda nada."""
    from django.conf import settings
    if proveedor not in ('google', 'onedrive'):
        raise Http404
    return render(request, 'puntoexacto/nube_central.html', {
        'proveedor': proveedor,
        'client_id': getattr(settings, 'GOOGLE_CLIENT_ID' if proveedor == 'google' else 'MICROSOFT_CLIENT_ID', ''),
        'hosts': _hosts_de_colegios(), 'debug': settings.DEBUG,
    })
