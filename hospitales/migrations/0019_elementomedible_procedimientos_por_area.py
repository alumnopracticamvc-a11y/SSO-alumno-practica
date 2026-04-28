# Generated migration for adding procedimientos_por_area field to ElementoMedible

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hospitales', '0018_protocolo_elemento_medible'),
    ]

    operations = [
        migrations.AddField(
            model_name='elementomedible',
            name='procedimientos_por_area',
            field=models.JSONField(blank=True, default=dict, help_text="JSON con áreas/departamentos como claves y procedimientos aplicables como valores. Ej: {'PQ': '1,4,6', 'UPC Ad': '1,2,3,4,5,6'}", verbose_name='Procedimientos Aplicables por Área'),
        ),
    ]
