from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

_INPUT = (
    "w-full px-3 py-2 border border-gray-300 rounded-lg text-sm "
    "focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent "
    "bg-white text-gray-900"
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
