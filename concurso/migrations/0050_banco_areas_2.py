from django.db import migrations


def cargar(apps, schema_editor):
    """Segundo lote de las unidades por área: 20 preguntas propias más en primaria, preescolar, lenguaje, inglés,
    ciencias naturales y ciencias sociales, con pistas y explicación de cada opción."""
    from concurso.banco import AREAS_2, cargar_base
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=AREAS_2)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0049_banco_unidades_comunes"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
