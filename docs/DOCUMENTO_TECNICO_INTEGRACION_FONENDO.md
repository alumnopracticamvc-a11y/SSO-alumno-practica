# 📘 DOCUMENTO TÉCNICO DE INTEGRACIÓN
## Sistema de Evaluación de Estándares (SEEA) - Integración con FONENDO

**Fecha:** Abril 2026  
**Propósito:** Explicar arquitectura técnica, requisitos de integración y consideraciones de compatibilidad  
**Audiencia:** Equipo técnico FONENDO (Arquitectos, DevOps, DBAs)  
**Tono:** Consultivo - Solicitar orientación sobre cómo proceder

---

## 1. RESUMEN DEL PROYECTO

### ¿Qué es SEEA?

**SEEA (Sistema de Evaluación de Estándares de Acreditación)** es una aplicación web para gestionar evaluaciones de calidad hospitalaria en el Servicio de Salud O'Higgins.

**Funcionalidad Principal:**
- Los evaluadores acceden a un formulario web
- Califican hospitales contra estándares de acreditación definidos
- El sistema calcula automáticamente porcentajes de cumplimiento
- Se generan reportes para directivos
- Se gestiona un archivo de protocolos PDF con extracción automática de datos

**Estado Actual:**
- Desarrollo completado en Windows (local)
- 100% funcional para uso interno
- Base de datos Oracle con ~52 tablas
- 20 protocolos configurados, 180+ estándares definidos


**Objetivo de Integración:**
- Llevar el sistema a un servicio regional
- Hacerlo accesible vía internet (no solo local)
- Integrarlo con FONENDO (sistema PHP regional)
- Permitir que múltiples hospitales de la región lo usen

---

## 2. STACK TECNOLÓGICO COMPLETO

### 2.1 Lenguajes de Programación

| Lenguaje | Versión | Para Qué | Ubicación |
|----------|---------|---------|----------|
| **Python** | 3.11 | Backend, lógica de negocio, procesos OCR | Servidor |
| **HTML5** | - | Estructura de páginas web | Cliente (navegador) |
| **CSS3** | - | Estilos y diseño responsivo | Cliente (navegador) |
| **JavaScript** | ES6+ | Interactividad, validaciones, AJAX | Cliente (navegador) |
| **SQL** | Oracle Dialect | Queries a base de datos | Cliente → Servidor |

### 2.2 Frameworks y Librerías

#### Backend (Servidor - Python)

| Framework | Versión | Función |
|-----------|---------|---------|
| **Django** | 5.2.12 | Web framework principal (controladores, modelos, vistas) |
| **Django REST Framework** | 3.14+ | API REST para integración con FONENDO |
| **django-cors-headers** | 4.3+ | Permite comunicación segura entre FONENDO y SEEA |
| **django-jazzmin** | 3.0+ | Panel administrativo mejorado (no necesario en producción) |
| **django-htmx** | 1.16+ | Formularios dinámicos sin recargar página |
| **django-import-export** | 3.3+ | Exportación de datos a Excel |
| **django-extensions** | 3.2+ | Herramientas de desarrollo |

#### Frontend (Cliente - HTML/CSS/JavaScript)

| Librería | Versión | Función |
|----------|---------|---------|
| **Bootstrap** | 5.x | Framework CSS para diseño responsivo |
| **HTMX** | 1.x | Actualizar HTML sin recargar página |
| **FontAwesome** | 6.x | Iconos para interfaz |
| **Django Templates** | - | Renderizado de HTML en servidor |

#### Procesamiento de Archivos (Servidor)

| Librería | Versión | Función |
|----------|---------|---------|
| **pdfplumber** | 0.11.9 | Extraer texto de PDFs nativos |
| **pdf2image** | 1.17.0 | Convertir PDF a imágenes |
| **pytesseract** | 0.3.13 | Interfaz Python a Tesseract OCR |
| **Pillow (PIL)** | 10.0+ | Procesamiento de imágenes |
| **Tesseract-OCR** | 5.5.0 | Motor OCR para PDFs escaneados (herramienta externa) |

#### Utilidades

| Librería | Versión | Función |
|----------|---------|---------|
| **oracledb** | 1.4+ | Conector/driver para Oracle Database |
| **reportlab** | 4.0+ | Generación de PDFs programáticos |
| **openpyxl** | 3.10+ | Generación de Excel |
| **python-decouple** | 3.8+ | Lectura de variables de entorno |

### 2.3 Extensiones/Formatos de Archivo

#### Entrada (Qué el usuario sube)

| Extensión | Tipo | Propósito |
|-----------|------|----------|
| **.pdf** | PDF (nativo o escaneado) | Protocolos clínicos |
| **.xlsx** | Excel | Importación/exportación de datos |
| **.csv** | CSV | Importación de datos en lote |
| **.txt** | Texto plano | Notas y comentarios |

#### Salida (Qué el usuario descarga)

| Extensión | Tipo | Propósito |
|-----------|------|----------|
| **.pdf** | PDF generado | Reportes formales |
| **.xlsx** | Excel compilado | Datos de evaluaciones |
| **.csv** | CSV descargado | Exportación de datos |
| **.json** | JSON | API responses |
| **.html** | HTML | Páginas web |

### 2.4 Componentes del Sistema

```
┌─────────────────────────────────────────┐
│  FRONTEND (Lo que ve el usuario)        │
├─────────────────────────────────────────┤
│  - Navegador web (Chrome, Firefox, Edge)│
│  - HTML + CSS + JavaScript              │
│  - Bootstrap para diseño                │
│  - HTMX para interactividad             │
└─────────────────────────────────────────┘
           ↓ HTTP/HTTPS ↓
┌─────────────────────────────────────────┐
│  BACKEND (Servidor)                     │
├─────────────────────────────────────────┤
│  - Python 3.11                          │
│  - Django Web Framework                 │
│  - Gunicorn (app server)                │
│  - Nginx (web server/proxy)             │
│  - API REST endpoints                   │
│  - Lógica de negocios                   │
│  - Procesamiento de PDFs (OCR)          │
└─────────────────────────────────────────┘
           ↓ SQL ↓
┌─────────────────────────────────────────┐
│  BASE DE DATOS                          │
├─────────────────────────────────────────┤
│  - Oracle 19c / 23c                     │
│  - 52 tablas                            │
│  - Índices optimizados                  │
│  - Constraints de integridad            │
│  - Stored procedures (opcional)         │
└─────────────────────────────────────────┘
```

---

## 3. REQUISITOS PARA LLEVAR A INTERNET

### 3.1 Qué Necesita el Servidor Base (Hardware/Sistema Operativo)

#### Sistema Operativo
El servidor debe tener:
- **Linux** (Ubuntu, CentOS, o equivalente) - NO Windows Server
- **Kernel** 5.10+
- **Actualización de seguridad** automática habilitada
- **Acceso a internet** (salida)

#### Recursos de Computadora
- **CPU**: 4-8 cores (para manejo de múltiples usuarios)
- **RAM**: 8-16 GB (procesamiento de PDFs requiere memoria)
- **Almacenamiento**: 100 GB a 500 GB SSD (escalable)
- **Conexión**: 1 Gbps o superior

### 3.2 Software Base que Debe Estar Instalado

#### Runtime Python
- Python 3.11 (el que ejecuta nuestro código)
- pip (gestor de paquetes)
- virtualenv (aislamiento de dependencias)

#### Base de Datos
- Oracle Database 19c / 23c (o acceso a instancia Oracle existente)
- Oracle Client libraries
- Conexión de red a servidor Oracle

#### Servidores Web
- Nginx (actúa como proxy reverso, sirve archivos estáticos)
- Gunicorn (ejecuta la aplicación Python/Django)

#### Herramientas para Procesamiento
- Tesseract-OCR (reconocimiento de carácter en PDFs escaneados)
- Poppler (herramienta para convertir PDFs)
- ImageMagick (procesamiento de imágenes)
- Ghostscript (manipulación de PostScript/PDF)

#### Seguridad
- OpenSSL (para certificados HTTPS/TLS)
- Firewall (ufw o firewalld)
- Fail2Ban (protección contra ataques)

#### Monitoreo/Logs
- Systemd (gestor de servicios)
- Logrotate (rotación de logs)
- Opcional: Prometheus, Grafana, Sentry

### 3.3 Configuraciones de Red Necesarias

#### Firewall
- **Puerto 443** abierto TCP (HTTPS - conexiones de usuarios)
- **Puerto 80** abierto TCP (HTTP - redireccionamiento a HTTPS)
- **Puerto 1521** acceso a servidor Oracle (si Oracle está en otra máquina)
- Otros puertos cerrados por defecto

#### DNS
- Nombre de dominio público (ej: seea.salud.cl)
- Apuntamiento DNS hacia IP del servidor
- Certificado SSL/TLS válido para ese dominio

#### Conectividad
- IP pública o acceso desde FONENDO
- Ancho de banda adecuado (depende de # usuarios simultáneos)
- Latencia bajo control (< 100ms ideal)

### 3.4 Base de Datos

#### Configuración Oracle
- Usuario con permisos CREATE TABLE, INSERT, SELECT, UPDATE, DELETE
- Espacio de tablespace asignado (mínimo 1 GB)
- Backup automatizado configurado
- Acceso de red desde servidor web

#### Alternativa Posible
- Oracle Autonomous Database en la nube (si FONENDO usa OCI)
- Oracle Database on-premises regional

### 3.5 Almacenamiento de Archivos

#### Para Protocolos PDF
- Carpeta `/app/media/protocolos/` en servidor
- Debe ser accesible por usuario que ejecuta Django
- Capacidad mínima 50 GB (escalable)

#### Para Logs y Backups
- Carpeta `/app/logs/` para registros de aplicación
- Carpeta `/backups/` para respaldos de BD
- Sistema de rotación de logs automático

---

## 4. DIFERENCIA: SISTEMA EN WINDOWS vs. FONENDO EN LINUX

### 4.1 El Problema

**SEEA desarrollo/actual:**
- Desarrollado en Windows (PC/Laptop de desarrollador)
- Ejecuta localmente en Windows
- Usa rutas Windows (C:\Users\...\)
- Usa herramientas Windows

**FONENDO producción:**
- Sistema en servidor Linux (Ubuntu/CentOS)
- Acceso vía internet
- Usa rutas Linux (/home/..., /var/...)
- Usa herramientas Linux

### 4.2 Incompatibilidades Potenciales

| Aspecto | En Windows | En Linux | Impacto |
|--------|-----------|---------|--------|
| **Rutas archivos** | C:\Users\... | /home/user/... | Código debe ser agnóstico |
| **Separador rutas** | Backslash `\` | Forward slash `/` | Django ORM lo maneja automáticamente |
| **EOL (saltos línea)** | CRLF (`\r\n`) | LF (`\n`) | Git debe normalizar en setup |
| **Permisos** | NTFS/ACL | Unix/POSIX | Configurar en Linux |
| **Ejecutables OCR** | `C:\Program Files\Tesseract\tesseract.exe` | `/usr/bin/tesseract` | Paths diferentes, debe configurarse |
| **Variables entorno** | set VAR=value | export VAR=value | Sintaxis distinta |
| **Terminales/Shells** | Cmd, PowerShell | Bash, Zsh | Distinto uso |

### 4.3 Lo Bueno (Que No Debería Ser Problema)

✅ **Python 3.11 funciona idéntico** en Windows y Linux  
✅ **Django no conoce SO** - maneja rutas de forma abstracta  
✅ **SQL es universal** - Oracle mismo en ambas plataformas  
✅ **Docker soluciona la mayoría** - empaqueta Linux sin importar dónde se construye  
✅ **El código está escrito bien** - no tiene dependencias Windows específicas  

### 4.4 Lo Que Necesita Cambiar

**Antes de llevar a Linux:**

1. **Rutas hardcodeadas** → Deben ser variables de entorno
   ```python
   # ❌ NO hacer esto:
   TESSERACT_PATH = "C:\\Program Files\\Tesseract-OCR\\tesseract.exe"
   
   # ✅ Mejor:
   TESSERACT_PATH = os.getenv('TESSERACT_PATH', '/usr/bin/tesseract')
   ```

2. **Ejecutables OCR** → Instalar Tesseract en Linux
   ```
   En Linux:
   $ apt-get install tesseract-ocr poppler-utils
   
   En Windows actual:
   $ choco install tesseract poppler (ya está hecho)
   ```

3. **Variables de entorno** → Usar archivos `.env`
   ```
   # Windows: set DB_USER=oracle_admin
   # Linux: export DB_USER=oracle_admin
   # Mejor: archivo .env en ambos
   ```

4. **Permisos de archivos** → Configurar en Linux
   ```bash
   $ chmod 755 /app
   $ chown -R www-data:www-data /app/media
   ```

5. **Fin de línea en Git** → Normalizar para Linux
   ```bash
   $ git config --global core.autocrlf input
   ```

---

## 5. AMBIENTE DE PRUEBAS REQUERIDO

### 5.1 Propuesta: Staging (Pre-producción)

Antes de llevar SEEA a producción, necesitamos un **ambiente de pruebas aislado** donde:

#### Ambiente Staging Debe Tener:
- **Igual a producción** - SO Linux, memoria, BD Oracle
- **Separado de producción** - Data de prueba, no datos reales
- **Accesible desde FONENDO** - Para tests de integración
- **Completo** - Todos los componentes (web, BD, OCR, etc.)
- **Reseteable** - Se puede limpiar y restaurar para cada test

#### Infraestructura Staging

```
STAGING ENVIRONMENT
├─ Servidor Linux (máquina separada)
├─ Django + Gunicorn + Nginx
├─ Oracle Database (instancia test)
├─ Tesseract-OCR instalado
├─ Conectado a red de FONENDO (no al público)
└─ Accesible por IP interna
```

#### Datos en Staging
- Copias de datos de SEEA (hospitales, protocolos, evaluaciones)
- Datos de prueba ficticios (hospitales test)
- Usuarios de prueba para validación
- PDFs de prueba (varios tipos)

### 5.2 Para Qué Sirve el Ambiente Staging

**Testing de Integración:**
- FONENDO hace llamadas API a SEEA staging
- Valida formatos de respuesta JSON
- Prueba autenticación y permisos
- Simula flujos de usuarios

**Testing de Compatibilidad:**
- Verifica que SEEA funciona en Linux
- Valida rutas, permisos, variables
- Prueba OCR con Tesseract en Linux
- Comprueba conectividad a Oracle regional

**Load Testing:**
- Simula múltiples usuarios simultáneos
- Mide performance del servidor
- Identifica cuellos de botella
- Valida bajo carga

**Security Testing:**
- Pruebas de SQL injection
- Validación de CORS
- Verificación de autenticación
- Testing de rate limiting

---

## 6. PREGUNTAS CLAVE PARA FONENDO

### 6.1 Sobre Infraestructura

**Pregunta 1:** ¿Tenemos servidor Linux disponible para staging?
- ¿Dónde estará hospedado? (on-premises, OCI, AWS, Azure)
- ¿Quién tiene acceso root?
- ¿Qué SO exacto? (Ubuntu 22.04? CentOS 8?)
- ¿Cuántos recursos? (CPU, RAM, disco)

**Pregunta 2:** ¿Acceso a Oracle Database?
- ¿Oracle on-premises o en la nube?
- ¿Usuario con permisos DDL?
- ¿Conectividad desde nuevo servidor?
- ¿Backup automatizado ya existe?

**Pregunta 3:** ¿Red y acceso?
- ¿Desde dónde pueden conectar nuestros desarrolladores?
- ¿VPN? ¿Acceso directo?
- ¿Firewall que debo conocer?
- ¿Puedo abrir puerto 443 al público o solo a FONENDO?

### 6.2 Sobre Integración

**Pregunta 4:** ¿Cómo se integrará SEEA con FONENDO?
- ¿Vía API REST? ¿Vía base de datos compartida?
- ¿FONENDO necesita datos de SEEA?
- ¿SEEA necesita datos de FONENDO?
- ¿EJemplos de flujos específicos?

**Pregunta 5:** ¿Autenticación?
- ¿Los usuarios serán los mismos en ambos sistemas?
- ¿Hay LDAP/Active Directory regional?
- ¿Single Sign-On (SSO) requerido?
- ¿Cada sistema mantiene su propia base de usuarios?

**Pregunta 6:** ¿Datos compartidos?
- ¿Hospital debe estar en ambos sistemas?
- ¿Qué información debe sincronizarse?
- ¿Dirección de sincronización? (SEEA → FONENDO o bidireccional)
- ¿Frecuencia? (tiempo real, horaria, diaria)

### 6.3 Sobre Operación

**Pregunta 7:** ¿Quién administra qué?
- ¿FONENDO administra servidor Linux?
- ¿FONENDO administra base de datos Oracle?
- ¿O SEEA mantiene su propia infraestructura?
- ¿Quién hace backups?

**Pregunta 8:** ¿Support y mantenimiento?
- ¿Quién es contacto técnico de FONENDO para emergencias?
- ¿SLA de respuesta requerido?
- ¿Horarios de soporte? (24/7 o comercial)
- ¿Mantenimiento programado permitido cuando?

**Pregunta 9:** ¿Escalabilidad?
- ¿Cuántos usuarios simultáneos esperados?
- ¿Crecimiento anticipado (meses, años)?
- ¿Múltiples regiones en futuro?
- ¿Data que crece (backups incrementales)?

---

## 7. PROPUESTA: CÓMO PROCEDER

### 7.1 Fase 0: Responder Preguntas (Ahora)

**Timelines:** 2 semanas  
**Responsable:** FONENDO responde, SEEA recopila

Acción:
1. SEEA envía cuestionario (preguntas sección 6)
2. FONENDO responde sobre infraestructura
3. FONENDO responde sobre integración
4. Se define esquema técnico detallado

**Entrega:** Documento de requisitos compartido

### 7.2 Fase 1: Preparación de Código (Semanas 3-4)

**Responsable:** Equipo SEEA

Acciones:
- Revisar código para incompatibilidades Windows/Linux
- Crear archivo `requirements.txt` con todas las dependencias
- Preparar script de instalación para Linux
- Crear archivo de configuración `.env` example
- Documentar variables de entorno requeridas
- Crear Dockerfile para containerización (opcional pero recomendado)

**Entregable:** Código listo para Linux + documentación de setup

### 7.3 Fase 2: Montaje de Staging (Semanas 5-6)

**Responsable:** FONENDO (infraestructura) + SEEA (instalación)

Acciones:
- FONENDO provisiona servidor Linux
- FONENDO provisiona usuario en Oracle
- SEEA instala aplicación en servidor
- SEEA instala herramientas (Tesseract, Poppler, etc.)
- SEEA copia datos de prueba
- Se valida accesibilidad entre sistemas

**Entregable:** Staging funcional, accesible, completamente probado

### 7.4 Fase 3: Testing de Integración (Semanas 7-8)

**Responsable:** FONENDO + SEEA (conjuntamente)

Acciones:
- Documentar endpoints API que FONENDO usará
- FONENDO escribe llamadas API de prueba
- Validar autenticación (tokens, CORS)
- Validar formatos de datos (JSON)
- Pruebas de carga
- Pruebas de seguridad

**Entregable:** Matriz de testing completada, issues resueltos

### 7.5 Fase 4: Migración a Producción (Semanas 9-10)

**Responsable:** FONENDO (infraestructura) + SEEA (instalación)

Acciones:
- Producción: Montaje en servidor final
- Producción: Migración de datos reales
- Producción: Certificados SSL válidos
- Producción: Backups configurados
- Capacitación de usuarios finales
- Go-live

**Entregable:** Sistema vivo, en producción, soportado

---

## 8. LO QUE NO CAMBIA (Independiente del SO)

✅ **Código Python** - funciona igual en Windows y Linux  
✅ **SQL/Oracle** - base de datos agnóstica de SO  
✅ **HTML/CSS/JavaScript** - cliente no conoce SO  
✅ **API REST** - protocolos estándar  
✅ **Lógica de negocio** - no depende de SO  
✅ **Evaluaciones, indicadores, reportes** - funcionan igual  

**Lo único que cambia:** Rutas de archivos, permisos, instalación de herramientas.

---

## 9. RESUMEN EJECUTIVO PARA FONENDO

**SEEA es una aplicación Python/Django que:**
- Funciona 100% en desarrollo (Windows)
- Está lista para llevar a Linux
- Necesita validación arquitectónica con FONENDO
- Requiere ambiente Staging antes de producción
- Integrarse vía API REST es lo recomendado
- Su código NO tiene dependencias Windows-específicas

**Necesitamos de FONENDO:**
- Respuestas a las 9 preguntas clave
- Acceso a infraestructura (servidor, BD)
- Conexión de red entre sistemas
- Coordinación en el planning de integración

**Siguiente paso:**
- Programar reunión técnica con equipo FONENDO
- Responder cuestionario de requisitos
- Definir arquitectura final
- Iniciar Fase 0 (preparación)

---

## 10. APÉNDICES

### A. Lenguajes por Capa

```
CAPA PRESENTACIÓN (Frontend)
├─ HTML5
├─ CSS3
├─ JavaScript (ES6+)
└─ Plantillas Django (jinja2)

CAPA APLICACIÓN (Backend)
├─ Python 3.11
├─ Django 5.2
├─ REST Framework
└─ Lógica personalizada

CAPA DATOS (Base de Datos)
├─ SQL (Oracle Dialect)
├─ PL/SQL (opcional)
└─ Vistas/Índices

CAPA HERRAMIENTAS (Procesamiento)
├─ Python (scripts)
├─ Tesseract OCR (C++)
├─ Poppler (C++)
└─ ImageMagick (C)
```

### B. Checklist Pre-Staging

Para FONENDO:
- [ ] Servidor Linux disponible
- [ ] Usuario con acceso sudo
- [ ] Oracle database accesible
- [ ] Usuario Oracle creado
- [ ] Firewall configurado
- [ ] Conectividad entre máquinas validada

Para SEEA:
- [ ] Código revisado para incompatibilidades
- [ ] Requirements.txt generado
- [ ] .env example creado
- [ ] Dockerfile disponible (opcional)
- [ ] Documentación de instalación
- [ ] Usuarios de prueba creados

### C. Contactos Sugeridos

```
Equipo SEEA
├─ Arquitecto: [Nombre/Email]
├─ Lead Developer: [Nombre/Email]
└─ DBA: [Nombre/Email]

Equipo FONENDO
├─ Arquitecto: [Solicitar]
├─ DevOps Lead: [Solicitar]
└─ DBA: [Solicitar]

Grupo de Coordinación
└─ Reunión semanal, mismos participantes
```

---

**Documento preparado para ser consultivo**  
**Solicita orientación de FONENDO, no propone soluciones**  
**Próximo paso: Reunión de inicio técnica**
