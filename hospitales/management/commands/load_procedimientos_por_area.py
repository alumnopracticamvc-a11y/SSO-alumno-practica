#!/usr/bin/env python
"""
Management command to load procedimientos_por_area data into ElementoMedible
Usage: python manage.py load_procedimientos_por_area
"""

from django.core.management.base import BaseCommand
from hospitales.models import ElementoMedible, Estandar

class Command(BaseCommand):
    help = 'Carga los datos de procedimientos por área/departamento en los ElementoMedible'

    # Datos proporcionados por el usuario
    PROCEDIMIENTOS_DATA = {
        'GCL': {
            '1.2': {  # Elemento Medible N°1
                'PQ': '1,4,6',
                'UPC Ad': '1,2,3,4,5,6',
                'UPC Ped': '1,2,3,4,5,6',
                'UPC Neo': '1,2,3,4,5,6,7',
                'Med': '1,2,3,4,5,6',
                'Ped': '1,2,3,4,5,6',
                'Neo': '4,5,6,7',
                'Obst-gine': '1,4,6',
                'URG': '1,4,6',
                'Vacunatorio': '7',
            },
            '1.12': {  # Elemento Medible N°1
                'Dirección o gerencia del prestador': '1,2,3,4',
                'PQ': '1,4',
                'UPC Ad': '3,4',
                'UPC Ped': '2',
                'UPC Neo': '1',
                'Med': '3',
                'Ped': '2',
                'Neo': '1',
            },
            '2.2': {  # Elemento Medible N°1
                'Dirección o gerencia del prestador': '1,2,3',
                'PRO Endoscopicos': '1,2',
                'UPC Ad': '1,2,3',
                'UPC Ped': '1,2,3',
                'Med': '1,2,3',
                'Ped': '1,2,3',
                'Cir. Adulto': '1,2,3',
                'Obst-gine': '1,2',
                'URG': '1,2',
            },
            '3.3': {  # Elemento Medible N°1
                'PQ': '1,2,3,5,6',
                'Med': '1,2,5,6',
                'Cir. Ad': '1,2,3,5,6',
                'Cir. Infant': '1,2,3,5,6',
                'Ped': '1,2,5,6',
                'Neo': '1,2,5,6',
                'Obst-gine': '1,2,3,4,5,6',
                'APD': '1,2,5,6',
                'APQ': '1,2,5,6',
                'URG': '1,2,5,6',
                'Dental': '1,6',
            },
        },
        'RH': {
            '4.2': {  # Elemento Medible N°1
                'Dirección o gerencia del prestador': '1,2,3',
                'PQ': '1',
                'UPC Ad': '1',
                'Med': '1,2',
                'Obst-gine': '1',
                'URG': '1',
                'Dental': '1',
                'Toma de muestras': '1',
                'APF': '2',
                'APQ': '2',
                'APR': '3',
            },
        },
        'API': {
            '1.3': {  # Elemento Medible N°1
                'Servicio de Imagenología': '1,2',
                'UPC Adulto': '1',
                'Medicina': '1,2',
                'URG': '1',
            },
        },
    }

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Iniciando carga de procedimientos por área...'))
        
        total_updated = 0
        
        for ambito_sigla, estandares_dict in self.PROCEDIMIENTOS_DATA.items():
            for codigo_estandar, elementos_dict in estandares_dict.items():
                # Construir el código completo del estándar (ej: GCL-1.2)
                full_codigo = f"{ambito_sigla}-{codigo_estandar}"
                
                # Buscar el estándar
                try:
                    estandar = Estandar.objects.get(codigo=full_codigo)
                    self.stdout.write(f"  Encontrado: {full_codigo}")
                except Estandar.DoesNotExist:
                    self.stdout.write(self.style.WARNING(f"  ⚠️  No encontrado: {full_codigo}"))
                    continue
                
                # Actualizar elemento medible (en este caso solo elemento 1)
                try:
                    elemento = ElementoMedible.objects.get(
                        estandar=estandar,
                        orden=1  # Solo elemento medible N°1
                    )
                    
                    # Actualizar el campo JSON con el dict completo (no iterar sobre items)
                    elemento.procedimientos_por_area = elementos_dict
                    elemento.save()
                    
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"    ✓ {full_codigo} Elemento 1: {len(elementos_dict)} áreas cargadas"
                        )
                    )
                    total_updated += 1
                    
                except ElementoMedible.DoesNotExist:
                    self.stdout.write(
                        self.style.WARNING(
                            f"    ⚠️  No encontrado: {full_codigo} - Elemento 1"
                        )
                    )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\n✅ Processo completado!\n'
                f'   Total de elementos medibles actualizados: {total_updated}'
            )
        )
