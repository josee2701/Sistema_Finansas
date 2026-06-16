from django.urls import path
from . import views

app_name = 'tablero'

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('consejo-financiero/', views.ConsejoFinancieroView.as_view(), name='consejo-financiero'),
]
