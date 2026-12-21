from django.db import migrations

GUIAS = {f'eco0{i}' for i in range(1, 9)} | {f'edf0{i}' for i in range(1, 9)}


def cargar(apps, schema_editor):
    """Unidades «Saberes de ciencias económicas y políticas» y «Saberes de educación física»: guías y preguntas propias."""
    from concurso.banco import DEPORTE, ECONOMIA, cargar_base, cargar_guias
    Pregunta = apps.get_model('concurso', 'Pregunta')
    cargar_base(Pregunta, archivo=ECONOMIA)
    cargar_base(Pregunta, archivo=DEPORTE)
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0022_unidad_filosofia"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
