"""
Utilidades compartidas para vistas (views.py)

Contiene funciones reutilizables que se usan en múltiples vistas para evitar duplicación.
"""

import re
from decimal import Decimal
from django.db.models import Count, Q
from django.core.exceptions import ObjectDoesNotExist
from .models import Ambito, Evaluacion


# ==================== CONSTANTES COMPARTIDAS ====================

SPECIAL_BOXES = {
    'DP11': 2, 'DP12': 3, 'DP13': 3, 'DP21': 2, 'DP31': 3, 'DP41': 1, 'DP42': 4, 'DP51': 5,
    'CAL11': 4, 'CAL12': 2,
    'GCL11': 4, 'GCL12': 3, 'GCL13': 4, 'GCL14': 1, 'GCL15': 1, 'GCL16': 3, 'GCL17': 3, 'GCL18': 2, 'GCL19': 4, 'GCL110': 1, 'GCL111': 2, 'GCL112': 4, 'GCL113': 3,
    'GCL21': 3, 'GCL22': 3, 'GCL23': 3, 'GCL31': 3, 'GCL32': 3, 'GCL33': 3,
}

# Estados de evaluación
ESTADO_CUMPLE = 'cumple'
ESTADO_CUMPLE_PARCIAL = 'cumple_parcial'
ESTADO_NO_CUMPLE = 'no_cumple'
ESTADOS_COMPLETADOS = [ESTADO_CUMPLE, ESTADO_CUMPLE_PARCIAL]


# ==================== UTILIDADES DE NORMALIZACIÓN ====================

def normalize_code(code):
    """
    Normaliza códigos de estándar removiendo caracteres especiales.
    
    Args:
        code: Código como "DP-1.1", "CAL-1.2", etc.
    
    Returns:
        Código normalizado como "DP11", "CAL12", etc.
    
    Ejemplo:
        >>> normalize_code("DP-1.1")
        'DP11'
        >>> normalize_code("GCL-3.3")
        'GCL33'
    """
    return re.sub(r'[^A-Za-z0-9]', '', code or '').upper()


# ==================== UTILIDADES DE SERIALIZACIÓN ====================

def convert_decimals(obj):
    """
    Convierte recursivamente todos los Decimals a floats en una estructura de datos.
    
    Necesario para JSON serialization ya que Django no puede serializar Decimal directamente.
    
    Args:
        obj: Cualquier estructura Python (dict, list, Decimal, etc.)
    
    Returns:
        Estructura con todos los Decimal convertidos a float
    
    Ejemplo:
        >>> convert_decimals({'valor': Decimal('99.5')})
        {'valor': 99.5}
    """
    if isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, dict):
        return {k: convert_decimals(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [convert_decimals(item) for item in obj]
    return obj


def get_hospital_usuario(request):
    """
    Obtiene el hospital asignado del usuario con validación segura.
    
    Helper centralizado para evitar duplicación de try/except en múltiples vistas.
    Se usa en views_indicadores.py para validar acceso por hospital.
    
    Args:
        request: HttpRequest del usuario
    
    Returns:
        Hospital instance si el usuario tiene uno asignado, None en caso contrario
    
    Ejemplo:
        >>> hospital = get_hospital_usuario(request)
        >>> if not hospital:
        ...     messages.error(request, 'Tu perfil no está asignado a un hospital')
        ...     return redirect('lista_hospitales')
    """
    try:
        return request.user.perfil.institucion
    except (AttributeError, ObjectDoesNotExist):
        return None


# ==================== UTILIDADES DE QUERYSET ====================

def get_ambitos_globales():
    """
    Obtiene todos los ámbitos no asociados a un hospital específico, ordenados.
    
    Esta query se repite en 6+ vistas. Centralizar aquí evita inconsistencias.
    
    Returns:
        QuerySet de Ambito ordenados por orden
    
    Uso:
        ambitos = get_ambitos_globales()
    """
    return Ambito.objects.filter(hospital__isnull=True).order_by('orden')


def get_evaluaciones_con_fecha(queryset=None):
    """
    Filtra evaluaciones que tienen fecha de evaluación registrada.
    
    Útil para excluir evaluaciones en borrador.
    
    Args:
        queryset: QuerySet base (si None, usa Evaluacion.objects.all())
    
    Returns:
        QuerySet filtrado
    
    Ejemplo:
        # En lugar de:
        # evaluaciones = Evaluacion.objects.filter(fecha_evaluacion__isnull=False)
        
        # Usa:
        evaluaciones = get_evaluaciones_con_fecha()
    """
    if queryset is None:
        queryset = Evaluacion.objects.all()
    return queryset.filter(fecha_evaluacion__isnull=False)


# ==================== UTILIDADES DE CONTEOS ====================

def contar_evaluaciones_por_estado(queryset):
    """
    Cuenta evaluaciones agrupadas por estado.
    
    Reemplaza el patrón repetido:
        cumple = evaluaciones.filter(estado='cumple').count()
        parcial = evaluaciones.filter(estado='cumple_parcial').count()
        no_cumple = evaluaciones.filter(estado='no_cumple').count()
    
    Args:
        queryset: QuerySet de Evaluacion
    
    Returns:
        Dict con conteos:
        {
            'cumple': 10,
            'cumple_parcial': 5,
            'no_cumple': 3,
            'pendiente': 2,
            'en_progreso': 1,
            'total': 21
        }
    
    Ejemplo:
        counts = contar_evaluaciones_por_estado(
            Evaluacion.objects.filter(hospital=hospital)
        )
        print(counts['cumple'])  # 10
    """
    conteos = queryset.values('estado').annotate(count=Count('id'))
    
    resultado = {
        'cumple': 0,
        'cumple_parcial': 0,
        'no_cumple': 0,
        'pendiente': 0,
        'en_progreso': 0,
        'total': queryset.count()
    }
    
    for item in conteos:
        estado = item['estado']
        if estado in resultado:
            resultado[estado] = item['count']
    
    return resultado


def contar_evaluaciones_completadas(queryset):
    """
    Cuenta solo las evaluaciones completadas (cumple o cumple_parcial).
    
    Args:
        queryset: QuerySet de Evaluacion
    
    Returns:
        Int con el conteo
    
    Ejemplo:
        completadas = contar_evaluaciones_completadas(
            Evaluacion.objects.filter(hospital=hospital)
        )
    """
    return queryset.filter(estado__in=ESTADOS_COMPLETADOS).count()


# ==================== UTILIDADES DE VALIDACIÓN ====================

def validar_fecha_parametro(fecha_param):
    """
    Valida y convierte parámetro de fecha desde GET.
    
    Args:
        fecha_param: String del formato ISO o None
    
    Returns:
        Tuple (datetime.date, str_iso_format) o None si inválido
    
    Ejemplo:
        fecha_param = request.GET.get('fecha')
        result = validar_fecha_parametro(fecha_param)
        if result:
            fecha, str_fecha = result
    """
    if not fecha_param:
        return None
    
    try:
        from django.utils import timezone
        fecha_evaluacion = timezone.datetime.fromisoformat(fecha_param).date()
        return (fecha_evaluacion, fecha_param)
    except (ValueError, AttributeError, TypeError):
        return None


# ==================== UTILIDADES DE FILTRADO ====================

def aplicar_filtros_ambito(queryset_ambitos, ambito_sigla):
    """
    Filtra ámbitos por sigla si se proporciona.
    
    Args:
        queryset_ambitos: QuerySet de Ambito
        ambito_sigla: Sigla a filtrar (ej: "DP", "GCL") o None
    
    Returns:
        QuerySet filtrado o igual si ambito_sigla es None
    
    Ejemplo:
        ambitos = get_ambitos_globales()
        ambitos = aplicar_filtros_ambito(ambitos, request.GET.get('ambito'))
    """
    if ambito_sigla:
        return queryset_ambitos.filter(sigla=ambito_sigla)
    return queryset_ambitos


def aplicar_filtros_solo_obligatorias(queryset_ambitos, queryset_estandares_ids, solo_obligatorias):
    """
    Filtra ámbitos para mostrar solo los que tienen estándares obligatorios.
    
    Args:
        queryset_ambitos: QuerySet de Ambito
        queryset_estandares_ids: IDs de estándares obligatorios (set o list)
        solo_obligatorias: Bool si debe filtrar
    
    Returns:
        QuerySet filtrado o igual si solo_obligatorias es False
    
    Ejemplo:
        from .models import get_mandatory_ids_for_complejidad
        
        mandatory_ids = get_mandatory_ids_for_complejidad(hospital.nivel_complejidad)
        ambitos = aplicar_filtros_solo_obligatorias(
            ambitos,
            mandatory_ids,
            request.GET.get('solo_obligatorias') == '1'
        )
    """
    if not solo_obligatorias:
        return queryset_ambitos
    
    from .models import Estandar
    mandatory_estandares = Estandar.objects.filter(id__in=queryset_estandares_ids)
    return queryset_ambitos.filter(estandares__in=mandatory_estandares).distinct().order_by('orden')


# ==================== UTILIDADES DE ESTADO ====================

def obtener_estado_figura(porcentaje):
    """
    Determina el estado de evaluación basado en porcentaje.
    
    Args:
        porcentaje: Decimal con porcentaje (0-100)
    
    Returns:
        String con estado ('cumple', 'cumple_parcial', 'no_cumple')
    
    Lógica:
        - 100% → cumple
        - 0% < x < 100% → cumple_parcial
        - 0% → no_cumple
    
    Ejemplo:
        from decimal import Decimal
        estado = obtener_estado_figura(Decimal('50'))  # 'cumple_parcial'
    """
    from decimal import Decimal
    
    if porcentaje == Decimal('100'):
        return ESTADO_CUMPLE
    elif porcentaje > Decimal('0'):
        return ESTADO_CUMPLE_PARCIAL
    else:
        return ESTADO_NO_CUMPLE


# ==================== UTILIDADES DE ORDENAMIENTO ====================

def parse_codigo_estandar(codigo):
    """
    Parsea un código de estándar (ej: "GCL-1.2") a tupla de números para ordenamiento natural.
    
    Convierte: "GCL-1.2" → ("GCL", 1, 2)
              "DP-1.10" → ("DP", 1, 10)
    
    Args:
        codigo: String del código (ej: "GCL-1.2", "DP-1.1")
    
    Returns:
        Tuple (sigla, num1, num2) para ordenamiento natural
    
    Ejemplo:
        codes = ["GCL-1.10", "GCL-1.2", "GCL-1.1", "GCL-2.1"]
        sorted_codes = sorted(codes, key=parse_codigo_estandar)
        # Resultado: ["GCL-1.1", "GCL-1.2", "GCL-1.10", "GCL-2.1"]
    """
    if not codigo:
        return ('', 0, 0)
    
    try:
        # Ejemplo: "GCL-1.2" → partes = ["GCL", "1", "2"]
        partes = re.split(r'[-\.\s]+', str(codigo).strip().upper())
        
        sigla = partes[0] if len(partes) > 0 else ''
        num1 = int(partes[1]) if len(partes) > 1 else 0
        num2 = int(partes[2]) if len(partes) > 2 else 0
        
        return (sigla, num1, num2)
    except (ValueError, IndexError, AttributeError):
        return (codigo, 0, 0)


def ordenar_estandares_naturales(queryset):
    """
    Ordena queryset de estándares usando ordenamiento numérico natural.
    
    Reemplaza el ordenamiento por 'orden' que puede ser incorrecto,
    causando que 1.10, 1.11, 1.12 aparezcan antes de 1.2.
    
    Args:
        queryset: QuerySet de Estandar
    
    Returns:
        List de estándares ordenados correctamente
    
    Ejemplo:
        # En lugar de:
        estandares = ambito.estandares.all().order_by('orden')
        
        # Usa:
        estandares = ordenar_estandares_naturales(ambito.estandares.all())
    """
    return sorted(
        queryset,
        key=lambda e: parse_codigo_estandar(e.codigo)
    )
