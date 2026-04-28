# 📋 PLAN DE TRABAJO - 5 DELIVERABLES
**Sistema de Gestión Documental para Acreditación en Salud**  
**Red de O'Higgins**

---

## 📌 OBJETIVO
Entregar documentación técnica y de usuario completa para el sistema informático de gestión de indicadores de calidad y seguridad hospitalaria.

---

## 📊 ESTRUCTURA DE ENTREGABLES

### 1️⃣ MANUAL DE INSTALACIÓN
**Archivo:** `MANUAL_INSTALACION.md`  
**Destinatarios:** Equipo de TI / DevOps  
**Contenido:**
- ✅ Requisitos del sistema (SO, Python, BD)
- ✅ Preparación del entorno
- ✅ Instalación de dependencias
- ✅ Configuración de variables de entorno
- ✅ Migración de BD
- ✅ Carga de datos iniciales
- ✅ Pruebas post-instalación
- ✅ Guía de producción vs desarrollo
- ✅ Troubleshooting común

**Secciones:**
1. Requisitos previos
2. Clonación y configuración inicial
3. Instalación de dependencias Python
4. Configuración de BD (SQLite/Oracle)
5. Variables de entorno
6. Ejecución de migraciones
7. Carga de datos iniciales
8. Pruebas de instalación
9. Deployment en servidor
10. Monitoreo y logs

---

### 2️⃣ INSTRUCTIVOS DE USO (Consolidados)
**Archivo:** `INSTRUCTIVO_USO_CONSOLIDADO.md`  
**Destinatarios:** Administradores, Evaluadores, Encargados  
**Contenido:**
- ✅ Introducción y acceso al sistema
- ✅ Roles y permisos por tipo de usuario
- ✅ Gestión de hospitales y usuarios (Admin)
- ✅ Creación y gestión de indicadores
- ✅ Protocolos y documentación
- ✅ Evaluaciones paso a paso
- ✅ Generación de reportes
- ✅ FAQs y solución de problemas

**Tres guías separadas:**
1. **Guía del Administrador** - Gestión de usuarios, hospitales, indicadores
2. **Guía del Evaluador** - Crear y registrar evaluaciones
3. **Guía del Encargado** - Gestión de protocolos y documentos

---

### 3️⃣ MODELO DE BASE DE DATOS
**Archivo:** `MODELO_BASE_DATOS.md` + Diagrama ER  
**Contenido:**
- ✅ Diagrama Entidad-Relación (ER)
- ✅ Descripción de cada tabla
- ✅ Relaciones y cardinalidades
- ✅ Claves primarias y foráneas
- ✅ Índices y optimizaciones
- ✅ Integridad referencial
- ✅ Vista SQL (CREATE TABLE statements)

**Tablas principales:**
- `Hospital` - Información de hospitales
- `Ambito` - Ámbitos de evaluación (DP, CAL, GCL, etc.)
- `Estandar` - Características/estándares
- `Evaluacion` - Registros de evaluaciones
- `PuntoVerificacion` - Detalles de evaluación
- `User` (auth) - Usuarios del sistema
- `AuditLog` - Registro de cambios

---

### 4️⃣ DICCIONARIO DE DATOS
**Archivo:** `DICCIONARIO_DATOS.md`  
**Contenido:**
- ✅ Definición de cada campo en cada tabla
- ✅ Tipo de dato (VARCHAR, INT, DECIMAL, etc.)
- ✅ Restricciones (NOT NULL, UNIQUE, etc.)
- ✅ Rango/Dominio de valores
- ✅ Ejemplos de datos
- ✅ Formato de entrada
- ✅ Validaciones especiales

**Formato por tabla:**
| Campo | Tipo | Nulable | Descripción | Ejemplo | Validaciones |
|-------|------|---------|-------------|---------|--------------|

---

### 5️⃣ DIAGRAMA DE PROCESOS
**Archivo:** `DIAGRAMA_PROCESOS.md` + Imágenes Mermaid  
**Contenido:**
- ✅ Proceso de Autenticación
- ✅ Proceso de Creación de Indicadores
- ✅ Proceso de Evaluación
- ✅ Proceso de Generación de Reportes
- ✅ Proceso de Gestión de Usuarios
- ✅ Flujo de Permisos por Rol

---

## 📅 CRONOGRAMA

| Fase | Deliverable | Duración | Estado |
|------|-------------|----------|--------|
| 1 | Manual de Instalación | 2-3 días | ⏳ Próximo |
| 2 | Instructivos de Uso | 2-3 días | Pendiente |
| 3 | Modelo de BD | 1-2 días | Pendiente |
| 4 | Diccionario de Datos | 1-2 días | Pendiente |
| 5 | Diagrama de Procesos | 1-2 días | Pendiente |
| - | **TOTAL** | **~9 días** | - |

---

## 🎯 CRITERIOS DE ACEPTACIÓN

### Manual de Instalación ✅
- [ ] Instalación completa sin errores
- [ ] BD cargada correctamente
- [ ] Datos iniciales importados
- [ ] Sistema accesible en navegador
- [ ] Tests ejecutándose correctamente

### Instructivos de Uso ✅
- [ ] Cubre todos los flujos principales
- [ ] Ejemplos reales con capturas
- [ ] Paso a paso claro
- [ ] Problemas comunes documentados
- [ ] Accesible para usuarios no técnicos

### Modelo de BD ✅
- [ ] Diagrama ER completo
- [ ] Todas las tablas documentadas
- [ ] Relaciones correctas
- [ ] DDL statements generados
- [ ] Validado contra modelos Django

### Diccionario de Datos ✅
- [ ] Todos los campos documentados
- [ ] Ejemplos de valores reales
- [ ] Validaciones especificadas
- [ ] Rangos/dominios claros
- [ ] Formato de entrada definido

### Diagrama de Procesos ✅
- [ ] Flujos principales capturados
- [ ] Decisiones y bifurcaciones claras
- [ ] Roles y responsabilidades
- [ ] Puntos de entrada/salida
- [ ] Legible y profesional

---

## 📂 ARCHIVOS A CREAR

```
📁 Raíz del proyecto
├── MANUAL_INSTALACION.md
├── INSTRUCTIVO_USO_CONSOLIDADO.md
├── INSTRUCTIVO_ADMIN.md
├── INSTRUCTIVO_EVALUADOR.md
├── INSTRUCTIVO_ENCARGADO.md
├── MODELO_BASE_DATOS.md
├── DICCIONARIO_DATOS.md
├── DIAGRAMA_PROCESOS.md
├── DIAGRAMAS/
│   ├── er_diagram.png
│   ├── proceso_autenticacion.png
│   ├── proceso_evaluacion.png
│   ├── proceso_reportes.png
│   └── flujo_permisos.png
└── PLAN_TRABAJO_DELIVERABLES.md (este archivo)
```

---

## 🔍 NOTAS IMPORTANTES

1. **Documentación Existente:** Se aprovechará:
   - `INSTRUCTIVO_COMPLETO_SISTEMA.md`
   - `INSTRUCTIVO_USO_SISTEMA.md`
   - `ARQUITECTURA_INDICADORES.md`

2. **Tecnologías del Proyecto:**
   - Framework: Django 3.2+
   - BD: SQLite (dev) / Oracle (prod)
   - Front-end: HTML/CSS/JavaScript
   - Usuarios: Sistema auth nativo Django

3. **Convenciones:**
   - Código para ejemplos
   - Tablas markdown para diccionarios
   - Diagramas Mermaid para procesos
   - Capturas de pantalla para guías

---

## ✨ PRÓXIMOS PASOS

1. ✅ Plan aprobado (ESTE DOCUMENTO)
2. ⏳ Iniciar Fase 1: Manual de Instalación
3. ⏳ Fase 2: Instructivos de Uso
4. ⏳ Fase 3: Modelo de BD
5. ⏳ Fase 4: Diccionario de Datos
6. ⏳ Fase 5: Diagrama de Procesos

---

**Elaborado por:** GitHub Copilot  
**Fecha:** 28 de Abril, 2026  
**Estado:** 🟢 Plan Inicial Completado - Listo para Ejecución
