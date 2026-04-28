"""
Servicio para extraer información de PDFs de indicadores
Soporta tanto PDFs text-based como escaneados (OCR)
Extrae: fórmula (numerador/denominador), umbral de cumplimiento, periodicidad
"""

import pdfplumber
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import re
from typing import Dict, Optional
import os
import sys

# =====================================================
# CONFIGURACIÓN CRÍTICA: Tesseract + Poppler
# =====================================================

# Configurar ruta de Tesseract (CRÍTICO para OCR)
TESSERACT_PATH = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
if os.path.exists(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH
    print(f"[CONFIG] Tesseract configurado: {TESSERACT_PATH}", file=sys.stderr)
else:
    print(f"[WARNING] Tesseract NO ENCONTRADO en: {TESSERACT_PATH}", file=sys.stderr)

# Configurar rutas de Poppler (NECESARIO para pdf2image)
POPPLER_PATHS = [
    r'C:\Users\Practicante\Downloads\Release-25.12.0-0\poppler-25.12.0\Library\bin',
    r'C:\Program Files\poppler\Library\bin',
    r'C:\Program Files (x86)\poppler\Library\bin',
]

# Asegurar que Poppler está en PATH
poppler_added = False
for poppler_path in POPPLER_PATHS:
    if os.path.exists(poppler_path):
        if poppler_path not in os.environ.get('PATH', ''):
            os.environ['PATH'] = poppler_path + ';' + os.environ.get('PATH', '')
            poppler_added = True
            print(f"[CONFIG] Poppler agregado a PATH: {poppler_path}", file=sys.stderr)
            break
        else:
            poppler_added = True
            print(f"[CONFIG] Poppler ya en PATH", file=sys.stderr)
            break

if not poppler_added:
    print(f"[WARNING] Poppler NO ENCONTRADO en ninguna ruta", file=sys.stderr)


def extraer_datos_indicador_pdf(file_path: str) -> Dict[str, Optional[str]]:
    """
    Extrae SOLO el umbral de cumplimiento de un PDF de indicador.
    Versión simplificada enfocada en lo mínimo.
    
    Args:
        file_path: Ruta al archivo PDF
        
    Returns:
        dict con clave: umbral (el resto es None)
    """
    datos = {
        'numerador': None,
        'denominador': None,
        'umbral': None,
        'periodo': None,
    }
    
    try:
        # Intentar extraer texto normalmente (PDF text-based)
        texto_completo = extraer_texto_pdf_normal(file_path)
        
        # Si no hay suficiente texto, usar OCR (PDF escaneado)
        if len(texto_completo) < 200:
            print(f"[INFO] PDF escaneado detectado. Usando OCR...", file=sys.stderr)
            texto_ocr = extraer_texto_ocr(file_path)
            
            if len(texto_ocr) > len(texto_completo):
                texto_completo = texto_ocr
        
        # Solo procesar umbral
        datos['umbral'] = extraer_umbral_simple(texto_completo)
    
    except Exception as e:
        print(f"[ERROR] Error al extraer PDF: {type(e).__name__}: {e}", file=sys.stderr)
    
    return datos


def extraer_umbral_simple(texto: str) -> Optional[str]:
    """
    Extrae SOLO el umbral/objetivo de cumplimiento del texto.
    
    Args:
        texto: Texto extraído del PDF
        
    Returns:
        El valor del umbral (sin %)
    """
    if not texto:
        return None
    
    texto_lower = texto.lower()
    
    # Patrones para encontrar umbral
    patrones = [
        r'umbral\s*[:\-=]?\s*([\d.,]+)',
        r'(?:meta|objetivo)\s+(?:de\s+)?cumplimiento\s*[:\-=]?\s*([\d.,]+)',
        r'objetivo\s*[:\-=]?\s*([\d.,]+)',
    ]
    
    for patron in patrones:
        match = re.search(patron, texto_lower, re.IGNORECASE | re.MULTILINE)
        if match:
            valor = match.group(1).replace(',', '.')
            return valor
    
    return None


def extraer_texto_pdf_normal(file_path: str) -> str:
    """
    Extrae texto de un PDF text-based usando pdfplumber
    
    Args:
        file_path: Ruta al PDF
        
    Returns:
        Texto extraído
    """
    texto_completo = ''
    
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                texto_completo += page.extract_text() or ''
    except Exception as e:
        print(f"Error con pdfplumber: {e}")
    
    return texto_completo


def extraer_texto_ocr(file_path: str) -> str:
    """
    Extrae texto de un PDF escaneado usando Tesseract OCR
    Optimal para PDFs que son imágenes de documentos
    
    Args:
        file_path: Ruta al PDF
        
    Returns:
        Texto extraído mediante OCR
    """
    texto_completo = ''
    
    try:
        # Paso 1: Convertir PDF a imágenes usando pdf2image + Poppler
        try:
            imagenes = convert_from_path(file_path, dpi=200)
        except Exception as e:
            print(f"[OCR] Error convertiendo PDF a imágenes: {type(e).__name__}: {e}", file=sys.stderr)
            # Intentar con dpi más bajo
            try:
                imagenes = convert_from_path(file_path, dpi=150)
            except Exception as e2:
                print(f"[OCR] Error incluso con dpi=150: {e2}", file=sys.stderr)
                return texto_completo
        
        print(f"[OCR] Convertidas {len(imagenes)} páginas a imágenes", file=sys.stderr)
        
        # Paso 2: OCR cada página
        for idx, imagen in enumerate(imagenes):
            try:
                # Usar pytesseract con idiomas español + inglés
                print(f"[OCR] Procesando página {idx + 1}...", file=sys.stderr)
                texto = pytesseract.image_to_string(imagen, lang='spa+eng')
                
                if texto and texto.strip():
                    print(f"[OCR] Página {idx + 1}: {len(texto)} caracteres extraídos", file=sys.stderr)
                    texto_completo += texto + '\n'
                else:
                    print(f"[OCR] Página {idx + 1}: sin texto", file=sys.stderr)
                    
            except Exception as e:
                print(f"[OCR] Error en página {idx + 1}: {type(e).__name__}: {e}", file=sys.stderr)
                continue
        
        print(f"[OCR] Total: {len(texto_completo)} caracteres", file=sys.stderr)
        
    except Exception as e:
        print(f"[OCR] Error general: {type(e).__name__}: {e}", file=sys.stderr)
    
    return texto_completo


def procesar_texto_indicador(texto_completo: str) -> Dict[str, Optional[str]]:
    """
    Procesa el texto extraído y busca patrones de indicador
    
    Args:
        texto_completo: Texto del PDF (ya extraído)
        
    Returns:
        Dict con datos encontrados
    """
    datos = {
        'numerador': None,
        'denominador': None,
        'umbral': None,
        'periodo': None,
    }
    
    # Convertir a minúsculas para búsqueda
    texto_lower = texto_completo.lower()
    
    # ===== EXTRAER FÓRMULA =====
    # Strategy: Buscar primero patrones explícitos "numerador: X" y "denominador: Y"
    # Solo si no encuentra eso, buscar patrones con "/"
    
    # Patrón 1: Líneas con "numerador:" explícito
    numerador_match = re.search(
        r'numerador\s*[:\-=]?\s*([^\n]+?)(?:\n|$)',
        texto_lower,
        re.IGNORECASE | re.MULTILINE
    )
    if numerador_match:
        datos['numerador'] = limpiar_texto(numerador_match.group(1))
    
    # Patrón 2: Líneas con "denominador:" explícito
    denominador_match = re.search(
        r'denominador\s*[:\-=]?\s*([^\n]+?)(?:\n|$)',
        texto_lower,
        re.IGNORECASE | re.MULTILINE
    )
    if denominador_match:
        datos['denominador'] = limpiar_texto(denominador_match.group(1))
    
    # Patrón 3: Si encontró ambos explícitamente, termina aquí
    if datos['numerador'] and datos['denominador']:
        # Proceder a buscar umbral y período
        pass
    else:
        # Patrón 4: Buscar "Fórmula: numerador / denominador"
        formula_match = re.search(
            r'f[óo]rmula\s*[:\-=]?\s*([^\n/÷]+?)\s*[/÷]\s*([^\n.;]+)',
            texto_lower,
            re.IGNORECASE | re.MULTILINE
        )
        
        if formula_match:
            num = limpiar_texto(formula_match.group(1))
            denom = limpiar_texto(formula_match.group(2))
            
            # Validar que sea razonable (no sea el principio del párrafo)
            if not datos['numerador'] and len(num) > 3 and len(num) < 150:
                datos['numerador'] = num
            if not datos['denominador'] and len(denom) > 3 and len(denom) < 150:
                datos['denominador'] = denom
        
        # Patrón 5: Buscar líneas que contengan "Nº de" (típico en fórmulas médicas)
        # y que contengan "/" para dividir numerador/denominador
        # El denominador puede estar en la siguiente línea después del "/"
        if not datos['numerador'] or not datos['denominador']:
            lineas = texto_completo.split('\n')
            for idx, linea in enumerate(lineas):
                # Buscar líneas que empiezan con "Nº" o "Número" y contienen "/"
                if ('nº' in linea.lower() or 'número' in linea.lower()) and ('/' in linea or '÷' in linea):
                    # Dividir por "/" o "÷"
                    if '/' in linea:
                        partes = linea.split('/', 1)
                    else:
                        partes = linea.split('÷', 1)
                    
                    if len(partes) >= 2:
                        numerador_candidate = limpiar_texto(partes[0])
                        
                        # El denominador puede estar en partes[1] o en la siguiente línea
                        denominador_candidate = limpiar_texto(partes[1])
                        
                        # Si el denominador en esta línea es muy corto, buscar en la siguiente
                        if not denominador_candidate or len(denominador_candidate) < 10:
                            if idx + 1 < len(lineas):
                                # Intenta obtener el denominador de la siguiente línea
                                siguiente_linea = lineas[idx + 1].strip()
                                denominador_candidate = limpiar_texto(siguiente_linea)
                        
                        # Validar
                        if (numerador_candidate and len(numerador_candidate) > 5 and 
                            len(numerador_candidate) < 200 and not numerador_candidate.isdigit()):
                            if not datos['numerador']:
                                datos['numerador'] = numerador_candidate
                        
                        if (denominador_candidate and len(denominador_candidate) > 5 and 
                            len(denominador_candidate) < 200 and not denominador_candidate.isdigit()):
                            if not datos['denominador']:
                                datos['denominador'] = denominador_candidate
                        
                        # Si encontró ambos, terminar búsqueda
                        if datos['numerador'] and datos['denominador']:
                            break
        
        # Patrón 6: Buscar patrones "Pacientes % Total" o similar
        # Buscar líneas cortas que contengan % y palabras significativas
        # IMPORTANTE: Solo si aún no encontró numerador/denominador
        if not datos['numerador'] or not datos['denominador']:
            lines = texto_completo.split('\n')
            for line in lines:
                line_lower = line.lower()
                # Buscar líneas con % que sean cortas (probable fórmula)
                # Rechazar líneas obvias como "Umbral: XX%", "Periodicidad:", etc.
                if '%' in line and len(line) < 150 and len(line) > 10:
                    # Rechazar palabras clave que indican que NO es una fórmula
                    if any(kw in line_lower for kw in ['umbral:', 'periodicidad:', 'frecuencia:', 'cumplimiento:', 'objetivo:', 'meta:']):
                        continue
                    
                    # Buscar dividir por %
                    partes = re.split(r'\s*%\s*', line)
                    if len(partes) >= 2:
                        posible_num = limpiar_texto(partes[0])
                        posible_denom = limpiar_texto(partes[1])
                        
                        # Validar calidad - más restrictivo
                        if (posible_num and len(posible_num) > 5 and len(posible_num) < 150 and 
                            not posible_num.isdigit() and not any(kw in posible_num.lower() for kw in ['umbral', 'objetivo', 'meta', 'periodicidad'])):
                            if not datos['numerador']:
                                datos['numerador'] = posible_num
                        
                        if (posible_denom and len(posible_denom) > 5 and len(posible_denom) < 150 and 
                            not posible_denom.isdigit()):
                            if not datos['denominador']:
                                datos['denominador'] = posible_denom
    
    # ===== EXTRAER UMBRAL =====
    # Patrones: "Umbral:", "Objetivo:", "Meta:", "Cumplimiento:", "Meta de cumplimiento:"
    # Mejorado: buscar números específicamente
    patrones_umbral = [
        r'umbral\s*[:\-=]?\s*([\d.,]+)',
        r'(?:meta|objetivo)\s+(?:de\s+)?cumplimiento\s*[:\-=]?\s*([\d.,]+)',
        r'objetivo\s*[:\-=]?\s*([\d.,]+)',
        r'meta\s*[:\-=]?\s*([\d.,]+)',
    ]
    
    for patron in patrones_umbral:
        umbral_match = re.search(patron, texto_lower, re.IGNORECASE | re.MULTILINE)
        if umbral_match:
            umbral_value = umbral_match.group(1).replace(',', '.')
            datos['umbral'] = umbral_value
            break
    
    # ===== EXTRAER PERÍODO =====
    # Patrones: "Período:", "Periodicidad:", "Frecuencia:"
    # Mejorado: caso-insensitive y más variaciones
    # Más restrictivo para evitar capturar fragmentos de fórmulas
    patrones_periodo = [
        r'periodicidad\s+de\s*[:\-=]?\s*([^\n/]+)',  # "Periodicidad de: Mensual"
        r'periodicidad\s*[:\-=]?\s*([^\n/]+)',   # "Periodicidad: Mensual"
        r'periodo\s*[:\-=]?\s*([^\n/]+)',        # "Período: Mensual"
        r'frecuencia\s+de\s+medici[óo]n\s*[:\-=]?\s*([^\n/]+)',
        r'frecuencia\s*[:\-=]?\s*([^\n/]+)',
    ]
    
    for patron in patrones_periodo:
        periodo_match = re.search(patron, texto_lower, re.IGNORECASE | re.MULTILINE)
        if periodo_match:
            periodo_raw = periodo_match.group(1).strip()
            # Rechazar si contiene números romanos o caracteres de fórmula
            if any(char in periodo_raw for char in ['/', '÷', 'x', '(', ')']):
                continue
            
            periodo_limpio = limpiar_texto(periodo_raw)
            
            # Rechazar si es vacío, muy corto, o solo puntuación
            if not periodo_limpio or len(periodo_limpio) < 5 or periodo_limpio in ['.', ',', '-']:
                continue
            
            # Rechazar si es principalmente puntuación
            if len([c for c in periodo_limpio if c.isalpha()]) < 3:
                continue
            
            datos['periodo'] = periodo_limpio
            
            # Normalizar periodicidad común
            periodo_lower = datos['periodo'].lower()
            if 'mensu' in periodo_lower:
                datos['periodo'] = 'Mensual'
            elif 'trimestr' in periodo_lower:
                datos['periodo'] = 'Trimestral'
            elif 'semest' in periodo_lower:
                datos['periodo'] = 'Semestral'
            elif 'anual' in periodo_lower or 'año' in periodo_lower:
                datos['periodo'] = 'Anual'
            elif 'seman' in periodo_lower:
                datos['periodo'] = 'Semanal'
            elif 'diario' in periodo_lower or 'diaria' in periodo_lower:
                datos['periodo'] = 'Diario'
            break
    
    return datos


def limpiar_texto(texto: str) -> str:
    """
    Limpia texto removiendo caracteres especiales, espacios extras, etc.
    
    Args:
        texto: Texto a limpiar
        
    Returns:
        Texto limpio
    """
    # Remover espacios extras
    texto = ' '.join(texto.split())
    
    # Remover paréntesis y su contenido
    texto = re.sub(r'\([^)]*\)', '', texto).strip()
    
    # Remover entre corchetes
    texto = re.sub(r'\[[^\]]*\]', '', texto).strip()
    
    # Truncar si es muy largo
    if len(texto) > 200:
        texto = texto[:200] + '...'
    
    return texto


def validar_extraccion(datos: Dict[str, Optional[str]]) -> bool:
    """
    Valida que se haya extraído al menos algo del PDF
    
    Args:
        datos: Dict de datos extraídos
        
    Returns:
        True si hay datos útiles
    """
    return any([
        datos.get('numerador'),
        datos.get('denominador'),
        datos.get('umbral'),
        datos.get('periodo'),
    ])
