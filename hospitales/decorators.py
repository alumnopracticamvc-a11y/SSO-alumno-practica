"""
Decoradores personalizados para validación de seguridad y permisos
"""
from functools import wraps
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, get_object_or_404
from django.http import HttpResponseForbidden
from .models import Hospital


def require_hospital_access(view_func):
    """
    Decorador que valida que el usuario tenga acceso al hospital especificado.
    
    Reglas de acceso:
    - Admins/superusers: Acceso a todos los hospitales
    - Otros usuarios: SOLO a su hospital asignado en perfil.institucion
    - Usuarios sin perfil: Acceso denegado
    
    Uso: @require_hospital_access
    Las vistas deben tener parámetro 'hospital_id' en la firma ó en kwargs
    """
    @login_required
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        # Extraer hospital_id de kwargs
        hospital_id = kwargs.get('hospital_id')
        
        if not hospital_id:
            return HttpResponseForbidden(
                '<h1>Error de Configuración</h1>'
                '<p>hospital_id no encontrado en la URL.</p>'
            )
        
        # Obtener el hospital (o 404 si no existe)
        hospital = get_object_or_404(Hospital, id=hospital_id)
        
        # ADMINS Y SUPERUSERS: Acceso total
        if request.user.is_superuser or request.user.is_staff:
            return view_func(request, *args, **kwargs)
        
        # OTROS USUARIOS: Validar que tenga asignado este hospital
        if not hasattr(request.user, 'perfil') or not request.user.perfil.institucion:
            return HttpResponseForbidden(
                '<h1>Acceso Denegado</h1>'
                '<p>No tienes un hospital asignado en tu perfil.</p>'
                '<a href="/">Volver al inicio</a>'
            )
        
        # Verificar que el hospital del usuario coincida con el solicitado
        if request.user.perfil.institucion.id != hospital_id:
            return HttpResponseForbidden(
                '<h1>Acceso Denegado</h1>'
                '<p>Solo puedes acceder a tu hospital asignado: <strong>'
                f'{request.user.perfil.institucion.nombre}</strong></p>'
                '<a href="/">Volver al inicio</a>'
            )
        
        # ✅ Acceso permitido
        return view_func(request, *args, **kwargs)
    
    return wrapped_view


def require_hospital_access_optional(view_func):
    """
    Variante del decorador que permite vistas sin hospital_id específico.
    Se usa para vistas que pueden recibir parámetro 'hospital_id' pero es opcional.
    
    Ejemplos: exportaciones por hospital, reportes globales
    """
    @login_required
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        hospital_id = kwargs.get('hospital_id')
        
        # Si no hay hospital_id, permitir (para vistas globales)
        if not hospital_id:
            return view_func(request, *args, **kwargs)
        
        # Si hay hospital_id, validar acceso
        hospital = get_object_or_404(Hospital, id=hospital_id)
        
        if request.user.is_superuser or request.user.is_staff:
            return view_func(request, *args, **kwargs)
        
        if not hasattr(request.user, 'perfil') or not request.user.perfil.institucion:
            return HttpResponseForbidden(
                '<h1>Acceso Denegado</h1>'
                '<p>No tienes un hospital asignado.</p>'
            )
        
        if request.user.perfil.institucion.id != hospital_id:
            return HttpResponseForbidden(
                '<h1>Acceso Denegado</h1>'
                '<p>Solo puedes acceder a: <strong>'
                f'{request.user.perfil.institucion.nombre}</strong></p>'
            )
        
        return view_func(request, *args, **kwargs)
    
    return wrapped_view


def require_evaluator_or_admin(view_func):
    """
    FASE 2: Decorador que restringe acceso a solo Admin/Evaluador (NO Encargado).
    
    Usado para vistas que implican:
    - Crear/cargar protocolos
    - Cambiar estado de protocolos
    - Editar protocolos
    
    Reglas:
    - Superusers/Staff: Acceso total
    - Evaluador: Acceso permitido
    - Encargado: Acceso denegado con mensaje
    
    Uso: @require_evaluator_or_admin
    """
    @login_required
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        from django.contrib import messages
        from django.shortcuts import redirect
        
        # ADMINS Y SUPERUSERS: Acceso total
        if request.user.is_superuser or request.user.is_staff:
            return view_func(request, *args, **kwargs)
        
        # Obtener rol del usuario
        if not hasattr(request.user, 'perfil'):
            return HttpResponseForbidden(
                '<h1>Acceso Denegado</h1>'
                '<p>No tiene rol asignado.</p>'
            )
        
        rol = getattr(request.user.perfil, 'rol', None)
        
        # EVALUADOR: Permitir
        if rol == 'evaluador':
            return view_func(request, *args, **kwargs)
        
        # ENCARGADO u otro rol: Denegar
        messages.error(
            request,
            f'❌ Los "{rol.capitalize() if rol else "usuarios"}" no pueden realizar esta acción. '
            'Solo Evaluadores y Administradores pueden manejar protocolos.'
        )
        
        # Intenta redirigir a un lugar razonable
        hospital_id = kwargs.get('hospital_id')
        if hospital_id:
            return redirect('hospital_selector', hospital_id=hospital_id)
        return redirect('lista_hospitales')
    
    return wrapped_view


def admin_only(view_func):
    """
    Decorador para restringir acceso a solo administradores.
    
    Reglas de acceso:
    - Superusers: Acceso total
    - Staff users: Acceso total
    - Usuarios con rol='admin' en perfil: Acceso total
    - Otros: Acceso denegado
    
    Uso: @admin_only
    """
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        
        # Verificar si es admin o tiene rol admin en perfil
        if request.user.is_superuser or request.user.is_staff:
            return view_func(request, *args, **kwargs)
        if hasattr(request.user, 'perfil') and request.user.perfil.rol == 'admin':
            return view_func(request, *args, **kwargs)
        
        # Denegar acceso
        return HttpResponseForbidden(
            '<h1>Acceso Denegado</h1>'
            '<p>Esta sección es solo para administradores.</p>'
            '<a href="/">Volver al inicio</a>'
        )
    return wrapped_view
