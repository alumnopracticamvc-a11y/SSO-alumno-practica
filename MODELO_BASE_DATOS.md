# 📊 MODELO DE BASE DE DATOS
## Sistema de Gestión de Indicadores de Calidad y Seguridad Hospitalaria
**Red de O'Higgins - Acreditación en Salud**

---

## 📋 TABLA DE CONTENIDOS

1. [Diagrama Entidad-Relación](#diagrama-entidad-relación)
2. [Tablas Principales](#tablas-principales)
3. [Relaciones](#relaciones)
4. [Integridad Referencial](#integridad-referencial)
5. [Índices y Optimizaciones](#índices-y-optimizaciones)
6. [Scripts SQL](#scripts-sql)

---

## 🔗 DIAGRAMA ENTIDAD-RELACIÓN

```
┌──────────────────┐
│     Hospital     │
├──────────────────┤
│ id (PK)          │
│ nombre           │
│ comuna           │
│ nivel_complejidad│
│ codigo_deis      │
│ direccion        │
│ activo           │
└────────┬─────────┘
         │ 1:N
         ├─────────────────┐
         │                 │
    ┌────▼──────────┐  ┌──▼────────────┐
    │    Ambito     │  │  Evaluacion   │
    ├───────────────┤  ├───────────────┤
    │ id (PK)       │  │ id (PK)       │
    │ nombre        │  │ hospital_id   │ ─────┐
    │ sigla         │  │ estandar_id   │ ─┐   │
    │ tipo          │  │ evaluador_id  │ │   │
    │ orden         │  │ fecha         │ │   │
    │ hospital_id   │  │ % cumplimiento│ │   │
    └────┬──────────┘  │ estado        │ │   │
         │ 1:N         │ observaciones │ │   │
         │             │ evidencias    │ │   │
    ┌────▼──────────┐  └───────────────┘ │   │
    │   Estandar    │                     │   │
    ├───────────────┤              ┌──────┴─┐ │
    │ id (PK)       │              │        │ │
    │ ambito_id     │ ─────────────┘        │ │
    │ codigo        │                       │ │
    │ descripcion   │                       │ │
    │ umbral        │        ┌──────────────┘ │
    │ obligatorio   │        │                │
    │ puntos_verif  │        │                │
    └────┬──────────┘    ┌───▼──────────────┐
         │ 1:N           │ PuntoVerificacion│
         │               ├──────────────────┤
    ┌────▼───────────┐   │ id (PK)          │
    │ElementoMedible │   │ evaluacion_id    │
    ├────────────────┤   │ indice           │
    │ id (PK)        │   │ elemento_index   │
    │ estandar_id    │   │ texto            │
    │ orden          │   │ estado           │
    │ texto          │   │ elementos_medibles
    │ procedimientos │   └──────────────────┘
    └────────────────┘
```

**Leyenda:**
- **PK** = Primary Key (Clave Primaria)
- **FK** = Foreign Key (Clave Foránea)
- **1:N** = Relación uno a muchos

---

## 📋 TABLAS PRINCIPALES

### 1. `Hospital`

**Descripción:** Almacena información de cada hospital de la red.

**Campos:**

| Campo | Tipo | Nulable | Descripción |
|-------|------|---------|------------|
| id | INT | NO | Clave primaria (Auto-increment) |
| nombre | VARCHAR(150) | NO | Nombre único del hospital |
| comuna | VARCHAR(100) | NO | Comuna donde está ubicado |
| nivel_complejidad | VARCHAR(50) | NO | Baja, Media o Alta |
| codigo_deis | VARCHAR(20) | SÍ | Código DEIS del hospital |
| numero_acreditaciones | INT | NO | Cantidad de acreditaciones |
| direccion | TEXT | SÍ | Dirección completa |
| activo | BOOLEAN | NO | Indica si el hospital está activo |

**Ejemplo de Datos:**

```sql
INSERT INTO hospitales_hospital VALUES 
(1, 'Hospital Central', 'Rancagua', 'media', 'DEIS001', 3, 'Av. Libertador 1500', TRUE);
```

**Índices:**
```sql
CREATE UNIQUE INDEX idx_hospital_nombre ON hospitales_hospital(nombre);
CREATE INDEX idx_hospital_activo ON hospitales_hospital(activo);
```

---

### 2. `Ambito`

**Descripción:** Define los ámbitos de evaluación (DP, GCL, CAL, etc.).

**Campos:**

| Campo | Tipo | Nulable | Descripción |
|-------|------|---------|------------|
| id | INT | NO | Clave primaria |
| nombre | VARCHAR(200) | NO | Nombre del ámbito |
| sigla | VARCHAR(10) | SÍ | Sigla identificadora (DP, GCL, CAL) |
| tipo | VARCHAR(20) | NO | General o Específico |
| orden | SMALLINT | NO | Orden de visualización |
| hospital_id | INT | SÍ | FK a Hospital (NULL = para toda la red) |

**Ejemplo de Datos:**

```sql
INSERT INTO hospitales_ambito VALUES 
(1, 'Dirección y Planificación', 'DP', 'general', 1, NULL),
(2, 'Gestión de Calidad', 'GCL', 'general', 2, NULL),
(3, 'Capacitación', 'CA', 'general', 3, NULL);
```

**Relación con Hospital:**
- `hospital_id = NULL` → Ámbito para toda la red
- `hospital_id = 1` → Ámbito específico del Hospital Central

---

### 3. `Estandar`

**Descripción:** Define estándares y características de evaluación.

**Campos:**

| Campo | Tipo | Nulable | Descripción |
|-------|------|---------|------------|
| id | INT | NO | Clave primaria |
| ambito_id | INT | NO | FK a Ambito |
| componente | VARCHAR(20) | SÍ | Componente (ej: DP-1) |
| codigo | VARCHAR(50) | NO | Código único (ej: DP-1.1) |
| descripcion | TEXT | NO | Descripción de la característica |
| umbral_cumplimiento | VARCHAR(50) | NO | Umbral de cumplimiento (ej: >=90%) |
| orden | SMALLINT | NO | Orden dentro del ámbito |
| elementos_medibles_legacy | TEXT | SÍ | Campo antiguo (deprecated) |
| puntos_verificacion | TEXT | SÍ | Puntos de verificación (tabla) |
| obligatorio | BOOLEAN | NO | Indica si es obligatorio |

**Ejemplo de Datos:**

```sql
INSERT INTO hospitales_estandar VALUES 
(1, 1, 'DP-1', 'DP-1.1', 'Políticas y procedimientos', '>=90%', 1, NULL, 
'1. Documento disponible\n2. Actualizado\n3. Difundido', TRUE);
```

**Relación con Ambito:**
- FK `ambito_id` → Cada estándar pertenece a un ámbito

---

### 4. `ElementoMedible`

**Descripción:** Define elementos específicos medibles de cada estándar.

**Campos:**

| Campo | Tipo | Nulable | Descripción |
|-------|------|---------|------------|
| id | INT | NO | Clave primaria |
| estandar_id | INT | NO | FK a Estandar |
| orden | SMALLINT | NO | Número del elemento (1, 2, 3...) |
| texto | TEXT | NO | Descripción del elemento |
| puntos_verificacion_no_aplica | TEXT | SÍ | Puntos que no aplican (separados por coma) |
| procedimientos_por_area | JSON | SÍ | Procedimientos por área/departamento |

**Ejemplo de Datos:**

```sql
INSERT INTO hospitales_elementomedible VALUES 
(1, 1, 1, 'Existencia de políticas documentadas', 
'Dirección o gerencia del prestador', 
'{"PQ": "1,4,6", "UPC Ad": "1,2,3,4,5,6"}');
```

---

### 5. `Evaluacion`

**Descripción:** Registra cada evaluación realizada (lo más importante del sistema).

**Campos:**

| Campo | Tipo | Nulable | Descripción |
|-------|------|---------|------------|
| id | INT | NO | Clave primaria |
| hospital_id | INT | NO | FK a Hospital |
| estandar_id | INT | NO | FK a Estandar |
| evaluador_id | INT | SÍ | FK a auth_user (evaluador) |
| fecha_evaluacion | DATE | NO | Fecha de la evaluación |
| porcentaje_avanzado | DECIMAL(5,2) | NO | % de cumplimiento (0-100) |
| estado | VARCHAR(20) | NO | pendiente, en_progreso, cumple, cumple_parcial, no_cumple |
| observaciones | TEXT | SÍ | Comentarios sobre la evaluación |
| elementos_medibles | TEXT | SÍ | Elementos medibles de la evaluación |
| evidencias | VARCHAR(255) | SÍ | Ruta al archivo de evidencias |

**Ejemplo de Datos:**

```sql
INSERT INTO hospitales_evaluacion VALUES 
(1, 1, 1, 5, '2024-04-15', 87.50, 'cumple_parcial', 
'Se mejoró en documentación pero falta difusión', 
'Todos los elementos se evaluaron', 
'evidencias/2024/04/15/protocolo_DP1.pdf');
```

**Restricción Única:**
```sql
ALTER TABLE hospitales_evaluacion 
ADD CONSTRAINT unique_eval 
UNIQUE(hospital_id, estandar_id, fecha_evaluacion);
```
*(Solo una evaluación por hospital-estándar-fecha)*

---

### 6. `PuntoVerificacion`

**Descripción:** Detalles granulares de cada punto de verificación en una evaluación.

**Campos:**

| Campo | Tipo | Nulable | Descripción |
|-------|------|---------|------------|
| id | INT | NO | Clave primaria |
| evaluacion_id | INT | NO | FK a Evaluacion |
| indice | SMALLINT | NO | Número del punto (1, 2, 3...) |
| elemento_index | SMALLINT | NO | Índice del elemento medible |
| texto | TEXT | NO | Descripción del punto |
| elementos_medibles | TEXT | SÍ | Elementos medibles del punto |
| estado | VARCHAR(20) | NO | completo, parcial, no, no_aplica |

**Ejemplo de Datos:**

```sql
INSERT INTO hospitales_puntoverificacion VALUES 
(1, 1, 1, 1, 
'Política de identificación de pacientes existe y está disponible', 
'Disponibilidad en cada servicio', 'completo');
```

---

### 7. `AuditLog`

**Descripción:** Registro de auditoría de todos los cambios (cumplimiento normativo).

**Campos:**

| Campo | Tipo | Nulable | Descripción |
|-------|------|---------|------------|
| id | INT | NO | Clave primaria |
| user_id | INT | SÍ | FK a auth_user |
| content_type_id | INT | NO | Tipo de modelo modificado |
| object_id | VARCHAR(255) | NO | ID del objeto modificado |
| action | VARCHAR(10) | NO | create, update, delete |
| field | VARCHAR(100) | SÍ | Campo modificado |
| old_value | TEXT | SÍ | Valor anterior |
| new_value | TEXT | SÍ | Valor nuevo |
| timestamp | DATETIME | NO | Cuándo ocurrió el cambio |

**Ejemplo de Datos:**

```sql
INSERT INTO hospitales_auditlog VALUES 
(1, 5, 1, 1, 'update', 'porcentaje_avanzado', '85.00', '87.50', NOW());
```

---

### 8. `Protocolo`

**Descripción:** Almacena protocolos internos por hospital.

**Campos:**

| Campo | Tipo | Nulable | Descripción |
|-------|------|---------|------------|
| id | INT | NO | Clave primaria |
| hospital_id | INT | NO | FK a Hospital |
| titulo | VARCHAR(200) | NO | Título del protocolo |
| descripcion | TEXT | SÍ | Descripción |
| archivo | VARCHAR(255) | NO | Ruta al archivo |
| formato | VARCHAR(10) | NO | pdf, doc, xlsx, otros |
| fecha_carga | DATETIME | NO | Cuándo se cargó |
| fecha_actualizacion | DATETIME | NO | Última actualización |
| activo | BOOLEAN | NO | Soft-delete (FALSE = borrado) |

---

## 🔗 RELACIONES

### Relación 1: Hospital → Ambito (1:N)

```sql
ALTER TABLE hospitales_ambito
ADD CONSTRAINT fk_ambito_hospital
FOREIGN KEY (hospital_id)
REFERENCES hospitales_hospital(id)
ON DELETE SET NULL
ON UPDATE CASCADE;
```

- Un Hospital **puede tener** muchos Ámbitos específicos
- Un Ámbito **pertenece a** un Hospital (o ninguno si es general)

---

### Relación 2: Ambito → Estandar (1:N)

```sql
ALTER TABLE hospitales_estandar
ADD CONSTRAINT fk_estandar_ambito
FOREIGN KEY (ambito_id)
REFERENCES hospitales_ambito(id)
ON DELETE CASCADE
ON UPDATE CASCADE;
```

- Un Ámbito **contiene** muchos Estándares
- Un Estándar **pertenece a** un Ámbito (obligatorio)

---

### Relación 3: Estandar → ElementoMedible (1:N)

```sql
ALTER TABLE hospitales_elementomedible
ADD CONSTRAINT fk_elemento_estandar
FOREIGN KEY (estandar_id)
REFERENCES hospitales_estandar(id)
ON DELETE CASCADE
ON UPDATE CASCADE;
```

- Un Estándar **tiene** muchos Elementos Medibles
- Un Elemento **pertenece a** un Estándar

---

### Relación 4: Hospital → Evaluacion (1:N)

```sql
ALTER TABLE hospitales_evaluacion
ADD CONSTRAINT fk_evaluacion_hospital
FOREIGN KEY (hospital_id)
REFERENCES hospitales_hospital(id)
ON DELETE CASCADE
ON UPDATE CASCADE;
```

- Un Hospital **tiene** muchas Evaluaciones
- Una Evaluación **es de** un Hospital

---

### Relación 5: Estandar → Evaluacion (1:N)

```sql
ALTER TABLE hospitales_evaluacion
ADD CONSTRAINT fk_evaluacion_estandar
FOREIGN KEY (estandar_id)
REFERENCES hospitales_estandar(id)
ON DELETE CASCADE
ON UPDATE CASCADE;
```

- Un Estándar **puede ser evaluado** múltiples veces
- Una Evaluación **mide** un Estándar

---

### Relación 6: User → Evaluacion (1:N)

```sql
ALTER TABLE hospitales_evaluacion
ADD CONSTRAINT fk_evaluacion_user
FOREIGN KEY (evaluador_id)
REFERENCES auth_user(id)
ON DELETE SET NULL
ON UPDATE CASCADE;
```

- Un Usuario (evaluador) **realiza** muchas Evaluaciones
- Una Evaluación **es realizada por** un Usuario

---

### Relación 7: Evaluacion → PuntoVerificacion (1:N)

```sql
ALTER TABLE hospitales_puntoverificacion
ADD CONSTRAINT fk_punto_evaluacion
FOREIGN KEY (evaluacion_id)
REFERENCES hospitales_evaluacion(id)
ON DELETE CASCADE
ON UPDATE CASCADE;
```

- Una Evaluación **tiene** muchos Puntos de Verificación
- Un Punto **pertenece a** una Evaluación

---

## 🛡️ INTEGRIDAD REFERENCIAL

### ON DELETE Actions

| Relación | Acción | Motivo |
|----------|--------|--------|
| Hospital → Ambito | SET NULL | Preservar histórico |
| Ambito → Estandar | CASCADE | Eliminar estándares huérfanos |
| Estandar → ElementoMedible | CASCADE | Limpiar elementos sin estándar |
| Hospital → Evaluacion | CASCADE | Eliminar evaluaciones del hospital |
| Estandar → Evaluacion | CASCADE | Eliminar evaluaciones del estándar |
| User → Evaluacion | SET NULL | Preservar evaluación si usuario se borra |
| Evaluacion → PuntoVerificacion | CASCADE | Limpiar puntos sin evaluación |

### ON UPDATE Actions

**Todas:** `CASCADE` → Propagar cambios de ID

---

## 📈 ÍNDICES Y OPTIMIZACIONES

### Índices de Búsqueda Rápida

```sql
-- Hospital
CREATE UNIQUE INDEX idx_hospital_nombre ON hospitales_hospital(nombre);
CREATE INDEX idx_hospital_activo ON hospitales_hospital(activo);

-- Ambito
CREATE INDEX idx_ambito_hospital ON hospitales_ambito(hospital_id);
CREATE INDEX idx_ambito_sigla ON hospitales_ambito(sigla);

-- Estandar
CREATE INDEX idx_estandar_ambito ON hospitales_estandar(ambito_id);
CREATE INDEX idx_estandar_codigo ON hospitales_estandar(codigo);
CREATE INDEX idx_estandar_obligatorio ON hospitales_estandar(obligatorio);

-- ElementoMedible
CREATE INDEX idx_elemento_estandar ON hospitales_elementomedible(estandar_id);
CREATE INDEX idx_elemento_orden ON hospitales_elementomedible(estandar_id, orden);

-- Evaluacion
CREATE INDEX idx_evaluacion_hospital ON hospitales_evaluacion(hospital_id);
CREATE INDEX idx_evaluacion_estandar ON hospitales_evaluacion(estandar_id);
CREATE INDEX idx_evaluacion_fecha ON hospitales_evaluacion(fecha_evaluacion);
CREATE INDEX idx_evaluacion_evaluador ON hospitales_evaluacion(evaluador_id);
CREATE UNIQUE INDEX idx_evaluacion_unique ON hospitales_evaluacion
  (hospital_id, estandar_id, fecha_evaluacion);

-- PuntoVerificacion
CREATE INDEX idx_punto_evaluacion ON hospitales_puntoverificacion(evaluacion_id);
CREATE UNIQUE INDEX idx_punto_unique ON hospitales_puntoverificacion
  (evaluacion_id, indice, elemento_index);

-- AuditLog
CREATE INDEX idx_audit_timestamp ON hospitales_auditlog(timestamp);
CREATE INDEX idx_audit_user ON hospitales_auditlog(user_id);
CREATE INDEX idx_audit_content ON hospitales_auditlog(content_type_id, object_id);

-- Protocolo
CREATE INDEX idx_protocolo_hospital ON hospitales_protocolo(hospital_id);
CREATE INDEX idx_protocolo_activo ON hospitales_protocolo(activo);
```

### Estrategia de Índices

- **Búsquedas frecuentes:** hospital_id, estandar_id, fecha
- **Filtros únicos:** nombre del hospital, código del estándar
- **Auditoría:** timestamp, user_id para reportes
- **Soft-delete:** índice en `activo` para excluir borrados

---

## 📝 SCRIPTS SQL

### Crear Todas las Tablas (Oracle)

```sql
-- Hospital
CREATE TABLE hospitales_hospital (
  id NUMBER PRIMARY KEY,
  nombre VARCHAR2(150) NOT NULL UNIQUE,
  comuna VARCHAR2(100) NOT NULL,
  nivel_complejidad VARCHAR2(50) DEFAULT 'baja',
  codigo_deis VARCHAR2(20),
  numero_acreditaciones NUMBER DEFAULT 0,
  direccion CLOB,
  activo NUMBER(1) DEFAULT 1,
  CONSTRAINT chk_nivel CHECK (nivel_complejidad IN ('baja', 'media', 'alta')),
  CONSTRAINT chk_activo CHECK (activo IN (0, 1))
);

CREATE SEQUENCE seq_hospital START WITH 1;
CREATE TRIGGER tri_hospital BEFORE INSERT ON hospitales_hospital
  FOR EACH ROW BEGIN SELECT seq_hospital.NEXTVAL INTO :NEW.id FROM DUAL; END;

-- Ambito
CREATE TABLE hospitales_ambito (
  id NUMBER PRIMARY KEY,
  nombre VARCHAR2(200) NOT NULL,
  sigla VARCHAR2(10),
  tipo VARCHAR2(20) DEFAULT 'general',
  orden NUMBER DEFAULT 10,
  hospital_id NUMBER REFERENCES hospitales_hospital(id) ON DELETE SET NULL,
  CONSTRAINT chk_tipo CHECK (tipo IN ('general', 'especifico'))
);

-- Estandar
CREATE TABLE hospitales_estandar (
  id NUMBER PRIMARY KEY,
  ambito_id NUMBER NOT NULL REFERENCES hospitales_ambito(id),
  componente VARCHAR2(20),
  codigo VARCHAR2(50) NOT NULL,
  descripcion CLOB NOT NULL,
  umbral_cumplimiento VARCHAR2(50),
  orden NUMBER DEFAULT 0,
  elementos_medibles_legacy CLOB,
  puntos_verificacion CLOB,
  obligatorio NUMBER(1) DEFAULT 1,
  CONSTRAINT chk_obligatorio CHECK (obligatorio IN (0, 1))
);

-- ElementoMedible
CREATE TABLE hospitales_elementomedible (
  id NUMBER PRIMARY KEY,
  estandar_id NUMBER NOT NULL REFERENCES hospitales_estandar(id) ON DELETE CASCADE,
  orden NUMBER NOT NULL,
  texto CLOB NOT NULL,
  puntos_verificacion_no_aplica CLOB,
  procedimientos_por_area CLOB,
  UNIQUE (estandar_id, orden)
);

-- Evaluacion
CREATE TABLE hospitales_evaluacion (
  id NUMBER PRIMARY KEY,
  hospital_id NUMBER NOT NULL REFERENCES hospitales_hospital(id) ON DELETE CASCADE,
  estandar_id NUMBER NOT NULL REFERENCES hospitales_estandar(id) ON DELETE CASCADE,
  evaluador_id NUMBER REFERENCES auth_user(id) ON DELETE SET NULL,
  fecha_evaluacion DATE NOT NULL,
  porcentaje_avanzado DECIMAL(5,2) DEFAULT 0,
  estado VARCHAR2(20) DEFAULT 'pendiente',
  observaciones CLOB,
  elementos_medibles CLOB,
  evidencias VARCHAR2(255),
  UNIQUE (hospital_id, estandar_id, fecha_evaluacion),
  CONSTRAINT chk_estado CHECK (estado IN ('pendiente', 'en_progreso', 'cumple', 
    'cumple_parcial', 'no_cumple')),
  CONSTRAINT chk_porcentaje CHECK (porcentaje_avanzado BETWEEN 0 AND 100)
);

-- PuntoVerificacion
CREATE TABLE hospitales_puntoverificacion (
  id NUMBER PRIMARY KEY,
  evaluacion_id NUMBER NOT NULL REFERENCES hospitales_evaluacion(id) ON DELETE CASCADE,
  indice NUMBER NOT NULL,
  elemento_index NUMBER DEFAULT 0,
  texto CLOB NOT NULL,
  elementos_medibles CLOB,
  estado VARCHAR2(20) DEFAULT 'no',
  UNIQUE (evaluacion_id, indice, elemento_index),
  CONSTRAINT chk_punto_estado CHECK (estado IN ('completo', 'parcial', 'no', 'no_aplica'))
);

-- AuditLog
CREATE TABLE hospitales_auditlog (
  id NUMBER PRIMARY KEY,
  user_id NUMBER REFERENCES auth_user(id) ON DELETE SET NULL,
  content_type_id NUMBER NOT NULL,
  object_id VARCHAR2(255) NOT NULL,
  action VARCHAR2(10) NOT NULL,
  field VARCHAR2(100),
  old_value CLOB,
  new_value CLOB,
  timestamp TIMESTAMP DEFAULT SYSTIMESTAMP,
  CONSTRAINT chk_action CHECK (action IN ('create', 'update', 'delete'))
);

-- Protocolo
CREATE TABLE hospitales_protocolo (
  id NUMBER PRIMARY KEY,
  hospital_id NUMBER NOT NULL REFERENCES hospitales_hospital(id) ON DELETE CASCADE,
  titulo VARCHAR2(200) NOT NULL,
  descripcion CLOB,
  archivo VARCHAR2(255) NOT NULL,
  formato VARCHAR2(10),
  fecha_carga TIMESTAMP DEFAULT SYSTIMESTAMP,
  fecha_actualizacion TIMESTAMP DEFAULT SYSTIMESTAMP,
  activo NUMBER(1) DEFAULT 1,
  CONSTRAINT chk_protocolo_activo CHECK (activo IN (0, 1))
);

-- Crear todos los índices
CREATE UNIQUE INDEX idx_hospital_nombre ON hospitales_hospital(nombre);
CREATE INDEX idx_hospital_activo ON hospitales_hospital(activo);
-- ... (ver sección de índices para todos los demás)

COMMIT;
```

---

## 📊 ESTADÍSTICAS DE DISEÑO

| Elemento | Cantidad |
|----------|----------|
| **Tablas** | 8 |
| **Relaciones 1:N** | 7 |
| **Campos Totales** | ~70 |
| **Índices** | 20+ |
| **Restricciones Únicas** | 3 |
| **Soft-deletes** | 2 (Protocolo, AuditLog) |

---

## 🔐 Consideraciones de Seguridad

✅ **Implementadas:**
- Integridad referencial (FK)
- Restricciones CHECK
- Índices en búsquedas frecuentes
- AuditLog para cumplimiento normativo
- Soft-delete para preservar histórico
- Unique constraints para evitar duplicados

---

**Versión:** 1.0  
**Fecha:** 28 de Abril, 2026  
**Estado:** ✅ Completado

*Para detalles de campo, ver [DICCIONARIO_DATOS.md](DICCIONARIO_DATOS.md)*
