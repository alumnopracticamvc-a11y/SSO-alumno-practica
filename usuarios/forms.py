from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import PerfilUsuario, RUTEspecial
from .rut_validator import validar_rut, limpiar_rut
from hospitales.models import Hospital

class RegistroUsuarioForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        help_text="Ingresa un email válido. Se usará para notificaciones."
    )
    first_name = forms.CharField(
        max_length=30,
        required=True,
        help_text="Tu nombre real."
    )
    last_name = forms.CharField(
        max_length=30,
        required=True,
        help_text="Tu apellido."
    )
    rut = forms.CharField(
        max_length=12,
        required=True,
        label="RUT",
        help_text="Formato: 12345678-K (sin puntos, con dígito verificador)",
        widget=forms.TextInput(attrs={'placeholder': '12345678-K', 'autocomplete': 'off'})
    )
    telefono = forms.CharField(
        max_length=20,
        required=False,
        help_text="Número de teléfono (opcional)."
    )
    institucion = forms.ModelChoiceField(
        queryset=Hospital.objects.all(),
        required=False,
        empty_label="Selecciona una institución",
        help_text="Institución o hospital al que perteneces (opcional)."
    )

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "rut", "password1", "password2", "telefono", "institucion")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Personalizar campos
        self.fields['username'].help_text = "Solo letras, números y @/./+/-/_"
        self.fields['password1'].help_text = "Tu contraseña debe tener al menos 8 caracteres."
        self.fields['password2'].help_text = "Repite la contraseña para verificar."
        self.fields['telefono'].widget.attrs.update({'placeholder': 'Ej: +56912345678'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError("Este email ya está registrado.")
        return email

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError("Este nombre de usuario ya existe.")
        return username
    
    def clean_password1(self):
        """Validación más estricta de contraseña"""
        password = self.cleaned_data.get('password1')
        
        if not password:
            raise ValidationError("La contraseña es requerida.")
        
        # Longitud mínima de 10 caracteres (más fuerte que default)
        if len(password) < 10:
            raise ValidationError("La contraseña debe tener al menos 10 caracteres.")
        
        # Verificar que no sea solo letras
        if password.isalpha():
            raise ValidationError("La contraseña debe contener números y caracteres especiales.")
        
        # Verificar que no sea solo números
        if password.isdigit():
            raise ValidationError("La contraseña debe contener letras y caracteres especiales.")
        
        # Verificar que tenga mayúsculas
        if not any(c.isupper() for c in password):
            raise ValidationError("La contraseña debe contener al menos una letra mayúscula.")
        
        # Verificar que tenga minúsculas
        if not any(c.islower() for c in password):
            raise ValidationError("La contraseña debe contener al menos una letra minúscula.")
        
        # Verificar que tenga números
        if not any(c.isdigit() for c in password):
            raise ValidationError("La contraseña debe contener al menos un número.")
        
        return password
    
    def clean_rut(self):
        """Validar RUT en formato chileno"""
        rut = self.cleaned_data.get('rut')
        
        if not rut:
            raise ValidationError("El RUT es requerido.")
        
        # Limpiar RUT (remover espacios y puntos)
        rut_limpio = limpiar_rut(rut)
        
        # Validar formato y dígito verificador
        valido, rut_formateado, error_msg = validar_rut(rut_limpio)
        
        if not valido:
            raise ValidationError(f"RUT inválido: {error_msg}")
        
        # Verificar que no esté duplicado
        if PerfilUsuario.objects.filter(rut=rut_formateado).exists():
            raise ValidationError("Este RUT ya está registrado en el sistema.")
        
        # Devolver RUT formateado correctamente
        return rut_formateado

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']

        if commit:
            user.save()
            # Actualizar perfil creado por el signal
            perfil = user.perfil
            perfil.rut = self.cleaned_data.get('rut')
            perfil.telefono = self.cleaned_data.get('telefono', '')
            perfil.institucion = self.cleaned_data.get('institucion', None)
            perfil.save()
        return user


class CambioPasswordForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].widget.attrs.update({'class': 'form-control'})
        self.fields['new_password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['new_password2'].widget.attrs.update({'class': 'form-control'})


class EditarPerfilForm(forms.ModelForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    rut = forms.CharField(
        max_length=12,
        required=True,
        disabled=True,
        help_text="El RUT no puede ser modificado después de la registro inicial"
    )

    class Meta:
        model = PerfilUsuario
        fields = ('rut', 'telefono', 'institucion')
        widgets = {
            'telefono': forms.TextInput(attrs={'placeholder': 'Ej: +56912345678'}),
            'institucion': forms.Select(attrs={'help_text': 'Tu hospital/institución'}),
        }

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['email'].initial = user.email
            self.fields['first_name'].initial = user.first_name
            self.fields['last_name'].initial = user.last_name
            
            # Si el usuario es encargado, deshabilitar el campo institucion
            if hasattr(user, 'perfil') and user.perfil.rol == 'encargado':
                self.fields['institucion'].disabled = True
                self.fields['institucion'].help_text = 'Este campo es fijo para tu rol. Contacta al administrador para cambios.'