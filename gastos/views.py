from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages

from comun.mixins import UsuarioFilterMixin
from .models import GastoFijo, GastoGeneral
from .forms import GastoFijoForm, GastoGeneralForm


# ============================================================
# GASTOS FIJOS
# ============================================================

class GastoFijoListView(UsuarioFilterMixin, ListView):
    model = GastoFijo
    template_name = 'gastos/gasto_fijo_list.html'
    context_object_name = 'gastos_fijos'

    def get_queryset(self):
        return GastoFijo.objects.filter(usuario=self.request.user).order_by('categoria', 'nombre')


class GastoFijoCreateView(UsuarioFilterMixin, CreateView):
    model = GastoFijo
    form_class = GastoFijoForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('gastos:gasto-fijo-list')
    titulo = 'Registrar Gasto Fijo Mensual'
    subtitulo = 'Este gasto se contará automáticamente todos los meses'
    cancel_url = reverse_lazy('gastos:gasto-fijo-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Gasto fijo registrado correctamente.')
        return super().form_valid(form)


class GastoFijoUpdateView(UsuarioFilterMixin, UpdateView):
    model = GastoFijo
    form_class = GastoFijoForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('gastos:gasto-fijo-list')
    cancel_url = reverse_lazy('gastos:gasto-fijo-list')

    def form_valid(self, form):
        messages.success(self.request, '✓ Gasto fijo actualizado.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Gasto Fijo: {self.object.nombre}'
        return ctx


class GastoFijoDeleteView(UsuarioFilterMixin, DeleteView):
    model = GastoFijo
    template_name = 'comun/confirm_delete.html'
    success_url = reverse_lazy('gastos:gasto-fijo-list')
    cancel_url = reverse_lazy('gastos:gasto-fijo-list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Gasto Fijo'
        ctx['mensaje'] = (
            f'¿Estás seguro de eliminar el gasto fijo '
            f'"{self.object.nombre}" por ${self.object.monto:,.2f}/mes?'
        )
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Gasto fijo eliminado.')
        return super().form_valid(form)


# ============================================================
# GASTOS VARIABLES
# ============================================================

class GastoGeneralListView(UsuarioFilterMixin, ListView):
    model = GastoGeneral
    template_name = 'gastos/gasto_list.html'
    context_object_name = 'gastos'

    def get_queryset(self):
        return GastoGeneral.objects.filter(usuario=self.request.user).order_by('fecha_de_pago')


class GastoGeneralCreateView(UsuarioFilterMixin, CreateView):
    model = GastoGeneral
    form_class = GastoGeneralForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('gastos:gasto-list')
    titulo = 'Registrar Gasto Variable'
    subtitulo = 'Para gastos únicos o no recurrentes de este mes'
    cancel_url = reverse_lazy('gastos:gasto-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Gasto variable registrado.')
        return super().form_valid(form)


class GastoGeneralUpdateView(UsuarioFilterMixin, UpdateView):
    model = GastoGeneral
    form_class = GastoGeneralForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('gastos:gasto-list')
    cancel_url = reverse_lazy('gastos:gasto-list')

    def form_valid(self, form):
        messages.success(self.request, '✓ Gasto actualizado.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Gasto: {self.object.nombre}'
        return ctx


class GastoGeneralDeleteView(UsuarioFilterMixin, DeleteView):
    model = GastoGeneral
    template_name = 'comun/confirm_delete.html'
    success_url = reverse_lazy('gastos:gasto-list')
    cancel_url = reverse_lazy('gastos:gasto-list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Gasto Variable'
        ctx['mensaje'] = (
            f'¿Estás seguro de eliminar el gasto '
            f'"{self.object.nombre}" por ${self.object.monto:,.2f}?'
        )
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Gasto eliminado.')
        return super().form_valid(form)
