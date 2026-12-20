from django.db import migrations


def cargar(apps, schema_editor):
    from concurso.banco import cargar_documentos
    cargar_documentos(apps.get_model('concurso', 'Documento'))


class Migration(migrations.Migration):
    dependencies = [('concurso', '0005_documento_clave')]
    operations = [migrations.RunPython(cargar, migrations.RunPython.noop)]
