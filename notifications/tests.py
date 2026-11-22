from rest_framework.test import APITestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Notification

User = get_user_model()

class NotificationTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="employee", password="pass123")
        cls.notification = Notification.objects.create(user=cls.user, message="Old message")

    def setUp(self):
        self.client.force_authenticate(user=self.user)

    def test_create_notification(self):
        url = reverse("notification-list")
        data = {"message": "System update scheduled"}
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 201)

    def test_read_notification(self):
        url = reverse("notification-detail", args=[self.notification.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_update_notification(self):
        url = reverse("notification-detail", args=[self.notification.id])
        data = {"message": "Updated message", "is_read": True}
        response = self.client.put(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.notification.refresh_from_db()
        self.assertEqual(self.notification.message, "Updated message")

    def test_delete_notification(self):
        url = reverse("notification-detail", args=[self.notification.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)