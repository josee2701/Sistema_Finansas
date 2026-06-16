from django.urls import path
from . import views

app_name = 'deudas'

urlpatterns = [
    path('deudas/', views.DeudaListView.as_view(), name='deuda-list'),
    path('deudas/nuevo/', views.DeudaCreateView.as_view(), name='deuda-create'),
    path('deudas/<int:pk>/editar/', views.DeudaUpdateView.as_view(), name='deuda-update'),
    path('deudas/<int:pk>/eliminar/', views.DeudaDeleteView.as_view(), name='deuda-delete'),
]
