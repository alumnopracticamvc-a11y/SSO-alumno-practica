"""
Validador de RUT Chileno
Algoritmo de validación según el Servicio de Impuestos Internos (SII)
"""
import re

def validar_rut(rut_string):
    """
    Valida un RUT chileno usando el algoritmo oficial del SII.
    
    Args:
        rut_string (str): RUT en formato "12345678-K" o "12345678K"
    
    Returns:
        tuple: (válido: bool, rut_formateado: str o None, error_msg: str o None)
    
    Ejemplos:
        >>> validar_rut("12345678-9")
        (True, "12345678-9", None)
        >>> validar_rut("invalid")
        (False, None, "Formato de RUT inválido")
    """
    
    if not rut_string or not isinstance(rut_string, str):
        return False, None, "RUT no puede estar vacío"
    
    # Eliminar espacios
    rut_string = rut_string.strip()
    
    # Validar formato: 7-8 dígitos + guión + dígito o letra
    if not re.match(r'^\d{7,8}-[0-9kK]$', rut_string):
        return False, None, "Formato de RUT inválido. Debe ser: 12345678-K"
    
    # Separar número y verificador
    try:
        rut_parte, digito_verificador = rut_string.split('-')
        rut_numero = int(rut_parte)
    except ValueError:
        return False, None, "RUT debe contener solo dígitos antes del guión"
    
    # Calcular dígito verificador correcto
    digito_correcto = calcular_digito_verificador(rut_numero)
    
    # Normalizar entrada (convertir 'k' a 'K')
    digito_verificador = digito_verificador.upper()
    
    # Validar dígito verificador
    if digito_verificador != digito_correcto:
        return False, None, f"Dígito verificador incorrecto. Debe ser: {rut_numero}-{digito_correcto}"
    
    # Devolver RUT formateado correctamente con puntos (ej: 12.345.678-K)
    rut_formateado = formatear_rut(rut_numero, digito_correcto)
    
    return True, rut_formateado, None


def calcular_digito_verificador(rut_numero):
    """
    Calcula el dígito verificador según el algoritmo SII.
    
    Args:
        rut_numero (int): Número del RUT sin dígito verificador
    
    Returns:
        str: Dígito verificador (0-9 o 'K')
    """
    multiplicadores = [2, 3, 4, 5, 6, 7]
    suma = 0
    indice = 0
    
    # Procesar de derecha a izquierda
    for digito in reversed(str(rut_numero)):
        suma += int(digito) * multiplicadores[indice % 6]
        indice += 1
    
    # Calcular verificador
    resto = suma % 11
    digito_verificador = 11 - resto
    
    if digito_verificador == 11:
        return '0'
    elif digito_verificador == 10:
        return 'K'
    else:
        return str(digito_verificador)


def formatear_rut(numero, verificador=''):
    """
    Formatea un RUT con puntos y guión.
    
    Args:
        numero (int): Número del RUT
        verificador (str): Dígito verificador
    
    Returns:
        str: RUT formateado (ej: 12.345.678-K)
    """
    numero_str = str(numero).zfill(8)
    
    # Agregar puntos: X.XXX.XXX
    rut_con_puntos = f"{numero_str[0:2]}.{numero_str[2:5]}.{numero_str[5:8]}"
    
    if verificador:
        return f"{rut_con_puntos}-{verificador.upper()}"
    return rut_con_puntos


def limpiar_rut(rut_string):
    """
    Limpia un RUT removiendo puntos y espacios.
    
    Args:
        rut_string (str): RUT a limpiar
    
    Returns:
        str: RUT sin formato
    """
    if not rut_string:
        return ""
    return rut_string.replace('.', '').replace(' ', '').upper()
