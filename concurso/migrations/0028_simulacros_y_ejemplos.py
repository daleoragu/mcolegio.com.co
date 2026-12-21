import json

from django.db import migrations


def cargar(apps, schema_editor):
    """Documentos nuevos (ejemplos oficiales de la CNSC y simulacros gratuitos de la web) y fecha de la guía pendiente."""
    from concurso.banco import DOCS_BASE, cargar_documentos
    Documento = apps.get_model('concurso', 'Documento')
    cargar_documentos(Documento)
    for d in json.loads(DOCS_BASE.read_text(encoding='utf-8')):
        if d['clave'] == 'd26-guia-pend':
            Documento.objects.filter(clave='d26-guia-pend').update(explicacion=d['explicacion'])


class Migration(migrations.Migration):

    dependencies = [
        ("concurso", "0027_unidad_religion"),
    ]

    operations = [
        migrations.RunPython(cargar, migrations.RunPython.noop),
    ]
