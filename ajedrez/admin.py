from django.contrib import admin

from .models import ProgresoAjedrez


@admin.register(ProgresoAjedrez)
class ProgresoAjedrezAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'actualizado')
    search_fields = ('usuario__username',)
