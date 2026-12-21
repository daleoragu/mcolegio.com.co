from django.db import migrations

GUIAS = {f'rel0{i}' for i in range(1, 9)}


def cargar(apps, schema_editor):
    """Unidad «Saberes de educación religiosa»: guías y preguntas propias."""
    from concurso.banco import RELIGION, cargar_base, cargar_guias
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=RELIGION)
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0026_unidad_etica"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
