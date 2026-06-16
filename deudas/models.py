from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User


class Deuda(models.Model):
    usuario = models.ForeignKey(
        User, on_delete=models.CASCADE,
        null=True, blank=True, related_name='deudas'
    )
    entidad = models.CharField(max_length=200, verbose_name="Entidad / Acreedor")
    valor_total_a_pagar = models.DecimalField(
        max_digits=14, decimal_places=2, verbose_name="Valor Total a Pagar"
    )
    tasa_interes_mensual = models.FloatField(verbose_name="Tasa de Interés Mensual (%)")
    tasa_interes_anual = models.FloatField(verbose_name="Tasa de Interés Anual (%)")
    cuota_mensual = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Cuota Mensual")
    cuotas_pendientes = models.IntegerField(verbose_name="Cuotas Pendientes")
    estado = models.BooleanField(
        default=True, verbose_name="Activa",
        help_text="Activa = se descuenta del saldo disponible"
    )
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Deuda"
        verbose_name_plural = "Deudas"
        ordering = ['-tasa_interes_mensual']

    def __str__(self):
        estado_txt = "Activa" if self.estado else "Pagada"
        return f"{self.entidad} — ${self.cuota_mensual:,.2f}/mes ({estado_txt})"

    @property
    def total_restante(self) -> Decimal:
        return self.cuota_mensual * self.cuotas_pendientes
