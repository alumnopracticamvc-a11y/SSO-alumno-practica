# Generated migration to add archivo_indicadores field to Protocolo model

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hospitales', '0024_add_protocolo_estado_workflow'),
    ]

    operations = [
        migrations.AddField(
            model_name='protocolo',
            name='archivo_indicadores',
            field=models.FileField(blank=True, help_text='Archivo con indicadores del protocolo (PDF, Word, Excel u otros)', null=True, upload_to='protocolos/indicadores/%Y/%m/%d/', verbose_name='Archivo de Indicadores'),
        ),
    ]
