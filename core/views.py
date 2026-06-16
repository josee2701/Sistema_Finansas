import json
from decimal import Decimal
from datetime import date
from django.views.generic import (
    TemplateView, CreateView, UpdateView, DeleteView, ListView, FormView
)
from django.views import View
from django.urls import reverse_lazy
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from django.shortcuts import render, redirect

from .models import (
    IngresoFijo, Ingreso, GastoFijo, GastoGeneral,
    Deuda, CuentaPorCobrar, MetaAhorro, Inversion
)
from .forms import (
    RegistroForm, IngresoFijoForm, IngresoForm, GastoFijoForm, GastoGeneralForm,
    DeudaForm, CuentaPorCobrarForm, MetaAhorroForm, InversionForm
)
from . import services

MESES_ES = {
    1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril',
    5: 'Mayo', 6: 'Junio', 7: 'Julio', 8: 'Agosto',
    9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'
}


# ============================================================
# AUTH
# ============================================================

class RegistroView(FormView):
    template_name = 'core/registro.html'
    form_class = RegistroForm
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        form.save()
        messages.success(self.request, '✓ Cuenta creada. Ahora puedes iniciar sesión.')
        return super().form_valid(form)


# ============================================================
# DASHBOARD
# ============================================================

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'core/dashboard.html'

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


# ============================================================
# INGRESOS FIJOS
# ============================================================

class IngresoFijoListView(LoginRequiredMixin, ListView):
    model = IngresoFijo
    template_name = 'core/ingreso_fijo_list.html'
    context_object_name = 'ingresos_fijos'

    def get_queryset(self):
        return IngresoFijo.objects.filter(usuario=self.request.user).order_by('nombre')


class IngresoFijoCreateView(LoginRequiredMixin, CreateView):
    model = IngresoFijo
    form_class = IngresoFijoForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:ingreso-fijo-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Ingreso fijo registrado correctamente.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Registrar Ingreso Fijo Mensual'
        ctx['subtitulo'] = 'Este ingreso se contará automáticamente todos los meses'
        ctx['cancel_url'] = reverse_lazy('core:ingreso-fijo-list')
        return ctx


class IngresoFijoUpdateView(LoginRequiredMixin, UpdateView):
    model = IngresoFijo
    form_class = IngresoFijoForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:ingreso-fijo-list')

    def get_queryset(self):
        return IngresoFijo.objects.filter(usuario=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, '✓ Ingreso fijo actualizado.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Ingreso Fijo: {self.object.nombre}'
        ctx['cancel_url'] = reverse_lazy('core:ingreso-fijo-list')
        return ctx


class IngresoFijoDeleteView(LoginRequiredMixin, DeleteView):
    model = IngresoFijo
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:ingreso-fijo-list')

    def get_queryset(self):
        return IngresoFijo.objects.filter(usuario=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Ingreso Fijo'
        ctx['mensaje'] = (
            f'¿Estás seguro de eliminar el ingreso fijo '
            f'"{self.object.nombre}" por ${self.object.monto:,.2f}/mes?'
        )
        ctx['cancel_url'] = reverse_lazy('core:ingreso-fijo-list')
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Ingreso fijo eliminado.')
        return super().form_valid(form)


# ============================================================
# INGRESOS ADICIONALES
# ============================================================

class IngresoListView(LoginRequiredMixin, ListView):
    model = Ingreso
    template_name = 'core/ingreso_list.html'
    context_object_name = 'ingresos'

    def get_queryset(self):
        return Ingreso.objects.filter(usuario=self.request.user).order_by('-fecha_ingreso')


class IngresoCreateView(LoginRequiredMixin, CreateView):
    model = Ingreso
    form_class = IngresoForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:ingreso-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Ingreso adicional registrado.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Registrar Ingreso Adicional'
        ctx['subtitulo'] = 'Para ingresos únicos o no recurrentes de este mes'
        ctx['cancel_url'] = reverse_lazy('core:ingreso-list')
        return ctx


class IngresoUpdateView(LoginRequiredMixin, UpdateView):
    model = Ingreso
    form_class = IngresoForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:ingreso-list')

    def get_queryset(self):
        return Ingreso.objects.filter(usuario=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, '✓ Ingreso actualizado.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Ingreso: {self.object.origen}'
        ctx['cancel_url'] = reverse_lazy('core:ingreso-list')
        return ctx


class IngresoDeleteView(LoginRequiredMixin, DeleteView):
    model = Ingreso
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:ingreso-list')

    def get_queryset(self):
        return Ingreso.objects.filter(usuario=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Ingreso Adicional'
        ctx['mensaje'] = (
            f'¿Estás seguro de eliminar el ingreso '
            f'"{self.object.origen}" por ${self.object.monto:,.2f}?'
        )
        ctx['cancel_url'] = reverse_lazy('core:ingreso-list')
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Ingreso eliminado.')
        return super().form_valid(form)


# ============================================================
# GASTOS FIJOS
# ============================================================

class GastoFijoListView(LoginRequiredMixin, ListView):
    model = GastoFijo
    template_name = 'core/gasto_fijo_list.html'
    context_object_name = 'gastos_fijos'

    def get_queryset(self):
        return GastoFijo.objects.filter(usuario=self.request.user).order_by('categoria', 'nombre')


class GastoFijoCreateView(LoginRequiredMixin, CreateView):
    model = GastoFijo
    form_class = GastoFijoForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:gasto-fijo-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Gasto fijo registrado correctamente.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Registrar Gasto Fijo Mensual'
        ctx['subtitulo'] = 'Este gasto se contará automáticamente todos los meses'
        ctx['cancel_url'] = reverse_lazy('core:gasto-fijo-list')
        return ctx


class GastoFijoUpdateView(LoginRequiredMixin, UpdateView):
    model = GastoFijo
    form_class = GastoFijoForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:gasto-fijo-list')

    def get_queryset(self):
        return GastoFijo.objects.filter(usuario=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, '✓ Gasto fijo actualizado.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Gasto Fijo: {self.object.nombre}'
        ctx['cancel_url'] = reverse_lazy('core:gasto-fijo-list')
        return ctx


class GastoFijoDeleteView(LoginRequiredMixin, DeleteView):
    model = GastoFijo
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:gasto-fijo-list')

    def get_queryset(self):
        return GastoFijo.objects.filter(usuario=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Gasto Fijo'
        ctx['mensaje'] = (
            f'¿Estás seguro de eliminar el gasto fijo '
            f'"{self.object.nombre}" por ${self.object.monto:,.2f}/mes?'
        )
        ctx['cancel_url'] = reverse_lazy('core:gasto-fijo-list')
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Gasto fijo eliminado.')
        return super().form_valid(form)


# ============================================================
# GASTOS VARIABLES
# ============================================================

class GastoGeneralListView(LoginRequiredMixin, ListView):
    model = GastoGeneral
    template_name = 'core/gasto_list.html'
    context_object_name = 'gastos'

    def get_queryset(self):
        return GastoGeneral.objects.filter(usuario=self.request.user).order_by('fecha_de_pago')


class GastoGeneralCreateView(LoginRequiredMixin, CreateView):
    model = GastoGeneral
    form_class = GastoGeneralForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:gasto-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Gasto variable registrado.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Registrar Gasto Variable'
        ctx['subtitulo'] = 'Para gastos únicos o no recurrentes de este mes'
        ctx['cancel_url'] = reverse_lazy('core:gasto-list')
        return ctx


class GastoGeneralUpdateView(LoginRequiredMixin, UpdateView):
    model = GastoGeneral
    form_class = GastoGeneralForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:gasto-list')

    def get_queryset(self):
        return GastoGeneral.objects.filter(usuario=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, '✓ Gasto actualizado.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Gasto: {self.object.nombre}'
        ctx['cancel_url'] = reverse_lazy('core:gasto-list')
        return ctx


class GastoGeneralDeleteView(LoginRequiredMixin, DeleteView):
    model = GastoGeneral
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:gasto-list')

    def get_queryset(self):
        return GastoGeneral.objects.filter(usuario=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Gasto Variable'
        ctx['mensaje'] = (
            f'¿Estás seguro de eliminar el gasto '
            f'"{self.object.nombre}" por ${self.object.monto:,.2f}?'
        )
        ctx['cancel_url'] = reverse_lazy('core:gasto-list')
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Gasto eliminado.')
        return super().form_valid(form)


# ============================================================
# DEUDAS
# ============================================================

class DeudaListView(LoginRequiredMixin, ListView):
    model = Deuda
    template_name = 'core/deuda_list.html'
    context_object_name = 'deudas'

    def get_queryset(self):
        return Deuda.objects.filter(usuario=self.request.user).order_by('-estado', '-tasa_interes_mensual')


class DeudaCreateView(LoginRequiredMixin, CreateView):
    model = Deuda
    form_class = DeudaForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:deuda-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Deuda registrada correctamente.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Registrar Nueva Deuda'
        ctx['cancel_url'] = reverse_lazy('core:deuda-list')
        return ctx


class DeudaUpdateView(LoginRequiredMixin, UpdateView):
    model = Deuda
    form_class = DeudaForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:deuda-list')

    def get_queryset(self):
        return Deuda.objects.filter(usuario=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, '✓ Deuda actualizada.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Deuda: {self.object.entidad}'
        ctx['cancel_url'] = reverse_lazy('core:deuda-list')
        return ctx


class DeudaDeleteView(LoginRequiredMixin, DeleteView):
    model = Deuda
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:deuda-list')

    def get_queryset(self):
        return Deuda.objects.filter(usuario=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Deuda'
        ctx['mensaje'] = f'¿Estás seguro de eliminar la deuda con "{self.object.entidad}"?'
        ctx['cancel_url'] = reverse_lazy('core:deuda-list')
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Deuda eliminada.')
        return super().form_valid(form)


# ============================================================
# CUENTAS POR COBRAR
# ============================================================

class CuentaPorCobrarListView(LoginRequiredMixin, ListView):
    model = CuentaPorCobrar
    template_name = 'core/cuenta_cobrar_list.html'
    context_object_name = 'cuentas'

    def get_queryset(self):
        return CuentaPorCobrar.objects.filter(usuario=self.request.user).order_by('-fecha_prestamo')


class CuentaPorCobrarCreateView(LoginRequiredMixin, CreateView):
    model = CuentaPorCobrar
    form_class = CuentaPorCobrarForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:cuenta-cobrar-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Cuenta por cobrar registrada.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Registrar Cuenta por Cobrar'
        ctx['cancel_url'] = reverse_lazy('core:cuenta-cobrar-list')
        return ctx


class CuentaPorCobrarUpdateView(LoginRequiredMixin, UpdateView):
    model = CuentaPorCobrar
    form_class = CuentaPorCobrarForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:cuenta-cobrar-list')

    def get_queryset(self):
        return CuentaPorCobrar.objects.filter(usuario=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, '✓ Cuenta por cobrar actualizada.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Cuenta: {self.object.deudor}'
        ctx['cancel_url'] = reverse_lazy('core:cuenta-cobrar-list')
        return ctx


class CuentaPorCobrarDeleteView(LoginRequiredMixin, DeleteView):
    model = CuentaPorCobrar
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:cuenta-cobrar-list')

    def get_queryset(self):
        return CuentaPorCobrar.objects.filter(usuario=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Cuenta por Cobrar'
        ctx['mensaje'] = (
            f'¿Estás seguro de eliminar la cuenta de '
            f'"{self.object.deudor}" con saldo ${self.object.saldo_pendiente:,.2f}?'
        )
        ctx['cancel_url'] = reverse_lazy('core:cuenta-cobrar-list')
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Cuenta por cobrar eliminada.')
        return super().form_valid(form)


# ============================================================
# METAS DE AHORRO
# ============================================================

class MetaAhorroListView(LoginRequiredMixin, ListView):
    model = MetaAhorro
    template_name = 'core/ahorro_list.html'
    context_object_name = 'metas'

    def get_queryset(self):
        return MetaAhorro.objects.filter(usuario=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        metas = ctx['metas']
        ctx['total_meta'] = sum(m.monto_meta for m in metas)
        ctx['total_ahorrado'] = sum(m.monto_actual for m in metas)
        return ctx


class MetaAhorroCreateView(LoginRequiredMixin, CreateView):
    model = MetaAhorro
    form_class = MetaAhorroForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:ahorro-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Meta de ahorro creada correctamente.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Nueva Meta de Ahorro'
        ctx['cancel_url'] = reverse_lazy('core:ahorro-list')
        return ctx


class MetaAhorroUpdateView(LoginRequiredMixin, UpdateView):
    model = MetaAhorro
    form_class = MetaAhorroForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:ahorro-list')

    def get_queryset(self):
        return MetaAhorro.objects.filter(usuario=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, '✓ Meta de ahorro actualizada.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Meta: {self.object.nombre}'
        ctx['cancel_url'] = reverse_lazy('core:ahorro-list')
        return ctx


class MetaAhorroDeleteView(LoginRequiredMixin, DeleteView):
    model = MetaAhorro
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:ahorro-list')

    def get_queryset(self):
        return MetaAhorro.objects.filter(usuario=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Meta de Ahorro'
        ctx['mensaje'] = f'¿Estás seguro de eliminar la meta "{self.object.nombre}"?'
        ctx['cancel_url'] = reverse_lazy('core:ahorro-list')
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Meta de ahorro eliminada.')
        return super().form_valid(form)


# ============================================================
# INVERSIONES
# ============================================================

class InversionListView(LoginRequiredMixin, ListView):
    model = Inversion
    template_name = 'core/inversion_list.html'
    context_object_name = 'inversiones'

    def get_queryset(self):
        return Inversion.objects.filter(usuario=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        inversiones = ctx['inversiones']
        from decimal import Decimal
        ctx['total_invertido'] = sum(i.monto_inicial for i in inversiones) or Decimal('0')
        ctx['total_actual'] = sum(i.monto_actual for i in inversiones) or Decimal('0')
        ctx['total_rendimiento'] = ctx['total_actual'] - ctx['total_invertido']
        return ctx


class InversionCreateView(LoginRequiredMixin, CreateView):
    model = Inversion
    form_class = InversionForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:inversion-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Inversión registrada correctamente.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Registrar Inversión'
        ctx['cancel_url'] = reverse_lazy('core:inversion-list')
        return ctx


class InversionUpdateView(LoginRequiredMixin, UpdateView):
    model = Inversion
    form_class = InversionForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('core:inversion-list')

    def get_queryset(self):
        return Inversion.objects.filter(usuario=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, '✓ Inversión actualizada.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Inversión: {self.object.nombre}'
        ctx['cancel_url'] = reverse_lazy('core:inversion-list')
        return ctx


class InversionDeleteView(LoginRequiredMixin, DeleteView):
    model = Inversion
    template_name = 'core/confirm_delete.html'
    success_url = reverse_lazy('core:inversion-list')

    def get_queryset(self):
        return Inversion.objects.filter(usuario=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Inversión'
        ctx['mensaje'] = f'¿Estás seguro de eliminar la inversión "{self.object.nombre}"?'
        ctx['cancel_url'] = reverse_lazy('core:inversion-list')
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Inversión eliminada.')
        return super().form_valid(form)


# ============================================================
# IMPORTAR EXCEL
# ============================================================

class ImportarExcelView(LoginRequiredMixin, View):
    template_name = 'core/importar.html'

    def get(self, request):
        cats = ['Vivienda', 'Servicios Públicos', 'Alimentación', 'Transporte',
                'Salud', 'Educación', 'Entretenimiento', 'Deudas', 'Ahorro', 'Otros']
        return render(request, self.template_name, {'categorias': cats})

    def post(self, request):
        accion = request.POST.get('accion', 'preview')

        # ── Confirmar importación (datos en sesión) ──────────
        if accion == 'importar':
            datos = request.session.pop('importar_datos', None)
            if not datos:
                messages.error(request, 'Sesión expirada. Sube el archivo de nuevo.')
                return redirect('core:importar')
            conteo = _ejecutar_importacion(request.user, datos)
            msgs = []
            if conteo['ingresos_fijos']:
                msgs.append(f"{conteo['ingresos_fijos']} ingreso(s) fijo(s)")
            if conteo['gastos_fijos']:
                msgs.append(f"{conteo['gastos_fijos']} gasto(s) fijo(s)")
            if conteo['deudas']:
                msgs.append(f"{conteo['deudas']} deuda(s)")
            if conteo['cuentas_cobrar']:
                msgs.append(f"{conteo['cuentas_cobrar']} cuenta(s) por cobrar")
            messages.success(request, f"✓ Importación exitosa: {', '.join(msgs) or '0 registros'}.")
            return redirect('core:dashboard')

        # ── Preview (primer paso: subir archivo) ─────────────
        archivo = request.FILES.get('archivo')
        if not archivo:
            messages.error(request, 'Selecciona un archivo Excel (.xlsx).')
            return render(request, self.template_name)

        if not archivo.name.lower().endswith(('.xlsx', '.xls')):
            messages.error(request, 'Solo se aceptan archivos .xlsx o .xls.')
            return render(request, self.template_name)

        try:
            from . import importar as mod
            datos = mod.parsear_excel(archivo)

            # Serializar para sesión (Decimal → str)
            datos_json = _serializar_datos(datos)
            request.session['importar_datos'] = datos_json

            total = sum(len(v) for k, v in datos.items() if k != 'errores')
            if total == 0:
                messages.warning(request, 'No se encontraron datos reconocibles en el archivo.')
                return render(request, self.template_name)

            return render(request, 'core/importar_preview.html', {'datos': datos, 'total': total})

        except Exception as e:
            messages.error(request, f'Error al procesar el archivo: {e}')
            return render(request, self.template_name)


class DescargarPlantillaView(LoginRequiredMixin, View):
    def get(self, request):
        from . import importar as mod
        import io
        wb = mod.generar_plantilla()
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        response = HttpResponse(
            buffer.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="plantilla_finanzas.xlsx"'
        return response


def _serializar_datos(datos):
    """Convierte Decimal a str para almacenar en sesión JSON."""
    resultado = {}
    for clave, lista in datos.items():
        resultado[clave] = []
        for item in lista:
            item_serial = {}
            for k, v in item.items():
                item_serial[k] = str(v) if isinstance(v, Decimal) else v
            resultado[clave].append(item_serial)
    return resultado


def _ejecutar_importacion(usuario, datos):
    conteo = {'ingresos_fijos': 0, 'gastos_fijos': 0, 'deudas': 0, 'cuentas_cobrar': 0}

    for item in datos.get('ingresos_fijos', []):
        IngresoFijo.objects.create(
            usuario=usuario,
            nombre=item['nombre'],
            monto=Decimal(item['monto']),
            dia_del_mes=int(item.get('dia_del_mes', 15)),
            activo=True,
        )
        conteo['ingresos_fijos'] += 1

    for item in datos.get('gastos_fijos', []):
        GastoFijo.objects.create(
            usuario=usuario,
            nombre=item['nombre'],
            monto=Decimal(item['monto']),
            dia_limite_pago=int(item.get('dia_limite_pago', 1)),
            categoria=item.get('categoria', 'otros'),
            activo=True,
        )
        conteo['gastos_fijos'] += 1

    for item in datos.get('deudas', []):
        Deuda.objects.create(
            usuario=usuario,
            entidad=item['entidad'],
            valor_total_a_pagar=Decimal(item['valor_total_a_pagar']),
            cuota_mensual=Decimal(item['cuota_mensual']),
            tasa_interes_anual=float(item.get('tasa_interes_anual', 0)),
            tasa_interes_mensual=float(item.get('tasa_interes_mensual', 0)),
            cuotas_pendientes=int(item.get('cuotas_pendientes', 12)),
            estado=True,
        )
        conteo['deudas'] += 1

    for item in datos.get('cuentas_cobrar', []):
        fecha = item.get('fecha_prestamo', date.today().isoformat())
        if isinstance(fecha, str):
            from datetime import datetime
            try:
                fecha = datetime.strptime(fecha, '%Y-%m-%d').date()
            except ValueError:
                fecha = date.today()
        CuentaPorCobrar.objects.create(
            usuario=usuario,
            deudor=item['deudor'],
            monto_prestado=Decimal(item['monto_prestado']),
            saldo_pendiente=Decimal(item['saldo_pendiente']),
            fecha_prestamo=fecha,
        )
        conteo['cuentas_cobrar'] += 1

    return conteo
