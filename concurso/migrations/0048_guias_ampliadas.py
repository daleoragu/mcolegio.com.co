from django.db import migrations


def cargar(apps, schema_editor):
    """Reescribe las 45 guías base más cortas con su ampliación: otro ejemplo o caso, práctica con respuesta
    desplegable y «Para recordar» (concurso/datos/guias_ampliacion.py)."""
    import importlib.util
    from pathlib import Path

    from concurso.banco import cargar_guias
    ruta = Path(__file__).resolve().parent.parent / 'datos' / 'guias_ampliacion.py'
    spec = importlib.util.spec_from_file_location('guias_ampliacion', ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    cargar_guias(apps.get_model('concurso', 'Guia'), actualizar=True, solo=set(modulo.AMPLIA))


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0047_guias_fondos_y_gratuidad"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
