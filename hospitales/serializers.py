"""
Serializers para Django REST Framework
Convierte modelos Django a JSON para API REST

DESARROLLO: Configuración básica
FUTURO PRODUCCION: Agregar validaciones más estrictas, permisos granulares, etc.
"""

from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Hospital, Ambito, Estandar, ElementoMedible,
    Evaluacion, PuntoVerificacion, Protocolo, ProtocoloVersion, ProtocoloIndex, 
    MandatoryStandard, AuditLog
)


# ==================== SERIALIZERS BASICOS (DESARROLLO) ====================

class HospitalSerializer(serializers.ModelSerializer):
    """Serializa información del Hospital"""
    
    class Meta:
        model = Hospital
        fields = [
            'id', 'nombre', 'comuna', 'nivel_complejidad',
            'codigo_deis', 'numero_acreditaciones', 'direccion', 'activo'
        ]
        read_only_fields = ['id']
        
    # FUTURO PRODUCCION:
    # Agregar validaciones:
    # def validate_nombre(self, value):
    #     if len(value) < 3:
    #         raise serializers.ValidationError("Hospital debe tener al menos 3 caracteres")
    #     return value


class AmbitoSerializer(serializers.ModelSerializer):
    """Serializa Ámbitos de evaluación"""
    
    class Meta:
        model = Ambito
        fields = ['id', 'nombre', 'sigla', 'tipo', 'orden', 'hospital']
        read_only_fields = ['id']


class EstandarSerializer(serializers.ModelSerializer):
    """Serializa Estándares"""
    ambito = AmbitoSerializer(read_only=True)
    ambito_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Estandar
        fields = [
            'id', 'ambito', 'ambito_id', 'componente', 'codigo',
            'descripcion', 'umbral_cumplimiento', 'orden', 'obligatorio'
        ]
        read_only_fields = ['id', 'ambito']


class ElementoMedibleSerializer(serializers.ModelSerializer):
    """Serializa Elementos Medibles"""
    estandar = EstandarSerializer(read_only=True)
    estandar_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = ElementoMedible
        fields = [
            'id', 'estandar', 'estandar_id', 'orden', 'texto',
            'puntos_verificacion_no_aplica', 'procedimientos_por_area'
        ]
        read_only_fields = ['id', 'estandar']


class PuntoVerificacionSerializer(serializers.ModelSerializer):
    """Serializa Puntos de Verificación"""
    
    class Meta:
        model = PuntoVerificacion
        fields = [
            'id', 'evaluacion', 'indice', 'elemento_index',
            'texto', 'elementos_medibles', 'estado'
        ]
        read_only_fields = ['id']


class ProtocoloVersionSerializer(serializers.ModelSerializer):
    """
    Serializa Versiones de Protocolos (DESARROLLO)
    
    FUTURO PRODUCCION:
    - Implementar descarga directa de versiones
    - Validar integridad de archivos
    - Controlar acceso por rol
    """
    creado_por = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = ProtocoloVersion
        fields = [
            'id', 'protocolo', 'numero_version', 'archivo',
            'cambios', 'creado_por', 'fecha_creacion', 'activo'
        ]
        read_only_fields = ['id', 'fecha_creacion']


class ProtocoloSerializer(serializers.ModelSerializer):
    """Serializa Protocolos"""
    hospital = HospitalSerializer(read_only=True)
    hospital_id = serializers.IntegerField(write_only=True)
    ambito = AmbitoSerializer(read_only=True)
    ambito_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    # NUEVO: Versiones del protocolo
    versiones = ProtocoloVersionSerializer(
        many=True, read_only=True, source='versiones'
    )
    
    class Meta:
        model = Protocolo
        fields = [
            'id', 'hospital', 'hospital_id', 'titulo', 'descripcion',
            'archivo', 'formato', 'ambito', 'ambito_id', 'estandar',
            'elemento_medible', 'fecha_vigencia', 'fecha_carga',
            'fecha_actualizacion', 'activo', 'version_activa', 'versiones'
        ]
        read_only_fields = ['id', 'fecha_carga', 'fecha_actualizacion', 'version_activa', 'versiones', 'formato']


class EvaluacionSerializer(serializers.ModelSerializer):
    """Serializa Evaluaciones"""
    hospital = HospitalSerializer(read_only=True)
    hospital_id = serializers.IntegerField(write_only=True)
    estandar = EstandarSerializer(read_only=True)
    estandar_id = serializers.IntegerField(write_only=True)
    puntos_verificacion = PuntoVerificacionSerializer(
        many=True, read_only=True, source='puntoverificacion_set'
    )
    
    class Meta:
        model = Evaluacion
        fields = [
            'id', 'hospital', 'hospital_id', 'estandar', 'estandar_id',
            'evaluador', 'fecha_evaluacion', 'porcentaje_avanzado',
            'estado', 'observaciones', 'elementos_medibles', 'evidencias',
            'puntos_verificacion'
        ]
        read_only_fields = ['id', 'evaluador', 'puntos_verificacion']


class ProtocoloIndexSerializer(serializers.ModelSerializer):
    """
    Serializa Índices de Búsqueda (DESARROLLO)
    
    FUTURO PRODUCCION:
    - Limitar tamaño de contenido_texto en respuesta
    - Implementar paginación de resultados
    - Cache de búsquedas frecuentes
    """
    protocolo = serializers.StringRelatedField(read_only=True)
    protocolo_id = serializers.IntegerField(source='protocolo.id', read_only=True)
    
    class Meta:
        model = ProtocoloIndex
        fields = [
            'id', 'protocolo', 'protocolo_id', 'contenido_texto',
            'fecha_indexacion', 'indexado'
        ]
        read_only_fields = fields


class MandatoryStandardSerializer(serializers.ModelSerializer):
    """Serializa Estándares Obligatorios"""
    estandar = EstandarSerializer(read_only=True)
    estandar_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = MandatoryStandard
        fields = ['id', 'complejidad', 'estandar', 'estandar_id']
        read_only_fields = ['id']


class AuditLogSerializer(serializers.ModelSerializer):
    """Serializa Logs de Auditoría - SOLO LECTURA"""
    user = serializers.StringRelatedField()
    
    class Meta:
        model = AuditLog
        fields = [
            'id', 'user', 'content_type', 'object_id',
            'action', 'field', 'old_value', 'new_value', 'timestamp'
        ]
        read_only_fields = fields  # Todo es de solo lectura


# ==================== SERIALIZERS COMPLEJOS (ANIDADOS PARA DESARROLLO) ====================

class HospitalDetailSerializer(HospitalSerializer):
    """
    Serializer detallado de Hospital (DESARROLLO)
    Incluye relaciones anidadas para consultas complejas
    
    FUTURO PRODUCCION:
    - Limitar profundidad de relaciones
    - Usar select_related() y prefetch_related() para optimizar queries
    """
    protocolos = ProtocoloSerializer(
        many=True, read_only=True, source='protocolo_set'
    )
    evaluaciones_count = serializers.SerializerMethodField()
    
    class Meta(HospitalSerializer.Meta):
        fields = HospitalSerializer.Meta.fields + ['protocolos', 'evaluaciones_count']
    
    def get_evaluaciones_count(self, obj):
        """Cuenta total de evaluaciones del hospital"""
        return obj.evaluacion_set.count()


class AmbitoDetailSerializer(AmbitoSerializer):
    """Ámbito con Estándares anidados (DESARROLLO)"""
    estándares = EstandarSerializer(
        many=True, read_only=True, source='estandar_set'
    )
    
    class Meta(AmbitoSerializer.Meta):
        fields = AmbitoSerializer.Meta.fields + ['estándares']


# ==================== COMENTARIO PARA FUTURO ====================
"""
FUTURO PRODUCCION:
1. Agregar validaciones personalizadas en cada serializer
2. Implementar permisos a nivel de serializer
3. Optimizar queries con select_related() y prefetch_related()
4. Limitar profundidad de relaciones anidadas
5. Agregar campos computed más complejos (ej: tasa de cumplimiento)
6. Implementar caching de serializadores frecuentes
7. Agregar filtros y búsquedas
8. Validación de datos más estricta
"""


# Import indicator serializers
from .serializers_indicadores import (
    IndicadorSerializer, EvaluacionIndicadorSerializer
)
