from django.db import migrations

GUIAS_NATURALES = {f'nat0{i}' for i in range(1, 9)}


def cargar(apps, schema_editor):
    """Unidad «Saberes de ciencias naturales y educación ambiental»: guías y preguntas propias (solo las que falten)."""
    from concurso.banco import NATURALES, cargar_base, cargar_guias
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=NATURALES)
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS_NATURALES)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0018_unidad_ingles"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
