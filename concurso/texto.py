"""Convierte el texto de las guías y documentos en HTML seguro.

Formato sencillo (se escapa todo el HTML primero, así que nada de lo escrito puede inyectar código):
  ## Título            -> subtítulo
  ### Título           -> subtítulo pequeño
  - elemento           -> lista
  1. elemento          -> lista numerada
  > texto              -> recuadro destacado
  ?? pregunta || resp  -> pregunta de práctica con la respuesta desplegable (se intenta antes de mirarla)
  | a | b |            -> tabla (si la segunda fila es |---|---|, la primera es el encabezado)
  **negrita**, *cursiva*, [texto](https://enlace), [texto](/concurso/ruta/interna/)
  Línea en blanco      -> párrafo nuevo
"""
import re

from django.utils.html import escape
from django.utils.safestring import mark_safe

_NEGRITA = re.compile(r'\*\*(.+?)\*\*')
_CURSIVA = re.compile(r'(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])')
_ENLACE = re.compile(r'\[([^\]]{1,200})\]\((https?://[^\s)<>]{1,500})\)')   # se aplica sobre texto ya escapado
# Enlaces dentro del mismo curso (normas, guías, documentos): solo rutas que empiezan por /concurso/, sin barras
# invertidas ni dobles, para que no puedan llevar a otro sitio.
_INTERNO = re.compile(r'\[([^\]]{1,200})\]\((/concurso/[\w\-./?=#]{0,300})\)')
_NUM = re.compile(r'^\d{1,2}[.)]\s+')
_FILA = re.compile(r'^\|.*\|$')
_SEPARADOR = re.compile(r'^\|(\s*:?-{3,}:?\s*\|)+$')


def _enlace(m):
    return f'<a href="{m.group(2)}" target="_blank" rel="noopener noreferrer">{m.group(1)}</a>'


def _interno(m):
    if '//' in m.group(2):
        return m.group(0)
    return f'<a href="{m.group(2)}">{m.group(1)}</a>'


def _linea(t):
    t = _INTERNO.sub(_interno, _ENLACE.sub(_enlace, escape(t)))
    t = _NEGRITA.sub(r'<strong>\1</strong>', t)
    return _CURSIVA.sub(r'<em>\1</em>', t)


def _celdas(fila):
    return [c.strip() for c in fila[1:-1].split('|')]


def _tabla(filas):
    cabeza = ''
    if len(filas) >= 2 and _SEPARADOR.match(filas[1]):
        cabeza = '<thead><tr>' + ''.join(f'<th>{_linea(c)}</th>' for c in _celdas(filas[0])) + '</tr></thead>'
        filas = filas[2:]
    cuerpo = ''.join('<tr>' + ''.join(f'<td>{_linea(c)}</td>' for c in _celdas(f)) + '</tr>' for f in filas)
    return f'<div class="cd-tabla"><table>{cabeza}<tbody>{cuerpo}</tbody></table></div>'


def a_html(texto):
    salida, lista, parrafo, cita, tabla = [], None, [], [], []

    def cerrar():
        nonlocal lista
        if parrafo:
            salida.append('<p>' + '<br>'.join(_linea(x) for x in parrafo) + '</p>')
            parrafo.clear()
        if cita:
            salida.append('<div class="cd-destacado">' + '<br>'.join(_linea(x) for x in cita) + '</div>')
            cita.clear()
        if tabla:
            salida.append(_tabla(tabla))
            tabla.clear()
        if lista:
            salida.append(f'<{lista[0]}>' + ''.join(f'<li>{_linea(x)}</li>' for x in lista[1]) + f'</{lista[0]}>')
            lista = None

    for cruda in (texto or '').replace('\r\n', '\n').split('\n'):
        l = cruda.strip()
        if not l:
            cerrar()
        elif l.startswith('### '):
            cerrar(); salida.append(f'<h4>{_linea(l[4:])}</h4>')
        elif l.startswith('## '):
            cerrar(); salida.append(f'<h3>{_linea(l[3:])}</h3>')
        elif _FILA.match(l) and len(l) > 2:
            if parrafo or lista or cita:
                cerrar()
            tabla.append(l)
        elif l.startswith('?? ') and ' || ' in l:
            cerrar()
            preg, resp = l[3:].split(' || ', 1)
            salida.append(f'<details class="cd-practica"><summary>{_linea(preg)}</summary><div>{_linea(resp)}</div></details>')
        elif l.startswith('> '):
            if parrafo or lista or tabla:
                cerrar()
            cita.append(l[2:])
        elif l.startswith('- ') or _NUM.match(l):
            tipo = 'ul' if l.startswith('- ') else 'ol'
            item = l[2:] if tipo == 'ul' else _NUM.sub('', l)
            if parrafo or cita or tabla or (lista and lista[0] != tipo):
                cerrar()
            if not lista:
                lista = (tipo, [])
            lista[1].append(item)
        else:
            if lista or cita or tabla:
                cerrar()
            parrafo.append(l)
    cerrar()
    return mark_safe('\n'.join(salida))
