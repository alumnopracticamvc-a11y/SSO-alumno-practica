# Registro de Indicadores en hospitales/admin.py

# ==================== INDICADORES ====================

class IndicadorDimensionInline(admin.TabularInline):
    """Gestionar dimensiones dentro del admin de Indicador"""
    model = IndicadorDimension
    extra = 1
    fields = [
        'codigo',
        'nombre',
        'orden',
        'umbral_cumplimiento',
        'activo'
    ]
    ordering = ['orden']


class IndicadorAdmin(admin.ModelAdmin):
    """Admin para Indicadores"""
    
    list_display = [
        'codigo',
        'nombre',
        'estandar',
        'umbral_cumplimiento',
        'periodicidad',
        'activo'
    ]
    
    list_filter = [
        'periodicidad',
        'activo',
        'estandar__ambito',
        'creado',
        'modificado'
    ]
    
    search_fields = ['codigo', 'nombre', 'descripcion']
    
    readonly_fields = ['creado', 'modificado']
    
    inlines = [IndicadorDimensionInline]
    
    fieldsets = (
        ('Identificación', {
            'fields': ('codigo', 'nombre', 'descripcion')
        }),
        ('Relación', {
            'fields': ('estandar',)
        }),
        ('Fórmula', {
            'fields': (
                'formula_descripcion',
                'formula_numerador',
                'formula_denominador',
                'multiplicador'
            )
        }),
        ('Umbrales', {
            'fields': (
                'umbral_cumplimiento',
                'umbral_minimo'
            )
        }),
        ('Periodicidad y Metodología', {
            'fields': (
                'periodicidad',
                'fuente_datos_primaria',
                'fuente_datos_secundaria',
                'metodologia',
                'responsable'
            )
        }),
        ('Control', {
            'fields': ('activo', 'creado', 'modificado'),
            'classes': ('collapse',)
        }),
    )


class EvaluacionIndicadorAdmin(admin.ModelAdmin):
    """Admin para Evaluaciones de Indicadores"""
    
    list_display = [
        'hospital',
        'dimension',
        'periodo_inicio',
        'periodo_fin',
        'numerador',
        'denominador',
        'valor_calculado',
        'cumple_badge',
        'evaluador'
    ]
    
    list_filter = [
        'cumple',
        'periodo_fin',
        'hospital',
        'dimension__indicador',
        'creado'
    ]
    
    search_fields = [
        'hospital__nombre',
        'dimension__codigo',
        'dimension__nombre'
    ]
    
    readonly_fields = [
        'valor_calculado',
        'cumple',
        'diferencia',
        'creado',
        'modificado'
    ]
    
    fieldsets = (
        ('Identificación', {
            'fields': ('hospital', 'dimension', 'fecha_evaluacion')
        }),
        ('Período', {
            'fields': ('periodo_inicio', 'periodo_fin')
        }),
        ('Datos Crudos', {
            'fields': ('numerador', 'denominador')
        }),
        ('Resultados (Auto-calculados)', {
            'fields': (
                'valor_calculado',
                'cumple',
                'diferencia'
            ),
            'classes': ('collapse',),
            'description': 'Estos valores se calculan automáticamente al guardar'
        }),
        ('Evaluación', {
            'fields': (
                'evaluador',
                'observaciones',
                'evidencias'
            ),
            'classes': ('collapse',)
        }),
        ('Auditoría', {
            'fields': ('creado', 'modificado'),
            'classes': ('collapse',)
        }),
    )
    
    date_hierarchy = 'periodo_fin'
    
    def cumple_badge(self, obj):
        """Mostrar icono visual de cumplimiento"""
        if obj.cumple:
            return format_html(
                '<span style="background-color: #28a745; color: white; padding: 5px 10px; border-radius: 3px;">✅ Cumple</span>'
            )
        else:
            return format_html(
                '<span style="background-color: #dc3545; color: white; padding: 5px 10px; border-radius: 3px;">❌ No cumple</span>'
            )
    cumple_badge.short_description = 'Estado'


class IndicadorDimensionAdmin(admin.ModelAdmin):
    """Admin para Dimensiones de Indicadores (si se accede directamente)"""
    
    list_display = [
        'codigo',
        'nombre',
        'indicador',
        'umbral_cumplimiento',
        'orden',
        'activo'
    ]
    
    list_filter = [
        'activo',
        'indicador',
        'orden'
    ]
    
    search_fields = ['codigo', 'nombre', 'descripcion']
    
    readonly_fields = ['creado', 'modificado']
    
    fieldsets = (
        ('Identificación', {
            'fields': ('codigo', 'nombre', 'descripcion')
        }),
        ('Indicador', {
            'fields': ('indicador',)
        }),
        ('Población', {
            'fields': ('poblacion_descripcion',)
        }),
        ('Umbral', {
            'fields': ('umbral_cumplimiento',)
        }),
        ('Metodología', {
            'fields': ('metodologia',)
        }),
        ('Control', {
            'fields': (
                'orden',
                'activo',
                'creado',
                'modificado'
            ),
            'classes': ('collapse',)
        }),
    )


# Registrar modelos
admin.site.register(Indicador, IndicadorAdmin)
admin.site.register(IndicadorDimension, IndicadorDimensionAdmin)
admin.site.register(EvaluacionIndicador, EvaluacionIndicadorAdmin)
