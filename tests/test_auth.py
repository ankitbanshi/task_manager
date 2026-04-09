from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase


User = get_user_model()


class AuthTests(APITestCase):
    def test_register_user(self):
        url = reverse('register')
        payload = {
            'email': 'user1@example.com',
            'full_name': 'User One',
            'password': 'StrongPass123!',
        }

        response = self.client.post(url, payload, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email='user1@example.com').exists())
        created_user = User.objects.get(email='user1@example.com')
        self.assertEqual(created_user.role, User.Role.USER)

    def test_login_user(self):
        user = User.objects.create_user(
            email='user2@example.com',
            full_name='User Two',
            password='StrongPass123!',
        )
        url = reverse('login')
        payload = {
            'email': user.email,
            'password': 'StrongPass123!',
        }

        response = self.client.post(url, payload, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_inactive_user_cannot_login(self):
        user = User.objects.create_user(
            email='user3@example.com',
            full_name='User Three',
            password='StrongPass123!',
        )
        user.is_active = False
        user.save(update_fields=['is_active'])

        url = reverse('login')
        payload = {
            'email': user.email,
            'password': 'StrongPass123!',
        }

        response = self.client.post(url, payload, format='json')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_admin_can_soft_delete_user(self):
        admin_user = User.objects.create_user(
            email='admin@example.com',
            full_name='Admin User',
            password='StrongPass123!',
            role=User.Role.ADMIN,
            is_staff=True,
        )
        target_user = User.objects.create_user(
            email='target@example.com',
            full_name='Target User',
            password='StrongPass123!',
        )

        self.client.force_authenticate(user=admin_user)
        url = reverse('soft-delete-user', kwargs={'pk': target_user.id})
        response = self.client.patch(url, {}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        target_user.refresh_from_db()
        self.assertFalse(target_user.is_active)
