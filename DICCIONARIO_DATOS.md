# 📖 DICCIONARIO DE DATOS
## Sistema de Gestión de Indicadores de Calidad y Seguridad Hospitalaria
**Red de O'Higgins - Acreditación en Salud**

---

## 📋 TABLA DE CONTENIDOS

1. [Introducción](#introducción)
2. [Tabla HOSPITAL](#tabla-hospital)
3. [Tabla AMBITO](#tabla-ambito)
4. [Tabla ESTANDAR](#tabla-estandar)
5. [Tabla ELEMENTOMEDIBLE](#tabla-elementomedible)
6. [Tabla EVALUACION](#tabla-evaluacion)
7. [Tabla PUNTOVERIFICACION](#tabla-puntoverificacion)
8. [Tabla PROTOCOLO](#tabla-protocolo)
9. [Tabla AUDITLOG](#tabla-auditlog)
10. [Validaciones Globales](#validaciones-globales)

---

## 📌 INTRODUCCIÓN

Este documento especifica **EXACTAMENTE** qué tipo de datos debe llevar cada campo, qué valores son válidos, ejemplos reales y cómo se validan.

**Convenciones:**
- **PK** = Clave Primaria (generada automáticamente)
- **FK** = Clave Foránea (referencia a otra tabla)
- **NOT NULL** = Campo obligatorio
- **UNIQUE** = No puede haber duplicados

---

## 🏥 TABLA: `HOSPITAL`

**Descripción:** Hospitales de la Red de O'Higgins

**Propósito:** Almacenar datos centrales de cada hospital participante en el sistema

### Campos Detallados

#### Campo: `id`
- **Tipo de Dato:** INT (Entero)
- **Nulable:** NO
- **Clave:** PRIMARY KEY (Automático)
- **Rango:** 1 - 2,147,483,647
- **Ejemplo:** `1`, `15`, `42`
- **Descripción:** Identificador único del hospital
- **Validaciones:** Auto-generado por BD

#### Campo: `nombre`
- **Tipo de Dato:** VARCHAR(150)
- **Nulable:** NO
- **Único:** SÍ (no puede haber dos hospitales con mismo nombre)
- **Longitud Mínima:** 1 carácter
- **Longitud Máxima:** 150 caracteres
- **Ejemplo:** `"Hospital Central Rancagua"`, `"Hospital Regional O'Higgins"`
- **Formato:** Texto libre, mayúsculas/minúsculas permitidas
- **Validaciones:**
  - ✓ Debe ser único
  - ✓ No puede estar vacío
  - ✓ Se sugiere usar nombres descriptivos

#### Campo: `comuna`
- **Tipo de Dato:** VARCHAR(100)
- **Nulable:** NO
- **Longitud Máxima:** 100 caracteres
- **Ejemplo:** `"Rancagua"`, `"San Vicente"`, `"Litueche"`
- **Descripción:** Comuna donde está ubicado el hospital
- **Validaciones:** 
  - ✓ Debe corresponder a comunas de Región de O'Higgins
  - ✓ No puede estar vacío

#### Campo: `nivel_complejidad`
- **Tipo de Dato:** VARCHAR(50)
- **Nulable:** NO
- **Valores Permitidos:** `'baja'`, `'media'`, `'alta'`
- **Valor por Defecto:** `'baja'`
- **Ejemplo:** `"media"`, `"alta"`, `"baja"`
- **Descripción:** Nivel de complejidad del hospital
- **Validaciones:**
  - ✓ SOLO tres opciones permitidas
  - ✓ Debe estar en minúsculas
  - ✗ NO se permite "MEDIA", "Media", etc.
- **Referencia:** Según DEIS

#### Campo: `codigo_deis`
- **Tipo de Dato:** VARCHAR(20)
- **Nulable:** SÍ (opcional)
- **Longitud Máxima:** 20 caracteres
- **Ejemplo:** `"DEIS001"`, `"130011"`, `"100020"`
- **Descripción:** Código DEIS del Ministerio de Salud
- **Validaciones:**
  - ✓ Alfanumérico (letras + números)
  - ✓ Puede estar vacío si no se conoce

#### Campo: `numero_acreditaciones`
- **Tipo de Dato:** INT (Entero sin signo)
- **Nulable:** NO
- **Valor por Defecto:** `0`
- **Rango Válido:** 0 - 99
- **Ejemplo:** `3`, `1`, `0`, `5`
- **Descripción:** Cantidad de acreditaciones que tiene el hospital
- **Validaciones:**
  - ✓ Debe ser >= 0
  - ✓ Típicamente entre 0 y 10

#### Campo: `direccion`
- **Tipo de Dato:** TEXT (hasta 4000 caracteres)
- **Nulable:** SÍ (opcional)
- **Ejemplo:** `"Avenida Libertador 1500, Rancagua, Región O'Higgins"`
- **Descripción:** Dirección física del hospital
- **Validaciones:**
  - ✓ Texto libre
  - ✓ Puede estar vacío

#### Campo: `activo`
- **Tipo de Dato:** BOOLEAN (1 = SÍ, 0 = NO)
- **Nulable:** NO
- **Valor por Defecto:** `true` (1)
- **Valores Permitidos:** `true` (1) o `false` (0)
- **Ejemplo:** `true`, `false`
- **Descripción:** Indica si el hospital está activo en el sistema
- **Validaciones:**
  - ✓ SOLO valores booleanos
  - ✓ `true` = Hospital activo (visible en el sistema)
  - ✓ `false` = Hospital inactivo (oculto, pero histórico preservado)

---

## 🎯 TABLA: `AMBITO`

**Descripción:** Ámbitos de evaluación (DP, GCL, CAL, etc.)

### Campos Detallados

#### Campo: `id`
- **Tipo:** INT
- **Nulable:** NO
- **Clave:** PRIMARY KEY (Automático)
- **Descripción:** Identificador único del ámbito

#### Campo: `nombre`
- **Tipo:** VARCHAR(200)
- **Nulable:** NO
- **Ejemplo:** `"Dirección y Planificación"`, `"Gestión de Calidad"`
- **Validaciones:** No vacío

#### Campo: `sigla`
- **Tipo:** VARCHAR(10)
- **Nulable:** SÍ
- **Ejemplo:** `"DP"`, `"GCL"`, `"CAL"`, `"AOC"`, `"GCT"`
- **Formato:** 2-3 caracteres en mayúsculas
- **Validaciones:** Alfanumérico, generalmente 2-3 caracteres

#### Campo: `tipo`
- **Tipo:** VARCHAR(20)
- **Nulable:** NO
- **Valores Permitidos:** `'general'` o `'especifico'`
- **Valor por Defecto:** `'general'`
- **Ejemplo:** `"general"` (aplica a toda la red), `"especifico"` (solo un hospital)
- **Validaciones:**
  - ✓ SOLO dos opciones
  - ✓ Minúsculas

#### Campo: `orden`
- **Tipo:** SMALLINT (0-32767)
- **Nulable:** NO
- **Valor por Defecto:** `10`
- **Rango:** 1-99 (recomendado)
- **Ejemplo:** `1`, `2`, `3`, `10`, `20`
- **Descripción:** Orden de visualización en formularios/reportes
- **Validaciones:** Número positivo para ordenar

#### Campo: `hospital_id`
- **Tipo:** INT (FK)
- **Nulable:** SÍ
- **Referencia:** `hospital.id`
- **Ejemplo:** `1` (Hospital Central), `NULL` (ámbito general)
- **Significado:**
  - `NULL` = Ámbito para toda la red
  - `1` = Ámbito específico del Hospital Central

---

## 📊 TABLA: `ESTANDAR`

**Descripción:** Estándares y características de evaluación

### Campos Detallados

#### Campo: `id`
- **Tipo:** INT
- **Clave:** PRIMARY KEY
- **Descripción:** Identificador único del estándar

#### Campo: `ambito_id`
- **Tipo:** INT (FK)
- **Nulable:** NO
- **Referencia:** `ambito.id`
- **Ejemplo:** `1` (si ambito DP)
- **Validaciones:** Debe existir ámbito referenciado

#### Campo: `componente`
- **Tipo:** VARCHAR(20)
- **Nulable:** SÍ
- **Ejemplo:** `"DP-1"`, `"GCL-2"`, `"CAL-1"`, `"AOC-3"`
- **Formato:** `SIGLA-NUMERO`
- **Descripción:** Componente principal dentro del ámbito

#### Campo: `codigo`
- **Tipo:** VARCHAR(50)
- **Nulable:** NO
- **Único:** SÍ (por hospital/red)
- **Ejemplo:** `"DP-1.1"`, `"DP-1.1.1"`, `"GCL-2.3"`
- **Formato:** `SIGLA-NUMERO.NUMERO[.NUMERO...]`
- **Descripción:** Código jerárquico único del estándar
- **Validaciones:**
  - ✓ Debe ser único dentro del ámbito
  - ✓ Generalmente 3 niveles (DP-1.1.1)

#### Campo: `descripcion`
- **Tipo:** TEXT
- **Nulable:** NO
- **Longitud Máxima:** ~4000 caracteres
- **Ejemplo:** `"Existencia de políticas, procedimientos e instructivos de la dirección o gerencia que orienten el funcionamiento de la organización."`
- **Descripción:** Descripción completa de la característica
- **Validaciones:** No vacío, descriptivo

#### Campo: `umbral_cumplimiento`
- **Tipo:** VARCHAR(50)
- **Nulable:** NO
- **Ejemplo:** `">=90%"`, `"100%"`, `">=80%"`, `">=95%"`
- **Formato:** Expresión matemática o porcentaje
- **Descripción:** Umbral mínimo de cumplimiento esperado
- **Validaciones:** Debe ser una expresión clara (>=X%)

#### Campo: `orden`
- **Tipo:** SMALLINT
- **Nulable:** NO
- **Valor por Defecto:** `0`
- **Rango:** 1-999
- **Descripción:** Orden de aparición dentro del ámbito

#### Campo: `elementos_medibles_legacy`
- **Tipo:** TEXT
- **Nulable:** SÍ
- **Descripción:** Campo antiguo (DEPRECATED)
- **Nota:** Usar `ElementoMedible` para nuevos datos

#### Campo: `puntos_verificacion`
- **Tipo:** TEXT
- **Nulable:** SÍ
- **Formato:** Tabla o lista separada por saltos de línea
- **Ejemplo:** 
  ```
  1. Documento disponible
  2. Documento actualizado (máximo 1 año)
  3. Documento difundido a personal
  4. Acceso en cada servicio
  ```
- **Descripción:** Puntos específicos a verificar

#### Campo: `obligatorio`
- **Tipo:** BOOLEAN
- **Nulable:** NO
- **Valor por Defecto:** `true`
- **Valores:** `true` (obligatorio) o `false` (complementario)
- **Descripción:** Si es obligatorio para acreditación

---

## 📝 TABLA: `ELEMENTOMEDIBLE`

**Descripción:** Elementos específicos medibles de un estándar

### Campos Detallados

#### Campo: `id`
- **Tipo:** INT
- **Clave:** PRIMARY KEY

#### Campo: `estandar_id`
- **Tipo:** INT (FK)
- **Nulable:** NO
- **Referencia:** `estandar.id`

#### Campo: `orden`
- **Tipo:** SMALLINT
- **Nulable:** NO
- **Rango:** 1-99
- **Ejemplo:** `1`, `2`, `3`
- **Descripción:** Número del elemento medible dentro del estándar

#### Campo: `texto`
- **Tipo:** TEXT
- **Nulable:** NO
- **Ejemplo:** `"Existencia de políticas documentadas"`
- **Descripción:** Descripción del elemento medible

#### Campo: `puntos_verificacion_no_aplica`
- **Tipo:** TEXT
- **Nulable:** SÍ
- **Formato:** CSV (Comma-Separated Values)
- **Ejemplo:** `"Dirección o gerencia del prestador, UPC Ad, Med"`
- **Descripción:** Áreas donde NO se aplica este elemento

#### Campo: `procedimientos_por_area`
- **Tipo:** JSON
- **Nulable:** SÍ
- **Ejemplo:**
  ```json
  {
    "PQ": "1,4,6",
    "UPC Ad": "1,2,3,4,5,6",
    "Medicina": "1,2,3"
  }
  ```
- **Descripción:** Procedimientos aplicables por área/departamento

---

## ✅ TABLA: `EVALUACION`

**Descripción:** Registros de evaluación de estándares (lo más importante del sistema)

### Campos Detallados

#### Campo: `id`
- **Tipo:** INT
- **Clave:** PRIMARY KEY

#### Campo: `hospital_id`
- **Tipo:** INT (FK)
- **Nulable:** NO
- **Referencia:** `hospital.id`
- **Ejemplo:** `1` (Hospital Central)

#### Campo: `estandar_id`
- **Tipo:** INT (FK)
- **Nulable:** NO
- **Referencia:** `estandar.id`
- **Ejemplo:** `1` (si evaluando DP-1.1)

#### Campo: `evaluador_id`
- **Tipo:** INT (FK)
- **Nulable:** SÍ
- **Referencia:** `auth_user.id`
- **Ejemplo:** `5` (usuario del evaluador)
- **Validaciones:** Usuario debe existir

#### Campo: `fecha_evaluacion`
- **Tipo:** DATE
- **Nulable:** NO
- **Formato:** YYYY-MM-DD (ISO 8601)
- **Ejemplo:** `"2024-04-15"`, `"2024-01-01"`
- **Descripción:** Cuándo se realizó la evaluación
- **Validaciones:**
  - ✓ Debe ser fecha válida
  - ✓ No puede ser futura
  - ✓ Típicamente no más de 90 días en el pasado

#### Campo: `porcentaje_avanzado`
- **Tipo:** DECIMAL(5,2) [XXX.XX]
- **Nulable:** NO
- **Rango Válido:** 0.00 - 100.00
- **Valor por Defecto:** `0.00`
- **Ejemplo:** `87.50`, `100.00`, `0.00`, `92.33`
- **Descripción:** Porcentaje de cumplimiento obtenido
- **Formato:** Dos decimales (ej: 87.50%)
- **Validaciones:**
  - ✓ Debe estar entre 0 y 100
  - ✓ Se calcula como: (numerador / denominador) * 100

#### Campo: `estado`
- **Tipo:** VARCHAR(20)
- **Nulable:** NO
- **Valores Permitidos:**
  - `'pendiente'` - Evaluación no iniciada
  - `'en_progreso'` - Evaluación en proceso
  - `'cumple'` - Cumple 100%
  - `'cumple_parcial'` - Cumple parcialmente (80-99%)
  - `'no_cumple'` - No cumple (<80%)
- **Valor por Defecto:** `'pendiente'`
- **Ejemplo:** `"cumple_parcial"`
- **Validaciones:**
  - ✓ SOLO cinco opciones permitidas
  - ✓ En minúsculas con guión bajo

#### Campo: `observaciones`
- **Tipo:** TEXT
- **Nulable:** SÍ (pero recomendado)
- **Longitud Máxima:** ~4000 caracteres
- **Ejemplo:** 
  ```
  "Se mejoró significativamente en la difusión de procedimientos.
   Pendiente: capacitar a nuevos funcionarios.
   Evidencia adjunta en protocolo_DP1.pdf"
  ```
- **Descripción:** Comentarios sobre la evaluación
- **Recomendaciones:**
  - ✓ Describir qué se evaluó
  - ✓ Explicar razón de resultado
  - ✓ Sugerir mejoras

#### Campo: `elementos_medibles`
- **Tipo:** TEXT
- **Nulable:** SÍ
- **Descripción:** Elementos medibles evaluados

#### Campo: `evidencias`
- **Tipo:** VARCHAR(255)
- **Nulable:** SÍ
- **Ruta:** Relativa a `/media/evidencias/`
- **Ejemplo:** `"evidencias/2024/04/15/protocolo_DP1.pdf"`
- **Formato:** Ruta al archivo subido
- **Tipos Permitidos:** PDF, Word, Excel, PowerPoint, Texto
- **Tamaño Máximo:** 20 MB

#### Restricción Única
```
UNIQUE (hospital_id, estandar_id, fecha_evaluacion)
```
**Significado:** Solo UNA evaluación por hospital-estándar-fecha

---

## 🔍 TABLA: `PUNTOVERIFICACION`

**Descripción:** Puntos específicos de verificación dentro de una evaluación

### Campos Detallados

#### Campo: `id`
- **Tipo:** INT
- **Clave:** PRIMARY KEY

#### Campo: `evaluacion_id`
- **Tipo:** INT (FK)
- **Nulable:** NO
- **Referencia:** `evaluacion.id`

#### Campo: `indice`
- **Tipo:** SMALLINT
- **Nulable:** NO
- **Rango:** 1-999
- **Ejemplo:** `1`, `2`, `3`, `4`
- **Descripción:** Número del punto de verificación

#### Campo: `elemento_index`
- **Tipo:** SMALLINT
- **Nulable:** NO
- **Valor por Defecto:** `0`
- **Descripción:** Índice del elemento medible

#### Campo: `texto`
- **Tipo:** TEXT
- **Nulable:** NO
- **Ejemplo:** `"Política de identificación de pacientes está disponible"`

#### Campo: `elementos_medibles`
- **Tipo:** TEXT
- **Nulable:** SÍ
- **Descripción:** Elementos medibles del punto

#### Campo: `estado`
- **Tipo:** VARCHAR(20)
- **Nulable:** NO
- **Valores Permitidos:**
  - `'completo'` - Se verifica completamente
  - `'parcial'` - Se verifica parcialmente
  - `'no'` - No se verifica
  - `'no_aplica'` - No aplica para este hospital
- **Valor por Defecto:** `'no'`
- **Ejemplo:** `"completo"`, `"parcial"`
- **Validaciones:**
  - ✓ SOLO cuatro opciones
  - ✓ Minúsculas

---

## 📚 TABLA: `PROTOCOLO`

**Descripción:** Protocolos internos cargados por hospital

### Campos Detallados

#### Campo: `id`
- **Tipo:** INT
- **Clave:** PRIMARY KEY

#### Campo: `hospital_id`
- **Tipo:** INT (FK)
- **Nulable:** NO
- **Referencia:** `hospital.id`

#### Campo: `titulo`
- **Tipo:** VARCHAR(200)
- **Nulable:** NO
- **Ejemplo:** `"Protocolo de Identificación de Pacientes"`

#### Campo: `descripcion`
- **Tipo:** TEXT
- **Nulable:** SÍ
- **Descripción:** Descripción/resumen del protocolo

#### Campo: `archivo`
- **Tipo:** VARCHAR(255)
- **Nulable:** NO
- **Ruta:** Relativa a `/media/protocolos/`
- **Ejemplo:** `"protocolos/2024/04/15/protocolo_ID_pac.pdf"`
- **Tipos Permitidos:** PDF, DOC, DOCX, XLSX, XLS, PPT, PPTX, TXT, RTF
- **Tamaño Máximo:** 20 MB
- **Validaciones:**
  - ✓ Archivo debe existir
  - ✓ MIME type validado

#### Campo: `formato`
- **Tipo:** VARCHAR(10)
- **Nulable:** NO
- **Valores Permitidos:** `'pdf'`, `'doc'`, `'xlsx'`, `'otros'`
- **Ejemplo:** `"pdf"`

#### Campo: `fecha_carga`
- **Tipo:** DATETIME/TIMESTAMP
- **Nulable:** NO
- **Formato:** YYYY-MM-DD HH:MM:SS
- **Ejemplo:** `"2024-04-15 10:30:45"`
- **Automático:** Se genera al insertar

#### Campo: `fecha_actualizacion`
- **Tipo:** DATETIME/TIMESTAMP
- **Nulable:** NO
- **Automático:** Se actualiza cada vez que se modifica

#### Campo: `activo`
- **Tipo:** BOOLEAN
- **Nulable:** NO
- **Valor por Defecto:** `true`
- **Descripción:** Soft-delete (false = protocolo inactivo/borrado)
- **Nota:** No se elimina físicamente, solo se marca inactivo

---

## 📋 TABLA: `AUDITLOG`

**Descripción:** Registro de auditoría de todos los cambios en el sistema

### Campos Detallados

#### Campo: `id`
- **Tipo:** INT
- **Clave:** PRIMARY KEY

#### Campo: `user_id`
- **Tipo:** INT (FK)
- **Nulable:** SÍ
- **Referencia:** `auth_user.id`
- **Ejemplo:** `5` (usuario que hizo el cambio)

#### Campo: `content_type_id`
- **Tipo:** INT (FK)
- **Nulable:** NO
- **Descripción:** Tipo de modelo que fue modificado
- **Ejemplo:** `1` (Hospital), `2` (Evaluacion), etc.

#### Campo: `object_id`
- **Tipo:** VARCHAR(255)
- **Nulable:** NO
- **Ejemplo:** `"1"` (ID del objeto modificado)

#### Campo: `action`
- **Tipo:** VARCHAR(10)
- **Nulable:** NO
- **Valores Permitidos:**
  - `'create'` - Registro creado
  - `'update'` - Registro modificado
  - `'delete'` - Registro eliminado
- **Ejemplo:** `"update"`

#### Campo: `field`
- **Tipo:** VARCHAR(100)
- **Nulable:** SÍ
- **Ejemplo:** `"porcentaje_avanzado"`, `"estado"`
- **Descripción:** Campo específico que fue modificado

#### Campo: `old_value`
- **Tipo:** TEXT
- **Nulable:** SÍ
- **Ejemplo:** `"85.00"`
- **Descripción:** Valor anterior

#### Campo: `new_value`
- **Tipo:** TEXT
- **Nulable:** SÍ
- **Ejemplo:** `"87.50"`
- **Descripción:** Valor nuevo

#### Campo: `timestamp`
- **Tipo:** DATETIME/TIMESTAMP
- **Nulable:** NO
- **Formato:** YYYY-MM-DD HH:MM:SS.mmm
- **Automático:** Se genera al insertar
- **Ejemplo:** `"2024-04-15 14:25:33"`

---

## 🛡️ VALIDACIONES GLOBALES

### Validaciones de Datos

#### 1. Restricciones de Dominio

| Campo | Regla |
|-------|-------|
| `Hospital.nivel_complejidad` | ∈ {baja, media, alta} |
| `Ambito.tipo` | ∈ {general, especifico} |
| `Evaluacion.estado` | ∈ {pendiente, en_progreso, cumple, cumple_parcial, no_cumple} |
| `PuntoVerificacion.estado` | ∈ {completo, parcial, no, no_aplica} |
| `AuditLog.action` | ∈ {create, update, delete} |
| `Protocolo.formato` | ∈ {pdf, doc, xlsx, otros} |

#### 2. Restricciones de Rango

| Campo | Rango |
|-------|-------|
| `Evaluacion.porcentaje_avanzado` | 0.00 ≤ X ≤ 100.00 |
| `Hospital.numero_acreditaciones` | X ≥ 0 |
| `Estandar.orden` | X ≥ 0 |
| `ElementoMedible.orden` | X ≥ 1 |

#### 3. Restricciones de Longitud

| Campo | Mínimo | Máximo |
|-------|--------|--------|
| `Hospital.nombre` | 1 | 150 |
| `Ambito.nombre` | 1 | 200 |
| `Ambito.sigla` | 1 | 10 |
| `Estandar.codigo` | 3 | 50 |
| `Protocolo.titulo` | 1 | 200 |

#### 4. Restricciones de Integridad

| Restricción | Detalle |
|-------------|---------|
| **UNIQUE** | Hospital.nombre (no duplicados) |
| **UNIQUE** | Estandar.codigo (no duplicados) |
| **UNIQUE** | Evaluacion(hospital, estandar, fecha) |
| **UNIQUE** | ElementoMedible(estandar, orden) |
| **UNIQUE** | PuntoVerificacion(evaluacion, indice, elemento_index) |
| **NOT NULL** | Varios campos clave |

---

## 📝 EJEMPLOS DE REGISTRO COMPLETO

### Ejemplo 1: Hospital Nuevo

```
id: 1 (auto)
nombre: "Hospital Central Rancagua"
comuna: "Rancagua"
nivel_complejidad: "media"
codigo_deis: "DEIS001"
numero_acreditaciones: 3
direccion: "Avenida Libertador 1500, Rancagua"
activo: true
```

### Ejemplo 2: Evaluación Completa

```
id: 1 (auto)
hospital_id: 1
estandar_id: 1
evaluador_id: 5
fecha_evaluacion: "2024-04-15"
porcentaje_avanzado: 87.50
estado: "cumple_parcial"
observaciones: "Se mejoró en documentación. Falta capacitación a nuevo personal."
elementos_medibles: "1,2,3,4"
evidencias: "evidencias/2024/04/15/protocolo_DP1.pdf"
```

### Ejemplo 3: Auditlog de Cambio

```
id: 1 (auto)
user_id: 5
content_type_id: 1 (Hospital)
object_id: "1"
action: "update"
field: "numero_acreditaciones"
old_value: "2"
new_value: "3"
timestamp: "2024-04-15 14:25:33"
```

---

## ✨ NORMAS DE CALIDAD DE DATOS

✅ **DO (Haz esto):**
- ✓ Llenar todas las descripciones detalladamente
- ✓ Usar códigos consistentes
- ✓ Adjuntar evidencias siempre
- ✓ Actualizar datos regularmente
- ✓ Validar antes de guardar

❌ **DON'T (No hagas esto):**
- ✗ Dejar campos obligatorios vacíos
- ✗ Usar valores incorrectos del dominio
- ✗ Crear duplicados
- ✗ Sobrescribir evaluaciones antiguas
- ✗ Modificar datos históricos

---

**Versión:** 1.0  
**Fecha:** 28 de Abril, 2026  
**Estado:** ✅ Completado

*Para modelo ER, ver [MODELO_BASE_DATOS.md](MODELO_BASE_DATOS.md)*
