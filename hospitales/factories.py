"""
Factory Boy fixtures para tests unitarios
Genera data consistente y reutilizable para pruebas
"""
import factory
from factory import Faker
from datetime import date, timedelta
from django.contrib.auth.models import User
from decimal import Decimal
import random
from .models import (
    Hospital, Ambito, Estandar, Evaluacion, Protocolo, 
    ElementoMedible, Indicador, EvaluacionIndicador, 
    ObservacionProtocolo, MandatoryStandard
)


class UserFactory(factory.django.DjangoModelFactory):
    """Factory para crear usuarios de prueba"""
    class Meta:
        model = User
    
    username = factory.Sequence(lambda n: f'user{n}')
    email = factory.Faker('email')
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    is_active = True


class HospitalFactory(factory.django.DjangoModelFactory):
    """Factory para crear hospitales"""
    class Meta:
        model = Hospital
    
    nombre = factory.Sequence(lambda n: f'Hospital Test {n}')
    comuna = factory.Faker('city')
    nivel_complejidad = factory.LazyFunction(lambda: random.choice(['baja', 'media', 'alta']))
    codigo_deis = factory.Sequence(lambda n: f'DEIS{n:04d}')
    numero_acreditaciones = factory.Faker('random_int', min=0, max=10)
    direccion = factory.Faker('street_address')
    activo = True


class AmbitoFactory(factory.django.DjangoModelFactory):
    """Factory para crear ámbitos"""
    class Meta:
        model = Ambito
    
    nombre = factory.Sequence(lambda n: f'Ámbito Test {n}')
    sigla = factory.Sequence(lambda n: f'AMB{n}')
    tipo = 'general'
    orden = factory.Sequence(lambda n: n + 1)
    hospital = None


class EstandarFactory(factory.django.DjangoModelFactory):
    """Factory para crear estándares"""
    class Meta:
        model = Estandar
    
    ambito = factory.SubFactory(AmbitoFactory)
    componente = factory.Sequence(lambda n: f'COMP-{n}')
    codigo = factory.Sequence(lambda n: f'EST-{n}.1')
    descripcion = factory.Faker('text', max_nb_chars=100)
    umbral_cumplimiento = '≥ 80%'
    orden = factory.Sequence(lambda n: n)
    elementos_medibles_legacy = 'Elemento 1\nElemento 2'
    puntos_verificacion = 'Punto 1 | Punto 2'
    obligatorio = True


class EvaluacionFactory(factory.django.DjangoModelFactory):
    """Factory para crear evaluaciones de estándares"""
    class Meta:
        model = Evaluacion
    
    hospital = factory.SubFactory(HospitalFactory)
    estandar = factory.SubFactory(EstandarFactory)
    evaluador = factory.SubFactory(UserFactory)
    fecha_evaluacion = date.today()
    porcentaje_avanzado = Decimal('85.00')
    estado = 'cumple'
    observaciones = 'Observación de test'
    elementos_medibles = 'Prueba elemento'


class ProyectoFactory(factory.django.DjangoModelFactory):
    """Factory para crear protocolos"""
    class Meta:
        model = Protocolo
    
    hospital = factory.SubFactory(HospitalFactory)
    titulo = factory.Faker('sentence')
    fecha_carga = date.today()
    estado = 'aprobado'
    activo = True
    ambito = factory.SubFactory(AmbitoFactory)


class IndicadorFactory(factory.django.DjangoModelFactory):
    """Factory para crear indicadores"""
    class Meta:
        model = Indicador
    
    hospital = factory.SubFactory(HospitalFactory)
    nombre = factory.Sequence(lambda n: f'Indicador Test {n}')
    descripcion = factory.Faker('text', max_nb_chars=100)
    codigo = factory.Sequence(lambda n: f'IND-{n}')
    umbral_cumplimiento = Decimal('80.00')
    periodicidad = 'mensual'
    activo = True


class EvaluacionIndicadorFactory(factory.django.DjangoModelFactory):
    """Factory para crear evaluaciones de indicadores"""
    class Meta:
        model = EvaluacionIndicador
    
    indicador = factory.SubFactory(IndicadorFactory)
    hospital = factory.SubFactory(HospitalFactory)
    fecha_evaluacion = date.today()
    numerador = 85
    denominador = 100
    observaciones = 'Observación test'
    evaluador = factory.SubFactory(UserFactory)


class ObservacionProtocoloFactory(factory.django.DjangoModelFactory):
    """Factory para crear observaciones de protocolo"""
    class Meta:
        model = ObservacionProtocolo
    
    protocolo = factory.SubFactory(ProyectoFactory)
    estado_anterior = 'borrador'
    estado_nuevo = 'aprobado'
    observacion = factory.Faker('text', max_nb_chars=100)
    registrado_por = factory.SubFactory(UserFactory)


class MandatoryStandardFactory(factory.django.DjangoModelFactory):
    """Factory para crear estándares obligatorios"""
    class Meta:
        model = MandatoryStandard
    
    complejidad = factory.LazyFunction(lambda: random.choice(['baja', 'media', 'alta']))
    estandar = factory.SubFactory(EstandarFactory)
    activo = True
