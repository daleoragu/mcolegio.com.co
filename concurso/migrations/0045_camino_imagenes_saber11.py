from django.db import migrations


def asignar(apps, schema_editor):
    """Nombres de las ilustraciones de Sociales e Inglés de Saber 11 (se ven en cuanto se sube cada archivo)."""
    from concurso.datos.camino_imagenes import asignar_imagenes
    asignar_imagenes(apps.get_model('concurso', 'PreguntaCamino'))


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0044_camino_saber11"),
    ]

    operations = [
        migrations.RunPython(asignar, migrations.RunPython.noop),
    ]
