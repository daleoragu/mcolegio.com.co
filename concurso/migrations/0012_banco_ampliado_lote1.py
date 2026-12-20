from django.db import migrations


def cargar(apps, schema_editor):
    """Carga las preguntas nuevas del banco ampliado (solo las que falten, por su clave)."""
    from concurso.banco import AMPLIACION, cargar_base
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=AMPLIACION)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0011_pistas_por_que_experto"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
