from django.urls import path
from . import views

app_name = 'importador'

urlpatterns = [
    path('importar/', views.ImportarExcelView.as_view(), name='importar'),
    path('importar/plantilla/', views.DescargarPlantillaView.as_view(), name='plantilla'),
]
