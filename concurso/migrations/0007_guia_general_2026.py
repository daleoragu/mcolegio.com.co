from django.db import migrations


def actualizar(apps, schema_editor):
    # La guía «El concurso docente en pocas palabras» se reescribió con las reglas del proceso 2026.
    from concurso.banco import cargar_guias
    cargar_guias(apps.get_model('concurso', 'Guia'), actualizar=True, solo={'gen01'})


class Migration(migrations.Migration):
    dependencies = [('concurso', '0006_documentos_base')]
    operations = [migrations.RunPython(actualizar, migrations.RunPython.noop)]
