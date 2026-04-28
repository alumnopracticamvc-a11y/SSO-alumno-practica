from django.db import connection
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = 'Remove multiplicador column from Indicador table'

    def handle(self, *args, **options):
        cursor = connection.cursor()
        try:
            cursor.execute('ALTER TABLE HOSPITALES_INDICADOR DROP COLUMN MULTIPLICADOR')
            self.stdout.write(self.style.SUCCESS('✓ Columna multiplicador removida exitosamente'))
        except Exception as e:
            error_msg = str(e)
            if 'ORA-00904' in error_msg or 'column does not exist' in error_msg or 'no existe' in error_msg:
                self.stdout.write(self.style.SUCCESS('✓ La columna ya no existía'))
            else:
                self.stdout.write(self.style.ERROR(f'Error: {e}'))

