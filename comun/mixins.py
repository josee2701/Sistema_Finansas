"""
Mixins compartidos para todas las apps de dominio.

UsuarioFilterMixin centraliza:
- LoginRequiredMixin (protección de vistas)
- Filtrado por usuario=request.user en get_queryset()
- Inyección de titulo / subtitulo / cancel_url en get_context_data()

Las vistas CRUD de dominio heredan de este mixin en lugar de
duplicar el patrón manualmente en cada app.
"""

from django.contrib.auth.mixins import LoginRequiredMixin


class UsuarioFilterMixin(LoginRequiredMixin):
    """
    Mixin base para vistas CRUD que operan sobre modelos propios del usuario.

    - Garantiza autenticación vía LoginRequiredMixin.
    - Filtra get_queryset() al usuario autenticado (override en vistas que lo necesiten).
    - Propaga titulo, subtitulo y cancel_url al contexto del template.
    """

    titulo = ''
    subtitulo = ''
    cancel_url = '/'

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(usuario=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.setdefault('titulo', self.titulo)
        ctx.setdefault('subtitulo', self.subtitulo)
        ctx.setdefault('cancel_url', self.cancel_url)
        return ctx
