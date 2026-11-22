from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model

from incidents.models import Incident
from policies.models import Policy
from notifications.models import Notification

User = get_user_model()


class DashboardTests(APITestCase):
    def setUp(self):
        # Create a test user and authenticate
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="password123",
            is_staff=True
        )
        self.client.force_authenticate(user=self.user)

        # Create sample data
        Incident.objects.create(title="Test Incident", description="Desc")
        Policy.objects.create(title="Test Policy", description="Desc")
        Notification.objects.create(message="Test Notification")

    def test_dashboard_stats(self):
        url = reverse("dashboard-stats")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        # ✅ Check counts
        self.assertIn("incidents_count", data)
        self.assertIn("policies_count", data)
        self.assertIn("notifications_count", data)
        self.assertIn("staff_count", data)

        self.assertEqual(data["incidents_count"], 1)
        self.assertEqual(data["policies_count"], 1)
        self.assertEqual(data["notifications_count"], 1)
        self.assertEqual(data["staff_count"], 1)

    def test_dashboard_activity(self):
        url = reverse("dashboard-activity")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        activity = response.json()

        # ✅ Ensure activity feed returns items
        self.assertTrue(len(activity) > 0)
        self.assertIn("type", activity[0])
        self.assertIn("message", activity[0])
        self.assertIn("timestamp", activity[0])