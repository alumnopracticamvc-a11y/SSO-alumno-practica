from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.validators import RegexValidator
from django.utils import timezone
import logging
from .rut_validator import validar_rut, limpiar_rut

logger = logging.getLogger(__name__)


class RUTEspecial(models.Model):
    """
    Modelo para almacenar los 4 RUTs especiales que tienen acceso a TODOS los hospitales.
    - 1 Admin: 21.455.737-1 (control total)
    - 3 Evaluadores: acceso a todos hospitalesy facultad de evaluar
    """
    ROL_CHOICES = [
        ('admin', 'Administrador (Control Total)'),
        ('evaluador', 'Evaluador (Ver y Evaluar Todos)'),
    ]
    
    rut = models.CharField(
        max_length=12,
        unique=True,
        validators=[RegexValidator(regex=r'^\d{7,8}-[0-9kK]$', message='Formato: 12345678-K')],
        verbose_name="RUT",
        help_text="Formato: 12345678-K. Ej: 21.455.737-1"
    )
    nombre = models.CharField(max_length=150, verbose_name="Nombre del Usuario")
    rol = models.CharField(
        max_length=20,
        choices=ROL_CHOICES,
        default='evaluador',
        verbose_name="Rol en Sistema",
        help_text="Admin (21.455.737-1) o Evaluador (los otros 3)"
    )
    descripcion = models.TextField(blank=True, verbose_name="Descripción", help_text="Ej: Admin Principal, Gerente de Sistemas, etc.")
    activo = models.BooleanField(default=True, verbose_name="Activo")
    creado_en = models.DateTimeField(default=timezone.now)
    actualizado_en = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "RUT Especial (Acceso Total)"
        verbose_name_plural = "RUTs Especiales (Acceso Total - Máx 4)"
        ordering = ['-activo', 'rut']
    
    def __str__(self):
        return f"{self.rut} - {self.nombre} ({self.get_rol_display()})"
    
    def clean(self):
        """Validar RUT antes de guardar."""
        from django.core.exceptions import ValidationError
        rut_limpio = limpiar_rut(self.rut)
        valido, rut_formateado, error_msg = validar_rut(rut_limpio)
        if not valido:
            raise ValidationError({'rut': error_msg})
        # Actualizar con RUT formateado correctamente
        self.rut = rut_formateado
        
        # Validar máximo 4 RUTs activos
        activos = RUTEspecial.objects.filter(activo=True)
        if self.pk:  # Actualización
            activos = activos.exclude(pk=self.pk)
        if activos.count() >= 4:
            raise ValidationError("Ya hay 4 RUTs especiales activos. Desactiva uno antes de agregar otro.")
    
    def save(self, *args, **kwargs):
        self.clean()  # Ejecutar validaciones
        super().save(*args, **kwargs)


class PerfilUsuario(models.Model):
    ROL_CHOICES = [
        ('admin', 'Administrador'),
        ('evaluador', 'Evaluador'),
        ('encargado', 'Encargado'),
    ]

    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    rut = models.CharField(
        max_length=12,
        unique=True,
        blank=True,
        null=True,
        validators=[RegexValidator(regex=r'^\d{7,8}-[0-9kK]$', message='Formato: 12345678-K')],
        verbose_name="RUT",
        help_text="Formato: 12345678-K"
    )
    rol = models.CharField(max_length=20, choices=ROL_CHOICES, default='encargado')
    telefono = models.CharField(max_length=20, blank=True)
    institucion = models.ForeignKey('hospitales.Hospital', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Institución")
    creado_en = models.DateTimeField(default=timezone.now)
    actualizado_en = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.usuario.username} ({self.rut}) - {self.get_rol_display()}"

    class Meta:
        verbose_name = 'Perfil de Usuario'
        verbose_name_plural = 'Perfiles de Usuarios'
    
    def clean(self):
        """Validar RUT antes de guardar."""
        from django.core.exceptions import ValidationError
        if not self.rut:
            return

        rut_limpio = limpiar_rut(self.rut)
        if not rut_limpio:
            return

        valido, rut_formateado, error_msg = validar_rut(rut_limpio)
        if not valido:
            raise ValidationError({'rut': error_msg})
        # Actualizar con RUT formateado correctamente
        self.rut = rut_formateado

    def save(self, *args, **kwargs):
        if not self.pk:  # Solo validar en creación, no en cada actualización
            self.clean()
        super().save(*args, **kwargs)
    
    def tiene_acceso_total(self):
        """
        Verifica si este usuario tiene acceso a TODOS los hospitales.
        Devuelve True si:
        - Su RUT está en la lista de RUTs especiales (está activo)
        - O su rol es 'admin'
        """
        es_rut_especial = RUTEspecial.objects.filter(rut=self.rut, activo=True).exists()
        es_admin = self.rol == 'admin'
        return es_rut_especial or es_admin
    
    def hospitales_accesibles(self):
        """
        Devuelve QuerySet de hospitales a los que el usuario puede acceder.
        
        Lógica:
        - Admin (21.455.737-1): VE TODOS
        - Evaluadores (3 RUTs especiales): VEN TODOS
        - Encargados (RUTs normales): VEN SOLO SU HOSPITAL
        """
        from hospitales.models import Hospital
        
        # Admin y RUTs especiales ven TODOS
        if self.tiene_acceso_total():
            return Hospital.objects.filter(activo=True)
        
        # Evaluadores (si no son RUT especial) también ven TODOS
        if self.rol == 'evaluador':
            return Hospital.objects.filter(activo=True)
        
        # Encargados solo ven su hospital asignado
        if self.institucion:
            return Hospital.objects.filter(id=self.institucion_id, activo=True)
        
        # Sin acceso si no tiene institución asignada
        return Hospital.objects.none()


@receiver(post_save, sender=User)
def crear_perfil_usuario(sender, instance, created, **kwargs):
    """Crear perfil automáticamente cuando se crea un nuevo usuario."""
    if created:
        try:
            PerfilUsuario.objects.create(usuario=instance)
        except Exception as e:
            logger.error(f"Error al crear perfil para usuario {instance.username}: {str(e)}")

@receiver(post_save, sender=User)
def guardar_perfil_usuario(sender, instance, **kwargs):
    """Guardar perfil cuando se actualiza el usuario."""
    try:
        # Usar get_or_create para evitar errores si el perfil no existe
        perfil, _ = PerfilUsuario.objects.get_or_create(usuario=instance)
        # Solo guardar si hay cambios
        if perfil:
            perfil.save()
    except Exception as e:
        logger.error(f"Error al guardar perfil para usuario {instance.username}: {str(e)}")
