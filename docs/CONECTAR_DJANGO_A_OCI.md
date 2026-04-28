# 📋 INSTRUCCIONES FINALES: CONECTAR DJANGO A OCI

Una vez que tengas OCI listo (VCN, BD, Compute), sigue estos pasos:

---

## ✅ PASO 1: COMPLETAR DATOS DE OCI

De tu OCI Console:
- Ve a: **Databases** → **DB Systems** → Tu BD
- Busca sección **"DB Connection"**
- Copia estos datos:

```
Hostname:      dev-db-oracle-001.abc123.oraclecloud.com
Port:          1521
Service Name:  DEVPDB
DBA User:      sys
DBA Password:  Tu_Password_Fuerte_123
```

---

## ✅ PASO 2: ACTUALIZAR `.env`

Abre el archivo `.env` en raíz del proyecto:

```bash
# Si no existe, copia desde .env.example
cp .env.example .env
```

Edita `.env` y reemplaza:

```bash
# ANTES (local):
# DB_HOST=localhost
# DB_PASSWORD=Oracle123

# DESPUÉS (OCI):
DB_HOST=dev-db-oracle-001.abc123.oraclecloud.com
DB_PORT=1521
DB_SERVICE=DEVPDB
DB_USER=sys
DB_PASSWORD=Tu_Password_Fuerte_123
```

**⚠️ IMPORTANTE:**
- No hagas commit de `.env` (está en `.gitignore`)
- Reemplaza valores ficticios con los reales de OCI

---

## ✅ PASO 3: PROBAR CONEXIÓN

```bash
# En terminal del proyecto
cd c:\Users\Practicante\servicio_salud_ohiggins

# Activar venv
.\venv\Scripts\Activate.ps1

# Ejecutar test
python test_conexion_oci.py
```

Deberías ver:

```
======================================================================
🔍 TEST DE CONEXIÓN A OCI ORACLE DATABASE
======================================================================

✅ CONEXIÓN EXITOSA!

📦 Información de la BD:
   Oracle Database 21c Express Edition Release 21.0.0.0.0...

======================================================================
🎉 ¡TODO ESTÁ CONFIGURADO CORRECTAMENTE!
======================================================================
```

Si hay error, verás:

```
❌ ERROR DE CONEXIÓN:
   Código:  ...
   Mensaje: ...

💡 POSIBLES SOLUCIONES:
   1. Verifica que la BD en OCI esté AVAILABLE...
```

---

## ✅ PASO 4: MIGRATIONS (si es primera vez)

Si es la primera vez executando against OCI:

```bash
# Ver qué migrations pendientes hay
python manage.py migrate --plan

# Aplicar migrations
python manage.py migrate
```

Generalmente debería decir:

```
Operations to perform:
  Apply all migrations: ...

Running migrations:
  No migrations to apply. ✓
```

(Porque las migrations ya estaban en tu BD local)

---

## ✅ PASO 5: VERIFICAR DATOS

```bash
# Conectar a BD OCI directamente
python manage.py dbshell

# Verifica que tus datos estén ahí:
SQL> SELECT COUNT(*) FROM hospitales_hospital;
SQL> SELECT COUNT(*) FROM AUTH_USER;
SQL> EXIT;
```

---

## ✅ PASO 6: EJECUTAR APP

```bash
# Correr servidor Django
python manage.py runserver

# Deberías ver:
Starting development server at http://127.0.0.1:8000/
```

Abre http://localhost:8000 y verifica que todo funcione.

---

## 🔄 CAMBIAR ENTRE LOCAL Y OCI

`settings.py` detecta automáticamente:

```python
# Si DB_HOST contiene 'oraclecloud' o no es 'localhost'
# → Usa OCI
# Si no:
# → Usa LOCAL
```

Así que para cambiar entre ambas bases de datos:

**Para LOCAL:**
```bash
# En .env (o sin archivo .env)
DB_HOST=localhost
```

**Para OCI:**
```bash
# En .env
DB_HOST=dev-db-oracle-001.abc123.oraclecloud.com
```

Luego simplemente restart el servidor.

---

## ✅ TROUBLESHOOTING

### Error: "ORA-12514: TNS:listener does not know of service"
```
❌ Problema: Service Name incorrecto
✅ Solución: Verifica que DB_SERVICE sea exacto (DEVPDB, no FREEPDB1)
```

### Error: "ORA-12170: TNS:Connect timeout occurred"
```
❌ Problema: No puede alcanzar host OCI
✅ Solución: 
   1. Verifica que BD esté AVAILABLE (verde) en OCI
   2. Verifica firewall/security group permite puerto 1521
   3. Verifica que hostname sea correcto (cópiar exacto)
```

### Error: "ORA-01017: invalid username/password"
```
❌ Problema: Credenciales incorrectas
✅ Solución: Verifica user/password, mayúsculas/minúsculas
```

### Error: "Module cx_Oracle not found"
```
❌ Problema: cx_Oracle no instalado
✅ Solución: pip install cx_Oracle
```

---

## 📞 RESUMEN

```
✅ settings.py: Detecta automáticamente local vs OCI
✅ .env:       Configura credenciales
✅ test_conexion_oci.py: Valida conexión
✅ Cambiar entre DBs: Solo editar DB_HOST en .env
```

**¿Todo listo? Avísame cuando OCI esté ready y ejecuta:**

```bash
python test_conexion_oci.py
```

Si dice **"✅ CONEXIÓN EXITOSA"**, ¡estamos buenos! 🚀
