from django.db import migrations


def cargar(apps, schema_editor):
    """64 preguntas propias más: dos temas de cada unidad por área y de orientación, dos preguntas por tema."""
    from concurso.banco import BANCO_6, cargar_base
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=BANCO_6)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0055_banco_5"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
