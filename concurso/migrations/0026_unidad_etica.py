from django.db import migrations

GUIAS = {f'eti0{i}' for i in range(1, 9)}


def cargar(apps, schema_editor):
    """Unidad «Saberes de ética y valores humanos»: guías y preguntas propias."""
    from concurso.banco import ETICA, cargar_base, cargar_guias
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=ETICA)
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0025_unidad_tecnologia"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
