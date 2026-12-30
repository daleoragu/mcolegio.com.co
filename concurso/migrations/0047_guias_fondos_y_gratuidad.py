from django.db import migrations

GUIAS = {'ges08', 'sit01'}


def cargar(apps, schema_editor):
    """Guías de los dos temas que seguían «En preparación»: Fondos de servicios y gratuidad (gestión) y Recursos y
    gratuidad (juicio situacional)."""
    from concurso.banco import cargar_guias
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0046_camino_regional"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
