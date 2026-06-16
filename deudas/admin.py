from django.contrib import admin
from .models import Deuda


@admin.register(Deuda)
class DeudaAdmin(admin.ModelAdmin):
    list_display = [
        'entidad', 'cuota_mensual', 'tasa_interes_mensual',
        'cuotas_pendientes', 'estado', 'usuario'
    ]
    list_filter = ['estado', 'usuario']
    search_fields = ['entidad']
    list_editable = ['estado', 'cuotas_pendientes']
