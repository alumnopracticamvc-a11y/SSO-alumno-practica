# 🔧 GUÍA PRÁCTICA - PerfilUsuario: Consultas y Ejemplos

## 1. CONSULTAS ORM ÚTILES

### 1.1 Obtener Usuarios por Rol

```python
# En Django shell o vistas:

# Todos los administradores
from usuarios.models import PerfilUsuario
admins = PerfilUsuario.objects.filter(rol='admin')

# Todos los evaluadores
evaluadores = PerfilUsuario.objects.filter(rol='evaluador')

# Todos los visores (default)
visores = PerfilUsuario.objects.filter(rol='visor')

# Contar por rol
print(f"Total admins: {PerfilUsuario.objects.filter(rol='admin').count()}")
print(f"Total evaluadores: {PerfilUsuario.objects.filter(rol='evaluador').count()}")
print(f"Total visores: {PerfilUsuario.objects.filter(rol='visor').count()}")
```

### 1.2 Obtener Usuarios con Rol + Institución

```python
# Evaluadores de un hospital específico
hospital_id = 1
evaluadores_hospital = PerfilUsuario.objects.filter(
    rol='evaluador',
    institucion_id=hospital_id
)

# Usuarios SIN hospital asignado (potencial problema)
sin_hospital = PerfilUsuario.objects.filter(institucion__isnull=True)

# Usuarios de un hospital específico
hospital_usuarios = PerfilUsuario.objects.filter(
    institucion__id=hospital_id
).values('usuario__username', 'rol', 'telefono')
```

### 1.3 Validaciones de Rol en Vistas

```python
# Verificar si usuario es admin
if request.user.perfil.rol == 'admin' or request.user.is_superuser:
    # Allow action

# Verificar si usuario NO es visor
if request.user.perfil.rol != 'visor':
    # Puede evaluar

# Verificar si es admin O evaluador
allowed_roles = ['admin', 'evaluador']
if request.user.perfil.rol in allowed_roles:
    # Allow

# Verificar acceso a hospital
if (request.user.is_superuser or 
    request.user.perfil.institucion.id == hospital_id):
    # Allow
```

### 1.4 Cambiar Rol de Usuario (SOLO Admin)

```python
# Cambiar a evaluador
from django.contrib.auth.models import User

usuario = User.objects.get(username='juan')
usuario.perfil.rol = 'evaluador'
usuario.perfil.save()

# Cambiar a admin
usuario.perfil.rol = 'admin'
usuario.perfil.save()

# Resetear a visor (default)
usuario.perfil.rol = 'visor'
usuario.perfil.save()
```

### 1.5 Queries SQL Equivalentes

```sql
-- Todos los evaluadores de un hospital
SELECT 
    u.username, 
    u.email,
    p.rol,
    h.nombre as hospital
FROM auth_user u
JOIN usuarios_perfilusuario p ON u.id = p.usuario_id
JOIN hospitales_hospital h ON p.institucion_id = h.id
WHERE p.rol = 'evaluador' AND h.id = 1;

-- Contar usuarios por rol
SELECT 
    p.rol, 
    COUNT(*) as cantidad
FROM usuarios_perfilusuario p
GROUP BY p.rol;

-- Usuarios sin hospital asignado
SELECT 
    u.username,
    p.rol,
    p.institucion_id
FROM auth_user u
JOIN usuarios_perfilusuario p ON u.id = p.usuario_id
WHERE p.institucion_id IS NULL;

-- Detalles completos de perfiles
SELECT 
    u.id,
    u.username,
    u.email,
    u.is_staff,
    u.is_superuser,
    p.rol,
    p.telefono,
    p.institucion_id,
    h.nombre as hospital
FROM auth_user u
JOIN usuarios_perfilusuario p ON u.id = p.usuario_id
LEFT JOIN hospitales_hospital h ON p.institucion_id = h.id
ORDER BY p.rol;
```

---

## 2. VALIDACIONES EN TEMPLATES

### 2.1 Mostrar/Ocultar según Rol

```html
<!-- Solo para administradores -->
{% if user.perfil.rol == 'admin' or user.is_superuser %}
    <a href="{% url 'dashboard' %}" class="btn btn-danger">Dashboard Ejecutivo</a>
{% endif %}

<!-- Para evaluadores y administradores (No visor) -->
{% if user.perfil.rol in 'admin,evaluador' %}
    <button class="btn btn-primary">Crear Evaluación</button>
{% endif %}

<!-- Solo para visor (lectura) -->
{% if user.perfil.rol == 'visor' %}
    <div class="alert alert-info">Solo puedes ver, no editar.</div>
{% endif %}

<!-- Para anyone que NO sea visor -->
{% if user.perfil.rol != 'visor' %}
    <form method="post" enctype="multipart/form-data">
        <!-- Controles de evaluación -->
    </form>
{% endif %}

<!-- Deshabilitar inputs para visores -->
<input type="text" name="campo" 
    {% if user.perfil.rol == 'visor' %}disabled title="Solo lectura"{% endif %}>

<!-- Mostrar rol actual -->
<p>Tu rol: <strong>{{ user.perfil.get_rol_display }}</strong></p>
{# Resultado: "Tu rol: Administrador" #}
```

### 2.2 Crear Snippets Reutilizables

```html
<!-- templates/includes/permission_check.html -->

{% if perms_to_check == 'edit' %}
    {% if user.perfil.rol != 'visor' %}
        <!-- Edit form elements -->
    {% else %}
        <p class="alert alert-warning">No tienes permisos de edición.</p>
    {% endif %}
{% elif perms_to_check == 'admin' %}
    {% if user.perfil.rol == 'admin' or user.is_superuser %}
        <!-- Admin elements -->
    {% endif %}
{% elif perms_to_check == 'view' %}
    <!-- Everyone can view -->
{% endif %}

<!-- Uso: -->
{% include 'includes/permission_check.html' with perms_to_check='edit' %}
```

---

## 3. DECORADORES PERSONALIZADOS

### 3.1 Decorador para verificar múltiples roles

```python
# Agregar a hospitales/decorators.py

from functools import wraps
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required

def require_role(*allowed_roles):
    """
    Decorador para requerir uno de los roles especificados.
    
    Uso:
        @require_role('admin', 'evaluador')
        def mi_vista(request):
            ...
    """
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):
            # Admins y superusers siempre pasan
            if request.user.is_superuser or request.user.is_staff:
                return view_func(request, *args, **kwargs)
            
            # Verificar si tiene perfil
            if not hasattr(request.user, 'perfil'):
                return HttpResponseForbidden(
                    '<h1>Error: No tienes perfil asignado</h1>'
                )
            
            # Verificar rol
            if request.user.perfil.rol not in allowed_roles:
                return HttpResponseForbidden(
                    f'<h1>Acceso Denegado</h1>'
                    f'<p>Requiere uno de estos roles: {", ".join(allowed_roles)}</p>'
                    f'<p>Tu rol: {request.user.perfil.get_rol_display()}</p>'
                )
            
            return view_func(request, *args, **kwargs)
        return wrapped_view
    return decorator

# Uso en vistas:
@require_role('admin', 'evaluador')
def cargar_protocolo(request, hospital_id):
    # Solo admin o evaluador
    pass

@require_role('admin')
def dashboard_admin(request):
    # Solo admin
    pass
```

### 3.2 Context Processor para Templates

```python
# Crear nuevo archivo: usuarios/context_processors.py

from usuarios.models import PerfilUsuario

def perfil_context(request):
    """
    Agrega información del perfil a todos los templates.
    """
    context = {
        'can_edit': False,
        'can_evaluate': False,
        'can_admin': False,
    }
    
    if request.user.is_authenticated:
        if hasattr(request.user, 'perfil'):
            rol = request.user.perfil.rol
            
            context['can_edit'] = rol != 'visor'
            context['can_evaluate'] = rol in ['admin', 'evaluador']
            context['can_admin'] = rol == 'admin' or request.user.is_superuser
            context['user_rol'] = rol
            context['hospital'] = request.user.perfil.institucion
    
    return context

# Agregar a settings.py:
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'usuarios.context_processors.perfil_context',  # AGREGAR ESTA LÍNEA
            ],
        },
    },
]

# Uso en templates:
{% if can_admin %}
    <a href="{% url 'dashboard' %}">Dashboard</a>
{% endif %}

{% if can_evaluate %}
    <button>Evaluar</button>
{% endif %}
```

---

## 4. MIGRACIONES Y CAMBIOS DE DATOS

### 4.1 Migración para cambiar roles masivamente

```python
# python manage.py makemigrations --empty usuarios --name "upgrade_roles"
# Editar: usuarios/migrations/000X_upgrade_roles.py

from django.db import migrations

def upgrade_visores_to_evaluadores(apps, schema_editor):
    """Upgrade all visores with a hospital assigned to evaluadores"""
    PerfilUsuario = apps.get_model('usuarios', 'PerfilUsuario')
    
    # Contar antes
    visores_con_hospital = PerfilUsuario.objects.filter(
        rol='visor',
        institucion__isnull=False
    ).count()
    print(f"Upgrading {visores_con_hospital} visores to evaluadores...")
    
    # Actualizar
    PerfilUsuario.objects.filter(
        rol='visor',
        institucion__isnull=False
    ).update(rol='evaluador')

def reverse_migration(apps, schema_editor):
    """Revert the upgrade"""
    PerfilUsuario = apps.get_model('usuarios', 'PerfilUsuario')
    PerfilUsuario.objects.filter(
        rol='evaluador',
        institucion__isnull=False
    ).update(rol='visor')

class Migration(migrations.Migration):
    dependencies = [
        ('usuarios', '000X_previous_migration'),
    ]

    operations = [
        migrations.RunPython(
            upgrade_visores_to_evaluadores,
            reverse_migration
        ),
    ]
```

### 4.2 Script de gestión de roles

```python
# management/commands/manage_roles.py

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from usuarios.models import PerfilUsuario

class Command(BaseCommand):
    help = 'Manage user roles'

    def add_arguments(self, parser):
        parser.add_argument('action', type=str, choices=['list', 'upgrade', 'downgrade', 'set'])
        parser.add_argument('--username', type=str, help='Username to modify')
        parser.add_argument('--role', type=str, choices=['admin', 'evaluador', 'visor'], help='Target role')

    def handle(self, *args, **options):
        action = options['action']
        
        if action == 'list':
            self.list_roles()
        elif action == 'upgrade':
            self.upgrade_roles()
        elif action == 'downgrade':
            self.downgrade_roles()
        elif action == 'set':
            if not options['username'] or not options['role']:
                raise CommandError('--username and --role required for "set" action')
            self.set_role(options['username'], options['role'])

    def list_roles(self):
        """List all users and their roles"""
        perfiles = PerfilUsuario.objects.select_related('usuario', 'institucion')
        
        for perfil in perfiles:
            hospital = perfil.institucion.nombre if perfil.institucion else 'N/A'
            print(f"{perfil.usuario.username}: {perfil.get_rol_display()} ({hospital})")

    def upgrade_roles(self):
        """Upgrade visores to evaluadores if they have a hospital"""
        count = PerfilUsuario.objects.filter(
            rol='visor',
            institucion__isnull=False
        ).update(rol='evaluador')
        
        self.stdout.write(f"✅ Upgraded {count} users to evaluador")

    def downgrade_roles(self):
        """Downgrade all evaluadores to visor"""
        count = PerfilUsuario.objects.filter(
            rol='evaluador'
        ).update(rol='visor')
        
        self.stdout.write(f"✅ Downgraded {count} users to visor")

    def set_role(self, username, role):
        """Set specific user to a role"""
        try:
            usuario = User.objects.get(username=username)
            usuario.perfil.rol = role
            usuario.perfil.save()
            self.stdout.write(f"✅ {username} set to {role}")
        except User.DoesNotExist:
            raise CommandError(f"Usuario {username} not found")

# Uso:
# python manage.py manage_roles list
# python manage.py manage_roles upgrade
# python manage.py manage_roles set --username juan --role admin
```

---

## 5. AUDITORÍA Y LOGS

### 5.1 Registrar cambios de rol

```python
# Agregar a usuarios/models.py

from django.db.models.signals import pre_save
from django.dispatch import receiver
from hospitales.models import AuditLog

@receiver(pre_save, sender=PerfilUsuario)
def log_rol_change(sender, instance, **kwargs):
    """Register role changes in AuditLog"""
    if instance.pk:
        try:
            old_instance = PerfilUsuario.objects.get(pk=instance.pk)
            if old_instance.rol != instance.rol:
                # Log the change
                AuditLog.objects.create(
                    usuario=instance.usuario,
                    accion=f"Cambio de rol: {old_instance.rol} → {instance.rol}",
                    tabla='usuarios_perfilusuario',
                    valor_anterior=old_instance.rol,
                    valor_nuevo=instance.rol,
                )
        except PerfilUsuario.DoesNotExist:
            pass
```

### 5.2 Vista de auditoría

```python
# Agregar a hospitales/views.py

@admin_only
@login_required
def audit_roles(request):
    """Ver log de cambios de roles"""
    from hospitales.models import AuditLog
    
    logs = AuditLog.objects.filter(
        tabla='usuarios_perfilusuario',
        accion__icontains='Cambio de rol'
    ).select_related('usuario').order_by('-fecha')[:100]
    
    return render(request, 'admin/audit_roles.html', {
        'logs': logs,
    })
```

---

## 6. NUEVOS CAMPOS POSIBLES

### 6.1 Extender PerfilUsuario con campos útiles

```python
# Migración para actualizar modelo

class Migration(migrations.Migration):
    dependencies = [
        ('usuarios', '000X_previous'),
    ]
    
    operations = [
        migrations.AddField(
            model_name='perfilusuario',
            name='activo',
            field=models.BooleanField(default=True),
        ),
        migrations.AddField(
            model_name='perfilusuario',
            name='ultimo_acceso',
            field=models.DateTimeField(null=True, blank=True),
        ),
        migrations.AddField(
            model_name='perfilusuario',
            name='rol_desde',
            field=models.DateTimeField(auto_now_add=True, null=True),
        ),
    ]

# Usar en modelo:
class PerfilUsuario(models.Model):
    ROL_CHOICES = [...]
    
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    rol = models.CharField(max_length=20, choices=ROL_CHOICES, default='visor')
    institucion = models.ForeignKey('hospitales.Hospital', ...)
    telefono = models.CharField(max_length=20, blank=True)
    
    # Nuevos campos
    activo = models.BooleanField(default=True)
    ultimo_acceso = models.DateTimeField(null=True, blank=True)
    rol_desde = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.usuario.username} - {self.get_rol_display()}"
```

---

## 7. TESTING

### 7.1 Tests para validación de rol

```python
# usuarios/tests.py

from django.test import TestCase, Client
from django.contrib.auth.models import User
from usuarios.models import PerfilUsuario
from hospitales.models import Hospital

class PerfilUsuarioTests(TestCase):
    def setUp(self):
        self.hospital = Hospital.objects.create(nombre="Hospital Test")
        self.admin_user = User.objects.create_user(
            username='admin',
            password='test123'
        )
        self.admin_user.perfil.rol = 'admin'
        self.admin_user.perfil.institucion = self.hospital
        self.admin_user.perfil.save()
        
        self.visor_user = User.objects.create_user(
            username='visor',
            password='test123'
        )
        self.visor_user.perfil.rol = 'visor'
        self.visor_user.perfil.institucion = self.hospital
        self.visor_user.perfil.save()
        
        self.client = Client()

    def test_admin_access_dashboard(self):
        """Admin debe acceder a dashboard"""
        self.client.login(username='admin', password='test123')
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 200)

    def test_visor_denied_dashboard(self):
        """Visor debe ser denegado en dashboard"""
        self.client.login(username='visor', password='test123')
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 403)

    def test_visor_cannot_evaluate(self):
        """Visor no puede evaluar estándares"""
        self.client.login(username='visor', password='test123')
        response = self.client.get('/hospital/1/evaluar/1/')
        # Debe ser redirigido o retornar 403/302
        self.assertIn(response.status_code, [302, 403])

    def test_profile_auto_creation(self):
        """Perfil se debe crear automáticamente"""
        new_user = User.objects.create_user(
            username='newuser',
            password='test123'
        )
        self.assertTrue(hasattr(new_user, 'perfil'))
        self.assertEqual(new_user.perfil.rol, 'visor')
```

---

**Referencia:** 26/03/2026 | Guía Práctica - PerfilUsuario
