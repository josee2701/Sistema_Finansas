from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal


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

TIPOS_INVERSION = [
    ('acciones', 'Acciones / ETF'),
    ('fondo', 'Fondo de Inversión'),
    ('crypto', 'Criptomonedas'),
    ('inmueble', 'Inmueble / Finca Raíz'),
    ('cdt', 'CDT / Depósito a Término'),
    ('negocio', 'Negocio Propio'),
    ('otro', 'Otro'),
]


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
