# 📋 ESTRUCTURA DEL MODELO PerfilUsuario - ANÁLISIS COMPLETO

## 1. DEFINICIÓN DEL MODELO

### Ubicación
- **Archivo:** [usuarios/models.py](usuarios/models.py#L6-L31)
- **Líneas:** 6-31

### Código del Modelo
```python
class PerfilUsuario(models.Model):
    ROL_CHOICES = [                              # Línea 8-11: Definición de choices
        ('admin', 'Administrador'),
        ('evaluador', 'Evaluador'),
        ('visor', 'Visor'),
    ]

    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    rol = models.CharField(max_length=20, choices=ROL_CHOICES, default='visor')
    telefono = models.CharField(max_length=20, blank=True)
    institucion = models.ForeignKey('hospitales.Hospital', on_delete=models.SET_NULL, null=True, blank=True)
```

### Valores Actuales del Campo 'rol'

| Valor | Nombre display | Descripción |
|-------|-----------------|-----------|
| `'admin'` | 'Administrador' | Acceso total, puede crear/editar/evaluar, acceda a dashboard ejecutivo |
| `'evaluador'` | 'Evaluador' | Puede evaluar estándares, crear/editar protocolos, NO acceso admin |
| `'visor'` | 'Visor' | Solo lectura, NO puede evaluar ni modificar datos (DEFAULT) |

### Signals de Auto-creación
- **Ubicación:** [usuarios/models.py](usuarios/models.py#L23-31)
- **Comportamiento:** Se crea automáticamente un PerfilUsuario para cada usuario nuevo (signal `post_save`)
- **Rol por defecto:** `'visor'`

---

## 2. VALIDACIÓN DE ROLES

### 2.1 Validación en VISTAS DE HOSPITALES

#### Decorador: `admin_only` - Solo Administradores
- **Ubicación:** [hospitales/views.py](hospitales/views.py#L48-62)
- **Líneas:** 48-62
- **Validación:** 
```python
def admin_only(view_func):
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        # Verifica is_superuser O is_staff O rol == 'admin'
        if request.user.is_superuser or request.user.is_staff:
            return view_func(request, *args, **kwargs)
        if hasattr(request.user, 'perfil') and request.user.perfil.rol == 'admin':
            return view_func(request, *args, **kwargs)
        # Denegar acceso
        return HttpResponseForbidden(...)
    return wrapped_view
```
- **Usado en:** Vista `dashboard()` [línea 1085+]

#### Restricción en `evaluar_estandar` - NO VISOR
- **Ubicación:** [hospitales/views.py](hospitales/views.py#L160-165)
- **Líneas:** 160-165
- **Validación:**
```python
# Verificar permisos: usuarios con rol 'visor' no pueden evaluar
if request.user.perfil.rol == 'visor':
    messages.error(request, "No tienes permisos para realizar evaluaciones.")
    return redirect('detalle_hospital', hospital_id=hospital_id)
```

#### Restricción en `comparacion_regional` - Solo admin/evaluador
- **Ubicación:** [hospitales/views.py](hospitales/views.py#L735-743)
- **Líneas:** 735-743
- **Validación:**
```python
allowed_roles = ['admin', 'evaluador']
if hasattr(request.user, 'perfil') and request.user.perfil.rol not in allowed_roles:
    return HttpResponseForbidden(
        '<h1>Acceso Denegado</h1>'
        '<p>La comparación regional solo es accesible para administradores y evaluadores.</p>'
    )
```

#### Restricción en `cargar_protocolo` - Solo admin/evaluador
- **Ubicación:** [hospitales/views.py](hospitales/views.py#L1065-1072)
- **Líneas:** 1065-1072
- **Validación:** Igual estructura que `comparacion_regional`

### 2.2 Validación en DECORADORES

#### `require_hospital_access` - Validación de Hospital Asignado
- **Ubicación:** [hospitales/decorators.py](hospitales/decorators.py#L8-59)
- **Líneas:** 8-59
- **Reglas de acceso:**
  - ✅ **Admins/Superusers:** Acceso a TOD OS los hospitales
  - ✅ **Otros usuarios:** SOLO a su hospital en `perfil.institucion`
  - ❌ **Sin hospital asignado:** Acceso denegado
- **Usado en:** `detalle_hospital()`, `evaluar_estandar()`, `detalle_ambito()`, `detalle_estandar()`

### 2.3 Validación en USUARIOS/VIEWS

#### Registro de Usuario
- **Ubicación:** [usuarios/views.py](usuarios/views.py#L37-57)
- **Líneas:** 37-57
- **Comportamiento:** NO permite especificar rol en registro. Se asigna por default `'visor'` (vía signal)

#### Login
- **Ubicación:** [usuarios/views.py](usuarios/views.py#L6-32)
- **Líneas:** 6-32
- **Comportamiento:** Sin validación de rol, solo autenticación estándar

---

## 3. USO DEL ROL EN TEMPLATES

### 3.1 Restricciones de Visualización por Rol

#### Template: `evaluar.html` - Modo "Solo Lectura" para Visor
- **Ubicación:** [templates/hospitales/evaluar.html](templates/hospitales/evaluar.html#L276)
- **Línea:** 276
- **Código:**
```html
{% if user.perfil.rol == 'visor' %}
<div style="background-color: #e7f3ff; border: 2px solid #2196F3; ...">
    <h3>📖 Modo Solo Lectura</h3>
    <p>Eres un usuario visor. Puedes ver esta evaluación pero no tienes permisos para modificarla.</p>
</div>
{% endif %}
```

#### Template: `evaluar.html` - Controles Deshabilitados para Visor
- **Ubicación:** [templates/hospitales/evaluar.html](templates/hospitales/evaluar.html#L355-396)
- **Líneas:** 355-396
- **Elementos deshabilitados para `rol == 'visor'`:**
  - ✖️ Checkboxes (si/no/na) - [líneas 367, 371, 375]
  - ✖️ Observaciones - [línea 391]
  - ✖️ Carga de evidencia - [línea 396]

```html
{% if user.perfil.rol != 'visor' %}
    <!-- MOSTRAR BOTÓN "GUARDAR EVALUACIÓN" -->
{% endif %}

<!-- Checkboxes deshabilitados -->
<input type="checkbox" ... {% if user.perfil.rol == 'visor' %}disabled{% endif %}>

<!-- Textarea deshabilitado -->
<textarea id="observaciones" ... {% if user.perfil.rol == 'visor' %}disabled{% endif %}></textarea>

<!-- Input file deshabilitado -->
<input type="file" ... {% if user.perfil.rol == 'visor' %}disabled{% endif %}>
```

#### Template: `detalle_hospital.html` - Verificar Acciones por Rol
- **Ubicación:** [templates/hospitales/detalle_hospital.html](templates/hospitales/detalle_hospital.html#L124-127)
- **Líneas:** 124-127
- **Validaciones:**
```html
{% if user.perfil.rol != 'visor' %}
    <!-- Mostrar botón para crear evaluación -->
{% endif %}

{% if user.is_staff or user.is_superuser or user.perfil.rol == 'admin' %}
    <!-- Mostrar opciones administrativas (cargar protocolo, etc.) -->
{% endif %}
```

#### Template: `detalle_ambito.html` - Restricción de Botones
- **Ubicación:** [templates/hospitales/detalle_ambito.html](templates/hospitales/detalle_ambito.html#L27)
- **Línea:** 27
- **Ocultamiento de botones de evaluación para visor**

#### Template: `detalle_estandar.html` - Restricción de Botones
- **Ubicación:** [templates/hospitales/detalle_estandar.html](templates/hospitales/detalle_estandar.html#L70)
- **Línea:** 70

#### Template: `lista_hospitales.html` - Botones de Acción
- **Ubicación:** [templates/hospitales/lista_hospitales.html](templates/hospitales/lista_hospitales.html#L357-413)
- **Líneas:** 357-413
- **Validaciones:**
```html
<!-- Botones de evaluación: solo admin/evaluador -->
{% if user.is_staff or user.perfil.rol in 'admin,evaluador' %}
    <!-- Botón "Evaluar" -->
{% endif %}

<!-- Botones administrativos: solo admin -->
{% if user.is_staff or user.perfil.rol == 'admin' %}
    <!-- Botón "Cargar protocolo" -->
{% endif %}
```

#### Template: `dashboard.html` - Acceso Ejecutivo
- **Ubicación:** [templates/hospitales/dashboard.html](templates/hospitales/dashboard.html#L227)
- **Línea:** 227
- **Contenido administrativo solo para admin/superuser**

#### Template: `perfil.html` - Visualización del Rol del Usuario
- **Ubicación:** [templates/usuarios/perfil.html](templates/usuarios/perfil.html#L27)
- **Línea:** 27
- **Código:**
```html
<p><strong>Rol:</strong> {{ user.perfil.get_rol_display }}</p>
```
- **Resultado:** Muestra el nombre display (ej: 'Administrador' en lugar de 'admin')

---

## 4. FLUJO DE AUTENTICACIÓN Y ASIGNACIÓN DE ROL

### 4.1 Flujo de Registro

```
1. Usuario completa RegistroUsuarioForm
   ↓
2. Se crea User en auth_user
   ↓
3. Signal post_save dispara crear_perfil_usuario()
   ↓
4. Se crea PerfilUsuario con:
   - usuario = User creado
   - rol = 'visor' (DEFAULT)
   - institucion = (del form) Hospital.objects.get(id=...)
   ↓
5. Usuario redirigido a login
```

### 4.2 Flujo de Login

```
1. Usuario ingresa credenciales
   ↓
2. Django autentica contra auth_user
   ↓
3. Se crea sesión (sin validación de rol)
   ↓
4. Usuario redirigido a 'lista_hospitales'
   ↓
5. En templates/vistas, se accede a:
   - user.is_superuser (Django Auth)
   - user.is_staff (Django Auth)
   - user.perfil.rol (PerfilUsuario)
   - user.perfil.institucion (PerfilUsuario)
```

### 4.3 Asignación de Rol

**IMPORTANTE:** El rol NO se puede cambiar en registro ni en perfil de usuario normal.

| Método | Proceso | Quién puede |
|--------|---------|-----------|
| **Auto-creación** | Signal en registro | Sistema (default: 'visor') |
| **Admin Django** | [usuarios/admin.py](usuarios/admin.py#L14-20) - PerfilUsuarioAdmin | Solo superuser |
| **Form editar** | [usuarios/forms.py](usuarios/forms.py#L89) - EditarPerfilForm | El campo 'rol' está en Meta.fields |
| **Template editar** | [templates/usuarios/editar_perfil.html](templates/usuarios/editar_perfil.html#L56-59) | Campo render-eable |

---

## 5. PERMISOS Y ACCIONES POR ROL

### MATRIZ DE PERMISOSCOMPLETAMENTE

| Acción | `visor` | `evaluador` | `admin` | `superuser/staff` |
|--------|---------|------------|--------|-------------------|
| Ver lista hospitales | ✅ | ✅ | ✅ | ✅ |
| Ver detalle hospital | ✅ | ✅ | ✅ | ✅ |
| Ver evaluación (lectura) | ✅ | ✅ | ✅ | ✅ |
| Crear evaluación | ❌ | ✅ | ✅ | ✅ |
| Editar evaluación | ❌ | ✅ | ✅ | ✅ |
| Cargar protocolo | ❌ | ❌ | ✅ | ✅ |
| Editar protocolo | ❌ | ✅ | ✅ | ✅ |
| Acceso comparación regional | ❌ | ✅ | ✅ | ✅ |
| Dashboard ejecutivo | ❌ | ❌ | ✅ | ✅ |
| Gestionar usuarios (admin) | ❌ | ❌ | ❌ | ✅ |

---

## 6. RESTRICCIÓN DE HOSPITAL

### Contexto
El decorador `require_hospital_access` asegura que usuarios (no-admin) SOLO vean/modifiquen su hospital asignado.

### Validación en Decorador
- **Ubicación:** [hospitales/decorators.py](hospitales/decorators.py#L41-55)
- **Líneas:** 41-55
- **Lógica:**
```python
# ADMINS/SUPERUSERS: Acceso total
if request.user.is_superuser or request.user.is_staff:
    return view_func(request, *args, **kwargs)

# OTROS: Validar hospital asignado
if not request.user.perfil.institucion:
    return HttpResponseForbidden("No tienes un hospital asignado...")

# Verificar que coincida
if request.user.perfil.institucion.id != hospital_id:
    return HttpResponseForbidden(
        f"Solo puedes acceder a: {request.user.perfil.institucion.nombre}"
    )
```

### Aplicación en Views
- **lista_hospitales()** [línea 70]: Filtra solo el hospital del usuario si lo tiene asignado
- **detalle_hospital()** [decorador]: Usa `@require_hospital_access`
- **evaluar_estandar()** [decorador]: Usa `@require_hospital_access`

---

## 7. FORMULARIO DE EDICIÓN DE PERFIL

### Ubicación
- **Archivo:** [usuarios/forms.py](usuarios/forms.py#L79-98)
- **Líneas:** 79-98

### Campos Editables
```python
class EditarPerfilForm(forms.ModelForm):
    class Meta:
        model = PerfilUsuario
        fields = ('telefono', 'institucion', 'rol')  # ⚠️ 'rol' está en fields
        widgets = {
            'telefono': forms.TextInput(...),
            'institucion': forms.TextInput(...),  # Nota: TextInput, no ModelChoiceField
        }
```

**NOTA IMPORTANTE:** El formulario PERMITE editar 'rol', pero podría ser un riesgo de seguridad. Considerar remover o reestringir solo a admin.

---

## 8. ADMINISTRACIÓN DJANGO

### Ubicación
- **Archivo:** [usuarios/admin.py](usuarios/admin.py)
- **Líneas:** 1-20

### Configuración
```python
@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'rol', 'telefono', 'institucion')  # Muestra rol en listado
    list_filter = ('rol',)                                        # Permite filtrar por rol
    search_fields = ('usuario__username', 'usuario__email', 'telefono', 'institucion')
```

### Acceso Completo
- Solo superusers/staff pueden acceder
- Pueden cambiar rol desde admin
- Visible en el listado y filtrable

---

## 9. RESUMEN DE UBICACIONES CLAVE

### Definición y Creación
| Componente | Archivo | Líneas |
|-----------|---------|--------|
| Definición Modelo | `usuarios/models.py` | 6-31 |
| Signal auto-creación | `usuarios/models.py` | 23-31 |
| Formulario Registro | `usuarios/forms.py` | 6-75 |
| Formulario Edición | `usuarios/forms.py` | 79-98 |

### Validación en Vistas
| Componente | Archivo | Líneas |
|-----------|---------|--------|
| Decorador admin_only | `hospitales/views.py` | 48-62 |
| Restricción visor eval | `hospitales/views.py` | 160-165 |
| Comparación regional | `hospitales/views.py` | 735-743 |
| Cargar protocolo | `hospitales/views.py` | 1065-1072 |

### Decoradores de Acceso
| Componente | Archivo | Líneas |
|-----------|---------|--------|
| require_hospital_access | `hospitales/decorators.py` | 8-59 |
| require_hospital_access_optional | `hospitales/decorators.py` | 62-90 |

### Templates con Validación
| Componente | Archivo | Líneas |
|-----------|---------|--------|
| Modo visor | `templates/hospitales/evaluar.html` | 276 |
| Controles deshabilitados | `templates/hospitales/evaluar.html` | 355-396 |
| Botones acción | `templates/hospitales/lista_hospitales.html` | 357-413 |
| Perfil display | `templates/usuarios/perfil.html` | 27 |

### Administración
| Componente | Archivo | Líneas |
|-----------|---------|--------|
| Admin PerfilUsuario | `usuarios/admin.py` | 14-20 |

---

## 10. NOTAS IMPORTANTES

### ⚠️ RIESGOS DE SEGURIDAD

1. **Edición del rol en formulario de usuario**
   - El campo `rol` está en `EditarPerfilForm.Meta.fields`
   - Un usuario podría teóricamente elevarse a sí mismo a 'admin'
   - **RECOMENDACIÓN:** Remover 'rol' de `fields` en `EditarPerfilForm`

2. **Falta de validación en cargar_protocolo**
   - Aunque restringe a ['admin', 'evaluador'], la lógica es simple
   - **RECOMENDACIÓN:** Usar decorador `@admin_only` más robusto

3. **Acceso a hospital**
   - El filtro en `lista_hospitales` puede ocultar hospitales
   - La validación en decoradores es correcta pero depende de `perfil.institucion`
   - **RECOMENDACIÓN:** Validar que `perfil` existe siempre

### ✅ FORTALEZAS

1. **Signals robustos** - Auto-creación de perfil garantizada
2. **Decoradores reutilizables** - `require_hospital_access` bien documentado
3. **Admin integrado** - Gestión fácil en Django admin
4. **Validación multi-nivel** - Vistas, decoradores y templates

### 📝 CAMPOS DE EXTENSIÓN

1. Permisos específicos (permissions model Django)
2. Roles dinámicos (sistema de grupos)
3. Auditoría de cambios de rol (via signals)
4. Notificaciones al cambiar rol

---

**Generado:** 26/03/2026 | **Modelo:** PerfilUsuario v1.0
