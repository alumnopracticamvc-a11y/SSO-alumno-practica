# 📘 DOCUMENTO TÉCNICO - VERSIÓN RESUMIDA
## Cómo Llevar SEEA a Producción e Integrarlo con FONENDO

---

## 1. QUÉ ES SEEA

**SEEA** es una aplicación web que usan los hospitales para evaluar si cumplen con estándares de calidad.

- Desarrollada en **Python** (lenguaje de programación)
- Funciona en **Windows** actualmente (local)
- Necesita llevarse a **Linux** para usarla en internet
- Necesita integrarse con **FONENDO** (sistema de FONEDO regional)

---

## 2. CON QUÉ ESTÁ HECHA

### Lenguajes Principales:
- **Python** → El corazón del sistema (backend)
- **HTML/CSS/JavaScript** → Lo que ves en la pantalla (frontend)
- **SQL** → Para hablar con la base de datos Oracle

### Herramientas Principales:
- **Django** → Framework que usa Python (como el "motor" de la web)
- **Bootstrap** → Para que se vea bonito en móvil y computadora
- **Tesseract** → Lee texto en PDF escaneados (OCR)
- **Oracle** → La base de datos donde se guardan los datos

---

## 3. QUÉ NECESITO PARA SUBIRLO A INTERNET

### Servidor (computadora en la nube):
- **Linux** (Ubuntu o similar) - NO Windows
- **4-8 núcleos** de procesador
- **8-16 GB** de memoria
- **100-500 GB** de disco duro

### Software que debe estar instalado en el servidor:
- Python 3.11
- Nginx (web server)
- Gunicorn (ejecuta aplicación)
- Oracle Database o acceso a Oracle
- Tesseract (para leer PDFs escaneados)
- Certificado SSL (para acceso seguro HTTPS)

### Red:
- Dominio público (ej: seea.salud.cl)
- Puertos 80 y 443 abiertos
- Conectividad a base de datos Oracle

---

## 4. EL PROBLEMA: WINDOWS vs LINUX

### Hoy (Windows):
- SEEA está en mi computadora Windows
- Rutas así: `C:\Users\`
- Tesseract en `C:\Program Files\Tesseract\`

### Mañana (Linux):
- SEEA estará en servidor Linux (internet)
- Rutas así: `/home/`
- Tesseract en `/usr/bin/tesseract`

### La Solución:
✅ El código está bien hecho - no depende de Windows  
✅ Solo necesito cambiar rutas y variables de entorno  
✅ Es un cambio normal y simple  

---

## 5. QUÉ ES UN AMBIENTE DE STAGING

**Staging** = Una copia de SEEA en un servidor, antes de producción.

### Para qué sirve:
- Probar que SEEA funciona en Linux
- Probar que SEEA puede hablar con FONENDO
- Encontrar y arreglar problemas
- No afecta a usuarios reales

### Cómo se ve:
```
SERVIDOR STAGING
├─ Sistema SEEA completo
├─ Base de datos de prueba (no datos reales)
├─ Accesible desde FONENDO para tests
└─ Se puede reiniciar/limpiar sin problema
```

---

## 6. PREGUNTAS PARA FONENDO

### Sobre Infraestructura:
1. **¿Tienen servidor Linux donde instalar?**
2. **¿Tenemos acceso a base de datos Oracle?**
3. **¿Cómo me conecto desde mi computadora para trabajar?**

### Sobre Integración:
4. **¿Cómo se integra SEEA con FONENDO?** (¿API REST?)
5. **¿Los usuarios son los mismos en ambos sistemas o separados?**
6. **¿Qué datos me pide FONENDO de SEEA?**

### Sobre Operación:
7. **¿Quién administra el servidor (FONENDO o nosotros)?**
8. **¿Cuántos usuarios van a usar SEEA simultáneamente?**
9. **¿Cuándo puedo hacer mantenimiento?**

---

## 7. PLAN: CÓMO PROCEDER

### Semanas 1-2: PREGUNTAS
- FONENDO responde las 9 preguntas
- Definimos cómo será la integración

### Semanas 3-4: PREPARACIÓN
- Reviso el código para que funcione en Linux
- Preparo archivos de configuración

### Semanas 5-6: STAGING
- FONENDO me da acceso a servidor + BD
- Instalo SEEA en staging
- Valido que funciona

### Semanas 7-8: TESTS
- FONENDO y yo hacemos tests de integración
- Validamos API
- Probamos bajo carga

### Semanas 9-10: PRODUCCIÓN
- Instalo en servidor final
- Migro datos reales
- Los usuarios empiezan a usar

---

## 8. LO IMPORTANTE

✅ **SEEA está listo.** El código está bien hecho.  
✅ **No hay problema Windows/Linux.** El cambio es simple.  
✅ **Necesitamos respuestas de FONENDO.** Sin ellas no podemos avanzar.  
✅ **Staging primero.** Probamos antes de ir a producción.  

---

## 9. PRÓXIMO PASO

**Enviar este documento + las 9 preguntas a FONENDO**

Decirles:
> "¿Pueden responder estas 9 preguntas para que definamos cómo proceder?"

---

**Documento preparado para ser simple y directo**
