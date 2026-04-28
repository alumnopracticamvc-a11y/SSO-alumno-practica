# Estructura de Protocolos y Ámbitos para Laravel/PHP

## 📋 Resumen Ejecutivo

Este documento detalla cómo están organizados los **Protocolos** y **Ámbitos** en el proyecto Django actual, para que puedas replicar la misma estructura en un proyecto Laravel/PHP.

---

## 1. ESTRUCTURA JERÁRQUICA

```
Hospital
    ├── Ámbito (DP, CAL, GCL, GLP, etc.)
    │   ├── Estándar/Característica (DP-1, DP-1.1, CAL-2, etc.)
    │   │   ├── Elemento Medible (sub-divisiones de características)
    │   │   │   ├── Procedimiento 1
    │   │   │   ├── Procedimiento 2
    │   │   │   ├── Procedimiento 3
    │   │   │   ├── Procedimiento 4
    │   │   │   ├── Procedimiento 5
    │   │   │   └── Procedimiento 6
    │   │   └── Evaluaciones
    │   │       └── Puntos de Verificación
    │   └── Protocolos (archivos de referencia)
    │       ├── Protocolo Version 1.0
    │       ├── Protocolo Version 1.1
    │       └── Protocolo Version 2.0
```

---

## 2. MODELOS DE DATOS EN DJANGO

### 2.1 Hospital
```python
class Hospital(models.Model):
    nombre                  # CharField(max_length=150, unique=True)
    comuna                  # CharField(max_length=100)
    nivel_complejidad       # choices: baja, media, alta
    codigo_deis             # CharField(max_length=20)
    numero_acreditaciones   # PositiveSmallIntegerField
    direccion               # TextField
    activo                  # BooleanField
```

**En Laravel:**
```php
// Database/migrations/xxx_create_hospitals_table.php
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
});

// App/Models/Hospital.php
class Hospital extends Model {
    protected $fillable = [
        'nombre', 'comuna', 'nivel_complejidad', 'codigo_deis',
        'numero_acreditaciones', 'direccion', 'activo'
    ];
    
    public function ambitos() {
        return $this->hasMany(Ambito::class);
    }
    
    public function protocolos() {
        return $this->hasMany(Protocolo::class);
    }
}
```

---

### 2.2 Ámbito
```python
class Ambito(models.Model):
    nombre          # CharField(max_length=200)
    sigla           # CharField(max_length=10)  # "DP", "CAL", "GCL", "GLP", etc.
    tipo            # choices: general, especifico
    orden           # PositiveSmallIntegerField
    hospital        # ForeignKey(Hospital, null=True, blank=True)
                    # Si es null → ámbito global (aplica a todos los hospitales)
```

**En Laravel:**
```php
// Migration
Schema::create('ambitos', function (Blueprint $table) {
    $table->id();
    $table->string('nombre', 200);
    $table->string('sigla', 10);
    $table->enum('tipo', ['general', 'especifico'])->default('general');
    $table->unsignedSmallInteger('orden')->default(10);
    $table->unsignedBigInteger('hospital_id')->nullable();
    $table->foreign('hospital_id')->references('id')->on('hospitals');
    $table->timestamps();
});

// Model
class Ambito extends Model {
    protected $fillable = ['nombre', 'sigla', 'tipo', 'orden', 'hospital_id'];
    
    public function hospital() {
        return $this->belongsTo(Hospital::class);
    }
    
    public function estandares() {
        return $this->hasMany(Estandar::class);
    }
    
    public function protocolos() {
        return $this->hasMany(Protocolo::class);
    }
}
```

**Ejemplos de Ámbitos:**
- DP: Dirección y Planificación
- CAL: Calidad y Seguridad
- GCL: Gestión Clínica
- GLP: Gestión de Personas
- GR: Gestión de Recursos

---

### 2.3 Estándar/Característica
```python
class Estandar(models.Model):
    ambito                          # ForeignKey(Ambito)
    componente                      # CharField("DP-1")
    codigo                          # CharField("DP-1.1")  ← IDENTIFICADOR ÚNICO
    descripcion                     # TextField
    umbral_cumplimiento             # CharField("80%")
    orden                           # PositiveSmallIntegerField
    elementos_medibles_legacy       # TextField (deprecated)
    puntos_verificacion             # TextField (tabla)
    obligatorio                     # BooleanField
```

**En Laravel:**
```php
Schema::create('estandares', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('ambito_id');
    $table->string('componente', 20)->nullable();
    $table->string('codigo', 50)->unique();  // "DP-1.1"
    $table->text('descripcion');
    $table->string('umbral_cumplimiento', 50);
    $table->unsignedSmallInteger('orden')->default(0);
    $table->text('elementos_medibles_legacy')->nullable();
    $table->text('puntos_verificacion')->nullable();
    $table->boolean('obligatorio')->default(true);
    $table->foreign('ambito_id')->references('id')->on('ambitos');
    $table->timestamps();
});

class Estandar extends Model {
    public function ambito() {
        return $this->belongsTo(Ambito::class);
    }
    
    public function elementosMedibles() {
        return $this->hasMany(ElementoMedible::class);
    }
    
    public function evaluaciones() {
        return $this->hasMany(Evaluacion::class);
    }
}
```

**Ejemplo:**
```
Código: DP-1.1
Descripción: "Existe un plan estratégico comunicado al personal..."
Obligatorio: true
Umbral: 80%
```

---

### 2.4 Elemento Medible
```python
class ElementoMedible(models.Model):
    estandar                            # ForeignKey(Estandar)
    orden                               # PositiveSmallIntegerField(1, 2, 3...)
    texto                               # TextField
    puntos_verificacion_no_aplica       # TextField("Dirección,UPC Ad,Med")
    procedimientos_por_area             # JSONField
                                        # {"PQ": "1,2,3", "Med": "1,2,5"}
```

**En Laravel:**
```php
Schema::create('elemento_medibles', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('estandar_id');
    $table->unsignedSmallInteger('orden')->default(1);
    $table->text('texto');
    $table->text('puntos_verificacion_no_aplica')->nullable();
    $table->json('procedimientos_por_area')->nullable();  // {"PQ": "1,2,3"}
    $table->foreign('estandar_id')->references('id')->on('estandares');
    $table->unique(['estandar_id', 'orden']);
    $table->timestamps();
});

class ElementoMedible extends Model {
    protected $casts = [
        'procedimientos_por_area' => 'array',
    ];
    
    public function estandar() {
        return $this->belongsTo(Estandar::class);
    }
    
    public function procedimientos() {
        return $this->hasMany(ElementoMedibleProcedimiento::class);
    }
    
    public function getCodigoElemento() {
        // Retorna: "GLC 3.3.1"
        $codigo = $this->estandar->codigo;
        $sigla = $this->estandar->ambito->sigla;
        $codigo_numerico = explode('-', $codigo)[1] ?? $codigo;
        return "{$sigla} {$codigo_numerico}.{$this->orden}";
    }
}
```

---

### 2.5 Procedimiento de Elemento Medible
```python
class ElementoMedibleProcedimiento(models.Model):
    elemento_medible                # ForeignKey(ElementoMedible)
    numero_procedimiento            # PositiveSmallIntegerField(1-6)
    procedimientos_por_area         # JSONField
                                    # {"PQ": "1,2,3,5,6", "Med": "1,2,5,6"}
    descripcion                     # TextField
    activo                          # BooleanField
```

**Proposito:** Permite subdividir cada Elemento Medible en hasta 6 procedimientos diferentes, con procedimientos específicos por área (PQ, Med, Cir. Ad, etc.)

**Ejemplo:**
```
GCL 3.3 (ElementoMedible) se divide en:
  ├─ GCL 3.3.1: PQ(1,3), Med(1,2,5)
  ├─ GCL 3.3.2: PQ(1,2,3,5), Med(1,2,5,6)
  ├─ GCL 3.3.3: ...
  ... hasta GCL 3.3.6
```

**En Laravel:**
```php
Schema::create('elemento_medible_procedimientos', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('elemento_medible_id');
    $table->unsignedSmallInteger('numero_procedimiento'); // 1-6
    $table->json('procedimientos_por_area');
    $table->text('descripcion')->nullable();
    $table->boolean('activo')->default(true);
    $table->foreign('elemento_medible_id')->references('id')
          ->on('elemento_medibles');
    $table->unique(['elemento_medible_id', 'numero_procedimiento']);
    $table->timestamps();
});

class ElementoMedibleProcedimiento extends Model {
    protected $casts = [
        'procedimientos_por_area' => 'array',
    ];
    
    public function elementoMedible() {
        return $this->belongsTo(ElementoMedible::class);
    }
    
    public function getCodigoCompleto() {
        // Retorna: "GLC 3.3.1"
        $codigo_elemento = $this->elementoMedible->getCodigoElemento();
        return "{$codigo_elemento}.{$this->numero_procedimiento}";
    }
}
```

---

## 3. PROTOCOLOS

### 3.1 Protocolo (Documento Principal)

```python
class Protocolo(models.Model):
    ESTADO_CHOICES = [
        ('borrador', 'Borrador'),
        ('en_revision', 'En Revisión'),
        ('aprobado', 'Aprobado'),
    ]
    
    hospital                    # ForeignKey(Hospital)
    titulo                      # CharField(max_length=200)
    descripcion                 # TextField
    archivo                     # FileField(upload_to='protocolos/%Y/%m/%d/')
    archivo_indicadores         # FileField(optional)
    formato                     # choices: pdf, doc, xlsx, otros
    
    # Hierarquía (puede apuntar a cualquier nivel)
    ambito                      # ForeignKey(Ambito, null=True)
    estandar                    # ForeignKey(Estandar, null=True)
    elemento_medible            # ForeignKey(ElementoMedible, null=True)
    procedimiento               # ForeignKey(Procedimiento, null=True)
    
    fecha_vigencia              # DateField(null=True)  # "válido hasta..."
    cargado_por                 # ForeignKey(User)
    fecha_carga                 # DateTimeField(auto_now_add)
    fecha_actualizacion         # DateTimeField(auto_now)
    activo                      # BooleanField  # Soft delete
    
    # Estados
    estado                      # choices: borrador, en_revision, aprobado
    
    # Versionado
    version_activa              # CharField("1.0", "1.1", "2.0")
```

**Flujo de Estados:**
```
Borrador → En Revisión → Aprobado
```

**Característica: Soft Delete**
```python
# Solo retorna protocolos activos
Protocolo.objects.all()

# Incluye protocolos inactivos (borrados)
Protocolo.objects.todos()
```

**En Laravel:**
```php
Schema::create('protocolos', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('hospital_id');
    $table->string('titulo', 200);
    $table->text('descripcion')->nullable();
    $table->string('archivo')->nullable();
    $table->string('archivo_indicadores')->nullable();
    $table->enum('formato', ['pdf', 'doc', 'xlsx', 'otros'])->default('otros');
    
    // Jerarquía multinivel
    $table->unsignedBigInteger('ambito_id')->nullable();
    $table->unsignedBigInteger('estandar_id')->nullable();
    $table->unsignedBigInteger('elemento_medible_id')->nullable();
    $table->unsignedBigInteger('procedimiento_id')->nullable();
    
    $table->date('fecha_vigencia')->nullable();
    $table->unsignedBigInteger('cargado_por')->nullable();
    $table->boolean('activo')->default(true);
    
    $table->enum('estado', ['borrador', 'en_revision', 'aprobado'])->default('borrador');
    $table->string('version_activa', 20)->default('1.0');
    
    $table->foreign('hospital_id')->references('id')->on('hospitals');
    $table->foreign('ambito_id')->references('id')->on('ambitos');
    $table->foreign('estandar_id')->references('id')->on('estandares');
    $table->foreign('elemento_medible_id')->references('id')->on('elemento_medibles');
    $table->foreign('cargado_por')->references('id')->on('users');
    
    $table->timestamps();
});

// Model
class Protocolo extends Model {
    protected $fillable = [
        'hospital_id', 'titulo', 'descripcion', 'archivo', 
        'formato', 'ambito_id', 'estandar_id', 'estado',
        'fecha_vigencia', 'cargado_por', 'version_activa'
    ];
    
    protected $casts = [
        'fecha_vigencia' => 'date',
        'created_at' => 'datetime',
        'updated_at' => 'datetime',
    ];
    
    // Soft delete simulado
    protected static function boot() {
        parent::boot();
        static::addGlobalScope('activos', function ($query) {
            $query->where('activo', true);
        });
    }
    
    public function hospital() {
        return $this->belongsTo(Hospital::class);
    }
    
    public function ambito() {
        return $this->belongsTo(Ambito::class);
    }
    
    public function estandar() {
        return $this->belongsTo(Estandar::class);
    }
    
    public function elementoMedible() {
        return $this->belongsTo(ElementoMedible::class);
    }
    
    public function versiones() {
        return $this->hasMany(ProtocoloVersion::class);
    }
    
    public function indicesBusqueda() {
        return $this->hasOne(ProtocoloIndex::class);
    }
    
    // Scope: incluir inactivos (soft deleted)
    public function scope($query) {
        return $query->withoutGlobalScope('activos')->where('activo', false);
    }
    
    // Métodos auxiliares
    public function estaExpirado() {
        if (!$this->fecha_vigencia) return false;
        return now()->date() > $this->fecha_vigencia->date();
    }
    
    public function estaPorExpirar() {
        if (!$this->fecha_vigencia) return false;
        $fechaAlerta = $this->fecha_vigencia->subDays(30);
        return now()->date() >= $fechaAlerta && now()->date() <= $this->fecha_vigencia->date();
    }
    
    public function getAmbitoEstandarDisplay() {
        // Retorna compatibilidad con jerarquía
        if ($this->procedimiento) {
            return $this->procedimiento->getCodigoSinElementoMedible();
        } elseif ($this->elemento_medible) {
            return $this->elemento_medible->getCodigoElemento();
        } elseif ($this->estandar) {
            $codigo = explode('-', $this->estandar->codigo)[1] ?? $this->estandar->codigo;
            return "{$this->ambito->sigla} {$codigo}";
        } elseif ($this->ambito) {
            return $this->ambito->sigla;
        }
        return null;
    }
}
```

---

### 3.2 Versión de Protocolo

```python
class ProtocoloVersion(models.Model):
    protocolo               # ForeignKey(Protocolo, related_name='versiones')
    numero_version          # CharField("1.0", "1.1", "2.0")
    archivo                 # FileField(upload_to='protocolos_versiones/%Y/%m/%d/')
    cambios                 # TextField("Agregados procedimientos COVID-19")
    creado_por              # ForeignKey(User)
    fecha_creacion          # DateTimeField(auto_now_add)
    activo                  # BooleanField
    
    Meta:
        unique_together = [['protocolo', 'numero_version']]
        ordering = ['-numero_version']
```

**Propósito:** Control de versiones y auditoría histórica

**En Laravel:**
```php
Schema::create('protocolo_versiones', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('protocolo_id');
    $table->string('numero_version', 20);
    $table->string('archivo')->nullable();
    $table->text('cambios')->nullable();
    $table->unsignedBigInteger('creado_por')->nullable();
    $table->boolean('activo')->default(true);
    $table->foreign('protocolo_id')->references('id')->on('protocolos');
    $table->foreign('creado_por')->references('id')->on('users');
    $table->unique(['protocolo_id', 'numero_version']);
    $table->timestamps();
});

class ProtocoloVersion extends Model {
    protected $fillable = [
        'protocolo_id', 'numero_version', 'archivo', 'cambios', 'creado_por', 'activo'
    ];
    
    public function protocolo() {
        return $this->belongsTo(Protocolo::class);
    }
    
    public function creadoPor() {
        return $this->belongsTo(User::class, 'creado_por');
    }
}
```

---

### 3.3 Índice de Búsqueda de Protocolo

```python
class ProtocoloIndex(models.Model):
    protocolo                   # OneToOneField(Protocolo)
    contenido_texto             # TextField  # Texto extraído del PDF
    protocolo_version           # ForeignKey(ProtocoloVersion)
    fecha_indexacion            # DateTimeField(auto_now)
    indexado                    # BooleanField  # ¿Completo o parcial?
```

**Propósito:** Full-text search en contenido de PDFs

**En Laravel:**
```php
Schema::create('protocolo_indices', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('protocolo_id')->unique();
    $table->longText('contenido_texto')->nullable();
    $table->unsignedBigInteger('protocolo_version_id')->nullable();
    $table->boolean('indexado')->default(false);
    $table->foreign('protocolo_id')->references('id')->on('protocolos');
    $table->foreign('protocolo_version_id')->references('id')->on('protocolo_versiones');
    $table->timestamps();
});

class ProtocoloIndex extends Model {
    public function protocolo() {
        return $this->belongsTo(Protocolo::class);
    }
    
    public function protocoVersion() {
        return $this->belongsTo(ProtocoloVersion::class);
    }
    
    // Para buscar
    public static function buscar($termino) {
        return static::where('contenido_texto', 'like', "%{$termino}%")
                     ->with('protocolo');
    }
}
```

---

## 4. EVALUACIONES

### 4.1 Evaluación

```python
class Evaluacion(models.Model):
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('en_progreso', 'En progreso'),
        ('cumple', 'Cumple'),
        ('cumple_parcial', 'Cumple parcial'),
        ('no_cumple', 'No cumple'),
    ]
    
    hospital                    # ForeignKey(Hospital)
    estandar                    # ForeignKey(Estandar)
    evaluador                   # ForeignKey(User)
    fecha_evaluacion            # DateField
    porcentaje_avanzado         # DecimalField(0-100)  # % cumplimiento
    estado                      # choices (arriba)
    observaciones               # TextField
    elementos_medibles          # TextField
    evidencias                  # FileField
    
    Meta:
        unique_together = ['hospital', 'estandar', 'fecha_evaluacion']
```

**En Laravel:**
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
    $table->foreign('hospital_id')->references('id')->on('hospitals');
    $table->foreign('estandar_id')->references('id')->on('estandares');
    $table->foreign('evaluador_id')->references('id')->on('users');
    $table->unique(['hospital_id', 'estandar_id', 'fecha_evaluacion']);
    $table->timestamps();
});
```

---

### 4.2 Punto de Verificación

```python
class PuntoVerificacion(models.Model):
    evaluacion                  # ForeignKey(Evaluacion)
    indice                      # PositiveSmallIntegerField
    elemento_index              # PositiveSmallIntegerField
    texto                       # TextField
    elementos_medibles          # TextField
    estado                      # choices: completo, parcial, no, no_aplica
    
    Meta:
        unique_together = ['evaluacion', 'indice', 'elemento_index']
```

**En Laravel:**
```php
Schema::create('puntos_verificacion', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('evaluacion_id');
    $table->unsignedSmallInteger('indice');
    $table->unsignedSmallInteger('elemento_index')->default(0);
    $table->text('texto');
    $table->text('elementos_medibles')->nullable();
    $table->enum('estado', ['completo', 'parcial', 'no', 'no_aplica'])
          ->default('no');
    $table->foreign('evaluacion_id')->references('id')->on('evaluaciones');
    $table->unique(['evaluacion_id', 'indice', 'elemento_index']);
    $table->timestamps();
});
```

---

## 5. AUDITORÍA

### 5.1 AuditLog

```python
class AuditLog(models.Model):
    ACTIONS = [('create', 'Create'), ('update', 'Update'), ('delete', 'Delete')]
    
    user                        # ForeignKey(User)
    content_type                # ForeignKey(ContentType)
    object_id                   # CharField
    action                      # choices: create, update, delete
    field                       # CharField (¿qué campo cambió?)
    old_value                   # TextField
    new_value                   # TextField
    timestamp                   # DateTimeField(auto_now_add)
```

**En Laravel:**
```php
Schema::create('audit_logs', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('user_id')->nullable();
    $table->string('model_name');  // 'Protocolo', 'Evaluacion', etc
    $table->unsignedBigInteger('model_id');
    $table->enum('action', ['create', 'update', 'delete']);
    $table->string('field')->nullable();
    $table->text('old_value')->nullable();
    $table->text('new_value')->nullable();
    $table->foreign('user_id')->references('id')->on('users');
    $table->timestamps();
});

class AuditLog extends Model {
    protected $fillable = [
        'user_id', 'model_name', 'model_id', 'action', 
        'field', 'old_value', 'new_value'
    ];
    
    public static function log($user, $modelName, $modelId, $action, $field = null, $oldValue = null, $newValue = null) {
        return static::create([
            'user_id' => $user?->id,
            'model_name' => $modelName,
            'model_id' => $modelId,
            'action' => $action,
            'field' => $field,
            'old_value' => $oldValue,
            'new_value' => $newValue,
        ]);
    }
}
```

---

## 6. RELACIONES GRÁFICAS

### 6.1 Protocolos ↔ Características

```
Un Protocolo puede estar vinculado a:
  └─ Un Ámbito (general)
     └─ Un Estándar/Característica (específico)
        └─ Un Elemento Medible (muy específico)
           └─ Un Procedimiento (ultra-específico)

Un Estándar puede tener:
  ├─ 1 o más Elementos Medibles
  ├─ Cada uno con hasta 6 Procedimientos
  └─ Múltiples Protocolos vinculados
```

### 6.2 Protocolos ↔ Evaluaciones

```
Protocolo → Elemento Medible → Evaluación → Puntos de Verificación
   (referencia)    (sub-nivel)    (ejecución)   (detalles)
```

---

## 7. TABLAS DE REFERENCIA EN LARAVEL

### Tabla completa de migraciones necesarias:

```
hospitals
├── ambitos
│   ├── estandares
│   │   ├── elemento_medibles
│   │   │   └── elemento_medible_procedimientos
│   │   ├── evaluaciones
│   │   │   └── puntos_verificacion
│   │   └── auditorias
│   └── protocolos
│       ├── protocolo_versiones
│       └── protocolo_indices
├── auditorias
└── usuarios (users)
```

---

## 8. NOMENCLATURA DE CÓDIGOS

### Patrón de Códigos en Django:
```
Ámbito           Sigla    Orden
  ├─ DP (Dirección)       1
  ├─ CAL (Calidad)        2
  ├─ GCL (Gestión Clínica) 3
  ├─ GLP (Gestión Personas) 4
  └─ GR (Gestión Recursos) 5

Estándar dentro de Ámbito:
  DP-1, DP-1.1, DP-1.1.1
  CAL-2, CAL-2.1, CAL-2.1.1

Elemento Medible:
  DP-1.1 → Elemento 1 → "DP 1.1.1"
  DP-1.1 → Elemento 2 → "DP 1.1.2"

Procedimiento de Elemento:
  DP 1.1.1 → Procedimiento 1 → "DP 1.1.1.1"
  DP 1.1.1 → Procedimiento 2 → "DP 1.1.1.2"
```

---

## 9. FLUJOS DE TRABAJO EN LARAVEL

### 9.1 Crear un Protocolo

```php
// En controlador ProtocoloController@store
public function store(Request $request) {
    $validated = $request->validate([
        'hospital_id' => 'required|exists:hospitals,id',
        'titulo' => 'required|string|max:200',
        'archivo' => 'required|file|max:50000',
        'ambito_id' => 'nullable|exists:ambitos,id',
        'estandar_id' => 'nullable|exists:estandares,id',
        'elemento_medible_id' => 'nullable|exists:elemento_medibles,id',
        'fecha_vigencia' => 'nullable|date',
    ]);
    
    $rutaArchivo = $request->file('archivo')->store('protocolos');
    
    $protocolo = Protocolo::create([
        ...$validated,
        'archivo' => $rutaArchivo,
        'formato' => $this->detectarFormato($request->file('archivo')),
        'cargado_por' => auth()->id(),
        'estado' => 'borrador',
        'version_activa' => '1.0',
    ]);
    
    // Crear versión inicial
    ProtocoloVersion::create([
        'protocolo_id' => $protocolo->id,
        'numero_version' => '1.0',
        'archivo' => $rutaArchivo,
        'cambios' => 'Versión inicial',
        'creado_por' => auth()->id(),
    ]);
    
    return redirect()->route('protocolos.show', $protocolo);
}
```

---

### 9.2 Crear Nueva Versión de Protocolo

```php
public function crearVersion(Request $request, Protocolo $protocolo) {
    $validated = $request->validate([
        'numero_version' => 'required|unique:protocolo_versiones,numero_version,null,id,protocolo_id,' . $protocolo->id,
        'archivo' => 'required|file',
        'cambios' => 'required|string',
    ]);
    
    $rutaArchivo = $request->file('archivo')->store('protocolos_versiones');
    
    ProtocoloVersion::create([
        'protocolo_id' => $protocolo->id,
        'numero_version' => $validated['numero_version'],
        'archivo' => $rutaArchivo,
        'cambios' => $validated['cambios'],
        'creado_por' => auth()->id(),
    ]);
    
    // Actualizar versión activa del protocolo
    $protocolo->update(['version_activa' => $validated['numero_version']]);
    
    AuditLog::log(
        auth()->user(),
        'ProtocoloVersion',
        $protocolo->id,
        'create',
        'numero_version',
        null,
        $validated['numero_version']
    );
    
    return back()->with('success', 'Versión creada exitosamente');
}
```

---

## 10. CONSULTAS COMUNES EN LARAVEL

```php
// 1. Obtener todos los protocolos de un hospital
$protocolos = Hospital::find($id)->protocolos()->get();

// 2. Protocolos dentro de un ámbito
$protocolos = Ambito::find($id)->protocolos()->get();

// 3. Protocolos para un estándar específico
$protocolo = Protocolo::where('estandar_id', $id)->get();

// 4. Elemento Medible con sus procedimientos
$elemento = ElementoMedible::with('procedimientos')->find($id);

// 5. Todas las versiones de un protocolo
$versiones = Protocolo::find($id)->versiones()->orderByDesc('numero_version')->get();

// 6. Búsqueda en índices
$resultados = ProtocoloIndex::buscar('COVID-19')->get();

// 7. Protocolos a punto de expirar (próximos 30 días)
$proximosAExpirar = Protocolo::whereNotNull('fecha_vigencia')
    ->where('fecha_vigencia', '>=', now())
    ->where('fecha_vigencia', '<', now()->addDays(30))
    ->get();

// 8. Protocolo expandido con todos los datos
$protocolo = Protocolo::with([
    'hospital',
    'ambito',
    'estandar',
    'elementoMedible.procedimientos',
    'versiones',
])
->find($id);
```

---

## 11. RESUMEN DE RELACIONES LARAVEL

```php
// Hospital → Ámbitos (1:N)
Hospital::ambitos()

// Hospital → Protocolos (1:N)
Hospital::protocolos()

// Ámbito → Estándares (1:N)
Ambito::estandares()

// Ámbito → Protocolos (1:N)
Ambito::protocolos()

// Estándar → Elementos Medibles (1:N)
Estandar::elementosMedibles()

// Estándar → Evaluaciones (1:N)
Estandar::evaluaciones()

// Elemento Medible → Procedimientos (1:N)
ElementoMedible::procedimientos()

// Protocolo → Versiones (1:N)
Protocolo::versiones()

// Protocolo → Índice de Búsqueda (1:1)
Protocolo::indicesBusqueda()

// Evaluación → Puntos de Verificación (1:N)
Evaluacion::puntosVerificacion()
```

---

## 12. ARCHIVOS DE CONFIGURACIÓN SUGERIDOS PARA LARAVEL

```php
// config/protocolos.php
return [
    'ruta_almacenamiento' => env('PROTOCOLO_STORAGE_PATH', 'protocolos'),
    'formatos_permitidos' => ['pdf', 'doc', 'docx', 'xlsx', 'xls'],
    'tamano_maximo_mb' => 50,
    'ruta_versiones' => 'protocolos_versiones',
    'estados_disponibles' => [
        'borrador' => 'Borrador',
        'en_revision' => 'En Revisión',
        'aprobado' => 'Aprobado',
    ],
    'ambitos' => [
        'DP' => 'Dirección y Planificación',
        'CAL' => 'Calidad y Seguridad',
        'GCL' => 'Gestión Clínica',
        'GLP' => 'Gestión de Personas',
        'GR' => 'Gestión de Recursos',
    ],
];
```

---

## 13. CONSIDERACIONES DE IMPORTANCIA

1. **Soft Delete:** Los protocolos usan soft delete (`activo = false`), no borro físico
2. **Versionado:** Cada cambio en protocolo crea una nueva `ProtocoloVersion`
3. **Auditoría:** Todas las acciones se registran en `AuditLog`
4. **Jerarquía Flexible:** Un protocolo puede vincularse a diferentes niveles (desde Ámbito hasta Procedimiento)
5. **Estados:** Flujo simple: Borrador → En Revisión → Aprobado
6. **Índices de Búsqueda:** Para extraer y buscar contenido de PDFs

---

## 14. ARCHIVO COMPLETO DE MIGRACIONES EN LARAVEL

```php
// database/migrations/2024_XX_XX_create_hospitals_table.php
// database/migrations/2024_XX_XX_create_ambitos_table.php
// database/migrations/2024_XX_XX_create_estandares_table.php
// database/migrations/2024_XX_XX_create_elemento_medibles_table.php
// database/migrations/2024_XX_XX_create_elemento_medible_procedimientos_table.php
// database/migrations/2024_XX_XX_create_protocolos_table.php
// database/migrations/2024_XX_XX_create_protocolo_versiones_table.php
// database/migrations/2024_XX_XX_create_protocolo_indices_table.php
// database/migrations/2024_XX_XX_create_evaluaciones_table.php
// database/migrations/2024_XX_XX_create_puntos_verificacion_table.php
// database/migrations/2024_XX_XX_create_audit_logs_table.php
```

---

Este documento proporciona todo lo que necesitas para replicar la estructura en Laravel/PHP. ¿Necesitas ayuda con alguna parte específica?
