"""
ViewSets para Django REST Framework
Define los endpoints REST del API

DESARROLLO: Configuración básica con permisos mínimos
FUTURO PRODUCCION: Agregar validaciones, permisos granulares, filtros avanzados, etc.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Count, Avg, Q
from .models import (
    Hospital, Ambito, Estandar, ElementoMedible,
    Evaluacion, PuntoVerificacion, Protocolo, ProtocoloVersion, ProtocoloIndex, 
    MandatoryStandard, AuditLog, Indicador, EvaluacionIndicador
)
from .serializers import (
    HospitalSerializer, HospitalDetailSerializer,
    AmbitoSerializer, AmbitoDetailSerializer,
    EstandarSerializer, ElementoMedibleSerializer,
    EvaluacionSerializer, PuntoVerificacionSerializer,
    ProtocoloSerializer, ProtocoloVersionSerializer, ProtocoloIndexSerializer,
    MandatoryStandardSerializer, AuditLogSerializer
)
from .serializers_indicadores import (
    IndicadorSerializer, EvaluacionIndicadorSerializer
)
from .permissions import CanCreateIndicador, CanEvaluateIndicador
from .pdf_utils import search_in_content, index_protocolo_pdf


# ==================== VIEWSETS (DESARROLLO) ====================

class HospitalViewSet(viewsets.ModelViewSet):
    """
    API para gestionar Hospitales
    
    DESARROLLO: Endpoints básicos CRUD
    FUTURO PRODUCCION: Implementar permisos por rol, caché, paginación avanzada
    """
    queryset = Hospital.objects.all()
    serializer_class = HospitalSerializer
    permission_classes = [IsAuthenticated]  # FUTURO: Implementar permisos por rol
    
    def get_serializer_class(self):
        """Use detailed serializer for retrieve action"""
        if self.action == 'retrieve':
            return HospitalDetailSerializer
        return HospitalSerializer
    
    @action(detail=True, methods=['get'])
    def estadisticas(self, request, pk=None):
        """
        Obtiene estadísticas del hospital (OPTIMIZADO: Una sola query)
        GET /api/v1/hospitales/{id}/estadisticas/
        
        Usa annotate() con Count() en lugar de múltiples filter().count()
        para evitar problema N+1 de queries.
        """
        hospital = self.get_object()
        
        # OPTIMIZADA: Una sola query con annotate
        evaluaciones_stats = Evaluacion.objects.filter(hospital=hospital).aggregate(
            total=Count('id'),
            pendiente=Count('id', filter=Q(estado='pendiente')),
            en_progreso=Count('id', filter=Q(estado='en_progreso')),
            cumple=Count('id', filter=Q(estado='cumple')),
            cumple_parcial=Count('id', filter=Q(estado='cumple_parcial')),
            no_cumple=Count('id', filter=Q(estado='no_cumple')),
        )
        
        stats = {
            'hospital_id': hospital.id,
            'hospital_nombre': hospital.nombre,
            'total_evaluaciones': evaluaciones_stats['total'],
            'evaluaciones_por_estado': {
                'pendiente': evaluaciones_stats['pendiente'],
                'en_progreso': evaluaciones_stats['en_progreso'],
                'cumple': evaluaciones_stats['cumple'],
                'cumple_parcial': evaluaciones_stats['cumple_parcial'],
                'no_cumple': evaluaciones_stats['no_cumple'],
            },
        }
        
        return Response(stats)
    
    @action(detail=True, methods=['get'])
    def protocolos(self, request, pk=None):
        """
        Obtiene protocolos del hospital
        GET /api/v1/hospitales/{id}/protocolos/
        """
        hospital = self.get_object()
        protocolos = Protocolo.objects.filter(hospital=hospital, activo=True)
        serializer = ProtocoloSerializer(protocolos, many=True)
        return Response(serializer.data)


class AmbitoViewSet(viewsets.ModelViewSet):
    """API para gestionar Ámbitos"""
    queryset = Ambito.objects.all()
    serializer_class = AmbitoSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return AmbitoDetailSerializer
        return AmbitoSerializer


class EstandarViewSet(viewsets.ModelViewSet):
    """API para gestionar Estándares"""
    queryset = Estandar.objects.all()
    serializer_class = EstandarSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        Filtrar por ambito si se proporciona en query params
        GET /api/v1/estándares/?ambito_id=1
        """
        queryset = Estandar.objects.all()
        ambito_id = self.request.query_params.get('ambito_id')
        
        if ambito_id:
            queryset = queryset.filter(ambito_id=ambito_id)
        
        return queryset


class ElementoMedibleViewSet(viewsets.ModelViewSet):
    """API para gestionar Elementos Medibles"""
    queryset = ElementoMedible.objects.all()
    serializer_class = ElementoMedibleSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filtrar por estandar"""
        queryset = ElementoMedible.objects.all()
        estandar_id = self.request.query_params.get('estandar_id')
        
        if estandar_id:
            queryset = queryset.filter(estandar_id=estandar_id)
        
        return queryset


class EvaluacionViewSet(viewsets.ModelViewSet):
    """
    API para gestionar Evaluaciones
    
    DESARROLLO: CRUD básico
    FUTURO PRODUCCION: Implementar workflow de evaluación, asignación a evaluadores
    """
    queryset = Evaluacion.objects.all()
    serializer_class = EvaluacionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        Filtros por hospital, estandar, estado
        GET /api/v1/evaluaciones/?hospital_id=1&estado=pendiente
        """
        queryset = Evaluacion.objects.all()
        
        # Filtros disponibles
        hospital_id = self.request.query_params.get('hospital_id')
        estandar_id = self.request.query_params.get('estandar_id')
        estado = self.request.query_params.get('estado')
        
        if hospital_id:
            queryset = queryset.filter(hospital_id=hospital_id)
        if estandar_id:
            queryset = queryset.filter(estandar_id=estandar_id)
        if estado:
            queryset = queryset.filter(estado=estado)
        
        return queryset
    
    def perform_create(self, serializer):
        """Asignar evaluador actual al crear"""
        # FUTURO: Validar que usuario es evaluador
        serializer.save(evaluador=self.request.user)
    
    @action(detail=True, methods=['get'])
    def puntos_verificacion(self, request, pk=None):
        """
        Obtiene puntos de verificación de una evaluación
        GET /api/v1/evaluaciones/{id}/puntos_verificacion/
        """
        evaluacion = self.get_object()
        puntos = PuntoVerificacion.objects.filter(evaluacion=evaluacion)
        serializer = PuntoVerificacionSerializer(puntos, many=True)
        return Response(serializer.data)


class PuntoVerificacionViewSet(viewsets.ModelViewSet):
    """API para gestionar Puntos de Verificación"""
    queryset = PuntoVerificacion.objects.all()
    serializer_class = PuntoVerificacionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filtrar por evaluación"""
        queryset = PuntoVerificacion.objects.all()
        evaluacion_id = self.request.query_params.get('evaluacion_id')
        
        if evaluacion_id:
            queryset = queryset.filter(evaluacion_id=evaluacion_id)
        
        return queryset


class ProtocoloViewSet(viewsets.ModelViewSet):
    """
    API para gestionar Protocolos
    
    DESARROLLO: CRUD básico + versionamiento
    FUTURO PRODUCCION: Manejo de archivos, control de cambios, integración OCI
    
    Endpoints adicionales:
    - GET /api/v1/protocolos/{id}/versiones/ - Listar todas las versiones
    - POST /api/v1/protocolos/{id}/crear_version/ - Crear nueva versión
    """
    queryset = Protocolo.objects.filter(activo=True)
    serializer_class = ProtocoloSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        Filtros por hospital, ámbito, estándar
        GET /api/v1/protocolos/?hospital_id=1&activo=true
        """
        queryset = Protocolo.objects.filter(activo=True)
        
        hospital_id = self.request.query_params.get('hospital_id')
        ambito_id = self.request.query_params.get('ambito_id')
        estandar_id = self.request.query_params.get('estandar_id')
        
        if hospital_id:
            queryset = queryset.filter(hospital_id=hospital_id)
        if ambito_id:
            queryset = queryset.filter(ambito_id=ambito_id)
        if estandar_id:
            queryset = queryset.filter(estandar_id=estandar_id)
        
        return queryset
    
    def perform_create(self, serializer):
        """Guardar usuario que cargó el protocolo"""
        serializer.save(cargado_por=self.request.user)
    
    # ==================== ACCIONES PARA CONTROL DE VERSIONES ====================
    
    @action(detail=True, methods=['get'], url_path='versiones')
    def versiones(self, request, pk=None):
        """
        DESARROLLO: Obtener historial de versiones del protocolo
        GET /api/v1/protocolos/{id}/versiones/
        
        Retorna todas las versiones del protocolo ordenadas por más reciente
        """
        protocolo = self.get_object()
        versiones = protocolo.versiones.filter(activo=True).order_by('-numero_version')
        serializer = ProtocoloVersionSerializer(versiones, many=True)
        
        return Response({
            'protocolo_id': protocolo.id,
            'titulo': protocolo.titulo,
            'version_activa': protocolo.version_activa,
            'total_versiones': versiones.count(),
            'versiones': serializer.data
        })
    
    @action(detail=True, methods=['post'], url_path='crear-version')
    def crear_version(self, request, pk=None):
        """
        DESARROLLO: Crear una nueva versión del protocolo
        POST /api/v1/protocolos/{id}/crear-version/
        
        Body requerido:
        {
            "numero_version": "1.1",
            "cambios": "Se agregaron procedimientos para COVID-19",
            "archivo": <file>
        }
        
        FUTURO PRODUCCION:
        - Validar número de versión (debe ser mayor que versión actual)
        - Almacenar copia del archivo anterior
        - Registrar en audit log
        - Generar notificaciones
        """
        protocolo = self.get_object()
        
        # Validar que se envíe archivo y cambios
        if 'numero_version' not in request.data:
            return Response(
                {'error': 'numero_version es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        if 'archivo' not in request.FILES:
            return Response(
                {'error': 'archivo es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        numero_version = request.data.get('numero_version')
        cambios = request.data.get('cambios', '')
        
        # Crear la nueva versión
        try:
            version = ProtocoloVersion.objects.create(
                protocolo=protocolo,
                numero_version=numero_version,
                archivo=request.FILES['archivo'],
                cambios=cambios,
                creado_por=request.user,
                activo=True
            )
            
            # Actualizar la versión activa en el protocolo
            protocolo.version_activa = numero_version
            protocolo.save(update_fields=['version_activa'])
            
            serializer = ProtocoloVersionSerializer(version)
            return Response(
                {
                    'mensaje': 'Versión creada exitosamente',
                    'version': serializer.data,
                    'protocolo_version_activa': protocolo.version_activa
                },
                status=status.HTTP_201_CREATED
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=False, methods=['get'], url_path='search')
    def search(self, request):
        """
        DESARROLLO: Búsqueda full-text en protocolos
        GET /api/v1/protocolos/search/?q=keyword
        
        Busca el keyword en el contenido de protocolos PDF indexados.
        
        Parámetros:
        - q: Term de búsqueda (requerido, mínimo 2 caracteres)
        - hospital_id: Filtrar por hospital (opcional)
        - limite: Máximo de resultados (default=20)
        
        Response:
        {
            "query": "keyword",
            "total_resultados": 5,
            "resultados": [
                {
                    "protocolo_id": 1,
                    "titulo": "Protocolo de Emergencias",
                    "hospital": "Hospital Central",
                    "ocurrencias": 3,
                    "fragmentos": ["fragmento 1", "fragmento 2"],
                    "relevancia": "Alta"
                },
                ...
            ]
        }
        
        FUTURO PRODUCCION:
        - Implementar Elasticsearch para búsqueda distribuida
        - Ranking por relevancia
        - Búsquedas booleanas (AND, OR, NOT)
        - Búsquedas fuzzy (ortografía)
        """
        query = request.query_params.get('q', '').strip()
        hospital_id = request.query_params.get('hospital_id')
        limite = int(request.query_params.get('limite', 20))
        
        # Validación del query
        if not query or len(query) < 2:
            return Response(
                {
                    'error': 'El término de búsqueda debe tener mínimo 2 caracteres',
                    'query': query
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Obtener índices a buscar
        indices = ProtocoloIndex.objects.filter(indexado=True)
        
        if hospital_id:
            indices = indices.filter(protocolo__hospital_id=hospital_id)
        
        resultados = []
        
        for indice in indices[:limite*2]:  # Buscar en más para obtener top
            resultado_busqueda = search_in_content(indice.contenido_texto, query)
            
            if resultado_busqueda['encontrado']:
                protocolo = indice.protocolo
                
                # Calcular relevancia basada en ocurrencias
                ocurrencias = resultado_busqueda['ocurrencias']
                if ocurrencias >= 10:
                    relevancia = 'Muy Alta'
                elif ocurrencias >= 5:
                    relevancia = 'Alta'
                elif ocurrencias >= 2:
                    relevancia = 'Media'
                else:
                    relevancia = 'Baja'
                
                resultados.append({
                    'protocolo_id': protocolo.id,
                    'titulo': protocolo.titulo,
                    'hospital': protocolo.hospital.nombre,
                    'hospital_id': protocolo.hospital.id,
                    'ocurrencias': ocurrencias,
                    'fragmentos': resultado_busqueda['fragmentos'],
                    'relevancia': relevancia,
                    'path_api': f'/api/v1/protocolos/{protocolo.id}/'
                })
        
        # Ordenar por ocurrencias (relevancia)
        resultados.sort(key=lambda x: x['ocurrencias'], reverse=True)
        
        return Response({
            'query': query,
            'total_resultados': len(resultados),
            'resultados': resultados[:limite]
        })
    
    @action(detail=True, methods=['post'], url_path='indexar')
    def indexar(self, request, pk=None):
        """
        DESARROLLO: Indexar protocolo PDF para búsqueda
        POST /api/v1/protocolos/{id}/indexar/
        
        Extrae el contenido del PDF y lo hace buscable.
        Se ejecuta automáticamente cuando se sube un PDF, pero puede
        ejecutarse manualmente si es necesario.
        """
        protocolo = self.get_object()
        
        resultado = index_protocolo_pdf(protocolo)
        
        if resultado['exito']:
            return Response({
                'mensaje': resultado['mensaje'],
                'protocolo_id': protocolo.id,
                'titulo': protocolo.titulo,
                'indexado': True,
                'caracteres_extraidos': resultado['caracteres']
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'error': resultado['mensaje'],
                'protocolo_id': protocolo.id
            }, status=status.HTTP_400_BAD_REQUEST)


class ProtocoloVersionViewSet(viewsets.ModelViewSet):
    """
    API para gestionar Versiones de Protocolos
    
    DESARROLLO: CRUD de versiones
    FUTURO PRODUCCION: Control de descargas, validación de integridad, reportes de cambios
    
    Endpoints:
    - GET /api/v1/protocolo-versiones/ - Listar todas las versiones
    - GET /api/v1/protocolo-versiones/{id}/ - Obtener versión específica
    - POST /api/v1/protocolo-versiones/ - Crear nueva versión
    - DELETE /api/v1/protocolo-versiones/{id}/ - Desactivar versión
    """
    queryset = ProtocoloVersion.objects.filter(activo=True)
    serializer_class = ProtocoloVersionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        Filtrar versiones por protocolo
        GET /api/v1/protocolo-versiones/?protocolo_id=1
        """
        queryset = ProtocoloVersion.objects.filter(activo=True)
        
        protocolo_id = self.request.query_params.get('protocolo_id')
        if protocolo_id:
            queryset = queryset.filter(protocolo_id=protocolo_id)
        
        return queryset
    
    def perform_create(self, serializer):
        """Guardar usuario que creó la versión"""
        serializer.save(creado_por=self.request.user)
    
    @action(detail=True, methods=['post'], url_path='descargar')
    def descargar(self, request, pk=None):
        """
        DESARROLLO: Permitir descarga del archivo de la versión
        POST /api/v1/protocolo-versiones/{id}/descargar/
        
        FUTURO PRODUCCION:
        - Registrar descargas en audit log
        - Limitaciones por rol
        - Controlar tasa de descargas (throttling)
        """
        version = self.get_object()
        
        # FUTURO PRODUCCION: Implementar descarga real del archivo
        return Response({
            'mensaje': 'Descarga de versión',
            'protocolo': version.protocolo.titulo,
            'version': version.numero_version,
            'archivo': version.archivo.url if version.archivo else None,
            'cambios': version.cambios,
            'creado_por': str(version.creado_por),
            'fecha': version.fecha_creacion
        })


class MandatoryStandardViewSet(viewsets.ModelViewSet):
    """API para gestionar Estándares Obligatorios"""
    queryset = MandatoryStandard.objects.all()
    serializer_class = MandatoryStandardSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filtrar por complejidad"""
        queryset = MandatoryStandard.objects.all()
        complejidad = self.request.query_params.get('complejidad')
        
        if complejidad:
            queryset = queryset.filter(complejidad=complejidad)
        
        return queryset


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API para consultar Logs de Auditoría (SOLO LECTURA)
    
    DESARROLLO: Visualización de cambios
    FUTURO PRODUCCION: Implementar retención de logs, búsquedas avanzadas, reportes
    """
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated]  # FUTURO: Solo admin
    
    def get_queryset(self):
        """Filtros para búsqueda de auditoría"""
        queryset = AuditLog.objects.all()
        
        user_id = self.request.query_params.get('user_id')
        action = self.request.query_params.get('action')
        
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        if action:
            queryset = queryset.filter(action=action)
        
        return queryset.order_by('-timestamp')


# ==================== INDICADORES VIEWSETS ====================

class IndicadorViewSet(viewsets.ModelViewSet):
    """
    API para gestionar Indicadores de desempeño
    
    PERMISOS:
    - CREAR (POST): Admin, Evaluador, Encargado (solo su hospital)
    - VER (GET): Admin, Evaluador, Encargado (filtrado por hospital)
    - ACTUALIZAR (PUT/PATCH): Admin, Evaluador, Encargado (solo su hospital)
    - ELIMINAR (DELETE): Admin, Evaluador (no Encargado)
    
    FILTRADO POR HOSPITAL: Los usuarios normales ven indicadores de su hospital asignado.
    Los admins ven todos los indicadores.
    
    Endpoints:
    - GET /api/indicadores/ - Listar todos (filtrados por hospital del usuario)
    - POST /api/indicadores/ - Crear nuevo indicador
    - GET /api/indicadores/{id}/ - Obtener detalle
    - PUT /api/indicadores/{id}/ - Actualizar
    - DELETE /api/indicadores/{id}/ - Eliminar
    - GET /api/indicadores/{id}/evaluaciones/ - Evaluaciones del indicador
    - GET /api/indicadores/{id}/resumen/ - Resumen de cumplimiento
    """
    queryset = Indicador.objects.all()
    serializer_class = IndicadorSerializer
    permission_classes = [IsAuthenticated, CanCreateIndicador]
    filterset_fields = ['estandar', 'periodicidad', 'activo', 'hospital']
    search_fields = ['codigo', 'nombre', 'descripcion']
    ordering_fields = ['codigo', 'nombre', 'creado']
    ordering = ['-creado']
    
    def get_queryset(self):
        """
        Filtrar indicadores por hospital del usuario autenticado.
        Solo usuarios admin pueden ver indicadores de todos los hospitales.
        """
        user = self.request.user
        
        # Si es staff/admin, mostrar todos
        if user.is_staff or user.is_superuser:
            return Indicador.objects.all()
        
        # Para usuarios normales, filtrar por su hospital asignado
        if hasattr(user, 'perfil') and user.perfil.institucion:
            return Indicador.objects.filter(hospital=user.perfil.institucion)
        
        # Si no tiene hospital asignado, retornar vacío
        return Indicador.objects.none()
    
    def perform_create(self, serializer):
        """
        Al crear un indicador, asignar automáticamente el hospital del usuario.
        
        - El indicador se asigna al hospital del usuario autenticado
        - Se genera automáticamente el código con Indicador.generar_codigo_proximo()
        - El usuario debe ser admin, evaluador o encargado
        """
        user = self.request.user
        
        # Obtener el hospital del usuario
        if user.is_staff or user.is_superuser:
            # Si es admin, usar el hospital si está en los datos; si no, usar el del perfil
            hospital = serializer.validated_data.get('hospital')
            if not hospital and hasattr(user, 'perfil'):
                hospital = user.perfil.institucion
        else:
            # Usuarios normales: usar su hospital asignado
            if hasattr(user, 'perfil'):
                hospital = user.perfil.institucion
            else:
                hospital = None
        
        # Si no hay hospital, no permitir la creación (ya validado en permission_classes)
        if not hospital:
            raise ValueError("El usuario debe tener un hospital asignado")
        
        # Generar código automático
        estandar = serializer.validated_data.get('estandar')
        if not estandar:
            raise ValueError("Se requiere especificar un estándar")
        
        codigo = Indicador.generar_codigo_proximo(hospital, estandar)
        
        # Guardar con hospital y código generados
        serializer.save(hospital=hospital, codigo=codigo)
    
    @action(detail=True, methods=['get'])
    def evaluaciones(self, request, pk=None):
        """Obtener evaluaciones de un indicador"""
        indicador = self.get_object()
        evaluaciones = indicador.evaluaciones.all().order_by('-fecha_evaluacion')
        serializer = EvaluacionIndicadorSerializer(evaluaciones, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def resumen(self, request, pk=None):
        """Obtener resumen de cumplimiento de un indicador"""
        indicador = self.get_object()
        evaluaciones = indicador.evaluaciones.all()
        
        total = evaluaciones.count()
        cumplidas = evaluaciones.filter(cumple=True).count()
        promedio = evaluaciones.aggregate(Avg('valor_calculado'))['valor_calculado__avg'] or 0
        
        return Response({
            'indicador': indicador.codigo,
            'total_evaluaciones': total,
            'cumplidas': cumplidas,
            'porcentaje_cumplimiento': (cumplidas / total * 100) if total > 0 else 0,
            'promedio_valor': round(promedio, 2)
        })


class EvaluacionIndicadorViewSet(viewsets.ModelViewSet):
    """
    API para gestionar Evaluaciones de indicadores
    
    PERMISOS:
    - CREAR (POST): Admin, Evaluador, Encargado (solo su hospital)
    - VER (GET): Admin, Evaluador, Encargado (filtrado por hospital)
    - ACTUALIZAR (PUT/PATCH): Admin, Evaluador (no Encargado)
    - ELIMINAR (DELETE): Admin, Evaluador (no Encargado)
    
    FILTRADO POR HOSPITAL: Los usuarios normales ven evaluaciones de su hospital asignado.
    Los admins ven todas las evaluaciones.
    
    Endpoints:
    - GET /api/evaluaciones-indicadores/ - Listar todas (filtradas por hospital del usuario)
    - POST /api/evaluaciones-indicadores/ - Crear nueva evaluación
    - GET /api/evaluaciones-indicadores/{id}/ - Obtener detalle
    - PUT /api/evaluaciones-indicadores/{id}/ - Actualizar (solo admin/evaluador)
    - DELETE /api/evaluaciones-indicadores/{id}/ - Eliminar (solo admin/evaluador)
    - GET /api/evaluaciones-indicadores/por-hospital/ - Por hospital
    - GET /api/evaluaciones-indicadores/por-fecha/ - Por fecha
    """
    queryset = EvaluacionIndicador.objects.all()
    serializer_class = EvaluacionIndicadorSerializer
    permission_classes = [IsAuthenticated, CanEvaluateIndicador]
    filterset_fields = ['hospital', 'indicador', 'cumple', 'fecha_evaluacion']
    search_fields = ['hospital__nombre', 'indicador__codigo']
    ordering_fields = ['fecha_evaluacion', 'creado']
    ordering = ['-fecha_evaluacion']
    
    def get_queryset(self):
        """
        Filtrar evaluaciones por hospital del usuario autenticado.
        Solo usuarios admin pueden ver evaluaciones de todos los hospitales.
        """
        user = self.request.user
        
        # Si es staff/admin, mostrar todas
        if user.is_staff or user.is_superuser:
            return EvaluacionIndicador.objects.all()
        
        # Para usuarios normales, filtrar por su hospital asignado
        if hasattr(user, 'perfil') and user.perfil.institucion:
            return EvaluacionIndicador.objects.filter(hospital=user.perfil.institucion)
        
        # Si no tiene hospital asignado, retornar vacío
        return EvaluacionIndicador.objects.none()
    
    def perform_create(self, serializer):
        """Asignar evaluador al crear evaluación"""
        serializer.save(evaluador=self.request.user)
    
    @action(detail=False, methods=['get'])
    def por_hospital(self, request):
        """Obtener evaluaciones de un hospital específico"""
        hospital_id = request.query_params.get('hospital_id')
        if not hospital_id:
            return Response({'error': 'hospital_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Verificar que el usuario tenga acceso a este hospital
        user = request.user
        if not user.is_staff:
            if not (hasattr(user, 'perfil') and user.perfil.institucion and user.perfil.institucion.id == int(hospital_id)):
                return Response({'error': 'No tienes permiso para ver evaluaciones de este hospital'}, status=status.HTTP_403_FORBIDDEN)
        
        evaluaciones = self.get_queryset().filter(hospital_id=hospital_id)
        serializer = self.get_serializer(evaluaciones, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def por_fecha(self, request):
        """Obtener evaluaciones de un rango de fechas específico"""
        fecha_inicio = request.query_params.get('fecha_inicio')
        fecha_fin = request.query_params.get('fecha_fin')
        
        queryset = self.get_queryset()
        if fecha_inicio:
            queryset = queryset.filter(fecha_evaluacion__gte=fecha_inicio)
        if fecha_fin:
            queryset = queryset.filter(fecha_evaluacion__lte=fecha_fin)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
        
        queryset = self.get_queryset()
        if fecha_inicio:
            queryset = queryset.filter(fecha_evaluacion__gte=fecha_inicio)
        if fecha_fin:
            queryset = queryset.filter(fecha_evaluacion__lte=fecha_fin)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


# ==================== COMENTARIOS PARA FUTURO ====================
"""
FUTURO PRODUCCION:

1. PERMISOS:
   - Implementar permisos por rol (admin, evaluador, visor)
   - Usar django-guardian para permisos a nivel de objeto
   - Validar que usuario puede solo ver/editar sus propios hospitales

2. FILTROS Y BUSQUEDA:
   - Implementar django-filter para filtros avanzados
   - SearchFilter para búsquedas de texto
   - OrderingFilter para ordenamiento dinámico

3. PAGINACION:
   - Configurar paginación por defecto
   - Permitir cliente elegir tamaño de página

4. CACHING:
   - Cachear endpoints frecuentes
   - Invalidar caché al actualizar datos

5. THROTTLING:
   - Limitar rate de requests por usuario
   - Evitar abuso de API

6. VERSIONAMIENTO:
   - Implementar versionamiento de API
   - Mantener compatibilidad hacia atrás

7. DOCUMENTACION:
   - Agregar docstrings a cada acción
   - Usar swagger/openapi para documentación automática
"""
