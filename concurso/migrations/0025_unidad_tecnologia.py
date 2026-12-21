from django.db import migrations

GUIAS = {f'tec0{i}' for i in range(1, 9)}


def cargar(apps, schema_editor):
    """Unidad «Saberes de tecnología e informática»: guías y preguntas propias."""
    from concurso.banco import TECNOLOGIA, cargar_base, cargar_guias
    cargar_base(apps.get_model('concurso', 'Pregunta'), archivo=TECNOLOGIA)
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0024_unidad_artistica"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
