"""
Servicio de Evaluación (EvaluationService)

Encapsula la lógica compleja de la vista evaluar_estandar para hacerla
más testeable y mantenible. 

Responsabilidades:
1. Cargar elementos medibles (con fallback a legacy)
2. Construir estructura de puntos de verificación
3. Procesar POST y guardar evaluación
4. Manejar excepciones de BD
"""

import re
from decimal import Decimal, InvalidOperation
from django.db import OperationalError
from django.contrib.auth.decorators import login_required
from .models import Evaluacion, PuntoVerificacion, ElementoMedible
from .utils_views import SPECIAL_BOXES, normalize_code, obtener_estado_figura


class EvaluacionService:
    """
    Servicio para manejar la lógica de evaluación de estándares.
    
    Divide la responsabilidad de evaluar_estandar() en métodos reutilizables y testables.
    """
    
    def __init__(self, estandar, evaluacion):
        """
        Inicializa el servicio.
        
        Args:
            estandar: Instancia de Estandar
            evaluacion: Instancia de Evaluacion
        """
        self.estandar = estandar
        self.evaluacion = evaluacion
        self.puntos = []
        self.elementos_medibles = []
        self.elementos_obj = []
        self.na_dict = {}
        self.boxes_for_estandar = 0
        self.puntos_existentes = {}
    
    def cargar_elementos_medibles(self):
        """
        Carga elementos medibles aplicando fallback en cascada:
        1. Nuevo modelo ElementoMedible (preferencia)
        2. Campo legacy elementos_medibles_legacy
        3. SPECIAL_BOXES (número mínimo)
        
        Returns:
            List de textos de elementos medibles
        """
        # 1. Carga prioritaria desde el nuevo modelo ElementoMedible
        elementos_qs = self.estandar.elementos_medibles.order_by('orden')
        self.elementos_obj = list(elementos_qs)
        self.elementos_medibles = [e.texto for e in self.elementos_obj]
        
        # 2. Fallback al campo legacy si no hay nuevos
        if not self.elementos_medibles and self.estandar.elementos_medibles_legacy:
            legacy_text = str(self.estandar.elementos_medibles_legacy).strip()
            self.elementos_medibles = [p.strip() for p in legacy_text.split('\n') if p.strip()]
        
        # 3. Si aún no hay nada → fallback a número mínimo por SPECIAL_BOXES y placeholders
        self.boxes_for_estandar = len(self.elementos_medibles) or \
                                   SPECIAL_BOXES.get(normalize_code(self.estandar.codigo), 1)
        
        if len(self.elementos_medibles) < self.boxes_for_estandar:
            placeholders_needed = self.boxes_for_estandar - len(self.elementos_medibles)
            self.elementos_medibles += ['(Elemento medible no definido aún - agregar en admin)'] * placeholders_needed
        
        return self.elementos_medibles
    
    def cargar_puntos_verificacion(self):
        """
        Carga puntos de verificación desde campo puntos_verificacion del estandar.
        
        Parsed desde formato: "Punto 1 | Punto 2\nPunto 3"
        
        Returns:
            List de puntos
        """
        raw = self.estandar.puntos_verificacion or ''
        self.puntos = [p.strip() for part in raw.split('\n') for p in part.split('|') if p.strip()]
        return self.puntos
    
    def cargar_na_dict(self):
        """
        Construye diccionario de puntos que NO aplican.
        
        Usa campo puntos_verificacion_no_aplica de cada ElementoMedible.
        
        Returns:
            Dict {elemento_index: [lista de puntos que no aplican]}
        """
        self.na_dict = {}
        for idx, elem_obj in enumerate(self.elementos_obj):
            if elem_obj.puntos_verificacion_no_aplica:
                na_points = elem_obj.get_no_aplica_list()
                self.na_dict[idx] = na_points
        
        return self.na_dict
    
    def cargar_puntos_existentes(self):
        """
        Carga puntos de verificación ya registrados para esta evaluación.
        
        Maneja excepciones BD gracefully.
        
        Returns:
            Dict {(indice, elemento_index): PuntoVerificacion}
        """
        try:
            self.puntos_existentes = {
                (pv.indice, pv.elemento_index): pv 
                for pv in self.evaluacion.puntos.all()
            }
        except (OperationalError, AttributeError, TypeError) as e:
            # Si hay problema accediendo a puntos, continuamos con vacío
            self.puntos_existentes = {}
        
        return self.puntos_existentes
    
    def es_punto_no_aplica(self, elem_idx, punto_texto):
        """
        Verifica si un punto no aplica para un elemento específico.
        
        Args:
            elem_idx: Índice del elemento
            punto_texto: Texto del punto de verificación
        
        Returns:
            Bool
        """
        return punto_texto in self.na_dict.get(elem_idx, [])
    
    def construir_puntos_struct(self):
        """
        Construye estructura compleja de puntos para renderizar en template.
        
        ESTA ES LA FUNCIÓN MÁS COMPLEJA (~100 líneas en la vista original).
        
        Returns:
            List de Dicts con estructura:
            [
                {
                    'elem_text': 'Texto del elemento medible',
                    'puntos': [
                        {'texto': '...', 'estado': 'no', 'es_no_aplica': False},
                        ...
                    ],
                    'tabla_areas': [
                        {'nombre': 'PQ', 'procedimientos': ['1', '4', '6']},
                        ...
                    ],
                    'tabla_filas': [['1', '', '4'], ...]
                },
                ...
            ]
        """
        puntos_struct = []
        
        for elem_idx, texto in enumerate(self.elementos_medibles):
            # Verificar qué puntos no aplican para este elemento
            no_aplica_names = self.na_dict.get(elem_idx, [])
            
            # Obtener procedimientos_por_area si el elemento existe en elementos_obj
            procedimientos_por_area = {}
            if elem_idx < len(self.elementos_obj):
                proc_data = self.elementos_obj[elem_idx].get_procedimientos_por_area_display()
                if isinstance(proc_data, dict):
                    procedimientos_por_area = proc_data
            
            # Obtener lista de todas las áreas PRESERVANDO EL ORDEN ORIGINAL
            todas_las_areas = list(procedimientos_por_area.keys()) if procedimientos_por_area else []
            
            # Crear mapeo: para cada punto (idx), qué áreas y sus procedimientos aplican
            procedimientos_por_punto = {}
            if procedimientos_por_area and isinstance(procedimientos_por_area, dict):
                for area, procedimientos_str in procedimientos_por_area.items():
                    try:
                        procedimientos_nums = [int(p.strip()) for p in str(procedimientos_str).split(',') if p.strip()]
                        for num_proc in procedimientos_nums:
                            punto_idx = num_proc - 1
                            if punto_idx not in procedimientos_por_punto:
                                procedimientos_por_punto[punto_idx] = {}
                            procedimientos_por_punto[punto_idx][area] = procedimientos_str
                    except (ValueError, AttributeError, TypeError):
                        pass
            
            # GENERAR TABLA DE REFERENCIA UNA SOLA VEZ
            tabla_areas_referencia = []
            max_procedimientos_total = 0
            for area in todas_las_areas:
                if area in procedimientos_por_area:
                    procs_str = procedimientos_por_area[area]
                    procs_lista = [p.strip() for p in str(procs_str).split(',') if p.strip()]
                    tabla_areas_referencia.append({
                        'nombre': area,
                        'procedimientos': procs_lista
                    })
                    if len(procs_lista) > max_procedimientos_total:
                        max_procedimientos_total = len(procs_lista)
            
            # Crear filas de tabla de referencia
            tabla_filas_referencia = []
            for fila_idx in range(max_procedimientos_total):
                fila = []
                for area_data in tabla_areas_referencia:
                    if fila_idx < len(area_data['procedimientos']):
                        fila.append(area_data['procedimientos'][fila_idx])
                    else:
                        fila.append('')
                tabla_filas_referencia.append(fila)
            
            # Construir puntos para este elemento
            puntos_elem = []
            for idx in range(len(self.puntos)):
                punto_texto = self.puntos[idx] if idx < len(self.puntos) else '(Punto sin texto)'
                
                # Determinar si es no-aplicable
                es_no_aplica = punto_texto in no_aplica_names
                
                # Si no es por coincidencia exacta, intentar coincidencia parcial
                if not es_no_aplica:
                    for na_name in no_aplica_names:
                        if na_name.lower().strip() in punto_texto.lower():
                            es_no_aplica = True
                            break
                
                # Obtener estado: si existe, usarlo; si no, determinar según NA
                estado = self.puntos_existentes.get((idx, elem_idx)).estado \
                         if (idx, elem_idx) in self.puntos_existentes \
                         else ('na' if es_no_aplica else 'no')
                
                puntos_elem.append({
                    'texto': punto_texto,
                    'estado': estado,
                    'es_no_aplica': es_no_aplica,
                    'numero_fila': idx + 1
                })
            
            puntos_struct.append({
                'elem_text': texto or '(Sin texto definido)',
                'puntos': puntos_elem,
                'tabla_areas': tabla_areas_referencia,
                'tabla_filas': tabla_filas_referencia
            })
        
        # Si no hay estructura, al menos mostrar un mensaje
        if not puntos_struct:
            puntos_struct = [{
                'elem_text': '(No hay elementos medibles definidos para este estándar)',
                'puntos': [{'texto': '(Sin puntos de verificación)', 'estado': 'no'}]
            }]
        
        return puntos_struct
    
    def procesar_post(self, request):
        """
        Procesa datos POST y guarda la evaluación.
        
        Args:
            request: HttpRequest con datos POST
        
        Returns:
            Tuple (bool exito, str mensaje)
        
        Ejemplo:
            exito, mensaje = service.procesar_post(request)
            if exito:
                messages.success(request, mensaje)
            else:
                messages.error(request, mensaje)
        """
        try:
            # Procesar porcentaje
            pct_raw = request.POST.get('porcentaje_avanzado')
            pct_val = Decimal('0')
            if pct_raw:
                try:
                    pct_val = Decimal(str(pct_raw))
                except (InvalidOperation, ValueError, TypeError):
                    pct_val = Decimal('0')
            
            self.evaluacion.porcentaje_avanzado = pct_val
            self.evaluacion.evaluador = request.user
            self.evaluacion.estado = obtener_estado_figura(pct_val)
            self.evaluacion.observaciones = request.POST.get('observaciones', '')
            
            # Procesar evidencia si la hay
            if 'evidencia' in request.FILES:
                self.evaluacion.evidencias = request.FILES['evidencia']
            
            # Guardar evaluación
            self.evaluacion.save()
            
            # Guardar estados de puntos
            for elem_idx in range(self.boxes_for_estandar):
                for idx, texto in enumerate(self.puntos):
                    si_checked = request.POST.get(f'pv_{elem_idx}_{idx}_si') == 'si'
                    no_checked = request.POST.get(f'pv_{elem_idx}_{idx}_no') == 'no'
                    na_checked = request.POST.get(f'pv_{elem_idx}_{idx}_na') == 'na'
                    
                    if si_checked:
                        estado = 'si'
                    elif no_checked:
                        estado = 'no'
                    elif na_checked:
                        estado = 'na'
                    else:
                        estado = 'no'
                    
                    pv, created = PuntoVerificacion.objects.get_or_create(
                        evaluacion=self.evaluacion,
                        indice=idx,
                        elemento_index=elem_idx,
                        defaults={'texto': texto}
                    )
                    pv.estado = estado
                    pv.elemento_medibles = ''  # Campo legacy?
                    pv.save()
            
            return (True, "Evaluación guardada exitosamente")
        
        except Exception as e:
            return (False, f"Error guardando evaluación: {str(e)}")
    
    def inicializar_completo(self):
        """
        Inicializa todos los datos del servicio de una vez.
        
        Llamar esto una sola vez en lugar de llamar cada método por separado.
        
        Returns:
            Dict con todos los datos
        """
        return {
            'puntos': self.cargar_puntos_verificacion(),
            'elementos_medibles': self.cargar_elementos_medibles(),
            'na_dict': self.cargar_na_dict(),
            'puntos_existentes': self.cargar_puntos_existentes(),
            'puntos_struct': self.construir_puntos_struct(),
            'boxes_for_estandar': self.boxes_for_estandar,
        }
