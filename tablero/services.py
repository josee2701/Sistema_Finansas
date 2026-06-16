from decimal import Decimal
from django.db.models import Sum
from django.conf import settings


def calcular_resumen_mensual(mes: int, anio: int, usuario=None) -> dict:
    """
    Calcula el resumen financiero para un mes/año y usuario específicos.

    Ingresos = Ingresos Fijos (activos del usuario) + Ingresos Adicionales (del mes)
    Gastos   = Gastos Fijos (activos del usuario) + Gastos Variables (del mes) + Cuotas de Deudas
    """
    from ingresos.models import IngresoFijo, Ingreso
    from gastos.models import GastoFijo, GastoGeneral
    from deudas.models import Deuda

    # ── Ingresos Fijos (recurrentes, aplican todo el año) ───────────
    qs_if = IngresoFijo.objects.filter(activo=True)
    if usuario and usuario.is_authenticated:
        qs_if = qs_if.filter(usuario=usuario)
    total_ingresos_fijos = qs_if.aggregate(total=Sum('monto'))['total'] or Decimal('0')

    # ── Ingresos Adicionales (puntuales del mes) ─────────────────────
    qs_ia = Ingreso.objects.filter(fecha_ingreso__month=mes, fecha_ingreso__year=anio)
    if usuario and usuario.is_authenticated:
        qs_ia = qs_ia.filter(usuario=usuario)
    total_ingresos_adicionales = qs_ia.aggregate(total=Sum('monto'))['total'] or Decimal('0')

    total_ingresos = total_ingresos_fijos + total_ingresos_adicionales

    # ── Gastos Fijos (recurrentes, aplican todo el año) ─────────────
    qs_gf = GastoFijo.objects.filter(activo=True)
    if usuario and usuario.is_authenticated:
        qs_gf = qs_gf.filter(usuario=usuario)
    total_gastos_fijos = qs_gf.aggregate(total=Sum('monto'))['total'] or Decimal('0')

    # ── Gastos Variables (puntuales del mes) ─────────────────────────
    qs_gv = GastoGeneral.objects.filter(fecha_de_pago__month=mes, fecha_de_pago__year=anio)
    if usuario and usuario.is_authenticated:
        qs_gv = qs_gv.filter(usuario=usuario)
    total_gastos_variables = qs_gv.aggregate(total=Sum('monto'))['total'] or Decimal('0')

    total_gastos = total_gastos_fijos + total_gastos_variables

    # ── Cuotas de Deudas Activas ─────────────────────────────────────
    qs_d = Deuda.objects.filter(estado=True)
    if usuario and usuario.is_authenticated:
        qs_d = qs_d.filter(usuario=usuario)
    total_cuotas = qs_d.aggregate(total=Sum('cuota_mensual'))['total'] or Decimal('0')

    saldo_disponible = total_ingresos - total_gastos - total_cuotas

    # ── Datos para gráfica de torta (gastos por categoría) ───────────
    categorias_raw = {}

    for gasto in qs_gf:
        cat = gasto.get_categoria_display()
        categorias_raw[cat] = categorias_raw.get(cat, Decimal('0')) + gasto.monto

    for gasto in qs_gv:
        cat = gasto.get_categoria_display()
        categorias_raw[cat] = categorias_raw.get(cat, Decimal('0')) + gasto.monto

    if total_cuotas > 0:
        cat_deuda = 'Deudas / Créditos'
        categorias_raw[cat_deuda] = categorias_raw.get(cat_deuda, Decimal('0')) + total_cuotas

    datos_grafica = {
        'labels': list(categorias_raw.keys()),
        'data': [float(v) for v in categorias_raw.values()],
    }

    return {
        'total_ingresos_fijos': total_ingresos_fijos,
        'total_ingresos_adicionales': total_ingresos_adicionales,
        'total_ingresos': total_ingresos,
        'total_gastos_fijos': total_gastos_fijos,
        'total_gastos_variables': total_gastos_variables,
        'total_gastos': total_gastos,
        'total_cuotas': total_cuotas,
        'saldo_disponible': saldo_disponible,
        'datos_grafica': datos_grafica,
        'mes': mes,
        'anio': anio,
    }


def obtener_consejo_financiero(resumen: dict, usuario=None) -> str:
    """
    Punto de entrada para el análisis financiero IA.
    Delega al sistema multi-agente (AgenteJefe → AgenteModelo + AgenteValidadorFinanciero).
    """
    from .agents import AgenteJefe
    agente_jefe = AgenteJefe(api_key=settings.GROQ_API_KEY)
    return agente_jefe.obtener_analisis(resumen, usuario)
