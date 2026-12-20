from django.db import migrations

GUIAS_LENGUAJE = {f'len0{i}' for i in range(1, 9)}


def cargar(apps, schema_editor):
    """Unidad «Saberes de lengua castellana» del docente de lenguaje: sus guías y preguntas propias (solo las que falten)."""
    from concurso.banco import LENGUAJE, cargar_base, cargar_guias
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=LENGUAJE)
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS_LENGUAJE)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0015_unidad_orientacion"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
