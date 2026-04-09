from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from tasks.models import Task


User = get_user_model()


class TaskTests(APITestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(
            email='admin@example.com',
            full_name='Admin User',
            password='StrongPass123!',
            role=User.Role.ADMIN,
            is_staff=True,
        )
        self.user_one = User.objects.create_user(
            email='user1@example.com',
            full_name='User One',
            password='StrongPass123!',
        )
        self.user_two = User.objects.create_user(
            email='user2@example.com',
            full_name='User Two',
            password='StrongPass123!',
        )

    def test_admin_can_create_task(self):
        self.client.force_authenticate(user=self.admin_user)
        url = reverse('task-list-create')
        payload = {
            'title': 'Build API',
            'description': 'Create task APIs',
            'status': Task.Status.TODO,
            'assigned_to': self.user_one.id,
        }

        response = self.client.post(url, payload, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 1)
        self.assertEqual(Task.objects.first().assigned_to, self.user_one)

    def test_regular_user_sees_only_assigned_tasks(self):
        Task.objects.create(
            title='Task A',
            description='For user one',
            assigned_to=self.user_one,
            status=Task.Status.TODO,
        )
        Task.objects.create(
            title='Task B',
            description='For user two',
            assigned_to=self.user_two,
            status=Task.Status.IN_PROGRESS,
        )

        self.client.force_authenticate(user=self.user_one)
        url = reverse('task-list-create')
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['assigned_to'], self.user_one.id)

    def test_assignee_can_update_own_task_status(self):
        task = Task.objects.create(
            title='Status Task',
            description='Update status',
            assigned_to=self.user_one,
            status=Task.Status.TODO,
        )

        self.client.force_authenticate(user=self.user_one)
        url = reverse('task-status-update', kwargs={'pk': task.id})
        first_response = self.client.patch(
            url,
            {'status': Task.Status.IN_PROGRESS},
            format='json',
        )
        self.assertEqual(first_response.status_code, status.HTTP_200_OK)

        response = self.client.patch(
            url,
            {'status': Task.Status.DONE},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        task.refresh_from_db()
        self.assertEqual(task.status, Task.Status.DONE)

    def test_regular_user_cannot_create_task(self):
        self.client.force_authenticate(user=self.user_one)
        url = reverse('task-list-create')
        payload = {
            'title': 'Not allowed',
            'description': 'User create should fail',
            'status': Task.Status.TODO,
            'assigned_to': self.user_one.id,
        }

        response = self.client.post(url, payload, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_non_assignee_cannot_update_task_status(self):
        task = Task.objects.create(
            title='Restricted Task',
            description='Only assignee can update',
            assigned_to=self.user_one,
            status=Task.Status.TODO,
        )

        self.client.force_authenticate(user=self.user_two)
        url = reverse('task-status-update', kwargs={'pk': task.id})
        response = self.client.patch(url, {'status': Task.Status.DONE}, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        task.refresh_from_db()
        self.assertEqual(task.status, Task.Status.TODO)
