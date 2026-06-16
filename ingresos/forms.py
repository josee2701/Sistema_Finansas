from django import forms
from .models import IngresoFijo, Ingreso

_INPUT = (
    "w-full px-3 py-2 border border-gray-300 rounded-lg text-sm "
    "focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent "
    "bg-white text-gray-900"
)
_CHECKBOX = "h-4 w-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500 cursor-pointer"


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
