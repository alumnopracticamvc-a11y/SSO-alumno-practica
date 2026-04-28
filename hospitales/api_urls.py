"""
URLs para API REST (v1)

DESARROLLO: Endpoints básicos
FUTURO PRODUCCION: Versionar API, agregar documentación Swagger, etc.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .viewsets import (
    HospitalViewSet, AmbitoViewSet, EstandarViewSet,
    ElementoMedibleViewSet, EvaluacionViewSet, PuntoVerificacionViewSet,
    ProtocoloViewSet, ProtocoloVersionViewSet, MandatoryStandardViewSet, AuditLogViewSet,
    IndicadorViewSet, EvaluacionIndicadorViewSet
)
from .views_indicadores import api_extraer_indicador_pdf

# DESARROLLO: DefaultRouter genera automáticamente todos los endpoints
# FUTURO: Cambiar a SimpleRouter si necesitas control más granular
router = DefaultRouter()

# Registrar ViewSets
router.register(r'hospitales', HospitalViewSet)
router.register(r'ambitos', AmbitoViewSet)
router.register(r'estándares', EstandarViewSet)
router.register(r'elementos-medibles', ElementoMedibleViewSet)
router.register(r'evaluaciones', EvaluacionViewSet)
router.register(r'puntos-verificacion', PuntoVerificacionViewSet)
router.register(r'protocolos', ProtocoloViewSet)
router.register(r'protocolo-versiones', ProtocoloVersionViewSet)  # NUEVO: Control de versiones
router.register(r'estándares-obligatorios', MandatoryStandardViewSet)
router.register(r'auditoria', AuditLogViewSet)
router.register(r'indicadores', IndicadorViewSet)
router.register(r'evaluaciones-indicadores', EvaluacionIndicadorViewSet)

# URLs generadas automáticamente
urlpatterns = [
    path('', include(router.urls)),
    # Endpoints custom
    path('extraer-indicador-pdf/', api_extraer_indicador_pdf, name='api_extraer_indicador_pdf'),
]

# ==================== ENDPOINTS DISPONIBLES (DESARROLLO) ====================

"""
HOSPITALES:
├─ GET    /api/v1/hospitales/                          - Listar todos
├─ POST   /api/v1/hospitales/                          - Crear nuevo
├─ GET    /api/v1/hospitales/{id}/                     - Obtener uno
├─ PUT    /api/v1/hospitales/{id}/                     - Actualizar
├─ PATCH  /api/v1/hospitales/{id}/                     - Actualizar parcial
├─ DELETE /api/v1/hospitales/{id}/                     - Eliminar
├─ GET    /api/v1/hospitales/{id}/estadisticas/        - Estadísticas del hospital
└─ GET    /api/v1/hospitales/{id}/protocolos/          - Protocolos del hospital

AMBITOS:
├─ GET    /api/v1/ambitos/                             - Listar todos
├─ POST   /api/v1/ambitos/                             - Crear nuevo
├─ GET    /api/v1/ambitos/{id}/                        - Obtener uno
├─ PUT    /api/v1/ambitos/{id}/                        - Actualizar
├─ DELETE /api/v1/ambitos/{id}/                        - Eliminar

ESTÁNDARES:
├─ GET    /api/v1/estándares/                          - Listar todos
├─ GET    /api/v1/estándares/?ambito_id=1              - Filtrar por ámbito
├─ POST   /api/v1/estándares/                          - Crear nuevo
├─ GET    /api/v1/estándares/{id}/                     - Obtener uno
├─ PUT    /api/v1/estándares/{id}/                     - Actualizar

ELEMENTOS MEDIBLES:
├─ GET    /api/v1/elementos-medibles/                  - Listar todos
├─ GET    /api/v1/elementos-medibles/?estandar_id=1    - Filtrar por estándar
├─ POST   /api/v1/elementos-medibles/                  - Crear nuevo
├─ GET    /api/v1/elementos-medibles/{id}/             - Obtener uno

EVALUACIONES:
├─ GET    /api/v1/evaluaciones/                        - Listar todas
├─ GET    /api/v1/evaluaciones/?hospital_id=1          - Filtrar por hospital
├─ GET    /api/v1/evaluaciones/?estado=pendiente        - Filtrar por estado
├─ POST   /api/v1/evaluaciones/                        - Crear nueva
├─ GET    /api/v1/evaluaciones/{id}/                   - Obtener una
├─ PUT    /api/v1/evaluaciones/{id}/                   - Actualizar
├─ GET    /api/v1/evaluaciones/{id}/puntos_verificacion/ - Puntos de verificación

PROTOCOLOS:
├─ GET    /api/v1/protocolos/                          - Listar todos
├─ GET    /api/v1/protocolos/?hospital_id=1            - Filtrar por hospital
├─ POST   /api/v1/protocolos/                          - Crear nuevo
├─ GET    /api/v1/protocolos/{id}/                     - Obtener uno
├─ GET    /api/v1/protocolos/{id}/versiones/           - Listar todas las versiones (NUEVO)
├─ POST   /api/v1/protocolos/{id}/crear-version/       - Crear nueva versión (NUEVO)
├─ GET    /api/v1/protocolos/search/?q=keyword         - Búsqueda full-text en PDFs (PRIORITY 3)
└─ POST   /api/v1/protocolos/{id}/indexar/             - Indexar manualmente un protocolo PDF (PRIORITY 3)

VERSIONES DE PROTOCOLOS (NUEVO):
├─ GET    /api/v1/protocolo-versiones/                 - Listar todas las versiones
├─ GET    /api/v1/protocolo-versiones/?protocolo_id=1  - Filtrar por protocolo
├─ POST   /api/v1/protocolo-versiones/                 - Crear nueva versión
├─ GET    /api/v1/protocolo-versiones/{id}/            - Obtener versión específica
├─ DELETE /api/v1/protocolo-versiones/{id}/            - Desactivar versión
└─ POST   /api/v1/protocolo-versiones/{id}/descargar/  - Descargar archivo de versión

AUDITORÍA:
├─ GET    /api/v1/auditoria/                           - Listar todos los cambios
├─ GET    /api/v1/auditoria/?user_id=1                 - Cambios de usuario
├─ GET    /api/v1/auditoria/?action=create             - Filtrar por tipo de acción

BÚSQUEDA DE PROTOCOLOS (PRIORITY 3 - Full-Text Search):
├─ GET    /api/v1/protocolos/search/?q=KEYWORD         - Buscar en contenido de PDFs
│         Parámetros:
│         - q: Término de búsqueda (required, min 2 caracteres)
│         - hospital_id: Filtrar por hospital (optional)
│         - limite: Máximo resultados (optional, default=20)
│         
│         Respuesta:
│         {
│           "query": "string",
│           "total_resultados": int,
│           "resultados": [
│             {
│               "protocolo_id": int,
│               "titulo": "string",
│               "hospital": "string",
│               "ocurrencias": int,
│               "fragmentos": ["...contexto..."],
│               "relevancia": "Muy Alta|Alta|Media|Baja",
│               "path_api": "/api/v1/protocolos/{id}/"
│             }
│           ]
│         }
│
└─ POST   /api/v1/protocolos/{id}/indexar/             - Indexar manualmente PDF
          Descripción: Re-indexa el contenido de un protocolo PDF
          Response: {"success": bool, "caracteres": int, "mensaje": "string"}

ÍNDICE DE PROTOCOLOS (Metadata de búsqueda):
├─ GET    /api/v1/protocolo-index/                     - Listar todos los índices
├─ GET    /api/v1/protocolo-index/{id}/                - Ver índice específico
└─ Nota: Los índices se crean automáticamente al buscar, actualizables con endpoint indexar/

Y muchos más... DefaultRouter genera automáticamente todos los endpoints REST.
"""

# ==================== COMENTARIOS PARA FUTURO ====================
"""
FUTURO PRODUCCION:

1. VERSIONAMIENTO:
   # Agregar api/v2/, api/v3/ etc. cuando haya cambios incompatibles
   from rest_framework.versioning import URLPathVersioning
   
2. DOCUMENTACION SWAGGER:
   # Agregar drf-spectacular para auto-generar documentación
   path('schema/', SpectacularAPIView.as_view(), name='schema'),
   path('docs/', SpectacularSwaggerView.as_view(url_name='schema')),

3. AUTENTICACION TOKEN:
   # Agregar endpoint para obtener token
   from rest_framework.authtoken.views import obtain_auth_token
   path('token/', obtain_auth_token),

4. THROTTLING:
   # Limitar rate de requests
   REST_FRAMEWORK = {'DEFAULT_THROTTLE_CLASSES': [...]}

5. PERMISOS GRANULARES:
   # Implementar permisos por rol

6. FULL-TEXT SEARCH ELASTICSEARCH (PRIORITY 3 - ESCALABLE):
   # Migrar del sistema actual (SQLite/TextField) a Elasticsearch para:
   # - Millones de documentos
   # - Búsquedas más rápidas y precisas
   # - Análisis lingüístico avanzado
   # - Faceted search
   # - Autocomplete
   # 
   # Implementación actual: pdfplumber + ProtocoloIndex (SQLite)
   # Ventajas: Simple, sin dependencias externas, desarrollos local
   # Limitaciones: ~10k documentos máximo recomendado
   #
   # Migración: Ver hospitales/pdf_utils.py - mark_for_elasticsearch()
   from elasticsearch import Elasticsearch
   es = Elasticsearch(['localhost:9200'])
   # es.index(index='protocolos', id=protocolo.id, body={...})
"""
