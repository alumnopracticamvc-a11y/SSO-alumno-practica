# 🏥 ANÁLISIS: MIGRACIÓN OCI + INTEGRACIÓN FONENDO

## 📋 Tabla de Contenidos
1. [Contexto Actual](#contexto-actual)
2. [Integración FONENDO](#integración-fonendo)
3. [Migración a OCI](#migración-a-oci)
4. [Seguridad y Regulatorio](#seguridad-y-regulatorio)
5. [APIs Necesarias](#apis-necesarias)
6. [Configuración OCI](#configuración-oci)
7. [Nuevos Modelos](#nuevos-modelos)
8. [Middleware Requerido](#middleware-requerido)
9. [Prioridades de Implementación](#prioridades-de-implementación)
10. [Regulatorio Chileno](#regulatorio-chileno)

---

## 🔄 Contexto Actual

### Estado del Proyecto
- **Ubicación Actual:** localhost
- **Base de Datos:** Oracle (local)
- **Destino:** OCI (Oracle Cloud Infrastructure)
- **Integración Requerida:** FONENDO (sistema de gestión clínica chileno)

### Qué es FONENDO
FONENDO es el sistema de gestión clínica más utilizado en Chile para:
- Administración de establecimientos de salud
- Gestión de profesionales sanitarios
- Auditoría clínica
- Reportes de acreditación

**Necesitas integración bidireccional:**
- Importar hospitales y usuarios desde FONENDO
- Exportar resultados de acreditación a FONENDO
- Sincronización automática de cambios

---

## 🔗 Integración FONENDO

### Endpoints Requeridos

#### 1. **Handshake/Conexión**
```
POST /api/v1/fonendo/handshake
├─ Validar conexión con FONENDO
├─ Verificar token/credenciales
└─ Response: { "connected": true, "version": "2.0" }
```

#### 2. **Importar Hospitales**
```
POST /api/v1/fonendo/import-establishments
├─ Traer listado de hospitales desde FONENDO
├─ Crear o actualizar en base de datos local
├─ Guardar ID original de FONENDO
├─ Response: { "imported": 15, "updated": 3, "failed": 0 }
```

**Datos a sincronizar:**
- RUT del hospital
- Nombre oficial
- Dirección
- Comuna
- Región
- Tipo de establecimiento (privado, público, etc.)
- Nivel de complejidad

#### 3. **Importar Usuarios/Profesionales**
```
POST /api/v1/fonendo/import-users
├─ Traer profesionales desde FONENDO
├─ Asignar a hospital correcto
├─ Crear usuario con rol apropiado
└─ Response: { "imported": 42, "updated": 8, "failed": 0 }
```

**Datos a sincronizar:**
- RUT del profesional
- Nombre completo
- Especialidad
- Licencia profesional
- Rol (médico, enfermera, admin, etc.)
- Hospital asignado

#### 4. **Exportar Acreditación**
```
POST /api/v1/fonendo/export-accreditation/{hospital_id}
├─ Exportar resultado de acreditación
├─ Enviar a FONENDO automáticamente
├─ Registrar fecha de vigencia
├─ Incluir firma digital
└─ Response: { "status": "success", "fonendo_id": "..." }
```

**Datos a enviar:**
- Estado de acreditación (acreditado, parcial, rechazado)
- Fecha de vigencia
- Certificado digital
- Resumen de evaluación
- Estándares críticos no cumplidos

#### 5. **Webhooks - Cambios desde FONENDO**
```
GET /api/v1/fonendo/events/{event_type}
├─ Hospital fue desactivado en FONENDO
├─ Usuario cambió de especialidad
├─ Cambio en nivel de complejidad
└─ Debe procesar cambios automáticamente
```

#### 6. **Estado de Sincronización**
```
GET /api/v1/fonendo/sync-status
├─ Ver último estado de sincronización
├─ Problemas o errores pendientes
├─ Cantidad de registros sin sincronizar
└─ Response:
   {
     "last_sync": "2026-04-06T10:30:00Z",
     "status": "healthy",
     "pending_exports": 3,
     "errors": []
   }
```

#### 7. **WebSocket - Stream en Tiempo Real** (Opcional pero recomendado)
```
WebSocket /ws/api/v1/fonendo/sync-stream
├─ Notificaciones en tiempo real de sincronización
├─ Seguimiento de procesos largos
├─ Alertas de errores
└─ Ideal para dashboard admin
```

### Autenticación FONENDO

**Opciones:**

1. **OAuth2 (RECOMENDADO)**
   - FONENDO provee credenciales OAuth
   - Token con expiración automática
   - Refresh tokens para renovación

2. **API Token**
   - Token de API Key de FONENDO
   - Válida indefinidamente (menos seguro)
   - Más simple de implementar

3. **Certificados SSL**
   - FONENDO puede requerir certificados del cliente
   - Validación mutua (mTLS)
   - Más seguro, pero más complejo

**Recomendación:** Combinar OAuth2 + Certificados SSL para máxima seguridad

---

## 🏗️ Migración a OCI

### Arquitectura OCI Recomendada

```
┌─────────────────────────────────────────────────┐
│           USUARIOS / INTERNET                    │
└──────────────────┬──────────────────────────────┘
                   │
        ┌──────────▼──────────┐
        │   WAF + DDoS        │ (Web Application Firewall)
        └─────────┬───────────┘
                   │
        ┌──────────▼──────────────────────┐
        │   Load Balancer (443 HTTPS)     │
        └─────────┬───────────────────────┘
                   │
        ┌──────────▼──────────────────────┐
        │  Auto Scaling Group              │
        │  ├─ Compute Instance 1 (Django) │
        │  ├─ Compute Instance 2 (Django) │
        │  └─ Compute Instance 3 (Django) │
        └─────────┬───────────────────────┘
                   │
        ┌──────────┼───────────────────────┐
        │          │                       │
  ┌─────▼────┐ ┌──▼────────┐  ┌─────────┐
  │ Redis    │ │    OCI    │  │  OCI   │
  │ Cache    │ │  Oracle   │  │ Object │
  │          │ │    DB     │  │Storage │
  └──────────┘ └───────────┘  └────────┘
        │          │               │
  (Sessions)  (Datos)          (Archivos)
```

### Componentes OCI Necesarios

#### 1. **Compute (App Server)**
```
- Instance Type: VM.Standard.E4.Flex
- vCPU: 2-4 (según carga)
- Memoria: 8-16 GB RAM
- Storage: 100 GB SSD
- SO: Ubuntu 22.04 LTS o RHEL 8
- Auto-scaling: Min 2, Max 5 instancias
```

#### 2. **Oracle Database Cloud**
```
- Versión: Oracle 19c o 21c
- Edition: Enterprise
- Backup: Automático diario
- Replicación: Backup a otra región
- Encryptación: Automática en reposo
- Monitoring: 24/7
```

#### 3. **Object Storage**
```
- Bucket: acreditacion-protocolos
- Replicación: Multiregión (Chile + USA)
- Lifecycle: Purgar archivos >7 años
- CDN: Activado para descarga rápida
- Encryptación: Automática
```

#### 4. **Redis Cache (Docker en Compute)**
```
- Instancia: Redis 7.0+
- Puerto: 6379 (privado)
- Persistencia: RDB + AOF
- Replicación: Standby para failover
- Memory: 4-8 GB
```

#### 5. **Virtual Cloud Network (VCN)**
```
Subnets:
├─ Public Subnet (Web)
│  ├─ Load Balancer
│  ├─ WAF
│  └─ App Instances
│
└─ Private Subnet (DB)
   └─ Oracle Database (sin acceso internet)

Security Lists:
├─ Ingress: 443 (HTTPS), 80 (HTTP - redirigido a 443)
├─ Egress: Permitir a FONENDO API (IP específica)
└─ Interna: App ↔ DB en puerto 1521
```

#### 6. **Secrets Manager**
```
Guardar de forma segura:
├─ FONENDO API Token
├─ Credenciales BD Oracle
├─ Certificados SSL
├─ Private keys
└─ Credenciales de backup
```

---

## 🔐 Seguridad y Regulatorio

### Seguridad OCI

#### SSL/TLS Obligatorio
```
- Certificado: Let's Encrypt o DigiCert
- Renovación: Automática 30 días antes de expiración
- HSTS: max-age=31536000 (1 año)
- Protocolo: TLS 1.2 mínimo
- Ciphers: Solo los modernos (TLS_ECDHE_*)
```

#### Firewall y Protección
```
- WAF Rules: OWASP Top 10
- DDoS Protection: Automática en load balancer
- Rate Limiting: 100 req/min por IP
- IP Whitelisting: Para FONENDO callers
- VPN: Acceso admin solo por VPN
```

#### Encryptación
```
- En Tránsito: TLS 1.2+ (HTTPS)
- En Reposo: Enc. automática BD + Storage
- Passwords: bcrypt con salt aleatorio
- Tokens: JWT con expiración (1 hora)
- Datos Sensibles: AES-256
```

#### Backup y Disaster Recovery
```
- Frecuencia: Diaria + cada hora
- Retención: 30 días
- Replicación: Otra región OCI
- Test de Restauración: Mensual
- RTO (Recovery Time Objective): < 4 horas
- RPO (Recovery Point Objective): < 1 hora
```

### Cumplimiento Regulatorio Chileno

#### Ley 20.584 (Derechos y Deberes del Paciente)
```
✓ Acceso a información de acreditación pública
✓ Transparencia en calidad de atención
✓ Confidencialidad de datos de pacientes
✓ Derecho a privacidad
```

#### Ley 19.628 (Protección de Datos Personales)
```
✓ Consentimiento para procesar datos
✓ Datos necesarios y proporcionales
✓ Derecho a rectificación
✓ Derecho a eliminación
✓ Retención máxima: 7 años
```

#### Decreto 90 (Acreditación de Establecimientos)
```
✓ Evaluación bienal de características
✓ Cumplimiento de estándares mínimos
✓ Certificación válida por 3 años
✓ Reporte anual a Superintendencia
```

#### Resolución 555/07 (Acreditación Privados)
```
✓ Rol de evaluadores independientes
✓ Resolución formal de acreditación
✓ Publicación de resultados
✓ Sistema de apelaciones
```

#### Requisitos de Auditoría
```
✓ Guardar registros 7+ años
✓ Trazabilidad completa (quién, qué, cuándo)
✓ Imposibilidad de editar (solo anular)
✓ Firma digital de documentos
✓ Log de accesos por usuario
✓ Reportes disponibles para Superintendencia
```

---

## 📡 APIs Necesarias

### APIs Nuevas para FONENDO

#### 1. Sincronización
```python
# POST /api/v1/fonendo/sync/establishments
def sync_establishments_from_fonendo():
    """Sincronizar hospitales desde FONENDO"""
    pass

# POST /api/v1/fonendo/sync/users
def sync_users_from_fonendo():
    """Sincronizar usuarios desde FONENDO"""
    pass

# POST /api/v1/fonendo/sync/export-result/{hospital_id}
def export_accreditation_to_fonendo(hospital_id):
    """Exportar resultado de acreditación a FONENDO"""
    pass

# GET /api/v1/fonendo/sync-status
def get_sync_status():
    """Obtener estado actual de sincronización"""
    pass
```

#### 2. Verificación y Validación
```python
# GET /api/v1/fonendo/verify-connection
def verify_fonendo_connection():
    """Verificar conectividad con FONENDO"""
    pass

# POST /api/v1/fonendo/validate-rut/{rut}
def validate_rut_sii(rut):
    """Validar RUT mediante SII API"""
    pass

# GET /api/v1/fonendo/establishment/{fonendo_id}
def get_establishment_detail(fonendo_id):
    """Obtener detalle de hospital desde FONENDO"""
    pass
```

### APIs para OCI / Escalabilidad

#### 1. Health Check
```python
# GET /api/v1/health
def health_check():
    """
    Para load balancer / monitoring
    Response:
    {
        "status": "healthy",
        "timestamp": "2026-04-06T10:30:00Z",
        "database": "ok",
        "cache": "ok",
        "storage": "ok"
    }
    """
    pass

# GET /api/v1/ready
def readiness_check():
    """¿Está lista para recibir traffic?"""
    pass
```

#### 2. Metrics
```python
# GET /api/v1/metrics (Prometheus format)
def prometheus_metrics():
    """
    Métricas para monitoring
    - CPU usage
    - Memory usage
    - DB connections
    - API requests/s
    - Error rate
    - Evaluaciones pendientes
    """
    pass
```

#### 3. Admin Operations
```python
# POST /api/v1/admin/cache/clear
def clear_cache():
    """Purgar toda la caché"""
    pass

# POST /api/v1/admin/db/backup
def trigger_backup():
    """Trigger backup manual"""
    pass

# GET /api/v1/admin/logs
def fetch_logs(limit=100, level='ERROR'):
    """Obtener logs del sistema"""
    pass
```

---

## ⚙️ Configuración OCI

### Variables de Ambiente Requeridas

```bash
# ENVIRONMENT
ENVIRONMENT=production  # development, staging, production
DEBUG=False

# OCI Database
OCI_DB_ENGINE=oracle
OCI_DB_NAME=ACREDITACION
OCI_DB_USER=admin
OCI_DB_PASSWORD=<from_secrets_manager>
OCI_DB_HOST=acreditacion-db.c9akciq32khx.us-phoenix-1.rds.oci.oraclecloud.com
OCI_DB_PORT=1521

# OCI Object Storage
OCI_STORAGE_BUCKET=acreditacion-protocolos
OCI_STORAGE_NAMESPACE=axxxxxxxxxxx
OCI_STORAGE_REGION=us-phoenix-1

# Redis Cache
REDIS_URL=redis://:password@redis.internal.example.com:6379/0
CACHE_TIMEOUT=3600

# FONENDO Integration
FONENDO_API_URL=https://api.fonendo.cl/v2
FONENDO_API_TOKEN=<from_secrets_manager>
FONENDO_CERT_PATH=/etc/ssl/certs/fonendo-client.crt
FONENDO_KEY_PATH=/etc/ssl/private/fonendo-client.key
FONENDO_SYNC_INTERVAL=3600  # 1 hora

# Security
SECRET_KEY=<very_long_random_string>
ALLOWED_HOSTS=acreditacion.minsal.cl,admin.acreditacion.minsal.cl
CSRF_TRUSTED_ORIGINS=https://acreditacion.minsal.cl
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_HSTS_SECONDS=31536000

# Sentry (Error Tracking)
SENTRY_DSN=https://key@sentry.io/project-id

# Logging
LOG_LEVEL=INFO
LOG_FILE=/var/log/acreditacion/django.log
```

### settings.py Actualizado

```python
# core/settings.py

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# ==================== ENVIRONMENT ====================
ENVIRONMENT = os.getenv('ENVIRONMENT', 'development')
DEBUG = os.getenv('DEBUG', 'False') == 'True'
SECRET_KEY = os.getenv('SECRET_KEY')

if not DEBUG and not SECRET_KEY:
    raise ValueError("SECRET_KEY must be set in production")

# ==================== DATABASE ====================
if ENVIRONMENT == 'production':
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.oracle',
            'NAME': os.getenv('OCI_DB_NAME'),
            'USER': os.getenv('OCI_DB_USER'),
            'PASSWORD': os.getenv('OCI_DB_PASSWORD'),
            'HOST': os.getenv('OCI_DB_HOST'),
            'PORT': int(os.getenv('OCI_DB_PORT', 1521)),
            'OPTIONS': {
                'threaded': True,
                'use_returning_into': True,
            }
        }
    }
else:
    # Desarrollo local
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.oracle',
            'NAME': 'localhost',
            'USER': 'acreditacion',
            'PASSWORD': 'password',
            'HOST': 'localhost',
            'PORT': 1521,
        }
    }

# ==================== STORAGE ====================
if ENVIRONMENT == 'production':
    DEFAULT_FILE_STORAGE = 'storages.backends.oracle_cloud_storage.OracleCloudStorage'
    ORACLE_CLOUD_STORAGE_BUCKET_NAME = os.getenv('OCI_STORAGE_BUCKET')
    ORACLE_CLOUD_STORAGE_NAMESPACE = os.getenv('OCI_STORAGE_NAMESPACE')
    ORACLE_CLOUD_STORAGE_ENDPOINT_URL = f"https://{os.getenv('OCI_STORAGE_NAMESPACE')}.compat.objectstorage.{os.getenv('OCI_STORAGE_REGION')}.oraclecloud.com"

# ==================== CACHE ====================
if ENVIRONMENT == 'production':
    CACHES = {
        'default': {
            'BACKEND': 'django_redis.cache.RedisCache',
            'LOCATION': os.getenv('REDIS_URL'),
            'OPTIONS': {
                'CLIENT_CLASS': 'django_redis.client.DefaultClient',
                'CONNECTION_POOL_KWARGS': {
                    'max_connections': 50,
                    'retry_on_timeout': True
                },
                'SOCKET_CONNECT_TIMEOUT': 5,
                'SOCKET_TIMEOUT': 5,
            }
        }
    }
else:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        }
    }

# ==================== SECURITY ====================
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost').split(',')
SECURE_SSL_REDIRECT = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_HSTS_SECONDS = 31536000 if not DEBUG else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = not DEBUG
SECURE_HSTS_PRELOAD = not DEBUG

# ==================== FONENDO ====================
FONENDO_API_URL = os.getenv('FONENDO_API_URL')
FONENDO_API_TOKEN = os.getenv('FONENDO_API_TOKEN')
FONENDO_SYNC_INTERVAL = int(os.getenv('FONENDO_SYNC_INTERVAL', 3600))
FONENDO_CERT_PATH = os.getenv('FONENDO_CERT_PATH')
FONENDO_KEY_PATH = os.getenv('FONENDO_KEY_PATH')

# ==================== LOGGING ====================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{levelname}] {asctime} - {name} - {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': os.getenv('LOG_LEVEL', 'INFO'),
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/var/log/acreditacion/django.log',
            'maxBytes': 1024 * 1024 * 100,  # 100 MB
            'backupCount': 10,
            'formatter': 'verbose',
        },
        'console': {
            'level': os.getenv('LOG_LEVEL', 'INFO'),
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': os.getenv('LOG_LEVEL', 'INFO'),
    },
}
```

---

## 📊 Nuevos Modelos

### FonendoSyncLog

```python
# hospitales/models.py

class FonendoSyncLog(models.Model):
    """
    Registro de sincronizaciones con FONENDO
    Requerido para auditoría (mantener 7+ años)
    """
    
    SYNC_TYPES = [
        ('import_establishments', 'Importar Hospitales'),
        ('import_users', 'Importar Usuarios'),
        ('export_accreditation', 'Exportar Acreditación'),
        ('import_protocols', 'Importar Protocolos'),
        ('webhook_received', 'Webhook Recibido'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('in_progress', 'En Progreso'),
        ('success', 'Éxito'),
        ('failed', 'Error'),
        ('partially_failed', 'Parcialmente Fallido'),
    ]
    
    sync_type = models.CharField(
        max_length=50, 
        choices=SYNC_TYPES,
        verbose_name="Tipo de Sincronización"
    )
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name="Estado"
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha/Hora"
    )
    records_processed = models.IntegerField(
        default=0,
        verbose_name="Registros Procesados"
    )
    records_failed = models.IntegerField(
        default=0,
        verbose_name="Registros Fallidos"
    )
    error_message = models.TextField(
        blank=True,
        verbose_name="Mensaje de Error"
    )
    fonendo_request = models.JSONField(
        blank=True,
        null=True,
        verbose_name="Request a FONENDO"
    )
    fonendo_response = models.JSONField(
        blank=True,
        null=True,
        verbose_name="Response de FONENDO"
    )
    executed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Ejecutado Por"
    )
    notes = models.TextField(
        blank=True,
        verbose_name="Notas"
    )
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Sincronización FONENDO'
        verbose_name_plural = 'Sincronizaciones FONENDO'
        indexes = [
            models.Index(fields=['-timestamp']),
            models.Index(fields=['status', '-timestamp']),
            models.Index(fields=['sync_type', '-timestamp']),
        ]
    
    def __str__(self):
        return f"{self.get_sync_type_display()} - {self.get_status_display()} ({self.timestamp})"


class FonendoMapping(models.Model):
    """
    Mapeo de IDs entre sistema local y FONENDO
    Requerido para sincronización bidireccional
    """
    
    ENTITY_TYPES = [
        ('hospital', 'Hospital'),
        ('user', 'Usuario'),
        ('accreditation', 'Acreditación'),
    ]
    
    entity_type = models.CharField(
        max_length=20,
        choices=ENTITY_TYPES,
        verbose_name="Tipo de Entidad"
    )
    local_id = models.CharField(
        max_length=100,
        verbose_name="ID Local"
    )
    fonendo_id = models.CharField(
        max_length=100,
        verbose_name="ID FONENDO"
    )
    local_object_id = models.PositiveIntegerField(
        verbose_name="ID del Objeto Local"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Creado"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Actualizado"
    )
    
    class Meta:
        unique_together = [
            ['entity_type', 'local_id'],
            ['entity_type', 'fonedo_id'],
        ]
        verbose_name = 'Mapeo FONENDO'
        verbose_name_plural = 'Mapeos FONENDO'
    
    def __str__(self):
        return f"{self.get_entity_type_display()}: {self.local_id} ↔ {self.fonendo_id}"
```

---

## 🔌 Middleware Requerido

### OCI Headers Middleware

```python
# hospitales/middleware.py (AGREGAR)

import logging
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)


class OciHeadersMiddleware(MiddlewareMixin):
    """
    Middleware para manejar headers de OCI Load Balancer
    - Extrae IP real del cliente (no del LB)
    - Verifica protocolo original (HTTP→HTTPS)
    """
    
    def process_request(self, request):
        """Procesar headers del load balancer OCI"""
        
        # Obtener IP real desde header X-Forwarded-For
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            # Formato: CLIENT_IP, PROXY_IP, ...
            request.client_ip = x_forwarded_for.split(',')[0].strip()
        else:
            request.client_ip = request.META.get('REMOTE_ADDR')
        
        # Verificar proto original (OCI LB añade X-Forwarded-Proto)
        x_forwarded_proto = request.META.get('HTTP_X_FORWARDED_PROTO', 'https')
        request.is_secure_proto = (x_forwarded_proto == 'https')
        
        return None


class FonendoAuthenticationMiddleware(MiddlewareMixin):
    """
    Middleware para autenticar webhooks de FONENDO
    Valida token en Header Authorization
    """
    
    def process_request(self, request):
        """Validar autenticación FONENDO"""
        
        # Solo aplicar a endpoints FONENDO
        if not request.path.startswith('/api/v1/fonendo/'):
            return None
        
        # Webhook de FONENDO debe tener autorización
        if request.path.startswith('/api/v1/fonendo/webhooks/'):
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            
            if not auth_header.startswith('Bearer '):
                logger.warning(f"Webhook FONENDO sin Authorization válida desde {request.client_ip}")
                return JsonResponse({'error': 'Unauthorized'}, status=401)
            
            token = auth_header.replace('Bearer ', '')
            
            # Validar token con FONENDO (verificar firma)
            if not self._validate_fonendo_token(token):
                logger.warning(f"Token FONENDO inválido desde {request.client_ip}")
                return JsonResponse({'error': 'Invalid token'}, status=401)
        
        return None
    
    def _validate_fonendo_token(self, token):
        """Validar token JWT de FONENDO"""
        import jwt
        from django.conf import settings
        
        try:
            # FONENDO proporciona secret público para validar
            decoded = jwt.decode(
                token,
                settings.FONENDO_PUBLIC_KEY,
                algorithms=['RS256']
            )
            
            # Verificar issuer
            if decoded.get('iss') != 'fonendo':
                return False
            
            # Verificar expiración
            import time
            if decoded.get('exp', 0) < time.time():
                return False
            
            return True
        except Exception as e:
            logger.error(f"Error validando token FONENDO: {str(e)}")
            return False


class RateLimitMiddleware(MiddlewareMixin):
    """
    Rate limiting por IP
    Protección contra brute force
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        self.rate_limit = {}  # {ip: [(timestamp, request_count)]}
        super().__init__(get_response)
    
    def process_request(self, request):
        """Aplicar rate limiting"""
        from django.core.cache import cache
        from django.utils import timezone
        import time
        
        client_ip = getattr(request, 'client_ip', request.META.get('REMOTE_ADDR'))
        
        # Rate limit: 100 requests por minuto por IP
        cache_key = f"rate_limit:{client_ip}"
        requests_in_minute = cache.get(cache_key, 0)
        
        if requests_in_minute >= 100:
            logger.warning(f"Rate limit excedido para {client_ip}")
            return JsonResponse(
                {'error': 'Rate limit exceeded'},
                status=429
            )
        
        # Incrementar contador
        cache.set(cache_key, requests_in_minute + 1, 60)  # Expira en 60 segundos
        
        return None
```

---

## 📅 Prioridades de Implementación

### FASE 0: PREPARACIÓN (Semana 1)

**Objetivo:** Preparar tecnología para OCI

- [ ] Configurar variables de ambiente por etapa (DEV/STAGING/PROD)
- [ ] Actualizar settings.py con configuración OCI
- [ ] Crear Secrets Manager en OCI para credenciales
- [ ] Documentar architecture diagram para OCI
- [ ] Preparar VCN, subnets y security groups
- [ ] Configurar Load Balancer en OCI
- [ ] Crear instancia de test en OCI

**Estimación:** 40 horas

### FASE 1: INTEGRACIÓN FONENDO (Semanas 2-3)

**Objetivo:** Conectar con FONENDO exitosamente

- [ ] Endpoint de handshake con FONENDO
- [ ] Sincronización de hospitales desde FONENDO
- [ ] Sincronización de usuarios desde FONENDO  
- [ ] Exportación de acreditaciones a FONENDO
- [ ] FonendoSyncLog model y migrations
- [ ] FonendoMapping model para ID matching
- [ ] Webhook receiver para eventos FONENDO
- [ ] Tests de integración FONENDO

**Estimación:** 80 horas

### FASE 2: COMPLIANCE Y SEGURIDAD (Semanas 4-5)

**Objetivo:** Cumplir requisitos chilenos

- [ ] Implementar auditoría 7+ años
- [ ] Validación RUT mediante SII
- [ ] Firma digital de documentos
- [ ] MFA (autenticación multi-factor)
- [ ] SSO con FONENDO (OAuth2)
- [ ] Encryptación end-to-end
- [ ] Certificados SSL/TLS
- [ ] HSTS headers

**Estimación:** 60 horas

### FASE 3: ESCALABILIDAD OCI (Semanas 6-8)

**Objetivo:** Sistema listo para producción

- [ ] Cache Redis implementado
- [ ] Configurar Object Storage
- [ ] Auto-scaling basado en métricas
- [ ] Failover y redundancia
- [ ] Backup automático
- [ ] Disaster recovery plan
- [ ] Monitoring (Prometheus + Grafana)
- [ ] Alertas 24/7

**Estimación:** 100 horas

### FASE 4: VALIDACIONES DE NEGOCIO (Semanas 9-10)

**Objetivo:** Lógica de evaluación correcta

- [ ] Estados de evaluación mejorados
- [ ] Validaciones de workflow
- [ ] Notificaciones automáticas
- [ ] Workflow de aprobación multi-nivel
- [ ] Historial de cambios mejorado

**Estimación:** 60 horas

### FASE 5: OPTIMIZACIONES (Semana 11+)

**Objetivo:** Performancia y UX

- [ ] Búsqueda full-text en PDFs
- [ ] Reportes avanzados
- [ ] Analytics predictivo
- [ ] Dashboard mejorado
- [ ] Documentación Swagger

**Estimación:** 80 horas

---

## 🇨🇱 Regulatorio Chileno

### Leyes Aplicables

#### **Ley 20.584** - Derechos y Deberes del Paciente
- ✅ Derecho a conocer estado de acreditación
- ✅ Transparencia en calidad
- ✅ Acceso a información pública

**Implicación para Sistema:**
- Datos de acreditación públicos en FONENDO
- Reportes de cumplimiento disponibles
- Sin ocultamiento de resultados

#### **Ley 19.628** - Protección de Datos Personales
- ✅ Datos procesados solo con consentimiento
- ✅ Datos necesarios y proporcionales
- ✅ Derecho a rectificación
- ✅ Retención máxima: 7 años

**Implicación para Sistema:**
- Guardar auditoría mínimo 7 años
- Permitir lectura de datos
- Permitir eliminación de datos antiguos (después de 7 años)

#### **Decreto 90** - Acreditación de Establecimientos
- ✅ Evaluación de características bienal
- ✅ Cumplimiento de mínimos
- ✅ Certificación válida 3 años
- ✅ Reporte anual Superintendencia

**Implicación para Sistema:**
- Mantener ciclos de 2 años
- Permitir certif. con vigencia de 3 años
- Generar reportes para Superintendencia

#### **Resolución 555/07** - Acreditación Privados
- ✅ Evaluadores independientes designados
- ✅ Resolución formal de acreditación
- ✅ Publicación de resultados
- ✅ Sistema de apelaciones

**Implicación para Sistema:**
- Workflow con aprobadores
- Resoluciones oficiales firmadas
- Publicación de resultados
- Proceso de apelación

### Requisitos Técnicos de Auditoría

```
DATO MÍNIMO A REGISTRAR POR EVALUACIÓN:
├─ Quién creó
├─ Quién editó (cada cambio)
├─ Quién aprobó
├─ Timestamp exacto de cada acción
├─ IP de origen
├─ Estado anterior y nuevo
└─ Motivo/comentario del cambio

RETENCIÓN MÍNIMA:
├─ Evaluaciones: 7 años
├─ Auditoría de accesos: 7 años
├─ Cambios de datos: 7 años
├─ Logs de sistema: 1 año (mínimo)
└─ Backups: 30 días histórico

IMPOSIBILIDAD:
├─ Editar evaluaciones antiguas (solo anular)
├─ Borrar registros de auditoría
├─ Cambiar timestamps
└─ Perder trazabilidad
```

### Firma Digital

**Requerimiento:** Acreditaciones deben estar firmadas digitalmente

```
IMPLEMENTACIÓN:
├─ Certificado: DigiCert o AC Autorizada (IPS Chile)
├─ Algoritmo: RSA 2048 o superior
├─ Timestamp: Servicio de sellado de tiempo
├─ Formato: PDF firmado
└─ Validación: Verificable por terceros

RECOMENDACIÓN:
├─ Usar servicio de firma en la nube (no local)
├─ CloudSign o similar
├─ Automatizar firma al aprobar
└─ Mantener certificado actualizado
```

---

## 📝 Resumen Ejecutivo

### ¿Qué necesitas ahora?

**ORDEN DE PRIORIDAD:**

1. **🔴 CRÍTICO (Semana 1)**
   - Configurar OCI infrastructure
   - Preparar variables de ambiente
   - Configurar Secrets Manager

2. **🔴 CRÍTICO (Semanas 2-3)**
   - Endpoints FONENDO
   - Sincronización bidireccional
   - Modelos FonendoSyncLog

3. **🟠 IMPORTANTE (Semanas 4-5)**
   - Compliance chileno
   - Auditoría 7 años
   - MFA + Firma digital

4. **🟡 IMPORTANTE (Semanas 6-10)**
   - Escalabilidad
   - Cache, backup, monitoring
   - Tests completos

5. **🟢 DESEABLE (Semana 11+)**
   - Analytics, reportes
   - Swagger documentation
   - Optimizaciones

### Recursos Necesarios

```
EQUIPO:
├─ 1x Django Developer (fulltime)
├─ 1x DevOps/Infra (part-time, 50%)
├─ 1x QA Tester (part-time, 50%)
└─ 1x Security Review (part-time, 20%)

EXTERNA:
├─ Contacto FONENDO (API docs)
├─ Oracle Cloud Support
├─ SII API (validación RUT)
└─ Firma Digital Provider

COSTO ESTIMADO OCI:
├─ Compute: $200-400/mes
├─ Database: $300-500/mes
├─ Storage: $50-100/mes
├─ Bandwidth: $50-150/mes
└─ TOTAL: ~$600-1150/mes
```

### Timeline Realista

```
Fase 0: 1 semana  (Setup OCI)
Fase 1: 2 semanas (FONENDO integration)
Fase 2: 2 semanas (Security/Compliance)
Fase 3: 3 semanas (Scalability)
Fase 4: 2 semanas (Business logic)
Fase 5: 2 semanas (Polish)
─────────────────
TOTAL: 12 semanas (~3 meses)

Con equipo full-time: Inicio Junio, Producción Agosto 2026
```

---

## 📞 Próximos Pasos

1. **Validar con FONENDO:**
   - Obtener credenciales API
   - Documentación de endpoints
   - Testing sandbox

2. **Preparar OCI:**
   - Crear cuenta
   - Configurar VCN
   - Provisionar instancias

3. **Auditoría de Seguridad:**
   - Revisar compliance
   - Pentest
   - Certificación

4. **Capacitación:**
   - Equipo técnico
   - Administrators
   - Evaluadores

---

**Documento generado:** 2026-04-06
**Versión:** 1.0
**Siguiente revisión:** 2026-04-13
