from django.db import migrations

GUIAS_ORIENTACION = {f'ori0{i}' for i in range(1, 9)}


def cargar(apps, schema_editor):
    """Unidad «Saberes de orientación escolar» del docente orientador: sus guías y preguntas propias (solo las que falten)."""
    from concurso.banco import ORIENTACION, cargar_base, cargar_guias
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=ORIENTACION)
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS_ORIENTACION)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0014_capacitaciones_por_cargo"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
