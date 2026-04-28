# Generated migration: Use OracleJSONField for procedimientos_por_area

from django.db import migrations
from hospitales.fields import OracleJSONField


class Migration(migrations.Migration):

    dependencies = [
        ('hospitales', '0025_protocolo_archivo_indicadores'),
    ]

    operations = [
        migrations.AlterField(
            model_name='elementomedible',
            name='procedimientos_por_area',
            field=OracleJSONField(blank=True, default=dict, help_text="JSON con áreas/departamentos como claves y procedimientos aplicables como valores. Ej: {'PQ': '1,4,6', 'UPC Ad': '1,2,3,4,5,6'}", verbose_name='Procedimientos Aplicables por Área'),
        ),
    ]
