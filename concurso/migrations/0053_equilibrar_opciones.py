import json

from django.db import migrations


def equilibrar(apps, schema_editor):
    """Reescribe las opciones de los lotes comunes y de áreas para que la correcta no se delate por ser la más larga."""
    from concurso.banco import AREAS_2, AREAS_3, COMUNES
    Pregunta = apps.get_model('concurso', 'Pregunta')
    for archivo in (COMUNES, AREAS_2, AREAS_3):
        for q in json.loads(archivo.read_text(encoding='utf-8')):
            o = q['opciones']
            Pregunta.objects.filter(clave=q['clave']).update(opcion_a=o[0], opcion_b=o[1], opcion_c=o[2], opcion_d=o[3])


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0052_banco_pedagogica_2"),
    ]

    operations = [
        migrations.RunPython(equilibrar, migrations.RunPython.noop),
    ]
