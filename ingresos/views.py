from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages

from comun.mixins import UsuarioFilterMixin
from .models import IngresoFijo, Ingreso
from .forms import IngresoFijoForm, IngresoForm


# ============================================================
# INGRESOS FIJOS
# ============================================================

class IngresoFijoListView(UsuarioFilterMixin, ListView):
    model = IngresoFijo
    template_name = 'ingresos/ingreso_fijo_list.html'
    context_object_name = 'ingresos_fijos'

    def get_queryset(self):
        return IngresoFijo.objects.filter(usuario=self.request.user).order_by('nombre')


class IngresoFijoCreateView(UsuarioFilterMixin, CreateView):
    model = IngresoFijo
    form_class = IngresoFijoForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('ingresos:ingreso-fijo-list')
    titulo = 'Registrar Ingreso Fijo Mensual'
    subtitulo = 'Este ingreso se contará automáticamente todos los meses'
    cancel_url = reverse_lazy('ingresos:ingreso-fijo-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Ingreso fijo registrado correctamente.')
        return super().form_valid(form)


class IngresoFijoUpdateView(UsuarioFilterMixin, UpdateView):
    model = IngresoFijo
    form_class = IngresoFijoForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('ingresos:ingreso-fijo-list')
    cancel_url = reverse_lazy('ingresos:ingreso-fijo-list')

    def form_valid(self, form):
        messages.success(self.request, '✓ Ingreso fijo actualizado.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Ingreso Fijo: {self.object.nombre}'
        return ctx


class IngresoFijoDeleteView(UsuarioFilterMixin, DeleteView):
    model = IngresoFijo
    template_name = 'comun/confirm_delete.html'
    success_url = reverse_lazy('ingresos:ingreso-fijo-list')
    cancel_url = reverse_lazy('ingresos:ingreso-fijo-list')
    titulo = 'Eliminar Ingreso Fijo'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Ingreso Fijo'
        ctx['mensaje'] = (
            f'¿Estás seguro de eliminar el ingreso fijo '
            f'"{self.object.nombre}" por ${self.object.monto:,.2f}/mes?'
        )
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Ingreso fijo eliminado.')
        return super().form_valid(form)


# ============================================================
# INGRESOS ADICIONALES
# ============================================================

class IngresoListView(UsuarioFilterMixin, ListView):
    model = Ingreso
    template_name = 'ingresos/ingreso_list.html'
    context_object_name = 'ingresos'

    def get_queryset(self):
        return Ingreso.objects.filter(usuario=self.request.user).order_by('-fecha_ingreso')


class IngresoCreateView(UsuarioFilterMixin, CreateView):
    model = Ingreso
    form_class = IngresoForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('ingresos:ingreso-list')
    titulo = 'Registrar Ingreso Adicional'
    subtitulo = 'Para ingresos únicos o no recurrentes de este mes'
    cancel_url = reverse_lazy('ingresos:ingreso-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Ingreso adicional registrado.')
        return super().form_valid(form)


class IngresoUpdateView(UsuarioFilterMixin, UpdateView):
    model = Ingreso
    form_class = IngresoForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('ingresos:ingreso-list')
    cancel_url = reverse_lazy('ingresos:ingreso-list')

    def form_valid(self, form):
        messages.success(self.request, '✓ Ingreso actualizado.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Ingreso: {self.object.origen}'
        return ctx


class IngresoDeleteView(UsuarioFilterMixin, DeleteView):
    model = Ingreso
    template_name = 'comun/confirm_delete.html'
    success_url = reverse_lazy('ingresos:ingreso-list')
    cancel_url = reverse_lazy('ingresos:ingreso-list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Ingreso Adicional'
        ctx['mensaje'] = (
            f'¿Estás seguro de eliminar el ingreso '
            f'"{self.object.origen}" por ${self.object.monto:,.2f}?'
        )
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Ingreso eliminado.')
        return super().form_valid(form)
