from django.db import migrations

GUIAS_INGLES = {f'ing0{i}' for i in range(1, 9)}


def cargar(apps, schema_editor):
    """Unidad «Saberes de inglés»: guías y preguntas propias (solo las que falten)."""
    from concurso.banco import INGLES, cargar_base, cargar_guias
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=INGLES)
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS_INGLES)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0017_unidades_preescolar_primaria"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
