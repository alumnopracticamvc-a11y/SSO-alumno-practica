# 🔐 Sistema de Validación de RUT y Acceso a Hospitales

**Fecha:** 13 Abril 2026  
**Estado:** Listo para implementar

---

## 📋 Resumen de Cambios

Se ha implementado un **sistema de validación de RUT chileno** con **4 RUTs especiales que tienen acceso automático a todos los hospitales**:

### Estructura de Acceso:

| RUT | Rol | Hospitales | Descripción |
|-----|-----|-----------|-------------|
| **21.455.737-1** | 👑 Admin | 🏥 TODOS | Control total del sistema |
| **RUT 2** | 📊 Evaluador | 🏥 TODOS | Facultad de evaluar en todos hospitales |
| **RUT 3** | 📊 Evaluador | 🏥 TODOS | Facultad de evaluar en todos hospitales |
| **RUT 4** | 📊 Evaluador | 🏥 TODOS | Facultad de evaluar en todos hospitales |
| **RUT Normal** | 🔒 Encargado | 🏥 Solo asignado | Visualización del hospital asignado |

### Cambios Realizados:

#### 1️⃣ **Nuevo archivo: `usuarios/rut_validator.py`**
- ✅ Validador de RUT con algoritmo oficial SII
- ✅ Formatea automáticamente RUTs (12345678-K → 12.345.678-K)
- ✅ Detecta dígitos verificadores incorrectos

#### 2️⃣ **Nuevo modelo: `RUTEspecial`** (en `usuarios/models.py`)
- ✅ Almacena máximo 4 RUTs con acceso total
- ✅ Campo `rut`: único, validado
- ✅ Campo `rol`: 'admin' (1x) o 'evaluador' (3x)
- ✅ Campo `activo`: para activar/desactivar
- ✅ Validación automática de máximo 4 RUTs activos

#### 3️⃣ **Modelo actualizado: `PerfilUsuario`** (en `usuarios/models.py`)
- ✅ Nuevo campo `rut`: único, validado automáticamente
- ✅ Método `tiene_acceso_total()`: verifica si es admin o RUT especial
- ✅ Método `hospitales_accesibles()`: devuelve hospitales permitidos
  - **Admin (21.455.737-1)** → TODOS los hospitales
  - **Evaluadores (3 RUTs especiales)** → TODOS los hospitales
  - **Encargados (RUTs normales)** → solo su hospital asignado

#### 4️⃣ **Admin actualizado: `usuarios/admin.py`**
- ✅ Nueva sección `RUTEspecialAdmin` completa
- ✅ Badges visuales (👑 Admin, 📊 Evaluador)
- ✅ Acciones para cambiar roles
- ✅ Validación de máximo 4 RUTs
- ✅ PerfilUsuarioAdmin mejorado

#### 5️⃣ **Formulario actualizado: `usuarios/forms.py`**
- ✅ Campo RUT requerido en registro
- ✅ Validación automática con error messages claros
- ✅ **Asignación automática de rol:**
  - Si es RUT especial → rol del RUT especial (admin/evaluador)
  - Si es RUT normal → rol "encargado" por defecto
- ✅ Impide RUTs duplicados

---

## 🚀 PASOS PARA IMPLEMENTAR

### Paso 1: Crear las Migraciones
```bash
python manage.py makemigrations usuarios
```

### Paso 2: Aplicar las Migraciones
```bash
python manage.py migrate usuarios
```

### Paso 3: Crear los 4 RUTs Especiales en Admin

1. Ve a: `http://localhost:8000/admin/usuarios/rutespecial/`
2. Click: **"ADD RUT ESPECIAL"**
3. **RUT 1 (ADMIN - Uno solo):**
   ```
   RUT:         21.455.737-1
   Nombre:      Admin Principal
   Rol:         👑 Administrador (Control Total)
   Descripción: Gerente de Sistemas
   Activo:      ✓ (checked)
   ```

4. **RUT 2 (EVALUADOR):**
   ```
   RUT:         12.345.678-9
   Nombre:      Evaluador 1
   Rol:         📊 Evaluador (Ver y Evaluar Todos)
   Descripción: Evaluador Regional
   Activo:      ✓ (checked)
   ```

5. **RUT 3 (EVALUADOR):**
   ```
   RUT:         19.876.543-2
   Nombre:      Evaluador 2
   Rol:         📊 Evaluador (Ver y Evaluar Todos)
   Descripción: Evaluador Sectorial
   Activo:      ✓ (checked)
   ```

6. **RUT 4 (EVALUADOR):**
   ```
   RUT:         15.123.456-4
   Nombre:      Evaluador 3
   Rol:         📊 Evaluador (Ver y Evaluar Todos)
   Descripción: Coordinador Evaluaciones
   Activo:      ✓ (checked)
   ```

**IMPORTANTE:** Estos RUTs son ficticios. Usa tus RUTs reales.

---

## ✅ VERIFICAR QUE FUNCIONA

### Test 1: Crear Usuario con RUT Especial (Admin)
```
URL: http://localhost:8000/registro/

- Username: carlos_admin
- Email: carlos@hospital.cl
- Nombre: Carlos
- Apellido: Pérez
- RUT: 21.455.737-1 (el RUT admin)
- Contraseña: Admin12345
- Hospital: (dejar en blanco)
```

**Resultado esperado:**
- ✅ Usuario creado
- ✅ Rol asignado automáticamente: **👑 Admin**
- ✅ Acceso a: **TODOS LOS HOSPITALES**

### Test 2: Crear Usuario con RUT Especial (Evaluador)
```
URL: http://localhost:8000/registro/

- Username: maria_eval
- Email: maria@hospital.cl
- Nombre: María
- Apellido: López
- RUT: 12.345.678-9 (un RUT evaluador)
- Contraseña: Eval12345
- Hospital: (dejar en blanco)
```

**Resultado esperado:**
- ✅ Usuario creado
- ✅ Rol asignado automáticamente: **📊 Evaluador**
- ✅ Acceso a: **TODOS LOS HOSPITALES**

### Test 3: Crear Usuario con RUT Normal (Encargado)
```
URL: http://localhost:8000/registro/

- Username: juan_enc
- Email: juan@hospital.cl
- Nombre: Juan
- Apellido: González
- RUT: 25.987.654-3 (RUT normal, no está en especiales)
- Contraseña: Enc12345
- Hospital: Hospital Regional
```

**Resultado esperado:**
- ✅ Usuario creado
- ✅ Rol asignado automáticamente: **🔒 Encargado**
- ✅ Acceso a: **Solo Hospital Regional** (el que seleccionó)

### Test 4: Verificar en Admin
```
URL: http://localhost:8000/admin/usuarios/perfilusuario/
```

Busca los usuarios creados y verifica:
- Carlos (21.455.737-1) → `👑 Admin - 🏥 TODOS LOS HOSPITALES`
- María (12.345.678-9) → `📊 Evaluador - 🏥 TODOS LOS HOSPITALES`
- Juan (25.987.654-3) → `🔒 Encargado - Hospital Regional`

### Test 5: RUT Inválido o Duplicado
```
Intenta registrarse con:
- RUT: 21.455.737-0 (dígito verificador incorrecto)
- O: 21.455.737-1 (ya existe, duplicado)
```

**Resultado esperado:**
- ❌ Error claro explicando qué está mal

---

## 📊 LÓGICA DE ACCESO (para programadores)

### En Views:
```python
def mi_vista(request):
    # Método recomendado
    hospitales = request.user.perfil.hospitales_accesibles()
    
    # Verificar si es admin/evaluador
    es_admin = request.user.perfil.rol == 'admin'
    es_evaluador = request.user.perfil.rol == 'evaluador'
    
    return render(request, 'template.html', {
        'hospitales': hospitales,
        'es_admin': es_admin,
        'es_evaluador': es_evaluador,
    })
```

### En Templates:
```html
<!-- Mostrar acceso -->
{% if user.perfil.rol == 'admin' %}
    <div class="alert alert-danger">👑 Eres Administrador (control total)</div>
{% elif user.perfil.rol == 'evaluador' %}
    <div class="alert alert-info">📊 Eres Evaluador (acceso a todos hospitales)</div>
{% else %}
    <div class="alert alert-warning">🔒 Eres Encargado (solo tu hospital)</div>
{% endif %}

<!-- Listado de hospitales accesibles -->
<select name="hospital">
    {% for hospital in hospitales_accesibles %}
        <option value="{{ hospital.id }}">{{ hospital.nombre }}</option>
    {% endfor %}
</select>
```

---

## 🔐 Resumen Visual

```
┌──────────────────────────────────────────────────────────────────┐
│              SISTEMA DE ACCESO A HOSPITALES v2.0                │
├──────────────────┬─────────────┬──────────────────────────────────┤
│ Tipo de Usuario  │ Rol         │ Acceso                           │
├──────────────────┼─────────────┼──────────────────────────────────┤
│ 21.455.737-1     │ 👑 Admin    │ 🟢 TODOS (control total)        │
│ (1 máximo)       │             │                                  │
├──────────────────┼─────────────┼──────────────────────────────────┤
│ Otro RUT esp.    │ 📊 Evaluador│ 🟢 TODOS (evaluar)              │
│ (3 máximo)       │             │                                  │
├──────────────────┼─────────────┼──────────────────────────────────┤
│ RUT Normal       │ 🔒 Encargado│ 🟠 Solo asignado (view)         │
│ (sin límite)     │             │                                  │
└──────────────────┴─────────────┴──────────────────────────────────┘
```

#### 1️⃣ **Nuevo archivo: `usuarios/rut_validator.py`**
- ✅ Validador de RUT con algoritmo oficial SII
- ✅ Formatea automáticamente RUTs (12345678-K → 12.345.678-K)
- ✅ Detecta dígitos verificadores incorrectos

#### 2️⃣ **Nuevo modelo: `RUTEspecial`** (en `usuarios/models.py`)
- ✅ Almacena hasta 4 RUTs con acceso total a todos hospitales
- ✅ Campo `rut`: único, validado
- ✅ Campo `nombre`: para identificar al administrador
- ✅ Campo `activo`: para activar/desactivar RUT
- ✅ Admin interface completa para gestionar

#### 3️⃣ **Modelo actualizado: `PerfilUsuario`** (en `usuarios/models.py`)
- ✅ Nuevo campo `rut`: único, validado automáticamente
- ✅ Método `tiene_acceso_total()`: verifica si es RUT especial
- ✅ Método `hospitales_accesibles()`: devuelve hospitales permitidos
  - Si es RUT especial → TODOS los hospitales
  - Si no → solo su hospital asignado

#### 4️⃣ **Admin actualizado: `usuarios/admin.py`**
- ✅ Nueva sección `RUTEspecialAdmin` para gestionar los 4 RUTs
- ✅ Indicadores visuales (badges, colores)
- ✅ Acciones para activar/desactivar RUTs
- ✅ Admin de PerfilUsuario mejorado con validaciones RUT

#### 5️⃣ **Formulario actualizado: `usuarios/forms.py`**
- ✅ Campo RUT requerido en registro
- ✅ Validación automática con error messages claros
- ✅ Impide RUTs duplicados
- ✅ Formatea RUT automáticamente

---

## 🚀 PASOS PARA IMPLEMENTAR

### Paso 1: Crear las Migraciones
```bash
python manage.py makemigrations usuarios
```

**Verifica que se vea así:**
```
Migrations for 'usuarios':
  usuarios/migrations/XXXX_auto_YYYY_MM_DD_HHMM.py
    - Create model RUTEspecial
    - Add field rut to perfilusuario
    - Alter field nombrefor perfilusuario
```

### Paso 2: Aplicar las Migraciones
```bash
python manage.py migrate usuarios
```

**Output esperado:**
```
Operations to perform:
  Apply all migrations: usuarios
Running migrations:
  Applying usuarios.XXXX_auto_YYYY_MM_DD_HHMM... OK
```

### Paso 3: Poblar los 4 RUTs Especiales (OPCIÓN A - Admin)
1. Ve a: `http://localhost:8000/admin/usuarios/rutespecial/`
2. Click: **"ADD RUT ESPECIAL"**
3. Llena el formulario:
   ```
   RUT:         12345678-9
   Nombre:      Admin Principal
   Descripción: Gerente General de Sistemas
   Activo:      ✓ (checked)
   ```
4. Repite para los otros 3 RUTs
5. **GUARDAR**

### Paso 4: Poblar los 4 RUTs (OPCIÓN B - Script Python)
```bash
python manage.py shell
```

Dentro del shell, ejecuta:
```python
from usuarios.models import RUTEspecial

# RUT 1
RUTEspecial.objects.create(
    rut='12345678-9',
    nombre='Admin Principal',
    descripcion='Gerente de Sistemas',
    activo=True
)

# RUT 2
RUTEspecial.objects.create(
    rut='19876543-2',
    nombre='Admin Secundario',
    descripcion='Encargado de Operaciones',
    activo=True
)

# RUT 3
RUTEspecial.objects.create(
    rut='15123456-4',
    nombre='Evaluador jefe',
    descripcion='Jefe de Evaluaciones',
    activo=True
)

# RUT 4
RUTEspecial.objects.create(
    rut='18654321-7',
    nombre='Coordinador',
    descripcion='Coordinador de Hospitales',
    activo=True
)

print("✅ 4 RUTs especiales creados exitosamente!")
exit()
```

---

## ✅ VERIFICAR QUE FUNCIONA

### Test 1: Crear Nuevo Usuario con RUT
```bash
# En navegador: http://localhost:8000/registro/
# Prueba con:
- Username: test_user
- Email: test@hospital.cl
- Nombre: Carlos
- Apellido: Pérez
- RUT: 12345678-9 (si es uno de los 4 especiales)
- Contraseña: Test12345
- Hospital: (dejar en blanco si es RUT especial)
```

**Si es RUT especial:**
- ✅ Acceso a TODOS los hospitales
- ✅ Sin restricción de institución

**Si es RUT normal:**
- ⚠️ Solo acceso a hospital asignado
- ⚠️ Necesita asignación de institución

### Test 2: Verificar en Admin
```bash
# Ve a: http://localhost:8000/admin/usuarios/perfilusuario/
# Busca el usuario creado
# Verifica:
- ✓ RUT está presente y formateado (12.345.678-9)
- ✓ Si es RUT especial: muestra "🏥 TODOS LOS HOSPITALES"
- ✓ Si es normal: muestra su hospital único
```

### Test 3: RUT Inválido
```bash
# En formulario de registro, intenta:
- RUT: 12345678-0 (dígito verificador incorrecto)
# Debe mostrar: "Dígito verificador incorrecto. Debe ser: X"
```

---

## 📊 LÓGICA DE ACCESO

### Usuario con RUT Especial (Uno de 4):
```python
user.perfil.tiene_acceso_total()
# → True

user.perfil.hospitales_accesibles()
# → Hospital.objects.filter(activo=True)  [TODOS]
```

### Usuario con RUT Normal:
```python
user.perfil.tiene_acceso_total()
# → False

user.perfil.hospitales_accesibles()
# → Hospital.objects.filter(id=institucion_id)  [Solo 1]
```

---

## 🔧 USAR EN VIEWS Y TEMPLATES

### En Views (Filtrar QuerySets):
```python
def lista_hospitales(request):
    # Método 1: Manual
    if request.user.perfil.tiene_acceso_total():
        hospitales = Hospital.objects.all()
    else:
        hospitales = Hospital.objects.filter(id=request.user.perfil.institucion_id)
    
    # Método 2: Directo (RECOMENDADO)
    hospitales = request.user.perfil.hospitales_accesibles()
    
    return render(request, 'template.html', {'hospitales': hospitales})
```

### En Templates (Mostrar Info):
```html
{% if user.perfil.tiene_acceso_total %}
    <div class="alert alert-success">
        🔑 Tienes acceso a TODOS los hospitales
    </div>
{% else %}
    <div class="alert alert-info">
        🏥 Acceso limitado a: {{ user.perfil.institucion.nombre }}
    </div>
{% endif %}
```

---

## 🗝️ PRÓXIMOS PASOS RECOMENDADOS

1. **Actualizar vistas de hospitales** para usar `hospitales_accesibles()`
2. **Agregar logs de auditoría** cuando se accede a hospitales
3. **Implementar permisos por rol** (admin, evaluador, encargado)
4. **Validación de RUT con SII** (opcional, para datos reales)
5. **2FA para RUTs especiales** (seguridad adicional)

---

## 🐛 TROUBLESHOOTING

### Error: "django.db.utils.IntegrityError: NOT NULL constraint failed"
```
Problema: PerfilUsuario existentes sin RUT
Solución:
1. Los usuarios existentes quedarán sin RUT
2. Opción A: Editar manualmente en Admin
3. Opción B: Crear migration con default_callable
```

### Error: "Duplicate key value violates unique constraint"
```
Problema: RUT duplicado
Solución: Verificar que el RUT sea único en base de datos
python manage.py shell
> from usuarios.models import PerfilUsuario
> PerfilUsuario.objects.filter(rut='XX.XXX.XXX-X').values_list('usuario__username')
```

---

## 📝 RESUMEN VISUAL

```
┌─────────────────────────────────────────────────────────┐
│           SISTEMA DE ACCESO A HOSPITALES               │
├──────────────────┬──────────────────────────────────────┤
│ Tipo de Usuario  │ Acceso                               │
├──────────────────┼──────────────────────────────────────┤
│ RUT Especial     │ 🟢 TODOS los hospitales             │
│ (4 max)          │                                      │
├──────────────────┼──────────────────────────────────────┤
│ RUT Normal       │ 🟠 Solo hospital asignado           │
│ (sin límite)     │                                      │
└──────────────────┴──────────────────────────────────────┘
```

---

¿Preguntas? 💬 Revisa los comentarios en el código o contacta al administrador.
