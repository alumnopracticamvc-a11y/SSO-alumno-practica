# Generated migration for adding elemento_medible FK to Protocolo

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('hospitales', '0017_protocolo_ambito_protocolo_estandar'),
    ]

    operations = [
        migrations.AddField(
            model_name='protocolo',
            name='elemento_medible',
            field=models.ForeignKey(blank=True, help_text='Si se especifica, el protocolo aplica a este sub-elemento específico', null=True, on_delete=django.db.models.deletion.SET_NULL, to='hospitales.elementomedible', verbose_name='Elemento Medible'),
        ),
    ]
