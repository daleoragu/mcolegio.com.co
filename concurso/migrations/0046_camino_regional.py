from django.db import migrations


def cargar(apps, schema_editor):
    """Preguntas con contexto regional (6 regiones, 5.°, 9.° y 11.°) y los nombres de sus ilustraciones."""
    from concurso.datos.camino_bancos import aplicar_ajustes, cargar_bancos
    from concurso.datos.camino_imagenes import asignar_imagenes
    Pregunta = apps.get_model('concurso', 'PreguntaCamino')
    cargar_bancos(Pregunta)
    aplicar_ajustes(Pregunta)
    asignar_imagenes(Pregunta)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0045_camino_imagenes_saber11"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
