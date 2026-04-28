from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from .models import Evaluacion, PuntoVerificacion, AuditLog
from .middleware import get_current_user

TRACK_FIELDS = {
    'Evaluacion': ['porcentaje_avanzado', 'estado', 'observaciones', 'elementos_medibles'],
    'PuntoVerificacion': ['estado', 'texto', 'elemento_index'],
}


def _record_change(instance, action, field='', old=None, new=None, user=None):
    ct = ContentType.objects.get_for_model(instance.__class__)
    if user is None:
        try:
            user = get_current_user()
        except Exception:
            user = None
    AuditLog.objects.create(
        user=user,
        content_type=ct,
        object_id=str(getattr(instance, 'pk')),
        action=action,
        field=field or '',
        old_value=str(old) if old is not None else '',
        new_value=str(new) if new is not None else '',
    )


@receiver(pre_save, sender=Evaluacion)
def eval_pre_save(sender, instance, **kwargs):
    if not instance.pk:
        return
    try:
        old = Evaluacion.objects.get(pk=instance.pk)
    except Evaluacion.DoesNotExist:
        return
    for f in TRACK_FIELDS['Evaluacion']:
        old_v = getattr(old, f, None)
        new_v = getattr(instance, f, None)
        if str(old_v) != str(new_v):
            _record_change(instance, 'update', field=f, old=old_v, new=new_v)


@receiver(post_save, sender=Evaluacion)
def eval_post_save(sender, instance, created, **kwargs):
    if created:
        _record_change(instance, 'create', new=str(instance))


@receiver(post_delete, sender=Evaluacion)
def eval_post_delete(sender, instance, **kwargs):
    _record_change(instance, 'delete', old=str(instance))


@receiver(pre_save, sender=PuntoVerificacion)
def pv_pre_save(sender, instance, **kwargs):
    if not instance.pk:
        return
    try:
        old = PuntoVerificacion.objects.get(pk=instance.pk)
    except PuntoVerificacion.DoesNotExist:
        return
    for f in TRACK_FIELDS['PuntoVerificacion']:
        old_v = getattr(old, f, None)
        new_v = getattr(instance, f, None)
        if str(old_v) != str(new_v):
            _record_change(instance, 'update', field=f, old=old_v, new=new_v)


@receiver(post_save, sender=PuntoVerificacion)
def pv_post_save(sender, instance, created, **kwargs):
    if created:
        _record_change(instance, 'create', new=str(instance))


@receiver(post_delete, sender=PuntoVerificacion)
def pv_post_delete(sender, instance, **kwargs):
    _record_change(instance, 'delete', old=str(instance))
