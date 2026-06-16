from django import forms
from .models import CuentaPorCobrar

_INPUT = (
    "w-full px-3 py-2 border border-gray-300 rounded-lg text-sm "
    "focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent "
    "bg-white text-gray-900"
)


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
