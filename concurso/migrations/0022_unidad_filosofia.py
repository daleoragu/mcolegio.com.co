from django.db import migrations

GUIAS = {f'fil0{i}' for i in range(1, 9)}


def cargar(apps, schema_editor):
    """Unidad «Saberes de filosofía»: guías y preguntas propias (solo las que falten)."""
    from concurso.banco import FILOSOFIA, cargar_base, cargar_guias
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=FILOSOFIA)
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0021_unidad_sociales"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
