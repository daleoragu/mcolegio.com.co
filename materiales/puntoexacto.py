"""Del cuadernillo a PuntoExacto: el examen con su clave, listo para imprimir las hojas y calificar con la cámara."""
import datetime

from django.db import transaction

from . import bloques as B

LETRAS = 'ABCDEFGH'


def preguntas_para_hoja(contenido):
    """[(número, opciones, letra correcta, control)] o un error en palabras.

    En la hoja de burbujas solo caben preguntas de selección con una respuesta (y verdadero o falso,
    que va como A = Verdadero, B = Falso)."""
    salida, problemas, n = [], [], 0
    for b in contenido.get('bloques', []):
        if b.get('tipo') != 'pregunta':
            continue
        if b.get('modo') == 'hoja':
            problemas.append('las hojas sobre un PDF no van en la hoja de burbujas')
            continue
        n += 1
        modo = b.get('modo')
        if modo == 'vf':
            salida.append((n, 2, 'A' if b.get('valor') else 'B', bool(b.get('control'))))
        elif modo == 'unica':
            opciones = len(b.get('opciones') or [])
            if opciones < 2:
                problemas.append(f'la {n} tiene menos de dos opciones')
            elif b.get('correcta') is None:
                problemas.append(f'la {n} no tiene marcada la respuesta correcta')
            else:
                salida.append((n, min(opciones, 8), LETRAS[b['correcta']], bool(b.get('control'))))
        else:
            problemas.append(f'la {n} es de tipo «{B.MODOS_PREGUNTA.get(modo, modo)}», que no va en la hoja de burbujas')
    if not salida and not problemas:
        problemas.append('el cuadernillo no tiene preguntas')
    return salida, problemas


@transaction.atomic
def sincronizar(doc, request, asignacion=None, grupo=None, periodo=None):
    """Crea (o actualiza) el examen de PuntoExacto del documento. Devuelve (examen, error)."""
    from puntoexacto import calificacion as calif
    from puntoexacto.models import Examen, Pregunta
    contenido = B.limpiar(doc.contenido, B.imagenes_usadas(doc.contenido))
    lista, problemas = preguntas_para_hoja(contenido)
    if problemas:
        return None, 'Revise las preguntas: ' + '; '.join(problemas[:6]) + '.'
    maximo = max(o for _, o, _, _ in lista)
    examen = doc.examen
    if examen is None:
        examen = Examen(titulo=doc.titulo[:160], fecha=datetime.date.today())
        colegio = getattr(request, 'colegio', None)
        if colegio is not None:
            from notas.models import Docente
            from puntoexacto.forms import escala_del_colegio
            examen.colegio = colegio
            examen.docente = Docente.objects.filter(user=request.user, colegio=colegio).first()
            examen.asignacion = asignacion
            examen.periodo = periodo
            escala = escala_del_colegio(colegio)
            if escala:
                examen.nota_minima, examen.nota_maxima = escala
        else:
            from aula.logica import escala_docente
            examen.cuenta = getattr(request.user, 'cuenta_salon', None)
            examen.grupo = grupo
            escala = escala_docente(request.user)
            examen.nota_minima, examen.nota_maxima = escala[0][1], escala[-1][2]
    examen.titulo = doc.titulo[:160]
    examen.numero_preguntas = len(lista)
    examen.numero_opciones = maximo
    examen.save()
    existentes = {p.numero: p for p in examen.preguntas.all()}
    for numero, opciones, letra, control in lista:
        p = existentes.pop(numero, None) or Pregunta(examen=examen, numero=numero)
        p.correcta = letra
        p.es_control = control
        p.numero_opciones = opciones if opciones != maximo else None
        p.save()
    for sobrante in existentes.values():
        sobrante.delete()
    calif.calificar_examen(examen)
    if doc.examen_id != examen.pk:
        doc.examen = examen
        doc.save(update_fields=['examen'])
    return examen, ''


# ---------------------------------------------------------------------------
# Desde PuntoExacto: el examen se escribe en el editor completo de materiales
# ---------------------------------------------------------------------------

def _html_de_texto(texto):
    import html
    partes = [p.strip() for p in (texto or '').split('\n\n') if p.strip()]
    return ''.join('<p>' + html.escape(p).replace('\n', '<br>') + '</p>' for p in partes)


def _bloques_del_cuadernillo(contenido, n_opciones):
    """Los ítems del cuadernillo sencillo (el de antes) como bloques del editor. Devuelve (bloques, imágenes que no pasan)."""
    from .plantillas import _id
    bloques, sin_pasar = [], 0
    if (contenido.get('instrucciones') or '').strip():
        bloques.append({'id': _id(), 'tipo': 'recuadro', 'estilo': 'nota', 'titulo': 'Instrucciones',
                        'html': _html_de_texto(contenido['instrucciones'])})
    for it in contenido.get('items') or []:
        sin_pasar += len(it.get('imagenes') or []) + sum(1 for o in it.get('opciones') or [] if o.get('imagen'))
        if it.get('tipo') == 'texto':
            bloques.append({'id': _id(), 'tipo': 'texto', 'html': _html_de_texto(it.get('texto'))})
            continue
        opciones = [(o.get('texto') or '').strip() or f'Opción {LETRAS[k]}' for k, o in enumerate(it.get('opciones') or [])]
        correcta = it.get('correcta') or ''
        bloques.append({'id': _id(), 'tipo': 'pregunta', 'modo': 'unica', 'enunciado': it.get('enunciado') or '',
                        'opciones': opciones or [f'Opción {L}' for L in LETRAS[:n_opciones]],
                        'correcta': LETRAS.index(correcta) if correcta and correcta in LETRAS[:len(opciones)] else None,
                        'lineas': 0, 'puntos': 1})
    return bloques, sin_pasar


def _bloques_de_la_clave(examen):
    """Sin cuadernillo: una pregunta por cada una del examen, con su respuesta correcta ya marcada."""
    from .plantillas import _id
    claves = {p.numero: p for p in examen.preguntas.all()}
    bloques = [{'id': _id(), 'tipo': 'recuadro', 'estilo': 'nota', 'titulo': 'Instrucciones',
                'html': '<p>Lea cada pregunta con atención y marque una sola respuesta en la hoja de respuestas, '
                        'rellenando completamente el círculo.</p>'}]
    for n in range(1, (examen.numero_preguntas or 0) + 1):
        p = claves.get(n)
        total = (p.numero_opciones if p and p.numero_opciones else None) or examen.numero_opciones or 4
        letra = p.correcta if p else ''
        bloques.append({'id': _id(), 'tipo': 'pregunta', 'modo': 'unica', 'enunciado': '',
                        'opciones': [f'Opción {L}' for L in LETRAS[:total]],
                        'correcta': LETRAS.index(letra) if letra and letra in LETRAS[:total] else None,
                        'control': bool(p and p.es_control), 'lineas': 0, 'puntos': 1})
    return bloques


def documento_para_examen(examen, usuario, colegio):
    """Crea el documento del editor de materiales ligado al examen. Devuelve (documento, imágenes que no se pasaron)."""
    from puntoexacto import cuadernillo as cmod
    from puntoexacto.models import Cuadernillo
    from .models import Documento
    from .plantillas import OPCIONES_CUADERNILLO
    previo = Cuadernillo.objects.filter(examen=examen).first()
    sin_pasar = 0
    if previo and cmod.preguntas_de(cmod.limpiar(previo.contenido)):
        bloques, sin_pasar = _bloques_del_cuadernillo(cmod.limpiar(previo.contenido), examen.numero_opciones or 4)
    else:
        bloques = _bloques_de_la_clave(examen)
    opciones = dict(OPCIONES_CUADERNILLO, portada=False)
    if previo:
        opciones['columnas'] = 2 if cmod.limpiar(previo.contenido).get('columnas') == 2 else 1
    doc = Documento.objects.create(propietario=usuario, colegio=colegio, titulo=examen.titulo[:150], tipo='cuadernillo',
                                   contenido=B.limpiar({'bloques': bloques, 'opciones': opciones}, set()), examen=examen)
    return doc, sin_pasar


def clave_al_guardar(doc):
    """Cada vez que se guarda el documento de un examen, la clave se pone al día con las respuestas marcadas.

    Devuelve lo que se le muestra al docente: {'ok': True, 'n': preguntas} o {'ok': False, 'error': '...'}."""
    from puntoexacto.models import Respuesta
    examen = doc.examen
    contenido = B.limpiar(doc.contenido, B.imagenes_usadas(doc.contenido))
    lista, problemas = preguntas_para_hoja(contenido)
    if problemas:
        return {'ok': False, 'error': 'La clave no se actualizó: ' + '; '.join(problemas[:4]) + '.'}
    if len(lista) < examen.numero_preguntas and Respuesta.objects.filter(hoja__examen=examen).exists():
        return {'ok': False, 'error': f'La clave no se actualizó: el examen ya tiene hojas leídas con {examen.numero_preguntas} '
                                      'preguntas y no se pueden quitar. Puede agregar preguntas al final o anular una en «Clave».'}
    maximo = max(o for _, o, _, _ in lista)
    actuales = [(p.numero, p.numero_opciones or examen.numero_opciones, p.correcta, p.es_control)
                for p in examen.preguntas.order_by('numero')]
    if actuales == list(lista) and examen.numero_preguntas == len(lista) and examen.numero_opciones == maximo:
        return {'ok': True, 'n': len(lista)}           # nada cambió: no se recalifica en cada guardado
    _, error = sincronizar(doc, None)
    return {'ok': False, 'error': error} if error else {'ok': True, 'n': len(lista), 'cambio': True}
