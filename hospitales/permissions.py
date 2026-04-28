"""
Clases de permisos personalizadas para DRF (Django REST Framework)
"""

from rest_framework.permissions import BasePermission, SAFE_METHODS
from rest_framework import status
from rest_framework.response import Response


class IsAdminOrEvaluador(BasePermission):
    """
    Permiso: Solo Admins y Evaluadores
    
    - GET: Admin, Evaluador
    - POST/PUT/DELETE: Admin, Evaluador
    """
    message = "Solo administradores y evaluadores tienen permiso."
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Admins/superusers: acceso total
        if request.user.is_staff or request.user.is_superuser:
            return True
        
        # Verificar rol en perfil
        if hasattr(request.user, 'perfil'):
            rol = request.user.perfil.rol
            if rol in ['admin', 'evaluador']:
                return True
        
        return False


class CanCreateIndicador(BasePermission):
    """
    Permiso para crear/modificar Indicadores de Desempeño
    
    CREAR (POST):
    - Permitido: Admin, Evaluador, Encargado
    - El indicador se asigna al hospital del usuario
    - El usuario debe tener un hospital asignado en perfil.institucion
    
    VER (GET):
    - Permitido: Admin, Evaluador, Encargado (pero solo su hospital)
    
    ACTUALIZAR (PUT/PATCH):
    - Permitido: Admin, Evaluador, Encargado (solo si es su hospital)
    
    ELIMINAR (DELETE):
    - Permitido: Admin, Evaluador (no Encargado)
    """
    message = "No tienes permiso para esta acción."
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # ADMINS: acceso total
        if request.user.is_staff or request.user.is_superuser:
            return True
        
        # Verificar perfil y rol
        if not hasattr(request.user, 'perfil'):
            return False
        
        rol = request.user.perfil.rol
        
        # POST (Crear): Admin, Evaluador, Encargado
        if request.method == 'POST':
            # Debe tener un hospital asignado
            if not request.user.perfil.institucion:
                return False
            # Roles permitidos
            if rol in ['admin', 'evaluador', 'encargado']:
                return True
            return False
        
        # GET/HEAD (Ver): Admin, Evaluador, Encargado (filtrado por hospital)
        if request.method in SAFE_METHODS:
            if rol in ['admin', 'evaluador', 'encargado']:
                return True
            return False
        
        # PUT/PATCH (Actualizar): Admin, Evaluador, Encargado (si es su hospital)
        if request.method in ['PUT', 'PATCH']:
            if rol in ['admin', 'evaluador', 'encargado']:
                return True
            return False
        
        # DELETE: Solo Admin y Evaluador (no Encargado)
        if request.method == 'DELETE':
            if rol in ['admin', 'evaluador']:
                return True
            return False
        
        return False
    
    def has_object_permission(self, request, view, obj):
        """
        Validar acceso a un indicador específico
        """
        # Admins: acceso total
        if request.user.is_staff or request.user.is_superuser:
            return True
        
        if not hasattr(request.user, 'perfil'):
            return False
        
        rol = request.user.perfil.rol
        
        # GET (Ver): Si el indicador es de su hospital o es admin/evaluador
        if request.method in SAFE_METHODS:
            if rol in ['admin', 'evaluador']:
                return True
            # Encargado: solo su hospital
            if rol == 'encargado' and obj.hospital == request.user.perfil.institucion:
                return True
            return False
        
        # PUT/PATCH (Actualizar): Solo si es su hospital
        if request.method in ['PUT', 'PATCH']:
            if rol in ['admin', 'evaluador']:
                return True
            # Encargado: solo su hospital
            if rol == 'encargado' and obj.hospital == request.user.perfil.institucion:
                return True
            return False
        
        # DELETE: Solo admin y evaluador
        if request.method == 'DELETE':
            if rol in ['admin', 'evaluador']:
                return True
            return False
        
        return False


class CanEvaluateIndicador(BasePermission):
    """
    Permiso para evaluar Indicadores (crear EvaluacionIndicador)
    
    - Permitido: Admin, Evaluador, Encargado
    - Encargado: Solo puede evaluar indicadores de su hospital
    """
    message = "No tienes permiso para evaluar indicadores."
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # ADMINS: acceso total
        if request.user.is_staff or request.user.is_superuser:
            return True
        
        # Verificar perfil
        if not hasattr(request.user, 'perfil'):
            return False
        
        rol = request.user.perfil.rol
        
        # POST (Crear evaluación): Admin, Evaluador, Encargado
        if request.method == 'POST':
            if rol in ['admin', 'evaluador', 'encargado']:
                # Encargado debe tener hospital
                if rol == 'encargado' and not request.user.perfil.institucion:
                    return False
                return True
            return False
        
        # GET (Ver evaluaciones): Admin, Evaluador, Encargado (filtrado)
        if request.method in SAFE_METHODS:
            if rol in ['admin', 'evaluador', 'encargado']:
                return True
            return False
        
        # PUT/PATCH: Admin, Evaluador, Encargado
        if request.method in ['PUT', 'PATCH']:
            if rol in ['admin', 'evaluador', 'encargado']:
                return True
            return False
        
        # DELETE: Solo Admin y Evaluador
        if request.method == 'DELETE':
            if rol in ['admin', 'evaluador']:
                return True
            return False
        
        return False
    
    def has_object_permission(self, request, view, obj):
        """
        Validar acceso a una evaluación específica
        """
        # Admins: acceso total
        if request.user.is_staff or request.user.is_superuser:
            return True
        
        if not hasattr(request.user, 'perfil'):
            return False
        
        rol = request.user.perfil.rol
        
        # GET (Ver): Si la evaluación es de su hospital o es admin
        if request.method in SAFE_METHODS:
            if rol in ['admin', 'evaluador']:
                return True
            # Encargado: solo su hospital
            if rol == 'encargado' and obj.hospital == request.user.perfil.institucion:
                return True
            return False
        
        # PUT/PATCH: Solo admin y evaluador
        if request.method in ['PUT', 'PATCH']:
            if rol in ['admin', 'evaluador']:
                return True
            return False
        
        # DELETE: Solo admin y evaluador
        if request.method == 'DELETE':
            if rol in ['admin', 'evaluador']:
                return True
            return False
        
        return False
