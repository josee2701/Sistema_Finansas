from django.contrib import admin
from .models import IngresoFijo, Ingreso


@admin.register(IngresoFijo)
class IngresoFijoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'monto', 'dia_del_mes', 'activo', 'usuario']
    list_filter = ['activo', 'usuario']
    search_fields = ['nombre']


@admin.register(Ingreso)
class IngresoAdmin(admin.ModelAdmin):
    list_display = ['origen', 'monto', 'fecha_ingreso', 'usuario', 'creado_en']
    list_filter = ['fecha_ingreso', 'usuario']
    search_fields = ['origen']
    date_hierarchy = 'fecha_ingreso'
