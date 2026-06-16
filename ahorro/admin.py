from django.contrib import admin
from .models import MetaAhorro


@admin.register(MetaAhorro)
class MetaAhorroAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'monto_meta', 'monto_actual', 'fecha_objetivo', 'usuario']
    list_filter = ['usuario']
    search_fields = ['nombre']
