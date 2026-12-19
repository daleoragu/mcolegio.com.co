from django.db import migrations


def agregar_rector(apps, schema_editor):
    """Lo de coordinador (competencias básicas, gestión y convivencia) sirve también para la nueva ruta de rector."""
    for nombre in ('Pregunta', 'Guia'):
        for obj in apps.get_model('concurso', nombre).objects.filter(rutas__contains='coordinador'):
            rutas = obj.rutas.split()
            if 'rector' not in rutas and not (nombre == 'Guia' and obj.clave == 'coo00'):
                obj.rutas = ' '.join(rutas + ['rector'])
                obj.save(update_fields=['rutas'])
    from concurso.banco import cargar_guias
    cargar_guias(apps.get_model('concurso', 'Guia'), solo={'rec00'})


class Migration(migrations.Migration):
    dependencies = [('concurso', '0008_video_y_rector')]
    operations = [migrations.RunPython(agregar_rector, migrations.RunPython.noop)]
