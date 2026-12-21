"""Mappo: el programa de mapas conceptuales y organizadores gráficos del docente.

Lista de mapas, editor (con guardado automático), duplicar, eliminar, llevar un mapa a una presentación (como
elemento «organizador») y guardar un mapa como imagen editable para las plantillas de documentos (guías, talleres…).
El dibujo y la edición los hace el navegador (static/materiales/mappo/).
"""
import base64
import io
import json

from django.contrib import messages
from django.core.files.base import ContentFile
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from . import mappo as MP
from . import presentaciones as P
from .models import Imagen, Mapa, Presentacion
from .views import MB, _nube, vista

LIM_IMAGEN = 6 * MB


def _mios(request, a):
    return Mapa.objects.filter(propietario=request.user, colegio=a.colegio)


def _mio(request, a, pk):
    return get_object_or_404(_mios(request, a), pk=pk)


def _limpiar(datos):
    return MP.limpiar(datos, P.FUENTES)


def _json(request):
    try:
        d = json.loads(request.body or b'{}')
    except ValueError:
        return None
    return d if isinstance(d, dict) else None


@vista
def lista(request, a):
    mapas = list(_mios(request, a))
    return render(request, 'materiales/mappo.html', {
        'base': a.base, 'acceso': a, 'mapas': mapas, 'tipos': MP.NOMBRES_TIPO,
        'datos_mapas': {m.pk: m.datos for m in mapas}, 'presentaciones': Presentacion.objects.filter(propietario=request.user, colegio=a.colegio)[:100],
        'estilos': Presentacion.ESTILOS,
    })


@require_POST
@vista
def crear(request, a):
    titulo = (request.POST.get('titulo') or '').strip()[:120] or 'Mi mapa'
    try:
        datos = json.loads(request.POST.get('datos') or '{}')
    except ValueError:
        datos = {}
    tipo = request.POST.get('tipo') if request.POST.get('tipo') in MP.TIPOS else 'libre'
    datos = _limpiar(datos)
    datos['tipo'] = tipo
    m = Mapa.objects.create(propietario=request.user, colegio=a.colegio, titulo=titulo, tipo=tipo, datos=datos)
    return redirect('materiales:mappo_editor', pk=m.pk)


@vista
def editor(request, a, pk):
    m = _mio(request, a, pk)
    return render(request, 'materiales/mappo_editor.html', {
        'base': a.base, 'acceso': a, 'mapa': m, 'datos': _limpiar(m.datos),
        'presentaciones': Presentacion.objects.filter(propietario=request.user, colegio=a.colegio)[:100],
        'estilos': Presentacion.ESTILOS,
    })


@require_POST
@vista
def guardar(request, a, pk):
    m = _mio(request, a, pk)
    d = _json(request)
    if d is None:
        return JsonResponse({'ok': False, 'error': 'Los datos no llegaron bien.'}, status=400)
    version = d.get('version')
    if version is not None and str(version) != str(m.version) and not d.get('forzar'):
        return JsonResponse({'ok': False, 'conflicto': True, 'version': m.version,
                             'error': 'El mapa se cambió en otra ventana. Recargue para ver la última versión.'}, status=409)
    if 'datos' in d:
        m.datos = _limpiar(d.get('datos'))
        m.tipo = m.datos['tipo']
    titulo = (d.get('titulo') or '').strip()[:120] if isinstance(d.get('titulo'), str) else ''
    if titulo:
        m.titulo = titulo
    m.version += 1
    m.save()
    return JsonResponse({'ok': True, 'version': m.version})


@require_POST
@vista
def pptx(request, a, pk):
    """El mapa en PowerPoint con figuras nativas y editables (una diapositiva). El navegador manda la geometría ya
    ajustada a la diapositiva (Mappo.aPptx) y el mapa como está en pantalla (para la letra y las notas)."""
    m = _mio(request, a, pk)
    d = _json(request)
    if d is None or not isinstance(d.get('geo'), dict):
        return JsonResponse({'ok': False, 'error': 'Los datos no llegaron bien.'}, status=400)
    mapa = _limpiar(d.get('mapa') if isinstance(d.get('mapa'), dict) else m.datos)
    from pptx import Presentation as PPT
    from pptx.dml.color import RGBColor
    from pptx.util import Emu
    ppt = PPT()
    ppt.slide_width, ppt.slide_height = Emu(12192000), Emu(6858000)
    slide = ppt.slides.add_slide(ppt.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string(mapa['fondo'][1:])
    MP.organizador_a_pptx(slide.shapes, d['geo'], 12192000 / P.ANCHO, 960 / P.ANCHO, fuente=mapa['fuente'] or 'Nunito',
                          nombre=m.titulo or MP.NOMBRES_TIPO.get(mapa['tipo'], 'Mapa'))
    ideas = MP.proposiciones(mapa)
    if ideas:
        slide.notes_slide.notes_text_frame.text = 'Proposiciones del mapa:\n' + '\n'.join(f'• {x}' for x in ideas[:200])
    salida = io.BytesIO()
    ppt.save(salida)
    r = HttpResponse(salida.getvalue(), content_type='application/vnd.openxmlformats-officedocument.presentationml.presentation')
    r['Content-Disposition'] = f'attachment; filename="{slugify(m.titulo)[:60] or "mapa"}.pptx"'
    return r


@require_POST
@vista
def duplicar(request, a, pk):
    m = _mio(request, a, pk)
    copia = Mapa.objects.create(propietario=request.user, colegio=a.colegio, titulo=f'{m.titulo} (copia)'[:120],
                                tipo=m.tipo, datos=m.datos)
    messages.success(request, f'Se hizo una copia de «{m.titulo}».')
    return redirect('materiales:mappo_editor', pk=copia.pk)


@require_POST
@vista
def eliminar(request, a, pk):
    m = _mio(request, a, pk)
    titulo = m.titulo
    m.delete()
    messages.success(request, f'Se eliminó «{titulo}».')
    return redirect('materiales:mappo')


@vista
def mis_mapas(request, a):
    """Mis mapas en JSON, para abrirlos desde las presentaciones y las plantillas de documentos."""
    mapas = _mios(request, a)[:60]
    return JsonResponse({'mapas': [{'id': m.pk, 'titulo': m.titulo, 'tipo': m.tipo, 'datos': _limpiar(m.datos),
                                    'fecha': timezone.localtime(m.actualizado).strftime('%d/%m/%Y')} for m in mapas]})


@require_POST
@vista
def guardar_copia(request, a):
    """Guarda en Mis mapas una copia de un mapa que está en una presentación o un documento."""
    d = _json(request)
    if d is None:
        return JsonResponse({'ok': False, 'error': 'Los datos no llegaron bien.'}, status=400)
    datos = _limpiar(d.get('datos'))
    if not datos['nodos']:
        return JsonResponse({'ok': False, 'error': 'El mapa está vacío.'}, status=400)
    titulo = (d.get('titulo') or '').strip()[:120] if isinstance(d.get('titulo'), str) else ''
    m = Mapa.objects.create(propietario=request.user, colegio=a.colegio, titulo=titulo or 'Mapa de una presentación',
                            tipo=datos['tipo'], datos=datos)
    return JsonResponse({'ok': True, 'id': m.pk, 'url': reverse('materiales:mappo_editor', args=[m.pk])})


def _caja(datos):
    nodos = datos.get('nodos') or []
    if not nodos:
        return 0, 0, 100, 60
    x0 = min(n['x'] for n in nodos)
    y0 = min(n['y'] - (n['tam'] * 1.5 if n.get('titulo') and n['forma'] not in ('rect', 'redondeado', 'nota') else 0) for n in nodos)
    x1 = max(n['x'] + n['w'] for n in nodos)
    y1 = max(n['y'] + n['h'] for n in nodos)
    return x0, y0, max(1, x1 - x0), max(1, y1 - y0)


def elemento_organizador(datos, estilo, k=0):
    """El elemento «organizador» de una escena con el mapa, centrado y del tamaño que quepa."""
    _x, _y, bw, bh = _caja(datos)
    bw, bh = bw + 40, bh + 40
    esc = min(1440 / bw, 760 / bh)
    w, h = round(bw * esc), round(bh * esc)
    efecto = 'dibujar' if estilo == 'pizarra' else 'ninguno' if estilo == 'lienzo' else 'partes'
    pasos = len(datos.get('nodos', [])) + len(datos.get('enlaces', []))
    return {'id': f'o{k}', 'tipo': 'organizador', 'x': (P.ANCHO - w) / 2, 'y': max(40, (P.ALTO - h) / 2 + 30), 'w': w, 'h': h,
            'mapa': datos, 'entrada': {'efecto': efecto, 'dur': min(30, max(2, pasos * (0.7 if efecto == 'dibujar' else 0.35))),
                                       'retraso': 0, 'junto': False}}


@require_POST
@vista
def a_presentacion(request, a, pk):
    """Lleva el mapa a una presentación (una escena nueva al final) o crea una presentación con él."""
    m = _mio(request, a, pk)
    datos = _limpiar(m.datos)
    destino = request.POST.get('presentacion') or 'nueva'
    if destino == 'nueva':
        estilo = request.POST.get('estilo') if request.POST.get('estilo') in P.ESTILOS else 'diapositivas'
        p = Presentacion.objects.create(propietario=request.user, colegio=a.colegio, titulo=m.titulo[:120], estilo=estilo,
                                        contenido=P.plantilla(estilo, 'en_blanco', m.titulo))
    else:
        p = get_object_or_404(Presentacion, pk=destino if str(destino).isdigit() else 0, propietario=request.user, colegio=a.colegio)
    contenido = P.limpiar(p.contenido, p.estilo)
    escenas = contenido['escenas']
    if destino == 'nueva' and len(escenas) == 1 and len(escenas[0]['elementos']) <= 1:
        escenas.pop()                                   # la escena vacía de la plantilla
    ultima = escenas[-1] if escenas else None
    titulo = {'id': 'tm', 'tipo': 'texto', 'x': 100, 'y': 20, 'w': 1400, 'h': 80, 'texto': m.titulo, 'tam': 56, 'negrita': True,
              'alinear': 'center', 'fuente': contenido['tema']['fuente_titulo'],
              'entrada': {'efecto': 'dibujar' if p.estilo == 'pizarra' else 'aparecer', 'dur': 1.5}}
    org = elemento_organizador(datos, p.estilo)
    org['y'] = max(org['y'], 110)
    org['h'] = min(org['h'], P.ALTO - org['y'] - 20)
    escenas.append({'id': f's{len(escenas)}m{m.pk}'[:24], 'titulo': m.titulo, 'x': (ultima['x'] + 1800) if ultima else 0,
                    'y': ultima['y'] if ultima else 0, 'escala': 1, 'elementos': [titulo, org], 'espera': 3})
    p.contenido = P.limpiar(contenido, p.estilo)
    p.version += 1
    p.save()
    messages.success(request, f'«{m.titulo}» quedó en una escena nueva de «{p.titulo}».')
    return redirect(reverse('materiales:presentacion_editor', args=[p.pk]) + f'?escena={len(p.contenido["escenas"]) - 1}')


@require_POST
@vista
def imagen_guardar(request, a):
    """Un mapa como imagen PNG del docente para las plantillas de documentos (nueva, o la misma si lo está editando).
    El navegador manda el PNG ya dibujado y el mapa, para poder volver a editarlo."""
    d = _json(request)
    if d is None:
        return JsonResponse({'ok': False, 'error': 'Los datos no llegaron bien.'}, status=400)
    crudo = str(d.get('png') or '')
    if not crudo.startswith('data:image/png;base64,'):
        return JsonResponse({'ok': False, 'error': 'No llegó la imagen del mapa.'}, status=400)
    try:
        datos_png = base64.b64decode(crudo.split(',', 1)[1], validate=True)
    except (ValueError, IndexError):
        return JsonResponse({'ok': False, 'error': 'La imagen llegó dañada.'}, status=400)
    if len(datos_png) > LIM_IMAGEN:
        return JsonResponse({'ok': False, 'error': 'El mapa pesa demasiado como imagen.'}, status=400)
    from PIL import Image as PILImage
    try:
        im = PILImage.open(io.BytesIO(datos_png))
        im.verify()
        im = PILImage.open(io.BytesIO(datos_png))
        if im.format != 'PNG' or im.size[0] > 4100 or im.size[1] > 4100:
            raise ValueError
        ancho, alto = im.size
    except Exception:
        return JsonResponse({'ok': False, 'error': 'La imagen del mapa no es válida.'}, status=400)
    mapa = _limpiar(d.get('mapa'))
    if not mapa['nodos']:
        return JsonResponse({'ok': False, 'error': 'El mapa está vacío.'}, status=400)
    img = None
    if d.get('imagen'):
        img = Imagen.objects.filter(pk=d['imagen'] if str(d['imagen']).isdigit() else 0, propietario=request.user,
                                    mapa__isnull=False).first()
    antes = img.peso if img else 0
    if a.usado() - antes + len(datos_png) > a.cuota():
        return JsonResponse({'ok': False, 'error': f'Su nube está llena ({round(a.cuota() / MB)} MB).'}, status=400)
    if img is None:
        img = Imagen(propietario=request.user)
    elif img.archivo:
        img.archivo.delete(save=False)
    img.ancho, img.alto, img.peso, img.mapa = ancho, alto, len(datos_png), mapa
    img.archivo.save('mapa.png', ContentFile(datos_png), save=False)
    img.save()
    return JsonResponse({'ok': True, 'id': img.pk, 'mapa': mapa, 'nube': _nube(a),
                         'url': request.build_absolute_uri(f'/materiales/imagen/{img.pk}/') + f'?v={img.peso}'})
