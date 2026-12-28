from django.db import migrations


def cargar(apps, schema_editor):
    """Banco ampliado de Matemáticas de 1.° a 9.° (90 preguntas por etapa, con pistas y gráficas) y temas por componente."""
    from concurso.datos.camino_bancos import aplicar_ajustes, cargar_bancos
    Pregunta = apps.get_model('concurso', 'PreguntaCamino')
    cargar_bancos(Pregunta)
    aplicar_ajustes(Pregunta)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0039_camino_pistas_graficas"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
