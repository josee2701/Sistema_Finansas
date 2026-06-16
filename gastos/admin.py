from django.contrib import admin
from .models import GastoFijo, GastoGeneral


@admin.register(GastoFijo)
class GastoFijoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'monto', 'categoria', 'dia_limite_pago', 'activo', 'usuario']
    list_filter = ['activo', 'categoria', 'usuario']
    search_fields = ['nombre']


@admin.register(GastoGeneral)
class GastoGeneralAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'monto', 'categoria', 'fecha_de_pago', 'usuario', 'creado_en']
    list_filter = ['fecha_de_pago', 'categoria', 'usuario']
    search_fields = ['nombre']
    date_hierarchy = 'fecha_de_pago'
