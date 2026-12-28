from django.db import migrations


def cargar(apps, schema_editor):
    """Banco ampliado de Lectura de 1.° a 11.° (90 preguntas por etapa, con pistas) y temas por tipo de texto."""
    from concurso.datos.camino_bancos import aplicar_ajustes, cargar_bancos
    Pregunta = apps.get_model('concurso', 'PreguntaCamino')
    cargar_bancos(Pregunta)
    aplicar_ajustes(Pregunta)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0040_camino_mat_grados"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
