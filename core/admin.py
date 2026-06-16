from django.contrib import admin
from .models import (
    IngresoFijo, Ingreso, GastoFijo, GastoGeneral,
    Deuda, CuentaPorCobrar, MetaAhorro, Inversion
)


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


@admin.register(Deuda)
class DeudaAdmin(admin.ModelAdmin):
    list_display = [
        'entidad', 'cuota_mensual', 'tasa_interes_mensual',
        'cuotas_pendientes', 'estado', 'usuario'
    ]
    list_filter = ['estado', 'usuario']
    search_fields = ['entidad']
    list_editable = ['estado', 'cuotas_pendientes']


@admin.register(CuentaPorCobrar)
class CuentaPorCobrarAdmin(admin.ModelAdmin):
    list_display = ['deudor', 'monto_prestado', 'saldo_pendiente', 'fecha_prestamo', 'usuario']
    search_fields = ['deudor']
    date_hierarchy = 'fecha_prestamo'


@admin.register(MetaAhorro)
class MetaAhorroAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'monto_meta', 'monto_actual', 'fecha_objetivo', 'usuario']
    list_filter = ['usuario']
    search_fields = ['nombre']


@admin.register(Inversion)
class InversionAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo', 'monto_inicial', 'monto_actual', 'fecha_inicio', 'usuario']
    list_filter = ['tipo', 'usuario']
    search_fields = ['nombre']
