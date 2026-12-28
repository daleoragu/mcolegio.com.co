from django.db import migrations


def alinear(apps, schema_editor):
    """Competencias del Icfes en el banco y lote de preguntas propias con formato Icfes."""
    from concurso.datos.camino_icfes import renombrar_banco
    from concurso.datos.camino_preguntas_icfes import PREGUNTAS_ICFES
    Pregunta = apps.get_model('concurso', 'PreguntaCamino')
    renombrar_banco(Pregunta)
    existentes = set(Pregunta.objects.values_list('clave', flat=True))
    nuevas = []
    for etapa, areas in PREGUNTAS_ICFES.items():
        for area, lista in areas.items():
            for i, p in enumerate(lista, 1):
                clave = f'{etapa}-{area[:3]}-i{i:02d}'
                if clave not in existentes:
                    nuevas.append(Pregunta(clave=clave, etapa=etapa, area=area, competencia=p['comp'], contexto=p['ctx'],
                                           enunciado=p['enun'], opciones=p['ops'], correcta=p['ok'],
                                           explicacion=p['expl'], tema=p.get('tema', '')))
    Pregunta.objects.bulk_create(nuevas)


class Migration(migrations.Migration):
    dependencies = [('concurso', '0034_camino_imagenes_2')]
    operations = [migrations.RunPython(alinear, migrations.RunPython.noop)]
