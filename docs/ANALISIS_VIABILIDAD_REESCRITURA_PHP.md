# 📊 ANÁLISIS DE VIABILIDAD: REESCRITURA DEL PROYECTO EN PHP

**Fecha:** 9 Abril 2026  
**Contexto:** Rechazo de TI a Django por infraestructura nueva. Evaluación de alternativa PHP.  
**Objetivo:** Determinar si reescribir en PHP es viable y en cuánto tiempo.

---

## 1. ESTADO ACTUAL DEL PROYECTO DJANGO

### Complejidad Medida

| Métrica | Valor | Notas |
|---------|-------|-------|
| **Modelos** | ~16 | Hospital, Ambito, Estandar, Evaluacion, Protocolo, Indicador, etc. |
| **Migraciones** | 41+ | Indica evolución y cambios de schema |
| **Vistas/ViewSets** | ~25+ | REST API + vistas HTML tradicionales |
| **Serializers** | ~15+ | Una por modelo + variantes Detail |
| **Endpoint API** | 60+ | CRUD completo + acciones custom |
| **Tablas BD** | 52 | Schema normalizado con índices |
| **Custom Fields** | 3+ | OracleJSONField personalizado |
| **Lógica OCR** | 1500+ líneas | `pdf_extractor.py` + `pdf_utils.py` + Tesseract |
| **Manejo de Archivos** | ~500 líneas | Upload, versioning, storage |
| **Lógica de Negocios** | 2000+ líneas | Cálculos de indicadores, auditoría, reglas de evaluación |
| **Tests** | Presentes | unittest/pytest en varios módulos |
| **Coverage** | ~70% | Funcionalidad core testada |

---

## 2. ANÁLISIS: ¿REESCRIBIR EN PHP?

### 2.1 Pros de Reescribir en PHP

✅ **Integración Directa con FONENDO**
- FONENDO está en PHP/Apache
- No necesitaría máquinas nuevas (reutilizado del servidor existente)
- No habría fricción política con TI
- Menos costos de infraestructura (argumento que TI usa)

✅ **Facilidad Operacional**
- TI ya gestiona PHP
- No necesita nuevo "ambiente de ejecución"
- Deployment más simple (solo recargar PHP)
- Logging y monitoring existente en FONENDO

✅ **Mantenibilidad Futura**
- Un único stack tecnológico en la región
- TI podría mantenerlo después sin aprender Django
- Menos fricción con operaciones

---

### 2.2 Contras de Reescribir en PHP

❌ **Inversión de Tiempo Masiva**

| Componente | Django LOC | PHP LOC Estimado | Factor |
|-----------|-----------|-----------------|--------|
| **Modelos + ORM** | 1200 | 2500 | 2.0x (menos built-in en PHP) |
| **API REST** | 1500 | 3500 | 2.3x (no DRF, manejo manual) |
| **Vistas HTML** | 2000 | 3000 | 1.5x (Blade/Twig similar) |
| **Lógica en Vistas** | 1800 | 2500 | 1.4x |
| **OCR/PDF** | 1500 | 1500 | 1.0x (libraries similares) |
| **Tests** | 800 | 1200 | 1.5x (menos helpers) |
| **Deployment/Config** | 400 | 600 | 1.5x |
| **TOTAL** | ~9200 | ~15800 | **1.7x promedio** |

**Total estimated:** ~15,800 líneas vs 9,200 actuales

❌ **Decisiones Arquitectónicas Complejas**

Tendrías que elegir:
- **Framework:** Laravel (pesado), Symfony (pesado), Slim (tiny, más trabajo), Fat-Free Framework
- **Recomendación:** Laravel (es lo más cercano a Django en features) pero ~30% código adicional

❌ **Pérdida de Funcionalidad Robusta**

| Feature | Django | PHP | Risk |
|---------|--------|-----|------|
| **ORM Migrations** | Excelente | Regular (Laravel migrations OK, pero menos robusto) | Medio |
| **Type Hints** | Sí (Python 3.11) | Sí (PHP 7.4+) pero menos integrado | Bajo |
| **Async Support** | Celery/Redis | No nativo | Alto |
| **Testing Framework** | pytest/unittest | PHPUnit es básico | Medio |
| **Validación** | Django Forms + validators | Symfony Validator o manual | Medio-Alto |
| **Query Optimization** | select_related/prefetch | Menos control fino | Medio |
| **CORS/Security Middleware** | Excelente built-in | Manual o librerías extras | Medio |

❌ **Riesgo de Calidad de Código**

- Django proporciona estructura forzada (models, views, serializers bien definido)
- PHP permite código spaghetti si no hay disciplina
- Sin la estructura de DRF, fácil crear endpoints inconsistentes
- OCR complexity + PHP = menos type safety, más bugs

❌ **Timing y Realismo**

Estimación honesta:

```
Preparación/Design:           1-2 semanas
Modelos + ORM:                3-4 semanas  
API REST endpoints:           4-5 semanas
Vistas HTML + formularios:    2-3 semanas
Lógica de negocios:           3-4 semanas
OCR/PDF handling:             2-3 semanas
Testing + QA:                 2-3 semanas
Deployment + Docs:            1-2 semanas
─────────────────────────────────────
TOTAL:                         18-26 semanas (4-6 meses)
```

**VS el estado actual:**
- Proyecto Django: ~6 meses (ya completado)
- Reescritura PHP: 4-6 meses adicionales
- **Total: 10-12 meses = 1 año de trabajo**

---

### 2.3 Probadas Técnicas Ahora más Complicadas en PHP

#### A. Procesamiento de PDFs con OCR

**Django:**
```python
# pdfplumber + pytesseract + PIL = integración limpia
import pdfplumber
from pdf2image import convert_from_path
import pytesseract

def extract_pdf(path):
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()  # Nativo si es PDF digital
```

**PHP alternativa:**
```php
// Requiere llamadas a CLI + gestión manual de procesos
// No hay pdfplumber equivalente de calidad
$command = "pdftotext -layout {$path} -";  // Necesita instalación
$text = shell_exec($command);

// Para Tesseract también es shell_exec
// Más frágil, menos control, más limpieza de recursos
```

**Impacto:** OCR será 2-3x más complejo en PHP.

#### B. Lógica de Indicadores Complejos

**Django:**
```python
# QuerySet + annotations = código limpio y optimizado
from django.db.models import F, Q, Count, Sum

Indicador.objects.annotate(
    cumplimiento=Sum('evaluacionindicador__valor') / Count('evaluacionindicador')
).filter(hospital=h)
```

**PHP:**
```php
// Probablemente SQL manual o Eloquent queries largas
$indicators = DB::table('indicador')
    ->select('*', DB::raw('SUM(...) / COUNT(...) as cumplimiento'))
    ->where('hospital_id', $hospitalId)
    ->get();
// Menos seguro contra SQL injection sin ORM disciplinado
```

**Impacto:** Reportes y dashboards serán más difíciles de mantener.

---

## 3. OPCIONES VIABLES

### Opción A: Continuar con Django + Integración API (RECOMENDADO)

**Ventajas:**
- ✅ Ya está hecho y funciona
- ✅ Código de calidad
- ✅ Arquitectura moderna
- ✅ Mantenible a largo plazo
- ✅ API REST para integración limpia con FONENDO

**Desventajas:**
- ❌ Costo de infraestructura en OCI ($30-50/mes mínimo)
- ❌ Fricción política con TI
- ❌ Requiere aprobación arquitectónica

**Costo aproximado:**
- 1 compute instance: $10-20/mes
- 1 DB Oracle: $50-100/mes (Autonomous DB)
- Total: $60-120/mes = ~$720-1440/año

**Argumento a TI:** 
> "El costo de infraestructura es menor que 1 semana de salario de desarrollador. La integración vía API es estándar en arquitecturas modernas. FONENDO puede consumir endpoints REST de SEEA sin cambios internos."

---

### Opción B: Reescribir en PHP (NO RECOMENDADO)

**Ventajas:**
- ✅ Zero new infrastructure
- ✅ TI feliz
- ✅ Una solución "integrada"

**Desventajas:**
- ❌ 4-6 meses de trabajo adicional
- ❌ Código menos robusto (PHP es less type-safe)
- ❌ Mantenimiento más difícil
- ❌ Pruebas + QA = otros 2-3 meses
- ❌ Riesgo de fallos críticos en OCR/lógica

**Costo real:**
- Tu tiempo: 4-6 meses
- Salary: ~$2000-3000/mes
- **Total directo: $8,000-18,000**
- Plus: Testing, deployment, documentación = +$3,000-5,000
- **Total: $11,000-23,000 en salarios**

Vs infraestructura: $1,440/año. **La reescritura en PHP cuesta 8-16x más.**

---

### Opción C: Híbrida - PHP + Django Desacoplado (ALTERNATIVA)

**Idea:**
- Empaquetar Django en contenedor Docker
- Ejecutarlo en máquina virtual dentro del datacenter de TI (no cloud)
- FONENDO (PHP) llama a API REST de SEEA (Django)
- Cero cambios a FONENDO

**Ventajas:**
- ✅ Preserva Django
- ✅ Integración aún es vía API (estándar)
- ✅ VM local = menos fricción que cloud
- ✅ Menor costo (VM local vs OCI)

**Desventajas:**
- ❌ Aún requiere aprobación TI para VM nueva
- ⚠️ Pero es más "integrado" que OCI

**Costo:** ~$5-10/mes si es VM local (no cloud)

---

## 4. RECOMENDACIÓN FINAL

### Para ti (el desarrollador):

**NO reescribas en PHP.** Razones:

1. **ROI negativo:**
   - 4-6 meses de trabajo
   - Código menos robusto
   - Terminas con producto inferior

2. **Mejor estrategia:**
   - Presenta Opción A o C a TI
   - Muestras cálculo de costos vs tiempo
   - Argumentas que API REST es estándar industria
   - Ofreces documentación técnica para integradores

3. **Si TI insiste:**
   - Pide que ELLOS hagan la reescritura en PHP (es SU infraestructura)
   - Deja el Django como reference implementation
   - Negocia que TI contrate otro dev para PHP

---

### Para TI (si lo presenta):

**Propuesta de Integración:** 

```
SEEA (Django) en OCI
        ↓ HTTPS
        ↓ REST API Endpoints
        ↓ Autenticación Token
        ↓
FONENDO (PHP) en Apache Local
        │
        └─→ Consume evaluaciones, indicadores, reportes
            Sin modificar código PHP existente
```

**Costos:**
- SEEA hosting: $60-120/mes
- Integración API: 2-3 semanas de desarrollo
- Mantenimiento: 1 dev Python part-time

**Vs reescritura total:**
- PHP rewrite: $11,000-23,000 one-time
- Riesgo: Producto inferior
- Timeline: 6+ meses

---

## 5. MATRIZ DE DECISIÓN

| Criterio | Django en OCI | PHP Rewrite | PHP + Django Local |
|----------|---|---|---|
| **Costo Infra** | $$$$ | $ | $$ |
| **Tiempo Desarrollo** | ✅ 0 (hecho) | ❌❌ 24 semanas | ✅ 2-3 semanas |
| **Calidad Código** | ✅✅ Alta | ⚠️ Media-Baja | ✅✅ Alta |
| **Mantenibilidad** | ✅✅ Excelente | ⚠️ Media | ✅✅ Excelente |
| **OCR Robusto** | ✅ Sí | ⚠️ Probemo | ✅ Sí |
| **Escalabilidad** | ✅ Fácil | ⚠️ Difícil | ✅ Fácil |
| **Integración FONENDO** | ✅ API REST | ✅ Integrado | ✅ API REST |
| **Fricción TI** | ❌ Alta | ✅ Baja | ⚠️ Media |
| **Total ROI** | ✅ Positivo | ❌ Negativo | ✅ Positivo |

---

## 6. PRÓXIMOS PASOS RECOMENDADOS

### Paso 1: Presenta a TI
- Envía este análisis
- Muestra cálculo de tiempo/costo
- Propone integración vía API REST como estándar

### Paso 2: Negocia
- "Podemos dejar Django en infraestructura regional (VM local) vs cloud"
- "API REST permite que FONENDO siga intacto"
- "Costo de reescritura en PHP es 10x mayor que mantener en Django"

### Paso 3: Contingency
- Si TI insiste en Python local, propone eso
- Si TI insiste en PHP, pide presupuesto para reescritura (no es tu responsabilidad)

---

## Conclusión

**Reescribir en PHP = mala inversión de tiempo y recursos.**

El proyecto Django está bien arquitecturado y finalizado. Los costos de infraestructura son menores que la inversión de reescribir. La integración vía API es estándar industria para sistemas heterogéneos.

**Opción recomendada: Mantener Django + proponer integración API a TI.**
