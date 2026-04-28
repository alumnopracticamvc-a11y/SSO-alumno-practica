import os
from pathlib import Path

# Intentar importar decouple para leer variables de entorno
try:
    from decouple import config
    USE_DECOUPLE = True
except ImportError:
    # Si decouple no está disponible, usar fallback con os.environ
    USE_DECOUPLE = False
    def config(key, default=None, cast=None):
        """Fallback si decouple no está disponible"""
        value = os.environ.get(key, default)
        if value is None:
            return None
        if cast:
            try:
                return cast(value) if cast != bool else value.lower() in ('true', '1', 'yes')
            except:
                return default
        return value

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
# En desarrollo usa la clave por defecto, en producción debe estar en variable de entorno
if os.environ.get('DJANGO_ENV') == 'production':
    SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')
    if not SECRET_KEY:
        raise ValueError("DJANGO_SECRET_KEY debe estar definida en producción")
else:
    SECRET_KEY = config(
        'DJANGO_SECRET_KEY',
        default='django-insecure-¡MATIAS-cámbialo-por-una-clave-larga-y-segura-en-producción-2026!'
    )

# SECURITY WARNING: don't run with debug turned on in production!
# Leer de variable de entorno, por defecto True en desarrollo
DEBUG = config('DEBUG', default=True, cast=bool)

# Hosts permitidos
ALLOWED_HOSTS = config(
    'ALLOWED_HOSTS',
    default='localhost,127.0.0.1,10.8.91.63',
    cast=lambda v: [s.strip() for s in v.split(',')]
)

# Application definition
INSTALLED_APPS = [
    'jazzmin',                      # Debe ir ANTES de 'admin'
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    'rest_framework',               # API REST
    'corsheaders',                  # CORS para integración con PHP/fonendo
    'django_htmx',                  # Para formularios dinámicos sin recargar página
    'import_export',                # Para exportar/importar a Excel (útil para Power BI)
    'django_extensions',
    
    'hospitales.apps.HospitalesConfig',
    'usuarios.apps.UsuariosConfig',
    'reportes.apps.ReportesConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',  # CORS - ANTES de CommonMiddleware
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'django_htmx.middleware.HtmxMiddleware',  # Necesario para HTMX
]

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'


# ==================== DATABASE CONFIGURATION ====================
# Soporta tanto LOCAL (desarrollo) como OCI (producción)

# Detectar si estamos en OCI o en local
DB_HOST = config('DB_HOST', default='localhost')
IS_OCI = 'oraclecloud' in DB_HOST.lower() or DB_HOST != 'localhost'

if IS_OCI:
    # 🌐 CONFIGURACIÓN PARA OCI
    # Usa Easy Connect format (más simple y confiable)
    DB_PORT = config('DB_PORT', default='1521')
    DB_SERVICE = config('DB_SERVICE', default='DEVPDB')
    
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.oracle',
            'NAME': f'{DB_HOST}:{DB_PORT}/{DB_SERVICE}',
            'USER': config('DB_USER', default='sys'),
            'PASSWORD': config('DB_PASSWORD'),
            'THREADED': True,
            'USE_RETURNING_INTO': True,
        }
    }
    print(f"[DJANGO] Conectando a OCI: {DB_HOST}:{DB_PORT}/{DB_SERVICE}")
else:
    # 💻 CONFIGURACIÓN LOCAL (desarrollo)
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.oracle',
            'NAME': '(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST=localhost)(PORT=1521))(CONNECT_DATA=(SERVICE_NAME=FREEPDB1)))',
            'USER': config('DB_USER', default='oracle_admin'),
            'PASSWORD': config('DB_PASSWORD', default='Oracle123'),
            'THREADED': True,
            'USE_RETURNING_INTO': True,
        }
    }
    print(f"[DJANGO] Conectando a LOCAL: localhost:1521/FREEPDB1")

# Internationalization
LANGUAGE_CODE = 'es-cl'
TIME_ZONE = 'America/Santiago'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']   # carpeta para tus archivos estáticos personalizados
STATIC_ROOT = BASE_DIR / 'staticfiles'     # para collectstatic en producción

# Media files (evidencias subidas, fotos, etc.)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ==================== REST FRAMEWORK CONFIGURATION ====================
# PREPARADO PARA INTEGRACION CON FONENDO
# Configuración de API REST para que PHP/JS puedan acceder a datos
# FUTURO: Crear serializers y viewsets en hospitales/
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 100,
    'DEFAULT_FILTER_BACKENDS': [
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
        'rest_framework.renderers.BrowsableAPIRenderer',
    ],
}

# ==================== CORS CONFIGURATION ====================
# PREPARADO PARA INTEGRACION CON FONENDO
# Permite comunicación segura entre Django y aplicación PHP/fonendo
# FUTURO: Actualizar lista de orígenes cuando se conozca URL de fonendo

if DEBUG:
    # Desarrollo: permitir localhost
    CORS_ALLOWED_ORIGINS = [
        "http://localhost",
        "http://localhost:80",
        "http://localhost:3000",
        "http://127.0.0.1",
        "http://127.0.0.1:80",
        "http://127.0.0.1:3000",
    ]
else:
    # Producción: usar variable de entorno
    CORS_ALLOWED_ORIGINS = config(
        'CORS_ALLOWED_ORIGINS',
        cast=lambda v: [s.strip() for s in v.split(',')]
    )
    if not CORS_ALLOWED_ORIGINS:
        raise ValueError("CORS_ALLOWED_ORIGINS must be set in production")

CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
]

# ==================== CONFIGURACIÓN JAZZMIN (admin moderno y bonito) ====================
JAZZMIN_SETTINGS = {
    "site_title": "Acreditación Hospitales O'Higgins",
    "site_header": "Sistema de Acreditación SSO'H",
    "site_brand": "SSO'H 2026",
    "welcome_sign": "Bienvenido al Sistema de Evaluación de Estándares",
    "copyright": "Servicio de Salud O'Higgins",
    "search_model": ["auth.User", "hospitales.Hospital"],
    "topmenu_links": [
        {"name": "Inicio", "url": "admin:index", "permissions": ["auth.view_user"]},
    ],
    "show_sidebar": True,
    "navigation_expanded": True,
    "hide_apps": [],
    "hide_models": [],
    "order_with_respect_to": ["hospitales", "usuarios", "reportes", "auth"],
    "custom_links": {
        "hospitales": [{
            "name": "Dashboard Regional",
            "url": "admin:index",  # después lo cambiamos por vista real
            "icon": "fas fa-chart-line",
            "permissions": ["hospitales.view_hospital"]
        }]
    },
    "icons": {
        "auth": "fas fa-users-cog",
        "auth.user": "fas fa-user",
        "auth.Group": "fas fa-users",
        "hospitales.hospital": "fas fa-hospital",
        "hospitales.ambito": "fas fa-layer-group",
        "hospitales.estandar": "fas fa-check-square",
    },
    "default_ui_tweaks": {
        "sidebar_nav_small_text": False,
        "accent": "accent-primary",
        "navbar": "navbar-dark",
        "no_navbar_border": False,
        "navbar_fixed": True,
        "layout_boxed": False,
        "footer_fixed": False,
        "sidebar_fixed": True,
        "sidebar_collapsed": False,
        "sidebar_nav_small_text": False,
        "sidebar_disable_expand": False,
        "sidebar_nav_child_indent": False,
        "sidebar_nav_compact_style": False,
        "sidebar_nav_legacy_style": False,
        "sidebar_nav_flat_style": True,
        "theme": "darkly",          # puedes probar: darkly, superhero, cyborg, etc.
        "dark_mode_theme": "darkly",
        "button_classes": {
            "primary": "btn-primary",
            "secondary": "btn-secondary",
            "info": "btn-info",
            "warning": "btn-warning",
            "danger": "btn-danger",
            "success": "btn-success"
        }
    }
}

# ==================== CONFIGURACIÓN DE AUTENTICACIÓN ====================
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'lista_hospitales'
LOGOUT_REDIRECT_URL = 'login'

# Configuración de sesiones
SESSION_COOKIE_AGE = 86400  # 24 horas
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

# ==================== CONFIGURACIÓN DE SEGURIDAD ====================
# HTTPS y Cookies seguras (activar en producción)
if not DEBUG:
    SECURE_SSL_REDIRECT = config('SECURE_SSL_REDIRECT', default=False, cast=bool)
    CSRF_COOKIE_SECURE = config('CSRF_COOKIE_SECURE', default=False, cast=bool)
    SESSION_COOKIE_SECURE = config('SESSION_COOKIE_SECURE', default=False, cast=bool)
    
    # HSTS (HTTP Strict Transport Security)
    SECURE_HSTS_SECONDS = config('SECURE_HSTS_SECONDS', default=0, cast=int)
    SECURE_HSTS_INCLUDE_SUBDOMAINS = config('SECURE_HSTS_INCLUDE_SUBDOMAINS', default=False, cast=bool)
    SECURE_HSTS_PRELOAD = config('SECURE_HSTS_PRELOAD', default=False, cast=bool)

# ==================== LOGGING ====================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'WARNING',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'formatter': 'verbose',
        },
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
        'hospitales': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
        },
    },
}

# Crear carpeta de logs si no existe
import os
log_dir = BASE_DIR / 'logs'
if not os.path.exists(log_dir):
    os.makedirs(log_dir)