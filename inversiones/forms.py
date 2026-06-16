from django import forms
from .models import Inversion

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
_TEXTAREA = (
    "w-full px-3 py-2 border border-gray-300 rounded-lg text-sm "
    "focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent "
    "bg-white text-gray-900 resize-none"
)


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
