from django.db import migrations

GUIAS_PREESCOLAR_PRIMARIA = {f'pre0{i}' for i in range(1, 9)} | {f'pri0{i}' for i in range(1, 9)}


def cargar(apps, schema_editor):
    """Unidades «Saberes de educación preescolar» y «Saberes de básica primaria»: guías y preguntas propias (solo las que falten)."""
    from concurso.banco import PREESCOLAR, PRIMARIA, cargar_base, cargar_guias
    Pregunta = apps.get_model('concurso', 'Pregunta')
    cargar_base(Pregunta, archivo=PREESCOLAR)
    cargar_base(Pregunta, archivo=PRIMARIA)
    cargar_guias(apps.get_model('concurso', 'Guia'), solo=GUIAS_PREESCOLAR_PRIMARIA)


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0016_unidad_lenguaje"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
