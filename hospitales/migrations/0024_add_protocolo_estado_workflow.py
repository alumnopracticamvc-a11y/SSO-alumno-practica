# Generated manually on 2026-03-26
# Added estado field to Protocolo model for FASE 2: Protocol Status Workflow

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hospitales', '0023_add_protocolo_procedimiento'),
    ]

    operations = [
        migrations.AddField(
            model_name='protocolo',
            name='estado',
            field=models.CharField(
                max_length=20,
                choices=[
                    ('borrador', 'Borrador'),
                    ('en_revision', 'En Revisión'),
                    ('aprobado', 'Aprobado'),
                ],
                default='borrador',
                verbose_name='Estado del Protocolo',
                help_text='Flujo: Borrador → En Revisión → Aprobado. Solo Admin/Evaluador pueden cambiar estado.'
            ),
        ),
    ]
