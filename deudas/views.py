from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages

from comun.mixins import UsuarioFilterMixin
from .models import Deuda
from .forms import DeudaForm


class DeudaListView(UsuarioFilterMixin, ListView):
    model = Deuda
    template_name = 'deudas/deuda_list.html'
    context_object_name = 'deudas'

    def get_queryset(self):
        return Deuda.objects.filter(usuario=self.request.user).order_by('-estado', '-tasa_interes_mensual')


class DeudaCreateView(UsuarioFilterMixin, CreateView):
    model = Deuda
    form_class = DeudaForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('deudas:deuda-list')
    titulo = 'Registrar Nueva Deuda'
    cancel_url = reverse_lazy('deudas:deuda-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Deuda registrada correctamente.')
        return super().form_valid(form)


class DeudaUpdateView(UsuarioFilterMixin, UpdateView):
    model = Deuda
    form_class = DeudaForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('deudas:deuda-list')
    cancel_url = reverse_lazy('deudas:deuda-list')

    def form_valid(self, form):
        messages.success(self.request, '✓ Deuda actualizada.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Deuda: {self.object.entidad}'
        return ctx


class DeudaDeleteView(UsuarioFilterMixin, DeleteView):
    model = Deuda
    template_name = 'comun/confirm_delete.html'
    success_url = reverse_lazy('deudas:deuda-list')
    cancel_url = reverse_lazy('deudas:deuda-list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Deuda'
        ctx['mensaje'] = f'¿Estás seguro de eliminar la deuda con "{self.object.entidad}"?'
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Deuda eliminada.')
        return super().form_valid(form)
