from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User


TIPOS_INVERSION = [
    ('acciones', 'Acciones / ETF'),
    ('fondo', 'Fondo de Inversión'),
    ('crypto', 'Criptomonedas'),
    ('inmueble', 'Inmueble / Finca Raíz'),
    ('cdt', 'CDT / Depósito a Término'),
    ('negocio', 'Negocio Propio'),
    ('otro', 'Otro'),
]


class Inversion(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='inversiones')
    nombre = models.CharField(max_length=200, verbose_name="Nombre de la Inversión")
    tipo = models.CharField(
        max_length=50, choices=TIPOS_INVERSION, default='otro', verbose_name="Tipo"
    )
    monto_inicial = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Monto Invertido")
    monto_actual = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Valor Actual")
    fecha_inicio = models.DateField(verbose_name="Fecha de Inicio")
    notas = models.TextField(blank=True, verbose_name="Notas")
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Inversión"
        verbose_name_plural = "Inversiones"
        ordering = ['-fecha_inicio']

    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_display()})"

    @property
    def rendimiento(self) -> Decimal:
        return self.monto_actual - self.monto_inicial

    @property
    def rendimiento_porcentaje(self) -> float:
        if self.monto_inicial > 0:
            return float(self.rendimiento / self.monto_inicial * 100)
        return 0.0
