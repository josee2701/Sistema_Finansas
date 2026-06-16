from django.urls import path
from . import views

app_name = 'inversiones'

urlpatterns = [
    path('inversiones/', views.InversionListView.as_view(), name='inversion-list'),
    path('inversiones/nuevo/', views.InversionCreateView.as_view(), name='inversion-create'),
    path('inversiones/<int:pk>/editar/', views.InversionUpdateView.as_view(), name='inversion-update'),
    path('inversiones/<int:pk>/eliminar/', views.InversionDeleteView.as_view(), name='inversion-delete'),
]
