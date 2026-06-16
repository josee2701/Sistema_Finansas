from django.db import models
from django.contrib.auth.models import User


class CuentaPorCobrar(models.Model):
    usuario = models.ForeignKey(
        User, on_delete=models.CASCADE,
        null=True, blank=True, related_name='cuentas_cobrar'
    )
    deudor = models.CharField(max_length=200, verbose_name="Nombre del Deudor")
    monto_prestado = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Monto Prestado")
    fecha_prestamo = models.DateField(verbose_name="Fecha del Préstamo")
    saldo_pendiente = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Saldo Pendiente")
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Cuenta por Cobrar"
        verbose_name_plural = "Cuentas por Cobrar"
        ordering = ['-fecha_prestamo']

    def __str__(self):
        return f"{self.deudor} — ${self.saldo_pendiente:,.2f} pendiente"
