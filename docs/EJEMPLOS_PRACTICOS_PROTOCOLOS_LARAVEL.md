# Flujos Prácticos: Protocolos y Ámbitos en Laravel

## 📊 EJEMPLO 1: Flujo Completo de un Protocolo

### Escenario Real
```
Hospital: "Hospital Regional O'Higgins"
Ámbito: CAL (Calidad y Seguridad)
Estándar: CAL-3.1 (Gestión de Riesgos Clínicos)
Elemento Medible: Identificar riesgos en procedimientos quirúrgicos
Protocolo: "Protocolo de Verificación de Identidad del Paciente.pdf"
```

### En Base de Datos:

**hospitals:**
```
id=1, nombre="Hospital Regional O'Higgins", nivel_complejidad="alta"
```

**ambitos:**
```
id=5, hospital_id=1, sigla="CAL", nombre="Calidad y Seguridad", orden=2
```

**estandares:**
```
id=25, ambito_id=5, codigo="CAL-3.1", 
descripcion="Se han identificado las situaciones de riesgo clínico"
```

**elemento_medibles:**
```
id=42, estandar_id=25, orden=1,
texto="Existe procedimiento para verificar identidad del paciente"
```

**protocolos:**
```
id=156
hospital_id=1
titulo="Protocolo de Verificación de Identidad del Paciente"
archivo="protocolos/2024/04/verificacion_paciente.pdf"
ambito_id=5
estandar_id=25
elemento_medible_id=42
estado="aprobado"
version_activa="1.2"
```

**protocolo_versiones:**
```
id    protocolo_id    numero_version    archivo                      cambios                      fecha_creacion
1     156             1.0               protocolos_versiones/v1.pdf  "Versión inicial"            2024-01-15
2     156             1.1               protocolos_versiones/v1.1.pdf "Ajuste procedimientos"     2024-02-20
3     156             1.2               protocolos_versiones/v1.2.pdf "Agregados casos especiales" 2024-04-10
```

---

## 📋 EJEMPLO 2: Elemento Medible con Procedimientos

### Modelo Real: GCL 3.3 (Gestión Clínica)

**Estructura:**
```
GCL 3.3 - "Existe criterios para seleccionar alternativas de tratamiento"

├─ Elemento Medible 1: "Criterios de selección de tratamientos"
│  ├─ Procedimiento 1: Cáncer
│  │  ├─ PQ (Pabellón Quirúrgico): 1,2,3,5
│  │  ├─ Med (Medicina): 1,2,5,6
│  │  └─ Cir. Ad (Cirugía Adulto): 1,2,3,5,6
│  │
│  ├─ Procedimiento 2: Cardiología
│  │  ├─ PQ: 1,3,5
│  │  └─ Med: 1,2,5,6
│  │
│  ├─ Procedimiento 3: Traumatología
│  │  └─ PQ: 1,2,3,5
│  │
│  ... hasta Procedimiento 6

├─ Elemento Medible 2: "Documentación de alternativas"
│  ├─ Procedimiento 1: ...
│  └─ ...
```

**En Base de Datos:**

**estandares:**
```
id=33, ambito_id=3, codigo="GCL-3.3", obligatorio=true
```

**elemento_medibles:**
```
id  estandar_id  orden  texto
44  33           1      Criterios de selección de tratamientos
45  33           2      Documentación de alternativas
46  33           3      Revisión periódica de criterios
```

**elemento_medible_procedimientos:**
```
id  elemento_medible_id  numero_procedimiento  procedimientos_por_area
1   44                   1                     {"PQ":"1,2,3,5", "Med":"1,2,5,6", "Cir. Ad":"1,2,3,5,6"}
2   44                   2                     {"PQ":"1,3,5", "Med":"1,2,5,6"}
3   44                   3                     {"PQ":"1,2,3,5"}
4   44                   4                     {"PQ":"2,3,4", "Med":"1,4,5"}
5   44                   5                     {"PQ":"1,5,6"}
6   44                   6                     {"Med":"1,2,3,5,6", "Cir. Ad":"1,2,3,4"}
```

---

## 🔄 EJEMPLO 3: Flujo de Evaluación

### Paso 1: Crear Evaluación
```php
// ControladorEvaluacion@store
$evaluacion = Evaluacion::create([
    'hospital_id' => 1,
    'estandar_id' => 25,  // CAL-3.1
    'evaluador_id' => auth()->id(),
    'fecha_evaluacion' => now()->date(),
    'estado' => 'en_progreso',
]);
```

**Tabla evaluaciones:**
```
id  hospital_id  estandar_id  evaluador_id  fecha_evaluacion  porcentaje_avanzado  estado
50  1            25           7             2024-04-13        0.00                 en_progreso
```

### Paso 2: Agregar Puntos de Verificación
```php
// Para cada punto de análisis durante la evaluación
PuntoVerificacion::create([
    'evaluacion_id' => 50,
    'indice' => 1,
    'elemento_index' => 0,
    'texto' => 'Se verifica identidad del paciente antes de intervención',
    'estado' => 'completo',  // ó 'parcial', 'no', 'no_aplica'
]);

PuntoVerificacion::create([
    'evaluacion_id' => 50,
    'indice' => 2,
    'elemento_index' => 0,
    'texto' => 'Se registra en sistema de información',
    'estado' => 'parcial',
]);
```

**Tabla puntos_verificacion:**
```
id  evaluacion_id  indice  elemento_index  texto                    estado
101 50             1       0               Se verifica identidad... completo
102 50             2       0               Se registra en sistema   parcial
103 50             3       0               Se comunica al paciente  no
104 50             4       0               Existen alertas visuales completo
```

### Paso 3: Calcular Resultado
```php
// Contar estados
$completo = $evaluacion->puntosVerificacion()->where('estado', 'completo')->count();
$total = $evaluacion->puntosVerificacion()->count();
$porcentaje = ($completo / $total) * 100;  // 50% (2 de 4)

// Actualizar evaluación
$evaluacion->update([
    'porcentaje_avanzado' => $porcentaje,
    'estado' => $porcentaje >= 80 ? 'cumple' : 'cumple_parcial',
]);
```

---

## 📁 EJEMPLO 4: Estructura de Carpetas en Almacenamiento

```
storage/
├── protocolos/
│   ├── 2024/
│   │   ├── 01/
│   │   │   ├── verificacion_paciente.pdf
│   │   │   └── procedimiento_cirugia.docx
│   │   ├── 02/
│   │   │   ├── protocolo_urgencias.pdf
│   │   │   └── manejo_infecciones.doc
│   │   ├── 03/
│   │   ├── 04/
│   │   │   ├── identidad_verificacion.pdf
│   │   │   ├── sedacion_protocolos.xlsx
│   │   │   └── bioseguridad_2024.pdf
│   │   └── ...
│   └── 2025/
│       └── ...
│
├── protocolos_versiones/
│   ├── 2024/
│   │   ├── 01/
│   │   │   ├── verificacion_v1_0.pdf
│   │   │   ├── verificacion_v1_1.pdf
│   │   │   └── verificacion_v1_2.pdf
│   │   ├── 02/
│   │   ├── 03/
│   │   ├── 04/
│   │   │   ├── identidad_v1_0.pdf
│   │   │   └── identidad_v1_1.pdf
│   │   └── ...
│   └── 2025/
│
└── evidencias/
    ├── 2024/
    │   ├── 01/ (formato: YYYY/MM/DD)
    │   ├── 02/
    │   └── ...
```

---

## 🔗 EJEMPLO 5: Relaciones en Consultas Laravel

### Obtener Protocolo con Todo Su Contexto
```php
// ProtocoloController@show
$protocolo = Protocolo::with([
    'hospital',           // Hospital → O'Higgins
    'ambito',             // Ámbito → CAL
    'estandar',           // Estándar → CAL-3.1
    'elementoMedible' => function($q) {
        $q->with('procedimientos');
    },
    'versiones' => function($q) {
        $q->orderByDesc('numero_version');
    },
    'indicesBusqueda'      // Para búsqueda full-text
])->findOrFail($id);

// Resultado:
[
    'id' => 156,
    'hospital' => {'id' => 1, 'nombre' => 'Hospital Regional O\'Higgins'},
    'ambito' => {'id' => 5, 'sigla' => 'CAL', 'nombre' => 'Calidad y Seguridad'},
    'estandar' => {'id' => 25, 'codigo' => 'CAL-3.1', 'descripcion' => '...'},
    'elementoMedible' => {
        'id' => 42,
        'texto' => 'Existe procedimiento para verificar identidad...',
        'procedimientos' => [
            {'numero_procedimiento' => 1, 'procedimientos_por_area' => {...}},
            {'numero_procedimiento' => 2, 'procedimientos_por_area' => {...}},
        ]
    },
    'versiones' => [
        {'id' => 3, 'numero_version' => '1.2', 'cambios' => 'Agregados casos especiales'},
        {'id' => 2, 'numero_version' => '1.1', 'cambios' => 'Ajuste procedimientos'},
        {'id' => 1, 'numero_version' => '1.0', 'cambios' => 'Versión inicial'},
    ]
]
```

---

## 🔍 EJEMPLO 6: Búsquedas Comunes

### 6.1 Encontrar Protocolos por Área
```php
// Todos los protocolos del ámbito CAL en el hospital O'Higgins
$protocolos = Protocolo::whereHas('hospital', function($q) {
    $q->where('nombre', 'Hospital Regional O\'Higgins');
})
->whereHas('ambito', function($q) {
    $q->where('sigla', 'CAL');
})
->where('activo', true)
->get();
```

### 6.2 Encontrar Protocolos Próximos a Expirar
```php
$proximosAExpirar = Protocolo::whereNotNull('fecha_vigencia')
    ->whereBetween('fecha_vigencia', [
        now(),
        now()->addDays(30)
    ])
    ->where('activo', true)
    ->with('hospital', 'ambito')
    ->get();

// Resultado: [protocolo1, protocolo2, protocolo3, ...]
```

### 6.3 Búsqueda Full-Text en Protocolos
```php
$resultados = ProtocoloIndex::where('contenido_texto', 'like', '%COVID%')
    ->with('protocolo:id,titulo,hospital_id')
    ->get()
    ->pluck('protocolo');

// Resultado: Protocolos que mencionan "COVID" en su contenido
```

### 6.4 Obtener Todos los Protocolos de un Estándar
```php
$protocolos = Estandar::find(25)  // CAL-3.1
    ->protocolos()  // O relación directa
    ->with('versiones', 'hospital')
    ->orderByDesc('fecha_carga')
    ->paginate(10);
```

---

## 🎯 EJEMPLO 7: Ciclo de Vida de un Protocolo

### Estado 1: Borrador
```
Hospital carga protocolo nuevo
├─ estado = 'borrador'
├─ version_activa = '1.0'
└─ En tabla protocolo_versiones se crea v1.0
```

### Estado 2: En Revisión
```
Admin/Evaluador revisa protocolo
├─ estado = 'en_revision'
├─ Evaluadores pueden verlo
└─ Solo Admin/Evaluador pueden cambiar estado
```

### Estado 3: Aprobado
```
Admin aprueba protocolo
├─ estado = 'aprobado'
├─ Todos los usuarios pueden verlo
├─ Encargados pueden descargarlo
└─ Evaluadores pueden ver versiones + descargar
```

### Actualización: Nueva Versión
```
Alguien actualiza protocolo
├─ Se crea nueva row en protocolo_versiones (v1.1)
├─ protocolo.version_activa = '1.1'
├─ Se registra en AuditLog
├─ Historial completo disponible
└─ Se pueden descargar versiones anteriores
```

### Soft Delete (Inactivar)
```
Solo Admin puede "eliminar" (inactivar)
├─ activo = false  (no borra físicamente)
├─ El protocolo desaparece de listados (Global Scope)
├─ Pero los datos permanecen en BD
├─ Se puede recuperar si es necesario
└─ En auditoría queda registro del cambio
```

---

## 🛡️ EJEMPLO 8: Control de Permisos

```php
// ProtocoloPolicy.php
class ProtocoloPolicy {
    
    // ¿Puede ver protocolo?
    public function view(User $user, Protocolo $protocolo) {
        // Todos pueden ver si está aprobado
        if ($protocolo->estado === 'aprobado') {
            return true;
        }
        
        // Solo Admin/Evaluador ven borradores/revisión
        return $user->perfil->rol === 'admin' 
            || $user->perfil->rol === 'evaluador';
    }
    
    // ¿Puede cambiar estado?
    public function cambiarEstado(User $user, Protocolo $protocolo) {
        return $user->perfil->rol === 'admin' 
            || $user->perfil->rol === 'evaluador';
    }
    
    // ¿Puede ver versiones?
    public function verVersiones(User $user, Protocolo $protocolo) {
        // Solo Admin/Evaluador
        return $user->perfil->rol === 'admin' 
            || $user->perfil->rol === 'evaluador';
    }
    
    // ¿Puede descargar?
    public function descargar(User $user, Protocolo $protocolo) {
        // Todos si está aprobado
        if ($protocolo->estado === 'aprobado') {
            return true;
        }
        
        // Solo quien lo cargó o Admin
        return $protocolo->cargado_por === $user->id 
            || $user->perfil->rol === 'admin';
    }
    
    // ¿Puede eliminar?
    public function delete(User $user, Protocolo $protocolo) {
        // Solo Admin (NO Encargado, aunque lo haya cargado)
        return $user->perfil->rol === 'admin';
    }
}
```

**Matriz de Permisos:**
```
╔═══════════════════╦════════╦════════╦══════════╦═════════════╗
║ Acción            ║ Admin  ║ Evaluador║ Encargado║ Otros      ║
╠═══════════════════╬════════╬════════╬══════════╬═════════════╣
║ Ver (Aprobado)    ║   ✅   ║    ✅   ║    ✅    ║     ✅      ║
║ Ver (Borrador)    ║   ✅   ║    ✅   ║    ❌    ║     ❌      ║
║ Descargar         ║   ✅   ║    ✅   ║    ✅    ║     ✅      ║
║ Ver Versiones     ║   ✅   ║    ✅   ║    ❌    ║     ❌      ║
║ Crear Nueva Ver.  ║   ✅   ║    ✅   ║    ❌    ║     ❌      ║
║ Cambiar Estado    ║   ✅   ║    ✅   ║    ❌    ║     ❌      ║
║ Eliminar (soft)   ║   ✅   ║    ❌   ║    ❌    ║     ❌      ║
╚═══════════════════╩════════╩════════╩══════════╩═════════════╝
```

---

## 📊 EJEMPLO 9: API Endpoints en Laravel

```php
// routes/api.php
Route::middleware('auth:sanctum')->prefix('v1')->group(function() {
    
    // ===== HOSPITALES =====
    Route::apiResource('hospitales', HospitalController::class);
    
    // ===== ÁMBITOS =====
    Route::apiResource('ambitos', AmbitoController::class);
    
    // ===== ESTÁNDARES =====
    Route::apiResource('estandares', EstandarController::class);
    
    // ===== ELEMENTOS MEDIBLES =====
    Route::apiResource('elemento-medibles', ElementoMedibleController::class);
    Route::get('elemento-medibles/{id}/procedimientos', 
        'ElementoMedibleController@procedimientos');
    
    // ===== PROTOCOLOS =====
    Route::apiResource('protocolos', ProtocoloController::class);
    
    // Protocolos - Versiones
    Route::get('protocolos/{id}/versiones', 
        'ProtocoloController@versiones');
    Route::post('protocolos/{id}/crear-version', 
        'ProtocoloController@crearVersion');
    Route::download('protocolos/{id}/descargar', 
        'ProtocoloController@descargar');
    
    // Protocolos - Búsqueda
    Route::get('protocolos/buscar/{termino}', 
        'ProtocoloController@buscar');
    
    // ===== PROTOCOLO VERSIONES =====
    Route::apiResource('protocolo-versiones', ProtocoloVersionController::class);
    Route::post('protocolo-versiones/{id}/descargar',
        'ProtocoloVersionController@descargar');
    
    // ===== EVALUACIONES =====
    Route::apiResource('evaluaciones', EvaluacionController::class);
    Route::post('evaluaciones/{id}/agregar-punto', 
        'EvaluacionController@agregarPunto');
    
    // Puntos de Verificación
    Route::apiResource('puntos-verificacion', PuntoVerificacionController::class);
});

// Ejemplos de uso:
// GET  /api/v1/hospitales
// POST /api/v1/protocolos
// GET  /api/v1/protocolos/156
// GET  /api/v1/protocolos/156/versiones
// POST /api/v1/protocolos/156/crear-version
// GET  /api/v1/protocolos/buscar/COVID
```

---

## 🔐 EJEMPLO 10: Auditoría Completa

```php
// AuditLog registra TÓ todos los cambios
AuditLog::log(
    user: auth()->user(),
    modelName: 'Protocolo',
    modelId: 156,
    action: 'update',
    field: 'estado',
    oldValue: 'borrador',
    newValue: 'en_revision'
);

// Tabla audit_logs:
id  user_id  model_name   model_id  action  field      old_value      new_value      created_at
1   7        Protocolo    156       create  null       null           null           2024-04-10
2   7        Protocolo    156       update  estado     borrador       en_revision    2024-04-11
3   5        Protocolo    156       update  estado     en_revision    aprobado       2024-04-12
4   7        ProtocoloVersion 1    create  null       null           null           2024-04-10
5   5        ProtocoloVersion 2    create  null       null           null           2024-04-11

// Consultas útiles:
// - Histórico de protocolo 156
AuditLog::where('model_name', 'Protocolo')
    ->where('model_id', 156)
    ->with('user')
    ->orderBy('created_at')
    ->get();

// - Cambios hechos por usuario
AuditLog::where('user_id', 7)->get();

// - Últimas actualizaciones
AuditLog::latest('created_at')->limit(20)->get();
```

---

Espero que estos ejemplos te ayuden a visualizar exactamente cómo implementar todo en Laravel/PHP. 

**¿Preguntas sobre algún aspecto específico?**
