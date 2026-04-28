from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import PerfilUsuario

class PerfilUsuarioModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass',
            first_name='Test',
            last_name='User'
        )
        self.perfil = PerfilUsuario.objects.get(usuario=self.user)

    def test_perfil_creation_via_signal(self):
        self.assertEqual(self.perfil.usuario, self.user)
        self.assertEqual(self.perfil.rol, 'visor')  # default

    def test_perfil_str(self):
        self.assertEqual(str(self.perfil), 'testuser - Visor')

    def test_perfil_update(self):
        self.perfil.rol = 'admin'
        self.perfil.telefono = '123456789'
        self.perfil.institucion = 'Test Inst'
        self.perfil.save()
        self.assertEqual(self.perfil.rol, 'admin')
        self.assertEqual(self.perfil.telefono, '123456789')

class ViewsTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.client.login(username='testuser', password='testpass')

    def test_login_view_get(self):
        self.client.logout()
        url = reverse('login')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'usuarios/login.html')

    def test_login_view_post_success(self):
        self.client.logout()
        url = reverse('login')
        data = {'username': 'testuser', 'password': 'testpass'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)  # redirect
        self.assertRedirects(response, reverse('lista_hospitales'))

    def test_register_view_get(self):
        self.client.logout()
        url = reverse('register')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'usuarios/register.html')

    def test_logout_view(self):
        url = reverse('logout')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('login'))

    def test_perfil_view(self):
        url = reverse('perfil')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'usuarios/perfil.html')

    def test_cambiar_password_view_get(self):
        url = reverse('cambiar_password')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'usuarios/cambiar_password.html')

    def test_editar_perfil_view_get(self):
        url = reverse('editar_perfil')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'usuarios/editar_perfil.html')
