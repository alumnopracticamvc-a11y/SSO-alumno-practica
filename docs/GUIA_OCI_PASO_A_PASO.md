# 📘 GUÍA PASO A PASO: SETUP OCI PARA DESARROLLO

**Fecha:** 9 Abril 2026  
**Objetivo:** Crear BD Oracle en OCI (gratuito) y conectar Django  
**Nota:** Uso exclusivo de Oracle Database, no MySQL.  
**Tiempo estimado:** 2-3 horas de setup  

---

## ✅ PASO 1: CREAR CUENTA OCI GRATUITA (15 minutos)

1. Abre navegador → https://www.oracle.com/es/cloud/free-tier/

2. Click en **"Registrarse"** (esquina superior derecha)

3. Completa formulario:
   ```
   ✓ Email: Tu email corporativo
   ✓ Nombre: Tu nombre
   ✓ Contraseña: (segura, 12+ caracteres)
   ✓ País: Chile
   ✓ Acepta términos ✓
   ```

4. Valida email (revisa tu bandeja)

5. Verifica identidad:
   - Proporciona teléfono
   - Recibirás código SMS
   - Ingresa código

6. Proporciona tarjeta de crédito:
   - NO se cobrará nada por tier gratuito
   - Es solo para verificación
   - Se bloquean cobros automáticos

7. **LISTO:** Deberías recibir:
   - ✓ $300 USD crédito (válido 30 días)
   - ✓ Always Free tier (indefinido)
   - ✓ Acceso a OCI Console

📝 **Anota estas credenciales:**
```
Email:     [tu_email]
Password:  [tu_password]
OCI Console: https://console.us-phoenix-1.oraclecloud.com
```

---

## ✅ PASO 2: CREAR VIRTUAL CLOUD NETWORK (VCN) (10 minutos)

1. Login en https://console.us-phoenix-1.oraclecloud.com

2. Menú superior izquierdo (☰) → **Networking** → **Virtual Cloud Networks**

3. Click **"Create VCN"** (botón azul)

4. Completa formulario:
   ```
   Name:              dev-servicio-salud-vcn
   CIDR Block:        10.0.0.0/16
   Use DNS Hostnames: ✓ (checked)
   Create Internet Gateway: ✓ (checked)
   Create NAT Gateway: ☐ (unchecked - no es necesario)
   Create Service Gateway: ✓ (checked) ← IMPORTANTE PARA BACKUPS
   ```

5. Click **"Create VCN"** ⏳ (toma ~1 minuto)

6. Verás confirmación:
   ```
   ✓ VCN Created Successfully
   VCN ID: ocid1.vcn.oc1.phx.abcdef123...
   ```

📝 **Anota:**
```
VCN ID: [ocid1.vcn.oc1.sa-santiago-1.amaaaaaa5a73nsqalt3ay6bmtejg2e2lbdlwceeeu5fltqwd6rwnar4pugtq]
VCN CIDR: 10.0.0.0/16
```

---

## ✅ PASO 3: CREAR SUBNETS (5 minutos)

Dentro de la VCN recién creada:

### Subnet Pública (para app/testing):

1. Click en tu VCN → **Subnets** → **Create Subnet**

2. Configurar:
   ```
   Name:              public-subnet
   CIDR Block:        10.0.1.0/24
   Route Table:       Default Route Table for dev-servicio-salud-vcn
   Subnet Type:       Public
   DHCP Options:      Default DHCP Options for dev-servicio-salud-vcn
   Security List:     Default Security List for dev-servicio-salud-vcn
   ```

3. Click **"Create Subnet"** ✓

### Subnet Privada (para BD):

1. Click **Create Subnet** nuevamente

2. Configurar:
   ```
   Name:              private-subnet
   CIDR Block:        10.0.2.0/24
   Route Table:       Default Route Table for dev-servicio-salud-vcn
   Subnet Type:       Private
   DHCP Options:      Default DHCP Options for dev-servicio-salud-vcn
   Security List:     Default Security List for dev-servicio-salud-vcn
   ```

3. Click **"Create Subnet"** ✓

📝 **Anota:**
```
Public Subnet ID:  10.0.1.0/24
Private Subnet ID: 10.0.2.0/24
```

---

## ✅ PASO 3.1: CONFIGURAR ROUTE TABLE PARA PRIVATE SUBNET (5 minutos)

Para que la BD pueda hacer backups a OCI Object Storage:

1. Ve a tu VCN → **Resources** → **Route Tables**

2. Click **"Create Route Table"**

3. Configurar:
   ```
   Name:              private-route-table
   VCN:               dev-servicio-salud-vcn
   ```

4. Agregar regla de ruta:
   - **Rule Type:** Service Gateway
   - **Destination:** All IAD Services In Oracle Services Network
   - **Target:** El Service Gateway que creaste (ej: sgw-...)

5. Click **"Create"**

6. Ahora ve a tu **Private Subnet** → **Edit** → Cambia Route Table a `private-route-table`

7. Click **"Save"**

---

## ✅ PASO 4: CREAR ORACLE DATABASE 21c EXPRESS (30 minutos)

1. Menú (☰) → **Databases** → **DB Systems**
   - Asegúrate de seleccionar **Oracle Database**.
   - No selecciones **MySQL** ni **MySQL Free**. El proyecto usa backend Oracle.

2. Click **"Create DB System"**

⚠️ IMPORTANTE: Si la pantalla muestra un formulario como "Provide DB system information" con un nombre tipo `mysql20260409093529`, estás en el wizard de MySQL.

   - No sigas con ese formulario.
   - Vuelve al menú de OCI y crea un nuevo DB System desde **Databases → DB Systems**.
   - Busca la opción **Oracle Database 21c Express** o el selector que indique Oracle.
   - Si ya creaste un DB con shape `MySQL.Free`, elimínalo y vuelve a crear el DB correcto.

3. Configurar básico:
   ```
   Name:                    dev-db-oracle
   Availability Domain:     (dejar default)
   Hostname:                dev-db-oracle-001
   Shape:                   VM.Standard.E2.1.Micro ← ESTO ES GRATUITO
   Total Node Count:        1
   Database Edition:        Express Edition (si está disponible)
   ```

   - Si `Express Edition` no aparece, usa `Enterprise Edition Developer`.
   - Es la alternativa de desarrollo más adecuada para este proyecto.

4. Configurar Storage:
   ```
   Storage Management:      Logical Volume Manager
   Storage Size:            256 GB (default)
   Backup Retention:        30 days
   Backup Destination:      Oracle Managed
   ```

5. Configurar DB (importante):
   ```
   Database Name (SID):     DEVDB
   PDB Name:                DEVPDB
   Database Password:       Tu_Password_Fuerte_123
   
   ⚠️ ANOTA ESTA PASSWORD - La necesitarás
   
   Confirm Password:        Tu_Password_Fuerte_123
   Workload Type:           Transaction Processing (OLTP)
   ```

6. Configurar Network:
   ```
   Virtual Cloud Network:   dev-servicio-salud-vcn
   Client Subnet:           private-subnet
   Backup Subnet:           private-subnet
   Hostname Prefix:         devdb
   ```

7. Click **"Create DB System"** ⏳ (toma ~15 minutos)

**MIENTRAS SE CREA, puedes hacer PASO 5 en otra pestaña**

📝 **Anota (cuando esté ready):**
```
DB Hostname: dev-db-oracle-001.subnet123.vcn123.oraclecloud.com
DB Port: 1521
SID: DEVDB
PDB: DEVPDB
DBA User: sys
DBA Password: Tu_Password_Fuerte_123 [LA QUE PUSISTE]
```

---

## ✅ PASO 5: CREAR COMPUTE INSTANCE (5 minutos)

Mientras crea la BD:

1. Menú (☰) → **Compute** → **Instances**

2. Click **"Create Instance"**

3. Configurar:
   ```
   Name:                    dev-app-django
   Compartment:             (dejar default)
   Placement:               (dejar default)
   ```

4. Seleccionar Imagen:
   ```
   Canonical Ubuntu 22.04
   (busca esto en el dropdown)
   ```

5. Shape:
   ```
   Shape:                   VM.Standard.E2.1.Micro ← GRATUITO
   SSH Key:                 (copia tu llave SSH pública o generamos)
   ```

6. Network:
   ```
   VCN:                     dev-servicio-salud-vcn
   Subnet:                  public-subnet
   Public IP:               Assign a Public IPv4 Address ✓
   ```

7. Click **"Create"** ⏳ (toma ~2 minutos)

📝 **Anota:**
```
Instance IP:     (ej: 123.45.67.89) - COPY THIS
Instance Name:   dev-app-django
Username:        ubuntu
```

---

## ✅ PASO 6: CONFIGURAR SECURITY GROUPS (10 minutos)

### Para acceso a BD:

1. Menú (☰) → **Networking** → **Network Security Groups**

2. Click **"Create Network Security Group"**

3. Configurar:
   ```
   Name:              db-security-group
   VCN:               dev-servicio-salud-vcn
   Compartment:       (default)
   ```

4. Click **"Create"**

5. Agregar reglas de Ingress:

   **Regla 1: Desde Compute a BD**
   - Source Type: CIDR
   - Source CIDR: 10.0.1.0/24 (public subnet)
   - IP Protocol: TCP
   - Destination Port Range: 1521
   - Click **"Add Ingress Rule"**

6. Click **"Create"**

### Para acceso SSH a Compute:

1. En **Compute Instances** → Tu instancia → **Edit Network Security Group**

2. Agregar Ingress:
   ```
   Source Type:        CIDR
   Source CIDR:        0.0.0.0/0 (tu IP sería más seguro)
   IP Protocol:        TCP
   Source Port:        (blank)
   Destination Port:   22 (SSH)
   ```

3. Click **"Add Ingress Rule"** → **"Save"**

---

## ✅ PASO 7: OBTENER DATOS DE CONEXIÓN (5 minutos)

1. Menú (☰) → **Databases** → **DB Systems**

2. Click en tu DB "dev-db-oracle"

3. Espera a que estado sea **"Available"** (verde)

4. En la sección **"DB Connection"**, verás:
   ```
   ├─ Easy Connect
   │  Hostname: dev-db-oracle-001.abc123.oraclecloud.com
   │  Port: 1521
   │  Service: DEVPDB
   │
   └─ Connection String
      (DESCRIPTION=...)
   ```

📝 **COPIA EXACTAMENTE:**
   - **Hostname:** dev-db-oracle-001.abc123.oraclecloud.com (la tuya)
   - **Port:** 1521
   - **Service Name:** DEVPDB
   - **DBA User:** sys
   - **DBA Password:** [la que pusiste]

---

## ✅ PASO 8: VERIFICAR CONECTIVIDAD desde LOCAL (10 minutos)

### Opción A: SQL*Plus (si lo tienes instalado)

```bash
# En tu terminal local
sqlplus sys/Tu_Password_Fuerte_123@dev-db-oracle-001.abc123.oraclecloud.com:1521/DEVPDB

# Si te muestra "SQL> " → ¡Funciona!
# Escribe:
SQL> SELECT VERSION FROM V$INSTANCE;
SQL> EXIT;
```

### Opción B: Desde Django (RECOMENDADO)

```bash
# En terminal de tu proyecto
cd c:\Users\Practicante\servicio_salud_ohiggins

# Activar venv
.\venv\Scripts\Activate.ps1

# Instalar/verificar cx_Oracle
pip install cx_Oracle

# Probar conexión (usamos settings temporal):
python manage.py dbshell
```

Si funciona, verás:
```
SQL> SELECT BANNER FROM V$VERSION WHERE ROWNUM=1;
SQL> EXIT;
```

---

## 📝 RESUMEN: DATOS A ANOTAR

Cuando todo esté listo, deberías tener esto:

```
═══════════════════════════════════════════════════
📋 OCI CREDENTIALS - DEVELOPMENT
═══════════════════════════════════════════════════

CUENTA:
├─ Email:          tu@email.com
├─ Password:       [tu_password_cuenta_oci]
└─ Console URL:    https://console.us-phoenix-1.oraclecloud.com

RED (VCN):
├─ VCN Name:       dev-servicio-salud-vcn
├─ VCN CIDR:       10.0.0.0/16
├─ Public Subnet:  10.0.1.0/24
└─ Private Subnet: 10.0.2.0/24

BASE DE DATOS:
├─ DB Name (SID):      DEVDB
├─ PDB Name:           DEVPDB
├─ Hostname:           dev-db-oracle-001.abc123.oraclecloud.com
├─ Port:               1521
├─ Service Name:       DEVPDB
├─ DBA User:           sys
├─ DBA Password:       Tu_Password_Fuerte_123
└─ Status:             ✓ Available

COMPUTE:
├─ Instance Name:      dev-app-django
├─ Public IP:          123.45.67.89
├─ Private IP:         10.0.1.x
└─ Username:           ubuntu

═══════════════════════════════════════════════════
```

**Guarda este resumen en lugar seguro** 🔒

---

## ❌ TROUBLESHOOTING

### No puedo conectar a BD:
- ✓ Verifica que DB Status sea "Available" (verde)
- ✓ Verifica Security Group abierto para puerto 1521
- ✓ Verifica password correcta

### DB toma mucho (>30 min):
- ✓ A veces puede tomar hasta 45 minutos
- ✓ No le des click repetidas veces, solo espera
- ✓ Recarga la página ocasionalmente

### Instance no da IP pública:
- ✓ Verifica que "Assign Public IP" esté ✓
- ✓ A veces toma 1-2 minutos
- ✓ Recarga la página

---

**¡LISTO! Cuando todo esté verde, avísame y hacemos los cambios en Django**
