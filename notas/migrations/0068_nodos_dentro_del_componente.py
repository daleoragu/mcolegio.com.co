from django.db import migrations, models


def limpiar_formato_anterior(apps, schema_editor):
    """Los nodos de antes agrupaban componentes (una lista); ahora parten un
    componente (un diccionario por componente). Lo viejo no se puede traducir:
    se deja vacío y el componente vuelve a promediarse como siempre."""
    Asignacion = apps.get_model('notas', 'AsignacionDocente')
    for a in Asignacion.objects.exclude(nodos={}).only('id', 'nodos'):
        if not isinstance(a.nodos, dict):
            Asignacion.objects.filter(pk=a.pk).update(nodos={})


class Migration(migrations.Migration):

    dependencies = [
        ('notas', '0067_nodos_evaluacion'),
    ]

    operations = [
        migrations.AlterField(
            model_name='asignaciondocente',
            name='nodos',
            field=models.JSONField(blank=True, default=dict, verbose_name='Nodos de evaluación'),
        ),
        migrations.AddField(
            model_name='plannotas',
            name='nodos',
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AlterField(
            model_name='configuracioncalificaciones',
            name='docente_puede_usar_nodos',
            field=models.BooleanField(default=False, help_text='Cada docente parte un componente en nodos con su porcentaje (p. ej. Académico 70 % = Tareas 40 % + Evaluaciones 30 %).', verbose_name='Permitir que los docentes partan los componentes en nodos'),
        ),
        migrations.RunPython(limpiar_formato_anterior, migrations.RunPython.noop),
    ]
