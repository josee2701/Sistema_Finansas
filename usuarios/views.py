from django.views.generic import FormView
from django.urls import reverse_lazy
from django.contrib import messages

from .forms import RegistroForm


class RegistroView(FormView):
    template_name = 'usuarios/registro.html'
    form_class = RegistroForm
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        form.save()
        messages.success(self.request, '✓ Cuenta creada. Ahora puedes iniciar sesión.')
        return super().form_valid(form)
