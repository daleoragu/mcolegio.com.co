from django.db import migrations


def cargar(apps, schema_editor):
    """Bancos ampliados de Sociales e Inglés de Saber 11 (90 preguntas cada uno, con pistas) y sus temáticas. Pone las
    ilustraciones de los bancos ampliados (se ven en cuanto se sube cada archivo)."""
    from concurso.datos.camino_bancos import aplicar_ajustes, cargar_bancos
    from concurso.datos.camino_imagenes import asignar_imagenes
    Pregunta = apps.get_model('concurso', 'PreguntaCamino')
    cargar_bancos(Pregunta)
    aplicar_ajustes(Pregunta)
    asignar_imagenes(Pregunta)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0043_camino_ciudadanas"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
