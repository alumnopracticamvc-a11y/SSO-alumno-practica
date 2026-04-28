from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from datetime import date
from decimal import Decimal
import json
import logging
from .fields import OracleJSONField

logger = logging.getLogger(__name__)


def validar_archivo_permitido(value):
    """Valida que el archivo sea de un tipo permitido"""
    import mimetypes
    
    allowed_extensions = {'.pdf', '.doc', '.docx', '.xlsx', '.xls', '.ppt', '.pptx', '.txt', '.rtf'}
    allowed_mimetypes = {
        'application/pdf',
        'application/msword',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'application/vnd.ms-excel',
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        'application/vnd.ms-powerpoint',
        'application/vnd.openxmlformats-officedocument.presentationml.presentation',
        'text/plain',
        'text/rtf',
    }
    
    # Verificar extensión del archivo
    import os
    file_name = value.name
    file_ext = os.path.splitext(file_name)[1].lower()
    
    if file_ext not in allowed_extensions:
        logger.warning(f"Intento de subir archivo con extensión no permitida: {file_ext}")
        raise ValidationError(
            f"Tipo de archivo no permitido: {file_ext}. "
            f"Permitidos: {', '.join(allowed_extensions)}"
        )
    
    # Verificar MIME type (si es posible)
    mime_type, _ = mimetypes.guess_type(file_name)
    if mime_type and mime_type not in allowed_mimetypes:
        logger.warning(f"MIME type no permitido: {mime_type}")
        raise ValidationError(
            f"MIME type no permitido: {mime_type}"
        )


class Hospital(models.Model):
    nombre = models.CharField(max_length=150, unique=True)
    comuna = models.CharField(max_length=100)
    nivel_complejidad = models.CharField(
        max_length=50,
        choices=[('baja', 'Baja'), ('media', 'Media'), ('alta', 'Alta')],
        default='baja'
    )
    codigo_deis = models.CharField(max_length=20, blank=True, verbose_name="Código DEIS")
    numero_acreditaciones = models.PositiveSmallIntegerField(default=0, verbose_name="Número de Acreditaciones")
    direccion = models.TextField(blank=True, verbose_name="Dirección")
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ['nombre']
        verbose_name = "Hospital"
        verbose_name_plural = "Hospitales"

    def __str__(self):
        return self.nombre


class Ambito(models.Model):
    nombre = models.CharField(max_length=200)
    sigla = models.CharField(max_length=10, blank=True, verbose_name="Sigla (DP, CAL, GCL...)")
    tipo = models.CharField(max_length=20, choices=[('general', 'General'), ('especifico', 'Específico')], default='general')
    orden = models.PositiveSmallIntegerField(default=10)
    hospital = models.ForeignKey(Hospital, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['orden', 'nombre']
        verbose_name = "Ámbito"
        verbose_name_plural = "Ámbitos"

    def __str__(self):
        return f"{self.sigla} - {self.nombre}"


class Estandar(models.Model):
    ambito = models.ForeignKey(Ambito, on_delete=models.CASCADE, related_name='estandares')
    componente = models.CharField(max_length=20, blank=True, verbose_name="Componente (ej: DP-1)")
    codigo = models.CharField(max_length=50, verbose_name="Código Característica (ej: DP-1.1)")
    descripcion = models.TextField(verbose_name="Característica")
    umbral_cumplimiento = models.CharField(max_length=50, verbose_name="Umbral de Cumplimiento")
    orden = models.PositiveSmallIntegerField(default=0, verbose_name="Orden")
    
    # Campo antiguo (lo renombramos para evitar conflicto)
    elementos_medibles_legacy = models.TextField(
        verbose_name="Elementos Medibles (texto antiguo)",
        blank=True,
        help_text="Campo legacy - usar ElementoMedible para nuevos registros"
    )
    
    puntos_verificacion = models.TextField(verbose_name="Puntos de Verificación (tabla)", blank=True)
    obligatorio = models.BooleanField(default=True, verbose_name="Obligatorio")

    class Meta:
        ordering = ['ambito', 'orden', 'codigo']
        verbose_name = "Característica (Estándar)"
        verbose_name_plural = "Características (Estándares)"

    def __str__(self):
        return f"{self.codigo} - {self.descripcion[:70]}"


class Evaluacion(models.Model):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE)
    estandar = models.ForeignKey(Estandar, on_delete=models.CASCADE)
    evaluador = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    fecha_evaluacion = models.DateField(default=date.today, verbose_name="Fecha de Evaluación")

    porcentaje_avanzado = models.DecimalField(
        max_digits=5, decimal_places=2, default=0.00,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="% Avanzado / Cumplido"
    )
    estado = models.CharField(
        max_length=20,
        choices=[
            ('pendiente', 'Pendiente'),
            ('en_progreso', 'En progreso'),
            ('cumple', 'Cumple'),
            ('cumple_parcial', 'Cumple parcial'),
            ('no_cumple', 'No cumple'),
        ],
        default='pendiente'
    )
    observaciones = models.TextField(blank=True, verbose_name="Observaciones / Comentarios")
    elementos_medibles = models.TextField(blank=True, verbose_name="Elementos Medibles (evaluación)")
    evidencias = models.FileField(upload_to='evidencias/%Y/%m/%d/', blank=True, null=True)

    class Meta:
        ordering = ['-fecha_evaluacion']
        unique_together = ['hospital', 'estandar', 'fecha_evaluacion']
        verbose_name = "Evaluación"
        verbose_name_plural = "Evaluaciones"

    def __str__(self):
        return f"{self.hospital} - {self.estandar.codigo}"


class PuntoVerificacion(models.Model):
    evaluacion = models.ForeignKey(Evaluacion, on_delete=models.CASCADE, related_name='puntos')
    indice = models.PositiveSmallIntegerField()
    elemento_index = models.PositiveSmallIntegerField(default=0)
    texto = models.TextField()
    elementos_medibles = models.TextField(blank=True, verbose_name="Elementos Medibles")
    estado = models.CharField(max_length=20, choices=[
        ('completo', 'Completo'),
        ('parcial', 'Parcial'),
        ('no', 'No'),
        ('no_aplica', 'No aplica')
    ], default='no')

    class Meta:
        unique_together = ['evaluacion', 'indice', 'elemento_index']
        ordering = ['indice']

    def __str__(self):
        return f"{self.evaluacion} - P{self.indice}: {self.estado}"


class AuditLog(models.Model):
    ACTIONS = [
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.CharField(max_length=255)
    content_object = GenericForeignKey('content_type', 'object_id')
    action = models.CharField(max_length=10, choices=ACTIONS)
    field = models.CharField(max_length=100, blank=True)
    old_value = models.TextField(blank=True)
    new_value = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        who = self.user.username if self.user else 'system'
        return f"{self.get_action_display()} {self.content_type}({self.object_id}) by {who} @ {self.timestamp:%Y-%m-%d %H:%M}"


class ElementoMedible(models.Model):
    estandar = models.ForeignKey(
        Estandar,
        on_delete=models.CASCADE,
        related_name='elementos_medibles',  # Nombre seguro, ahora no choca porque renombramos el campo antiguo
    )
    orden = models.PositiveSmallIntegerField(default=1, help_text="Orden dentro del estándar (1,2,3...)")
    texto = models.TextField(verbose_name="Texto del elemento medible")
    puntos_verificacion_no_aplica = models.TextField(
        blank=True,
        default="",
        verbose_name="Puntos de Verificación que NO aplican",
        help_text="Separados por comas. Ej: 'Dirección o gerencia del prestador,UPC Ad,Med'"
    )
    procedimientos_por_area = OracleJSONField(
        blank=True,
        default=dict,
        verbose_name="Procedimientos Aplicables por Área",
        help_text="JSON con áreas/departamentos como claves y procedimientos aplicables como valores. Ej: {'PQ': '1,4,6', 'UPC Ad': '1,2,3,4,5,6'}"
    )

    class Meta:
        ordering = ['orden']
        unique_together = ['estandar', 'orden']
        verbose_name = "Elemento Medible"
        verbose_name_plural = "Elementos Medibles"

    def __str__(self):
        return f"{self.estandar.codigo} - Elemento {self.orden}: {self.texto[:50]}..."
    
    def get_no_aplica_list(self):
        """Retorna lista de puntos de verificación que NO aplican"""
        if self.puntos_verificacion_no_aplica:
            return [p.strip() for p in self.puntos_verificacion_no_aplica.split(',')]
        return []
    
    def get_codigo_elemento(self):
        """Retorna el código formateado del elemento medible (ej: GLC 3.3.1)"""
        # Extraer la parte numérica del código del estándar (después del guion)
        codigo_numerico = self.estandar.codigo.split('-', 1)[-1] if '-' in self.estandar.codigo else self.estandar.codigo
        return f"{self.estandar.ambito.sigla} {codigo_numerico}.{self.orden}"
    
    def get_procedimientos_por_area_display(self):
        """Retorna un diccionario con los procedimientos aplicables por área"""
        # Primero verificar si ya es un dict (caso normal)
        if isinstance(self.procedimientos_por_area, dict):
            return self.procedimientos_por_area
        
        # Si es string, intentar parsear como JSON
        if isinstance(self.procedimientos_por_area, str):
            try:
                return json.loads(self.procedimientos_por_area)
            except (json.JSONDecodeError, ValueError):
                return {}
        
        # En todos los otros casos (None, int, etc), retornar dict vacío
        return {}


class ProtocoloManager(models.Manager):
    """
    Manager personalizado para Protocolo que filtra por activo=True por defecto.
    Proporciona dos querysets:
    - Protocolo.objects.all() → solo activos
    - Protocolo.objects.todos() → incluye inactivos (para admin)
    """
    def get_queryset(self):
        """Por defecto, solo retorna protocolos activos"""
        return super().get_queryset().filter(activo=True)
    
    def todos(self):
        """Incluye protocolos inactivos (borrados) - solo para admin/auditoría"""
        return super().get_queryset()


class Protocolo(models.Model):
    """
    Modelo para almacenar protocolos internos por hospital
    
    NOTA: Usa soft-delete (activo=True/False). Al "eliminar" se marca como activo=False.
    - Protocolo.objects.all() → solo protocolos activos (behavior por defecto)
    - Protocolo.objects.todos() → incluye protocolos inactivos (borrados)
    """
    FORMATO_CHOICES = [
        ('pdf', 'PDF'),
        ('doc', 'Word'),
        ('xlsx', 'Excel'),
        ('otros', 'Otros'),
    ]
    
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='protocolos')
    titulo = models.CharField(max_length=200, verbose_name="Título del protocolo")
    descripcion = models.TextField(blank=True, verbose_name="Descripción")
    archivo = models.FileField(
        upload_to='protocolos/%Y/%m/%d/',
        verbose_name="Archivo",
        help_text="PDF, Word, Excel u otros formatos soportados",
        validators=[validar_archivo_permitido]
    )
    archivo_indicadores = models.FileField(
        upload_to='protocolos/indicadores/%Y/%m/%d/',
        verbose_name="Archivo de Indicadores",
        null=True,
        blank=True,
        help_text="Archivo con indicadores del protocolo (PDF, Word, Excel u otros)",
        validators=[validar_archivo_permitido]
    )
    formato = models.CharField(max_length=20, choices=FORMATO_CHOICES, default='otros', verbose_name="Formato")
    ambito = models.ForeignKey(Ambito, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Ámbito")
    estandar = models.ForeignKey(Estandar, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Característica/Estándar")
    elemento_medible = models.ForeignKey(ElementoMedible, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Elemento Medible", help_text="Si se especifica, el protocolo aplica a este sub-elemento específico")
    procedimiento = models.ForeignKey('ElementoMedibleProcedimiento', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Procedimiento", help_text="Selecciona el procedimiento específico si el protocolo aplica a un procedimiento del elemento medible")
    fecha_vigencia = models.DateField(null=True, blank=True, verbose_name="Vigente hasta", help_text="Fecha hasta la cual el protocolo es válido")
    cargado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    fecha_carga = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de carga")
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name="Última actualización")
    activo = models.BooleanField(default=True, verbose_name="Activo")
    
    # ==================== FLUJO DE ESTADOS ====================
    ESTADO_CHOICES = [
        ('borrador', 'Borrador'),
        ('en_revision', 'En Revisión'),
        ('aprobado', 'Aprobado'),
    ]
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='borrador',
        verbose_name="Estado del Protocolo",
        help_text="Flujo: Borrador → En Revisión → Aprobado. Solo Admin/Evaluador pueden cambiar estado."
    )
    
    # ==================== CONTROL DE VERSIONES ====================
    # DESARROLLO: Versión activa del protocolo (ej: "1.0", "1.1", "2.0")
    # Cuando se actualiza protocolo, incremente versión y nueva ProtocoloVersion es creada
    version_activa = models.CharField(
        max_length=20,
        default="1.0",
        verbose_name="Versión Activa",
        help_text="Versión actual del protocolo (ej: 1.0, 1.1, 2.0). Se incrementa automáticamente."
    )
    
    # ==================== MANAGER PERSONALIZADO ====================
    objects = ProtocoloManager()
    
    class Meta:
        ordering = ['-fecha_carga']
        verbose_name = "Protocolo"
        verbose_name_plural = "Protocolos"
    
    def __str__(self):
        """
        Retorna representación en string del protocolo.
        Si tiene ámbito: muestra "DP 1.1 - Nombre del protocolo"
        Si no: muestra "Hospital - Nombre del protocolo"
        """
        ambito_display = self.get_ambito_estandar_display()
        if ambito_display:
            return f"{ambito_display} - {self.titulo}"
        return f"{self.hospital.nombre} - {self.titulo}"
    
    def get_ambito_estandar_display(self):
        """Retorna el display formateado del ámbito y estándar (ej: CAL 1.1 o CAL 1.1.2 si es elemento medible, o CAL 1.1.6 si es procedimiento sin elemento medible)"""
        if self.procedimiento:
            # Si hay procedimiento, mostrar código SIN incluir el número del elemento medible (ej: CAL 1.1.6)
            return self.procedimiento.get_codigo_sin_elemento_medible()
        elif self.elemento_medible:
            # Si hay elemento medible, mostrar código con sub-índice (ej: CAL 1.1.2)
            return self.elemento_medible.get_codigo_elemento()
        elif self.ambito and self.estandar:
            # Si solo hay estándar, mostrar el código base (ej: CAL 1.1)
            codigo_numerico = self.estandar.codigo.split('-', 1)[-1] if '-' in self.estandar.codigo else self.estandar.codigo
            return f"{self.ambito.sigla} {codigo_numerico}"
        elif self.ambito:
            return self.ambito.sigla
        return None
    
    def esta_por_expirar(self):
        """Retorna True si faltan 30 días o menos para expirar"""
        if not self.fecha_vigencia:
            return False
        from datetime import timedelta
        from django.utils import timezone
        fecha_alerta = self.fecha_vigencia - timedelta(days=30)
        return timezone.now().date() >= fecha_alerta and timezone.now().date() <= self.fecha_vigencia
    
    def esta_expirado(self):
        """Retorna True si la fecha de vigencia ha pasado"""
        if not self.fecha_vigencia:
            return False
        from django.utils import timezone
        return timezone.now().date() > self.fecha_vigencia
    
    def detect_format_from_file(self):
        """Detecta automáticamente el formato basado en extensión del archivo"""
        if self.archivo:
            nombre_archivo = self.archivo.name.lower()
            if nombre_archivo.endswith('.pdf'):
                return 'pdf'
            elif nombre_archivo.endswith(('.doc', '.docx')):
                return 'doc'
            elif nombre_archivo.endswith(('.xls', '.xlsx')):
                return 'xlsx'
        return self.formato or 'otros'
    
    def save(self, *args, **kwargs):
        """Sobrescribe save para detectar formato automáticamente del archivo"""
        # Si hay archivo, detectar formato automáticamente
        if self.archivo:
            self.formato = self.detect_format_from_file()
        super().save(*args, **kwargs)
    
    def get_formato_display_icon(self):
        """Retorna emoji según el formato del protocolo"""
        iconos = {
            'pdf': '📄',
            'doc': '📝',
            'xlsx': '📊',
            'otros': '📎'
        }
        return iconos.get(self.formato, '📎')
    
    def get_estado_display(self):
        """Retorna display legible del estado"""
        estados = {
            'borrador': 'Borrador',
            'en_revision': 'En Revisión',
            'aprobado': 'Aprobado',
        }
        return estados.get(self.estado, self.estado)


# ==================== CONTROL DE VERSIONES DE PROTOCOLOS ====================

class ProtocoloVersion(models.Model):
    """
    DESARROLLO: Historial de versiones de protocolos
    
    Cada vez que se actualiza un protocolo, se crea una nueva ProtocoloVersion
    manteniendo todas las versiones anteriores accesibles.
    
    Beneficios:
    - Auditoría completa: quién, cuándo y qué cambió
    - Recuperación: puede descargar versiones antiguas
    - Cumplimiento normativo: trazabilidad requerida en salud
    """
    
    protocolo = models.ForeignKey(
        Protocolo,
        on_delete=models.CASCADE,
        related_name='versiones',
        verbose_name="Protocolo"
    )
    numero_version = models.CharField(
        max_length=20,
        verbose_name="Número de Versión",
        help_text="Ej: 1.0, 1.1, 2.0"
    )
    archivo = models.FileField(
        upload_to='protocolos_versiones/%Y/%m/%d/',
        verbose_name="Archivo",
        help_text="Copia del archivo en esta versión"
    )
    cambios = models.TextField(
        verbose_name="Descripción de Cambios",
        help_text="Qué se modificó en esta versión",
        blank=True
    )
    creado_por = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Cargado por"
    )
    fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de Creación"
    )
    activo = models.BooleanField(
        default=True,
        verbose_name="Activo (disponible para descargar)"
    )
    
    class Meta:
        ordering = ['-numero_version']
        verbose_name = "Versión de Protocolo"
        verbose_name_plural = "Versiones de Protocolos"
        unique_together = [['protocolo', 'numero_version']]  # No permitir versiones duplicadas
    
    def __str__(self):
        return f"{self.protocolo.titulo} - v{self.numero_version}"


# ==================== BÚSQUEDA FULL-TEXT EN PROTOCOLOS ====================

class ProtocoloIndex(models.Model):
    """
    DESARROLLO: Índice de búsqueda full-text para contenido de protocolos
    
    Almacena el contenido extraído de PDFs para búsqueda rápida.
    Se actualiza automáticamente cuando se sube un protocolo PDF.
    """
    protocolo = models.OneToOneField(
        Protocolo,
        on_delete=models.CASCADE,
        related_name='indice_busqueda',
        verbose_name="Protocolo",
        help_text="Referencia al protocolo"
    )
    contenido_texto = models.TextField(
        blank=True,
        verbose_name="Contenido Extraído",
        help_text="Texto extraído del PDF para búsqueda"
    )
    protocolo_version = models.ForeignKey(
        ProtocoloVersion,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Versión Indexada",
        help_text="Versión del protocolo que fue indexada"
    )
    fecha_indexacion = models.DateTimeField(
        auto_now=True,
        verbose_name="Fecha de Indexación"
    )
    indexado = models.BooleanField(
        default=False,
        verbose_name="Completamente Indexado",
        help_text="Si True, contiene todo el contenido del PDF"
    )
    
    class Meta:
        verbose_name = "Índice de Búsqueda de Protocolo"
        verbose_name_plural = "Índices de Búsqueda de Protocolos"
    
    def __str__(self):
        return f"Índice: {self.protocolo.titulo}"


class ElementoMedibleProcedimiento(models.Model):
    """
    Modelo para subdivisiones de Elementos Medibles con procedimientos específicos por área
    
    Permite definir hasta 6 procedimientos para cada elemento medible, con procedimientos 
    específicos asignados por área sanitaria.
    
    Ejemplo: GCL 3.3 (ElementoMedible) se divide en 6 procedimientos:
    - 3.3.1: PQ(1,2,3,5,6) | Med(1,2,5,6) | Cir. Ad(1,2,3,5,6) | etc.
    - 3.3.2: PQ(1,2,3,5,6) | Med(1,2,5,6) | Cir. Ad(1,2,3,5,6) | etc.
    - ... hasta 3.3.6
    """
    
    elemento_medible = models.ForeignKey(
        ElementoMedible,
        on_delete=models.CASCADE,
        related_name='procedimientos',
        verbose_name="Elemento Medible"
    )
    numero_procedimiento = models.PositiveSmallIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(6)],
        verbose_name="Número de Procedimiento (1-6)",
        help_text="Subdivisión del elemento medible (1, 2, 3, 4, 5 o 6)"
    )
    procedimientos_por_area = models.JSONField(
        blank=True,
        default=dict,
        verbose_name="Procedimientos Aplicables por Área",
        help_text="""JSON con áreas como claves y procedimientos aplicables como valores.
        Ejemplo: {"PQ": "1,2,3,5,6", "Med": "1,2,5,6", "Cir. Ad": "1,2,3,5,6", ...}"""
    )
    descripcion = models.TextField(
        blank=True,
        verbose_name="Descripción del Procedimiento",
        help_text="Descripción adicional de este procedimiento específico"
    )
    activo = models.BooleanField(
        default=True,
        verbose_name="Activo"
    )
    
    class Meta:
        ordering = ['elemento_medible', 'numero_procedimiento']
        unique_together = ['elemento_medible', 'numero_procedimiento']
        verbose_name = "Procedimiento de Elemento Medible"
        verbose_name_plural = "Procedimientos de Elementos Medibles"
        db_table = 'HOSPITALES_ELEMMEDPROC'  # Nombre real en Oracle (truncado a 30 caracteres)
    
    def __str__(self):
        codigo = self.elemento_medible.get_codigo_elemento()
        return f"{codigo}.{self.numero_procedimiento}"
    
    def get_codigo_completo(self):
        """Retorna el código completo con procedimiento (ej: GCL 3.3.1)"""
        codigo_base = self.elemento_medible.get_codigo_elemento()
        return f"{codigo_base}.{self.numero_procedimiento}"
    
    def get_codigo_sin_elemento_medible(self):
        """Retorna el código del procedimiento sin incluir el número del elemento medible (ej: GCL 3.3.6)"""
        estandar = self.elemento_medible.estandar
        codigo_numerico = estandar.codigo.split('-', 1)[-1] if '-' in estandar.codigo else estandar.codigo
        return f"{estandar.ambito.sigla} {codigo_numerico}.{self.numero_procedimiento}"
    
    def get_procedimientos_por_area_display(self):
        """Retorna un diccionario con los procedimientos aplicables por área"""
        if isinstance(self.procedimientos_por_area, dict):
            return self.procedimientos_por_area
        
        if isinstance(self.procedimientos_por_area, str):
            try:
                return json.loads(self.procedimientos_por_area)
            except (json.JSONDecodeError, ValueError):
                return {}
        
        return {}


class MandatoryStandard(models.Model):
    """
    Relación entre Nivel de Complejidad del Hospital y Estándares Obligatorios
    
    Permite definir cuáles estándares son obligatorios para cada nivel de complejidad.
    No elimina estándares, solo marca cuáles son obligatorios a evaluar.
    
    Ejemplo:
    - Hospital complejidad='baja' → solo debe evaluar 12 estándares obligatorios
    - Hospital complejidad='media/alta' → debe evaluar 29 estándares obligatorios
    """
    
    COMPLEJIDAD_CHOICES = [
        ('baja', 'Baja'),
        ('media', 'Media'),
        ('alta', 'Alta'),
    ]
    
    complejidad = models.CharField(
        max_length=20,
        choices=COMPLEJIDAD_CHOICES,
        verbose_name="Nivel de Complejidad"
    )
    estandar = models.ForeignKey(
        Estandar,
        on_delete=models.CASCADE,
        related_name='mandatory_for_complejidades',
        verbose_name="Estándar Obligatorio"
    )
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de creación")
    actualizado_en = models.DateTimeField(auto_now=True, verbose_name="Última actualización")
    
    class Meta:
        unique_together = ['complejidad', 'estandar']
        ordering = ['complejidad', 'estandar__ambito__orden', 'estandar__codigo']
        verbose_name = "Estándar Obligatorio por Complejidad"
        verbose_name_plural = "Estándares Obligatorios por Complejidad"
        indexes = [
            models.Index(fields=['complejidad']),
            models.Index(fields=['estandar']),
        ]
    
    def __str__(self):
        return f"{self.get_complejidad_display()} - {self.estandar.codigo}"


# ==================== HELPERS ====================
def get_mandatory_estandares_for_complejidad(complejidad):
    """
    Obtiene los estándares obligatorios para un nivel de complejidad.
    
    Args:
        complejidad: 'baja', 'media' o 'alta'
    
    Returns:
        QuerySet de Estandar ordenados por ámbito y código
    """
    return Estandar.objects.filter(
        mandatory_for_complejidades__complejidad=complejidad
    ).distinct().select_related(
        'ambito'
    ).order_by('ambito__orden', 'codigo')


def get_mandatory_ids_for_complejidad(complejidad):
    """
    Obtiene los IDs de estándares obligatorios para un nivel de complejidad.
    Útil para validaciones rápidas.
    
    Args:
        complejidad: 'baja', 'media' o 'alta'
    
    Returns:
        Set de IDs
    """
    return set(
        MandatoryStandard.objects.filter(
            complejidad=complejidad
        ).values_list('estandar_id', flat=True)
    )


def get_mandatory_ambitos_for_complejidad(complejidad):
    """
    Obtiene los ámbitos que contienen estándares obligatorios para un nivel de complejidad.
    
    Args:
        complejidad: 'baja', 'media' o 'alta'
    
    Returns:
        Set de IDs de ámbitos que tienen estándares obligatorios
    """
    return set(
        Estandar.objects.filter(
            mandatory_for_complejidades__complejidad=complejidad
        ).values_list('ambito_id', flat=True)
        .distinct()
    )


# ==================== OBSERVACIONES DE PROTOCOLOS ====================

class ObservacionProtocolo(models.Model):
    """
    Modelo para registrar observaciones/comentarios en cambios de estado de protocolos.
    
    Registra:
    - Cambios de estado del protocolo
    - Motivo/comentario del cambio
    - Quién cambió el estado
    - Cuándo se realizó el cambio
    
    Uso principal: Cuando se cambia un protocolo a "Borrador" nuevamente,
    registrar el motivo para que el usuario encargado vea por qué fue rechazado/modificado.
    """
    
    protocolo = models.ForeignKey(
        Protocolo,
        on_delete=models.CASCADE,
        related_name='observaciones',
        verbose_name="Protocolo"
    )
    estado_anterior = models.CharField(
        max_length=20,
        choices=Protocolo.ESTADO_CHOICES,
        verbose_name="Estado Anterior"
    )
    estado_nuevo = models.CharField(
        max_length=20,
        choices=Protocolo.ESTADO_CHOICES,
        verbose_name="Estado Nuevo"
    )
    observacion = models.TextField(
        verbose_name="Observación / Comentario",
        help_text="Motivo del cambio de estado (especialmente importante cuando se vuelve a borrador)"
    )
    registrado_por = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='observaciones_protocolos',
        verbose_name="Registrado por",
        help_text="Usuario que realizó el cambio de estado"
    )
    fecha_registro = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de Registro"
    )
    
    class Meta:
        ordering = ['-fecha_registro']
        verbose_name = "Observación de Protocolo"
        verbose_name_plural = "Observaciones de Protocolos"
        indexes = [
            models.Index(fields=['protocolo', '-fecha_registro']),
            models.Index(fields=['estado_nuevo']),
        ]
    
    def __str__(self):
        return f"{self.protocolo.titulo} - {self.estado_anterior.upper()} → {self.estado_nuevo.upper()}"
    
    def get_cambio_display(self):
        """Retorna display legible del cambio de estado"""
        estado_labels = {
            'borrador': 'Borrador',
            'en_revision': 'En Revisión',
            'aprobado': 'Aprobado'
        }
        anterior = estado_labels.get(self.estado_anterior, self.estado_anterior)
        nuevo = estado_labels.get(self.estado_nuevo, self.estado_nuevo)
        return f"{anterior} → {nuevo}"
    
    def save(self, *args, **kwargs):
        """
        Genera ID automáticamente si no existe.
        Django ORM con Oracle requiere obtener IDs desde secuencias manualmente.
        """
        if not self.id:
            from django.db import connection
            cursor = connection.cursor()
            try:
                # Obtener el próximo ID de la secuencia
                cursor.execute("SELECT observacionprotocolo_id_seq.NEXTVAL FROM DUAL")
                result = cursor.fetchone()
                if result:
                    self.id = result[0]
            finally:
                cursor.close()
        
        super().save(*args, **kwargs)


# ==================== INDICADORES CUANTITATIVOS ====================

class Indicador(models.Model):
    """
    Define un indicador cuantitativo de desempeño hospitalario.
    Ejemplo: "Identificación del Paciente", "Higiene de Manos"
    
    Un indicador puede tener múltiples dimensiones (medicina, pediátrico, neonato, etc.)
    separadas en IndicadorDimension.
    
    Cada hospital tiene sus propios códigos de indicadores únicos.
    """
    
    PERIODICIDAD_CHOICES = [
        ('semanal', 'Semanal'),
        ('mensual', 'Mensual'),
        ('trimestral', 'Trimestral'),
        ('semestral', 'Semestral'),
        ('anual', 'Anual'),
    ]
    
    # Relación con Hospital (para códigos únicos por hospital)
    hospital = models.ForeignKey(
        Hospital,
        on_delete=models.CASCADE,
        related_name='indicadores_propios',
        verbose_name="Hospital",
        null=True,
        blank=True,
        help_text="Hospital propietario de este indicador"
    )
    
    # Identificación
    nombre = models.CharField(
        max_length=200,
        verbose_name="Nombre del Indicador"
    )
    descripcion = models.TextField(
        blank=True,
        null=True,
        verbose_name="Descripción",
        help_text="Descripción detallada del indicador (opcional)"
    )
    codigo = models.CharField(
        max_length=50,
        verbose_name="Código Único",
        help_text="Se genera automáticamente para cada hospital"
    )
    
    # Relación con Estándar
    estandar = models.ForeignKey(
        Estandar,
        on_delete=models.CASCADE,
        related_name='indicadores',
        verbose_name="Estándar Asociado"
    )
    
    # Relación con Protocolo (opcional - para auto-completar nombre y estándar)
    protocolo = models.ForeignKey(
        Protocolo,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='indicadores',
        verbose_name="Protocolo Asociado",
        help_text="Selecciona un protocolo para auto-completar el nombre y estándar"
    )
    
    # Fórmula - Simplificada a 3 campos: (campo1 / campo2) x 100
    formula_numerador = models.CharField(
        max_length=200,
        verbose_name="Numerador",
        help_text="Ej: Pacientes identificados correctamente"
    )
    formula_denominador = models.CharField(
        max_length=200,
        verbose_name="Denominador",
        help_text="Ej: Total de pacientes"
    )
    
    # Umbral General
    umbral_cumplimiento = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        verbose_name="% Requerido",
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Porcentaje requerido para cumplimiento"
    )
    
    # Periodicidad
    periodicidad = models.CharField(
        max_length=20,
        choices=PERIODICIDAD_CHOICES,
        default='trimestral',
        verbose_name="Periodicidad de Evaluación"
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
        unique_together = ('hospital', 'codigo')
        indexes = [
            models.Index(fields=['hospital', 'codigo']),
            models.Index(fields=['estandar']),
            models.Index(fields=['activo']),
        ]
    
    def __str__(self):
        return f"{self.codigo} - {self.nombre}"
    
    @classmethod
    def generar_codigo_proximo(cls, hospital, estandar):
        """
        Genera el próximo código disponible para un hospital y ámbito específicos.
        Formato: H{hospital.id}-{sigla_ambito}-{numero_secuencial}
        Ejemplo: H1-DP-001, H1-DP-002, H1-GCL-001, etc.
        """
        # Obtener la sigla del ámbito del estándar
        sigla_ambito = estandar.ambito.sigla or "IND"
        
        # Obtener todos los indicadores del mismo hospital y ámbito
        indicadores_ambito = cls.objects.filter(
            hospital=hospital,
            estandar__ambito=estandar.ambito
        ).order_by('-id')
        
        if not indicadores_ambito.exists():
            # Primer indicador del ámbito en este hospital
            numero = 1
        else:
            # Extraer número del código más reciente del mismo ámbito y sumar 1
            ultimo_codigo = indicadores_ambito.first().codigo
            try:
                # Formato esperado: H{id}-{sigla}-{numero}
                numero = int(ultimo_codigo.split('-')[-1]) + 1
            except (ValueError, IndexError):
                numero = 1
        
        # Generar código: H{id del hospital}-{sigla ámbito}-{número}
        return f"H{hospital.id}-{sigla_ambito}-{numero:03d}"
    
    def save(self, *args, **kwargs):
        """
        Genera automáticamente el código si es nuevo.
        Si un protocolo está seleccionado, auto-completa el nombre y estándar.
        Genera el ID automáticamente desde la secuencia de Oracle.
        """
        # Generar ID si es nuevo usando la secuencia
        if not self.id:
            from django.db import connection
            cursor = connection.cursor()
            try:
                cursor.execute("SELECT hospitales_indicador_id_seq.NEXTVAL FROM DUAL")
                result = cursor.fetchone()
                if result:
                    self.id = result[0]
            finally:
                cursor.close()
        
        # Auto-completar nombre y estándar si protocolo está seleccionado
        if self.protocolo:
            # Auto-completar nombre: "Indicador [nombre protocolo]"
            if not self.nombre or self.nombre.startswith("Indicador "):
                self.nombre = f"Indicador {self.protocolo.titulo}"
            
            # Auto-completar estándar desde el protocolo
            if self.protocolo.estandar and (not self.estandar_id or self.estandar_id != self.protocolo.estandar_id):
                self.estandar = self.protocolo.estandar
        
        # Generar código si es nuevo
        if not self.codigo and self.hospital and self.estandar_id:
            self.codigo = self.generar_codigo_proximo(self.hospital, self.estandar)
        
        # Guardar usando raw SQL para incluir campos Oracle que Django no conoce
        # Esta es una solución temporal para compatibilidad con tabla existente
        if self.id:
            # Actualizar usando SQL directo para evitar fieldmissing issues
            from django.db import connection
            cursor = connection.cursor()
            try:
                # Usar valores por defecto para campos que Django desconoce
                sql = """
                UPDATE hospitales_indicador 
                SET nombre = :nombre,
                    descripcion = :descripcion,
                    codigo = :codigo,
                    formula_descripcion = NVL(:formula_descripcion, 'Por definir'),
                    formula_numerador = :formula_numerador,
                    formula_denominador = :formula_denominador,
                    umbral_cumplimiento = :umbral_cumplimiento,
                    periodicidad = :periodicidad,
                    fuente_datos_primaria = NVL(:fuente_datos_primaria, 'Manual'),
                    metodologia = NVL(:metodologia, 'Por definir'),
                    responsable = NVL(:responsable, 'Por asignar'),
                    activo = :activo,
                    estandar_id = :estandar_id,
                    hospital_id = :hospital_id,
                    protocolo_id = :protocolo_id
                WHERE id = :id
                """
                # Comprobar si ya existe
                cursor.execute("SELECT id FROM hospitales_indicador WHERE id = :id", {'id': self.id})
                exists = cursor.fetchone()
                
                if not exists:
                    # Insert nuevo
                    sql_insert = """
                    INSERT INTO hospitales_indicador 
                    (id, nombre, descripcion, codigo, formula_descripcion, formula_numerador, 
                     formula_denominador, umbral_cumplimiento, periodicidad, fuente_datos_primaria,
                     metodologia, responsable, activo, estandar_id, hospital_id, protocolo_id, creado, modificado)
                    VALUES (:id, :nombre, :descripcion, :codigo, 
                            NVL(:formula_descripcion, 'Por definir'),
                            :formula_numerador, :formula_denominador, :umbral_cumplimiento,
                            :periodicidad, NVL(:fuente_datos_primaria, 'Manual'),
                            NVL(:metodologia, 'Por definir'), NVL(:responsable, 'Por asignar'),
                            :activo, :estandar_id, :hospital_id, :protocolo_id,
                            SYSTIMESTAMP, SYSTIMESTAMP)
                    """
                    cursor.execute(sql_insert, {
                        'id': self.id,
                        'nombre': self.nombre,
                        'descripcion': self.descripcion,
                        'codigo': self.codigo,
                        'formula_descripcion': 'Por definir',
                        'formula_numerador': self.formula_numerador,
                        'formula_denominador': self.formula_denominador,
                        'umbral_cumplimiento': self.umbral_cumplimiento,
                        'periodicidad': self.periodicidad,
                        'fuente_datos_primaria': 'Manual',
                        'metodologia': 'Por definir',
                        'responsable': 'Por asignar',
                        'activo': 1 if self.activo else 0,
                        'estandar_id': self.estandar_id,
                        'hospital_id': self.hospital_id,
                        'protocolo_id': self.protocolo_id
                    })
                else:
                    # Update existente
                    cursor.execute(sql, {
                        'nombre': self.nombre,
                        'descripcion': self.descripcion,
                        'codigo': self.codigo,
                        'formula_descripcion': 'Por definir',
                        'formula_numerador': self.formula_numerador,
                        'formula_denominador': self.formula_denominador,
                        'umbral_cumplimiento': self.umbral_cumplimiento,
                        'periodicidad': self.periodicidad,
                        'fuente_datos_primaria': 'Manual',
                        'metodologia': 'Por definir',
                        'responsable': 'Por asignar',
                        'activo': 1 if self.activo else 0,
                        'estandar_id': self.estandar_id,
                        'hospital_id': self.hospital_id,
                        'protocolo_id': self.protocolo_id,
                        'id': self.id
                    })
                
                connection.commit()
                return  # No llamar a super().save() porque ya guardamos
            finally:
                cursor.close()
        
        # Fallback: intentar save() normal si hay algún problema
        super().save(*args, **kwargs)





class EvaluacionIndicador(models.Model):
    """
    Evaluación de un indicador en un hospital en una fecha específica.
    
    Almacena:
    - Numerador y denominador (datos crudos)
    - Valor calculado automáticamente: (numerador / denominador) × 100 = %
    - Si cumple el umbral (valor_calculado >= umbral_cumplimiento)
    - Próxima revisión (calculada automáticamente según periodicidad)
    
    Flujo:
    1. Usuario ingresa Numerador y Denominador
    2. Sistema calcula % automáticamente
    3. Sistema compara con Umbral → CUMPLE / NO CUMPLE
    4. Sistema calcula próxima revisión según Periodicidad
    5. Registra con fecha de evaluación actual
    """
    
    # Identificación
    indicador = models.ForeignKey(
        Indicador,
        on_delete=models.CASCADE,
        related_name='evaluaciones',
        verbose_name="Indicador",
        null=True,
        blank=True
    )
    hospital = models.ForeignKey(
        Hospital,
        on_delete=models.CASCADE,
        related_name='evaluaciones_indicadores',
        verbose_name="Hospital"
    )
    
    # Período de evaluación
    fecha_evaluacion = models.DateField(
        default=date.today,
        verbose_name="Fecha de Evaluación"
    )
    proxima_revision = models.DateField(
        verbose_name="Próxima Revisión",
        help_text="Auto-calculada según periodicidad",
        null=True,
        blank=True
    )
    
    # Datos Crudos (ingresados por el usuario)
    numerador = models.PositiveIntegerField(
        verbose_name="Numerador",
        help_text="Cantidad observada conforme al criterio"
    )
    denominador = models.PositiveIntegerField(
        verbose_name="Denominador",
        help_text="Cantidad total evaluada"
    )
    
    # Resultados Calculados (auto-calculados)
    valor_calculado = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name="Resultado (%)",
        help_text="Auto-calculado: (Numerador / Denominador) × 100"
    )
    cumple = models.BooleanField(
        default=False,
        verbose_name="¿Cumple?",
        help_text="Auto-calculado: Resultado >= Umbral Requerido"
    )
    diferencia = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        verbose_name="Diferencia al Umbral",
        help_text="Auto-calculado: Resultado - Umbral (negativo si no cumple)"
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
            ['indicador', 'hospital', 'fecha_evaluacion'],  # Una evaluación por indicador/hospital/fecha
        ]
        ordering = ['-fecha_evaluacion']
        verbose_name = "Evaluación de Indicador"
        verbose_name_plural = "Evaluaciones de Indicadores"
        indexes = [
            models.Index(fields=['indicador', 'hospital']),
            models.Index(fields=['-fecha_evaluacion']),
            models.Index(fields=['cumple']),
        ]
    
    def calcular_proxima_revision(self):
        """Calcula la próxima fecha de revisión según la periodicidad del indicador"""
        from dateutil.relativedelta import relativedelta
        
        base_date = self.fecha_evaluacion
        periodicidad = self.indicador.periodicidad
        
        if periodicidad == 'semanal':
            return base_date + relativedelta(weeks=1)
        elif periodicidad == 'mensual':
            return base_date + relativedelta(months=1)
        elif periodicidad == 'trimestral':
            return base_date + relativedelta(months=3)
        elif periodicidad == 'semestral':
            return base_date + relativedelta(months=6)
        elif periodicidad == 'anual':
            return base_date + relativedelta(years=1)
        else:
            return base_date + relativedelta(months=1)  # Default: mensual
    
    def save(self, *args, **kwargs):
        """
        Genera ID automáticamente si no existe y auto-calcula valores.
        Django ORM con Oracle requiere obtener IDs desde secuencias manualmente.
        
        Auto-calcular valor, cumplimiento, próxima revisión
        
        Fórmula: 
        - valor_calculado = (numerador / denominador) × 100
        - cumple = valor_calculado >= indicador.umbral_cumplimiento
        - diferencia = valor_calculado - indicador.umbral_cumplimiento
        - proxima_revision = fecha_evaluacion + periodo (semanal/mensual/trimestral/anual)
        """
        # Generar ID si no existe
        if not self.id:
            from django.db import connection
            import logging
            logger = logging.getLogger(__name__)
            cursor = connection.cursor()
            try:
                # Obtener el próximo ID de la secuencia
                cursor.execute("SELECT hospitales_evaluacionindicador_id_seq.NEXTVAL FROM DUAL")
                result = cursor.fetchone()
                if result:
                    self.id = result[0]
            except Exception as e:
                logger.warning(f"Secuencia no disponible, intentando crear: {str(e)}")
                # Si la secuencia no existe, crearla
                try:
                    cursor.execute("CREATE SEQUENCE hospitales_evaluacionindicador_id_seq START WITH 1000 INCREMENT BY 1")
                    cursor.execute("SELECT hospitales_evaluacionindicador_id_seq.NEXTVAL FROM DUAL")
                    result = cursor.fetchone()
                    if result:
                        self.id = result[0]
                        logger.info("Secuencia creada exitosamente")
                except Exception as seq_error:
                    logger.error(f"Error al crear secuencia: {str(seq_error)}")
            finally:
                cursor.close()
        
        # Auto-calcular cantidad a partir de numerador y denominador
        if self.denominador > 0 and self.indicador:
            # Convert to Decimal to avoid type mismatch
            self.valor_calculado = Decimal(self.numerador) / Decimal(self.denominador) * Decimal(100)
            self.cumple = self.valor_calculado >= self.indicador.umbral_cumplimiento
            self.diferencia = self.valor_calculado - self.indicador.umbral_cumplimiento
        else:
            self.valor_calculado = Decimal(0)
            self.cumple = False
            self.diferencia = Decimal(0) if not self.indicador else -self.indicador.umbral_cumplimiento
        
        # Calcular próxima revisión
        self.proxima_revision = self.calcular_proxima_revision()
        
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
        return f"{self.indicador.nombre} ({self.hospital.nombre}) - {self.fecha_evaluacion}: {self.valor_calculado}%"