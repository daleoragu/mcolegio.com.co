"""Las clases .d-flex, .d-block… de Bootstrap llevan !important y le ganan al atributo «hidden»: un aviso con las dos
cosas se ve siempre. Aquí se revisa que toda plantilla que las junte tenga su regla «#id[hidden]{display:none !important}»."""
import re
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

ETIQUETA = re.compile(r'<[a-zA-Z](?:"[^"]*"|\'[^\']*\'|\{%.*?%\}|\{\{.*?\}\}|[^<>"\'])*>', re.S)
MUESTRA = re.compile(r'\bd-(?:flex|block|grid|inline|inline-flex|inline-block|table)\b')


def sin_ocultar(texto):
    malas = []
    for m in ETIQUETA.finditer(texto):
        t = m.group(0)
        clase = re.search(r'\bclass="([^"]*)"', t)
        if not clase or not MUESTRA.search(clase.group(1)) or not re.search(r'\shidden(?=[\s>])', re.sub(r'"[^"]*"', '""', t)):
            continue
        pk = re.search(r'\bid="([\w-]+)"', t)
        if not pk or not re.search(r'#' + pk.group(1) + r'\[hidden\]\s*\{\s*display:\s*none\s*!important', texto):
            malas.append(t[:120])
    return malas


class PlantillasOcultasTests(SimpleTestCase):
    def test_detecta_el_caso(self):
        self.assertTrue(sin_ocultar('<div class="alert d-flex" id="x" hidden>a</div>'))
        self.assertFalse(sin_ocultar('<style>#x[hidden]{display:none !important}</style><div class="alert d-flex" id="x" hidden>a</div>'))
        self.assertFalse(sin_ocultar('<div class="d-flex" aria-hidden="true">a</div>'))

    def test_ninguna_plantilla(self):
        malas = {}
        for ruta in Path(settings.BASE_DIR).glob('**/templates/**/*.html'):
            if 'node_modules' in ruta.parts:
                continue
            m = sin_ocultar(ruta.read_text(encoding='utf-8'))
            if m:
                malas[str(ruta.relative_to(settings.BASE_DIR))] = m
        self.assertEqual(malas, {})
