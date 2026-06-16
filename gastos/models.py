from django.db import models
from django.contrib.auth.models import User


CATEGORIAS_GASTO = [
    ('vivienda', 'Vivienda'),
    ('servicios', 'Servicios Públicos'),
    ('alimentacion', 'Alimentación'),
    ('transporte', 'Transporte'),
    ('salud', 'Salud'),
    ('educacion', 'Educación'),
    ('entretenimiento', 'Entretenimiento'),
    ('deudas', 'Deudas / Créditos'),
    ('ahorro', 'Ahorro'),
    ('otros', 'Otros'),
]


class GastoFijo(models.Model):
    """Gasto recurrente mensual — se define una vez y aplica cada mes automáticamente."""
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='gastos_fijos')
    nombre = models.CharField(max_length=200, verbose_name="Nombre del Gasto")
    monto = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Monto Mensual")
    dia_limite_pago = models.PositiveSmallIntegerField(
        default=1, verbose_name="Día límite de pago",
        help_text="Día del mes en que debe pagarse (1-28)"
    )
    categoria = models.CharField(
        max_length=50, choices=CATEGORIAS_GASTO, default='otros', verbose_name="Categoría"
    )
    activo = models.BooleanField(
        default=True, verbose_name="Activo",
        help_text="Desactivar si ya no tienes este gasto"
    )
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Gasto Fijo"
        verbose_name_plural = "Gastos Fijos"
        ordering = ['categoria', 'nombre']

    def __str__(self):
        return f"{self.nombre} — ${self.monto:,.2f}/mes"


class GastoGeneral(models.Model):
    """Gasto variable/adicional para un mes específico."""
    usuario = models.ForeignKey(
        User, on_delete=models.CASCADE,
        null=True, blank=True, related_name='gastos_variables'
    )
    nombre = models.CharField(max_length=200, verbose_name="Nombre del Gasto")
    monto = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Monto")
    fecha_de_pago = models.DateField(verbose_name="Fecha de Pago")
    categoria = models.CharField(
        max_length=50, choices=CATEGORIAS_GASTO, default='otros', verbose_name="Categoría"
    )
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Gasto Variable"
        verbose_name_plural = "Gastos Variables"
        ordering = ['fecha_de_pago']

    def __str__(self):
        return f"{self.nombre} — ${self.monto:,.2f} ({self.fecha_de_pago})"
