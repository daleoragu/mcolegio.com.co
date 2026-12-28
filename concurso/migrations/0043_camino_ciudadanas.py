from django.db import migrations


def cargar(apps, schema_editor):
    """Banco ampliado de Ciudadanas de 4.° a 9.° (120 preguntas por etapa, con pistas y gráficas) y temas por eje. Pone las
    ilustraciones de los bancos ampliados (se ven en cuanto se sube cada archivo)."""
    from concurso.datos.camino_bancos import aplicar_ajustes, cargar_bancos
    from concurso.datos.camino_imagenes import asignar_imagenes
    Pregunta = apps.get_model('concurso', 'PreguntaCamino')
    cargar_bancos(Pregunta)
    aplicar_ajustes(Pregunta)
    asignar_imagenes(Pregunta)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0042_camino_ciencias"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
