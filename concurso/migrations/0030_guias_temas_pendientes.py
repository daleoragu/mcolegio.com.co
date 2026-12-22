from django.db import migrations

GUIAS = {f'cmn{i:02d}' for i in range(1, 12)}


def cargar(apps, schema_editor):
    """Guías de los temas que estaban «En preparación» en el curso de matemáticas (y que comparten otros cursos)."""
    from concurso.banco import cargar_guias
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0029_convocatorias_pasadas"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
