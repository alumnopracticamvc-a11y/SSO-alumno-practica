# 📊 ANÁLISIS: VERSIÓN SIMPLIFICADA EN PHP/LARAVEL

**Fecha:** 9 Abril 2026  
**Escenario:** Reescribir SEEA simplificado en Laravel para integración con FONENDO  
**Funcionalidades reducidas:** Solo protocolos + indicadores básicos + aprobación

---

## 1. FUNCIONALIDADES SIMPLIFICADAS

### ✅ QUÉ SE MANTIENE

| Módulo | Funcionalidad | Complejidad |
|--------|---------------|-------------|
| **Protocolos** | Upload PDF + asignar ámbito | Baja |
| **Indicadores** | Crear indicadores simples + cumple/no cumple | Baja |
| **Evaluaciones** | Revisar + aprobar/rechazar | Baja |
| **Usuarios** | 2 roles: Encargado hospital + Evaluador | Baja |
| **Reportes** | Listado básico de cumplimiento | Baja |

### ❌ QUÉ SE ELIMINA

| Módulo Eliminado | Razón | Impacto |
|------------------|--------|---------|
| **OCR/PDF Processing** | Complejo en PHP | -50% código |
| **Fórmulas Indicadores** | Lógica compleja | -30% código |
| **API REST Completa** | Solo endpoints básicos | -40% código |
| **Auditoría Completa** | Logs simples | -20% código |
| **Reportes Avanzados** | Solo listas básicas | -25% código |
| **Multi-rol Complejo** | Solo 2 roles | -15% código |

---

## 2. ESTIMACIÓN DE DESARROLLO

### 2.1 Líneas de Código Estimadas

| Componente | LOC Estimado | Notas |
|------------|-------------|-------|
| **Modelos** | 800 | Hospital, Protocolo, Indicador, Evaluacion |
| **Controladores** | 1200 | CRUD básico + upload |
| **Vistas Blade** | 1500 | Formularios + listados |
| **Routes** | 200 | 10-15 rutas |
| **Migrations** | 400 | 8-10 tablas |
| **Tests** | 600 | Unit + feature básicos |
| **Config/Auth** | 300 | 2 roles simples |
| **TOTAL** | **~5,000 LOC** | vs 9,200 Django original |

**Reducción: ~45% menos código**

### 2.2 Timeline Estimado

```
Semana 1: Setup Laravel + BD + auth básica
Semana 2: Modelos + migrations + relaciones
Semana 3: Upload protocolos + asignación ámbito
Semana 4: Sistema indicadores simples
Semana 5: Workflow aprobación evaluador
Semana 6: UI/UX + testing básico
Semana 7: Integración FONENDO + deployment

TOTAL: 7 semanas (vs 24 semanas versión completa)
```

### 2.3 Equipo Necesario

- **1 Desarrollador Full-stack PHP** (tú)
- **0 Diseñador UI** (usa Bootstrap default)
- **0 DevOps** (deploy en servidor FONENDO existente)

---

## 3. ARQUITECTURA SIMPLIFICADA

### 3.1 Base de Datos

```sql
-- Tablas principales (8 tablas vs 52 originales)
CREATE TABLE hospitales (id, nombre, encargado_id);
CREATE TABLE protocolos (id, hospital_id, archivo_pdf, ambito, estado, fecha_subida);
CREATE TABLE indicadores (id, protocolo_id, nombre, descripcion, cumple BOOLEAN);
CREATE TABLE evaluaciones (id, protocolo_id, evaluador_id, aprobado BOOLEAN, comentarios);
CREATE TABLE users (id, name, email, role); -- role: 'encargado' | 'evaluador'
```

### 3.2 Flujo de Usuario

```
Encargado Hospital:
1. Login
2. Sube PDF protocolo
3. Selecciona ámbito (DP, GLC, etc.)
4. Ve estado de aprobación

Evaluador (Calidad):
1. Login
2. Revisa protocolos pendientes
3. Aprueba/rechaza
4. Crea indicadores simples
5. Marca cumplimiento
```

### 3.3 Integración con FONENDO

**Opción A: Módulo PHP en FONENDO**
- Agregar rutas en FONENDO que incluyan SEEA
- Compartir BD Oracle
- Single sign-on (SSO) si es posible

**Opción B: Subdominio**
- seea.serviciosalud.cl
- BD compartida
- Auth separado (más simple)

---

## 4. VENTAJAS DE ESTA VERSIÓN

### ✅ Más Viable para TI

- **Stack conocido:** PHP/Laravel = mismo que FONENDO
- **BD compartida:** Oracle existente
- **Deployment simple:** En servidor Apache existente
- **Mantenimiento:** Equipo PHP de TI puede mantener

### ✅ Desarrollo Más Rápido

- **45% menos código**
- **Funcionalidades probadas:** Solo lo esencial
- **Sin OCR complejo:** Upload simple de PDFs
- **Sin fórmulas:** Solo cumple/no cumple

### ✅ Menos Riesgos Técnicos

- **No OCR:** Elimina 50% de complejidad
- **No API compleja:** Endpoints básicos
- **No reportes avanzados:** Listas simples
- **Auth simple:** 2 roles fijos

---

## 5. DESVENTAJAS

### ⚠️ Funcionalidad Reducida

- **No OCR automático:** Manual assignment de ámbitos
- **Indicadores simples:** No fórmulas complejas
- **No reportes avanzados:** Solo listas básicas
- **No auditoría completa:** Logs mínimos

### ⚠️ Escalabilidad Limitada

- **Si crece:** Tendrá que reescribir funcionalidades eliminadas
- **Mantenimiento:** Código más "artesanal" vs framework robusto

### ⚠️ Dependencia de TI

- **Deployment:** TI debe aprobar cada cambio
- **BD:** Compartida = menos control sobre schema
- **Updates:** Framework updates dependen de TI

---

## 6. COSTO-BENEFICIO

### Costos

| Ítem | Costo | Notas |
|------|-------|-------|
| **Desarrollo** | $4,000-6,000 | 7 semanas @ $800/semana |
| **Testing** | $1,000-1,500 | 1 semana QA |
| **Deployment** | $500-1,000 | Config + docs |
| **TOTAL** | **$5,500-8,500** | One-time |

### Beneficios

✅ **Aceptación TI:** Alta probabilidad  
✅ **Timeline:** 7 semanas vs 6+ meses versión completa  
✅ **Mantenibilidad:** Equipo TI puede mantener  
✅ **Integración:** Directa con FONENDO  

### ROI

- **Break-even:** ~7 meses (vs 17 años de infraestructura cloud)
- **Valor:** Sistema funcional vs nada
- **Riesgo:** Bajo (funcionalidades probadas)

---

## 7. RIESGOS Y MITIGACIÓN

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|-------------|---------|------------|
| **TI cambia requisitos** | Media | Alto | Desarrollo iterativo + demos semanales |
| **BD Oracle conflictos** | Baja | Medio | Schema separado + testing temprano |
| **Auth FONENDO complejo** | Media | Medio | Auth separado inicialmente |
| **Performance con PDFs** | Baja | Bajo | Optimización storage + CDN si needed |
| **Mantenimiento futuro** | Media | Medio | Documentación + training TI |

---

## 8. RECOMENDACIÓN

### ✅ **SÍ, HAZLO** si:

- TI insiste en PHP/Laravel
- Necesitas versión funcional rápido
- Puedes vivir con funcionalidades reducidas
- El proyecto debe estar en producción en 2-3 meses

### ⚠️ **NO LO HAGAS** si:

- Necesitas OCR automático
- Indicadores con fórmulas complejas
- Reportes avanzados
- API para integraciones futuras
- Escalabilidad a múltiples regiones

### 🎯 **Plan de Acción Recomendado**

1. **Reunión con TI:** Presenta esta versión simplificada
2. **Aprobación:** Si dicen sí, comienza desarrollo
3. **Iterativo:** Desarrolla por módulos (protocolos primero)
4. **Demos:** Muestra progreso semanal
5. **Go-live:** Deployment en servidor FONENDO

---

## 9. ALTERNATIVA: LARAVEL + VUE.JS

Si quieres modernizar un poco:

- **Backend:** Laravel (PHP)
- **Frontend:** Vue.js (JavaScript moderno)
- **Ventaja:** UI más rica que Blade puro
- **Desventaja:** +2 semanas desarrollo
- **Costo adicional:** $1,000-2,000

---

## Conclusión

**Esta versión simplificada es VIABLE y RECOMENDADA** si TI requiere PHP.

- ✅ Costo razonable ($5,500-8,500)
- ✅ Timeline aceptable (7 semanas)
- ✅ Baja complejidad técnica
- ✅ Alta probabilidad de aprobación TI
- ✅ Funcional para el caso de uso básico

**Es una solución pragmática que prioriza "tener algo funcional" sobre "tener todo perfecto".**
</content>
<parameter name="filePath">c:\Users\Practicante\servicio_salud_ohiggins\docs\ANALISIS_VERSION_SIMPLIFICADA_PHP.md