"""
Query Helpers para lógica compleja de queries en vistas

Centraliza queries complejas y lógica de filtrado que se repite en múltiples vistas.
"""

from django.db.models import Q, Prefetch
from .models import Estandar, Ambito


# ==================== LÓGICA DE NAVEGACIÓN ENTRE ESTÁNDARES ====================

def obtener_proximo_estandar(estandar_actual, hospital, solo_obligatorias=False, mandatory_ids=None):
    """
    Obtiene el próximo estándar a evaluar después del actual.
    
    Esto reemplaza el código duplicado en:
    - evaluar_estandar() línea 408-434 (~26 líneas)
    - detalle_estandar() línea 1120-1142 (~22 líneas)
    
    Lógica:
    1. Si solo_obligatorias=True: solo busca estándares marcados como obligatorios
    2. Primero busca en el mismo ámbito
    3. Si no encuentra, busca en ámbitos posteriores
    
    Args:
        estandar_actual: Instancia de Estandar
        hospital: Instancia de Hospital (no usado actualmente pero útil para futuras expansiones)
        solo_obligatorias: Bool - si debe filtrar solo estándares obligatorios
        mandatory_ids: Set/List de IDs de estándares obligatorios (si solo_obligatorias=True)
    
    Returns:
        Estandar o None
    
    Ejemplo:
        from .query_helpers import obtener_proximo_estandar
        
        next_est = obtener_proximo_estandar(
            estandar_actual=estandar,
            hospital=hospital,
            solo_obligatorias=solo_obligatorias,
            mandatory_ids=mandatory_ids
        )
        
        if next_est:
            # Redirigir a siguiente estándar
            return redirect('detalle_estandar', hospital_id=hospital.id, estandar_id=next_est.id)
    """
    
    if mandatory_ids is None:
        mandatory_ids = set()
    
    # Búsqueda en el mismo ámbito
    if solo_obligatorias:
        # Solo estándares obligatorios
        next_estandar = Estandar.objects.filter(
            ambito=estandar_actual.ambito,
            id__gt=estandar_actual.id,
            id__in=mandatory_ids
        ).order_by('id').first()
    else:
        # Todos los estándares
        next_estandar = Estandar.objects.filter(
            ambito=estandar_actual.ambito,
            id__gt=estandar_actual.id
        ).order_by('id').first()
    
    # Si no hay en el mismo ámbito, buscar en siguientes ámbitos
    if not next_estandar:
        remaining_ambitos = Ambito.objects.filter(
            orden__gt=estandar_actual.ambito.orden
        ).order_by('orden')
        
        for ambito in remaining_ambitos:
            if solo_obligatorias:
                next_estandar = ambito.estandares.filter(
                    id__in=mandatory_ids
                ).order_by('id').first()
            else:
                next_estandar = ambito.estandares.order_by('orden', 'id').first()
            
            if next_estandar:
                break
    
    return next_estandar


def obtener_estandares_filtrados(ambito, solo_obligatorias=False, mandatory_ids=None):
    """
    Obtiene estándares de un ámbito aplicando filtros.
    
    Centraliza filtrado que se usa en:
    - detalle_ambito()
    - Probablemente en otras vistas
    
    Args:
        ambito: Instancia de Ambito
        solo_obligatorias: Bool - si debe mostrar solo obligatorios
        mandatory_ids: Set/List de IDs de estándares obligatorios
    
    Returns:
        QuerySet de Estandar filtrado
    """
    
    if mandatory_ids is None:
        mandatory_ids = set()
    
    queryset = ambito.estandares.all().order_by('orden')
    
    if solo_obligatorias and mandatory_ids:
        queryset = queryset.filter(id__in=mandatory_ids)
    
    return queryset


def obtener_ambitos_con_estandares_filtrados(ambitos_qs, solo_obligatorias=False, mandatory_ids=None):
    """
    Filtra una lista de ámbitos para mostrar solo aquellos con estándares válidos.
    
    Útil cuando se aplica filtro "solo_obligatorias" y queremos ocultar 
    ámbitos que no tengan estándares obligatorios.
    
    Args:
        ambitos_qs: QuerySet de Ambito
        solo_obligatorias: Bool
        mandatory_ids: Set/List de IDs
    
    Returns:
        QuerySet de Ambito filtrado
    
    Ejemplo:
        ambitos = get_ambitos_globales()
        ambitos = obtener_ambitos_con_estandares_filtrados(
            ambitos,
            solo_obligatorias=True,
            mandatory_ids=mandatory_ids
        )
    """
    
    if not solo_obligatorias or not mandatory_ids:
        return ambitos_qs
    
    from .models import Estandar
    
    # Buscar ámbitos que tienen al menos un estándar obligatorio
    valid_ambitos = Ambito.objects.filter(
        estandares__id__in=mandatory_ids
    ).distinct()
    
    # Intersectar con el queryset original para mantener orden
    return ambitos_qs.filter(id__in=valid_ambitos.values_list('id', flat=True))


# ==================== LÓGICA DE EVALUACIONES ====================

def obtener_evaluaciones_por_ambito_eficiente(hospital, evaluaciones_base=None):
    """
    Obtiene evaluaciones agrupadas por ámbito de manera eficiente.
    
    Evita N+1 queries usando select_related y prefetch_related.
    
    Args:
        hospital: Instancia de Hospital
        evaluaciones_base: QuerySet base de Evaluacion (default: todas con fecha)
    
    Returns:
        Dict con estructura:
        {
            'ambito_1': {
                'nombre': 'Dirección y Planificación',
                'sigla': 'DP',
                'estandares': [...],
                'evaluaciones': [...]
            }
        }
    """
    
    if evaluaciones_base is None:
        from .models import Evaluacion
        evaluaciones_base = Evaluacion.objects.filter(
            hospital=hospital,
            fecha_evaluacion__isnull=False
        ).select_related('estandar__ambito')
    
    # Agrupar en memoria en lugar de hacer queries por ambito
    ambitos_dict = {}
    
    for evaluacion in evaluaciones_base:
        ambito_id = evaluacion.estandar.ambito_id
        
        if ambito_id not in ambitos_dict:
            ambitos_dict[ambito_id] = {
                'nombre': evaluacion.estandar.ambito.nombre,
                'sigla': evaluacion.estandar.ambito.sigla,
                'orden': evaluacion.estandar.ambito.orden,
                'estandares': {},
                'evaluaciones': []
            }
        
        # Guardar estandar
        est_id = evaluacion.estandar_id
        if est_id not in ambitos_dict[ambito_id]['estandares']:
            ambitos_dict[ambito_id]['estandares'][est_id] = evaluacion.estandar
        
        # Guardar evaluación
        ambitos_dict[ambito_id]['evaluaciones'].append(evaluacion)
    
    return ambitos_dict


def obtener_estadisticas_ambito(ambito, evaluaciones):
    """
    Calcula estadísticas para un ámbito dado.
    
    Args:
        ambito: Instancia de Ambito
        evaluaciones: QuerySet o List de Evaluacion
    
    Returns:
        Dict con estadísticas:
        {
            'total_evaluaciones': 10,
            'cumple': 8,
            'cumple_parcial': 1,
            'no_cumple': 1,
            'promedio_porcentaje': 85.5
        }
    """
    
    from .models import Evaluacion
    from django.db.models import Avg
    
    # Si es QuerySet, filtrar
    if hasattr(evaluaciones, 'filter'):
        evals = evaluaciones.filter(estandar__ambito=ambito)
    else:
        # Si es lista, filtrar en memoria
        evals = [e for e in evaluaciones if e.estandar.ambito_id == ambito.id]
    
    if not evals:
        return {
            'total_evaluaciones': 0,
            'cumple': 0,
            'cumple_parcial': 0,
            'no_cumple': 0,
            'promedio_porcentaje': 0
        }
    
    # Si es QuerySet, usar agregación
    if hasattr(evals, 'aggregate'):
        total = evals.count()
        cumple = evals.filter(estado='cumple').count()
        cumple_parcial = evals.filter(estado='cumple_parcial').count()
        no_cumple = evals.filter(estado='no_cumple').count()
        promedio = evals.aggregate(prom=Avg('porcentaje_avanzado'))['prom'] or 0
    else:
        # Si es lista, calcular en memoria
        total = len(evals)
        cumple = sum(1 for e in evals if e.estado == 'cumple')
        cumple_parcial = sum(1 for e in evals if e.estado == 'cumple_parcial')
        no_cumple = sum(1 for e in evals if e.estado == 'no_cumple')
        promedio = sum(float(e.porcentaje_avanzado) for e in evals) / total if total > 0 else 0
    
    return {
        'total_evaluaciones': total,
        'cumple': cumple,
        'cumple_parcial': cumple_parcial,
        'no_cumple': no_cumple,
        'promedio_porcentaje': round(float(promedio), 2)
    }
