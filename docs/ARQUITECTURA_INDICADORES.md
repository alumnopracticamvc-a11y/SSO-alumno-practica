# 📊 Arquitectura: Indicadores Cuantitativos

## Problema Actual

Tu sistema tiene **PuntoVerificacion** (cualitativo):
```
✓ Completo / Parcial / No / No aplica
```

Pero necesitas **Indicadores** (cuantitativos):
```
Fórmula: Nº Pacientes Identificados / Nº Total × 100
Umbral: 90%
Resultado: 87% ❌ (No cumple)
```

---

## 🏗️ Propuesta de Arquitectura

### Modelo Relacional

```
Estandar
    ├─ PuntoVerificacion (cualitativo: sí/no)
    │
    └─ Indicador (cuantitativo: fórmula)
        ├─ IndicadorDimension (medicina, pediátrico, neonato)
        │
        └─ EvaluacionIndicador (valores reales)
            ├─ numerador (int)
            ├─ denominador (int)
            ├─ valor_calculado (% automático)
            └─ cumple_umbral (bool)
```

### Ejemplo Visual

Para **"Identificación de Pacientes"**:

```
┌─ INDICADOR: "Identificación del Paciente"
│
├─ DIMENSIÓN 1: Medicina
│  ├─ Fórmula: Pacientes identificados / Total × 100
│  ├─ Umbral: 90%
│  ├─ Periodicidad: Trimestral
│  └─ EVALUACIÓN: 
│     ├─ Numerador: 87 (pacientes identificados)
│     ├─ Denominador: 100 (total evaluado)
│     ├─ Valor: 87% ❌ NO CUMPLE
│
├─ DIMENSIÓN 2: Pediátrico
│  ├─ Fórmula: Pacientes pediátricos identificados / Total × 100
│  ├─ Umbral: 80%
│  ├─ Periodicidad: Trimestral
│  └─ EVALUACIÓN:
│     ├─ Numerador: 45 (pacientes pediátricos identificados)
│     ├─ Denominador: 50 (total pediátrico)
│     ├─ Valor: 90% ✅ CUMPLE
│
└─ DIMENSIÓN 3: Recién Nacido
   ├─ Fórmula: Recién nacidos identificados / Total × 100
   ├─ Umbral: 80%
   ├─ Periodicidad: Semestral
   └─ EVALUACIÓN:
      ├─ Numerador: 32 (recién nacidos identificados)
      ├─ Denominador: 40 (total recién nacidos)
      ├─ Valor: 80% ✅ CUMPLE
```

---

## 💾 Modelos Django Nuevos

### 1. Indicador (Base)

```python
class Indicador(models.Model):
    """
    Define un indicador cuantitativo de desempeño
    Ej: "Identificación del Paciente", "Higiene de Manos", etc.
    """
    
    # Identificación
    nombre = CharField(max_length=200)  # "Identificación del Paciente"
    descripcion = TextField()
    codigo = CharField(max_length=50, unique=True)  # IND-001, IND-002, etc.
    
    # Relación
    estandar = ForeignKey(Estandar, on_delete=CASCADE, related_name='indicadores')
    
    # Fórmula
    formula_descripcion = TextField()  # "Nº pacientes correctamente identificados / Nº total × 100"
    formula_numerador = CharField(max_length=200)  # "pacientes_identificados"
    formula_denominador = CharField(max_length=200)  # "total_pacientes"
    multiplicador = IntegerField(default=100)  # Multiplicar por 100 para %
    
    # Umbrales
    umbral_cumplimiento = DecimalField(max_digits=5, decimal_places=2)  # 90.00
    umbral_minimo = DecimalField(max_digits=5, decimal_places=2, null=True)  # 70.00 (opcional)
    
    # Periodicidad
    periodicidad = CharField(max_length=20, choices=[
        ('semanal', 'Semanal'),
        ('trimestral', 'Trimestral'),
        ('semestral', 'Semestral'),
        ('anual', 'Anual'),
    ])
    
    # Metadatos
    fuente_datos_primaria = CharField(max_length=200)  # "Observación directa del brazalete"
    fuente_datos_secundaria = CharField(max_length=200, blank=True)
    metodologia = TextField()  # "Cálculo muestral con días cama del año anterior..."
    responsable = CharField(max_length=200)  # "Enfermera Unidad de Hospitalización"
    
    activo = BooleanField(default=True)
    
    class Meta:
        ordering = ['codigo']
    
    def __str__(self):
        return f"{self.codigo} - {self.nombre}"
```

### 2. IndicadorDimension (Variantes)

```python
class IndicadorDimension(models.Model):
    """
    Variante de un indicador para diferentes poblaciones
    Ej: Medicina, Pediátrico, Recién Nacido
    """
    
    # Identificación
    indicador = ForeignKey(Indicador, on_delete=CASCADE, related_name='dimensiones')
    nombre = CharField(max_length=200)  # "Pacientes Medicina", "Pacientes Pediátricos"
    descripcion = TextField(blank=True)
    
    # Codigo único
    codigo = CharField(max_length=50, unique=True)  # IND-001.1, IND-001.2, IND-001.3
    
    # Población
    poblacion_descripcion = TextField()  # "Pacientes adultos (>15 años) en Hospitalización"
    
    # Umbral específico (puede diferir del indicador padre)
    umbral_cumplimiento = DecimalField(max_digits=5, decimal_places=2)  # 90.00, 80.00, 80.00
    
    # Metodología específica
    metodologia = TextField(blank=True)
    
    # Orden
    orden = PositiveSmallIntegerField(default=1)
    
    activo = BooleanField(default=True)
    
    class Meta:
        unique_together = ['indicador', 'nombre']
        ordering = ['orden']
    
    def __str__(self):
        return f"{self.codigo} - {self.nombre}"
```

### 3. EvaluacionIndicador (Resultados)

```python
class EvaluacionIndicador(models.Model):
    """
    Evalúa un indicador en un hospital en un período específico
    Almacena: numerador, denominador, valor calculado
    """
    
    # Identificación
    hospital = ForeignKey(Hospital, on_delete=CASCADE, related_name='evaluaciones_indicadores')
    dimension = ForeignKey(IndicadorDimension, on_delete=CASCADE, related_name='evaluaciones')
    
    # Datos
    fecha_evaluacion = DateField(default=date.today)
    periodo_inicio = DateField(verbose_name="Período: Inicio")  # 2026-01-01
    periodo_fin = DateField(verbose_name="Período: Fin")  # 2026-03-31
    
    # Calculados
    numerador = PositiveIntegerField(verbose_name="Numerador")  # 87
    denominador = PositiveIntegerField(verbose_name="Denominador")  # 100
    
    # Auto-calculado
    valor_calculado = DecimalField(
        max_digits=5, 
        decimal_places=2, 
        compute=True,  # valor = (numerador / denominador) × multiplicador
        verbose_name="Valor Calculado (%)"
    )
    
    # Resultado
    cumple = BooleanField(
        compute=True,  # cumple = valor >= umbral
        verbose_name="¿Cumple Umbral?"
    )
    diferencia = DecimalField(
        max_digits=5,
        decimal_places=2,
        compute=True,  # diferencia = valor - umbral
        verbose_name="Diferencia del Umbral"
    )
    
    # Información adicional
    evaluador = ForeignKey(User, on_delete=SET_NULL, null=True, blank=True)
    observaciones = TextField(blank=True)
    evidencias = FileField(upload_to='indicadores/%Y/%m/%d/', blank=True, null=True)
    
    # Auditoría
    creado = DateTimeField(auto_now_add=True)
    modificado = DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = [
            ['hospital', 'dimension', 'fecha_evaluacion'],  # Una evaluación por período
        ]
        ordering = ['-periodo_fin']
        verbose_name = 'Evaluación de Indicador'
        verbose_name_plural = 'Evaluaciones de Indicadores'
    
    def save(self, *args, **kwargs):
        """Auto-calcular valor al guardar"""
        if self.denominador > 0:
            multiplicador = self.dimension.indicador.multiplicador
            self.valor_calculado = (self.numerador / self.denominador) * multiplicador
            self.cumple = self.valor_calculado >= self.dimension.umbral_cumplimiento
            self.diferencia = self.valor_calculado - self.dimension.umbral_cumplimiento
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.hospital} - {self.dimension.codigo} ({self.periodo_inicio} a {self.periodo_fin}): {self.valor_calculado}%"
```

---

## 🎯 Implementación Paso a Paso

### PASO 1: Agregar Modelos a models.py

```python
# hospitals/models.py (AL FINAL DEL ARCHIVO)

class Indicador(models.Model):
    # ... código anterior ...

class IndicadorDimension(models.Model):
    # ... código anterior ...

class EvaluacionIndicador(models.Model):
    # ... código anterior ...
```

### PASO 2: Crear Migración

```bash
python manage.py makemigrations hospitales
python manage.py migrate
```

### PASO 3: Registrar en Admin

```python
# hospitales/admin.py

from .models import Indicador, IndicadorDimension, EvaluacionIndicador

class IndicadorDimensionInline(admin.TabularInline):
    model = IndicadorDimension
    extra = 1
    fields = ['codigo', 'nombre', 'umbral_cumplimiento', 'activo']

class IndicadorAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'estandar', 'umbral_cumplimiento', 'periodicidad', 'activo']
    list_filter = ['periodicidad', 'activo', 'estandar']
    search_fields = ['codigo', 'nombre']
    inlines = [IndicadorDimensionInline]

class EvaluacionIndicadorAdmin(admin.ModelAdmin):
    list_display = ['hospital', 'dimension', 'periodo_inicio', 'valor_calculado', 'cumple', 'evaluador']
    list_filter = ['cumple', 'periodo_fin', 'hospital']
    search_fields = ['hospital__nombre', 'dimension__codigo']
    readonly_fields = ['valor_calculado', 'cumple', 'diferencia']
    
    fieldsets = (
        ('Identificación', {
            'fields': ('hospital', 'dimension', 'fecha_evaluacion')
        }),
        ('Período', {
            'fields': ('periodo_inicio', 'periodo_fin')
        }),
        ('Datos', {
            'fields': ('numerador', 'denominador')
        }),
        ('Resultados (Auto-calculado)', {
            'fields': ('valor_calculado', 'cumple', 'diferencia'),
            'classes': ('collapse',)
        }),
        ('Detalles', {
            'fields': ('evaluador', 'observaciones', 'evidencias', 'creado', 'modificado'),
            'classes': ('collapse',)
        }),
    )

admin.site.register(Indicador, IndicadorAdmin)
admin.site.register(IndicadorDimension)
admin.site.register(EvaluacionIndicador, EvaluacionIndicadorAdmin)
```

### PASO 4: Crear Datos de Ejemplo

```python
# Crear indicador
indicador = Indicador.objects.create(
    nombre="Identificación del Paciente",
    codigo="IND-001",
    descripcion="Verificar que los pacientes estén correctamente identificados",
    estandar=Estandar.objects.get(codigo="DP-3.1"),
    formula_descripcion="Nº de pacientes correctamente identificados / Nº Total × 100",
    formula_numerador="pacientes_identificados",
    formula_denominador="total_pacientes",
    multiplicador=100,
    umbral_cumplimiento=90.00,
    periodicidad='trimestral',
    fuente_datos_primaria="Observación directa del brazalete",
    responsable="Enfermera Unidad de Hospitalización"
)

# Crear dimensiones
dim_medicina = IndicadorDimension.objects.create(
    indicador=indicador,
    nombre="Pacientes Medicina",
    codigo="IND-001.1",
    poblacion_descripcion="Pacientes adultos (>15 años) en Hospitalización Indiferenciada",
    umbral_cumplimiento=90.00,
    metodologia="Cálculo muestral con días cama del año anterior + randomización de días hábiles"
)

dim_pediatrico = IndicadorDimension.objects.create(
    indicador=indicador,
    nombre="Pacientes Pediátricos",
    codigo="IND-001.2",
    poblacion_descripcion="Pacientes Pediátricos (<15 años) en Hospitalización Indiferenciada",
    umbral_cumplimiento=80.00,
    metodologia="Evaluaciones por oportunidad (cada día de estadía)"
)

dim_neonato = IndicadorDimension.objects.create(
    indicador=indicador,
    nombre="Pacientes Recién Nacidos",
    codigo="IND-001.3",
    poblacion_descripcion="Pacientes Recién Nacidos en Hospitalización Indiferenciada",
    umbral_cumplimiento=80.00,
    metodologia="Evaluaciones por oportunidad (cada día de estadía)"
)

# Evaluar
hospital = Hospital.objects.get(nombre="Hospital Regional")

eval_medicina = EvaluacionIndicador.objects.create(
    hospital=hospital,
    dimension=dim_medicina,
    periodo_inicio=date(2026, 1, 1),
    periodo_fin=date(2026, 3, 31),
    numerador=87,  # 87 pacientes medidos correctamente
    denominador=100,  # de 100 evaluados
    evaluador=request.user
    # valor_calculado se calcula automáticamente = 87.00
    # cumple = False (87 < 90)
)
```

---

## 📊 Queries Útiles

### Obtener Indicadores No Cumplidos

```python
from django.db.models import Q
from datetime import date

# Últimas evaluaciones no cumplidas
recientes_no_cumplidas = EvaluacionIndicador.objects.filter(
    cumple=False,
    periodo_fin__gte=date(2026, 1, 1)
).order_by('-periodo_fin')

for eval in recientes_no_cumplidas:
    print(f"{eval.hospital} - {eval.dimension.nombre}: {eval.valor_calculado}% (Umbral: {eval.dimension.umbral_cumplimiento}%)")
```

### Resumen por Hospital

```python
# Resumen de cumplimiento por hospital
hospitales_resumen = Hospital.objects.annotate(
    total_indicadores=Count('evaluaciones_indicadores'),
    indicadores_cumplidos=Count('evaluaciones_indicadores', filter=Q(evaluaciones_indicadores__cumple=True)),
    tasa_cumplimiento=F('indicadores_cumplidos') * 100 / F('total_indicadores')
)
```

### Progreso Trimestral

```python
# Ver evolución de un indicador en el tiempo
indicador = IndicadorDimension.objects.get(codigo="IND-001.1")
progreso = EvaluacionIndicador.objects.filter(
    dimension=indicador
).order_by('periodo_fin')

for eval in progreso:
    status = "✅" if eval.cumple else "❌"
    print(f"{eval.periodo_fin}: {eval.valor_calculado}% {status}")
```

---

## 🔗 Relación con Existentes

### PuntoVerificacion vs EvaluacionIndicador

| | PuntoVerificacion | EvaluacionIndicador |
|---|---|---|
| Tipo | Cualitativo | Cuantitativo |
| Cálculo | Manual | Automático |
| Resultado | Sí/No/Parcial | % (número) |
| Fórmula | Texto descriptivo | Matemática |
| Ejemplo | "¿Existe brazalete?" | "87 de 100 = 87%" |

### Estandar → Indicador

```
Estándar DP-3.1: "Los pacientes serán identificados"
    ├─ PuntoVerificacion: ¿Tiene brazalete? ✓
    ├─ PuntoVerificacion: ¿Tiene nombre? ✓
    ├─ PuntoVerificacion: ¿Tiene cama correcta? ✓
    │
    └─ Indicador IND-001: Tasa de identificación correcta = 87%
```

---

## 🚀 Próximos Pasos

1. **Implementar modelos** en models.py
2. **Realizar migración** (makemigrations + migrate)
3. **Registrar en admin** para gestión UI
4. **Crear ViewSet + Serializers** para API REST
5. **Formularios de evaluación** en templates
6. **Dashboard de indicadores** (gráficas de cumplimiento)
7. **Reportes automáticos** (trimestral, anual)
8. **Integración FONENDO** (exportar indicadores)

---

**Ventajas de esta estructura:**
- ✅ Separación clara: cualitativo vs cuantitativo
- ✅ Cálculos automáticos (no errores manuales)
- ✅ Flexible: diferentes umbrales por dimensión
- ✅ Auditable: registro completo de evaluaciones
- ✅ Escalable: agregar nuevas dimensiones fácilmente
- ✅ Compatible FONENDO: exportable como métricas
