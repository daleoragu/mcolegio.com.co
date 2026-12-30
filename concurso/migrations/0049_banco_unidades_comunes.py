from django.db import migrations


def cargar(apps, schema_editor):
    """Segundo lote de preguntas de las unidades comunes: competencias básicas, lectura crítica, juicio situacional y
    convivencia (161 preguntas propias, con pistas y explicación de cada opción)."""
    from concurso.banco import COMUNES, cargar_base
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=COMUNES)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0048_guias_ampliadas"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
