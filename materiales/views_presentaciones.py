"""Mis presentaciones: lista, editor, modo presentación, enlace para compartir, envío al aula y exportar.

El dibujo y la animación los hace el navegador (static/materiales/presentaciones/motor.js). Las imágenes y los
audios se sirven desde aquí mismo (no con el enlace firmado del Space), para que el navegador pueda grabar el video
del canvas sin que quede «contaminado» por archivos de otro dominio.
"""
import json
import mimetypes

from django.contrib import messages
from django.core.files.base import ContentFile
from django.http import Http404, HttpResponse, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.text import slugify
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.views.decorators.http import require_POST

from . import guion as G
from . import narracion
from . import presentaciones as P
from .models import AudioPresentacion, Imagen, Presentacion, VozGuardada
from .views import MB, _nube, vista

MAX_AUDIO = 15 * MB
MAX_PAGINA = 4 * MB
MAX_DOCUMENTO = 10 * MB
XLSX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
DOCX = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'


def _mias(request, a):
    return Presentacion.objects.filter(propietario=request.user, colegio=a.colegio)


def _mia(request, a, pk):
    return get_object_or_404(_mias(request, a), pk=pk)


def _datos_audio(presentacion):
    ids = P.audios_usados(presentacion.contenido)
    return {str(x.pk): x.duracion for x in AudioPresentacion.objects.filter(pk__in=ids, propietario=presentacion.propietario)}


def _contexto_motor(presentacion, base_url):
    return {'contenido': P.limpiar(presentacion.contenido, presentacion.estilo), 'base': base_url,
            'audios': _datos_audio(presentacion)}


# ---------------------------------------------------------------------------
# Lista y creación
# ---------------------------------------------------------------------------
@vista
def lista(request, a):
    return render(request, 'materiales/presentaciones.html', {
        'base': a.base, 'acceso': a, 'presentaciones': _mias(request, a),
        'estilos': Presentacion.ESTILOS, 'plantillas': P.PLANTILLAS.items(), 'aulas': a.aulas(),
    })


@require_POST
@vista
def crear(request, a):
    estilo = request.POST.get('estilo')
    estilo = estilo if estilo in P.ESTILOS else 'diapositivas'
    # Se escoge solo el tipo; el nombre se escribe ya dentro del editor
    titulo = (request.POST.get('titulo') or '').strip()[:120] or TITULO_NUEVA
    nombre = request.POST.get('plantilla')
    nombre = nombre if nombre in P.PLANTILLAS else 'en_blanco'
    p = Presentacion.objects.create(propietario=request.user, colegio=a.colegio, titulo=titulo, estilo=estilo,
                                    contenido=P.plantilla(estilo, nombre, titulo))
    return redirect(reverse('materiales:presentacion_editor', args=[p.pk]) + '?nueva=1')


TITULO_NUEVA = 'Presentación sin título'


@require_POST
@vista
def desde_documento(request, a):
    """Una presentación nueva desde un Word, un PDF, un texto pegado o la plantilla de guion en Excel: cada título
    abre una escena, en pantalla quedan las ideas cortas y el texto completo queda como guion para narrar."""
    estilo = request.POST.get('estilo')
    estilo = estilo if estilo in P.ESTILOS else 'pizarra'
    titulo = (request.POST.get('titulo') or '').strip()[:120]
    archivo, texto = request.FILES.get('archivo'), (request.POST.get('texto') or '').strip()
    try:
        if archivo is not None:
            if archivo.size > MAX_DOCUMENTO:
                raise G.ErrorGuion('El archivo pasa de 10 MB.')
            titulo, estilo, contenido = G.desde_archivo(archivo.name, archivo.read(), estilo, titulo)
        elif texto:
            titulo, estilo, contenido = G.desde_archivo('texto.txt', texto[:200000].encode('utf-8'), estilo, titulo)
        else:
            raise G.ErrorGuion('Suba un archivo o pegue un texto.')
    except G.ErrorGuion as e:
        messages.error(request, str(e))
        return redirect('materiales:presentaciones')
    p = Presentacion.objects.create(propietario=request.user, colegio=a.colegio, titulo=(titulo or 'Mi presentación')[:120],
                                    estilo=estilo, contenido=contenido)
    n = len(contenido['escenas'])
    messages.success(request, f'Se armaron {n} escena{"s" if n != 1 else ""} con su guion. Revise los textos y use «Narrar» '
                              'para que la presentación se lea sola.')
    return redirect('materiales:presentacion_editor', pk=p.pk)


@vista
def plantilla_guion(request, a):
    return _descarga(G.plantilla_excel(), XLSX, 'plantilla-guion-presentacion.xlsx')


@require_POST
@vista
def duplicar(request, a, pk):
    p = _mia(request, a, pk)
    copia = Presentacion.objects.create(propietario=request.user, colegio=a.colegio, titulo=f'{p.titulo} (copia)'[:120],
                                        estilo=p.estilo, contenido=p.contenido)
    messages.success(request, f'Se hizo una copia de «{p.titulo}».')
    return redirect('materiales:presentacion_editor', pk=copia.pk)


@require_POST
@vista
def eliminar(request, a, pk):
    p = _mia(request, a, pk)
    titulo = p.titulo
    p.delete()
    messages.success(request, f'Se eliminó «{titulo}».')
    return redirect('materiales:presentaciones')


# ---------------------------------------------------------------------------
# Editor
# ---------------------------------------------------------------------------
@vista
def editor(request, a, pk):
    p = _mia(request, a, pk)
    base = reverse('materiales:presentacion_editor', args=[p.pk])
    imagenes = list(Imagen.objects.filter(propietario=request.user, grafica__isnull=True)
                    .order_by('-creada').values('pk', 'ancho', 'alto')[:80])
    return render(request, 'materiales/presentacion_editor.html', {
        'base': a.base, 'acceso': a, 'p': p, 'motor': _contexto_motor(p, base), 'nube': _nube(a),
        'estilos': Presentacion.ESTILOS, 'fuentes': P.FUENTES, 'papeles': P.PAPELES, 'manos': P.MANOS,
        'imagenes': imagenes, 'aulas': a.aulas(), 'voz_premium': narracion.estado(request.user),
        'mis_voces': [v.datos() for v in VozGuardada.objects.filter(propietario=request.user)],
        'otras': _mias(request, a).exclude(pk=p.pk).order_by('-actualizado').only('pk', 'titulo', 'estilo')[:40],
        'nueva': request.GET.get('nueva') == '1',
        'enlace': request.build_absolute_uri(reverse('materiales:presentacion_publica', args=[p.token])) if p.token else '',
    })


@require_POST
@vista
def guardar(request, a, pk):
    p = _mia(request, a, pk)
    try:
        datos = json.loads(request.body or b'{}')
    except ValueError:
        return JsonResponse({'ok': False, 'error': 'Los datos no llegaron bien.'}, status=400)
    version = datos.get('version')
    if version is not None and str(version) != str(p.version) and not datos.get('forzar'):
        return JsonResponse({'ok': False, 'conflicto': True, 'version': p.version,
                             'error': 'La presentación se cambió en otra ventana. Recargue para ver la última versión.'},
                            status=409)
    estilo = datos.get('estilo') if datos.get('estilo') in P.ESTILOS else p.estilo
    contenido = P.limpiar(datos.get('contenido'), estilo)
    # Solo imágenes y audios del propio docente.
    propias = set(Imagen.objects.filter(propietario=request.user, pk__in=P.imagenes_usadas(contenido))
                  .values_list('pk', flat=True))
    audios = set(AudioPresentacion.objects.filter(propietario=request.user, pk__in=P.audios_usados(contenido))
                 .values_list('pk', flat=True))
    for esc in contenido['escenas']:
        esc['elementos'] = [el for el in esc['elementos'] if el['tipo'] != 'imagen' or el['imagen'] in propias]
        if esc['voz'] not in audios:
            esc['voz'] = None
        for el in esc['elementos']:
            if el.get('voz') and el['voz'] not in audios:
                del el['voz']
        if esc.get('sonidos'):
            esc['sonidos'] = [x for x in esc['sonidos'] if x['audio'] in audios]
    if contenido['musica']['audio'] not in audios:
        contenido['musica']['audio'] = None
    p.contenido, p.estilo = contenido, estilo
    titulo = (datos.get('titulo') or '').strip()[:120]
    if titulo:
        p.titulo = titulo
    p.version += 1
    p.save()
    return JsonResponse({'ok': True, 'version': p.version, 'contenido': contenido})


def _servir(archivo, tipo=None):
    with archivo.open('rb') as f:
        datos = f.read()
    tipo = tipo or mimetypes.guess_type(archivo.name)[0] or 'application/octet-stream'
    r = HttpResponse(datos, content_type=tipo)
    r['Cache-Control'] = 'private, max-age=3600'
    return r


@vista
def imagen(request, a, pk, img):
    """Una imagen del docente, servida desde mcolegio (así el canvas puede grabarse como video)."""
    _mia(request, a, pk)
    return _servir(get_object_or_404(Imagen, pk=img, propietario=request.user).archivo)


@vista
def audio(request, a, pk, aud):
    _mia(request, a, pk)
    x = get_object_or_404(AudioPresentacion, pk=aud, propietario=request.user)
    return _servir(x.archivo, x.tipo_mime)


@require_POST
@vista
def audio_subir(request, a):
    """La voz grabada de una escena (o la música de fondo). Cuenta en la nube del docente."""
    archivo = request.FILES.get('audio')
    if archivo is None:
        return JsonResponse({'ok': False, 'error': 'No llegó ningún audio.'}, status=400)
    if archivo.size > MAX_AUDIO:
        return JsonResponse({'ok': False, 'error': 'El audio pasa de 15 MB.'}, status=400)
    tipo = (archivo.content_type or '').split(';')[0].strip().lower()
    if not tipo.startswith('audio/') and tipo != 'video/webm':
        return JsonResponse({'ok': False, 'error': 'Ese archivo no es un audio.'}, status=400)
    if a.usado() + archivo.size > a.cuota():
        return JsonResponse({'ok': False, 'error': f'Su nube está llena ({round(a.cuota() / MB)} MB).'}, status=400)
    try:
        duracion = max(0.0, min(3600.0, float(request.POST.get('duracion') or 0)))
    except ValueError:
        duracion = 0.0
    ext = {'audio/webm': '.webm', 'video/webm': '.webm', 'audio/ogg': '.ogg', 'audio/mpeg': '.mp3', 'audio/mp3': '.mp3',
           'audio/mp4': '.m4a', 'audio/x-m4a': '.m4a', 'audio/wav': '.wav', 'audio/x-wav': '.wav'}.get(tipo, '.webm')
    x = AudioPresentacion(propietario=request.user, tipo_mime=tipo if tipo.startswith('audio/') else 'audio/webm',
                          peso=archivo.size, duracion=duracion)
    x.archivo.save(f'audio{ext}', ContentFile(archivo.read()), save=False)
    x.save()
    return JsonResponse({'ok': True, 'id': x.pk, 'duracion': duracion, 'nube': _nube(a)})


@require_POST
@vista
def narrar(request, a):
    """Narración premium: el guion de una escena leído por ElevenLabs. Queda como audio del docente (cuenta en su
    nube) y se usa como voz de la escena, igual que una grabación."""
    try:
        datos = json.loads(request.body or b'{}')
    except ValueError:
        datos = {}
    texto, voz = str(datos.get('texto') or '')[:narracion.MAX_TEXTO], str(datos.get('voz') or '')
    if a.usado() + 2 * MB > a.cuota():
        return JsonResponse({'ok': False, 'error': f'Su nube está llena ({round(a.cuota() / MB)} MB).'}, status=400)
    try:
        mp3, duracion, quedan = narracion.narrar(request.user, texto, voz)
    except narracion.ErrorVoz as e:
        return JsonResponse({'ok': False, 'error': str(e)}, status=400)
    x = AudioPresentacion(propietario=request.user, tipo_mime='audio/mpeg', peso=len(mp3), duracion=duracion)
    x.archivo.save('voz.mp3', ContentFile(mp3), save=False)
    x.save()
    return JsonResponse({'ok': True, 'id': x.pk, 'duracion': duracion, 'quedan': quedan, 'nube': _nube(a)})


BASES_VOZ = ('claude', 'ald', 'sharvard-f', 'sharvard-m', 'davefx', 'daniela')
EFECTOS_VOZ = ('', 'robot', 'marciano', 'megafono', 'radio', 'cueva')
MAX_VOCES = 30


@require_POST
@vista
def voz_guardar(request, a):
    """Guarda una voz de «Mis voces» (solo la receta: voz base, tono, ritmo y efecto)."""
    try:
        d = json.loads(request.body or b'{}')
    except ValueError:
        d = {}
    d = d if isinstance(d, dict) else {}
    nombre = ' '.join(str(d.get('nombre') or '').split())[:40]
    if not nombre:
        return JsonResponse({'ok': False, 'error': 'Escriba un nombre para la voz.'}, status=400)
    if VozGuardada.objects.filter(propietario=request.user).count() >= MAX_VOCES:
        return JsonResponse({'ok': False, 'error': f'Ya tiene {MAX_VOCES} voces guardadas. Elimine alguna para crear otra.'}, status=400)
    v = VozGuardada.objects.create(
        propietario=request.user, nombre=nombre, base=d.get('base') if d.get('base') in BASES_VOZ else 'claude',
        tono=P._num(d.get('tono'), 0.6, 1.8, 1), vel=P._num(d.get('vel'), 0.6, 1.6, 1),
        efecto=d.get('efecto') if d.get('efecto') in EFECTOS_VOZ else '')
    return JsonResponse({'ok': True, 'voz': v.datos()})


@require_POST
@vista
def voz_eliminar(request, a, pk):
    get_object_or_404(VozGuardada, pk=pk, propietario=request.user).delete()
    return JsonResponse({'ok': True})


# ---------------------------------------------------------------------------
# Presentar, compartir y enviar al aula
# ---------------------------------------------------------------------------
@vista
def presentar(request, a, pk):
    p = _mia(request, a, pk)
    return render(request, 'materiales/presentacion_ver.html', {
        'p': p, 'motor': _contexto_motor(p, reverse('materiales:presentacion_editor', args=[p.pk])),
        'es_docente': True, 'volver': reverse('materiales:presentacion_editor', args=[p.pk]),
    })


@require_POST
@vista
def compartir(request, a, pk):
    p = _mia(request, a, pk)
    activar = request.POST.get('activar') == '1'
    if activar:
        p.asegurar_token()
    p.publica = activar
    p.save(update_fields=['token', 'publica'])
    enlace = request.build_absolute_uri(reverse('materiales:presentacion_publica', args=[p.token])) if p.token else ''
    return JsonResponse({'ok': True, 'publica': p.publica, 'enlace': enlace if p.publica else ''})


@require_POST
@vista
def enviar(request, a, pk):
    """La deja en el material de una o varias clases (con el enlace para verla, que se activa solo)."""
    from aula import logica
    from aula.models import Material
    p = _mia(request, a, pk)
    mias = {x.pk: x for x in a.aulas()}
    elegidas = [mias[int(x)] for x in request.POST.getlist('aulas') if x.isdigit() and int(x) in mias]
    if not elegidas:
        messages.warning(request, 'Escoja al menos una clase.')
        return redirect('materiales:presentacion_editor', pk=p.pk)
    p.asegurar_token()
    p.publica = True
    enlace = request.build_absolute_uri(reverse('materiales:presentacion_publica', args=[p.token]))
    enviados = dict(p.enviados or {})
    nuevas = []
    for aula in elegidas:
        previo = Material.objects.filter(pk=enviados.get(str(aula.pk)), aula=aula).first()
        if previo is not None:
            previo.titulo, previo.enlace = p.titulo[:150], enlace
            previo.save(update_fields=['titulo', 'enlace'])
            continue
        m = Material.objects.create(aula=aula, titulo=p.titulo[:150], tipo='enlace', enlace=enlace,
                                    descripcion='Presentación', unidad='Presentaciones')
        enviados[str(aula.pk)] = m.pk
        nuevas.append(getattr(aula, 'titulo', str(aula)))
        logica.avisar_estudiantes(aula, f'{getattr(aula, "titulo", "Su clase")}: nueva presentación «{p.titulo}» 🎬',
                                  enlace)
    p.enviados = enviados
    p.save(update_fields=['token', 'publica', 'enviados'])
    messages.success(request, ('Enviada a ' + ', '.join(nuevas) + '. ' if nuevas else '') +
                     'Sus estudiantes la ven en el material de la clase.')
    return redirect('materiales:presentacion_editor', pk=p.pk)


def _publica(token):
    p = Presentacion.objects.filter(token=token, publica=True).first()
    if p is None:
        raise Http404
    return p


@xframe_options_sameorigin
def publica(request, token):
    """Verla sin cuenta, con el enlace que dio el docente."""
    p = _publica(token)
    return render(request, 'materiales/presentacion_ver.html', {
        'p': p, 'motor': _contexto_motor(p, reverse('materiales:presentacion_publica', args=[token])),
        'es_docente': request.user.is_authenticated and request.user.pk == p.propietario_id,
    })


def publica_imagen(request, token, img):
    p = _publica(token)
    if img not in P.imagenes_usadas(p.contenido):
        raise Http404
    return _servir(get_object_or_404(Imagen, pk=img, propietario=p.propietario).archivo)


def publica_audio(request, token, aud):
    p = _publica(token)
    if aud not in P.audios_usados(p.contenido):
        raise Http404
    x = get_object_or_404(AudioPresentacion, pk=aud, propietario=p.propietario)
    return _servir(x.archivo, x.tipo_mime)


# ---------------------------------------------------------------------------
# Exportar
# ---------------------------------------------------------------------------
def _descarga(datos, tipo, nombre):
    r = HttpResponse(datos, content_type=tipo)
    r['Content-Disposition'] = f'attachment; filename="{nombre}"'
    return r


def _nombre(p, ext):
    return f'{slugify(p.titulo)[:60] or "presentacion"}.{ext}'


@vista
def word(request, a, pk):
    """El guion en Word: qué se ve y qué se lee en cada escena."""
    p = _mia(request, a, pk)
    return _descarga(G.a_word(p, _datos_audio(p)), DOCX, _nombre(p, 'docx'))


@vista
def excel(request, a, pk):
    """El guion en Excel, para editarlo y volverlo a subir."""
    p = _mia(request, a, pk)
    return _descarga(G.a_excel(p), XLSX, _nombre(p, 'xlsx').replace('.xlsx', '-guion.xlsx'))


@require_POST
@vista
def guion_subir(request, a, pk):
    """El Excel del guion, de vuelta: actualiza el guion, quién lee, los segundos, la transición y los textos de las
    escenas con ID; las filas nuevas se agregan al final."""
    p = _mia(request, a, pk)
    archivo = request.FILES.get('archivo')
    if archivo is None or archivo.size > MAX_DOCUMENTO:
        return JsonResponse({'ok': False, 'error': 'Suba el Excel del guion (máximo 10 MB).'}, status=400)
    try:
        _titulo, _estilo, filas = G.leer_excel(archivo.read())
        contenido, cambiadas, nuevas = G.actualizar(p.contenido, filas, p.estilo)
    except G.ErrorGuion as e:
        return JsonResponse({'ok': False, 'error': str(e)}, status=400)
    p.contenido = contenido
    p.version += 1
    p.save()
    return JsonResponse({'ok': True, 'cambiadas': cambiadas, 'nuevas': nuevas, 'version': p.version})


@require_POST
@vista
def pptx(request, a, pk):
    """PowerPoint editable. Los íconos llegan ya dibujados (PNG) desde el navegador: icono_<escena>__<elemento>; los
    mapas de Mappo llegan como geometría (JSON de Mappo.aPptx) para armarlos con figuras nativas:
    organizador_<escena>__<elemento>."""
    p = _mia(request, a, pk)
    pngs, organizadores = {}, {}
    for clave, archivo in request.FILES.items():
        if clave.startswith('fondo_') and archivo.size <= MAX_PAGINA:
            pngs[f'{clave[6:]}/fondo'] = archivo.read()
        elif clave.startswith('icono_') and '__' in clave and archivo.size <= MAX_PAGINA:
            escena, elemento = clave[6:].split('__', 1)
            pngs[f'{escena}/{elemento}'] = archivo.read()
        elif clave.startswith('organizador_') and '__' in clave and archivo.size <= MAX_PAGINA:
            escena, elemento = clave[12:].split('__', 1)
            try:
                organizadores[f'{escena}/{elemento}'] = json.loads(archivo.read().decode('utf-8'))
            except (ValueError, UnicodeDecodeError):
                pass
    usadas = P.imagenes_usadas(p.contenido)
    imagenes = {x.pk: x for x in Imagen.objects.filter(propietario=request.user, pk__in=usadas)}

    def leer(img_id):
        x = imagenes.get(img_id)
        if x is None:
            return None
        with x.archivo.open('rb') as f:
            return f.read()
    datos = P.a_pptx(p, leer, pngs, organizadores)
    return _descarga(datos, 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
                     _nombre(p, 'pptx'))


@require_POST
@vista
def pdf(request, a, pk):
    """PDF con una página por escena; las páginas llegan dibujadas desde el navegador (pagina_0, pagina_1…)."""
    p = _mia(request, a, pk)
    paginas = []
    for k in range(P.MAX_ESCENAS):
        archivo = request.FILES.get(f'pagina_{k}')
        if archivo is None:
            break
        if archivo.size > MAX_PAGINA or (archivo.content_type or '') not in ('image/jpeg', 'image/png'):
            return JsonResponse({'ok': False, 'error': 'Una página no llegó bien.'}, status=400)
        paginas.append(archivo.read())
    if not paginas:
        return JsonResponse({'ok': False, 'error': 'No llegaron páginas.'}, status=400)
    return _descarga(P.a_pdf(paginas), 'application/pdf', _nombre(p, 'pdf'))
