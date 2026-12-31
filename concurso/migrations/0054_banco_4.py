from django.db import migrations


def cargar(apps, schema_editor):
    """64 preguntas propias más para los temas generales con menos preguntas."""
    from concurso.banco import BANCO_4, cargar_base
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=BANCO_4)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0053_equilibrar_opciones"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
