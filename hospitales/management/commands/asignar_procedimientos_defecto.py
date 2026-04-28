"""
Management command para asignar procedimientos por defecto a protocolos
que tienen elemento_medible pero sin procedimiento asignado.

Esto es útil para protocolos importados o legados que necesitan 
ahora especificar el procedimiento (3.3.1, 3.3.2, etc.)
"""

from django.core.management.base import BaseCommand
from hospitales.models import Protocolo, ElementoMedibleProcedimiento


class Command(BaseCommand):
    help = 'Asigna el procedimiento #1 por defecto a protocolos sin procedimiento'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Solo muestra qué se haría sin modificar base de datos'
        )
        parser.add_argument(
            '--procedimiento-numero',
            type=int,
            default=1,
            help='Número de procedimiento a asignar (1-6, default: 1)'
        )

    def handle(self, *args, **options):
        dry_run = options.get('dry_run', False)
        procedimiento_numero = options.get('procedimiento_numero', 1)

        # Validar que el número esté entre 1 y 6
        if procedimiento_numero < 1 or procedimiento_numero > 6:
            self.stdout.write(
                self.style.ERROR(
                    f"❌ El número de procedimiento debe estar entre 1 y 6. "
                    f"Recibido: {procedimiento_numero}"
                )
            )
            return

        # Buscar protocolos que tienen elemento_medible pero NO procedimiento
        protocolos_sin_procedimiento = Protocolo.objects.filter(
            elemento_medible__isnull=False,
            procedimiento__isnull=True
        )

        cantidad = protocolos_sin_procedimiento.count()

        if cantidad == 0:
            self.stdout.write(
                self.style.SUCCESS(
                    "✅ No hay protocolos sin procedimiento asignado."
                )
            )
            return

        self.stdout.write(
            self.style.WARNING(
                f"\n📋 Se encontraron {cantidad} protocolo(s) "
                f"sin procedimiento asignado.\n"
            )
        )

        # Procesar cada protocolo
        actualizados = 0
        errores = 0

        for protocolo in protocolos_sin_procedimiento:
            try:
                # Buscar el procedimiento para este elemento medible
                procedimiento = ElementoMedibleProcedimiento.objects.get(
                    elemento_medible=protocolo.elemento_medible,
                    numero_procedimiento=procedimiento_numero,
                    activo=True
                )

                self.stdout.write(
                    f"  📌 {protocolo.id}: {protocolo.titulo}"
                )
                self.stdout.write(
                    f"     Elemento: {protocolo.elemento_medible.get_codigo_elemento()}"
                )
                self.stdout.write(
                    f"     Asignar: {procedimiento.get_codigo_sin_elemento_medible()}"
                )

                if not dry_run:
                    protocolo.procedimiento = procedimiento
                    protocolo.save()
                    self.stdout.write(
                        self.style.SUCCESS(f"     ✅ Asignado")
                    )
                    actualizados += 1
                else:
                    self.stdout.write(
                        self.style.SUCCESS(f"     (DRY-RUN: se asignaría)")
                    )
                    actualizados += 1

            except ElementoMedibleProcedimiento.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(
                        f"  ❌ {protocolo.id}: {protocolo.titulo}"
                    )
                )
                self.stdout.write(
                    f"     Elemento: {protocolo.elemento_medible.get_codigo_elemento()}"
                )
                self.stdout.write(
                    f"     Error: No existe procedimiento #{procedimiento_numero} "
                    f"para este elemento"
                )
                errores += 1

        # Resumen
        self.stdout.write("\n" + "="*60)
        if dry_run:
            self.stdout.write(
                self.style.SUCCESS(
                    f"✅ DRY-RUN: Se procesarían {actualizados} protocolo(s)"
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f"✅ Completado: {actualizados} protocolo(s) actualizado(s)"
                )
            )

        if errores > 0:
            self.stdout.write(
                self.style.ERROR(
                    f"❌ Errores: {errores} protocolo(s) con problemas"
                )
            )

        self.stdout.write("="*60 + "\n")
