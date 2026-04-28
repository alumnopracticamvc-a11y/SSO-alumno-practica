# 📊 MAPA VISUAL - PerfilUsuario

## DIAGRAMA DE FLUJO DE ROLES

```
                            LOGIN
                              ↓
                    Django Authentication
                              ↓
                    ┌─────────────────┐
                    │  Es Superuser?  │
                    │  ¿Es Staff?     │
                    └────────┬────────┘
                      SÍ → ✅ ADMIN completo
                      NO ↓
                    ┌─────────────────┐
                    │ Tiene perfil?   │
                    └────────┬────────┘
                      NO → ❌ Error (raro)
                      SÍ ↓
                    ┌─────────────────┐
                    │  Rol = ?        │
                    └────────┬────────┘
                             │
            ┌────────────────┼────────────────┐
            ↓                ↓                ↓
        'admin'         'evaluador'      'visor'
        ✅ Lectura      ✅ Lectura       ✅ Lectura
        ✅ Evaluar      ✅ Evaluar       ❌ Evaluar
        ✅ Editar Prot  ✅ Editar Prot   ❌ Editar Prot
        ✅ Cargar Prot  ❌ Cargar Prot   ❌ Cargar Prot
        ✅ Dashboard    ❌ Dashboard     ❌ Dashboard
        ✅ Comp. Reg.   ✅ Comp. Reg.    ❌ Comp. Reg.
```

## TABLA RÁPIDA DE RESTRICCIONES

### Por Acción

| Acción | Código | Ubicación | Validación |
|--------|--------|-----------|-----------|
| **Ver hospital** | `@require_hospital_access` | decorators.py:8 | institutcion match |
| **Evaluar** | `rol != 'visor'` | views.py:161 | redirige si visor |
| **Cargar protocolo** | `rol in ['admin','evaluador']` | views.py:736 | 403 si visor |
| **Comparación regional** | `rol in ['admin','evaluador']` | views.py:736 | 403 si visor |
| **Dashboard** | `@admin_only` | views.py:48 | solo admin/superuser |

### Por Template

| Template | Restricción | Línea | Efecto |
|----------|-----------|------|--------|
| evaluar.html | `rol == 'visor'` | 276 | Alerta "Solo lectura" |
| evaluar.html | `disabled` si visor | 367,371,375,391,396 | Controles deshabilitados |
| lista_hospitales.html | `rol in 'admin,evaluador'` | 357 | Botón "Evaluar" oculto |
| lista_hospitales.html | `rol == 'admin'` | 364 | Botón "Cargar protocolo" oculto |
| perfil.html | Display | 27 | Muestra `get_rol_display()` |

## PUNTOS DE VALIDACIÓN CRÍTICOS

```
┌─────────────────────────────────────────────────────┐
│              PUNTOS DE CONTROL DE ROL                │
├─────────────────────────────────────────────────────┤
│                                                     │
│  1. DECORADOR @admin_only                           │
│     ↳ Ubicación: hospitales/views.py:48-62         │
│     ↳ Verifica: is_superuser | is_staff| rol='admin'
│     ↳ Usado en: dashboard()                         │
│     ↳ Efecto: 403 Forbidden                         │
│                                                     │
│  2. DECORADOR @require_hospital_access              │
│     ↳ Ubicación: hospitales/decorators.py:8-59     │
│     ↳ Verifica: is_superuser | institucion match   │
│     ↳ Usado en: detalle_hospital(), evaluar_*()    │
│     ↳ Efecto: 403 Forbidden                         │
│                                                     │
│  3. VALIDACIÓN SIMPLE EN VISTA                      │
│     ↳ if request.user.perfil.rol == 'visor':      │
│     ↳ Ubicación: hospitales/views.py:160-165      │
│     ↳ Efecto: redirect + mensaje error              │
│                                                     │
│  4. ARRAY ALLOWED_ROLES                             │
│     ↳ allowed_roles = ['admin', 'evaluador']       │
│     ↳ Ubicaciones: views.py:735, 1065               │
│     ↳ Efecto: 403 Forbidden si no en lista          │
│                                                     │
│  5. TEMPLATE CONDICIONALES                          │
│     ↳ {% if user.perfil.rol != 'visor' %}          │
│     ↳ Oculta/Deshabilita controles                  │
│     ↳ SOLO UI: No es validación real!               │
│                                                     │
└─────────────────────────────────────────────────────┘
```

## FLUJO DE CREACIÓN DE USUARIO

```
┌──────────────────────────────────────────────────────┐
│          USER REGISTRATION FLOW                      │
├──────────────────────────────────────────────────────┤
│                                                      │
│  1. Form: RegistroUsuarioForm                        │
│     usuarios/forms.py:6-75                          │
│     ↓                                                │
│  2. User.objects.create_user()                       │
│     Django creates in auth_user                      │
│     ↓                                                │
│  3. Signal: post_save on User                        │
│     usuarios/models.py:23-31                        │
│     ↓                                                │
│  4. PerfilUsuario.objects.create()                   │
│     - usuario = User instance                        │
│     - rol = 'visor' (DEFAULT)  ⚠️                   │
│     - institucion = (from form)                      │
│     - telefono = (from form)                         │
│     ↓                                                │
│  5. Redirect to login                                │
│                                                      │
│  ⚠️  IMPORTANTE: Rol NO puede cambiarse en registro  │
│      Solo en admin o via ORM/migration               │
│                                                      │
└──────────────────────────────────────────────────────┘
```

## CAMBIOS DE ROL

```
┌──────────────────────────────────────────────────────┐
│    CÓMO CAMBIAR ROL DE USUARIO                       │
├──────────────────────────────────────────────────────┤
│                                                      │
│  OPCIÓN 1: Django Admin                             │
│  ┌─────────────────────────────────────────────┐   │
│  │ 1. Ir a /admin/usuarios/perfilusuario/       │   │
│  │ 2. Buscar usuario                            │   │
│  │ 3. Editar campo 'rol'                        │   │
│  │ 4. Guardar                                   │   │
│  │ Ubicación: usuarios/admin.py:14-20           │   │
│  └─────────────────────────────────────────────┘   │
│                                                      │
│  OPCIÓN 2: Django Shell                             │
│  ┌─────────────────────────────────────────────┐   │
│  │ python manage.py shell                       │   │
│  │ >>> from usuarios.models import PerfilUsuario
│  │ >>> p = PerfilUsuario.objects.get(...)       │   │
│  │ >>> p.rol = 'admin'                          │   │
│  │ >>> p.save()                                 │   │
│  └─────────────────────────────────────────────┘   │
│                                                      │
│  OPCIÓN 3: Migración Data                           │
│  ┌─────────────────────────────────────────────┐   │
│  │ makemigrations --empty usuarios --name ...  │   │
│  │ RunPython(upgrade_func, reverse_func)       │   │
│  └─────────────────────────────────────────────┘   │
│                                                      │
│  OPCIÓN 4: EditarPerfilForm (⚠️ RIESGOSO)           │
│  ┌─────────────────────────────────────────────┐   │
│  │ Campo 'rol' está en form.Meta.fields         │   │
│  │ Teoricamente un usuario podría elevarse      │   │
│  │ RECOMENDACIÓN: REMOVER DE FORM              │   │
│  │ Ubicación: usuarios/forms.py:79-98          │   │
│  └─────────────────────────────────────────────┘   │
│                                                      │
└──────────────────────────────────────────────────────┘
```

## CAMPOS DEL MODELO

```python
# usuarios/models.py: PerfilUsuario

┌─────────────────────────────────────────────┐
│        CAMPOS DEL MODELO                    │
├──────────┬─────────────────┬─────────────────┤
│ Campo    │ Tipo            │ Notas           │
├──────────┼─────────────────┼─────────────────┤
│ usuario  │ OneToOneField   │ → auth_user     │
│          │                 │ (UNIQUE)        │
├──────────┼─────────────────┼─────────────────┤
│ rol      │ CharField       │ choices,        │
│          │ max=20          │ default='visor' │
├──────────┼─────────────────┼─────────────────┤
│ telefono │ CharField       │ blank=True      │
│          │ max=20          │                 │
├──────────┼─────────────────┼─────────────────┤
│institucion│ForeignKey      │ Hospital        │
│          │ nullable        │ (institucion)   │
└──────────┴─────────────────┴─────────────────┘

ROL_CHOICES = [
    ('admin', 'Administrador'),
    ('evaluador', 'Evaluador'),
    ('visor', 'Visor'),  # default
]
```

## ACCESO A HOSPITAL

```
┌─────────────────────────────────────────────────────┐
│         VALIDACIÓN DE ACCESO A HOSPITAL             │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Decorador: @require_hospital_access                │
│  Ubicación: hospitales/decorators.py:8-59           │
│                                                     │
│  ┌─────────┬─────────────────────────────┐         │
│  │ Tipo    │ Validación                  │         │
│  ├─────────┼─────────────────────────────┤         │
│  │ Superuser/Staff      │ ✅ Acceso total       │
│  ├─────────┼─────────────────────────────┤         │
│  │ Con institucion      │ ✅ Si coincide ID     │
│  ├─────────┼─────────────────────────────┤         │
│  │ Sin institucion      │ ❌ 403 Forbidden      │
│  ├─────────┼─────────────────────────────┤         │
│  │ Institucion diferente│ ❌ 403 Forbidden      │
│  └─────────┴─────────────────────────────┘         │
│                                                     │
│  Mensaje de error si denegado:                      │
│  "Solo puedes acceder a: [nombre hospital]"        │
│                                                     │
└─────────────────────────────────────────────────────┘
```

## CHECKLIST DE SEGURIDAD

```
✅ IMPLEMENTADO CORRECTAMENTE

☑️ Auto-creación de perfil con rol='visor' por defecto
☑️ Decoradores reutilizables (@admin_only, @require_hospital_access)
☑️ Validación multi-nivel (vistas + decoradores + templates)
☑️ Admin integrado para gestión de roles
☑️ Signals para mantener relación 1:1
☑️ Validación de hospital_id en decoradores


⚠️  PROBLEMAS ENCONTRADOS

📌 Edición de 'rol' en EditarPerfilForm
   - Ubicación: usuarios/forms.py:89
   - Riesgo: Usuario podría elevarse a admin
   - Solución: Remover 'rol' de Meta.fields

📌 No hay auditoría de cambios de rol
   - Ubicación: No implementado
   - Riesgo: No se rastrea quién/cuándo cambió el rol
   - Solución: Signal para log en AuditLog

📌 Falta validación de perfil en algunas vistas
   - Ubicación: lista_hospitales() línea 70
   - Riesgo: request.user.perfil podría no existir
   - Solución: if hasattr(request.user, 'perfil')

📌 Template filtering > validación real
   - Ubicación: Múltiples templates
   - Riesgo: JavaScript puede bypassear disabled
   - Solución: Solo confiable porque hay validación backend
```

## BÚSQUEDA RÁPIDA DE CÓDIGO

```
Buscar                        Ubicación               Línea
──────────────────────────────────────────────────────────
ROL_CHOICES                   usuarios/models.py      8-11
PerfilUsuario model           usuarios/models.py      6-31
Signal auto-creación          usuarios/models.py      23-31
admin_only decorator          hospitales/views.py     48-62
evaluar visor check           hospitales/views.py     160-165
comparacion_regional          hospitales/views.py     735-743
cargar_protocolo              hospitales/views.py     1065-1072
require_hospital_access       hospitales/decorators   8-59
evaluar.html visor            templates/..evaluar.html 276
lista_hospitales admin        templates/.../lista_h.. 357-413
perfil.html rol display       templates/.../perfil.h 27
EditarPerfilForm              usuarios/forms.py       79-98
PerfilUsuarioAdmin            usuarios/admin.py       14-20
```

---

**Última actualización:** 26/03/2026 | **Versión:** 1.0
