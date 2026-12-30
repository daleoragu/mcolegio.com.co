"""Genera guias_base.json a partir de los módulos guias_*.py. Uso: python concurso/datos/generar_guias.py"""
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import guias_basicas, guias_coordinador, guias_general, guias_lenguaje, guias_matematicas, guias_orientacion, guias_pedagogica  # noqa: E402,E501
import guias_preescolar, guias_primaria, guias_ingles, guias_naturales, guias_fisica, guias_quimica  # noqa: E402,E501
import guias_sociales, guias_filosofia, guias_economia, guias_deporte, guias_artistica, guias_tecnologia, guias_etica, guias_religion, guias_comunes  # noqa: E402,E501

todas = guias_general.GUIAS + guias_coordinador.GUIAS[:2] + guias_basicas.GUIAS + guias_matematicas.GUIAS + \
    guias_pedagogica.GUIAS + guias_coordinador.GUIAS[2:] + guias_orientacion.GUIAS + guias_lenguaje.GUIAS + \
    guias_preescolar.GUIAS + guias_primaria.GUIAS + guias_ingles.GUIAS + guias_naturales.GUIAS + \
    guias_fisica.GUIAS + guias_quimica.GUIAS + guias_sociales.GUIAS + guias_filosofia.GUIAS + \
    guias_economia.GUIAS + guias_deporte.GUIAS + guias_artistica.GUIAS + \
    guias_tecnologia.GUIAS + guias_etica.GUIAS + guias_religion.GUIAS + guias_comunes.GUIAS
from guias_ampliacion import AMPLIA  # noqa: E402  (ejemplos, práctica y cierre de las guías más cortas)
salida = []
for i, g in enumerate(todas):
    texto = g['contenido'].strip() + ('\n\n' + AMPLIA[g['clave']].strip() if g['clave'] in AMPLIA else '')
    salida.append({'clave': g['clave'], 'rutas': g.get('rutas', []), 'seccion': g['seccion'], 'tema': g.get('tema', ''),
                   'titulo': g['titulo'], 'resumen': g.get('resumen', ''), 'contenido': texto + '\n',
                   'orden': g.get('orden', 10 + i)})
claves = [g['clave'] for g in salida]
assert len(claves) == len(set(claves)), 'claves repetidas'
assert set(AMPLIA) <= set(claves), set(AMPLIA) - set(claves)
(AQUI / 'guias_base.json').write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(salida), 'guías')
