from django.db import models
from django.contrib.auth.models import User


class IngresoFijo(models.Model):
    """Ingreso recurrente mensual — se define una vez y aplica cada mes automáticamente."""
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ingresos_fijos')
    nombre = models.CharField(max_length=200, verbose_name="Nombre")
    monto = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Monto Mensual")
    dia_del_mes = models.PositiveSmallIntegerField(
        default=1, verbose_name="Día del mes",
        help_text="Día aproximado en que se recibe este ingreso (1-28)"
    )
    activo = models.BooleanField(
        default=True, verbose_name="Activo",
        help_text="Desactivar si ya no recibes este ingreso"
    )
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Ingreso Fijo"
        verbose_name_plural = "Ingresos Fijos"
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} — ${self.monto:,.2f}/mes"


class Ingreso(models.Model):
    """Ingreso adicional no recurrente para un mes específico."""
    usuario = models.ForeignKey(
        User, on_delete=models.CASCADE,
        null=True, blank=True, related_name='ingresos'
    )
    origen = models.CharField(
        max_length=200, verbose_name="Origen",
        help_text="Ej: Freelance, Bono, Venta de artículo"
    )
    monto = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Monto")
    fecha_ingreso = models.DateField(verbose_name="Fecha de Ingreso")
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Ingreso Adicional"
        verbose_name_plural = "Ingresos Adicionales"
        ordering = ['-fecha_ingreso']

    def __str__(self):
        return f"{self.origen} — ${self.monto:,.2f} ({self.fecha_ingreso})"
