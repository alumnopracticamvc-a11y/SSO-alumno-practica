# hospitales/fields.py
"""
Custom JSONField que funciona correctamente con Oracle JSON
"""
from django.db import models
import json
import logging

logger = logging.getLogger(__name__)

class OracleJSONField(models.JSONField):
    """
    JSONField personalizado que puede recibir ya sea strings JSON o dicts de Python
    (Oracle devuelve JSON como dicts, lo que causa problemas con el JSONField estándar)
    """
    
    def from_db_value(self, value, expression, connection):
        """
        Convertir el valor desde la BD a Python
        Oracle devuelve JSON como dict, Django espera procesarlo desde string
        """
        if value is None:
            return value
        
        # Si ya es un dict, retornarlo (viene de Oracle JSON)
        if isinstance(value, dict):
            return value
        
        # Si es un string, intentar parsearlo como JSON
        if isinstance(value, str):
            try:
                return json.loads(value)
            except json.JSONDecodeError as e:
                # Log del error para debugging en producción
                logger.warning(f"JSONDecodeError al parsear valor: {value[:100]}... Error: {str(e)}")
                # Si no es JSON válido, retornar el string como está
                return value
        
        # Para cualquier otro tipo, retornar como está
        return value
    
    def get_prep_value(self, value):
        """
        Preparar valor para la BD
        Convertir dicts a JSON strings
        """
        if value is None:
            return value
        
        # Si es un dict, convertir a JSON string
        if isinstance(value, dict):
            try:
                return json.dumps(value, ensure_ascii=False)
            except Exception as e:
                logger.error(f"Error serializando dict a JSON: {str(e)}")
                return value
        
        # Si ya es un string JSON válido, mantenerlo
        if isinstance(value, str):
            try:
                # Verificar que sea JSON válido
                json.loads(value)
                return value
            except json.JSONDecodeError:
                # Si no es JSON válido, intentar convertirlo
                try:
                    return json.dumps(value, ensure_ascii=False)
                except Exception as e:
                    logger.warning(f"No se pudo serializar valor a JSON: {str(e)}")
                    return value
        
        # Para otros tipos, intentar serializar
        try:
            return json.dumps(value, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error serializando tipo {type(value)} a JSON: {str(e)}")
            return str(value)
