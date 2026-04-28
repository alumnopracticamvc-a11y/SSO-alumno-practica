# 🏗️ ROADMAP: VERSIÓN SIMPLIFICADA EN LARAVEL

**Fecha:** 9 Abril 2026  
**Objetivo:** Implementar SEEA simplificado en Laravel para integración FONENDO  
**Stack:** Laravel 11 + PHP 8.2 + Oracle + Bootstrap

---

## FASE 1: SETUP Y BASE (Semana 1)

### Día 1-2: Instalación Laravel
```bash
# Instalar Laravel
composer create-project laravel/laravel seea-simplificado
cd seea-simplificado

# Instalar dependencias adicionales
composer require yajra/laravel-oci8  # Oracle
composer require laravel/ui         # Auth scaffolding
composer require intervention/image # Para thumbnails PDFs

# Configurar .env
DB_CONNECTION=oracle
DB_HOST=localhost
DB_PORT=1521
DB_DATABASE=orcl
DB_USERNAME=laravel_user
DB_PASSWORD=password

# Generar key
php artisan key:generate
```

### Día 3-4: Base de Datos
```sql
-- Crear usuario Laravel en Oracle
CREATE USER laravel_user IDENTIFIED BY password;
GRANT CONNECT, RESOURCE TO laravel_user;
ALTER USER laravel_user QUOTA UNLIMITED ON USERS;

-- Tablas principales
CREATE TABLE users (
    id NUMBER PRIMARY KEY,
    name VARCHAR2(255),
    email VARCHAR2(255) UNIQUE,
    role VARCHAR2(50) CHECK (role IN ('encargado', 'evaluador')),
    hospital_id NUMBER NULL,
    password VARCHAR2(255),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

CREATE TABLE hospitales (
    id NUMBER PRIMARY KEY,
    nombre VARCHAR2(255),
    encargado_id NUMBER REFERENCES users(id),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

CREATE TABLE protocolos (
    id NUMBER PRIMARY KEY,
    hospital_id NUMBER REFERENCES hospitales(id),
    titulo VARCHAR2(500),
    archivo_pdf VARCHAR2(500),
    ambito VARCHAR2(100), -- DP, GLC, etc.
    estado VARCHAR2(50) DEFAULT 'pendiente', -- pendiente, aprobado, rechazado
    comentarios CLOB,
    fecha_subida TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    evaluador_id NUMBER REFERENCES users(id),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

CREATE TABLE indicadores (
    id NUMBER PRIMARY KEY,
    protocolo_id NUMBER REFERENCES protocolos(id),
    nombre VARCHAR2(255),
    descripcion CLOB,
    cumple NUMBER(1) DEFAULT 0, -- 0=no, 1=si
    observaciones CLOB,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

### Día 5: Auth Básico
```bash
# Crear auth scaffolding
php artisan ui bootstrap --auth
npm install && npm run build

# Crear middleware para roles
php artisan make:middleware CheckRole
```

---

## FASE 2: MODELOS Y CRUD (Semana 2)

### Modelos Laravel
```php
// app/Models/User.php
class User extends Authenticatable
{
    protected $fillable = ['name', 'email', 'role', 'hospital_id'];
    
    public function hospital()
    {
        return $this->belongsTo(Hospital::class);
    }
}

// app/Models/Hospital.php
class Hospital extends Model
{
    protected $fillable = ['nombre', 'encargado_id'];
    
    public function encargado()
    {
        return $this->belongsTo(User::class, 'encargado_id');
    }
    
    public function protocolos()
    {
        return $this->hasMany(Protocolo::class);
    }
}

// app/Models/Protocolo.php
class Protocolo extends Model
{
    protected $fillable = ['titulo', 'archivo_pdf', 'ambito', 'estado', 'comentarios'];
    
    public function hospital()
    {
        return $this->belongsTo(Hospital::class);
    }
    
    public function evaluador()
    {
        return $this->belongsTo(User::class, 'evaluador_id');
    }
    
    public function indicadores()
    {
        return $this->hasMany(Indicador::class);
    }
}

// app/Models/Indicador.php
class Indicador extends Model
{
    protected $fillable = ['nombre', 'descripcion', 'cumple', 'observaciones'];
    
    public function protocolo()
    {
        return $this->belongsTo(Protocolo::class);
    }
}
```

### Controladores
```php
// app/Http/Controllers/ProtocoloController.php
class ProtocoloController extends Controller
{
    public function index()
    {
        $protocolos = auth()->user()->role === 'evaluador' 
            ? Protocolo::all()
            : Protocolo::where('hospital_id', auth()->user()->hospital_id)->get();
            
        return view('protocolos.index', compact('protocolos'));
    }
    
    public function create()
    {
        return view('protocolos.create');
    }
    
    public function store(Request $request)
    {
        $request->validate([
            'titulo' => 'required',
            'archivo_pdf' => 'required|file|mimes:pdf|max:10240',
            'ambito' => 'required'
        ]);
        
        $path = $request->file('archivo_pdf')->store('protocolos');
        
        Protocolo::create([
            'hospital_id' => auth()->user()->hospital_id,
            'titulo' => $request->titulo,
            'archivo_pdf' => $path,
            'ambito' => $request->ambito
        ]);
        
        return redirect()->route('protocolos.index');
    }
    
    public function aprobar(Protocolo $protocolo)
    {
        $protocolo->update([
            'estado' => 'aprobado',
            'evaluador_id' => auth()->id()
        ]);
        
        return redirect()->back();
    }
}
```

---

## FASE 3: VISTAS Y UI (Semana 3-4)

### Layout Base (resources/views/layouts/app.blade.php)
```blade
<!DOCTYPE html>
<html>
<head>
    <title>SEEA - @yield('title')</title>
    <link href="{{ asset('css/app.css') }}" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
        <div class="container">
            <a class="navbar-brand" href="#">SEEA</a>
            <div class="navbar-nav ms-auto">
                @auth
                    <span class="navbar-text me-3">
                        {{ auth()->user()->name }} ({{ auth()->user()->role }})
                    </span>
                    <a href="{{ route('logout') }}" class="btn btn-outline-light btn-sm">Salir</a>
                @endauth
            </div>
        </div>
    </nav>
    
    <div class="container mt-4">
        @yield('content')
    </div>
    
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
```

### Vista Protocolos (resources/views/protocolos/index.blade.php)
```blade
@extends('layouts.app')

@section('title', 'Protocolos')

@section('content')
<div class="row">
    <div class="col-md-12">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <h1>Protocolos</h1>
            @if(auth()->user()->role === 'encargado')
                <a href="{{ route('protocolos.create') }}" class="btn btn-primary">Subir Protocolo</a>
            @endif
        </div>
        
        <div class="card">
            <div class="card-body">
                <div class="table-responsive">
                    <table class="table table-striped">
                        <thead>
                            <tr>
                                <th>Hospital</th>
                                <th>Título</th>
                                <th>Ámbito</th>
                                <th>Estado</th>
                                <th>Fecha</th>
                                <th>Acciones</th>
                            </tr>
                        </thead>
                        <tbody>
                            @foreach($protocolos as $protocolo)
                            <tr>
                                <td>{{ $protocolo->hospital->nombre }}</td>
                                <td>{{ $protocolo->titulo }}</td>
                                <td>
                                    <span class="badge bg-secondary">{{ $protocolo->ambito }}</span>
                                </td>
                                <td>
                                    @if($protocolo->estado === 'pendiente')
                                        <span class="badge bg-warning">Pendiente</span>
                                    @elseif($protocolo->estado === 'aprobado')
                                        <span class="badge bg-success">Aprobado</span>
                                    @else
                                        <span class="badge bg-danger">Rechazado</span>
                                    @endif
                                </td>
                                <td>{{ $protocolo->fecha_subida->format('d/m/Y') }}</td>
                                <td>
                                    <a href="{{ Storage::url($protocolo->archivo_pdf) }}" 
                                       target="_blank" class="btn btn-sm btn-outline-primary">Ver PDF</a>
                                       
                                    @if(auth()->user()->role === 'evaluador' && $protocolo->estado === 'pendiente')
                                        <form method="POST" action="{{ route('protocolos.aprobar', $protocolo) }}" class="d-inline">
                                            @csrf
                                            <button type="submit" class="btn btn-sm btn-success">Aprobar</button>
                                        </form>
                                    @endif
                                </td>
                            </tr>
                            @endforeach
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
</div>
@endsection
```

---

## FASE 4: FUNCIONALIDADES AVANZADAS (Semana 5-6)

### Sistema de Indicadores
```php
// En ProtocoloController
public function indicadores(Protocolo $protocolo)
{
    $indicadores = $protocolo->indicadores;
    return view('protocolos.indicadores', compact('protocolo', 'indicadores'));
}

public function storeIndicador(Request $request, Protocolo $protocolo)
{
    Indicador::create([
        'protocolo_id' => $protocolo->id,
        'nombre' => $request->nombre,
        'descripcion' => $request->descripcion,
        'cumple' => $request->cumple ? 1 : 0,
        'observaciones' => $request->observaciones
    ]);
    
    return redirect()->back();
}
```

### Dashboard Simple
```php
// app/Http/Controllers/DashboardController.php
class DashboardController extends Controller
{
    public function index()
    {
        if (auth()->user()->role === 'evaluador') {
            $stats = [
                'total_protocolos' => Protocolo::count(),
                'pendientes' => Protocolo::where('estado', 'pendiente')->count(),
                'aprobados' => Protocolo::where('estado', 'aprobado')->count(),
                'total_indicadores' => Indicador::count(),
                'cumplen' => Indicador::where('cumple', 1)->count()
            ];
        } else {
            $stats = [
                'mis_protocolos' => Protocolo::where('hospital_id', auth()->user()->hospital_id)->count(),
                'aprobados' => Protocolo::where('hospital_id', auth()->user()->hospital_id)
                                        ->where('estado', 'aprobado')->count()
            ];
        }
        
        return view('dashboard', compact('stats'));
    }
}
```

---

## FASE 5: TESTING Y DEPLOYMENT (Semana 7)

### Tests Básicos
```php
// tests/Feature/ProtocoloTest.php
class ProtocoloTest extends TestCase
{
    public function test_encargado_puede_subir_protocolo()
    {
        $user = User::factory()->create(['role' => 'encargado']);
        $hospital = Hospital::factory()->create(['encargado_id' => $user->id]);
        $user->update(['hospital_id' => $hospital->id]);
        
        $this->actingAs($user)
             ->post('/protocolos', [
                 'titulo' => 'Protocolo Test',
                 'ambito' => 'DP',
                 'archivo_pdf' => UploadedFile::fake()->create('test.pdf')
             ])
             ->assertRedirect('/protocolos');
             
        $this->assertDatabaseHas('protocolos', ['titulo' => 'Protocolo Test']);
    }
}
```

### Deployment
```bash
# En servidor FONENDO
git clone [repo]
composer install --no-dev
php artisan migrate
php artisan storage:link
# Configurar web server (Apache/Nginx)
```

---

## FUNCIONALIDADES IMPLEMENTADAS

✅ **Auth con roles** (encargado/evaluador)  
✅ **Upload PDFs** con storage  
✅ **Asignación ámbitos** (DP, GLC, etc.)  
✅ **Workflow aprobación**  
✅ **Indicadores simples** (cumple/no cumple)  
✅ **Dashboard básico**  
✅ **UI responsive** con Bootstrap  

---

## INTEGRACIÓN CON FONENDO

### Opción 1: Subdominio
```
fonendo.serviciosalud.cl  → FONENDO (PHP)
seea.serviciosalud.cl     → SEEA (Laravel)
```
- BD Oracle compartida
- Auth separado
- Menos cambios en FONENDO

### Opción 2: Módulo en FONENDO
- Agregar rutas en FONENDO
- Compartir sesión/auth
- UI integrada

---

## TIEMPO TOTAL: 7 SEMANAS

- **Semana 1:** Setup + BD
- **Semana 2:** Modelos + CRUD básico  
- **Semana 3-4:** UI + formularios
- **Semana 5-6:** Indicadores + lógica
- **Semana 7:** Testing + deployment

**Resultado:** Sistema funcional con funcionalidades core, integrable con FONENDO.
</content>
<parameter name="filePath">c:\Users\Practicante\servicio_salud_ohiggins\docs\ROADMAP_LARAVEL_SIMPLIFICADO.md