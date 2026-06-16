from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

admin.site.site_header = "Finanzas Personales — Admin"
admin.site.site_title = "Admin"
admin.site.index_title = "Panel de Administración"

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(
        template_name='usuarios/login.html',
        redirect_authenticated_user=True,
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('', include('tablero.urls')),
    path('', include('usuarios.urls')),
    path('', include('ingresos.urls')),
    path('', include('gastos.urls')),
    path('', include('deudas.urls')),
    path('', include('cuentas_cobrar.urls')),
    path('', include('ahorro.urls')),
    path('', include('inversiones.urls')),
    path('', include('importador.urls')),
]
