from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User


class MetaAhorro(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='metas_ahorro')
    nombre = models.CharField(max_length=200, verbose_name="Nombre de la Meta")
    descripcion = models.TextField(blank=True, verbose_name="Descripción")
    monto_meta = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Monto Objetivo")
    monto_actual = models.DecimalField(
        max_digits=14, decimal_places=2, default=0, verbose_name="Monto Ahorrado"
    )
    fecha_objetivo = models.DateField(null=True, blank=True, verbose_name="Fecha Objetivo")
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Meta de Ahorro"
        verbose_name_plural = "Metas de Ahorro"
        ordering = ['fecha_objetivo']

    def __str__(self):
        return f"{self.nombre} — {self.porcentaje_avance}%"

    @property
    def porcentaje_avance(self) -> int:
        if self.monto_meta > 0:
            return min(100, int(self.monto_actual / self.monto_meta * 100))
        return 0

    @property
    def monto_faltante(self) -> Decimal:
        return max(Decimal('0'), self.monto_meta - self.monto_actual)
