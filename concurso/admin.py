from django.contrib import admin

from .models import Documento, Guia, Pregunta, ProgresoConcurso


@admin.register(Pregunta)
class PreguntaAdmin(admin.ModelAdmin):
    list_display = ('enunciado', 'componente', 'tema', 'rutas', 'activa')
    list_filter = ('componente', 'activa')
    search_fields = ('enunciado', 'tema')


@admin.register(ProgresoConcurso)
class ProgresoConcursoAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'actualizado')
    search_fields = ('usuario__username',)


@admin.register(Guia)
class GuiaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'seccion', 'tema', 'rutas', 'orden', 'activa')
    list_filter = ('seccion', 'activa')
    search_fields = ('titulo', 'tema', 'contenido')


@admin.register(Documento)
class DocumentoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'categoria', 'rutas', 'fecha', 'activo')
    list_filter = ('categoria', 'activo')
    search_fields = ('titulo', 'explicacion')
