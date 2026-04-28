"""
Script para poblar la tabla MandatoryStandard con los estándares obligatorios.
Ejecutar con: python manage.py < populate_mandatory_standards.py
"""

from django.core.management.base import BaseCommand
from hospitales.models import MandatoryStandard, Estandar


class Command(BaseCommand):
    help = 'Pobla la tabla MandatoryStandard con estándares obligatorios por complejidad'

    def handle(self, *args, **options):
        # Estándares obligatorios para hospitales de complejidad BAJA
        baja_codes = [
            'DP-1.1', 'DP-2.1', 'CAL-1.1', 'GCL-1.1', 'GCL-1.12', 'GCL-3.1',
            'AOC-1.1', 'AOC-2.1', 'RH-1.1', 'RH-1.2', 'REG-1.1', 'INS-3.2'
        ]
        
        # Estándares obligatorios para hospitales de complejidad MEDIA y ALTA
        media_alta_codes = [
            'DP-2.1', 'CAL-1.1', 'CAL-1.2', 'GCL-1.1', 'GCL-1.5', 'GCL-1.7', 'GCL-1.11', 'GCL-1.12',
            'GCL-2.1', 'GCL-2.2', 'GCL-3.2', 'GCL-3.3', 'AOC-1.1', 'AOC-1.2', 'AOC-1.3',
            'RH-1.1', 'RH-1.2', 'REG-1.1', 'EQ-2.1', 'INS-1.1', 'APL-1.4', 'APL-1.5',
            'APF-1.3', 'APE-1.2', 'APE-1.3', 'APD-1.2', 'APQ-1.3', 'API-1.2', 'APDs-1.2'
        ]
        
        created_count = 0
        error_count = 0
        
        # Procesar Baja
        self.stdout.write(self.style.WARNING('Procesando estándares para BAJA complejidad...'))
        for codigo in baja_codes:
            try:
                estandar = Estandar.objects.get(codigo=codigo)
                obj, created = MandatoryStandard.objects.get_or_create(
                    complejidad='baja',
                    estandar=estandar
                )
                if created:
                    created_count += 1
                    self.stdout.write(f"  ✓ {codigo}")
                else:
                    self.stdout.write(f"  - {codigo} (ya existe)")
            except Estandar.DoesNotExist:
                error_count += 1
                self.stdout.write(self.style.ERROR(f"  ✗ {codigo} (NO ENCONTRADO en BD)"))
        
        # Procesar Media
        self.stdout.write(self.style.WARNING('Procesando estándares para MEDIA complejidad...'))
        for codigo in media_alta_codes:
            try:
                estandar = Estandar.objects.get(codigo=codigo)
                obj, created = MandatoryStandard.objects.get_or_create(
                    complejidad='media',
                    estandar=estandar
                )
                if created:
                    created_count += 1
                    self.stdout.write(f"  ✓ {codigo}")
                else:
                    self.stdout.write(f"  - {codigo} (ya existe)")
            except Estandar.DoesNotExist:
                error_count += 1
                self.stdout.write(self.style.ERROR(f"  ✗ {codigo} (NO ENCONTRADO en BD)"))
        
        # Procesar Alta
        self.stdout.write(self.style.WARNING('Procesando estándares para ALTA complejidad...'))
        for codigo in media_alta_codes:
            try:
                estandar = Estandar.objects.get(codigo=codigo)
                obj, created = MandatoryStandard.objects.get_or_create(
                    complejidad='alta',
                    estandar=estandar
                )
                if created:
                    created_count += 1
                    self.stdout.write(f"  ✓ {codigo}")
                else:
                    self.stdout.write(f"  - {codigo} (ya existe)")
            except Estandar.DoesNotExist:
                error_count += 1
                self.stdout.write(self.style.ERROR(f"  ✗ {codigo} (NO ENCONTRADO en BD)"))
        
        self.stdout.write(self.style.SUCCESS(f'\n✅ Operación completada!'))
        self.stdout.write(f'  Creados: {created_count}')
        self.stdout.write(f'  Errores: {error_count}')
