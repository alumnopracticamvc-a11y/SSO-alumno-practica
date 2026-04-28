# 🚀 INSTRUCCIONES PASO A PASO: Implementar en PHP/Laravel desde Cero

## ⚡ VERSIÓN ORACLE (OCI)

**🔴 IMPORTANTE:** Esta guía es para **Oracle Database 21c** (OCI Free Tier recomendado), **NO MySQL**.

**Cambios principales respecto a MySQL:**
- Base de datos: Oracle 21c+ (en OCI Cloud o local)
- Driver Laravel: `yajra/laravel-oci8`
- Migraciones: Syntax específica para Oracle
- Tipos de datos: `NUMBER`, `VARCHAR2` en lugar de `INT`, `VARCHAR`
- Conexión: Requiere Oracle Instant Client

**Recursos:**
- 📖 Guía OCI: [docs/GUIA_OCI_PASO_A_PASO.md](./GUIA_OCI_PASO_A_PASO.md)
- 📖 Conectar Django a OCI: [docs/CONECTAR_DJANGO_A_OCI.md](./CONECTAR_DJANGO_A_OCI.md)
- 🔗 yajra/laravel-oci8: https://github.com/yajra/laravel-oci8

---
1. [Requisitos Previos](#requisitos-previos)
2. [Instalación del Ambiente](#instalación-del-ambiente)
3. [Crear Proyecto Laravel](#crear-proyecto-laravel)
4. [Estructura del Proyecto](#estructura-del-proyecto)
5. [Crear Migraciones](#crear-migraciones)
6. [Crear Models](#crear-models)
7. [Crear Controllers](#crear-controllers)
8. [Crear Seeders](#crear-seeders)
9. [Configurar Rutas API](#configurar-rutas-api)
10. [Crear Policies](#crear-policies)
11. [Pruebas](#pruebas)

---

## ⚙️ REQUISITOS PREVIOS

Asegúrate de tener instalado:

- **PHP 8.1 o superior**
  ```bash
  php -v
  ```
  
- **Composer** (gestor de paquetes de PHP)
  ```bash
  composer -v
  ```
  
- **Oracle Database 21c+** (en OCI o local)
  - Recomendado: OCI Free Tier (siempre gratuito)
  - Ver: https://www.oracle.com/es/cloud/free-tier/

- **Oracle Instant Client** (driver PHP)
  - Windows/macOS/Linux: https://www.oracle.com/database/technologies/instant-client/downloads.html
  
- **Git** (opcional pero recomendado)
  ```bash
  git --version
  ```

### Si no tienes PHP instalado:

**En Windows (con Laragon, XAMPP o Wampserver):**
- Descargar desde: https://laragon.org/ (recomendado - incluye Oracle support)
- O XAMPP: https://www.apachefriends.org/

**En macOS (con Homebrew):**
```bash
brew install php@8.2
brew install php@8.2-oci8
brew install composer
```

**En Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install php8.2-cli php8.2-fpm php8.2-mbstring php8.2-xml php8.2-dev
sudo apt install composer

# Instalar Oracle Instant Client
wget https://download.oracle.com/otn_software/linux/.../instantclient-basiclite-linux.x64-21.13.0.0.0dbru.zip
unzip instantclient-basiclite-linux.x64-21.13.0.0.0dbru.zip
sudo pecl install oci8
```

**⚠️ NOTA IMPORTANTE:**
- Para Windows/macOS: Laragon es la opción más sencilla (todo preconfigurado)
- Necesitas `php-oci8` extension para conectar con Oracle

---

## 💾 INSTALACIÓN DEL AMBIENTE

### Paso 0: Crear Cuenta OCI y Base de Datos Oracle (si no la tienes)
```bash
# 1. Crear cuenta OCI Free Tier: https://www.oracle.com/es/cloud/free-tier/
# 2. Crear VCN y Subnets (ver guía: docs/GUIA_OCI_PASO_A_PASO.md)
# 3. Crear Oracle Database 21c Express Edition (Always Free tier)
# 4. Obtener credenciales:
#    - Host: dev-db-oracle-001.abc123.oraclecloud.com
#    - Port: 1521
#    - Service Name: DEVPDB
#    - User: sys o admin
#    - Password: Tu_Password_Fuerte_123
```

### Paso 1: Verificar Instalaciones
```bash
php -v                    # Debe mostrar PHP 8.1+
composer -v               # Debe mostrar Composer
php -m | findstr oci8     # Debe mostrar extensión oci8 (Windows)
php -m | grep oci8        # Debe mostrar extensión oci8 (Linux/macOS)
```

### Paso 2: Crear Carpeta del Proyecto
```bash
# En Windows
mkdir C:\proyectos\servicio-salud-laravel
cd C:\proyectos\servicio-salud-laravel

# En macOS/Linux
mkdir ~/proyectos/servicio-salud-laravel
cd ~/proyectos/servicio-salud-laravel
```

### Paso 3: Instalar Laravel Global (Opcional)
```bash
composer global require laravel/installer
```

### Paso 4: Instalar Oracle Driver para PHP
```bash
# Windows con Laragon (recomendado - ya incluido):
# No necesita instalación, viene preconfigurado

# macOS:
pecl install oci8
# Agrega a php.ini: extension=oci8.so

# Linux:
sudo pecl install oci8
sudo phpenmod oci8
sudo systemctl restart php8.2-fpm
```

---

## 🏗️ CREAR PROYECTO LARAVEL

### Opción A: Usando Laravel Installer (Recomendado)
```bash
laravel new servicio-salud --with=mysql
cd servicio-salud
```

### Opción B: Usando Composer
```bash
composer create-project laravel/laravel servicio-salud
cd servicio-salud
```

### Opción C: Clonar desde Git
```bash
git clone https://github.com/laravel/laravel.git servicio-salud
cd servicio-salud
composer install
```

### Paso 4: Configurar el Archivo .env
```bash
# Copiar el archivo de ejemplo
cp .env.example .env

# En Windows
copy .env.example .env
```

**Editar el archivo `.env`:**
```ini
APP_NAME="Servicio de Salud O'Higgins"
APP_ENV=local
APP_KEY=
APP_DEBUG=true
APP_URL=http://localhost:8000

DB_CONNECTION=oracle
DB_HOST=dev-db-oracle-001.abc123.oraclecloud.com
DB_PORT=1521
DB_DATABASE=DEVPDB
DB_USERNAME=sys
DB_PASSWORD=Tu_Password_Fuerte_123
DB_CHARSET=utf8
DB_PREFIX=
```

**Notas importantes para Oracle:**
- `DB_CONNECTION`: debe ser `oracle` (no mysql)
- `DB_DATABASE`: es el Service Name (ej: DEVPDB, FREEPDB1, etc.)
- `DB_USERNAME`: usar `sys` con rol SYSDBA o crear usuario dedicado
- `DB_HOST`: si es local usa `127.0.0.1`, si es OCI usa el host público
- `DB_CHARSET`: Oracle por defecto usa AL32UTF8
- Para OCI CloudName, agregar: `DB_SESSION_MODE=SYSDBA` (si usas sys)

### Paso 5: Generar Clave de Aplicación
```bash
php artisan key:generate
```

### Paso 6: Instalar Oracle Driver en el Proyecto
```bash
composer require yajra/laravel-oci8

# Publicar configuración:
php artisan vendor:publish --provider="Yajra\Oci8\Oci8ServiceProvider"
```

**Resultado:** Ahora en `config/database.php` habrá soporte para Oracle.

---

## 📁 ESTRUCTURA DEL PROYECTO

Después de `laravel new`, tu proyecto se verá así:

```
servicio-salud/
├── app/
│   ├── Models/                    👈 Aquí van los modelos
│   │   ├── Hospital.php
│   │   ├── Ambito.php
│   │   ├── Estandar.php
│   │   ├── ElementoMedible.php
│   │   ├── Protocolo.php
│   │   ├── Evaluacion.php
│   │   └── AuditLog.php
│   ├── Http/
│   │   └── Controllers/           👈 Aquí van los controllers
│   │       ├── Api/
│   │       │   ├── HospitalController.php
│   │       │   ├── ProtocoloController.php
│   │       │   └── EvaluacionController.php
│   │       └── AuthController.php
│   ├── Policies/                  👈 Aquí van los permisos
│   │   ├── ProtocoloPolicy.php
│   │   └── EvaluacionPolicy.php
│   └── Services/                  👈 Lógica de negocio (opcional)
│       └── ProtocoloService.php
├── database/
│   ├── migrations/                👈 Aquí van las migraciones
│   │   ├── 2024_XX_XX_create_hospitals_table.php
│   │   ├── 2024_XX_XX_create_ambitos_table.php
│   │   ├── 2024_XX_XX_create_protocolos_table.php
│   │   └── ...
│   ├── seeders/                   👈 Aquí van los datos iniciales
│   │   ├── DatabaseSeeder.php
│   │   ├── HospitalSeeder.php
│   │   └── AmbitoSeeder.php
│   └── factories/                 👈 Para tests (opcional)
├── routes/
│   ├── api.php                    👈 Rutas API REST
│   ├── web.php                    👈 Rutas web (si necesitas)
│   └── channels.php
├── resources/
│   └── views/                     👈 Vistas HTML (si usas blade)
├── storage/
│   ├── app/
│   │   └── protocolos/            👈 Almacenamiento de archivos
│   └── logs/
├── .env                           👈 Configuración (NO commitear)
├── .env.example                   👈 Template de .env
├── .gitignore
├── composer.json
├── phpunit.xml
└── artisan                        👈 CLI de Laravel
```

---

## 📊 CREAR MIGRACIONES

**⚠️ PASO PREVIO: Instalar Oracle Driver para Laravel**

Laravel necesita el driver `yajra/laravel-oci8` para conectar con Oracle:

```bash
composer require yajra/laravel-oci8
```

Luego publica la configuración:

```bash
php artisan vendor:publish --provider="Yajra\Oci8\Oci8ServiceProvider"
```

También instala `oracle-instant-client-php` (si lo necesitas):

```bash
# Windows (si Laragon no lo incluye):
# Descargar: https://www.oracle.com/database/technologies/instant-client/downloads.html
# Extractar en C:\Laragon\bin\php\php-8.2-x64\ext\

# macOS/Linux:
pecl install oci8
```

**Verifica que funciona:**
```bash
php -m | grep -i oci8
# Debe mostrar: oci8
```

---

## 📊 CREAR MIGRACIONES

### Paso 1: Verificar/Crear la Base de Datos Oracle

```bash
# En Windows (desde terminal con SQL*Plus):
sqlplus sys/Tu_Password_Fuerte_123@dev-db-oracle-001.abc123.oraclecloud.com:1521/DEVPDB as sysdba

# En Linux/macOS:
sqlplus sys/Tu_Password_Fuerte_123@dev-db-oracle-001.abc123.oraclecloud.com:1521/DEVPDB as sysdba

# Una vez dentro, crear usuario dedicado (recomendado):
SQL> CREATE USER servicio_salud IDENTIFIED BY Password_Fuerte_456;
SQL> GRANT CREATE SESSION, RESOURCE, CREATE TABLE, CREATE SEQUENCE TO servicio_salud;
SQL> GRANT UNLIMITED TABLESPACE TO servicio_salud;
SQL> EXIT;
```

**⚠️ NOTAS:**
- Si usas OCI Free Tier, la BD ya está creada (DEVPDB o FREEPDB1)
- Se recomienda crear usuario dedicado (`servicio_salud`) en lugar de usar `sys`
- Si es primera vez, actualiza tu `.env` a:
```bash
DB_CONNECTION=oracle
DB_HOST=dev-db-oracle-001.abc123.oraclecloud.com
DB_PORT=1521
DB_DATABASE=DEVPDB
DB_USERNAME=servicio_salud
DB_PASSWORD=Password_Fuerte_456
```

### Paso 2: Crear Migraciones (En Orden de Dependencias)

#### 2.1 Migración: Hospitals (ORACLE)
```bash
php artisan make:migration create_hospitals_table
```

**Editar: `database/migrations/YYYY_MM_DD_create_hospitals_table.php`**
```php
<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration {
    public function up() {
        Schema::create('hospitals', function (Blueprint $table) {
            $table->id();  // Crea BIGINT con SEQUENCE en Oracle
            $table->string('nombre', 150)->unique();
            $table->string('comuna', 100);
            $table->enum('nivel_complejidad', ['baja', 'media', 'alta'])->default('baja');
            $table->string('codigo_deis', 20)->nullable();
            $table->unsignedSmallInteger('numero_acreditaciones')->default(0);
            $table->text('direccion')->nullable();
            $table->boolean('activo')->default(true);
            $table->timestamps();  // Crea created_at y updated_at
            
            // En Oracle, los índices se crean así:
            $table->index('nombre');
            $table->index('activo');
        });
    }

    public function down() {
        Schema::dropIfExists('hospitals');
    }
};
```

**Diferencias Oracle vs MySQL:**
- `$table->id()` → Crea BIGINT INTEGER PRIMARY KEY con SEQUENCE
- `$table->boolean()` → Se mapea a NUMBER(1) en Oracle
- `$table->enum()` → Se crea como VARCHAR2 con CHECK constraint
- `$table->timestamps()` → Crea TIMESTAMP(6) columns

#### 2.2 Migración: Ambitos
```bash
php artisan make:migration create_ambitos_table
```

```php
<?php

return new class extends Migration {
    public function up() {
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
    }

    public function down() {
        Schema::dropIfExists('ambitos');
    }
};
```

#### 2.3 Migración: Estandares
```bash
php artisan make:migration create_estandares_table
```

```php
<?php

return new class extends Migration {
    public function up() {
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
    }

    public function down() {
        Schema::dropIfExists('estandares');
    }
};
```

#### 2.4 Migración: Elemento Medibles
```bash
php artisan make:migration create_elemento_medibles_table
```

```php
<?php

return new class extends Migration {
    public function up() {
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
    }

    public function down() {
        Schema::dropIfExists('elemento_medibles');
    }
};
```

#### 2.5 Migración: Elemento Medible Procedimientos
```bash
php artisan make:migration create_elemento_medible_procedimientos_table
```

```php
<?php

return new class extends Migration {
    public function up() {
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
            $table->check('numero_procedimiento BETWEEN 1 AND 6');
        });
    }

    public function down() {
        Schema::dropIfExists('elemento_medible_procedimientos');
    }
};
```

#### 2.6 Migración: Protocolos
```bash
php artisan make:migration create_protocolos_table
```

```php
<?php

return new class extends Migration {
    public function up() {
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
            
            $table->foreign('hospital_id')->references('id')->on('hospitals')->onDelete('cascade');
            $table->foreign('ambito_id')->references('id')->on('ambitos')->onDelete('set null');
            $table->foreign('estandar_id')->references('id')->on('estandares')->onDelete('set null');
            $table->foreign('elemento_medible_id')->references('id')->on('elemento_medibles')->onDelete('set null');
            $table->foreign('cargado_por')->references('id')->on('users')->onDelete('set null');
            
            $table->index('estado');
            $table->index('activo');
            $table->index('fecha_vigencia');
        });
    }

    public function down() {
        Schema::dropIfExists('protocolos');
    }
};
```

#### 2.7 Migración: Protocolo Versiones
```bash
php artisan make:migration create_protocolo_versiones_table
```

```php
<?php

return new class extends Migration {
    public function up() {
        Schema::create('protocolo_versiones', function (Blueprint $table) {
            $table->id();
            $table->unsignedBigInteger('protocolo_id');
            $table->string('numero_version', 20);
            $table->string('archivo')->nullable();
            $table->text('cambios')->nullable();
            $table->unsignedBigInteger('creado_por')->nullable();
            $table->boolean('activo')->default(true);
            $table->timestamps();
            
            $table->foreign('protocolo_id')->references('id')->on('protocolos')->onDelete('cascade');
            $table->foreign('creado_por')->references('id')->on('users')->onDelete('set null');
            
            $table->unique(['protocolo_id', 'numero_version']);
        });
    }

    public function down() {
        Schema::dropIfExists('protocolo_versiones');
    }
};
```

#### 2.8 Migración: Protocolo Indices
```bash
php artisan make:migration create_protocolo_indices_table
```

```php
<?php

return new class extends Migration {
    public function up() {
        Schema::create('protocolo_indices', function (Blueprint $table) {
            $table->id();
            $table->unsignedBigInteger('protocolo_id')->unique();
            $table->longText('contenido_texto')->nullable();
            $table->unsignedBigInteger('protocolo_version_id')->nullable();
            $table->boolean('indexado')->default(false);
            $table->timestamps();
            
            $table->foreign('protocolo_id')->references('id')->on('protocolos')->onDelete('cascade');
            $table->foreign('protocolo_version_id')->references('id')->on('protocolo_versiones')->onDelete('set null');
            
            $table->fullText('contenido_texto');
        });
    }

    public function down() {
        Schema::dropIfExists('protocolo_indices');
    }
};
```

#### 2.9 Migración: Evaluaciones
```bash
php artisan make:migration create_evaluaciones_table
```

```php
<?php

return new class extends Migration {
    public function up() {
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
            
            $table->foreign('hospital_id')->references('id')->on('hospitals')->onDelete('cascade');
            $table->foreign('estandar_id')->references('id')->on('estandares')->onDelete('cascade');
            $table->foreign('evaluador_id')->references('id')->on('users')->onDelete('set null');
            
            $table->unique(['hospital_id', 'estandar_id', 'fecha_evaluacion']);
            $table->index('estado');
            $table->index('fecha_evaluacion');
        });
    }

    public function down() {
        Schema::dropIfExists('evaluaciones');
    }
};
```

#### 2.10 Migración: Puntos Verificación
```bash
php artisan make:migration create_puntos_verificacion_table
```

```php
<?php

return new class extends Migration {
    public function up() {
        Schema::create('puntos_verificacion', function (Blueprint $table) {
            $table->id();
            $table->unsignedBigInteger('evaluacion_id');
            $table->unsignedSmallInteger('indice');
            $table->unsignedSmallInteger('elemento_index')->default(0);
            $table->text('texto');
            $table->text('elementos_medibles')->nullable();
            $table->enum('estado', ['completo', 'parcial', 'no', 'no_aplica'])->default('no');
            $table->timestamps();
            
            $table->foreign('evaluacion_id')->references('id')->on('evaluaciones')->onDelete('cascade');
            $table->unique(['evaluacion_id', 'indice', 'elemento_index']);
            $table->index('estado');
        });
    }

    public function down() {
        Schema::dropIfExists('puntos_verificacion');
    }
};
```

#### 2.11 Migración: Audit Logs
```bash
php artisan make:migration create_audit_logs_table
```

```php
<?php

return new class extends Migration {
    public function up() {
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
            
            $table->foreign('user_id')->references('id')->on('users')->onDelete('set null');
            $table->index(['model_name', 'model_id']);
            $table->index('action');
            $table->index('created_at');
        });
    }

    public function down() {
        Schema::dropIfExists('audit_logs');
    }
};
```

### Paso 3: Ejecutar Migraciones
```bash
php artisan migrate
```

**Resultado esperado:**
```
Migrating: 2024_04_13_000001_create_hospitals_table
Migrated:  2024_04_13_000001_create_hospitals_table (XX.XXms)
Migrating: 2024_04_13_000002_create_ambitos_table
...
Migration table created successfully.
```

---

## 🏛️ CREAR MODELS

Los Models son la representación de las tablas en PHP.

### Paso 1: Crear Hospital Model
```bash
php artisan make:model Hospital
```

**Editar: `app/Models/Hospital.php`**
```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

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

    public function evaluaciones() {
        return $this->hasMany(Evaluacion::class);
    }
}
```

### Paso 2: Crear Ambito Model
```bash
php artisan make:model Ambito
```

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Ambito extends Model {
    protected $fillable = ['hospital_id', 'nombre', 'sigla', 'tipo', 'orden'];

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

### Paso 3: Crear Estandar Model
```bash
php artisan make:model Estandar
```

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Estandar extends Model {
    protected $table = 'estandares';
    protected $fillable = [
        'ambito_id', 'componente', 'codigo', 'descripcion',
        'umbral_cumplimiento', 'orden', 'obligatorio'
    ];

    public function ambito() {
        return $this->belongsTo(Ambito::class);
    }

    public function elementosMedibles() {
        return $this->hasMany(ElementoMedible::class);
    }

    public function evaluaciones() {
        return $this->hasMany(Evaluacion::class);
    }

    public function protocolos() {
        return $this->hasMany(Protocolo::class);
    }
}
```

### Paso 4: Crear ElementoMedible Model
```bash
php artisan make:model ElementoMedible
```

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class ElementoMedible extends Model {
    protected $table = 'elemento_medibles';
    protected $fillable = [
        'estandar_id', 'orden', 'texto',
        'puntos_verificacion_no_aplica', 'procedimientos_por_area'
    ];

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
        $codigo = $this->estandar->codigo;
        $sigla = $this->estandar->ambito->sigla;
        $codigo_numerico = explode('-', $codigo)[1] ?? $codigo;
        return "{$sigla} {$codigo_numerico}.{$this->orden}";
    }
}
```

### Paso 5: Crear ElementoMedibleProcedimiento Model
```bash
php artisan make:model ElementoMedibleProcedimiento
```

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class ElementoMedibleProcedimiento extends Model {
    protected $table = 'elemento_medible_procedimientos';
    protected $fillable = [
        'elemento_medible_id', 'numero_procedimiento',
        'procedimientos_por_area', 'descripcion', 'activo'
    ];

    protected $casts = [
        'procedimientos_por_area' => 'array',
    ];

    public function elementoMedible() {
        return $this->belongsTo(ElementoMedible::class);
    }

    public function getCodigoCompleto() {
        $codigo_elemento = $this->elementoMedible->getCodigoElemento();
        return "{$codigo_elemento}.{$this->numero_procedimiento}";
    }
}
```

### Paso 6: Crear Protocolo Model
```bash
php artisan make:model Protocolo
```

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Carbon\Carbon;

class Protocolo extends Model {
    protected $fillable = [
        'hospital_id', 'titulo', 'descripcion', 'archivo',
        'archivo_indicadores', 'formato', 'ambito_id', 'estandar_id',
        'elemento_medible_id', 'procedimiento_id', 'fecha_vigencia',
        'cargado_por', 'activo', 'estado', 'version_activa'
    ];

    protected $casts = [
        'fecha_vigencia' => 'date',
    ];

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

    public function estaExpirado() {
        return $this->fecha_vigencia && Carbon::now()->date() > $this->fecha_vigencia->date();
    }

    public function estaPorExpirar() {
        if (!$this->fecha_vigencia) return false;
        $fechaAlerta = $this->fecha_vigencia->subDays(30);
        return Carbon::now()->date() >= $fechaAlerta && Carbon::now()->date() <= $this->fecha_vigencia->date();
    }
}
```

### Paso 7: Crear ProtocoloVersion Model
```bash
php artisan make:model ProtocoloVersion
```

```php
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class ProtocoloVersion extends Model {
    protected $table = 'protocolo_versiones';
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

### Paso 8: Crear Models Restantes
```bash
php artisan make:model ProtocoloIndex
php artisan make:model Evaluacion
php artisan make:model PuntoVerificacion
php artisan make:model AuditLog
```

**ProtocoloIndex:**
```php
<?php
namespace App\Models;

class ProtocoloIndex extends Model {
    protected $table = 'protocolo_indices';
    protected $fillable = ['protocolo_id', 'contenido_texto', 'protocolo_version_id', 'indexado'];

    public function protocolo() {
        return $this->belongsTo(Protocolo::class);
    }
}
```

**Evaluacion:**
```php
<?php
namespace App\Models;

class Evaluacion extends Model {
    protected $table = 'evaluaciones';
    protected $fillable = [
        'hospital_id', 'estandar_id', 'evaluador_id', 'fecha_evaluacion',
        'porcentaje_avanzado', 'estado', 'observaciones', 'elementos_medibles', 'evidencias'
    ];

    protected $casts = ['fecha_evaluacion' => 'date'];

    public function hospital() { return $this->belongsTo(Hospital::class); }
    public function estandar() { return $this->belongsTo(Estandar::class); }
    public function evaluador() { return $this->belongsTo(User::class, 'evaluador_id'); }
    public function puntosVerificacion() { return $this->hasMany(PuntoVerificacion::class); }
}
```

**PuntoVerificacion:**
```php
<?php
namespace App\Models;

class PuntoVerificacion extends Model {
    protected $table = 'puntos_verificacion';
    protected $fillable = ['evaluacion_id', 'indice', 'elemento_index', 'texto', 'elementos_medibles', 'estado'];

    public function evaluacion() { return $this->belongsTo(Evaluacion::class); }
}
```

**AuditLog:**
```php
<?php
namespace App\Models;

class AuditLog extends Model {
    protected $table = 'audit_logs';
    protected $fillable = ['user_id', 'model_name', 'model_id', 'action', 'field', 'old_value', 'new_value'];

    public function user() { return $this->belongsTo(User::class); }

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

## 🎮 CREAR CONTROLLERS

### Paso 1: Crear Carpeta para Controllers API
```bash
mkdir app/Http/Controllers/Api
```

### Paso 2: Crear HospitalController
```bash
php artisan make:controller Api/HospitalController --api
```

**Editar: `app/Http/Controllers/Api/HospitalController.php`**
```php
<?php

namespace App\Http\Controllers\Api;

use App\Models\Hospital;
use App\Http\Controllers\Controller;
use Illuminate\Http\Request;

class HospitalController extends Controller {
    public function index() {
        return Hospital::with('ambitos')->paginate(10);
    }

    public function store(Request $request) {
        $validated = $request->validate([
            'nombre' => 'required|unique:hospitals',
            'comuna' => 'required',
            'nivel_complejidad' => 'required|in:baja,media,alta',
        ]);

        $hospital = Hospital::create($validated);
        \App\Models\AuditLog::log(auth()->user(), 'Hospital', $hospital->id, 'create');
        return $hospital;
    }

    public function show($id) {
        return Hospital::with('ambitos', 'protocolos')->findOrFail($id);
    }

    public function update(Request $request, $id) {
        $hospital = Hospital::findOrFail($id);
        $validated = $request->validate(['nombre' => 'required', 'comuna' => 'required']);
        $hospital->update($validated);
        \App\Models\AuditLog::log(auth()->user(), 'Hospital', $id, 'update');
        return $hospital;
    }

    public function destroy($id) {
        Hospital::findOrFail($id)->delete();
        return response()->noContent();
    }
}
```

### Paso 3: Crear ProtocoloController
```bash
php artisan make:controller Api/ProtocoloController --api
```

```php
<?php

namespace App\Http\Controllers\Api;

use App\Models\Protocolo;
use App\Models\ProtocoloVersion;
use App\Models\AuditLog;
use App\Http\Controllers\Controller;
use Illuminate\Http\Request;

class ProtocoloController extends Controller {
    public function index() {
        return Protocolo::with('hospital', 'ambito', 'estandar')->paginate(10);
    }

    public function store(Request $request) {
        $validated = $request->validate([
            'hospital_id' => 'required|exists:hospitals,id',
            'titulo' => 'required|string',
            'archivo' => 'nullable|file|mimes:pdf,doc,docx,xlsx',
            'ambito_id' => 'nullable|exists:ambitos,id',
            'estandar_id' => 'nullable|exists:estandares,id',
            'fecha_vigencia' => 'nullable|date',
        ]);

        // Guardar archivo
        if ($request->hasFile('archivo')) {
            $ruta = $request->file('archivo')->store('protocolos');
            $validated['archivo'] = $ruta;
            $validated['formato'] = $this->detectarFormato($request->file('archivo'));
        }

        $protocolo = Protocolo::create(array_merge($validated, [
            'cargado_por' => auth()->id(),
            'version_activa' => '1.0',
        ]));

        // Crear versión inicial
        ProtocoloVersion::create([
            'protocolo_id' => $protocolo->id,
            'numero_version' => '1.0',
            'archivo' => $validated['archivo'] ?? null,
            'creado_por' => auth()->id(),
            'cambios' => 'Versión inicial',
        ]);

        AuditLog::log(auth()->user(), 'Protocolo', $protocolo->id, 'create');
        return $protocolo;
    }

    public function show($id) {
        return Protocolo::with('hospital', 'ambito', 'estandar', 'versiones')->findOrFail($id);
    }

    public function update(Request $request, $id) {
        $protocolo = Protocolo::findOrFail($id);
        $validated = $request->validate(['estado' => 'required|in:borrador,en_revision,aprobado']);
        $protocolo->update($validated);
        AuditLog::log(auth()->user(), 'Protocolo', $id, 'update', 'estado', $protocolo->estado, $validated['estado']);
        return $protocolo;
    }

    public function destroy($id) {
        $protocolo = Protocolo::findOrFail($id);
        $protocolo->update(['activo' => false]);
        AuditLog::log(auth()->user(), 'Protocolo', $id, 'delete');
        return response()->noContent();
    }

    public function versiones($id) {
        return Protocolo::findOrFail($id)->versiones()->orderByDesc('numero_version')->get();
    }

    public function crearVersion(Request $request, $id) {
        $validated = $request->validate([
            'numero_version' => 'required',
            'archivo' => 'nullable|file',
            'cambios' => 'required',
        ]);

        $protocolo = Protocolo::findOrFail($id);
        $ruta = $request->file('archivo')?->store('protocolos_versiones');

        ProtocoloVersion::create([
            'protocolo_id' => $id,
            'numero_version' => $validated['numero_version'],
            'archivo' => $ruta,
            'cambios' => $validated['cambios'],
            'creado_por' => auth()->id(),
        ]);

        $protocolo->update(['version_activa' => $validated['numero_version']]);
        AuditLog::log(auth()->user(), 'ProtocoloVersion', $protocolo->id, 'create', 'numero_version', null, $validated['numero_version']);

        return $protocolo;
    }

    private function detectarFormato($file) {
        $ext = strtolower($file->extension());
        return match($ext) {
            'pdf' => 'pdf',
            'doc', 'docx' => 'doc',
            'xls', 'xlsx' => 'xlsx',
            default => 'otros'
        };
    }
}
```

**Crear EvaluacionController de forma similar...**

---

## 🌱 CREAR SEEDERS

Los seeders llenan la BD con datos iniciales.

### Paso 1: Crear HospitalSeeder
```bash
php artisan make:seeder HospitalSeeder
```

**Editar: `database/seeders/HospitalSeeder.php`**
```php
<?php

namespace Database\Seeders;

use App\Models\Hospital;
use Illuminate\Database\Seeder;

class HospitalSeeder extends Seeder {
    public function run() {
        Hospital::create([
            'nombre' => "Hospital Regional O'Higgins",
            'comuna' => 'Rancagua',
            'nivel_complejidad' => 'alta',
            'codigo_deis' => 'HRO',
            'numero_acreditaciones' => 3,
            'direccion' => 'Av. Libertador 1000',
        ]);

        Hospital::create([
            'nombre' => 'Hospital San Juan de Dios',
            'comuna' => 'San Fernando',
            'nivel_complejidad' => 'media',
            'codigo_deis' => 'HSJD',
            'numero_acreditaciones' => 1,
        ]);
    }
}
```

### Paso 2: Crear AmbitoSeeder
```bash
php artisan make:seeder AmbitoSeeder
```

```php
<?php

namespace Database\Seeders;

use App\Models\Ambito;
use Illuminate\Database\Seeder;

class AmbitoSeeder extends Seeder {
    public function run() {
        $ambitos = [
            ['sigla' => 'DP', 'nombre' => 'Dirección y Planificación', 'orden' => 1],
            ['sigla' => 'CAL', 'nombre' => 'Calidad y Seguridad', 'orden' => 2],
            ['sigla' => 'GCL', 'nombre' => 'Gestión Clínica', 'orden' => 3],
            ['sigla' => 'GLP', 'nombre' => 'Gestión de Personas', 'orden' => 4],
            ['sigla' => 'GR', 'nombre' => 'Gestión de Recursos', 'orden' => 5],
        ];

        foreach ($ambitos as $ambito) {
            Ambito::create($ambito);
        }
    }
}
```

### Paso 3: Ejecutar Seeders
```bash
php artisan db:seed --class=HospitalSeeder
php artisan db:seed --class=AmbitoSeeder
```

---

## 🛣️ CONFIGURAR RUTAS API

**Editar: `routes/api.php`**

```php
<?php

use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;
use App\Http\Controllers\Api\HospitalController;
use App\Http\Controllers\Api\ProtocoloController;
use App\Http\Controllers\Api\EvaluacionController;

Route::middleware('auth:sanctum')->group(function () {
    // Rutas API
    Route::prefix('v1')->group(function () {
        Route::apiResource('hospitales', HospitalController::class);
        Route::apiResource('protocolos', ProtocoloController::class);
        Route::apiResource('evaluaciones', EvaluacionController::class);

        // Rutas personalizadas
        Route::get('protocolos/{id}/versiones', [ProtocoloController::class, 'versiones']);
        Route::post('protocolos/{id}/crear-version', [ProtocoloController::class, 'crearVersion']);
    });
});
```

---

## 🔐 CREAR POLICIES

Las Policies controlan permisos de acceso.

### Paso 1: Crear ProtocoloPolicy
```bash
php artisan make:policy ProtocoloPolicy --model=Protocolo
```

**Editar: `app/Policies/ProtocoloPolicy.php`**
```php
<?php

namespace App\Policies;

use App\Models\User;
use App\Models\Protocolo;

class ProtocoloPolicy {
    public function view(User $user, Protocolo $protocolo) {
        if ($protocolo->estado === 'aprobado') return true;
        return $user->hasRole('admin') || $user->hasRole('evaluador');
    }

    public function cambiarEstado(User $user, Protocolo $protocolo) {
        return $user->hasRole('admin') || $user->hasRole('evaluador');
    }

    public function delete(User $user, Protocolo $protocolo) {
        return $user->hasRole('admin');
    }
}
```

---

## ✅ PRUEBAS

### Paso 1: Verificar Migraciones
```bash
php artisan migrate:status
```

### Paso 2: Probar Seeders
```bash
php artisan db:seed
```

### Paso 3: Usar Tinker para Pruebas
```bash
php artisan tinker

> $hospital = App\Models\Hospital::first();
> $hospital->ambitos()->count()
> $hospital->protocolos



()->count()
> exit()
```

### Paso 4: Iniciar Servidor
```bash
php artisan serve
```

Accede a: `http://localhost:8000`

### Paso 5: Probar API
```bash
# Con curl
curl -H "Accept: application/json" http://localhost:8000/api/v1/hospitales

# O usar Postman: http://localhost:8000/api/v1/hospitales
```

---

## 📋 CHECKLIST FINAL

- [ ] PHP 8.1+ instalado
- [ ] Composer instalado
- [ ] PHP-OCI8 extension habilitada (`php -m | grep oci8`)
- [ ] Oracle Database 21c accesible (OCI o local)
- [ ] Credenciales OCI/Oracle obtenidas
- [ ] Proyecto Laravel creado
- [ ] `.env` configurado para Oracle (DB_CONNECTION=oracle)
- [ ] Base de datos usuario creado en Oracle
- [ ] `yajra/laravel-oci8` instalado via Composer
- [ ] 11 migraciones creadas (con sintaxis Oracle)
- [ ] Todas las migraciones ejecutadas (`php artisan migrate`)
- [ ] 11 Models creados
- [ ] Controllers API creados
- [ ] Seeders creados y ejecutados
- [ ] Rutas API configuradas
- [ ] Policies creadas
- [ ] Conexión a OCI probada (`php artisan tinker` → `DB::connection('oracle')->getPdo()`)
- [ ] Servidor Laravel corriendo (`php artisan serve`)
- [ ] APIs testeadas con curl/Postman

---

## 🆘 TROUBLESHOOTING

### Error: "OCI8 extension not loaded"
```
Solución: 
1. Verificar que php-oci8 está instalado:
   php -m | grep oci8
   
2. En Windows (Laragon):
   - Ir a: C:\Laragon\bin\php\php-8.2-x64\ext\
   - Descargar php_oci8.dll desde Oracle
   - Agregar en php.ini: extension=oci8.so (Linux/macOS) o extension=php_oci8.dll (Windows)
   
3. Reiniciar Apache/Nginx
```

### Error: "ORA-12514: TNS:listener does not know of service requested"
```
Solución: Verificar que:
1. El service name en .env es correcto (ej: DEVPDB, FREEPDB1)
   sqlplus sys/password@host:1521 as sysdba
   SQL> SELECT NAME FROM v$database;
   
2. La BD en OCI está AVAILABLE (no en mantenimiento)
   - Ir a: OCI Console → Databases → DB Systems → Estado
```

### Error: "SQLSTATE[HY000] [1017] Invalid username/password"
```
Solución: 
1. Verificar credenciales en .env
2. Si usas sys, asegurar: DB_SESSION_MODE=SYSDBA en .env
3. Reintentar conexión:
   php artisan tinker
   > DB::connection('oracle')->getPdo()
```

### Error: "ORA-01917: user does not exist"
```
Solución: El usuario no está creado en Oracle. Crear desde SQL*Plus:
   sqlplus sys/password@host:1521/SERVICE_NAME as sysdba
   SQL> CREATE USER servicio_salud IDENTIFIED BY NewPassword123;
   SQL> GRANT CREATE SESSION, RESOURCE TO servicio_salud;
   SQL> EXIT;
   
Luego actualizar .env con el nuevo usuario.
```

### Error: "ORA-00959: tablespace 'USERS' does not exist"
```
Solución: Asignar tablespace al usuario:
   sqlplus sys/password as sysdba
   SQL> ALTER USER servicio_salud DEFAULT TABLESPACE USERS;
   SQL> GRANT UNLIMITED TABLESPACE TO servicio_salud;
```

### Error en Migraciones: "ORA-00001: unique constraint violated"
```
Solución: 
1. Una tabla ya existe. Rollback y revisa:
   php artisan migrate:rollback
   
2. Limpiar y rehacer:
   php artisan migrate:reset  # CUIDADO: borra TODO
   php artisan migrate
```

### Slow Queries en OCI
```
Solución:
1. Verificar que la instancia es Always Free (puede tener recursos limitados)
2. Agregar índices donde sea necesario
3. Para testing, considerar BD local con Oracle Express 21c
```

### Desconexión de OCI Connection Timeout
```
Solución: Agregar timeout en .env o database.php:
   DB_TIMEOUT=60
   
   O en config/database.php:
   'oracle' => [
       'driver' => 'oracle',
       'timeout' => 60,
   ]
```

---

## 🚀 PRÓXIMAS FUNCIONALIDADES

1. **Frontend con Blade (Vue/React)**
   ```bash
   npm install
   npm run dev
   ```

2. **Autenticación con Sanctum**
   ```bash
   php artisan install:api
   ```

3. **Tests**
   ```bash
   php artisan make:test ProtocoloTest
   php artisan test
   ```

4. **Deploy a Producción**
   - Usar Laravel Forge, Heroku o tu servidor

---

¡Ya tienes todo configurado en Laravel! 🎉
