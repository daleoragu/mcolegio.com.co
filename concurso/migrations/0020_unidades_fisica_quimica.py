from django.db import migrations

GUIAS = {f'fis0{i}' for i in range(1, 9)} | {f'qui0{i}' for i in range(1, 9)}


def cargar(apps, schema_editor):
    """Unidades «Saberes de física» y «Saberes de química»: guías y preguntas propias (solo las que falten)."""
    from concurso.banco import FISICA, QUIMICA, cargar_base, cargar_guias
    for archivo in (FISICA, QUIMICA):
        cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=archivo)
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0019_unidad_naturales"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
