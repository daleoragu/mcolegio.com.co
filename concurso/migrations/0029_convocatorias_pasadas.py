from django.db import migrations


def cargar(apps, schema_editor):
    """Documentos de convocatorias pasadas (2016 y 2009) para practicar con su modelo de prueba."""
    from concurso.banco import cargar_documentos
    cargar_documentos(apps.get_model('concurso', 'Documento'))


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0028_simulacros_y_ejemplos"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
