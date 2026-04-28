# Código para agregar a hospitales/models.py
from models import Hospital, Usuario, PerfilUsuario, Ambito, Estandar, Indicador, IndicadorDimension, EvaluacionIndicador
from django.db import models
# ==================== INDICADORES CUANTITATIVOS ====================

class Indicador(models.Model):
    """
    Define un indicador cuantitativo de desempeño hospitalario.
    Ejemplo: "Identificación del Paciente", "Higiene de Manos"
    
    Un indicador puede tener múltiples dimensiones (medicina, pediátrico, neonato, etc.)
    separadas en IndicadorDimension.
    """
    
    PERIODICIDAD_CHOICES = [
        ('semanal', 'Semanal'),
        ('trimestral', 'Trimestral'),
        ('semestral', 'Semestral'),
        ('anual', 'Anual'),
    ]
    
    # Identificación
    nombre = models.CharField(
        max_length=200,
        verbose_name="Nombre del Indicador"
    )
    descripcion = models.TextField(
        blank=True,
        verbose_name="Descripción"
    )
    codigo = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Código Único",
        help_text="Ej: IND-001, IND-002, etc."
    )
    
    # Relación con Estándar
    estandar = models.ForeignKey(
        Estandar,
        on_delete=models.CASCADE,
        related_name='indicadores',
        verbose_name="Estándar Asociado"
    )
    
    # Fórmula
    formula_descripcion = models.TextField(
        verbose_name="Fórmula (descripción)",
        help_text="Ej: Nº de pacientes correctamente identificados / Nº Total × 100"
    )
    formula_numerador = models.CharField(
        max_length=200,
        verbose_name="Campo Numerador",
        help_text="Nombre del campo del numerador"
    )
    formula_denominador = models.CharField(
        max_length=200,
        verbose_name="Campo Denominador",
        help_text="Nombre del campo del denominador"
    )
    multiplicador = models.IntegerField(
        default=100,
        verbose_name="Multiplicador",
        help_text="100 para porcentaje, 1 para valor directo"
    )
    
    # Umbral General
    umbral_cumplimiento = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        verbose_name="Umbral de Cumplimiento (%)",
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    umbral_minimo = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Umbral Mínimo Aceptable",
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    
    # Periodicidad
    periodicidad = models.CharField(
        max_length=20,
        choices=PERIODICIDAD_CHOICES,
        default='trimestral',
        verbose_name="Periodicidad de Evaluación"
    )
    
    # Metadatos
    fuente_datos_primaria = models.CharField(
        max_length=300,
        verbose_name="Fuente de Datos Primaria",
        help_text="Ej: Observación directa del brazalete"
    )
    fuente_datos_secundaria = models.CharField(
        max_length=300,
        blank=True,
        verbose_name="Fuente de Datos Secundaria"
    )
    metodologia = models.TextField(
        verbose_name="Metodología",
        help_text="Cómo se recaban y calculan los datos"
    )
    responsable = models.CharField(
        max_length=200,
        verbose_name="Responsable de Medición"
    )
    
    # Control
    activo = models.BooleanField(
        default=True,
        verbose_name="Activo"
    )
    creado = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Creado"
    )
    modificado = models.DateTimeField(
        auto_now=True,
        verbose_name="Modificado"
    )
    
    class Meta:
        ordering = ['codigo']
        verbose_name = "Indicador"
        verbose_name_plural = "Indicadores"
        indexes = [
            models.Index(fields=['codigo']),
            models.Index(fields=['estandar']),
            models.Index(fields=['activo']),
        ]
    
    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class IndicadorDimension(models.Model):
    """
    Variante de un indicador para diferentes poblaciones.
    
    Ejemplo para IND-001 "Identificación de Pacientes":
    - IND-001.1: Pacientes Medicina (umbral 90%)
    - IND-001.2: Pacientes Pediátricos (umbral 80%)
    - IND-001.3: Pacientes Recién Nacidos (umbral 80%)
    """
    
    # Identificación
    indicador = models.ForeignKey(
        Indicador,
        on_delete=models.CASCADE,
        related_name='dimensiones',
        verbose_name="Indicador"
    )
    nombre = models.CharField(
        max_length=200,
        verbose_name="Nombre de la Dimensión",
        help_text="Ej: Pacientes Medicina, Pacientes Pediátricos"
    )
    descripcion = models.TextField(
        blank=True,
        verbose_name="Descripción"
    )
    codigo = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Código Único",
        help_text="Ej: IND-001.1, IND-001.2"
    )
    
    # Población
    poblacion_descripcion = models.TextField(
        verbose_name="Descripción de Población",
        help_text="Ej: Pacientes adultos (>15 años) en Hospitalización Indiferenciada"
    )
    
    # Umbral Específico
    umbral_cumplimiento = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        verbose_name="Umbral de Cumplimiento (%)",
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    
    # Metodología Específica
    metodologia = models.TextField(
        blank=True,
        verbose_name="Metodología Específica"
    )
    
    # Orden
    orden = models.PositiveSmallIntegerField(
        default=1,
        verbose_name="Orden de Visualización"
    )
    
    # Control
    activo = models.BooleanField(
        default=True,
        verbose_name="Activo"
    )
    creado = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Creado"
    )
    modificado = models.DateTimeField(
        auto_now=True,
        verbose_name="Modificado"
    )
    
    class Meta:
        unique_together = [['indicador', 'nombre']]
        ordering = ['orden']
        verbose_name = "Dimensión de Indicador"
        verbose_name_plural = "Dimensiones de Indicadores"
        indexes = [
            models.Index(fields=['codigo']),
            models.Index(fields=['indicador']),
        ]
    
    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class EvaluacionIndicador(models.Model):
    """
    Evaluación de un indicador en un hospital durante un período específico.
    
    Almacena:
    - Numerador y denominador (datos crudos)
    - Valor calculado automáticamente (numerador / denominador × multiplicador)
    - Si cumple el umbral
    """
    
    # Identificación
    hospital = models.ForeignKey(
        Hospital,
        on_delete=models.CASCADE,
        related_name='evaluaciones_indicadores',
        verbose_name="Hospital"
    )
    dimension = models.ForeignKey(
        IndicadorDimension,
        on_delete=models.CASCADE,
        related_name='evaluaciones',
        verbose_name="Dimensión del Indicador"
    )
    
    # Período
    fecha_evaluacion = models.DateField(
        default=date.today,
        verbose_name="Fecha de Evaluación"
    )
    periodo_inicio = models.DateField(
        verbose_name="Período: Fecha Inicio"
    )
    periodo_fin = models.DateField(
        verbose_name="Período: Fecha Fin"
    )
    
    # Datos Crudos
    numerador = models.PositiveIntegerField(
        verbose_name="Numerador",
        help_text="Cantidad observada conforme a criterio"
    )
    denominador = models.PositiveIntegerField(
        verbose_name="Denominador",
        help_text="Cantidad total evaluada"
    )
    
    # Resultados Calculados (solo lectura en el admin)
    valor_calculado = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name="Valor Calculado (%)",
        help_text="Auto-calculado: (numerador / denominador) × multiplicador"
    )
    cumple = models.BooleanField(
        default=False,
        verbose_name="¿Cumple Umbral?",
        help_text="Auto-calculado: valor >= umbral"
    )
    diferencia = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name="Diferencia al Umbral",
        help_text="Auto-calculado: valor - umbral (negativo si no cumple)"
    )
    
    # Evaluador
    evaluador = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Evaluador"
    )
    
    # Datos Adicionales
    observaciones = models.TextField(
        blank=True,
        verbose_name="Observaciones"
    )
    evidencias = models.FileField(
        upload_to='indicadores/%Y/%m/%d/',
        blank=True,
        null=True,
        verbose_name="Evidencias"
    )
    
    # Auditoría
    creado = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Creado"
    )
    modificado = models.DateTimeField(
        auto_now=True,
        verbose_name="Modificado"
    )
    
    class Meta:
        unique_together = [
            ['hospital', 'dimension', 'periodo_fin'],  # Una evaluación por período
        ]
        ordering = ['-periodo_fin']
        verbose_name = "Evaluación de Indicador"
        verbose_name_plural = "Evaluaciones de Indicadores"
        indexes = [
            models.Index(fields=['hospital', 'dimension']),
            models.Index(fields=['-periodo_fin']),
            models.Index(fields=['cumple']),
        ]
    
    def save(self, *args, **kwargs):
        """
        Auto-calcular valor, cumplimiento y diferencia antes de guardar
        """
        if self.denominador > 0:
            multiplicador = self.dimension.indicador.multiplicador
            self.valor_calculado = (self.numerador / self.denominador) * multiplicador
            self.cumple = self.valor_calculado >= self.dimension.umbral_cumplimiento
            self.diferencia = self.valor_calculado - self.dimension.umbral_cumplimiento
        else:
            self.valor_calculado = 0
            self.cumple = False
            self.diferencia = -self.dimension.umbral_cumplimiento
        
        super().save(*args, **kwargs)
    
    def get_status_display(self):
        """Retorna un símbolo visual del cumplimiento"""
        if self.cumple:
            return "✅ CUMPLE"
        else:
            if self.diferencia <= -10:
                return "❌ NO CUMPLE (crítico)"
            else:
                return "⚠️ NO CUMPLE"
    
    def __str__(self):
        periodo = f"{self.periodo_inicio} a {self.periodo_fin}"
        return f"{self.hospital} - {self.dimension.nombre} ({periodo}): {self.valor_calculado}%"
