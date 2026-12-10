from django.contrib import admin

from .models import AcuerdoPedagogico, ConfiguracionAcuerdo


@admin.register(AcuerdoPedagogico)
class AcuerdoAdmin(admin.ModelAdmin):
    list_display = ('asignacion', 'periodo', 'estado', 'actualizado')
    list_filter = ('estado', 'colegio')


admin.register(ConfiguracionAcuerdo)(admin.ModelAdmin)
