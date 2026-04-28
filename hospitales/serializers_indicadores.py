"""
Serializers para modelos de Indicadores
"""

from rest_framework import serializers
from .models import Indicador, EvaluacionIndicador


class IndicadorSerializer(serializers.ModelSerializer):
    """Serializer para indicadores"""
    estandar_codigo = serializers.CharField(source='estandar.codigo', read_only=True)
    estandar_nombre = serializers.CharField(source='estandar.descripcion', read_only=True)
    
    class Meta:
        model = Indicador
        fields = [
            'id', 'codigo', 'nombre', 'descripcion', 'hospital',
            'estandar', 'estandar_codigo', 'estandar_nombre',
            'formula_numerador', 'formula_denominador',
            'umbral_cumplimiento', 'periodicidad',
            'activo', 'creado', 'modificado'
        ]
        read_only_fields = ['id', 'codigo', 'creado', 'modificado']


class EvaluacionIndicadorSerializer(serializers.ModelSerializer):
    """Serializer para evaluaciones de indicadores"""
    hospital_nombre = serializers.CharField(source='hospital.nombre', read_only=True)
    indicador_codigo = serializers.CharField(source='indicador.codigo', read_only=True)
    indicador_nombre = serializers.CharField(source='indicador.nombre', read_only=True)
    evaluador_nombre = serializers.CharField(source='evaluador.get_full_name', read_only=True, allow_null=True)
    
    class Meta:
        model = EvaluacionIndicador
        fields = [
            'id', 'hospital', 'hospital_nombre', 'indicador', 'indicador_codigo', 'indicador_nombre',
            'fecha_evaluacion', 'proxima_revision',
            'numerador', 'denominador', 'valor_calculado', 'cumple', 'diferencia',
            'observaciones', 'evidencias', 'evaluador', 'evaluador_nombre',
            'creado', 'modificado'
        ]
        read_only_fields = ['id', 'valor_calculado', 'cumple', 'diferencia', 'proxima_revision', 'creado', 'modificado']
