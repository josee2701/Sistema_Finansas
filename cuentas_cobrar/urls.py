from django.urls import path
from . import views

app_name = 'cuentas_cobrar'

urlpatterns = [
    path('cuentas-cobrar/', views.CuentaPorCobrarListView.as_view(), name='cuenta-cobrar-list'),
    path('cuentas-cobrar/nuevo/', views.CuentaPorCobrarCreateView.as_view(), name='cuenta-cobrar-create'),
    path('cuentas-cobrar/<int:pk>/editar/', views.CuentaPorCobrarUpdateView.as_view(), name='cuenta-cobrar-update'),
    path('cuentas-cobrar/<int:pk>/eliminar/', views.CuentaPorCobrarDeleteView.as_view(), name='cuenta-cobrar-delete'),
]
