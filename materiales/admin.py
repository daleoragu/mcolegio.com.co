from django.contrib import admin

from .models import VozPremium


@admin.register(VozPremium)
class VozPremiumAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'activo', 'caracteres_mes', 'mes', 'usados', 'nota')
    list_filter = ('activo',)
    search_fields = ('usuario__username', 'usuario__first_name', 'usuario__last_name', 'usuario__email', 'nota')
    raw_id_fields = ('usuario',)
