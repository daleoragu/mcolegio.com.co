from django.db import migrations

GUIAS = {f'soc0{i}' for i in range(1, 9)}


def cargar(apps, schema_editor):
    """Unidad «Saberes de ciencias sociales»: guías y preguntas propias (solo las que falten)."""
    from concurso.banco import SOCIALES, cargar_base, cargar_guias
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=SOCIALES)
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0020_unidades_fisica_quimica"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
