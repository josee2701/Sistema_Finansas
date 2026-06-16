from django import forms
from .models import Deuda

_INPUT = (
    "w-full px-3 py-2 border border-gray-300 rounded-lg text-sm "
    "focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent "
    "bg-white text-gray-900"
)
_CHECKBOX = "h-4 w-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500 cursor-pointer"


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
