from django.urls import path
from . import views

app_name = 'ahorro'

urlpatterns = [
    path('ahorro/', views.MetaAhorroListView.as_view(), name='ahorro-list'),
    path('ahorro/nuevo/', views.MetaAhorroCreateView.as_view(), name='ahorro-create'),
    path('ahorro/<int:pk>/editar/', views.MetaAhorroUpdateView.as_view(), name='ahorro-update'),
    path('ahorro/<int:pk>/eliminar/', views.MetaAhorroDeleteView.as_view(), name='ahorro-delete'),
]
