from django.db import migrations

GUIAS = {f'art0{i}' for i in range(1, 9)}


def cargar(apps, schema_editor):
    """Unidad «Saberes de educación artística»: guías y preguntas propias."""
    from concurso.banco import ARTISTICA, cargar_base, cargar_guias
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=ARTISTICA)
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0023_unidades_economia_deporte"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
