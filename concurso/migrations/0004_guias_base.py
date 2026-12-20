from django.db import migrations


def cargar(apps, schema_editor):
    from concurso.banco import cargar_guias
    cargar_guias(apps.get_model('concurso', 'Guia'))


class Migration(migrations.Migration):
    dependencies = [('concurso', '0003_guias_documentos')]
    operations = [migrations.RunPython(cargar, migrations.RunPython.noop)]
