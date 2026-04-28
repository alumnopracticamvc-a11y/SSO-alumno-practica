# 📘 MANUAL DE INSTALACIÓN
## Sistema de Gestión de Indicadores de Calidad y Seguridad Hospitalaria
**Red de O'Higgins - Acreditación en Salud**

---

## 📋 TABLA DE CONTENIDOS

1. [Requisitos del Sistema](#requisitos-del-sistema)
2. [Arquitectura Técnica](#arquitectura-técnica)
3. [Instalación Local (Desarrollo)](#instalación-local-desarrollo)
4. [Instalación en Servidor (Producción)](#instalación-en-servidor-producción)
5. [Configuración de Base de Datos](#configuración-de-base-de-datos)
6. [Carga de Datos Iniciales](#carga-de-datos-iniciales)
7. [Pruebas Post-Instalación](#pruebas-post-instalación)
8. [Troubleshooting](#troubleshooting)
9. [Seguridad en Producción](#seguridad-en-producción)

---

## 🖥️ REQUISITOS DEL SISTEMA

### Hardware Mínimo
- **CPU:** 2 cores (4 cores recomendado)
- **RAM:** 4 GB (8 GB recomendado)
- **Disco:** 20 GB disponible
- **Red:** Conexión a internet (para descargar dependencias)

### Software Requerido

#### 🐍 Python
- **Versión:** Python 3.8+ (3.10+ recomendado)
- **Verificar instalación:**
  ```bash
  python --version
  ```

#### 🗄️ Base de Datos

**Opción A: Desarrollo (Recomendado para pruebas)**
- SQLite 3.x (incluido en Python)
- No requiere instalación adicional

**Opción B: Producción (Oracle)**
- Oracle Database 19c+ o Oracle Express Edition (XE) 21c
- Cliente Oracle 19c+ instalado en el servidor
- Credenciales DBA disponibles

#### 🌐 Navegador Web
- Chrome, Firefox, Edge o Safari (versión moderna)
- JavaScript habilitado
- Mínimo 1366x768 resolución

#### 📦 Herramientas Adicionales
- Git (para clonar el repositorio)
- pip (gestor de paquetes Python - incluido en Python 3.4+)
- Acceso a línea de comandos (Terminal en Linux/Mac, PowerShell en Windows)

### Sistemas Operativos Soportados
- ✅ Windows 10/11
- ✅ macOS 10.14+
- ✅ Ubuntu 18.04+, Debian 9+
- ✅ CentOS/RHEL 7+

---

## 🏗️ ARQUITECTURA TÉCNICA

### Stack Tecnológico

```
┌─────────────────────────────────────────┐
│         CLIENTE (Front-end)             │
│  HTML5 / CSS3 / JavaScript / Bootstrap  │
└──────────────────┬──────────────────────┘
                   │ HTTP/HTTPS
┌──────────────────▼──────────────────────┐
│    Django 3.2+ (Back-end)               │
│  ├─ Aplicación: hospitales/             │
│  ├─ Aplicación: usuarios/               │
│  ├─ Aplicación: reportes/               │
│  └─ Configuración: core/                │
└──────────────────┬──────────────────────┘
                   │ ORM
┌──────────────────▼──────────────────────┐
│    BASE DE DATOS                        │
│  ├─ Desarrollo: SQLite                  │
│  └─ Producción: Oracle 19c+             │
└─────────────────────────────────────────┘
```

### Aplicaciones Django Principales

| App | Función |
|-----|---------|
| `hospitales` | Modelos de indicadores, evaluaciones, estándares |
| `usuarios` | Gestión de usuarios y perfiles |
| `reportes` | Generación de reportes y dashboards |
| `core` | Configuración central de Django |

### Dependencias Principales

```
Django==3.2.18                    # Framework web
django-jazzmin==3.0.0             # Admin panel mejorado
django-rest-framework==3.14.0     # API REST
django-cors-headers==4.0.0        # CORS para integraciones
django-htmx==1.17.0               # Formularios dinámicos
django-import-export==3.3.1       # Excel export/import
Pillow==10.0.0                    # Procesamiento de imágenes
python-decouple==3.8              # Variables de entorno
cx-Oracle==8.3.0                  # Driver Oracle
pytz==2023.3                      # Zonas horarias
```

---

## 💻 INSTALACIÓN LOCAL (DESARROLLO)

### Paso 1: Clonar el Repositorio

```bash
# Navegar a directorio de trabajo
cd /ruta/de/trabajo

# Clonar repositorio (reemplazar URL)
git clone https://github.com/tu-usuario/servicio_salud_ohiggins.git
cd servicio_salud_ohiggins
```

### Paso 2: Crear Entorno Virtual

**Windows (PowerShell):**
```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
.\venv\Scripts\Activate.ps1
# Si sale error de permisos, ejecutar:
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Linux/Mac (Bash/Zsh):**
```bash
# Crear entorno virtual
python3 -m venv venv

# Activar entorno virtual
source venv/bin/activate
```

✅ **Verificar:** El prompt debe mostrar `(venv)` al inicio de la línea

### Paso 3: Instalar Dependencias

```bash
# Actualizar pip
pip install --upgrade pip

# Instalar dependencias principales
pip install Django==3.2.18
pip install djangorestframework==3.14.0
pip install django-cors-headers==4.0.0
pip install django-jazzmin==3.0.0
pip install django-htmx==1.17.0
pip install django-import-export==3.3.1
pip install django-extensions==3.2.3
pip install Pillow==10.0.0
pip install python-decouple==3.8
pip install pytz==2023.3
pip install faker==40.13.0
pip install factory-boy==3.3.3
```

**Alternativa (archivo requirements.txt):**
Si existe archivo `requirements.txt`:
```bash
pip install -r requirements.txt
```

### Paso 4: Configurar Variables de Entorno

Crear archivo `.env` en la raíz del proyecto:

```bash
# Linux/Mac
cp .env.example .env

# Windows (PowerShell)
Copy-Item .env.example .env
```

**Editar `.env` con los siguientes valores:**

```env
# ============ CONFIGURACIÓN DJANGO ============
DEBUG=True
DJANGO_ENV=development

# ============ SECRET KEY ============
# Generar en: https://djecrety.ir/
DJANGO_SECRET_KEY=tu-clave-secreta-generada-aqui-cambiar-en-produccion

# ============ ALLOWED HOSTS ============
# IPs/hostnames donde corre la aplicación
ALLOWED_HOSTS=localhost,127.0.0.1

# ============ BASE DE DATOS (DESARROLLO) ============
# Para desarrollo se usa SQLite (no necesita configuración adicional)
# El archivo db.sqlite3 se crea automáticamente

# ============ CORS ============
# Permitir solicitudes desde estos orígenes
CORS_ALLOWED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000
```

### Paso 5: Crear Migraciones de Base de Datos

```bash
# Aplicar migraciones de Django
python manage.py migrate

# Crear migraciones de la aplicación (si hay cambios en modelos)
python manage.py makemigrations
python manage.py migrate
```

✅ **Resultado esperado:** 
```
Running migrations:
  Applying admin.0001_initial... OK
  Applying auth.0001_initial... OK
  ...
```

### Paso 6: Crear Usuario Administrador

```bash
# Crear superusuario
python manage.py createsuperuser
```

**Ingresar datos solicitados:**
```
Username: admin
Email address: admin@hospital.cl
Password: 
Password (again):
Superuser created successfully.
```

### Paso 7: Recopilar Archivos Estáticos

```bash
python manage.py collectstatic --noinput
```

### Paso 8: Cargar Datos Iniciales

```bash
# Crear hospitales, ámbitos y estándares
python scripts_creacion_datos_iniciales/crear_datos_iniciales.py

# O restaurar desde backup
python TESTING_Y_SETUP/scripts_restauracion_datos/restaurar_15_hospitales.py
python TESTING_Y_SETUP/scripts_restauracion_datos/restaurar_21_ambitos.py
python TESTING_Y_SETUP/scripts_restauracion_datos/restaurar_106_estandares.py
```

### Paso 9: Ejecutar Servidor de Desarrollo

```bash
# Iniciar servidor Django
python manage.py runserver

# Personalizar puerto (si 8000 está ocupado):
python manage.py runserver 8001
```

✅ **Resultado esperado:**
```
Starting development server at http://127.0.0.1:8000/
Quit the server with CONTROL-C.
```

### Paso 10: Acceder a la Aplicación

1. Abrir navegador web
2. Ir a: `http://localhost:8000/`
3. Admin panel: `http://localhost:8000/admin/` (usuario: admin)

---

## 🚀 INSTALACIÓN EN SERVIDOR (PRODUCCIÓN)

### Requisitos Previos
- Servidor Ubuntu 20.04+ (recomendado)
- Acceso SSH al servidor
- Usuario con permisos sudo
- Oracle 19c+ instalado y accesible
- SSL/TLS certificado (para HTTPS)

### Paso 1: Preparar Servidor

```bash
# Actualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Python y herramientas
sudo apt install -y python3.10 python3-pip python3-venv python3-dev
sudo apt install -y git nginx supervisor

# Instalar dependencias del sistema
sudo apt install -y libssl-dev libffi-dev build-essential
```

### Paso 2: Clonar Repositorio

```bash
# Crear directorio de aplicación
sudo mkdir -p /srv/django-apps
cd /srv/django-apps

# Clonar proyecto
sudo git clone https://github.com/tu-usuario/servicio_salud_ohiggins.git
cd servicio_salud_ohiggins

# Cambiar propietario
sudo chown -R www-data:www-data /srv/django-apps
```

### Paso 3: Crear Entorno Virtual y Instalar Dependencias

```bash
# Como usuario www-data
sudo -u www-data python3 -m venv venv
sudo -u www-data venv/bin/pip install --upgrade pip

# Instalar todas las dependencias
sudo -u www-data venv/bin/pip install Django==3.2.18
sudo -u www-data venv/bin/pip install djangorestframework==3.14.0
sudo -u www-data venv/bin/pip install gunicorn==20.1.0
sudo -u www-data venv/bin/pip install -r requirements.txt
```

### Paso 4: Configurar Variables de Entorno Producción

**Crear `.env` con valores seguros:**

```env
# ============ CONFIGURACIÓN DJANGO ============
DEBUG=False
DJANGO_ENV=production

# ============ SECRET KEY ============
# CAMBIAR A UNA CLAVE LARGA Y SEGURA
DJANGO_SECRET_KEY=genera-una-clave-larga-segura-con-caracteres-aleatorios-minimo-50-caracteres

# ============ ALLOWED HOSTS ============
ALLOWED_HOSTS=tu-dominio.cl,www.tu-dominio.cl,tu-ip-servidor

# ============ BASE DE DATOS ORACLE PRODUCCIÓN ============
DJANGO_ENV=production
DB_HOST=tu-servidor-oracle.cl
DB_PORT=1521
DB_SERVICE=PRODPDB
DB_USER=sys
DB_PASSWORD=tu-password-fuerte-aqui

# ============ SEGURIDAD ============
# Usar HTTPS obligatoriamente
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_BROWSER_XSS_FILTER=True
```

⚠️ **IMPORTANTE:** Cambiar permisos del archivo `.env`:
```bash
sudo chmod 600 /srv/django-apps/servicio_salud_ohiggins/.env
```

### Paso 5: Migrations y Setup de BD

```bash
# Ejecutar migraciones
sudo -u www-data venv/bin/python manage.py migrate

# Crear superusuario
sudo -u www-data venv/bin/python manage.py createsuperuser

# Recopilar archivos estáticos
sudo -u www-data venv/bin/python manage.py collectstatic --noinput
```

### Paso 6: Configurar Gunicorn

**Crear archivo `/etc/systemd/system/gunicorn-salud-ohiggins.service`:**

```ini
[Unit]
Description=Gunicorn application server for Django Salud O'Higgins
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/srv/django-apps/servicio_salud_ohiggins
ExecStart=/srv/django-apps/servicio_salud_ohiggins/venv/bin/gunicorn \
    --workers 4 \
    --worker-class sync \
    --bind unix:/srv/django-apps/servicio_salud_ohiggins/gunicorn.sock \
    --timeout 120 \
    --access-logfile /var/log/django/access.log \
    --error-logfile /var/log/django/error.log \
    core.wsgi:application

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Crear directorio de logs:**
```bash
sudo mkdir -p /var/log/django
sudo chown www-data:www-data /var/log/django
```

**Activar servicio:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable gunicorn-salud-ohiggins
sudo systemctl start gunicorn-salud-ohiggins
```

### Paso 7: Configurar Nginx

**Crear archivo `/etc/nginx/sites-available/salud-ohiggins`:**

```nginx
upstream gunicorn_app {
    server unix:/srv/django-apps/servicio_salud_ohiggins/gunicorn.sock fail_timeout=0;
}

server {
    listen 80;
    listen [::]:80;
    server_name tu-dominio.cl www.tu-dominio.cl;

    # Redirigir HTTP a HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name tu-dominio.cl www.tu-dominio.cl;

    # Certificados SSL
    ssl_certificate /etc/letsencrypt/live/tu-dominio.cl/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/tu-dominio.cl/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Tamaño máximo de carga
    client_max_body_size 20M;

    # Logs
    access_log /var/log/nginx/salud-ohiggins-access.log;
    error_log /var/log/nginx/salud-ohiggins-error.log;

    location /static/ {
        alias /srv/django-apps/servicio_salud_ohiggins/staticfiles/;
        expires 365d;
        add_header Cache-Control "public, immutable";
    }

    location /media/ {
        alias /srv/django-apps/servicio_salud_ohiggins/media/;
        expires 7d;
    }

    location / {
        proxy_pass http://gunicorn_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        proxy_connect_timeout 120;
        proxy_send_timeout 120;
        proxy_read_timeout 120;
    }
}
```

**Activar sitio:**
```bash
sudo ln -s /etc/nginx/sites-available/salud-ohiggins /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Paso 8: Configurar SSL con Let's Encrypt

```bash
# Instalar certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtener certificado (automático)
sudo certbot --nginx -d tu-dominio.cl -d www.tu-dominio.cl

# Auto-renovación
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

---

## 🗄️ CONFIGURACIÓN DE BASE DE DATOS

### Opción 1: SQLite (Desarrollo)

**✅ Ventajas:**
- Sin instalación requerida
- Perfecto para desarrollo/testing
- Rápido de setup

**Configuración en `core/settings.py`:**
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

**Archivo creado automáticamente tras migraciones.**

### Opción 2: Oracle (Producción)

#### 2.1 Instalar Cliente Oracle

**En Ubuntu:**
```bash
sudo apt install -y oracle-instantclient-basic
sudo apt install -y oracle-instantclient-sqlplus

# Configurar variables de entorno
echo "export LD_LIBRARY_PATH=/usr/lib/oracle/21/client64/lib:$LD_LIBRARY_PATH" >> ~/.bashrc
source ~/.bashrc
```

**En Windows:**
1. Descargar Oracle Instant Client desde: https://www.oracle.com/database/technologies/instant-client/downloads.html
2. Extraer en: `C:\instantclient_21_x`
3. Agregar a PATH las variables de entorno

#### 2.2 Instalar Driver cx_Oracle

```bash
pip install cx-Oracle==8.3.0
```

#### 2.3 Verificar Conectividad

```bash
# Probar conexión a Oracle
sqlplus sys/password@hostname:1521/SERVICENAME

# Debe mostrar:
# SQL*Plus: Release ...
# Connected to Oracle Database...
```

#### 2.4 Configuración en Django

**En `.env`:**
```env
DB_HOST=tu-servidor-oracle.com
DB_PORT=1521
DB_SERVICE=PRODPDB
DB_USER=sys
DB_PASSWORD=tu_password_seguro
```

**En `core/settings.py`:**
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.oracle',
        'NAME': f'{DB_HOST}:{DB_PORT}/{DB_SERVICE}',
        'USER': DB_USER,
        'PASSWORD': DB_PASSWORD,
        'THREADED': True,
        'USE_RETURNING_INTO': True,
    }
}
```

#### 2.5 Crear Tablespace (Admin Oracle)

```sql
-- Conectar como SYS
sqlplus sys/password@servidor:1521/SERVICENAME

-- Crear tablespace
CREATE TABLESPACE salud_ohiggins 
DATAFILE 'salud_ohiggins.dbf' 
SIZE 1G 
AUTOEXTEND ON NEXT 100M;

-- Crear usuario Django
CREATE USER django_app 
IDENTIFIED BY "Django@Secure123" 
DEFAULT TABLESPACE salud_ohiggins;

-- Otorgar permisos
GRANT CREATE SESSION TO django_app;
GRANT CREATE TABLE TO django_app;
GRANT CREATE SEQUENCE TO django_app;
GRANT UNLIMITED TABLESPACE TO django_app;
COMMIT;
EXIT;
```

---

## 📥 CARGA DE DATOS INICIALES

### Paso 1: Crear Datos Base

```bash
# Crear hospitales, ámbitos y estándares
python scripts_creacion_datos_iniciales/crear_datos_iniciales.py

# Esperar a que termine (2-3 minutos)
```

**Datos creados:**
- 15 Hospitales (Red O'Higgins)
- 21 Ámbitos de evaluación
- 106 Estándares/Características

### Paso 2: Crear Usuario de Prueba

```bash
# Vía admin panel
1. Ir a http://localhost:8000/admin/
2. Ingresar con admin/password
3. Usuarios → Agregar Usuario
4. Asignar hospital y rol

# O vía shell Django
python manage.py shell
```

**Script Python en shell:**
```python
from django.contrib.auth.models import User
from hospitales.models import Hospital

# Crear usuario
user = User.objects.create_user(
    username='evaluador1',
    email='evaluador@hospital.cl',
    password='Evalua123'
)

# Asignar hospital
hospital = Hospital.objects.first()
# (requiere modelo de relación usuario-hospital)

user.save()
print(f"Usuario creado: {user.username}")
```

### Paso 3: Verificar Carga de Datos

```bash
# En Django shell
python manage.py shell

# Ejecutar:
from hospitales.models import Hospital, Ambito, Estandar
print(f"Hospitales: {Hospital.objects.count()}")
print(f"Ámbitos: {Ambito.objects.count()}")
print(f"Estándares: {Estandar.objects.count()}")
```

**Resultado esperado:**
```
Hospitales: 15
Ámbitos: 21
Estándares: 106
```

---

## ✅ PRUEBAS POST-INSTALACIÓN

### Test 1: Verificar Servidor Django

```bash
python manage.py check
```

**Resultado esperado:** `System check identified no issues (0 silenced).`

### Test 2: Ejecutar Migraciones

```bash
python manage.py migrate --check
```

**Resultado esperado:** `No pending migrations.`

### Test 3: Suite de Tests Completa

```bash
# Fase 1: ID Generation
python TESTING_Y_SETUP/tests_finales/run_fase1_tests.py

# Fase 2: Calculations and Filtering
python TESTING_Y_SETUP/tests_finales/run_fase2_tests.py

# Fase 3: Referential Integrity
python TESTING_Y_SETUP/tests_finales/run_fase3_tests.py

# Fase 4: Performance
python TESTING_Y_SETUP/tests_finales/run_fase4_tests.py

# Fase 5: Stress Testing
python TESTING_Y_SETUP/tests_finales/run_fase5_tests.py
```

**Resultado esperado:** `32/32 tests passed (100%)`

### Test 4: Acceso Web

1. Abrir navegador: `http://localhost:8000/`
2. Verificar que carga el dashboard
3. Admin panel: `http://localhost:8000/admin/`
4. Ingresar con credenciales de superusuario

### Test 5: API REST

```bash
# Obtener lista de hospitales
curl -X GET http://localhost:8000/api/hospitales/

# Resultado esperado: JSON con hospitales
```

---

## 🔧 TROUBLESHOOTING

### Problema 1: "ModuleNotFoundError: No module named 'django'"

**Causa:** Entorno virtual no activado o dependencias no instaladas

**Solución:**
```bash
# Activar entorno virtual
source venv/bin/activate  # Linux/Mac
# o
.\venv\Scripts\Activate.ps1  # Windows

# Reinstalar dependencias
pip install -r requirements.txt
```

### Problema 2: "django.db.utils.OperationalError: no such table"

**Causa:** Migraciones no ejecutadas

**Solución:**
```bash
python manage.py migrate
python manage.py migrate --run-syncdb
```

### Problema 3: "Connection refused" (Oracle)

**Causa:** Cliente Oracle no instalado o BD no accesible

**Solución:**
```bash
# Verificar instalación Oracle Instant Client
ls /usr/lib/oracle/

# Pruebar conexión directa
sqlplus sys/password@hostname:1521/SERVICENAME

# Si falla, contactar administrador de BD
```

### Problema 4: "Permission denied: 'collectstatic'"

**Causa:** Permisos incorrectos en directorio

**Solución:**
```bash
# En producción
sudo chown -R www-data:www-data /srv/django-apps/
sudo chmod -R 755 /srv/django-apps/
```

### Problema 5: Puerto 8000 ya en uso

**Causa:** Otra aplicación usando el puerto

**Solución:**
```bash
# Usar puerto diferente
python manage.py runserver 8001

# O matar proceso en puerto 8000 (Linux/Mac):
lsof -i :8000
kill -9 <PID>
```

### Problema 6: "CSRF token missing" en formularios

**Causa:** CSRF middleware no configurado correctamente

**Solución:**
```python
# En core/settings.py verificar:
MIDDLEWARE = [
    ...
    'django.middleware.csrf.CsrfViewMiddleware',
    ...
]

CSRF_TRUSTED_ORIGINS = ['http://localhost:8000', 'https://tu-dominio.cl']
```

---

## 🔒 SEGURIDAD EN PRODUCCIÓN

### Checklist de Seguridad

- [ ] `DEBUG = False` en `.env` producción
- [ ] `ALLOWED_HOSTS` configurado correctamente
- [ ] `SECRET_KEY` es larga y aleatoria (cambiar de default)
- [ ] SSL/TLS certificado válido (HTTPS)
- [ ] Base de datos con password fuerte
- [ ] Variables sensibles en `.env` (NO en código)
- [ ] Permisos de archivo restrictivos (600 para `.env`)
- [ ] Backup regular de BD (diariamente)
- [ ] Logs monitoreados y archivados
- [ ] Firewall configurado (solo puertos 80, 443)

### Variables de Entorno Críticas

```env
# NUNCA en código fuente
DJANGO_SECRET_KEY=...
DB_PASSWORD=...
DJANGO_SUPERUSER_PASSWORD=...
```

### Monitoreo Recomendado

```bash
# Ver logs de Gunicorn
tail -f /var/log/django/error.log

# Ver logs de Nginx
tail -f /var/log/nginx/salud-ohiggins-error.log

# Monitorear uso de recursos
watch -n 1 'free -h && echo "---" && top -bn1 | head -10'
```

### Backup de Base de Datos

**Script automático (cron diario):**

```bash
# /usr/local/bin/backup-db-salud.sh
#!/bin/bash
DATE=$(date +%Y-%m-%d_%H-%M-%S)
BACKUP_DIR=/srv/backups/salud-ohiggins/
mkdir -p $BACKUP_DIR

# Backup Oracle
expdp sys/$DB_PASSWORD@$DB_SERVICE \
  DIRECTORY=DATA_PUMP_DIR \
  DUMPFILE=salud_$DATE.dmp \
  LOGFILE=salud_$DATE.log

# Comprimir y archivar
gzip $BACKUP_DIR/salud_$DATE.dmp
```

**Agendar en crontab:**
```bash
0 2 * * * /usr/local/bin/backup-db-salud.sh >> /var/log/backup-salud.log 2>&1
```

---

## 📞 SOPORTE Y CONTACTO

Para problemas durante la instalación:

1. **Documentación:** Consultar [INSTRUCTIVO_USO_SISTEMA.md](INSTRUCTIVO_USO_SISTEMA.md)
2. **FAQs:** Ver sección Troubleshooting
3. **Equipo TI:** Contactar administrador del sistema
4. **Logs:** Revisar `/var/log/django/` en servidor

---

## ✨ PASOS SIGUIENTES

Una vez instalado exitosamente:

1. ✅ Cargar datos iniciales (hospitales, ámbitos, estándares)
2. ✅ Crear usuarios administrativos
3. ✅ Configurar backups automáticos
4. ✅ Leer [INSTRUCTIVO_USO_CONSOLIDADO.md](INSTRUCTIVO_USO_CONSOLIDADO.md)
5. ✅ Capacitar a usuarios finales

---

**Versión:** 1.0  
**Fecha:** 28 de Abril, 2026  
**Estado:** ✅ Completado  
**Responsable:** Equipo de TI

*Última actualización: 28/04/2026*
