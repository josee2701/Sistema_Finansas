from django.contrib import admin
from .models import Inversion


@admin.register(Inversion)
class InversionAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo', 'monto_inicial', 'monto_actual', 'fecha_inicio', 'usuario']
    list_filter = ['tipo', 'usuario']
    search_fields = ['nombre']
