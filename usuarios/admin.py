from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from .models import PerfilUsuario, RUTEspecial


@admin.register(RUTEspecial)
class RUTEspecialAdmin(admin.ModelAdmin):
    """
    Administración de los 4 RUTs especiales con acceso a TODOS los hospitales.
    
    Estructura:
    - 1 Admin: 21.455.737-1 (control total del sistema)
    - 3 Evaluadores: acceso a todos hospitales y facultad de evaluar
    """
    list_display = ('rut_formatted', 'nombre', 'rol_badge', 'estado_badge', 'creado_en')
    list_filter = ('activo', 'rol', 'creado_en')
    search_fields = ('rut', 'nombre', 'descripcion')
    fieldsets = (
        ('🔑 RUT del Administrador', {
            'fields': ('rut', 'nombre'),
            'description': 'Estos son máximo 4 RUTs con acceso TOTAL a todos los hospitales'
        }),
        ('👤 Rol en el Sistema', {
            'fields': ('rol',),
            'description': '• Admin (21.455.737-1): Control total del sistema\n• Evaluadores (3): Acceso a todos hospitales y facultad de evaluar'
        }),
        ('📝 Detalles', {
            'fields': ('descripcion', 'activo'),
        }),
        ('🔒 Auditoría', {
            'fields': ('creado_en', 'actualizado_en'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('creado_en', 'actualizado_en')
    actions = ('activar_rut', 'desactivar_rut', 'asignar_rol_evaluador', 'asignar_rol_admin')
    
    def rut_formatted(self, obj):
        """Mostrar RUT formateado"""
        es_admin = obj.rut == '21.455.737-1'
        if es_admin:
            return format_html('<strong style="color: #c0392b;">👑 {}</strong>', obj.rut)
        return format_html('<strong>{}</strong>', obj.rut)
    rut_formatted.short_description = '📛 RUT'
    
    def rol_badge(self, obj):
        """Badge con rol"""
        if obj.rol == 'admin':
            return format_html('<span style="background: #c0392b; color: white; padding: 3px 10px; border-radius: 3px;">👑 Admin</span>')
        return format_html('<span style="background: #3498db; color: white; padding: 3px 10px; border-radius: 3px;">📊 Evaluador</span>')
    rol_badge.short_description = '👤 Rol'
    
    def estado_badge(self, obj):
        """Badge verde/rojo según estado"""
        if obj.activo:
            return format_html('<span style="color: green;">✓ Activo</span>')
        return format_html('<span style="color: red;">✗ Inactivo</span>')
    estado_badge.short_description = '🔄 Estado'
    
    def activar_rut(self, request, queryset):
        """Activar RUTs seleccionados"""
        updated = queryset.update(activo=True)
        self.message_user(request, f"✅ {updated} RUT(s) activado(s)")
    activar_rut.short_description = "✅ Activar RUT(s)"
    
    def desactivar_rut(self, request, queryset):
        """Desactivar RUTs seleccionados"""
        updated = queryset.update(activo=False)
        self.message_user(request, f"❌ {updated} RUT(s) desactivado(s)")
    desactivar_rut.short_description = "❌ Desactivar RUT(s)"
    
    def asignar_rol_evaluador(self, request, queryset):
        """Cambiar rol a Evaluador"""
        updated = queryset.update(rol='evaluador')
        self.message_user(request, f"✅ {updated} RUT(s) asignado(s) como Evaluador(es)")
    asignar_rol_evaluador.short_description = "📊 Cambiar a: Evaluador"
    
    def asignar_rol_admin(self, request, queryset):
        """Cambiar rol a Admin"""
        updated = queryset.update(rol='admin')
        self.message_user(request, f"⚠️ {updated} RUT(s) asignado(s) como Admin (máx 1)")
    asignar_rol_admin.short_description = "👑 Cambiar a: Admin"


class PerfilUsuarioInline(admin.StackedInline):
    model = PerfilUsuario
    can_delete = False
    verbose_name_plural = 'Perfil del Usuario'
    fields = ('rut', 'rol', 'institucion', 'telefono', 'acceso_total_field')
    raw_id_fields = ('institucion',)
    readonly_fields = ('acceso_total_field',)
    ordering = ('-id',)
    
    def acceso_total_field(self, obj):
        """Mostrar si tiene acceso total"""
        if obj.tiene_acceso_total():
            return format_html('<span style="background: #27ae60; color: white; padding: 5px; border-radius: 3px;">✓ ACCESO A TODOS LOS HOSPITALES</span>')
        elif obj.institucion:
            return format_html('<span style="background: #e74c3c; color: white; padding: 5px; border-radius: 3px;">Solo: {}</span>', obj.institucion.nombre)
        return format_html('<span style="color: #95a5a6;">Sin asignación</span>')
    acceso_total_field.short_description = '🔐 Tipo de Acceso'


class CustomUserAdmin(UserAdmin):
    inlines = (PerfilUsuarioInline,)

# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    """
    Administración de Perfiles de Usuarios
    Permite asignar hospital, rol, RUT y otros datos personales
    """
    list_display = ('usuario', 'rut', 'rol', 'institucion_o_total', 'usuario_activo', 'creado_en')
    list_filter = ('rol', 'institucion', 'usuario__is_staff', 'usuario__is_active', 'creado_en')
    search_fields = ('usuario__username', 'usuario__email', 'usuario__first_name', 'usuario__last_name', 'rut', 'telefono', 'institucion__nombre')
    
    fieldsets = (
        ('Información del Usuario', {
            'fields': ('usuario', 'rut'),
            'description': '👤 Usuario vinculado a este perfil'
        }),
        ('Asignación de Hospital', {
            'fields': ('institucion', 'acceso_tipo'),
            'description': '🏥 Si el usuario tiene RUT especial, tendrá acceso a TODOS. Si no, solo a su hospital.',
            'classes': ('wide',)
        }),
        ('Rol y Permisos', {
            'fields': ('rol',),
            'description': 'Define el nivel de acceso: Admin (control total), Evaluador (crear evaluaciones), Encargado (solo visualización)'
        }),
        ('Contacto', {
            'fields': ('telefono',),
            'classes': ('collapse',)
        }),
        ('Auditoría', {
            'fields': ('creado_en', 'actualizado_en'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ('asignar_hospital_pichilemu', 'asignar_hospital_regional', 'asignar_rol_evaluador', 'asignar_rol_encargado')
    readonly_fields = ('usuario', 'creado_en', 'actualizado_en', 'acceso_tipo')
    raw_id_fields = ('institucion',)
    
    def institucion_o_total(self, obj):
        """Mostrar institución o 'TODOS' si tiene acceso total"""
        if obj.tiene_acceso_total():
            return format_html('<span style="background: #27ae60; color: white; padding: 3px 10px; border-radius: 3px;">🏥 TODOS LOS HOSPITALES</span>')
        return obj.institucion or "—"
    institucion_o_total.short_description = '🏥 Hospital/Acceso'
    
    def usuario_activo(self, obj):
        """Mostrar si el usuario está activo"""
        if obj.usuario.is_active:
            return format_html('<span style="color: green;">✓ Activo</span>')
        return format_html('<span style="color: red;">✗ Inactivo</span>')
    usuario_activo.short_description = '🔄 Activo'
    
    def acceso_tipo(self, obj):
        """Campo readonly que indica el tipo de acceso"""
        if obj.tiene_acceso_total():
            return format_html('<strong style="background: #27ae60; color: white; padding: 5px; border-radius: 3px;">🔑 ACCESO TOTAL (RUT Especial)</strong>')
        elif obj.institucion:
            return format_html('Limitado: <strong>{}</strong>', obj.institucion.nombre)
        return "Sin asignación"
    acceso_tipo.short_description = '🔐 Tipo de Acceso'
    
    def asignar_hospital_pichilemu(self, request, queryset):
        """Asignar Hospital de Pichilemu a usuarios seleccionados"""
        from hospitales.models import Hospital
        try:
            hospital = Hospital.objects.get(nombre__icontains='pichilemu')
            updated = queryset.update(institucion=hospital)
            self.message_user(request, f"✅ {updated} perfil(es) asignado(s) a {hospital.nombre}")
        except Hospital.DoesNotExist:
            self.message_user(request, "❌ Hospital de Pichilemu no encontrado", level=admin.messages.ERROR)
        except Hospital.MultipleObjectsReturned:
            self.message_user(request, "⚠️ Múltiples hospitales con 'pichilemu' encontrados", level=admin.messages.WARNING)
    asignar_hospital_pichilemu.short_description = "🏥 Asignar Hospital: Pichilemu"
    
    def asignar_hospital_regional(self, request, queryset):
        """Asignar Hospital Regional a usuarios seleccionados"""
        from hospitales.models import Hospital
        try:
            hospital = Hospital.objects.get(nombre__icontains='regional')
            updated = queryset.update(institucion=hospital)
            self.message_user(request, f"✅ {updated} perfil(es) asignado(s) a {hospital.nombre}")
        except Hospital.DoesNotExist:
            self.message_user(request, "❌ Hospital Regional no encontrado", level=admin.messages.ERROR)
        except Hospital.MultipleObjectsReturned:
            self.message_user(request, "⚠️ Múltiples hospitales encontrados", level=admin.messages.WARNING)
    asignar_hospital_regional.short_description = "🏥 Asignar Hospital: Regional"
    
    def asignar_rol_evaluador(self, request, queryset):
        """Cambiar rol a Evaluador"""
        updated = queryset.update(rol='evaluador')
        self.message_user(request, f"✅ Rol cambiado a Evaluador para {updated} perfil(es)")
    asignar_rol_evaluador.short_description = "👤 Cambiar Rol: Evaluador"
    
    def asignar_rol_encargado(self, request, queryset):
        """Cambiar rol a Encargado"""
        updated = queryset.update(rol='encargado')
        self.message_user(request, f"✅ Rol cambiado a Encargado para {updated} perfil(es)")
    asignar_rol_encargado.short_description = "👤 Cambiar Rol: Encargado"
    def get_queryset(self, request):
        """Optimizar queryset con select_related"""
        qs = super().get_queryset(request)
        return qs.select_related('usuario', 'institucion')
