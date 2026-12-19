from django.contrib import admin

from .models import Pregunta, ProgresoConcurso


@admin.register(Pregunta)
class PreguntaAdmin(admin.ModelAdmin):
    list_display = ('enunciado', 'componente', 'tema', 'rutas', 'activa')
    list_filter = ('componente', 'activa')
    search_fields = ('enunciado', 'tema')


@admin.register(ProgresoConcurso)
class ProgresoConcursoAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'actualizado')
    search_fields = ('usuario__username',)
