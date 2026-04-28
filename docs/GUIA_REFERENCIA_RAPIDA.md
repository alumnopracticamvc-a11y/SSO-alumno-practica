# 🚀 GUÍA RÁPIDA DE REFERENCIA - Protocolos y Ámbitos

## 📌 RESUMEN DE TABLAS

| Tabla | Propósito | Rows Típicas |
|-------|-----------|--------------|
| `hospitals` | Hospitales del sistema | 5-20 |
| `ambitos` | Áreas de evaluación (DP, CAL, GCL, etc) | 20-50 |
| `estandares` | Características a evaluar | 500-5000 |
| `elemento_medibles` | Sub-divisiones de estándares | 1000-10000 |
| `elemento_medible_procedimientos` | Procedimientos 1-6 de cada elemento | 5000-60000 |
| `protocolos` | Documentos de referencia (PDF, Word, Excel) | 100-500 |
| `protocolo_versiones` | Histórico de cambios de protocolos | 200-1000 |
| `protocolo_indices` | Índice full-text para búsqueda | 100-500 |
| `evaluaciones` | Evaluaciones completadas | 1000-10000 |
| `puntos_verificacion` | Detalles de cada evaluación | 10000-100000 |
| `audit_logs` | Registro de auditoría de cambios | 100000+ |

---

## 🔗 RELACIONES PRINCIPALES

```
Hospital (1) ──── (N) Ámbito ──── (N) Estándar ──── (N) Elemento Medible ──── (N) Procedimiento
                       │                              │                             │
                       │                              │                             │
                       └──── (N) Protocolo ──────────┘                             │
                       │           │                                               │
                       │           └─── (1) Versiones del Protocolo               │
                       │           └─── (1) Índice de Búsqueda                    │
                       │
                       └──── (N) Evaluaciones ──────────────────────────────────┘
                               │
                               └─── (N) Puntos de Verificación
```

---

## 📋 CAMPOS CRÍTICOS POR TABLA

### Hospitals
```php
$table->string('nombre', 150)->unique();      // "Hospital Regional O'Higgins"
$table->enum('nivel_complejidad', ['baja', 'media', 'alta']);
$table->boolean('activo')->default(true);     // Soft delete
```

### Ámbitos
```php
$table->string('sigla', 10);       // "DP", "CAL", "GCL", "GLP", "GR"
$table->string('nombre', 200);      // "Dirección y Planificación"
$table->unsignedSmallInteger('orden');  // Para ordenar en UI
```

### Estándares
```php
$table->string('codigo', 50)->unique();     // "DP-1.1" ← IDENTIFICADOR ÚNICO
$table->boolean('obligatorio')->default(true);
$table->unsignedSmallInteger('orden');
```

### Elemento Medible
```php
$table->unsignedSmallInteger('orden');      // 1, 2, 3...
$table->text('texto');
$table->json('procedimientos_por_area');    // {"PQ":"1,2,3", "Med":"1,2,5"}
```

### Procedimiento de Elemento Medible
```php
$table->unsignedSmallInteger('numero_procedimiento');  // 1-6 (CHECK)
$table->json('procedimientos_por_area');
```

### Protocolos
```php
$table->string('titulo', 200);
$table->enum('estado', ['borrador', 'en_revision', 'aprobado']);
$table->string('version_activa', 20);       // "1.0", "1.1", "2.0"
$table->date('fecha_vigencia')->nullable();  
$table->boolean('activo')->default(true);   // Soft delete
```

**Jerarquía (todas nullable):**
```php
$table->unsignedBigInteger('ambito_id')->nullable();
$table->unsignedBigInteger('estandar_id')->nullable();
$table->unsignedBigInteger('elemento_medible_id')->nullable();
$table->unsignedBigInteger('procedimiento_id')->nullable();
```

### Protocolo Versiones
```php
$table->string('numero_version', 20);       // Formato libre: "1.0", "2.0", "1.1.5"
$table->unique(['protocolo_id', 'numero_version']);  // No versiones duplicadas
$table->text('cambios');                    // "Agregados procedimientos COVID"
```

### Evaluaciones
```php
$table->unique(['hospital_id', 'estandar_id', 'fecha_evaluacion']);  // Una por día/estándar
$table->decimal('porcentaje_avanzado', 5, 2);  // 0-100%
$table->enum('estado', ['pendiente', 'en_progreso', 'cumple', 'cumple_parcial', 'no_cumple']);
```

### Puntos de Verificación
```php
$table->unique(['evaluacion_id', 'indice', 'elemento_index']);  // Único por evaluación
$table->enum('estado', ['completo', 'parcial', 'no', 'no_aplica']);
```

---

## 🔑 ÍNDICES IMPORTANTES

```sql
-- Búsquedas fulltexten
FULLTEXT INDEX ft_contenido ON protocolo_indices(contenido_texto);

-- Filtros comunes
INDEX idx_estado ON protocolos(estado);
INDEX idx_activo ON protocolos(activo);
INDEX idx_fecha_vigencia ON protocolos(fecha_vigencia);
INDEX idx_modelo ON audit_logs(model_name, model_id);  -- Para auditoría

-- Foreign keys críticas
INDEX fk_hospital ON ambitos(hospital_id);
INDEX fk_ambito ON estandares(ambito_id);
INDEX fk_estandar ON elemento_medibles(estandar_id);
```

---

## 🛠️ OPERACIONES CRUD TÍPICAS EN LARAVEL

### CREATE - Crear Protocolo
```php
$protocolo = Protocolo::create([
    'hospital_id' => 1,
    'titulo' => 'Protocolo X',
    'archivo' => 'path/to/file.pdf',
    'ambito_id' => 5,
    'estandar_id' => 25,
    'estado' => 'borrador',
    'version_activa' => '1.0',
    'cargado_por' => auth()->id(),
]);
```

### READ - Obtener Protocolo con Todo Contexto
```php
$protocolo = Protocolo::with([
    'hospital', 'ambito', 'estandar', 
    'elementoMedible.procedimientos',
    'versiones',
    'indicesBusqueda'
])->find($id);
```

### UPDATE - Cambiar Estado
```php
$protocolo->update(['estado' => 'en_revision']);
AuditLog::log(auth()->user(), 'Protocolo', $protocolo->id, 
    'update', 'estado', 'borrador', 'en_revision');
```

### DELETE - Soft Delete (Inactivar)
```php
$protocolo->update(['activo' => false]);
AuditLog::log(auth()->user(), 'Protocolo', $protocolo->id, 'delete');
```

---

## 📊 SCOPES ÚTILES EN LARAVEL

```php
// Model
class Protocolo extends Model {
    protected static function boot() {
        parent::boot();
        // Solo activos por defecto
        static::addGlobalScope('activos', function ($query) {
            $query->where('activo', true);
        });
    }
}

// Uso
Protocolo::all();              // Solo activos
Protocolo::withoutGlobalScopes()->get();  // Incluyendo inactivos
```

---

## 🔐 MATIZ DE PERMISOS

```php
        Roles →     │ Admin │ Evaluador │ Encargado │ Otros
Acciones ↓          │       │           │           │
────────────────────┼───────┼───────────┼───────────┼────────
Ver Protocolo (Act) │  ✅   │     ✅    │     ✅    │  ✅
Ver Protocolo (Bor) │  ✅   │     ✅    │     ❌    │  ❌
Descargar           │  ✅   │     ✅    │     ✅    │  ✅
Ver Versiones       │  ✅   │     ✅    │     ❌    │  ❌
Crear Versión       │  ✅   │     ✅    │     ❌    │  ❌
Cambiar Estado      │  ✅   │     ✅    │     ❌    │  ❌
Eliminar (soft)     │  ✅   │     ❌    │     ❌    │  ❌
```

---

## 🚨 VALIDACIONES CRÍTICAS

```php
// Protocolo - Número de versión único por protocolo
$table->unique(['protocolo_id', 'numero_version']);

// Elemento Medible - Orden único dentro de estándar
$table->unique(['estandar_id', 'orden']);

// Procedimiento - Max 6 por elemento medible
$table->unsignedSmallInteger('numero_procedimiento');  // 1-6
$table->check('numero_procedimiento BETWEEN 1 AND 6');

// Evaluación - Una por día/estándar/hospital
$table->unique(['hospital_id', 'estandar_id', 'fecha_evaluacion']);
```

---

## 📁 ESTRUCTURA DE CARPETAS LARAVEL

```
proyecto-laravel/
├── app/
│   ├── Models/
│   │   ├── Hospital.php
│   │   ├── Ambito.php
│   │   ├── Estandar.php
│   │   ├── ElementoMedible.php
│   │   ├── ElementoMedibleProcedimiento.php
│   │   ├── Protocolo.php
│   │   ├── ProtocoloVersion.php
│   │   ├── ProtocoloIndex.php
│   │   ├── Evaluacion.php
│   │   ├── PuntoVerificacion.php
│   │   └── AuditLog.php
│   ├── Http/
│   │   └── Controllers/
│   │       ├── HospitalController.php
│   │       ├── AmbitoController.php
│   │       ├── ProtocoloController.php
│   │       ├── ProtocoloVersionController.php
│   │       └── EvaluacionController.php
│   └── Policies/
│       ├── ProtocoloPolicy.php
│       └── EvaluacionPolicy.php
├── database/
│   ├── migrations/
│   │   ├── 2024_XX_XX_create_hospitals_table.php
│   │   ├── 2024_XX_XX_create_ambitos_table.php
│   │   ├── 2024_XX_XX_create_estandares_table.php
│   │   ├── 2024_XX_XX_create_elemento_medibles_table.php
│   │   ├── 2024_XX_XX_create_elemento_medible_procedimientos_table.php
│   │   ├── 2024_XX_XX_create_protocolos_table.php
│   │   ├── 2024_XX_XX_create_protocolo_versiones_table.php
│   │   ├── 2024_XX_XX_create_protocolo_indices_table.php
│   │   ├── 2024_XX_XX_create_evaluaciones_table.php
│   │   ├── 2024_XX_XX_create_puntos_verificacion_table.php
│   │   └── 2024_XX_XX_create_audit_logs_table.php
│   └── seeders/
│       ├── HospitalSeeder.php
│       ├── AmbitoSeeder.php
│       └── EstandarSeeder.php
├── routes/
│   ├── api.php
│   └── web.php
├── resources/
│   └── views/
│       └── protocolos/
│           ├── index.blade.php
│           ├── show.blade.php
│           ├── create.blade.php
│           └── versiones.blade.php
└── config/
    └── protocolos.php
```

---

## 📝 NOMBRADO DE CAMPOS ESTANDARIZADO

```
Tabla           Campos                          Tipo            Notas
────────────────────────────────────────────────────────────────────────
hospitals       id, nombre, activo              PK, string, bool
ambitos         id, sigla, nombre, orden        PK, string, smallint
estandares      id, codigo (UNIQUE), orden      PK, unique, smallint
protocolos      id, titulo, estado, activo      PK, string, enum, bool
versiones       id, numero_version, archivo     PK, string, FILE
evaluaciones    id, estado, porcentaje          PK, enum, decimal
puntos_verif    id, estado, indice              PK, enum, smallint
audit_logs      id, model_name, action, field   PK, string, enum
```

---

## 🎯 CHECKLIST IMPLEMENTACIÓN EN LARAVEL

- [ ] Crear migraciones en orden correcto (IMPORTANTE: FK dependencies)
- [ ] Crear Models con relaciones:
  - [ ] Hospital → Ámbito (1:N)
  - [ ] Ámbito → Estándar (1:N)
  - [ ] Estándar → ElementoMedible (1:N)
  - [ ] ElementoMedible → Procedimiento (1:N)
  - [ ] Hospital → Protocolo (1:N)
  - [ ] Protocolo → ProtocoloVersion (1:N)
  - [ ] Evaluación ↔ Estándar (N:N implícito)
- [ ] Crear Controllers API para cada modelo
- [ ] Implementar Policies para permisos
- [ ] Agregar AuditLog en cada CRUD
- [ ] Crear Seeders con datos iniciales
- [ ] Implementar Global Scopes para soft delete
- [ ] Crear índices full-text para búsqueda
- [ ] Configurar upload de archivos
- [ ] Crear rutas API en `routes/api.php`

---

## 🔍 QUERIES RÁPIDAS

```php
// Total de protocolos por hospital
Hospital::withCount('protocolos')->get();

// Protocolos expirados
Protocolo::where('fecha_vigencia', '<', now())->get();

// Versiones de protocolo
$protocolo->versiones()->orderByDesc('numero_version')->get();

// Todas las evaluaciones sin completar
Evaluacion::whereNotIn('estado', ['cumple', 'cumple_parcial'])->get();

// Auditoría de usuario
AuditLog::where('user_id', auth()->id())->latest()->limit(20)->get();

// Buscar en protocolos
ProtocoloIndex::whereFullText('contenido_texto', 'COVID')->get();
```

---

## 📞 ENDPOINTS API TÍPICOS

```
GET    /api/v1/hospitales
GET    /api/v1/hospitales/{id}
POST   /api/v1/hospitales
PUT    /api/v1/hospitales/{id}
DELETE /api/v1/hospitales/{id}

GET    /api/v1/hospitales/{id}/ambitos
GET    /api/v1/ambitos/{id}/estandares

GET    /api/v1/protocolos
POST   /api/v1/protocolos
GET    /api/v1/protocolos/{id}
GROUP  /api/v1/protocolos/{id}/versiones
POST   /api/v1/protocolos/{id}/crear-version
GET    /api/v1/protocolos/buscar/{termino}

GET    /api/v1/evaluaciones
POST   /api/v1/evaluaciones/{id}/agregar-punto
```

---

## 🎓 EJEMPLO MÍNIMO: CREAR PROTOCOLO CON VERSIÓN

```php
// ProtocoloController@store
public function store(Request $request) {
    $validated = $request->validate([
        'hospital_id' => 'required|exists:hospitals,id',
        'titulo' => 'required|string',
        'archivo' => 'required|file|mimes:pdf,doc,docx,xlsx',
        'ambito_id' => 'nullable|exists:ambitos,id',
        'estandar_id' => 'nullable|exists:estandares,id',
    ]);
    
    // 1. Guardar archivo
    $ruta = $request->file('archivo')->store('protocolos');
    
    // 2. Crear protocolo
    $protocolo = Protocolo::create([
        ...$validated,
        'archivo' => $ruta,
        'cargado_por' => auth()->id(),
        'version_activa' => '1.0',
    ]);
    
    // 3. Crear versión inicial
    ProtocoloVersion::create([
        'protocolo_id' => $protocolo->id,
        'numero_version' => '1.0',
        'archivo' => $ruta,
        'creado_por' => auth()->id(),
        'cambios' => 'Versión inicial',
    ]);
    
    // 4. Log de auditoría
    AuditLog::log(auth()->user(), 'Protocolo', 
        $protocolo->id, 'create');
    
    return response()->json($protocolo);
}
```

---

## ⚠️ ERRORES COMUNES

| Error | Causa | Solución |
|-------|-------|----------|
| FK constraint failed | Crear registro sin padre | Crear padre primero |
| Duplicate key | Violación de UNIQUE | Validar en request |
| NULL en FK | Permitir solo FK requerida | Usar nullable() si intentado |
| Auditoría no funciona | No registrando cambios | Agregar AuditLog::log() |
| Soft delete no funciona | Falta Global Scope | Implementar addGlobalScope |
| Búsqueda lenta | Sin FULLTEXT index | Crear FULLTEXT INDEX |

---

Este documento es tu referencia rápida. Para detalles, consulta los otros 3 documentos complementarios. ✅
