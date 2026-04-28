# Esquema SQL Completo Para Laravel

## 📐 DIAGRAMA ENTIDAD-RELACIÓN

```
┌─────────────────┐
│     USERS       │
├─────────────────┤
│ id (PK)         │
│ name            │
│ email           │
│ password        │
│ created_at      │
└────────┬────────┘
         │ (1:N)
         │
         ├─────────────────────┬──────────────────────┐
         │                     │                      │
    ┌────▼────────┐    ┌───────▼──────┐    ┌────────▼────┐
    │ EVALUACIONES  │    │ AUDIT_LOGS   │    │ PROTOCOLOS  │
    ├───────────────┤    ├──────────────┤    ├─────────────┤
    │ id (PK)       │    │ id (PK)      │    │ id (PK)     │
    │ hospital_id   │    │ user_id(FK)  │    │ cargado_por │
    │ estandar_id   │    │ model_name   │    │ (FK User)   │
    │ evaluador_id  │    │ model_id     │    │ hospital_id │
    │ (FK Users)    │    │ action       │    │ ambito_id   │
    │ estado        │    │ field        │    │ estado      │
    │ porcentaje    │    │ old_value    │    └─────────────┘
    └───────────────┘    │ new_value    │          │
                         │ created_at   │          │ (1:N)
                         └──────────────┘          │
                                                   │
                              ┌────────────────────┼──────────────┐
                              │                    │              │
                    ┌─────────▼────────┐ ┌─────────▼──────┐ ┌─────▼──────────┐
                    │ PROTOCOLO_VERSIONES│ │ PROTOCOLO_INDEX│ │ PUNTOS_VERIF..│
                    ├──────────────────┤ ├────────────────┤ ├────────────────┤
                    │ id (PK)          │ │ id (PK)        │ │ id (PK)        │
                    │ protocolo_id(FK) │ │ protocolo_id   │ │ evaluacion_id  │
                    │ numero_version   │ │ (FK, UNIQUE)   │ │ (FK Evaluacion)│
                    │ archivo          │ │ contenido_texto│ │ indice         │
                    │ cambios          │ │ indexado       │ │ texto          │
                    │ creado_por       │ │ created_at     │ │ estado         │
                    │ (FK Users)       │ │ updated_at     │ └────────────────┘
                    │ activo           │ └────────────────┘
                    │ created_at       │
                    └──────────────────┘

┌──────────────────┐       ┌──────────────────┐       ┌──────────────────┐
│   HOSPITALS      │◄──┐   │    AMBITOS       │◄──┐   │  ESTANDARES      │
├──────────────────┤   │1:N├──────────────────┤   │1:N├──────────────────┤
│ id (PK)          │   │   │ id (PK)          │   │   │ id (PK)          │
│ nombre (UNIQUE)  │   │   │ hospital_id (FK) │   │   │ ambito_id (FK)   │
│ comuna           │───┘   │ sigla            │───┘   │ codigo (UNIQUE)  │
│ nivel_complejidad│       │ nombre           │       │ descripcion      │
│ codigo_deis      │       │ tipo             │       │ obligatorio      │
│ activo           │       │ orden            │       │ orden            │
│ created_at       │       │ created_at       │       └──────────────────┘
└──────────────────┘       └──────────────────┘              │
                                                              │ (1:N)
                                                              │
                                        ┌─────────────────────┴──────────────┐
                                        │                                    │
                            ┌───────────▼─────────────┐      ┌──────────────▼───┐
                            │ ELEMENTO_MEDIBLES       │      │ (muchos más...)   │
                            ├─────────────────────────┤      └───────────────────┘
                            │ id (PK)                 │
                            │ estandar_id (FK)        │
                            │ orden                   │
                            │ texto                   │
                            │ procedimientos_por_area │
                            │ (JSON)                  │
                            └────────────┬────────────┘
                                         │ (1:N)
                                         │
                            ┌────────────▼──────────────────┐
                            │ ELEMENTO_MEDIBLE_PROCEDIMIENTOS│
                            ├───────────────────────────────┤
                            │ id (PK)                       │
                            │ elemento_medible_id (FK)      │
                            │ numero_procedimiento (1-6)    │
                            │ procedimientos_por_area (JSON)│
                            │ descripcion                   │
                            │ activo                        │
                            └───────────────────────────────┘
```

---

## 📋 MIGRACIONES SQL COMPLETAS

### 1. Tabla: hospitals
```sql
CREATE TABLE hospitals (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL UNIQUE,
    comuna VARCHAR(100) NOT NULL,
    nivel_complejidad ENUM('baja', 'media', 'alta') DEFAULT 'baja',
    codigo_deis VARCHAR(20),
    numero_acreditaciones SMALLINT UNSIGNED DEFAULT 0,
    direccion TEXT,
    activo BOOLEAN DEFAULT true,
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_nombre (nombre),
    INDEX idx_activo (activo)
);
```

#### En Laravel Migration:
```php
Schema::create('hospitals', function (Blueprint $table) {
    $table->id();
    $table->string('nombre', 150)->unique();
    $table->string('comuna', 100);
    $table->enum('nivel_complejidad', ['baja', 'media', 'alta'])->default('baja');
    $table->string('codigo_deis', 20)->nullable();
    $table->unsignedSmallInteger('numero_acreditaciones')->default(0);
    $table->text('direccion')->nullable();
    $table->boolean('activo')->default(true);
    $table->timestamps();
    
    $table->index('nombre');
    $table->index('activo');
});
```

---

### 2. Tabla: ambitos
```sql
CREATE TABLE ambitos (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    hospital_id BIGINT UNSIGNED,
    nombre VARCHAR(200) NOT NULL,
    sigla VARCHAR(10) NOT NULL,
    tipo ENUM('general', 'especifico') DEFAULT 'general',
    orden SMALLINT UNSIGNED DEFAULT 10,
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    KEY fk_hospital (hospital_id),
    INDEX idx_sigla (sigla),
    INDEX idx_orden (orden),
    
    CONSTRAINT fk_hospital_ambito 
        FOREIGN KEY (hospital_id) REFERENCES hospitals(id) ON DELETE SET NULL
);
```

#### En Laravel:
```php
Schema::create('ambitos', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('hospital_id')->nullable();
    $table->string('nombre', 200);
    $table->string('sigla', 10);
    $table->enum('tipo', ['general', 'especifico'])->default('general');
    $table->unsignedSmallInteger('orden')->default(10);
    $table->timestamps();
    
    $table->foreign('hospital_id')
          ->references('id')
          ->on('hospitals')
          ->onDelete('set null');
    
    $table->index('sigla');
    $table->index('orden');
});
```

---

### 3. Tabla: estandares
```sql
CREATE TABLE estandares (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    ambito_id BIGINT UNSIGNED NOT NULL,
    componente VARCHAR(20),
    codigo VARCHAR(50) NOT NULL UNIQUE,
    descripcion TEXT NOT NULL,
    umbral_cumplimiento VARCHAR(50),
    orden SMALLINT UNSIGNED DEFAULT 0,
    elementos_medibles_legacy TEXT,
    puntos_verificacion TEXT,
    obligatorio BOOLEAN DEFAULT true,
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    KEY fk_ambito (ambito_id),
    INDEX idx_codigo (codigo),
    INDEX idx_obligatorio (obligatorio),
    INDEX idx_orden (orden),
    
    CONSTRAINT fk_ambito_estandar
        FOREIGN KEY (ambito_id) REFERENCES ambitos(id) ON DELETE CASCADE
);
```

#### En Laravel:
```php
Schema::create('estandares', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('ambito_id');
    $table->string('componente', 20)->nullable();
    $table->string('codigo', 50)->unique();
    $table->text('descripcion');
    $table->string('umbral_cumplimiento', 50)->nullable();
    $table->unsignedSmallInteger('orden')->default(0);
    $table->text('elementos_medibles_legacy')->nullable();
    $table->text('puntos_verificacion')->nullable();
    $table->boolean('obligatorio')->default(true);
    $table->timestamps();
    
    $table->foreign('ambito_id')
          ->references('id')
          ->on('ambitos')
          ->onDelete('cascade');
    
    $table->index('codigo');
    $table->index('obligatorio');
    $table->index('orden');
});
```

---

### 4. Tabla: elemento_medibles
```sql
CREATE TABLE elemento_medibles (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    estandar_id BIGINT UNSIGNED NOT NULL,
    orden SMALLINT UNSIGNED DEFAULT 1,
    texto TEXT NOT NULL,
    puntos_verificacion_no_aplica TEXT,
    procedimientos_por_area JSON,
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    KEY fk_estandar (estandar_id),
    UNIQUE KEY uk_elemento (estandar_id, orden),
    
    CONSTRAINT fk_estandar_elemento
        FOREIGN KEY (estandar_id) REFERENCES estandares(id) ON DELETE CASCADE
);
```

#### En Laravel:
```php
Schema::create('elemento_medibles', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('estandar_id');
    $table->unsignedSmallInteger('orden')->default(1);
    $table->text('texto');
    $table->text('puntos_verificacion_no_aplica')->nullable();
    $table->json('procedimientos_por_area')->nullable();
    $table->timestamps();
    
    $table->foreign('estandar_id')
          ->references('id')
          ->on('estandares')
          ->onDelete('cascade');
    
    $table->unique(['estandar_id', 'orden']);
});
```

---

### 5. Tabla: elemento_medible_procedimientos
```sql
CREATE TABLE elemento_medible_procedimientos (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    elemento_medible_id BIGINT UNSIGNED NOT NULL,
    numero_procedimiento SMALLINT UNSIGNED NOT NULL CHECK (numero_procedimiento BETWEEN 1 AND 6),
    procedimientos_por_area JSON,
    descripcion TEXT,
    activo BOOLEAN DEFAULT true,
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    KEY fk_elemento (elemento_medible_id),
    UNIQUE KEY uk_procedimiento (elemento_medible_id, numero_procedimiento),
    
    CONSTRAINT fk_elemento_procedimiento
        FOREIGN KEY (elemento_medible_id) REFERENCES elemento_medibles(id) ON DELETE CASCADE
);
```

#### En Laravel:
```php
Schema::create('elemento_medible_procedimientos', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('elemento_medible_id');
    $table->unsignedSmallInteger('numero_procedimiento');
    $table->json('procedimientos_por_area')->nullable();
    $table->text('descripcion')->nullable();
    $table->boolean('activo')->default(true);
    $table->timestamps();
    
    $table->foreign('elemento_medible_id')
          ->references('id')
          ->on('elemento_medibles')
          ->onDelete('cascade');
    
    $table->unique(['elemento_medible_id', 'numero_procedimiento']);
    
    // Validación
    $table->check('numero_procedimiento BETWEEN 1 AND 6');
});
```

---

### 6. Tabla: protocolos
```sql
CREATE TABLE protocolos (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    hospital_id BIGINT UNSIGNED NOT NULL,
    titulo VARCHAR(200) NOT NULL,
    descripcion TEXT,
    archivo VARCHAR(255),
    archivo_indicadores VARCHAR(255),
    formato ENUM('pdf', 'doc', 'xlsx', 'otros') DEFAULT 'otros',
    
    ambito_id BIGINT UNSIGNED,
    estandar_id BIGINT UNSIGNED,
    elemento_medible_id BIGINT UNSIGNED,
    procedimiento_id BIGINT UNSIGNED,
    
    fecha_vigencia DATE,
    cargado_por BIGINT UNSIGNED,
    activo BOOLEAN DEFAULT true,
    
    estado ENUM('borrador', 'en_revision', 'aprobado') DEFAULT 'borrador',
    version_activa VARCHAR(20) DEFAULT '1.0',
    
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    KEY fk_hospital_proto (hospital_id),
    KEY fk_ambito_proto (ambito_id),
    KEY fk_estandar_proto (estandar_id),
    KEY fk_elemento_proto (elemento_medible_id),
    KEY fk_user_proto (cargado_por),
    INDEX idx_estado (estado),
    INDEX idx_activo (activo),
    INDEX idx_fecha_vigencia (fecha_vigencia),
    
    CONSTRAINT fk_hospital_protocolo
        FOREIGN KEY (hospital_id) REFERENCES hospitals(id) ON DELETE CASCADE,
    CONSTRAINT fk_ambito_protocolo
        FOREIGN KEY (ambito_id) REFERENCES ambitos(id) ON DELETE SET NULL,
    CONSTRAINT fk_estandar_protocolo
        FOREIGN KEY (estandar_id) REFERENCES estandares(id) ON DELETE SET NULL,
    CONSTRAINT fk_elemento_protocolo
        FOREIGN KEY (elemento_medible_id) REFERENCES elemento_medibles(id) ON DELETE SET NULL,
    CONSTRAINT fk_user_protocolo
        FOREIGN KEY (cargado_por) REFERENCES users(id) ON DELETE SET NULL
);
```

#### En Laravel:
```php
Schema::create('protocolos', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('hospital_id');
    $table->string('titulo', 200);
    $table->text('descripcion')->nullable();
    $table->string('archivo')->nullable();
    $table->string('archivo_indicadores')->nullable();
    $table->enum('formato', ['pdf', 'doc', 'xlsx', 'otros'])->default('otros');
    
    $table->unsignedBigInteger('ambito_id')->nullable();
    $table->unsignedBigInteger('estandar_id')->nullable();
    $table->unsignedBigInteger('elemento_medible_id')->nullable();
    $table->unsignedBigInteger('procedimiento_id')->nullable();
    
    $table->date('fecha_vigencia')->nullable();
    $table->unsignedBigInteger('cargado_por')->nullable();
    $table->boolean('activo')->default(true);
    
    $table->enum('estado', ['borrador', 'en_revision', 'aprobado'])->default('borrador');
    $table->string('version_activa', 20)->default('1.0');
    
    $table->timestamps();
    
    // Foreign Keys
    $table->foreign('hospital_id')
          ->references('id')
          ->on('hospitals')
          ->onDelete('cascade');
    $table->foreign('ambito_id')
          ->references('id')
          ->on('ambitos')
          ->onDelete('set null');
    $table->foreign('estandar_id')
          ->references('id')
          ->on('estandares')
          ->onDelete('set null');
    $table->foreign('elemento_medible_id')
          ->references('id')
          ->on('elemento_medibles')
          ->onDelete('set null');
    $table->foreign('cargado_por')
          ->references('id')
          ->on('users')
          ->onDelete('set null');
    
    // Índices
    $table->index('estado');
    $table->index('activo');
    $table->index('fecha_vigencia');
});
```

---

### 7. Tabla: protocolo_versiones
```sql
CREATE TABLE protocolo_versiones (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    protocolo_id BIGINT UNSIGNED NOT NULL,
    numero_version VARCHAR(20) NOT NULL,
    archivo VARCHAR(255),
    cambios TEXT,
    creado_por BIGINT UNSIGNED,
    activo BOOLEAN DEFAULT true,
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    KEY fk_protocolo_version (protocolo_id),
    KEY fk_user_version (creado_por),
    UNIQUE KEY uk_version (protocolo_id, numero_version),
    
    CONSTRAINT fk_protocolo_version
        FOREIGN KEY (protocolo_id) REFERENCES protocolos(id) ON DELETE CASCADE,
    CONSTRAINT fk_user_version
        FOREIGN KEY (creado_por) REFERENCES users(id) ON DELETE SET NULL
);
```

#### En Laravel:
```php
Schema::create('protocolo_versiones', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('protocolo_id');
    $table->string('numero_version', 20);
    $table->string('archivo')->nullable();
    $table->text('cambios')->nullable();
    $table->unsignedBigInteger('creado_por')->nullable();
    $table->boolean('activo')->default(true);
    $table->timestamps();
    
    $table->foreign('protocolo_id')
          ->references('id')
          ->on('protocolos')
          ->onDelete('cascade');
    $table->foreign('creado_por')
          ->references('id')
          ->on('users')
          ->onDelete('set null');
    
    $table->unique(['protocolo_id', 'numero_version']);
});
```

---

### 8. Tabla: protocolo_indices
```sql
CREATE TABLE protocolo_indices (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    protocolo_id BIGINT UNSIGNED NOT NULL UNIQUE,
    contenido_texto LONGTEXT,
    protocolo_version_id BIGINT UNSIGNED,
    indexado BOOLEAN DEFAULT false,
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    KEY fk_protocolo_index (protocolo_id),
    KEY fk_version_index (protocolo_version_id),
    FULLTEXT INDEX ft_contenido (contenido_texto),
    
    CONSTRAINT fk_protocolo_index
        FOREIGN KEY (protocolo_id) REFERENCES protocolos(id) ON DELETE CASCADE,
    CONSTRAINT fk_version_index
        FOREIGN KEY (protocolo_version_id) REFERENCES protocolo_versiones(id) ON DELETE SET NULL
);
```

#### En Laravel:
```php
Schema::create('protocolo_indices', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('protocolo_id')->unique();
    $table->longText('contenido_texto')->nullable();
    $table->unsignedBigInteger('protocolo_version_id')->nullable();
    $table->boolean('indexado')->default(false);
    $table->timestamps();
    
    $table->foreign('protocolo_id')
          ->references('id')
          ->on('protocolos')
          ->onDelete('cascade');
    $table->foreign('protocolo_version_id')
          ->references('id')
          ->on('protocolo_versiones')
          ->onDelete('set null');
    
    // FULLTEXT index
    $table->fullText('contenido_texto');
});
```

---

### 9. Tabla: evaluaciones
```sql
CREATE TABLE evaluaciones (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    hospital_id BIGINT UNSIGNED NOT NULL,
    estandar_id BIGINT UNSIGNED NOT NULL,
    evaluador_id BIGINT UNSIGNED,
    fecha_evaluacion DATE NOT NULL,
    porcentaje_avanzado DECIMAL(5, 2) DEFAULT 0.00,
    estado ENUM('pendiente', 'en_progreso', 'cumple', 'cumple_parcial', 'no_cumple') DEFAULT 'pendiente',
    observaciones TEXT,
    elementos_medibles TEXT,
    evidencias VARCHAR(255),
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    KEY fk_hospital_eval (hospital_id),
    KEY fk_estandar_eval (estandar_id),
    KEY fk_evaluador_eval (evaluador_id),
    INDEX idx_estado (estado),
    INDEX idx_fecha (fecha_evaluacion),
    UNIQUE KEY uk_evaluacion (hospital_id, estandar_id, fecha_evaluacion),
    
    CONSTRAINT fk_hospital_evaluacion
        FOREIGN KEY (hospital_id) REFERENCES hospitals(id) ON DELETE CASCADE,
    CONSTRAINT fk_estandar_evaluacion
        FOREIGN KEY (estandar_id) REFERENCES estandares(id) ON DELETE CASCADE,
    CONSTRAINT fk_evaluador_evaluacion
        FOREIGN KEY (evaluador_id) REFERENCES users(id) ON DELETE SET NULL
);
```

#### En Laravel:
```php
Schema::create('evaluaciones', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('hospital_id');
    $table->unsignedBigInteger('estandar_id');
    $table->unsignedBigInteger('evaluador_id')->nullable();
    $table->date('fecha_evaluacion');
    $table->decimal('porcentaje_avanzado', 5, 2)->default(0);
    $table->enum('estado', ['pendiente', 'en_progreso', 'cumple', 'cumple_parcial', 'no_cumple'])
          ->default('pendiente');
    $table->text('observaciones')->nullable();
    $table->text('elementos_medibles')->nullable();
    $table->string('evidencias')->nullable();
    $table->timestamps();
    
    $table->foreign('hospital_id')
          ->references('id')
          ->on('hospitals')
          ->onDelete('cascade');
    $table->foreign('estandar_id')
          ->references('id')
          ->on('estandares')
          ->onDelete('cascade');
    $table->foreign('evaluador_id')
          ->references('id')
          ->on('users')
          ->onDelete('set null');
    
    $table->unique(['hospital_id', 'estandar_id', 'fecha_evaluacion']);
    $table->index('estado');
    $table->index('fecha_evaluacion');
});
```

---

### 10. Tabla: puntos_verificacion
```sql
CREATE TABLE puntos_verificacion (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    evaluacion_id BIGINT UNSIGNED NOT NULL,
    indice SMALLINT UNSIGNED NOT NULL,
    elemento_index SMALLINT UNSIGNED DEFAULT 0,
    texto TEXT NOT NULL,
    elementos_medibles TEXT,
    estado ENUM('completo', 'parcial', 'no', 'no_aplica') DEFAULT 'no',
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    KEY fk_evaluacion_punto (evaluacion_id),
    INDEX idx_estado (estado),
    UNIQUE KEY uk_punto (evaluacion_id, indice, elemento_index),
    
    CONSTRAINT fk_evaluacion_punto
        FOREIGN KEY (evaluacion_id) REFERENCES evaluaciones(id) ON DELETE CASCADE
);
```

#### En Laravel:
```php
Schema::create('puntos_verificacion', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('evaluacion_id');
    $table->unsignedSmallInteger('indice');
    $table->unsignedSmallInteger('elemento_index')->default(0);
    $table->text('texto');
    $table->text('elementos_medibles')->nullable();
    $table->enum('estado', ['completo', 'parcial', 'no', 'no_aplica'])->default('no');
    $table->timestamps();
    
    $table->foreign('evaluacion_id')
          ->references('id')
          ->on('evaluaciones')
          ->onDelete('cascade');
    
    $table->unique(['evaluacion_id', 'indice', 'elemento_index']);
    $table->index('estado');
});
```

---

### 11. Tabla: audit_logs
```sql
CREATE TABLE audit_logs (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT UNSIGNED,
    model_name VARCHAR(100),
    model_id BIGINT UNSIGNED,
    action ENUM('create', 'update', 'delete') NOT NULL,
    field VARCHAR(100),
    old_value TEXT,
    new_value TEXT,
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    
    KEY fk_user_audit (user_id),
    INDEX idx_model (model_name, model_id),
    INDEX idx_action (action),
    INDEX idx_created (created_at),
    
    CONSTRAINT fk_user_audit
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);
```

#### En Laravel:
```php
Schema::create('audit_logs', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('user_id')->nullable();
    $table->string('model_name', 100);
    $table->unsignedBigInteger('model_id');
    $table->enum('action', ['create', 'update', 'delete']);
    $table->string('field', 100)->nullable();
    $table->text('old_value')->nullable();
    $table->text('new_value')->nullable();
    $table->timestamp('created_at')->useCurrent();
    
    $table->foreign('user_id')
          ->references('id')
          ->on('users')
          ->onDelete('set null');
    
    $table->index(['model_name', 'model_id']);
    $table->index('action');
    $table->index('created_at');
});
```

---

## 🔍 QUERIES SQL ÚTILES

### Consultas Comunes

```sql
-- 1. Obtener todos los protocolos de un hospital
SELECT p.*, h.nombre as hospital_nombre, a.sigla as ambito_sigla
FROM protocolos p
JOIN hospitals h ON p.hospital_id = h.id
LEFT JOIN ambitos a ON p.ambito_id = a.id
WHERE p.hospital_id = 1 AND p.activo = true
ORDER BY p.created_at DESC;

-- 2. Protocolos próximos a expirar (próximos 30 días)
SELECT p.*, h.nombre
FROM protocolos p
JOIN hospitals h ON p.hospital_id = h.id
WHERE p.fecha_vigencia IS NOT NULL
  AND p.fecha_vigencia >= CURDATE()
  AND p.fecha_vigencia <= DATE_ADD(CURDATE(), INTERVAL 30 DAY)
  AND p.activo = true;

-- 3. Protocolos expirados
SELECT p.*, h.nombre
FROM protocolos p
JOIN hospitals h ON p.hospital_id = h.id
WHERE p.fecha_vigencia IS NOT NULL
  AND p.fecha_vigencia < CURDATE()
  AND p.activo = true;

-- 4. Versiones de un protocolo específico
SELECT pv.*, u.name as creado_por_nombre
FROM protocolo_versiones pv
JOIN users u ON pv.creado_por = u.id
WHERE pv.protocolo_id = 156
ORDER BY pv.numero_version DESC;

-- 5. Obtener es estándares con sus elementos medibles y procedimientos
SELECT 
    e.id, e.codigo, e.descripcion,
    em.id as elemento_id, em.orden as elemento_orden,
    emp.id as procedimiento_id, emp.numero_procedimiento
FROM estandares e
LEFT JOIN elemento_medibles em ON e.id = em.estandar_id
LEFT JOIN elemento_medible_procedimientos emp ON em.id = emp.elemento_medible_id
WHERE e.ambito_id = 5
ORDER BY e.orden, em.orden, emp.numero_procedimiento;

-- 6. Búsqueda de protocolos por palabra clave
SELECT p.*, h.nombre, pi.contenido_texto
FROM protocolos p
JOIN hospitals h ON p.hospital_id = h.id
LEFT JOIN protocolo_indices pi ON p.id = pi.protocolo_id
WHERE MATCH(pi.contenido_texto) AGAINST('COVID-19' IN BOOLEAN MODE)
  AND p.activo = true;

-- 7. Auditoría completa de un protocolo
SELECT al.*, u.name as usuario_nombre
FROM audit_logs al
LEFT JOIN users u ON al.user_id = u.id
WHERE al.model_name = 'Protocolo' AND al.model_id = 156
ORDER BY al.created_at DESC;

-- 8. Evaluaciones de un hospital
SELECT 
    ev.id, ev.fecha_evaluacion, ev.estado, ev.porcentaje_avanzado,
    es.codigo as estandar_codigo, es.descripcion,
    u.name as evaluador_nombre,
    COUNT(pv.id) as total_puntos,
    SUM(CASE WHEN pv.estado = 'completo' THEN 1 ELSE 0 END) as puntos_completos
FROM evaluaciones ev
JOIN estandares es ON ev.estandar_id = es.id
LEFT JOIN users u ON ev.evaluador_id = u.id
LEFT JOIN puntos_verificacion pv ON ev.id = pv.evaluacion_id
WHERE ev.hospital_id = 1
GROUP BY ev.id
ORDER BY ev.fecha_evaluacion DESC;

-- 9. Protocolo con toda su jerarquía
SELECT 
    p.id as protocolo_id, p.titulo, p.estado, p.version_activa,
    h.nombre as hospital,
    a.sigla as ambito,
    e.codigo as estandar,
    em.texto as elemento_medible,
    emp.numero_procedimiento,
    u.name as cargado_por
FROM protocolos p
LEFT JOIN hospitals h ON p.hospital_id = h.id
LEFT JOIN ambitos a ON p.ambito_id = a.id
LEFT JOIN estandares e ON p.estandar_id = e.id
LEFT JOIN elemento_medibles em ON p.elemento_medible_id = em.id
LEFT JOIN elemento_medible_procedimientos emp ON emp.id = p.procedimiento_id
LEFT JOIN users u ON p.cargado_por = u.id
WHERE p.id = 156;

-- 10. Estadísticas: Cantidad de protocolos por estado
SELECT 
    estado,
    COUNT(*) as cantidad,
    COUNT(CASE WHEN fecha_vigencia IS NOT NULL THEN 1 END) as con_vigencia
FROM protocolos
WHERE activo = true
GROUP BY estado;
```

---

## 📊 ESTADÍSTICAS Y REPORTES SQL

```sql
-- Reporte: Protocolos por Ámbito y Hospital
SELECT 
    h.nombre as hospital,
    a.sigla as ambito,
    a.nombre as nombre_ambito,
    COUNT(p.id) as total_protocolos,
    COUNT(CASE WHEN p.estado = 'aprobado' THEN 1 END) as aprobados,
    COUNT(CASE WHEN p.estado = 'en_revision' THEN 1 END) as en_revision,
    COUNT(CASE WHEN p.estado = 'borrador' THEN 1 END) as borradores
FROM protocolos p
JOIN hospitals h ON p.hospital_id = h.id
JOIN ambitos a ON p.ambito_id = a.id
WHERE p.activo = true
GROUP BY h.id, a.id
ORDER BY h.nombre, a.nombre;

-- Reporte: Versiones de Protocolos
SELECT 
    p.titulo,
    COUNT(pv.id) as total_versiones,
    MAX(pv.numero_version) as version_maxima,
    MAX(pv.created_at) as ultima_actualizacion
FROM protocolos p
LEFT JOIN protocolo_versiones pv ON p.id = pv.protocolo_id
WHERE p.activo = true
GROUP BY p.id
HAVING total_versiones > 0
ORDER BY total_versiones DESC;

-- Reporte: Evaluaciones por Estado
SELECT 
    h.nombre as hospital,
    ev.estado,
    COUNT(ev.id) as cantidad,
    AVG(ev.porcentaje_avanzado) as porcentaje_promedio,
    MAX(ev.fecha_evaluacion) as ultima_evaluacion
FROM evaluaciones ev
JOIN hospitals h ON ev.hospital_id = h.id
GROUP BY h.id, ev.estado
ORDER BY h.nombre, ev.estado;
```

---

## ✅ CHECKLIST DE MIGRACIONES LARAVEL

```bash
# 1. Crear archivo de seed con datos iniciales
php artisan make:seeder HospitalSeeder
php artisan make:seeder AmbitoSeeder
php artisan make:seeder EstandarSeeder

# 2. Ejecutar migraciones
php artisan migrate

# 3. Crear índices después de migrar (si es necesario)
php artisan migrate:refresh --seed

# 4. Verificar tablas
php artisan tinker
> DB::table('hospitals')->count();
> DB::table('protocolos')->count();

# 5. Crear índices full-text si es necesario
php artisan tinker
> DB::statement('ALTER TABLE protocolo_indices ADD FULLTEXT INDEX ft_contenido (contenido_texto);');

```

---

Este documento proporciona el esquema SQL completo que necesitas para implementar todo en Laravel con MySQL/MariaDB. ¿Alguna aclaración?
