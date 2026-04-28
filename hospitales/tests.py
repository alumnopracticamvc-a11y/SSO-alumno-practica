from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Hospital, Ambito, Estandar, Evaluacion, PuntoVerificacion

class HospitalModelTest(TestCase):
    def setUp(self):
        self.hospital = Hospital.objects.create(
            nombre="Hospital Test",
            comuna="Comuna Test",
            nivel_complejidad="media",
            numero_acreditaciones=5,
            direccion="Calle Test 123"
        )

    def test_hospital_creation(self):
        self.assertEqual(self.hospital.nombre, "Hospital Test")
        self.assertEqual(self.hospital.nivel_complejidad, "media")
        self.assertEqual(self.hospital.direccion, "Calle Test 123")
        self.assertEqual(self.hospital.numero_acreditaciones, 5)

    def test_hospital_str(self):
        self.assertEqual(str(self.hospital), "Hospital Test")

class EstandarModelTest(TestCase):
    def setUp(self):
        self.ambito = Ambito.objects.create(
            sigla="TEST",
            nombre="Ámbito Test",
            tipo="general",
            orden=1
        )
        self.estandar = Estandar.objects.create(
            ambito=self.ambito,
            componente="TEST-1",
            codigo="TEST-1.1",
            descripcion="Descripción test",
            umbral_cumplimiento="Cumple: ≥ 80%",
            elementos_medibles_legacy="Elemento 1\nElemento 2",
            puntos_verificacion="Punto 1 | Punto 2"
        )

    def test_estandar_creation(self):
        self.assertEqual(self.estandar.codigo, "TEST-1.1")
        self.assertEqual(self.estandar.descripcion, "Descripción test")
        self.assertEqual(self.estandar.ambito.sigla, "TEST")

class EvaluacionModelTest(TestCase):
    def setUp(self):
        self.hospital = Hospital.objects.create(
            nombre="Hospital Test",
            comuna="Comuna Test",
            nivel_complejidad="media"
        )
        self.ambito = Ambito.objects.create(sigla="TEST", nombre="Ámbito Test", tipo="general", orden=1)
        self.estandar = Estandar.objects.create(
            ambito=self.ambito,
            componente="TEST-1",
            codigo="TEST-1.1",
            descripcion="Descripción test",
            umbral_cumplimiento="Cumple: ≥ 80%"
        )
        self.evaluacion = Evaluacion.objects.create(
            hospital=self.hospital,
            estandar=self.estandar,
            porcentaje_avanzado=75.5,
            estado='cumple_parcial',
            observaciones="Observaciones test"
        )

    def test_evaluacion_creation(self):
        self.assertEqual(self.evaluacion.porcentaje_avanzado, 75.5)
        self.assertEqual(self.evaluacion.estado, 'cumple_parcial')
        self.assertEqual(self.evaluacion.hospital.nombre, "Hospital Test")

class PuntoVerificacionModelTest(TestCase):
    def setUp(self):
        self.hospital = Hospital.objects.create(
            nombre="Hospital Test",
            comuna="Comuna Test",
            nivel_complejidad="media"
        )
        self.ambito = Ambito.objects.create(sigla="TEST", nombre="Ámbito Test", tipo="general", orden=1)
        self.estandar = Estandar.objects.create(
            ambito=self.ambito,
            componente="TEST-1",
            codigo="TEST-1.1",
            descripcion="Descripción test",
            umbral_cumplimiento="Cumple: ≥ 80%"
        )
        self.evaluacion = Evaluacion.objects.create(
            hospital=self.hospital,
            estandar=self.estandar
        )
        self.punto = PuntoVerificacion.objects.create(
            evaluacion=self.evaluacion,
            indice=0,
            elemento_index=0,
            texto="Punto test",
            estado='si'
        )

    def test_punto_creation(self):
        self.assertEqual(self.punto.texto, "Punto test")
        self.assertEqual(self.punto.estado, 'si')

class ViewsTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.client.login(username='testuser', password='testpass')
        self.hospital = Hospital.objects.create(
            nombre="Hospital Test",
            comuna="Comuna Test",
            nivel_complejidad="media"
        )
        self.ambito = Ambito.objects.create(sigla="TEST", nombre="Ámbito Test", tipo="general", orden=1)
        self.estandar = Estandar.objects.create(
            ambito=self.ambito,
            componente="TEST-1",
            codigo="TEST-1.1",
            descripcion="Descripción test",
            umbral_cumplimiento="Cumple: ≥ 80%",
            puntos_verificacion="Punto 1 | Punto 2"
        )

    def test_detalle_hospital_view(self):
        url = reverse('detalle_hospital', args=[self.hospital.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hospital Test")

    def test_evaluar_estandar_view_get(self):
        url = reverse('evaluar_estandar', args=[self.hospital.id, self.estandar.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test-1.1")

    def test_evaluar_estandar_view_post(self):
        url = reverse('evaluar_estandar', args=[self.hospital.id, self.estandar.id])
        data = {
            'porcentaje_avanzado': '100.0',
            'observaciones': 'Test observaciones',
            'pv_0_0_si': 'si',
            'pv_0_1_no': 'no'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)  # Redirect after save
        self.evaluacion = Evaluacion.objects.get(hospital=self.hospital, estandar=self.estandar)
        self.assertEqual(self.evaluacion.estado, 'cumple')
