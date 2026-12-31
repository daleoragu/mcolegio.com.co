from django.db import migrations


def cargar(apps, schema_editor):
    """64 preguntas propias más: cuatro de didáctica y evaluación por cada unidad de área y orientación."""
    from concurso.banco import BANCO_5, cargar_base
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=BANCO_5)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0054_banco_4"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
