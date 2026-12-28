from django.db import migrations


def imagenes(apps, schema_editor):
    from concurso.datos.camino_imagenes import asignar_imagenes
    asignar_imagenes(apps.get_model('concurso', 'PreguntaCamino'))


class Migration(migrations.Migration):
    dependencies = [('concurso', '0033_camino_simulacros')]
    operations = [migrations.RunPython(imagenes, migrations.RunPython.noop)]
