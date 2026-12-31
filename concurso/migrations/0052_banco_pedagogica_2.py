from django.db import migrations


def cargar(apps, schema_editor):
    """40 preguntas propias más de saberes pedagógicos, sobre todo en los temas con menos preguntas."""
    from concurso.banco import PEDAGOGICA_2, cargar_base
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=PEDAGOGICA_2)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0051_banco_areas_3"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
