from django.db import migrations


def cargar(apps, schema_editor):
    """Banco ampliado de Ciudadanas de 4.° a 9.° (120 preguntas por etapa, con pistas y gráficas) y temas por eje."""
    from concurso.datos.camino_bancos import aplicar_ajustes, cargar_bancos
    Pregunta = apps.get_model('concurso', 'PreguntaCamino')
    cargar_bancos(Pregunta)
    aplicar_ajustes(Pregunta)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0042_camino_ciencias"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
