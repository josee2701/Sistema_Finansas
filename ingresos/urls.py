from django.urls import path
from . import views

app_name = 'ingresos'

urlpatterns = [
    # Ingresos Fijos (recurrentes)
    path('ingresos-fijos/', views.IngresoFijoListView.as_view(), name='ingreso-fijo-list'),
    path('ingresos-fijos/nuevo/', views.IngresoFijoCreateView.as_view(), name='ingreso-fijo-create'),
    path('ingresos-fijos/<int:pk>/editar/', views.IngresoFijoUpdateView.as_view(), name='ingreso-fijo-update'),
    path('ingresos-fijos/<int:pk>/eliminar/', views.IngresoFijoDeleteView.as_view(), name='ingreso-fijo-delete'),

    # Ingresos Adicionales (puntuales)
    path('ingresos/', views.IngresoListView.as_view(), name='ingreso-list'),
    path('ingresos/nuevo/', views.IngresoCreateView.as_view(), name='ingreso-create'),
    path('ingresos/<int:pk>/editar/', views.IngresoUpdateView.as_view(), name='ingreso-update'),
    path('ingresos/<int:pk>/eliminar/', views.IngresoDeleteView.as_view(), name='ingreso-delete'),
]
