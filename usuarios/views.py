from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout, update_session_auth_hash
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm, PasswordResetForm, SetPasswordForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from .models import PerfilUsuario
from .forms import RegistroUsuarioForm, CambioPasswordForm, EditarPerfilForm

def login_view(request):
    if request.user.is_authenticated:
        return redirect('lista_hospitales')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"¡Bienvenido, {username}!")
                next_url = request.GET.get('next', 'lista_hospitales')
                return redirect(next_url)
            else:
                messages.error(request, "Usuario o contraseña incorrectos.")
        else:
            messages.error(request, "Por favor, corrige los errores del formulario.")
    else:
        form = AuthenticationForm()

    return render(request, 'usuarios/login.html', {'form': form})

def register_view(request):
    if request.user.is_authenticated:
        return redirect('lista_hospitales')

    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Actualizar el perfil con los datos adicionales
            perfil = user.perfil
            perfil.telefono = form.cleaned_data.get('telefono', '')
            perfil.institucion = form.cleaned_data.get('institucion')
            perfil.save()
            messages.success(request, "✅ Cuenta creada exitosamente. Ahora puedes iniciar sesión.")
            return redirect('login')
        else:
            messages.error(request, "Por favor, corrige los errores del formulario.")
    else:
        form = RegistroUsuarioForm()

    return render(request, 'usuarios/register.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "Has cerrado sesión exitosamente.")
    return redirect('login')

@login_required
def perfil_view(request):
    return render(request, 'usuarios/perfil.html')

@login_required
def cambiar_password_view(request):
    if request.method == 'POST':
        form = CambioPasswordForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Importante: mantiene la sesión activa
            messages.success(request, '✅ Tu contraseña ha sido cambiada exitosamente.')
            return redirect('perfil')
        else:
            messages.error(request, 'Por favor, corrige los errores.')
    else:
        form = CambioPasswordForm(request.user)

    return render(request, 'usuarios/cambiar_password.html', {'form': form})

@login_required
def editar_perfil_view(request):
    perfil = request.user.perfil

    if request.method == 'POST':
        form = EditarPerfilForm(request.user, request.POST, instance=perfil)
        if form.is_valid():
            # Validación adicional: si es encargado, no permitir cambiar institución
            es_encargado = hasattr(request.user, 'perfil') and request.user.perfil.rol == 'encargado'
            if es_encargado and 'institucion' in request.POST:
                # Verificar que la institución no haya cambiado
                institucion_actual = perfil.institucion_id
                institucion_nueva = form.cleaned_data.get('institucion')
                if institucion_nueva and institucion_nueva.id != institucion_actual:
                    messages.error(request, '❌ No puedes cambiar tu institución. Solo el administrador puede hacerlo.')
                    return render(request, 'usuarios/editar_perfil.html', {'form': form})
            
            # Actualizar datos del usuario
            request.user.email = form.cleaned_data['email']
            request.user.first_name = form.cleaned_data['first_name']
            request.user.last_name = form.cleaned_data['last_name']
            request.user.save()

            # Guardar perfil (sin cambiar institución para encargados)
            if es_encargado:
                # El campo está disabled, pero por seguridad explícita
                form.instance.institucion = perfil.institucion
            form.save()
            messages.success(request, '✅ Perfil actualizado exitosamente.')
            return redirect('perfil')
        else:
            messages.error(request, 'Por favor, corrige los errores.')
    else:
        form = EditarPerfilForm(request.user, instance=perfil)

    return render(request, 'usuarios/editar_perfil.html', {'form': form})


# ==================== RECUPERACIÓN DE CONTRASEÑA ====================

def recuperar_password_view(request):
    """Vista para solicitar recuperación de contraseña por email"""
    if request.user.is_authenticated:
        return redirect('lista_hospitales')
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        
        try:
            user = User.objects.get(email=email)
            
            # Generar token de recuperación
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            
            # Construir URL de recuperación
            reset_url = request.build_absolute_uri(
                reverse('restablecer_password', kwargs={'uidb64': uid, 'token': token})
            )
            
            # Enviar email
            subject = 'Recuperar tu contraseña - Salud O\'Higgins'
            message = f"""
Hola {user.first_name or user.username},

Recibimos una solicitud para restablecer tu contraseña.

Haz clic en el siguiente enlace para crear una nueva contraseña:
{reset_url}

Este enlace expirará en 1 hora.

Si no solicitaste un restablecimiento de contraseña, puedes ignorar este email.

---
Sistema de Acreditación Hospitalaria
Servicio de Salud O'Higgins
            """
            
            send_mail(
                subject,
                message,
                'noreply@saludohiggins.cl',
                [email],
                fail_silently=False,
            )
            
            messages.success(request, '✅ Se ha enviado un enlace de recuperación a tu correo. Por favor, revisa tu bandeja de entrada.')
            return redirect('login')
            
        except User.DoesNotExist:
            # Por seguridad, no revelar si el email existe o no
            messages.success(request, '✅ Si el email existe en nuestro sistema, recibirás un enlace de recuperación.')
            return redirect('login')
    
    return render(request, 'usuarios/recuperar_password.html')


def restablecer_password_view(request, uidb64, token):
    """Vista para restablecer la contraseña con el token"""
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    
    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            password = request.POST.get('password')
            confirm_password = request.POST.get('confirm_password')
            
            if not password or not confirm_password:
                messages.error(request, 'Por favor, completa ambos campos.')
            elif password != confirm_password:
                messages.error(request, 'Las contraseñas no coinciden.')
            elif len(password) < 8:
                messages.error(request, 'La contraseña debe tener al menos 8 caracteres.')
            else:
                user.set_password(password)
                user.save()
                messages.success(request, '✅ Tu contraseña ha sido restablecida exitosamente. Ya puedes iniciar sesión.')
                return redirect('login')
        
        return render(request, 'usuarios/restablecer_password.html', {
            'uidb64': uidb64,
            'token': token,
            'valid_link': True
        })
    else:
        return render(request, 'usuarios/restablecer_password.html', {
            'valid_link': False
        })
