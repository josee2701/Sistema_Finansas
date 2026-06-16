from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages

from comun.mixins import UsuarioFilterMixin
from .models import CuentaPorCobrar
from .forms import CuentaPorCobrarForm


class CuentaPorCobrarListView(UsuarioFilterMixin, ListView):
    model = CuentaPorCobrar
    template_name = 'cuentas_cobrar/cuenta_cobrar_list.html'
    context_object_name = 'cuentas'

    def get_queryset(self):
        return CuentaPorCobrar.objects.filter(usuario=self.request.user).order_by('-fecha_prestamo')


class CuentaPorCobrarCreateView(UsuarioFilterMixin, CreateView):
    model = CuentaPorCobrar
    form_class = CuentaPorCobrarForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('cuentas_cobrar:cuenta-cobrar-list')
    titulo = 'Registrar Cuenta por Cobrar'
    cancel_url = reverse_lazy('cuentas_cobrar:cuenta-cobrar-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Cuenta por cobrar registrada.')
        return super().form_valid(form)


class CuentaPorCobrarUpdateView(UsuarioFilterMixin, UpdateView):
    model = CuentaPorCobrar
    form_class = CuentaPorCobrarForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('cuentas_cobrar:cuenta-cobrar-list')
    cancel_url = reverse_lazy('cuentas_cobrar:cuenta-cobrar-list')

    def form_valid(self, form):
        messages.success(self.request, '✓ Cuenta por cobrar actualizada.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Cuenta: {self.object.deudor}'
        return ctx


class CuentaPorCobrarDeleteView(UsuarioFilterMixin, DeleteView):
    model = CuentaPorCobrar
    template_name = 'comun/confirm_delete.html'
    success_url = reverse_lazy('cuentas_cobrar:cuenta-cobrar-list')
    cancel_url = reverse_lazy('cuentas_cobrar:cuenta-cobrar-list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Cuenta por Cobrar'
        ctx['mensaje'] = (
            f'¿Estás seguro de eliminar la cuenta de '
            f'"{self.object.deudor}" con saldo ${self.object.saldo_pendiente:,.2f}?'
        )
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Cuenta por cobrar eliminada.')
        return super().form_valid(form)
