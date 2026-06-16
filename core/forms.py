from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import (
    IngresoFijo, Ingreso, GastoFijo, GastoGeneral,
    Deuda, CuentaPorCobrar, MetaAhorro, Inversion
)

_INPUT = (
    "w-full px-3 py-2 border border-gray-300 rounded-lg text-sm "
    "focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent "
    "bg-white text-gray-900"
)
_SELECT = (
    "w-full px-3 py-2 border border-gray-300 rounded-lg text-sm "
    "focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent "
    "bg-white text-gray-900"
)
_CHECKBOX = "h-4 w-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500 cursor-pointer"
_TEXTAREA = (
    "w-full px-3 py-2 border border-gray-300 rounded-lg text-sm "
    "focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent "
    "bg-white text-gray-900 resize-none"
)


class RegistroForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=30, required=True, label="Nombre",
        widget=forms.TextInput(attrs={'class': _INPUT, 'placeholder': 'Tu nombre'})
    )
    last_name = forms.CharField(
        max_length=30, required=False, label="Apellido",
        widget=forms.TextInput(attrs={'class': _INPUT, 'placeholder': 'Tu apellido (opcional)'})
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': _INPUT,
                'placeholder': 'Nombre de usuario (sin espacios)'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': _INPUT, 'placeholder': 'Contraseña'})
        self.fields['password2'].widget.attrs.update({'class': _INPUT, 'placeholder': 'Confirma la contraseña'})
        self.fields['username'].label = "Usuario"
        self.fields['password1'].label = "Contraseña"
        self.fields['password2'].label = "Confirmar Contraseña"


class IngresoFijoForm(forms.ModelForm):
    class Meta:
        model = IngresoFijo
        fields = ['nombre', 'monto', 'dia_del_mes', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': _INPUT,
                'placeholder': 'Ej: Salario, Pensión, Arriendo que me pagan...'
            }),
            'monto': forms.NumberInput(attrs={
                'class': _INPUT, 'step': '0.01', 'min': '0', 'placeholder': '0.00'
            }),
            'dia_del_mes': forms.NumberInput(attrs={
                'class': _INPUT, 'min': '1', 'max': '28', 'placeholder': 'Ej: 15'
            }),
            'activo': forms.CheckboxInput(attrs={'class': _CHECKBOX}),
        }
        labels = {
            'nombre': 'Nombre del Ingreso',
            'monto': 'Monto Mensual',
            'dia_del_mes': 'Día del mes en que lo recibes',
            'activo': '¿Activo? (desmarca si ya no lo recibes)',
        }


class IngresoForm(forms.ModelForm):
    class Meta:
        model = Ingreso
        fields = ['origen', 'monto', 'fecha_ingreso']
        widgets = {
            'origen': forms.TextInput(attrs={
                'class': _INPUT,
                'placeholder': 'Ej: Freelance, Bono, Venta de artículo...'
            }),
            'monto': forms.NumberInput(attrs={
                'class': _INPUT, 'step': '0.01', 'min': '0', 'placeholder': '0.00'
            }),
            'fecha_ingreso': forms.DateInput(attrs={'class': _INPUT, 'type': 'date'}),
        }
        labels = {
            'origen': 'Origen del Ingreso',
            'monto': 'Monto',
            'fecha_ingreso': 'Fecha de Ingreso',
        }


class GastoFijoForm(forms.ModelForm):
    class Meta:
        model = GastoFijo
        fields = ['nombre', 'monto', 'dia_limite_pago', 'categoria', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': _INPUT,
                'placeholder': 'Ej: Arriendo, Plan de datos, Seguro...'
            }),
            'monto': forms.NumberInput(attrs={
                'class': _INPUT, 'step': '0.01', 'min': '0', 'placeholder': '0.00'
            }),
            'dia_limite_pago': forms.NumberInput(attrs={
                'class': _INPUT, 'min': '1', 'max': '28', 'placeholder': 'Ej: 5'
            }),
            'categoria': forms.Select(attrs={'class': _SELECT}),
            'activo': forms.CheckboxInput(attrs={'class': _CHECKBOX}),
        }
        labels = {
            'nombre': 'Nombre del Gasto',
            'monto': 'Monto Mensual',
            'dia_limite_pago': 'Día límite de pago',
            'categoria': 'Categoría',
            'activo': '¿Activo? (desmarca si ya no tienes este gasto)',
        }


class GastoGeneralForm(forms.ModelForm):
    class Meta:
        model = GastoGeneral
        fields = ['nombre', 'monto', 'fecha_de_pago', 'categoria']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': _INPUT,
                'placeholder': 'Ej: Mercado extra, Ropa, Médico...'
            }),
            'monto': forms.NumberInput(attrs={
                'class': _INPUT, 'step': '0.01', 'min': '0', 'placeholder': '0.00'
            }),
            'fecha_de_pago': forms.DateInput(attrs={'class': _INPUT, 'type': 'date'}),
            'categoria': forms.Select(attrs={'class': _SELECT}),
        }
        labels = {
            'nombre': 'Nombre del Gasto',
            'monto': 'Monto',
            'fecha_de_pago': 'Fecha de Pago',
            'categoria': 'Categoría',
        }


class DeudaForm(forms.ModelForm):
    class Meta:
        model = Deuda
        fields = [
            'entidad', 'valor_total_a_pagar', 'tasa_interes_mensual',
            'tasa_interes_anual', 'cuota_mensual', 'cuotas_pendientes', 'estado'
        ]
        widgets = {
            'entidad': forms.TextInput(attrs={
                'class': _INPUT, 'placeholder': 'Ej: Banco de Bogotá, Nequi, Rappi...'
            }),
            'valor_total_a_pagar': forms.NumberInput(attrs={
                'class': _INPUT, 'step': '0.01', 'min': '0', 'placeholder': '0.00'
            }),
            'tasa_interes_mensual': forms.NumberInput(attrs={
                'class': _INPUT, 'step': '0.01', 'min': '0', 'placeholder': 'Ej: 1.5'
            }),
            'tasa_interes_anual': forms.NumberInput(attrs={
                'class': _INPUT, 'step': '0.01', 'min': '0', 'placeholder': 'Ej: 18'
            }),
            'cuota_mensual': forms.NumberInput(attrs={
                'class': _INPUT, 'step': '0.01', 'min': '0', 'placeholder': '0.00'
            }),
            'cuotas_pendientes': forms.NumberInput(attrs={
                'class': _INPUT, 'min': '0', 'placeholder': 'Ej: 24'
            }),
            'estado': forms.CheckboxInput(attrs={'class': _CHECKBOX}),
        }
        labels = {
            'entidad': 'Entidad / Banco',
            'valor_total_a_pagar': 'Valor Total a Pagar (con intereses)',
            'tasa_interes_mensual': 'Tasa de Interés Mensual (%)',
            'tasa_interes_anual': 'Tasa de Interés Anual (%)',
            'cuota_mensual': 'Cuota Mensual',
            'cuotas_pendientes': 'Cuotas Pendientes',
            'estado': '¿Deuda Activa? (desmarca cuando la pagues)',
        }


class CuentaPorCobrarForm(forms.ModelForm):
    class Meta:
        model = CuentaPorCobrar
        fields = ['deudor', 'monto_prestado', 'fecha_prestamo', 'saldo_pendiente']
        widgets = {
            'deudor': forms.TextInput(attrs={
                'class': _INPUT, 'placeholder': 'Nombre de la persona o empresa'
            }),
            'monto_prestado': forms.NumberInput(attrs={
                'class': _INPUT, 'step': '0.01', 'min': '0', 'placeholder': '0.00'
            }),
            'fecha_prestamo': forms.DateInput(attrs={'class': _INPUT, 'type': 'date'}),
            'saldo_pendiente': forms.NumberInput(attrs={
                'class': _INPUT, 'step': '0.01', 'min': '0', 'placeholder': '0.00'
            }),
        }
        labels = {
            'deudor': 'Nombre del Deudor',
            'monto_prestado': 'Monto Original Prestado',
            'fecha_prestamo': 'Fecha del Préstamo',
            'saldo_pendiente': 'Saldo Pendiente por Cobrar',
        }


class MetaAhorroForm(forms.ModelForm):
    class Meta:
        model = MetaAhorro
        fields = ['nombre', 'descripcion', 'monto_meta', 'monto_actual', 'fecha_objetivo']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': _INPUT, 'placeholder': 'Ej: Fondo de emergencia, Viaje a Europa...'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': _TEXTAREA, 'rows': 3, 'placeholder': 'Descripción opcional...'
            }),
            'monto_meta': forms.NumberInput(attrs={
                'class': _INPUT, 'step': '0.01', 'min': '0', 'placeholder': '0.00'
            }),
            'monto_actual': forms.NumberInput(attrs={
                'class': _INPUT, 'step': '0.01', 'min': '0', 'placeholder': '0.00'
            }),
            'fecha_objetivo': forms.DateInput(attrs={'class': _INPUT, 'type': 'date'}),
        }
        labels = {
            'nombre': 'Nombre de la Meta',
            'descripcion': 'Descripción',
            'monto_meta': 'Monto Objetivo',
            'monto_actual': 'Monto Ahorrado Actualmente',
            'fecha_objetivo': 'Fecha Objetivo (opcional)',
        }


class InversionForm(forms.ModelForm):
    class Meta:
        model = Inversion
        fields = ['nombre', 'tipo', 'monto_inicial', 'monto_actual', 'fecha_inicio', 'notas']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': _INPUT, 'placeholder': 'Ej: ETF S&P500, Apartamento Laureles...'
            }),
            'tipo': forms.Select(attrs={'class': _SELECT}),
            'monto_inicial': forms.NumberInput(attrs={
                'class': _INPUT, 'step': '0.01', 'min': '0', 'placeholder': '0.00'
            }),
            'monto_actual': forms.NumberInput(attrs={
                'class': _INPUT, 'step': '0.01', 'min': '0', 'placeholder': '0.00'
            }),
            'fecha_inicio': forms.DateInput(attrs={'class': _INPUT, 'type': 'date'}),
            'notas': forms.Textarea(attrs={
                'class': _TEXTAREA, 'rows': 3, 'placeholder': 'Notas adicionales...'
            }),
        }
        labels = {
            'nombre': 'Nombre de la Inversión',
            'tipo': 'Tipo de Inversión',
            'monto_inicial': 'Monto Invertido',
            'monto_actual': 'Valor Actual',
            'fecha_inicio': 'Fecha de Inicio',
            'notas': 'Notas',
        }
