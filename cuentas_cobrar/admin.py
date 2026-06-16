from django.contrib import admin
from .models import CuentaPorCobrar


@admin.register(CuentaPorCobrar)
class CuentaPorCobrarAdmin(admin.ModelAdmin):
    list_display = ['deudor', 'monto_prestado', 'saldo_pendiente', 'fecha_prestamo', 'usuario']
    search_fields = ['deudor']
    date_hierarchy = 'fecha_prestamo'
