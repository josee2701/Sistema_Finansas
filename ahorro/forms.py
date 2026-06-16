from django import forms
from .models import MetaAhorro

_INPUT = (
    "w-full px-3 py-2 border border-gray-300 rounded-lg text-sm "
    "focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent "
    "bg-white text-gray-900"
)
_TEXTAREA = (
    "w-full px-3 py-2 border border-gray-300 rounded-lg text-sm "
    "focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent "
    "bg-white text-gray-900 resize-none"
)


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
