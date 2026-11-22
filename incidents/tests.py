from rest_framework.test import APITestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Incident

User = get_user_model()

class IncidentTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="reporter", password="pass123")
        cls.incident = Incident.objects.create(title="Old Incident", description="Initial hazard", reported_by=cls.user)

    def setUp(self):
        self.client.force_authenticate(user=self.user)

    def test_create_incident(self):
        url = reverse("incident-list")
        data = {"title": "Fire Hazard", "description": "Smoke detected"}
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 201)

    def test_read_incident(self):
        url = reverse("incident-detail", args=[self.incident.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_update_incident(self):
        url = reverse("incident-detail", args=[self.incident.id])
        data = {"title": "Updated Incident", "description": "Updated hazard"}
        response = self.client.put(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.incident.refresh_from_db()
        self.assertEqual(self.incident.title, "Updated Incident")

    def test_delete_incident(self):
        url = reverse("incident-detail", args=[self.incident.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)