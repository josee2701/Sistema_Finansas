import json
from django.views.generic import TemplateView
from django.views import View
from django.http import JsonResponse
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone

from ingresos.models import IngresoFijo, Ingreso
from gastos.models import GastoFijo, GastoGeneral
from deudas.models import Deuda
from . import services

MESES_ES = {
    1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril',
    5: 'Mayo', 6: 'Junio', 7: 'Julio', 8: 'Agosto',
    9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'
}


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'tablero/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        hoy = timezone.now().date()

        try:
            mes = int(self.request.GET.get('mes', hoy.month))
            anio = int(self.request.GET.get('anio', hoy.year))
            if not (1 <= mes <= 12) or not (2000 <= anio <= 2100):
                mes, anio = hoy.month, hoy.year
        except (ValueError, TypeError):
            mes, anio = hoy.month, hoy.year

        usuario = self.request.user
        resumen = services.calcular_resumen_mensual(mes, anio, usuario)

        context.update({
            'resumen': resumen,
            'datos_grafica_json': json.dumps(resumen['datos_grafica']),
            'ingresos_fijos': IngresoFijo.objects.filter(usuario=usuario, activo=True),
            'ingresos_adicionales': (
                Ingreso.objects
                .filter(usuario=usuario, fecha_ingreso__month=mes, fecha_ingreso__year=anio)
                .order_by('-fecha_ingreso')[:5]
            ),
            'gastos_fijos': GastoFijo.objects.filter(usuario=usuario, activo=True)[:5],
            'gastos_variables': (
                GastoGeneral.objects
                .filter(usuario=usuario, fecha_de_pago__month=mes, fecha_de_pago__year=anio)
                .order_by('fecha_de_pago')[:5]
            ),
            'deudas_activas': Deuda.objects.filter(usuario=usuario, estado=True),
            'mes_actual': mes,
            'anio_actual': anio,
            'mes_nombre': f"{MESES_ES[mes]} {anio}",
            'meses': list(MESES_ES.items()),
            'anios': list(range(hoy.year - 2, hoy.year + 2)),
        })
        return context


class ConsejoFinancieroView(LoginRequiredMixin, View):
    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body)
            mes = int(data.get('mes', timezone.now().month))
            anio = int(data.get('anio', timezone.now().year))
            resumen = services.calcular_resumen_mensual(mes, anio, request.user)
            consejo = services.obtener_consejo_financiero(resumen, request.user)
            return JsonResponse({'success': True, 'consejo': consejo})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)
