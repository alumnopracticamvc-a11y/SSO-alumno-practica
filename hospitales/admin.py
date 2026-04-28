from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from django import forms
from django.db import models
import json

from .models import (
    Hospital, Ambito, Estandar, Evaluacion, AuditLog, ElementoMedible, 
    Protocolo, MandatoryStandard, ElementoMedibleProcedimiento,
    Indicador, EvaluacionIndicador
)
from .utils_views import SPECIAL_BOXES, normalize_code

# Form para Estandar (nuevo: dynamic fields para elementos_medibles)
class EstandarForm(forms.ModelForm):
    class Meta:
        model = Estandar
        fields = ['codigo', 'ambito', 'componente', 'descripcion', 'umbral_cumplimiento', 'obligatorio', 'puntos_verificacion', 'elementos_medibles_legacy']
        
    def __init__(self, *args, **kwargs):
        # Primero remover los campos dinámicos si existen (de otra instancia previa)
        for key in list(kwargs.get('initial', {}).keys()):
            if key.startswith('elem_medible_'):
                del kwargs['initial'][key]
        
        super().__init__(*args, **kwargs)
        
        # Ahora generar los campos dinámicos DESPUÉS del super().__init__()
        # Obtener código del estándar
        code = None
        if self.instance and self.instance.pk:
            code = self.instance.codigo
        elif self.data:
            code = self.data.get('codigo')
        elif 'codigo' in self.initial:
            code = self.initial.get('codigo')
        
        boxes = SPECIAL_BOXES.get(normalize_code(code), 1) if code else 1

        # Cargar elementos desde la relación inversa
        est_items = []
        if self.instance.pk:  # Solo si ya existe (tiene ID)
            try:
                elementos_qs = self.instance.elementos_medibles.order_by('orden')
                est_items = [em.texto.strip() for em in elementos_qs]
            except:
                pass

        # Fallback al legacy si no hay nuevos
        if not est_items and self.instance.pk and self.instance.elementos_medibles_legacy:
            est_items = [p.strip() for p in str(self.instance.elementos_medibles_legacy).split('\n') if p.strip()]

        # Generar recuadros dinámicos
        for i in range(boxes):
            name = f'elem_medible_{i}'
            self.fields[name] = forms.CharField(
                required=False,
                widget=forms.Textarea(attrs={'rows': 3}),
                label=f'Elemento Medible {i+1}'
            )
            self.initial[name] = est_items[i] if i < len(est_items) else ''

    def save(self, commit=True):
        instance = super().save(commit=False)

        # Recolectar textos en el orden EXACTO que aparecen en los campos dinámicos
        elems = []
        i = 0
        while f'elem_medible_{i}' in self.cleaned_data:
            text = self.cleaned_data[f'elem_medible_{i}'].strip()
            elems.append(text)  # Agregar incluso si está vacío, para preservar orden
            i += 1

        # Guardar en legacy como respaldo
        instance.elementos_medibles_legacy = '\n'.join([t for t in elems if t])

        if commit:
            instance.save()  # ← IMPORTANTE: guardar primero para que tenga pk

            # Obtener elementos existentes
            existing = {em.orden: em for em in instance.elementos_medibles.all()}
            
            # Ahora procesar cada texto en orden
            for orden, text in enumerate(elems, start=1):
                if not text:
                    # Si el texto está vacío, eliminar si existe
                    if orden in existing:
                        existing[orden].delete()
                elif orden in existing:
                    # Actualizar si existe y el texto cambió
                    em = existing[orden]
                    if em.texto != text:
                        em.texto = text
                        em.save()
                else:
                    # Crear nuevo elemento con orden automático
                    ElementoMedible.objects.create(
                        estandar=instance,
                        orden=orden,
                        texto=text
                    )

            # Eliminar órdenes que ya no se usan (por si eliminó elementos)
            for orden in list(existing.keys()):
                if orden > len(elems) or (orden <= len(elems) and not elems[orden-1]):
                    existing[orden].delete()

        return instance

# Form para Evaluacion (tu código original completo)
class EvaluacionForm(forms.ModelForm):
    class Meta:
        model = Evaluacion
        fields = ['hospital', 'estandar', 'evaluador', 'porcentaje_avanzado', 'estado', 'observaciones', 'evidencias']
        
    def __init__(self, *args, **kwargs):
        # Primero remover los campos dinámicos si existen
        for key in list(kwargs.get('initial', {}).keys()):
            if key.startswith('est_elem_'):
                del kwargs['initial'][key]
        
        super().__init__(*args, **kwargs)
        
        # Ahora generar los campos dinámicos DESPUÉS del super().__init__()
        # Obtener el estándar de la evaluación
        estandar = None
        if self.instance and getattr(self.instance, 'estandar', None):
            estandar = self.instance.estandar
        elif self.data:
            est_val = self.data.get('estandar')
            if est_val:
                try:
                    estandar = Estandar.objects.get(pk=est_val)
                except Exception:
                    estandar = None
        elif 'estandar' in self.initial:
            est_val = self.initial.get('estandar')
            if est_val:
                try:
                    estandar = Estandar.objects.get(pk=est_val)
                except Exception:
                    estandar = None

        boxes = 1
        if estandar:
            boxes = SPECIAL_BOXES.get(normalize_code(estandar.codigo), 1)

        # load existing elementos from instance or estandar
        est_items = []
        if self.instance.pk and self.instance.elementos_medibles:
            try:
                parsed = json.loads(self.instance.elementos_medibles)
            except Exception:
                parsed = None
            if isinstance(parsed, list):
                est_items = [str(x).strip() for x in parsed]
            else:
                parts = re.split(r'[\\r\\n|]+', str(self.instance.elementos_medibles))
                est_items = [p.strip() for p in parts if p.strip()]

        # normalize list
        if len(est_items) < boxes:
            est_items.extend([''] * (boxes - len(est_items)))
        elif len(est_items) > boxes:
            est_items = est_items[:boxes]

        # add dynamic fields est_elem_0..N
        for i in range(boxes):
            name = f'est_elem_{i}'
            self.fields[name] = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows':2}), label=f'Elemento {i+1}')
            self.initial[name] = est_items[i] if i < len(est_items) else ''

    def save(self, commit=True):
        inst = super().save(commit=False)
        # collect est_elem_* fields and serialize
        elems = []
        # from cleaned_data or data
        for k in list(self.cleaned_data.keys()):
            if k.startswith('est_elem_'):
                elems.append(self.cleaned_data.get(k, '').strip())
        if not elems:
            for k in list(self.data.keys()):
                if k.startswith('est_elem_'):
                    elems.append(self.data.get(k, '').strip())
        try:
            inst.elementos_medibles = json.dumps(elems, ensure_ascii=False)
        except Exception:
            inst.elementos_medibles = '\n'.join(elems)
        if commit:
            inst.save()
            self.save_m2m()
        return inst

# Form para ElementoMedible (mantener estándar seleccionado)
class ElementoMedibleForm(forms.ModelForm):
    class Meta:
        model = ElementoMedible
        fields = '__all__'
    
    def __init__(self, *args, **kwargs):
        request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        
        # Si no estamos editando un registro existente (es nuevo)
        if not self.instance.pk and request:
            # Intenta obtener el estándar desde GET (cuando viene de filtro)
            estandar_id = request.GET.get('estandar')
            
            if estandar_id:
                try:
                    estandar = Estandar.objects.get(pk=estandar_id)
                    self.fields['estandar'].initial = estandar
                except Estandar.DoesNotExist:
                    pass

@admin.register(Hospital)
class HospitalAdmin(ImportExportModelAdmin):
    """
    Administración de Hospitales
    Panel central para gestionar todos los hospitales del sistema
    """
    list_display = ('nombre_display', 'comuna', 'nivel_complejidad', 'codigo_deis', 'numero_acreditaciones', 'activo_display', 'usuarios_count')
    list_filter = ('nivel_complejidad', 'activo', 'comuna')
    search_fields = ('nombre', 'comuna', 'codigo_deis')
    ordering = ('nombre',)
    actions = ['activar_hospitales', 'desactivar_hospitales']
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'comuna', 'codigo_deis'),
            'description': '🏥 Datos principales del hospital'
        }),
        ('Complejidad y Acreditación', {
            'fields': ('nivel_complejidad', 'numero_acreditaciones'),
        }),
        ('Dirección', {
            'fields': ('direccion',),
            'classes': ('collapse',)
        }),
        ('Estado', {
            'fields': ('activo',),
            'description': 'Desactiva si el hospital ya no está en funcionamiento'
        }),
    )
    
    readonly_fields = ()
    
    def nombre_display(self, obj):
        """Mostrar nombre con icono"""
        return f"🏥 {obj.nombre}"
    nombre_display.short_description = 'Hospital'
    nombre_display.admin_order_field = 'nombre'
    
    def activo_display(self, obj):
        """Mostrar estado con colores"""
        if obj.activo:
            return '✅ Activo'
        return '❌ Inactivo'
    activo_display.short_description = 'Estado'
    activo_display.admin_order_field = 'activo'
    
    def usuarios_count(self, obj):
        """Mostrar cantidad de usuarios asignados"""
        from usuarios.models import PerfilUsuario
        count = PerfilUsuario.objects.filter(institucion=obj).count()
        return f"👥 {count} usuario(s)"
    usuarios_count.short_description = 'Usuarios Asignados'
    
    def activar_hospitales(self, request, queryset):
        """Acción para activar hospitales seleccionados"""
        updated = queryset.update(activo=True)
        self.message_user(request, f"✅ {updated} hospital(es) activado(s)")
    activar_hospitales.short_description = "✅ Activar Hospitales Seleccionados"
    
    def desactivar_hospitales(self, request, queryset):
        """Acción para desactivar hospitales seleccionados"""
        updated = queryset.update(activo=False)
        self.message_user(request, f"⚠️ {updated} hospital(es) desactivado(s)")
    desactivar_hospitales.short_description = "❌ Desactivar Hospitales Seleccionados"
    
    def get_queryset(self, request):
        """Todos los usuarios ven todos los hospitales"""
        # No filtrar por usuario - mostrar todos los hospitales a todos
        return super().get_queryset(request)

@admin.register(Ambito)
class AmbitoAdmin(admin.ModelAdmin):
    list_display = ('sigla', 'nombre', 'tipo', 'orden')
    list_filter = ('tipo',)
    search_fields = ('nombre', 'sigla')

@admin.register(Estandar)
class EstandarAdmin(ImportExportModelAdmin):
    form = EstandarForm  # Usamos el nuevo form dinámico
    list_display = ('codigo', 'ambito', 'descripcion_corta', 'umbral_cumplimiento', 'obligatorio')
    list_filter = ('ambito', 'obligatorio')
    search_fields = ('codigo', 'descripcion', 'componente')

    def descripcion_corta(self, obj):
        return (obj.descripcion[:80] + "...") if len(obj.descripcion) > 80 else obj.descripcion
    descripcion_corta.short_description = "Característica"

@admin.register(Evaluacion)
class EvaluacionAdmin(ImportExportModelAdmin):
    form = EvaluacionForm
    list_display = ('hospital', 'estandar', 'porcentaje_avanzado', 'estado', 'fecha_evaluacion')
    list_filter = ('hospital', 'estado', 'estandar__ambito')
    search_fields = ('hospital__nombre', 'estandar__codigo')
    date_hierarchy = 'fecha_evaluacion'
    class Media:
        js = ('js/evaluacion_admin.js',)

@admin.register(ElementoMedible)
class ElementoMedibleAdmin(admin.ModelAdmin):
    form = ElementoMedibleForm
    list_display = ('estandar', 'orden', 'texto_corto')
    list_filter = ('estandar__ambito',)
    search_fields = ('estandar__codigo', 'texto')
    ordering = ('estandar', 'orden')
    
    def get_form(self, request, obj=None, **kwargs):
        """Pasar el request al formulario para mantener el estándar seleccionado"""
        form = super().get_form(request, obj, **kwargs)
        # Crear un nuevo form class que tenga acceso al request
        original_init = form.__init__
        
        def new_init(self, *args, **kwargs):
            kwargs['request'] = request
            original_init(self, *args, **kwargs)
        
        form.__init__ = new_init
        return form
    
    def get_initial_for_field(self, request, obj, field):
        """Asignar automáticamente el siguiente orden disponible"""
        if field.name == 'orden' and not obj:  # Si es un nuevo registro
            # Obtener el estándar seleccionado desde la URL
            estandar_id = request.GET.get('estandar')
            if estandar_id:
                try:
                    estandar = Estandar.objects.get(pk=estandar_id)
                    # Calcular el máximo orden existente y sumar 1
                    max_orden = estandar.elementos_medibles.aggregate(
                        max_orden=models.Max('orden')
                    )['max_orden'] or 0
                    return max_orden + 1
                except Estandar.DoesNotExist:
                    pass
        return super().get_initial_for_field(request, obj, field)
    
    def texto_corto(self, obj):
        return (obj.texto[:80] + "...") if len(obj.texto) > 80 else obj.texto
    texto_corto.short_description = "Texto"

class AuditLogAdmin(admin.ModelAdmin):
    """
    Interface mejorada para visualizar el Audit Log de cambios.
    Permite ver quién cambió qué, cuándo y cuál fue el cambio.
    """
    
    # Lista visual mejorada
    list_display = (
        'timestamp_formatted',
        'user_display',
        'action_display',
        'model_name',
        'object_display',
        'field_changed',
    )
    
    # Filtros para facilitar búsqueda
    list_filter = (
        ('timestamp', admin.DateFieldListFilter),  # Filtro por fecha
        'action',
        'content_type',
        'user',
    )
    
    # Campos de búsqueda
    search_fields = (
        'object_id',
        'user__username',
        'field',
        'old_value',
        'new_value',
    )
    
    # Solo lectura (no permitir editar logs)
    readonly_fields = (
        'user',
        'content_type',
        'object_id',
        'action',
        'field',
        'old_value',
        'new_value',
        'timestamp',
        'change_display',  # Campo personalizado
    )
    
    # Acciones adicionales
    actions = ['export_as_csv']
    
    # Configuración de campos detallados
    fieldsets = (
        ('Información de la Auditoría', {
            'fields': ('timestamp', 'user', 'action')
        }),
        ('Objeto Modificado', {
            'fields': ('content_type', 'object_id'),
            'classes': ('collapse',)
        }),
        ('Detalles del Cambio', {
            'fields': ('field', 'old_value', 'new_value', 'change_display'),
            'description': 'Información detallada del campo que fue modificado'
        }),
    )
    
    # Número de items por página
    list_per_page = 50
    date_hierarchy = 'timestamp'
    
    # Métodos de visualización personalizada
    def timestamp_formatted(self, obj):
        """Mostrar timestamp con formato legible"""
        return obj.timestamp.strftime('%d/%m/%Y %H:%M:%S')
    timestamp_formatted.short_description = '📅 Fecha/Hora'
    timestamp_formatted.admin_order_field = 'timestamp'
    
    def user_display(self, obj):
        """Mostrar usuario con colores"""
        if obj.user:
            return f"👤 {obj.user.username}"
        return "🤖 Sistema"
    user_display.short_description = '👤 Usuario'
    user_display.admin_order_field = 'user__username'
    
    def action_display(self, obj):
        """Mostrar acción con icono"""
        icons = {
            'create': '✨',
            'update': '✏️',
            'delete': '🗑️',
        }
        icon = icons.get(obj.action, '❓')
        colors = {
            'create': '#28a745',  # verde
            'update': '#ffc107',  # amarillo
            'delete': '#dc3545',  # rojo
        }
        color = colors.get(obj.action, '#6c757d')
        action_display = obj.get_action_display()
        return f'<span style="color: {color}; font-weight: bold;">{icon} {action_display}</span>'
    action_display.short_description = '⚡ Acción'
    action_display.admin_order_field = 'action'
    action_display.allow_tags = True
    
    def model_name(self, obj):
        """Mostrar nombre del modelo"""
        return obj.content_type.model.capitalize()
    model_name.short_description = '📦 Modelo'
    model_name.admin_order_field = 'content_type__model'
    
    def object_display(self, obj):
        """Mostrar objeto modificado"""
        return f"ID: {obj.object_id}"
    object_display.short_description = '🔑 Objeto'
    object_display.admin_order_field = 'object_id'
    
    def field_changed(self, obj):
        """Mostrar campo modificado"""
        if obj.field:
            return f"<code>{obj.field}</code>"
        return "—"
    field_changed.short_description = '🎯 Campo'
    field_changed.allow_tags = True
    
    def change_display(self, obj):
        """Mostrar cambio de forma visual más clara"""
        if not obj.old_value and not obj.new_value:
            return '<em>Sin cambios registrados</em>'
        
        html = '<div style="background: #f8f9fa; padding: 12px; border-radius: 4px; font-family: monospace; font-size: 12px;">'
        
        if obj.old_value:
            html += f'<div style="color: #dc3545;"><strong>❌ Anterior:</strong><br>{obj.old_value[:200]}'
            if len(obj.old_value) > 200:
                html += f'... <em>(+{len(obj.old_value)-200} caracteres)</em>'
            html += '</div>'
        
        if obj.new_value:
            html += f'<div style="color: #28a745; margin-top: 8px;"><strong>✅ Nuevo:</strong><br>{obj.new_value[:200]}'
            if len(obj.new_value) > 200:
                html += f'... <em>(+{len(obj.new_value)-200} caracteres)</em>'
            html += '</div>'
        
        html += '</div>'
        return html
    change_display.short_description = '📊 Cambio Detallado'
    change_display.allow_tags = True

    def export_as_csv(self, request, queryset):
        """Exportar logs seleccionados a CSV"""
        import csv
        from django.http import HttpResponse
        meta = self.model._meta
        field_names = ['Fecha/Hora', 'Usuario', 'Acción', 'Modelo', 'ID Objeto', 'Campo', 'Valor Anterior', 'Valor Nuevo']

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename=auditlog.csv'
        writer = csv.writer(response)
        writer.writerow(field_names)
        for obj in queryset:
            writer.writerow([
                obj.timestamp.strftime('%d/%m/%Y %H:%M:%S'),
                obj.user.username if obj.user else 'Sistema',
                obj.get_action_display(),
                obj.content_type.model.capitalize(),
                obj.object_id,
                obj.field or '—',
                obj.old_value[:100] if obj.old_value else '—',
                obj.new_value[:100] if obj.new_value else '—',
            ])
        return response
    export_as_csv.short_description = "📥 Exportar seleccionados a CSV"

# Register AuditLog only if not already registered
if not admin.site.is_registered(AuditLog):
    admin.site.register(AuditLog, AuditLogAdmin)

@admin.register(Protocolo)
class ProtocoloAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'hospital', 'formato', 'cargado_por', 'fecha_carga', 'activo')
    list_filter = ('hospital', 'formato', 'activo', 'fecha_carga')
    search_fields = ('titulo', 'descripcion', 'hospital__nombre')
    date_hierarchy = 'fecha_carga'


# ==================== INDICADORES CUANTITATIVOS ====================

@admin.register(Indicador)
class IndicadorAdmin(admin.ModelAdmin):
    """Administración de Indicadores"""
    list_display = ('codigo', 'nombre', 'hospital', 'estandar', 'protocolo', 'periodicidad', 'umbral_cumplimiento', 'activo', 'creado')
    list_filter = ('activo', 'periodicidad', 'hospital', 'estandar__ambito', 'creado')
    search_fields = ('codigo', 'nombre', 'descripcion', 'protocolo__titulo')
    readonly_fields = ('creado', 'modificado', 'codigo')
    raw_id_fields = ('protocolo',)
    
    fieldsets = (
        ('Identificación', {
            'fields': ('hospital', 'codigo', 'protocolo', 'nombre', 'estandar', 'descripcion'),
            'classes': ('wide',),
            'description': 'Selecciona un protocolo para auto-completar automáticamente el nombre e estándar'
        }),
        ('Fórmula (Numerador / Denominador) × 100', {
            'fields': (
                'formula_numerador', 'formula_denominador'
            ),
            'classes': ('wide',),
            'description': 'Fórmula: (Numerador / Denominador) × 100 = %'
        }),
        ('Umbrales y Periodicidad', {
            'fields': (
                'umbral_cumplimiento', 'periodicidad'
            ),
        }),
        ('Estado', {
            'fields': ('activo',),
        }),
        ('Auditoría', {
            'fields': ('creado', 'modificado'),
            'classes': ('collapse',)
        }),
    )

    def get_readonly_fields(self, request, obj=None):
        """Hacer campos readonly en edición y en creación después de seleccionar protocolo"""
        if obj:  # Si está editando (obj existe)
            # Si tiene protocolo seleccionado, readonly el nombre y estandar
            if obj.protocolo:
                return list(self.readonly_fields) + ['hospital', 'nombre', 'estandar']
            else:
                return list(self.readonly_fields) + ['hospital', 'estandar']
        return self.readonly_fields

    class Media:
        js = ('admin/js/indicador_autocomplete.js',)

    date_hierarchy = 'creado'




@admin.register(EvaluacionIndicador)
class EvaluacionIndicadorAdmin(admin.ModelAdmin):
    """Administración de Evaluaciones de Indicadores"""
    list_display = (
        'get_hospital', 'get_indicador', 'fecha_evaluacion',
        'numerador', 'denominador', 'valor_calculado', 'cumple_display', 'evaluador'
    )
    list_filter = (
        'cumple', 'indicador', 'hospital', 'fecha_evaluacion', 'evaluador'
    )
    search_fields = (
        'hospital__nombre', 'indicador__nombre', 'indicador__codigo'
    )
    readonly_fields = (
        'valor_calculado', 'cumple', 'diferencia', 'proxima_revision'
    )
    date_hierarchy = 'fecha_evaluacion'
    
    fieldsets = (
        ('Identificación', {
            'fields': ('hospital', 'indicador'),
        }),
        ('Evaluación', {
            'fields': ('fecha_evaluacion', 'proxima_revision'),
        }),
        ('Datos Crudos - Ingresados por el Usuario', {
            'fields': ('numerador', 'denominador'),
            'description': 'Ingresa estos valores para que el sistema calcule automáticamente el resultado'
        }),
        ('Resultados Calculados (Auto)', {
            'fields': (
                'valor_calculado', 'cumple', 'diferencia'
            ),
            'description': 'Estos campos se calculan automáticamente: (Numerador / Denominador) × 100',
            'classes': ('collapse',)
        }),
        ('Información Adicional', {
            'fields': (
                'evaluador', 'observaciones', 'evidencias'
            ),
        }),
        ('Auditoría', {
            'fields': ('creado', 'modificado'),
            'classes': ('collapse',)
        }),
    )

    def get_hospital(self, obj):
        """Mostrar hospital"""
        return obj.hospital.nombre
    get_hospital.short_description = 'Hospital'
    get_hospital.admin_order_field = 'hospital__nombre'

    def get_indicador(self, obj):
        """Mostrar indicador con código"""
        return f"{obj.indicador.codigo} - {obj.indicador.nombre}"
    get_indicador.short_description = 'Indicador'
    get_indicador.admin_order_field = 'indicador__nombre'

    def cumple_display(self, obj):
        """Mostrar estado con colores"""
        if obj.cumple:
            return '✅ CUMPLE'
        else:
            return '❌ NO CUMPLE'
    cumple_display.short_description = 'Estado'
    cumple_display.admin_order_field = 'cumple'

    def get_queryset(self, request):
        """Optimizar queries"""
        return super().get_queryset(request).select_related(
            'hospital', 'indicador', 'evaluador'
        )

    def get_readonly_fields(self, request, obj=None):
        """Hacer readonly algunos campos"""
        if obj:  # Si está editando (ya existe)
            return self.readonly_fields + ('hospital', 'indicador')
        return self.readonly_fields


@admin.register(MandatoryStandard)
class MandatoryStandardAdmin(admin.ModelAdmin):
    list_display = ('complejidad', 'estandar_codigo', 'estandar_ambito', 'actualizado_en')
    list_filter = ('complejidad', 'estandar__ambito', 'actualizado_en')
    search_fields = ('estandar__codigo', 'estandar__descripcion', 'estandar__ambito__nombre')
    readonly_fields = ('creado_en', 'actualizado_en')
    raw_id_fields = ('estandar',)
    date_hierarchy = 'actualizado_en'
    
    fieldsets = (
        ('Información', {
            'fields': ('complejidad', 'estandar')
        }),
        ('Auditoría', {
            'fields': ('creado_en', 'actualizado_en'),
            'classes': ('collapse',)
        })
    )
    
    def estandar_codigo(self, obj):
        return obj.estandar.codigo
    estandar_codigo.short_description = "Código Estándar"
    
    def estandar_ambito(self, obj):
        return obj.estandar.ambito.nombre
    estandar_ambito.short_description = "Ámbito"