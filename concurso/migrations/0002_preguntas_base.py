from django.db import migrations


def cargar(apps, schema_editor):
    from concurso.banco import cargar_base
    cargar_base(apps.get_model('concurso', 'Pregunta'))


class Migration(migrations.Migration):
    dependencies = [('concurso', '0001_initial')]
    operations = [migrations.RunPython(cargar, migrations.RunPython.noop)]
