"""
PRUEBAS UNITARIAS - FASE 1 (CRÍTICA)
Sistema de Calidad Hospitalaria - Abril 2026

Tests para:
1. ID Generation (ORA-01400 Prevention)
2. Restricciones Únicas (Duplicados - ORA-00001 Prevention)
3. Integridad Referencial (Cascadas correctas)
"""

from django.test import TestCase, TransactionTestCase
from django.db import IntegrityError
from django.contrib.auth.models import User
from datetime import date, timedelta
from decimal import Decimal
import django

# Import factories
from .factories import (
    HospitalFactory, AmbitoFactory, EstandarFactory, EvaluacionFactory,
    IndicadorFactory, EvaluacionIndicadorFactory, ObservacionProtocoloFactory,
    ProyectoFactory, MandatoryStandardFactory, UserFactory
)

# Import models
from .models import (
    Hospital, Ambito, Estandar, Evaluacion, Indicador, 
    EvaluacionIndicador, ObservacionProtocolo, Protocolo,
    MandatoryStandard
)


# =============================================================================
# AREA 1: GENERACIÓN DE IDS (ORA-01400 PREVENTION)
# =============================================================================

class TestIDGenerationPhase1(TransactionTestCase):
    """Tests para verificar que los IDs se generan automáticamente desde secuencias Oracle"""
    
    databases = {'default'}
    
    def test_observacion_protocolo_id_auto_generated(self):
        """
        Test 1.1: ObservacionProtocolo ID Generation
        Verifica que ObservacionProtocolo.save() genera ID automáticamente
        """
        protocolo = ProyectoFactory()
        usuario = UserFactory()
        
        # Crear sin especificar ID
        observacion = ObservacionProtocolo(
            protocolo=protocolo,
            estado_anterior='borrador',
            estado_nuevo='aprobado',
            observacion='Prueba de generación de ID',
            registrado_por=usuario
        )
        
        # Antes de save(), ID debe ser None
        self.assertIsNone(observacion.id)
        
        # Save debe generar ID automáticamente
        observacion.save()
        
        # Después de save(), ID debe existir
        self.assertIsNotNone(observacion.id)
        self.assertIsInstance(observacion.id, int)
        self.assertGreater(observacion.id, 0)
        
        # Verificar que se guardó en la BD
        observacion_recuperada = ObservacionProtocolo.objects.get(id=observacion.id)
        self.assertEqual(observacion_recuperada.id, observacion.id)
    
    def test_indicador_id_auto_generated(self):
        """
        Test 1.2: Indicador ID Generation
        Verifica que Indicador.save() genera ID desde hospitales_indicador_id_seq
        """
        hospital = HospitalFactory()
        
        indicador = Indicador(
            hospital=hospital,
            nombre='Indicador Test ID',
            codigo='TEST-IND-001',
            umbral_cumplimiento=Decimal('80.00'),
            periodicidad='mensual'
        )
        
        self.assertIsNone(indicador.id)
        indicador.save()
        self.assertIsNotNone(indicador.id)
        self.assertGreater(indicador.id, 0)
        
        # IDs deben começar en 1000
        self.assertGreaterEqual(indicador.id, 1000)
    
    def test_evaluacion_indicador_id_auto_generated(self):
        """
        Test 1.3: EvaluacionIndicador ID Generation
        Verifica que EvaluacionIndicador.save() genera ID correctamente
        """
        indicador = IndicadorFactory()
        hospital = HospitalFactory()
        
        evaluacion = EvaluacionIndicador(
            indicador=indicador,
            hospital=hospital,
            fecha_evaluacion=date.today(),
            numerador=85,
            denominador=100,
            evaluador=UserFactory()
        )
        
        self.assertIsNone(evaluacion.id)
        evaluacion.save()
        self.assertIsNotNone(evaluacion.id)
        self.assertIsInstance(evaluacion.id, int)
        self.assertGreater(evaluacion.id, 0)
    
    def test_multiple_ids_are_unique_and_incremental(self):
        """
        Test 1.4: Múltiples IDs son únicos e incrementales
        Verifica que no hay conflictos de ID al crear múltiples registros
        """
        protocolo = ProyectoFactory()
        usuario = UserFactory()
        
        ids = []
        for i in range(5):
            observacion = ObservacionProtocolo(
                protocolo=protocolo,
                estado_anterior='borrador',
                estado_nuevo='aprobado',
                observacion=f'Observación {i}',
                registrado_por=usuario
            )
            observacion.save()
            ids.append(observacion.id)
        
        # Todos los IDs deben ser únicos
        self.assertEqual(len(ids), len(set(ids)))
        
        # IDs deben estar en orden (incrementales)
        for i in range(1, len(ids)):
            self.assertGreater(ids[i], ids[i-1])


# =============================================================================
# AREA 2: RESTRICCIONES ÚNICAS - DUPLICADOS (ORA-00001 PREVENTION)
# =============================================================================

class TestUniqueConstraintsPhase1(TransactionTestCase):
    """Tests para verificar que las restricciones únicas funcionan correctamente"""
    
    databases = {'default'}
    
    def test_evaluacion_indicador_duplicate_update_or_create(self):
        """
        Test 2.1: EvaluacionIndicador Duplicate - Update or Create
        Verifica que intenta crear evaluación duplicada, se actualiza en lugar de error
        """
        indicador = IndicadorFactory()
        hospital = HospitalFactory()
        fecha = date.today()
        
        # Crear primera evaluación
        ev1, created1 = EvaluacionIndicador.objects.update_or_create(
            indicador=indicador,
            hospital=hospital,
            fecha_evaluacion=fecha,
            defaults={
                'numerador': 80,
                'denominador': 100,
                'evaluador': UserFactory()
            }
        )
        
        self.assertTrue(created1)
        self.assertEqual(ev1.numerador, 80)
        
        # Intentar crear duplicada - debe actualizar
        ev2, created2 = EvaluacionIndicador.objects.update_or_create(
            indicador=indicador,
            hospital=hospital,
            fecha_evaluacion=fecha,
            defaults={
                'numerador': 90,
                'denominador': 100,
                'evaluador': UserFactory()
            }
        )
        
        self.assertFalse(created2)  # No se creó, se actualizó
        self.assertEqual(ev2.id, ev1.id)  # Mismo objeto
        self.assertEqual(ev2.numerador, 90)  # Valor actualizado
        
        # Debe haber solo 1 registro
        count = EvaluacionIndicador.objects.filter(
            indicador=indicador,
            hospital=hospital,
            fecha_evaluacion=fecha
        ).count()
        self.assertEqual(count, 1)
    
    def test_evaluacion_indicador_first_creation_single_record(self):
        """
        Test 2.2: EvaluacionIndicador Primera Creación
        Verifica que primera evaluación crea nuevo registro (no intenta actualizar)
        """
        indicador = IndicadorFactory()
        hospital = HospitalFactory()
        
        evaluacion, created = EvaluacionIndicador.objects.update_or_create(
            indicador=indicador,
            hospital=hospital,
            fecha_evaluacion=date.today(),
            defaults={
                'numerador': 85,
                'denominador': 100,
                'evaluador': UserFactory()
            }
        )
        
        self.assertTrue(created)
        self.assertEqual(EvaluacionIndicador.objects.filter(
            indicador=indicador,
            hospital=hospital
        ).count(), 1)
    
    def test_hospital_nombre_unique_constraint(self):
        """
        Test 2.3: Hospital Nombre Unique Constraint
        Verifica que no se puede crear 2 hospitales con mismo nombre
        """
        nombre = 'Hospital Regional de Test'
        
        Hospital.objects.create(
            nombre=nombre,
            comuna='Comuna 1',
            nivel_complejidad='alta'
        )
        
        # Intentar crear otro con mismo nombre debe fallar
        with self.assertRaises(IntegrityError):
            Hospital.objects.create(
                nombre=nombre,
                comuna='Comuna 2',
                nivel_complejidad='alta'
            )
    
    def test_mandatory_standard_no_duplicates(self):
        """
        Test 2.4: MandatoryStandard No Duplicates
        Verifica restricción unique_together(complejidad, estandar)
        """
        estandar = EstandarFactory()
        complejidad = 'alta'
        
        # Crear primero
        MandatoryStandardFactory(
            complejidad=complejidad,
            estandar=estandar
        )
        
        # Intentar crear duplicado debe fallar
        with self.assertRaises(IntegrityError):
            MandatoryStandardFactory(
                complejidad=complejidad,
                estandar=estandar
            )


# =============================================================================
# AREA 3: INTEGRIDAD REFERENCIAL (CASCADAS)
# =============================================================================

class TestReferentialIntegrityPhase1(TransactionTestCase):
    """Tests para verificar que las cascadas y relaciones funcionan correctamente"""
    
    databases = {'default'}
    
    def test_protocolo_deletion_cascades_observaciones(self):
        """
        Test 3.1: Protocolo Deletion - Cascade Observaciones
        Verifica que al eliminar Protocolo, se eliminan ObservacionProtocolo asociadas (CASCADE)
        """
        protocolo = ProyectoFactory()
        usuario = UserFactory()
        
        # Crear observaciones asociadas
        for i in range(3):
            ObservacionProtocoloFactory(
                protocolo=protocolo,
                registrado_por=usuario
            )
        
        self.assertEqual(ObservacionProtocolo.objects.filter(protocolo=protocolo).count(), 3)
        
        protocolo_id = protocolo.id
        protocolo.delete()
        
        # Después de eliminar protocolo, las observaciones deben eliminarse también
        self.assertEqual(Protocolo.objects.filter(id=protocolo_id).count(), 0)
        self.assertEqual(ObservacionProtocolo.objects.filter(protocolo_id=protocolo_id).count(), 0)
    
    def test_evaluacio_indicador_user_deletion_preserves_data(self):
        """
        Test 3.2: User Deletion - EvaluacionIndicador Preservada (SET_NULL)
        Verifica que al eliminar usuario evaluador, las evaluaciones se preservan con evaluador=NULL
        """
        usuario = UserFactory()
        indicador = IndicadorFactory()
        hospital = HospitalFactory()
        
        # Crear evaluación con el usuario
        evaluacion = EvaluacionIndicadorFactory(
            indicador=indicador,
            hospital=hospital,
            evaluador=usuario
        )
        
        self.assertEqual(evaluacion.evaluador.id, usuario.id)
        
        usuario_id = usuario.id
        usuario.delete()
        
        # Evaluación debe preservarse pero evaluador=NULL
        evaluacion.refresh_from_db()
        self.assertIsNone(evaluacion.evaluador)
        self.assertEqual(EvaluacionIndicador.objects.filter(id=evaluacion.id).count(), 1)
    
    def test_hospital_soft_delete_activo_flag(self):
        """
        Test 3.3: Hospital Soft Delete - Activo Flag
        Verifica que se puede desactivar hospital sin eliminar datos asociados
        """
        hospital = HospitalFactory(activo=True)
        evaluaciones = [EvaluacionFactory(hospital=hospital) for _ in range(3)]
        
        self.assertTrue(hospital.activo)
        self.assertEqual(Evaluacion.objects.filter(hospital=hospital).count(), 3)
        
        # Soft delete
        hospital.activo = False
        hospital.save()
        
        # Hospital desactivado pero datos preservados
        self.assertFalse(hospital.activo)
        self.assertEqual(Evaluacion.objects.filter(hospital=hospital).count(), 3)


# =============================================================================
# TESTS ADICIONALES: CÁLCULOS AUTOMÁTICOS
# =============================================================================

class TestAutoCalculationsPhase1(TestCase):
    """Verificar que los cálculos automáticos funcionan correctamente"""
    
    def test_evaluacion_indicador_auto_calculates_valores(self):
        """
        Test 4.1: EvaluacionIndicador Auto-Calculations
        Verifica que save() auto-calcula valor_calculado, cumple, diferencia
        """
        indicador = IndicadorFactory(umbral_cumplimiento=Decimal('80.00'))
        hospital = HospitalFactory()
        
        evaluacion = EvaluacionIndicador(
            indicador=indicador,
            hospital=hospital,
            fecha_evaluacion=date.today(),
            numerador=85,
            denominador=100
        )
        
        evaluacion.save()
        
        # Verificar cálculos automáticos
        self.assertEqual(evaluacion.valor_calculado, Decimal('85.00'))
        self.assertTrue(evaluacion.cumple)  # 85 >= 80
        self.assertEqual(evaluacion.diferencia, Decimal('5.00'))  # 85 - 80
    
    def test_evaluacion_indicador_proxima_revision_calculation(self):
        """
        Test 4.2: Indicador Próxima Revisión
        Verifica que proxima_revision se calcula según periodicidad
        """
        fecha_base = date(2026, 4, 14)
        
        for periodicidad, expected_delta_days in [
            ('semanal', 7),
            ('mensual', 30),  # Aproximado
        ]:
            indicador = IndicadorFactory(periodicidad=periodicidad)
            
            evaluacion = EvaluacionIndicador(
                indicador=indicador,
                hospital=HospitalFactory(),
                fecha_evaluacion=fecha_base,
                numerador=85,
                denominador=100
            )
            
            evaluacion.save()
            
            # proxima_revision debe ser mayor que fecha_evaluacion
            self.assertGreater(evaluacion.proxima_revision, fecha_base)
            
            if periodicidad == 'semanal':
                expected_date = fecha_base + timedelta(weeks=1)
                self.assertEqual(evaluacion.proxima_revision, expected_date)

