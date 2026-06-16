from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages

from comun.mixins import UsuarioFilterMixin
from .models import MetaAhorro
from .forms import MetaAhorroForm


class MetaAhorroListView(UsuarioFilterMixin, ListView):
    model = MetaAhorro
    template_name = 'ahorro/ahorro_list.html'
    context_object_name = 'metas'

    def get_queryset(self):
        return MetaAhorro.objects.filter(usuario=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        metas = ctx['metas']
        ctx['total_meta'] = sum(m.monto_meta for m in metas)
        ctx['total_ahorrado'] = sum(m.monto_actual for m in metas)
        return ctx


class MetaAhorroCreateView(UsuarioFilterMixin, CreateView):
    model = MetaAhorro
    form_class = MetaAhorroForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('ahorro:ahorro-list')
    titulo = 'Nueva Meta de Ahorro'
    cancel_url = reverse_lazy('ahorro:ahorro-list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        messages.success(self.request, '✓ Meta de ahorro creada correctamente.')
        return super().form_valid(form)


class MetaAhorroUpdateView(UsuarioFilterMixin, UpdateView):
    model = MetaAhorro
    form_class = MetaAhorroForm
    template_name = 'comun/item_form.html'
    success_url = reverse_lazy('ahorro:ahorro-list')
    cancel_url = reverse_lazy('ahorro:ahorro-list')

    def form_valid(self, form):
        messages.success(self.request, '✓ Meta de ahorro actualizada.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = f'Editar Meta: {self.object.nombre}'
        return ctx


class MetaAhorroDeleteView(UsuarioFilterMixin, DeleteView):
    model = MetaAhorro
    template_name = 'comun/confirm_delete.html'
    success_url = reverse_lazy('ahorro:ahorro-list')
    cancel_url = reverse_lazy('ahorro:ahorro-list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Eliminar Meta de Ahorro'
        ctx['mensaje'] = f'¿Estás seguro de eliminar la meta "{self.object.nombre}"?'
        return ctx

    def form_valid(self, form):
        messages.success(self.request, '✓ Meta de ahorro eliminada.')
        return super().form_valid(form)
