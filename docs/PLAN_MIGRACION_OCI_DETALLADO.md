# 📋 PLAN DETALLADO: MIGRACIÓN DE BD A OCI

**Fecha de Análisis:** 9 Abril 2026  
**Estado:** ⏳ ANÁLISIS - Pendiente aprobación para implementación  
**Responsable:** GitHub Copilot Analysis

---

## 📊 ESTADO ACTUAL DE LA BD

### 1. **BD Actual**
```
Motor Actual:    Oracle XE/Developer (FREEPDB1) en localhost:1521
Motor Destino:   Oracle 19c/21c en OCI (producción)

Datos en la BD:       
├─ Hospitales (modelo: Hospital)
├─ Ámbitos de acreditación (modelo: Ambito)
├─ Estándares de evaluación (modelo: Estandar)
├─ Evaluaciones (modelo: Evaluacion)
├─ Protocolos (modelo: Protocolo)
├─ Indicadores (modelo: Indicador)
├─ Usuarios (Django auth + PerfilUsuario)
└─ Logs de auditoría (modelo: AuditLog)

Configuración Actual (settings.py):
├─ ENGINE: django.db.backends.oracle ✓
├─ HOST: localhost (CAMBIAR A: db.internal en OCI)
├─ PORT: 1521
├─ SERVICE_NAME: FREEPDB1
├─ Tamaño aprox: < 500 MB
└─ Usuarios simultáneos: Bajo (< 100)

✅ YA ESTÁ EN ORACLE, solo cambiar HOST
```

### 2. **Características Especiales**
- ✅ Usa `OracleJSONField` (preparado para Oracle)
- ✅ Soporta múltiples hospitales
- ✅ Sistema de auditoría integrado
- ✅ Generación de reportes PDF complejos
- ⚠️ Sin replicación actual
- ⚠️ Sin alta disponibilidad

---

## 🎯 PLAN DE MIGRACIÓN - 4 FASES

### **FASE 1: PREPARACIÓN (Semana 1)**

#### 1.1 Crear Cuenta OCI Gratuita
```
Paso 1: Ir a https://www.oracle.com/es/cloud/free-tier/
Paso 2: Registrarse con email corporativo
Paso 3: Verificar identidad
Paso 4: Recibir $300 USD crédito gratuito (válido 30 días)

Beneficios Always Free (indefinido):
├─ 2x Compute VM.Standard.E2.1.Micro (1 vCPU, 1 GB RAM)
├─ 200 GB Almacenamiento de bloque
├─ 10 GB Object Storage
├─ Oracle Database 21c Express (21 GB max)
├─ Hasta 5 GB en Autonomous Database
└─ Traffic de datos gratuito (1 TB/mes)

⚠️ Importante: El plan gratuito tiene limitaciones. Para
producción se requiere plan de pago.
```

#### 1.2 Recopilar Requisitos Técnicos
```
□ IP estática de FONENDO (para firewall)
□ Certificados SSL (o usar Let's Encrypt)
□ Credenciales FONENDO API
□ Credenciales de admin para FONENDO
□ Políticas de retención de datos (requisito regulatorio)
□ Horario de mantenimiento permitido
```

#### 1.3 Preparar Datos Locales
```
Tareas:
□ Backup completo: db.sqlite3 → backup_pre_migracion.sql
□ Exportar usuarios actuales (Excel)
□ Exportar hospitales y configuración
□ Validar integridad de datos
□ Identificar datos "sucios" o incompletos
□ Crear mapping de usuarios → hospitales
```

---

### **FASE 2: SETUP OCI (Semana 2)**

#### 2.1 Crear Infraestructura OCI
```
Recursos a crear (en orden):

1. VIRTUAL CLOUD NETWORK (VCN)
   ├─ CIDR: 10.0.0.0/16
   ├─ Subnets:
   │  ├─ Public (10.0.1.0/24) - App + Load Balancer
   │  └─ Private (10.0.2.0/24) - BD Oracle
   └─ Internet Gateway conectado

2. ORACLE DATABASE CLOUD (OCI DB System)
   ├─ Versión: 21c Enterprise
   ├─ Node Count: 2 (High Availability)
   ├─ CPU: 2 vCPU (starter)
   ├─ RAM: 15 GB
   ├─ Storage: 200 GB SSD
   ├─ VCN: Conectada a Private Subnet
   ├─ Backup: Automático diario
   └─ Encryption: On (automático)

3. LOAD BALANCER
   ├─ Tipo: Network Load Balancer
   ├─ Listener: 443 (HTTPS)
   ├─ Backend Pool: App Instances
   ├─ Health Check: /health/ (cada 10s)
   └─ SSL Cert: Let's Encrypt

4. COMPUTE INSTANCES
   ├─ Cantidad: 2 (mínimo para HA)
   ├─ Tipo: VM.Standard.E4.Flex
   ├─ OS: Ubuntu 22.04 LTS
   ├─ vCPU: 2
   ├─ RAM: 8 GB
   ├─ Storage: 100 GB
   ├─ VCN: Public Subnet + Security Group
   └─ Autoscaling: 2-4 instances (CPU > 70%)

5. OBJECT STORAGE
   ├─ Bucket: acreditacion-reportes
   ├─ Storage Tier: Standard
   ├─ Multiregion: Chile
   ├─ Lifecycle Policy: 7 años luego purgar
   └─ CDN: Enabled

6. SECRETS MANAGER
   ├─ FONENDO_API_KEY
   ├─ DB_PASSWORD
   ├─ DJANGO_SECRET_KEY
   ├─ SSL_CERT_PRIVATE_KEY
   └─ EXCEL_CREDENTIALS (si aplica)
```

#### 2.2 Configurar Red y Seguridad
```
Security List - Ingress:
├─ 443 (HTTPS) - De cualquier lugar (0.0.0.0/0)
├─ 80 (HTTP) - De cualquier lugar, redirigir a 443
└─ 22 (SSH) - Solo de VPN corporativa (/32)

Security List - Egress:
├─ 1521 - A Private Subnet (Oracle DB)
├─ 443 - A internet (para FONENDO API)
├─ 53 - DNS (8.8.8.8, 1.1.1.1)
└─ Negar todo lo demás

VPN Corporativa:
├─ Crear VPN para admin access
├─ IP whitelist en bastion host
└─ MFA obligatorio
```

---

### **FASE 3: MIGRACIÓN DE DATOS (Semana 3) - MUCHO MÁS SIMPLE**

#### 3.1 Oracle-to-Oracle Migration
```
✅ VENTAJA: Es mucho más simple que SQLite→Oracle
   Porque ambas son Oracle Database

OPCIÓN A: Oracle Data Pump (RECOMENDADO - 3 horas)
═════════════════════════════════════════════════
En tu servidor local:

Paso 1: Exportar TODA la BD con Data Pump
  $ expdp oracle_admin/Oracle123@FREEPDB1 FULL=Y \
      DUMPFILE=expdp_full.dmp \
      LOGFILE=expdp_full.log \
      DIRECTORY=dp_dir

Paso 2: Subir archivo .dmp a OCI Object Storage
  $ oci os object put \
      -bn acreditacion-backups \
      -on expdp_full.dmp \
      --file expdp_full.dmp

Paso 3: Descargar en OCI (compute instance)
  $ oci os object get \
      -bn acreditacion-backups \
      -on expdp_full.dmp \
      --file expdp_full.dmp

Paso 4: Importar en OCI con Data Pump
  $ impdp admin/PASSWORD@OCI_DB FULL=Y \
      DUMPFILE=expdp_full.dmp \
      LOGFILE=expdp_full.log \
      DIRECTORY=dp_dir

✓ ¡Listo! Toda la BD en OCI en 3 horas


OPCIÓN B: Oracle GoldenGate (RECOMENDADO si hay downtime=0)
═════════════════════════════════════════════════════════════
├─ Setup replicación en tiempo real
├─ Sin paro de servicio
├─ Los datos se transfieren mientras la app sigue corriendo
├─ Más complejo, ~2 días setup
└─ Ideal para producción alta criticidad


OPCIÓN C: Backup/Restore Manual (MÁS ANTIGUO)
═════════════════════════════════════════════
  $ rman target oracle_admin/Oracle123@FREEPDB1
  RMAN> BACKUP DATABASE PLUS ARCHIVELOG;
  RMAN> BACKUP AS BACKUPSET ALL ARCHIVELOG;
  
  (Luego transferir archivos RMAN a OCI)
  
  ⚠️ NO RECOMENDADO - Es lento y propenso a errores
```

#### 3.2 Validar Integridad Post-Migración
```
Luego de importar en OCI:

Paso 1: Contar registros
  Local:  SELECT COUNT(*) FROM hospitales_hospital;
  OCI:    SELECT COUNT(*) FROM hospitales_hospital;
  → Deben ser IGUALES

Paso 2: Verificar tablespaces
  SELECT tablespace_name FROM user_tablespaces;

Paso 3: Verificar secuencias (para IDs)
  SELECT sequence_name FROM user_sequences;

Paso 4: Test Django migrations
  $ python manage.py migrate --database=oracle
  
  Debe mostrar: "No migrations to apply"
  (porque ya trae los datos)
```

#### 3.3 ZeroDowntime Switch (Cambiar settings.py)
```
Cuando validaste que todo está en OCI:

Archivo: core/settings.py

ANTES (localhost):
    'NAME': '(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST=localhost)(PORT=1521))(CONNECT_DATA=(SERVICE_NAME=FREEPDB1)))',

DESPUÉS (OCI):
    'NAME': '(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST=db.internal)(PORT=1521))(CONNECT_DATA=(SERVICE_NAME=ORCL)))',
    
También actualizar credenciales si cambiaron:
    'USER': config('DB_USER', default='admin_oci'),
    'PASSWORD': config('DB_PASSWORD'),  # Desde OCI Secrets Manager
```


---

### **FASE 4: DEPLOYMENT Y TESTING (Semana 4)**

#### 4.1 Deployment de App Django
```
En cada Compute Instance:

1. Instalar dependencias:
   $ sudo apt update && sudo apt install -y python3 python3-pip python3-venv

2. Clonar repositorio:
   $ cd /opt
   $ git clone https://repo/servicio_salud_ohiggins

3. Setup virtual environment:
   $ python3 -m venv venv
   $ source venv/bin/activate

4. Instalar requerimientos:
   $ pip install -r requirements.txt

5. Configurar variables de entorno:
   /opt/.env :
   ├─ DEBUG=False
   ├─ ALLOWED_HOSTS=*.oraclecloud.com
   ├─ DATABASE_URL=oracle://user:pass@db.internal:1521/PROD
   ├─ FONENDO_API_KEY=(desde Secrets Manager)
   ├─ REDIS_URL=redis://cache.internal:6379
   ├─ SECRET_KEY=(desde Secrets Manager)
   └─ AWS_STORAGE_BUCKET_NAME=acreditacion-reportes

6. Ejecutar migraciones:
   $ python manage.py migrate --database=oracle

7. Crear superuser:
   $ python manage.py createsuperuser

8. Recolectar archivos estáticos:
   $ python manage.py collectstatic --noinput

9. Iniciar con Gunicorn:
   $ gunicorn --workers=4 --bind=0.0.0.0:8000 core.wsgi:application
```

#### 4.2 Configurar Nginx en Load Balancer
```
/etc/nginx/sites-available/default :

upstream app_servers {
    server app1.internal:8000;
    server app2.internal:8000;
    # Health check automático
}

server {
    listen 443 ssl http2;
    server_name tu-dominio.com;
    
    ssl_certificate /etc/letsencrypt/live/tu-dominio/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/tu-dominio/privkey.pem;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains";
    add_header X-Frame-Options "SAMEORIGIN";
    add_header X-Content-Type-Options "nosniff";
    add_header X-XSS-Protection "1; mode=block";
    
    location / {
        proxy_pass http://app_servers;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}

server {
    listen 80;
    server_name tu-dominio.com;
    return 301 https://$server_name$request_uri;
}
```

#### 4.3 Testing en OCI
```
Tests obligatorios:

☑️ SMOKE TESTS (5-10 min)
   └─ App arranca correctamente
   └─ DB conecta sin errores
   └─ Login funciona
   └─ Página principal carga

☑️ FUNCTIONALITY TESTS (1 hora)
   └─ Crear nuevo hospital
   └─ Crear evaluación
   └─ Generar reporte PDF
   └─ Descargar archivo
   └─ Listar indicadores

☑️ LOAD TESTS (30 min)
   └─ 50 usuarios simultáneos ✓
   └─ 100 usuarios simultáneos ✓
   └─ Medir response time promedio
   └─ Verificar auto-scaling

☑️ SECURITY TESTS (1 hora)
   └─ HTTPS/TLS funciona ✓
   └─ SQL Injection protegido ✓
   └─ CSRF tokens activos ✓
   └─ Rate limiting activo ✓

☑️ INTEGRATION TESTS (2-4 horas)
   └─ FONENDO handshake
   └─ Importar hospitales desde FONENDO
   └─ Importar usuarios desde FONENDO
   └─ Exportar acreditación a FONENDO
   └─ Webhooks funcionan
```

---

## 💰 COSTOS ESTIMADOS OCI

### Tier Gratuito (30 días)
```
Recursos:      $300 USD crédito iniciales
├─ 2 VM.E2.Micro  = $ 0 (Always Free)
├─ 200 GB bloque  = $ 0 (Always Free)
├─ 10 GB storage  = $ 0 (Always Free)
└─ DB 21c exp     = $ 0 (Always Free)

TOTAL 30 DÍAS: $0 (dentro del crédito)
```

### Producción Mínimo (Mensual)
```
Recursos:
├─ Load Balancer              $ 30/mes
├─ 2x VM.E4.Flex (2 vCPU)    $150/mes ($75 c/u)
├─ Oracle Database (2 nodes) $400/mes (mínimo con HA)
├─ Data Egress (inter-region) $ 50/mes
├─ Object Storage (1 TB)      $ 20/mes
└─ DNS + Monitoring           $ 20/mes

TOTAL MENSUAL: ~$670 USD
TOTAL ANUAL: ~$8,040 USD

Escalas con carga:
├─ Cada CPU adicional: $0.07/hora
├─ Cada 1 GB RAM adicional: $0.01/hora
└─ Auto-scaling puede duplicar costos en pico
```

### Producción Recomendado (Mensual)
```
Incluye redundancia, backups, y DR:

├─ Load Balancer               $ 50/mes
├─ 3x VM.E4.Flex (2 vCPU)     $225/mes ($75 c/u)
├─ Oracle Database HA+DG       $600/mes (con Data Guard)
├─ Backup a otra región        $100/mes
├─ Object Storage (5 TB)       $100/mes
├─ DNS + Monitoring + WAF      $ 50/mes
└─ VPN + Bastion              $ 50/mes

TOTAL MENSUAL: ~$1,175 USD
TOTAL ANUAL: ~$14,100 USD
```

---

## ⚙️ CONFIGURACIÓN DJANGO REQUERIDA - SÚPER SIMPLE

### `settings.py` - Cambios MÍNIMOS Necesarios
```python
# ESTÁS YA TIENE CONFIGURADO ✓
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.oracle',  # ✓ YA TIENES
        'NAME': '(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST=localhost)(PORT=1521))(CONNECT_DATA=(SERVICE_NAME=FREEPDB1)))',
        # CAMBIAR A: (HOST=db-oracle-prod.chm234u.oraclecloud.com) ← IP DE OCI
        'USER': os.getenv('DB_USER', 'admin'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'PORT': '1521',  # Puerto default Oracle
        'THREADED': True,
        'USE_RETURNING_INTO': True,
    }
}

# VERSION SIMPLIFICADA (RECOMENDADA para OCI):
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.oracle',
        'NAME': 'ORCL',  # Nombre de la BD en OCI (puede ser ORCL o FREEPDB1)
        'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv('DB_HOST'),  # ← Desde OCI Secrets Manager
        'PORT': os.getenv('DB_PORT', '1521'),
        'THREADED': True,
        'USE_RETURNING_INTO': True,
    }
}

# ✅ RESTO DE CONFIGURACIÓN YA ESTÁ CORRECTA
# No necesitas cambiar REST_FRAMEWORK, STATIC, MEDIA, etc.
# Solo el HOST de la base de datos
```

### Variables de Entorno a Actualizar
```bash
# .env (local - desarrollo)
DB_HOST=localhost
DB_PORT=1521
DB_USER=oracle_admin
DB_PASSWORD=Oracle123

# .env (OCI - producción)
DB_HOST=db-oracle-prod.chm234u.oraclecloud.com  # Tu endpoint OCI
DB_PORT=1521
DB_USER=admin_oci  
DB_PASSWORD=Tu_Password_Segura_Aquí  # Desde OCI Secrets Manager
```

### Verificar Conectividad
```bash
# Una vez desplegado en OCI:
$ python manage.py dbshell --database=oracle

# Si conecta correctamente verás prompt de Oracle SQL:
# SQL> 
# SQL> SELECT VERSION FROM V$INSTANCE;
# SQL> EXIT;
```

### NO Necesitas Instalar
```
✗ Django-storages Oracle (solo si usas Object Storage)
✓ cx_Oracle ya debes tener
✓ settings.py ya está configurado
✓ Migrations ya están aplicadas
```


---

## 🔐 SEGURIDAD - Checklist

- [ ] Crear VCN con subnets públicas y privadas
- [ ] Configurar Security Groups correctamente
- [ ] Certificado SSL/TLS válido
- [ ] Habilitar WAF (Web Application Firewall)
- [ ] Configurar firewall para FONENDO IP
- [ ] Encriptación en reposo (automática OCI)
- [ ] Encriptación en tránsito (TLS)
- [ ] Backups automáticos en otra región
- [ ] Rotation de credentials (30 días max)
- [ ] Logging de accesos y auditoría
- [ ] VPN para admin access
- [ ] MFA en todos los usuarios

---

## 📅 TIMELINE PROPUESTO - MUCHO MÁS RÁPIDO

```
Semana 1 (Prep):        Crear cuenta OCI, recolectar requisitos
Semana 2 (Infra):       Setup OCI (BD, networking, security)  
Semana 2 (Data):        Backup/Restore Oracle (1-2 horas!)
Semana 3 (Deploy):      Actualizar settings.py, deploy app, testing

TOTAL: 2-3 SEMANAS si todo va bien
BUFFER: +1 semana por imprevistos

⚡ MÁS RÁPIDO QUE LO PREVISTO porque:
   - Ya es Oracle, no necesita migración de esquema
   - Data Pump es muy eficiente (Oracle→Oracle)
   - settings.py solo necesita cambiar HOST
   - No hay transformación de datos
```

---

## ⚠️ RIESGOS Y MITIGACIONES

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|------------|---------|------------|
| **FONENDO API no disponible** | Media | Alto | Tener endpoint mock test |
| **Schema incompatible Oracle** | Baja | Crítico | Testing en DB Oracle local primero |
| **Pérdida de datos en migración** | Muy Baja | Crítico | Backup antes, checksums post |
| **Performance insuficiente** | Baja | Alto | Load testing en QA |
| **Costos OCI más altos de lo previsto** | Media | Medio | Monitoring diario, ajustes |
| **SSL Certificate renewal falla** | Muy Baja | Alto | Alertas 30 días anticipado |
| **Auto-scaling no funciona** | Baja | Medio | Testing manual de escalado |

---

## ✅ PRÓXIMOS PASOS - EN ORDEN

**PASO 0: Confirmación (HOY)**
    ✋ Tu visto bueno: "Adelante"

**PASO 1: Crear Cuenta OCI (1 hora)**
    1. Ir a https://www.oracle.com/es/cloud/free-tier/
    2. Registrarse con email
    3. Verificar identidad
    4. Recibir $300 USD crédito
    
**PASO 2: Setup OCI Infrastructure (4 horas)**
    □ Crear VCN (Virtual Cloud Network)
    □ Crear Oracle Database Cloud
    □ Crear Compute Instances
    □ Configurar Security Groups
    □ Configurar Load Balancer
    
**PASO 3: Exportar BD Local (30 min)**
    □ Hacer backup completo con Data Pump
    □ Subir archivo .dmp a Object Storage
    
**PASO 4: Importar a OCI (1-2 horas)**
    □ Descargar .dmp en OCI
    □ Restaurar con Data Pump
    □ Validar integridad de datos
    
**PASO 5: Deploy App (2 horas)**
    □ Actualizar settings.py (HOST)
    □ Deploy en Compute Instances
    □ Configurar Nginx + Load Balancer
    
**PASO 6: Testing Completo (4 horas)**
    □ Tests funcionales
    □ Load tests
    □ Security tests
    □ FONENDO integration tests

TOTAL: ~2 semanas de trabajo

