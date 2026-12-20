"""Convierte el texto de las guías y documentos en HTML seguro.

Formato sencillo (se escapa todo el HTML primero, así que nada de lo escrito puede inyectar código):
  ## Título            -> subtítulo
  ### Título           -> subtítulo pequeño
  - elemento           -> lista
  1. elemento          -> lista numerada
  > texto              -> recuadro destacado
  **negrita**, *cursiva*, [texto](https://enlace)
  Línea en blanco      -> párrafo nuevo
"""
import re

from django.utils.html import escape
from django.utils.safestring import mark_safe

_NEGRITA = re.compile(r'\*\*(.+?)\*\*')
_CURSIVA = re.compile(r'(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])')
_ENLACE = re.compile(r'\[([^\]]{1,200})\]\((https?://[^\s)<>]{1,500})\)')   # se aplica sobre texto ya escapado
_NUM = re.compile(r'^\d{1,2}[.)]\s+')


def _enlace(m):
    return f'<a href="{m.group(2)}" target="_blank" rel="noopener noreferrer">{m.group(1)}</a>'


def _linea(t):
    t = _ENLACE.sub(_enlace, escape(t))
    t = _NEGRITA.sub(r'<strong>\1</strong>', t)
    return _CURSIVA.sub(r'<em>\1</em>', t)


def a_html(texto):
    salida, lista, parrafo, cita = [], None, [], []

    def cerrar():
        nonlocal lista
        if parrafo:
            salida.append('<p>' + '<br>'.join(_linea(x) for x in parrafo) + '</p>')
            parrafo.clear()
        if cita:
            salida.append('<div class="cd-destacado">' + '<br>'.join(_linea(x) for x in cita) + '</div>')
            cita.clear()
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
        elif l.startswith('> '):
            if parrafo or lista:
                cerrar()
            cita.append(l[2:])
        elif l.startswith('- ') or _NUM.match(l):
            tipo = 'ul' if l.startswith('- ') else 'ol'
            item = l[2:] if tipo == 'ul' else _NUM.sub('', l)
            if parrafo or cita or (lista and lista[0] != tipo):
                cerrar()
            if not lista:
                lista = (tipo, [])
            lista[1].append(item)
        else:
            if lista or cita:
                cerrar()
            parrafo.append(l)
    cerrar()
    return mark_safe('\n'.join(salida))
