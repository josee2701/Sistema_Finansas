from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # ── Auth ──────────────────────────────────────────────────────
    path('registro/', views.RegistroView.as_view(), name='registro'),

    # ── Dashboard ─────────────────────────────────────────────────
    path('', views.DashboardView.as_view(), name='dashboard'),
    path('consejo-financiero/', views.ConsejoFinancieroView.as_view(), name='consejo-financiero'),

    # ── Ingresos Fijos (recurrentes) ──────────────────────────────
    path('ingresos-fijos/', views.IngresoFijoListView.as_view(), name='ingreso-fijo-list'),
    path('ingresos-fijos/nuevo/', views.IngresoFijoCreateView.as_view(), name='ingreso-fijo-create'),
    path('ingresos-fijos/<int:pk>/editar/', views.IngresoFijoUpdateView.as_view(), name='ingreso-fijo-update'),
    path('ingresos-fijos/<int:pk>/eliminar/', views.IngresoFijoDeleteView.as_view(), name='ingreso-fijo-delete'),

    # ── Ingresos Adicionales (puntuales) ──────────────────────────
    path('ingresos/', views.IngresoListView.as_view(), name='ingreso-list'),
    path('ingresos/nuevo/', views.IngresoCreateView.as_view(), name='ingreso-create'),
    path('ingresos/<int:pk>/editar/', views.IngresoUpdateView.as_view(), name='ingreso-update'),
    path('ingresos/<int:pk>/eliminar/', views.IngresoDeleteView.as_view(), name='ingreso-delete'),

    # ── Gastos Fijos (recurrentes) ────────────────────────────────
    path('gastos-fijos/', views.GastoFijoListView.as_view(), name='gasto-fijo-list'),
    path('gastos-fijos/nuevo/', views.GastoFijoCreateView.as_view(), name='gasto-fijo-create'),
    path('gastos-fijos/<int:pk>/editar/', views.GastoFijoUpdateView.as_view(), name='gasto-fijo-update'),
    path('gastos-fijos/<int:pk>/eliminar/', views.GastoFijoDeleteView.as_view(), name='gasto-fijo-delete'),

    # ── Gastos Variables (puntuales) ──────────────────────────────
    path('gastos/', views.GastoGeneralListView.as_view(), name='gasto-list'),
    path('gastos/nuevo/', views.GastoGeneralCreateView.as_view(), name='gasto-create'),
    path('gastos/<int:pk>/editar/', views.GastoGeneralUpdateView.as_view(), name='gasto-update'),
    path('gastos/<int:pk>/eliminar/', views.GastoGeneralDeleteView.as_view(), name='gasto-delete'),

    # ── Deudas ────────────────────────────────────────────────────
    path('deudas/', views.DeudaListView.as_view(), name='deuda-list'),
    path('deudas/nuevo/', views.DeudaCreateView.as_view(), name='deuda-create'),
    path('deudas/<int:pk>/editar/', views.DeudaUpdateView.as_view(), name='deuda-update'),
    path('deudas/<int:pk>/eliminar/', views.DeudaDeleteView.as_view(), name='deuda-delete'),

    # ── Cuentas por Cobrar ────────────────────────────────────────
    path('cuentas-cobrar/', views.CuentaPorCobrarListView.as_view(), name='cuenta-cobrar-list'),
    path('cuentas-cobrar/nuevo/', views.CuentaPorCobrarCreateView.as_view(), name='cuenta-cobrar-create'),
    path('cuentas-cobrar/<int:pk>/editar/', views.CuentaPorCobrarUpdateView.as_view(), name='cuenta-cobrar-update'),
    path('cuentas-cobrar/<int:pk>/eliminar/', views.CuentaPorCobrarDeleteView.as_view(), name='cuenta-cobrar-delete'),

    # ── Metas de Ahorro ───────────────────────────────────────────
    path('ahorro/', views.MetaAhorroListView.as_view(), name='ahorro-list'),
    path('ahorro/nuevo/', views.MetaAhorroCreateView.as_view(), name='ahorro-create'),
    path('ahorro/<int:pk>/editar/', views.MetaAhorroUpdateView.as_view(), name='ahorro-update'),
    path('ahorro/<int:pk>/eliminar/', views.MetaAhorroDeleteView.as_view(), name='ahorro-delete'),

    # ── Inversiones ───────────────────────────────────────────────
    path('inversiones/', views.InversionListView.as_view(), name='inversion-list'),
    path('inversiones/nuevo/', views.InversionCreateView.as_view(), name='inversion-create'),
    path('inversiones/<int:pk>/editar/', views.InversionUpdateView.as_view(), name='inversion-update'),
    path('inversiones/<int:pk>/eliminar/', views.InversionDeleteView.as_view(), name='inversion-delete'),

    # ── Importar Excel ────────────────────────────────────────
    path('importar/', views.ImportarExcelView.as_view(), name='importar'),
    path('importar/plantilla/', views.DescargarPlantillaView.as_view(), name='plantilla'),
]
