# settings_oci.py - Alternativa para OCI
# Copia esto a tu core/settings.py una vez que tengas OCI configurado

"""
CONFIGURACIÓN PARA CONECTAR A OCI DATABASE

INSTRUCCIONES:
1. Completa los DATOS A REEMPLAZAR más abajo con tu información OCI
2. Reemplaza la sección DATABASES en tu core/settings.py
3. O crea un archivo .env con las variables
4. Ejecuta: python manage.py dbshell
"""

import os
from pathlib import Path
from decouple import config

# ====================================================================
# 🔧 DATOS A REEMPLAZAR CON TU INFORMACIÓN OCI
# ====================================================================

# Estos valores provienen de OCI Console → DB Systems → DB Connection
DB_HOST = config('DB_HOST', default='dev-db-oracle-001.abc123.oraclecloud.com')
# ^ Reemplaza esto con tu hostname real de OCI

DB_PORT = config('DB_PORT', default='1521')
# ^ Generalmente siempre es 1521

DB_SERVICE = config('DB_SERVICE', default='DEVPDB')
# ^ Reemplaza DEVPDB con el nombre de tu PDB (ejemplo: DEVPDB, PRODPDB, etc.)

DB_USER = config('DB_USER', default='sys')
# ^ usuario DBA, generalmente 'sys' o 'system'

DB_PASSWORD = config('DB_PASSWORD', default='Tu_Password_Fuerte_123')
# ^ Reemplaza con el password que pusiste en OCI

DB_SID = config('DB_SID', default='DEVDB')
# ^ Nombre de la BD (SID)

# ====================================================================
# CONFIGURACIÓN DJANGO - MODIFICAR SOLO settings.py
# ====================================================================

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.oracle',
        
        # OPCIÓN A: Usando Easy Connect (más simple - RECOMENDADO)
        'NAME': f'{DB_HOST}:1521/{DB_SERVICE}',
        
        # OPCIÓN B: Usando connection string completo (si Opción A falla)
        # 'NAME': f'(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST={DB_HOST})(PORT=1521))(CONNECT_DATA=(SERVICE_NAME={DB_SERVICE})))',
        
        'USER': DB_USER,
        'PASSWORD': DB_PASSWORD,
        'THREADED': True,
        'USE_RETURNING_INTO': True,  # Optimización Oracle
    }
}

# ====================================================================
# VARIABLES DE ENTORNO ALTERNATIVA (.env file)
# ====================================================================

# Si prefieres usar .env, agrega estas líneas a tu archivo .env:

ENV_TEMPLATE = """
# ============ OCI DATABASE CONFIG ============
DB_HOST=dev-db-oracle-001.abc123.oraclecloud.com
DB_PORT=1521
DB_SERVICE=DEVPDB
DB_USER=sys
DB_PASSWORD=Tu_Password_Fuerte_123
DB_SID=DEVDB

# ============ DJANGO CONFIG ============
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,10.0.1.*
SECRET_KEY=tu-secret-key-aqui
"""

print("📋 TEMPLATE PARA .env:")
print(ENV_TEMPLATE)

# ====================================================================
# VERIFICACIÓN DE CONECTIVIDAD
# ====================================================================

print("\n" + "="*70)
print("✅ INFORMACIÓN DE CONEXIÓN")
print("="*70)
print(f"Host:        {DB_HOST}")
print(f"Port:        {DB_PORT}")
print(f"Service:     {DB_SERVICE}")
print(f"User:        {DB_USER}")
print(f"Password:    {'*' * len(DB_PASSWORD)}")
print("="*70)
print("\n🔗 Connection String (Easy Connect):")
print(f"   {DB_HOST}:1521/{DB_SERVICE}")
print("\n🔗 Connection String (Full):")
print(f"   (DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST={DB_HOST})(PORT=1521))(CONNECT_DATA=(SERVICE_NAME={DB_SERVICE})))")
print("\n⏹️  Copia la sección DATABASES de arriba a tu core/settings.py")
print("   Luego ejecuta: python manage.py dbshell")
print("="*70)
