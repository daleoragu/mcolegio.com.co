"""Lista los videos de pizarra del concurso y los deja en JSON para exportarlos a MP4 (YouTube).

    python manage.py videos_concurso                 # lista: tema, escenas y preguntas
    python manage.py videos_concurso --json carpeta  # un archivo por video para concurso/herramientas/exportar_video.js
"""
import json
import re
import unicodedata
from pathlib import Path

from django.core.management.base import BaseCommand

from concurso import videos as V


def _nombre(v):
    t = unicodedata.normalize('NFKD', f'{v["seccion"]}-{v["tema"]}').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')[:60]


class Command(BaseCommand):
    help = 'Lista los videos de pizarra del concurso o los exporta a JSON.'

    def add_arguments(self, parser):
        parser.add_argument('--json', help='Carpeta donde escribir un .json por video.')
        parser.add_argument('--solo', help='Solo los temas que contengan este texto.')

    def handle(self, *args, **o):
        carpeta = Path(o['json']) if o.get('json') else None
        if carpeta:
            carpeta.mkdir(parents=True, exist_ok=True)
        for i, v in enumerate(V.guiones()):
            if o.get('solo') and o['solo'].lower() not in f'{v["seccion"]} {v["tema"]}'.lower():
                continue
            contenido, preguntas, narracion, sin_sub = V.presentacion(v, i)
            self.stdout.write(f'{_nombre(v)}: {len(contenido["escenas"])} escenas, {len(preguntas)} preguntas')
            if carpeta:
                datos = {'titulo': v['titulo'], 'seccion': v['seccion'], 'tema': v['tema'], 'pizarra': contenido,
                         'preguntas': preguntas, 'narracion': narracion, 'sin_sub': sin_sub}
                (carpeta / f'{_nombre(v)}.json').write_text(json.dumps(datos, ensure_ascii=False), encoding='utf-8')
