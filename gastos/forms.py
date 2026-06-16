from django import forms
from .models import GastoFijo, GastoGeneral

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
