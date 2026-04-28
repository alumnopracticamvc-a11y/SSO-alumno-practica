"""
Utilidades para extracción de texto de PDFs y búsqueda full-text
"""

import pdfplumber
from django.core.files.storage import default_storage
import logging

logger = logging.getLogger(__name__)


def extract_pdf_text(archivo_field):
    """
    Extrae todo el texto de un archivo PDF
    
    Args:
        archivo_field: FileField de Django con el PDF
    
    Returns:
        str: Texto extraído del PDF, o string vacío si error
    """
    try:
        if not archivo_field:
            return ""
        
        # Obtener ruta del archivo
        file_path = archivo_field.name
        
        # Leer contenido del archivo
        with default_storage.open(file_path, 'rb') as pdf_file:
            try:
                with pdfplumber.open(pdf_file) as pdf:
                    texto_completo = []
                    
                    # Extraer texto de cada página
                    for page_num, page in enumerate(pdf.pages, 1):
                        try:
                            texto = page.extract_text()
                            if texto:
                                texto_completo.append(texto)
                        except Exception as e:
                            logger.warning(f"Error extrayendo página {page_num}: {e}")
                            continue
                    
                    return "\n".join(texto_completo)
            except Exception as e:
                logger.error(f"Error al procesar PDF: {e}")
                return ""
    except Exception as e:
        logger.error(f"Error abriendo archivo: {e}")
        return ""


def search_in_content(contenido, query):
    """
    Busca un query en el contenido de texto
    
    Args:
        contenido (str): Texto donde buscar
        query (str): Texto a buscar (case-insensitive)
    
    Returns:
        dict: {
            'encontrado': bool,
            'ocurrencias': int,
            'fragmentos': list[str]  # Fragmentos del texto donde aparece
        }
    """
    if not contenido or not query:
        return {
            'encontrado': False,
            'ocurrencias': 0,
            'fragmentos': []
        }
    
    query_lower = query.lower()
    contenido_lower = contenido.lower()
    
    # Contar ocurrencias
    ocurrencias = contenido_lower.count(query_lower)
    
    if ocurrencias == 0:
        return {
            'encontrado': False,
            'ocurrencias': 0,
            'fragmentos': []
        }
    
    # Extraer fragmentos (100 caracteres antes y después)
    fragmentos = []
    lineas = contenido.split('\n')
    
    for linea in lineas:
        if query_lower in linea.lower():
            # Resaltar el query en el fragmento
            inicio = linea.lower().find(query_lower)
            if inicio >= 0:
                fragmento = linea[max(0, inicio-50):min(len(linea), inicio+len(query)+50)]
                fragmentos.append(fragmento.strip())
    
    return {
        'encontrado': True,
        'ocurrencias': ocurrencias,
        'fragmentos': fragmentos[:5]  # Máximo 5 fragmentos
    }


def index_protocolo_pdf(protocolo):
    """
    Indexa el contenido de un protocolo PDF
    
    Args:
        protocolo: Instancia del modelo Protocolo
    
    Returns:
        dict: {'exito': bool, 'mensaje': str, 'caracteres': int}
    """
    try:
        # Solo indexar PDFs
        if protocolo.formato != 'pdf':
            return {
                'exito': False,
                'mensaje': f'Formato {protocolo.formato} no soportado para indexación',
                'caracteres': 0
            }
        
        # Extraer texto
        contenido = extract_pdf_text(protocolo.archivo)
        
        if not contenido:
            return {
                'exito': False,
                'mensaje': 'No se pudo extraer contenido del PDF',
                'caracteres': 0
            }
        
        # Obtener o crear índice
        indice, created = protocolo.indice_busqueda if hasattr(protocolo, 'indice_busqueda') else (None, False)
        
        from .models import ProtocoloIndex
        indice, created = ProtocoloIndex.objects.get_or_create(protocolo=protocolo)
        
        # Actualizar contenido
        indice.contenido_texto = contenido
        indice.indexado = True
        indice.save()
        
        return {
            'exito': True,
            'mensaje': f'Protocolo indexado exitosamente ({len(contenido)} caracteres)',
            'caracteres': len(contenido)
        }
    
    except Exception as e:
        logger.error(f"Error indexando protocolo {protocolo.id}: {e}")
        return {
            'exito': False,
            'mensaje': f'Error: {str(e)}',
            'caracteres': 0
        }
