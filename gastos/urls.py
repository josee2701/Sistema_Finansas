from django.urls import path
from . import views

app_name = 'gastos'

urlpatterns = [
    # Gastos Fijos (recurrentes)
    path('gastos-fijos/', views.GastoFijoListView.as_view(), name='gasto-fijo-list'),
    path('gastos-fijos/nuevo/', views.GastoFijoCreateView.as_view(), name='gasto-fijo-create'),
    path('gastos-fijos/<int:pk>/editar/', views.GastoFijoUpdateView.as_view(), name='gasto-fijo-update'),
    path('gastos-fijos/<int:pk>/eliminar/', views.GastoFijoDeleteView.as_view(), name='gasto-fijo-delete'),

    # Gastos Variables (puntuales)
    path('gastos/', views.GastoGeneralListView.as_view(), name='gasto-list'),
    path('gastos/nuevo/', views.GastoGeneralCreateView.as_view(), name='gasto-create'),
    path('gastos/<int:pk>/editar/', views.GastoGeneralUpdateView.as_view(), name='gasto-update'),
    path('gastos/<int:pk>/eliminar/', views.GastoGeneralDeleteView.as_view(), name='gasto-delete'),
]
