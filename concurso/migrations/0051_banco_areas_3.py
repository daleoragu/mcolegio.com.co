from django.db import migrations


def cargar(apps, schema_editor):
    """20 preguntas propias más en las diez unidades por área que faltaban (física, química, filosofía, economía,
    educación física, artística, tecnología, ética, religión y orientación escolar)."""
    from concurso.banco import AREAS_3, cargar_base
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=AREAS_3)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0050_banco_areas_2"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
