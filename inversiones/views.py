from decimal import Decimal
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages

from comun.mixins import UsuarioFilterMixin
from .models import Inversion
from .forms import InversionForm


class InversionListView(UsuarioFilterMixin, ListView):
    model = Inversion
    template_name = 'inversiones/inversion_list.html'
    context_object_name = 'inversiones'

    def get_queryset(self):
        return Inversion.objects.filter(usuario=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        inversiones = ctx['inversiones']
        ctx['total_invertido'] = sum(i.monto_inicial for i in inversiones) or Decimal('0')
        ctx['total_actual'] = sum(i.monto_actual for i in inversiones) or Decimal('0')
        ctx['total_rendimiento'] = ctx['total_actual'] - ctx['total_invertido']
        return ctx


class InversionCreateView(UsuarioFilterMixin, CreateView):
    model = Inversion
    form_class = InversionForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('inversiones:inversion-list')
    titulo = 'Registrar Inversión'
    cancel_url = reverse_lazy('inversiones:inversion-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Inversión registrada correctamente.')
        return super().form_valid(form)


class InversionUpdateView(UsuarioFilterMixin, UpdateView):
    model = Inversion
    form_class = InversionForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('inversiones:inversion-list')
    cancel_url = reverse_lazy('inversiones:inversion-list')

    def form_valid(self, form):
        messages.success(self.request, '✓ Inversión actualizada.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Inversión: {self.object.nombre}'
        return ctx


class InversionDeleteView(UsuarioFilterMixin, DeleteView):
    model = Inversion
    template_name = 'comun/confirm_delete.html'
    success_url = reverse_lazy('inversiones:inversion-list')
    cancel_url = reverse_lazy('inversiones:inversion-list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Inversión'
        ctx['mensaje'] = f'¿Estás seguro de eliminar la inversión "{self.object.nombre}"?'
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Inversión eliminada.')
        return super().form_valid(form)
