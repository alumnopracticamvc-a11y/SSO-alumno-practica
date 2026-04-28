from django import template
import json

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Return dictionary[key] if present; try int(key) fallback; else None."""
    if dictionary is None:
        return None
    # Try mapping-like access
    try:
        # dict.get works if it's a dict
        return dictionary.get(key)
    except Exception:
        pass

    # Try direct indexing (for lists or other mappings)
    try:
        return dictionary[key]
    except Exception:
        pass

    # Try integer key fallback
    try:
        return dictionary.get(int(key))
    except Exception:
        return None


@register.filter
def to_json(value):
    """Convert a Python object to JSON string. Usage: {{ value|to_json }}"""
    try:
        return json.dumps(value)
    except Exception:
        return '[]'


@register.filter
def in_list(value, lst):
    """Check if value is in list. Usage: {% if item.id|in_list:my_list %}...{% endif %}"""
    if lst is None:
        return False
    try:
        return value in lst
    except Exception:
        return False


@register.filter
def count_protocolos(protocolo_data):
    """Count total protocolos in the nested structure for a standard."""
    if not protocolo_data or not isinstance(protocolo_data, dict):
        return 0
    
    total = 0
    
    # Count protocolo_padre
    protocolo_padre = protocolo_data.get('protocolo_padre', [])
    if isinstance(protocolo_padre, list):
        total += len(protocolo_padre)
    
    # Count subelementos protocolos
    subelementos = protocolo_data.get('subelementos', [])
    if isinstance(subelementos, list):
        for sub in subelementos:
            if isinstance(sub, dict):
                protocolos = sub.get('protocolos', [])
                if isinstance(protocolos, list):
                    total += len(protocolos)
    
    return total


@register.filter
def in_dict(value, dictionary):
    """Check if value is a key in dictionary. Usage: {% if item.id|in_dict:my_dict %}...{% endif %}"""
    if dictionary is None:
        return False
    try:
        return value in dictionary
    except Exception:
        return False
