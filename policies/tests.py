from rest_framework.test import APITestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Policy

User = get_user_model()

class PolicyTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="manager", password="pass123")
        cls.policy = Policy.objects.create(title="Old Policy", description="Initial rules", author=cls.user)

    def setUp(self):
        self.client.force_authenticate(user=self.user)

    def test_create_policy(self):
        url = reverse("policy-list")
        data = {"title": "Workplace Safety", "description": "Wear helmets"}
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 201)

    def test_read_policy(self):
        url = reverse("policy-detail", args=[self.policy.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_update_policy(self):
        url = reverse("policy-detail", args=[self.policy.id])
        data = {"title": "Updated Policy", "description": "Updated rules"}
        response = self.client.put(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.policy.refresh_from_db()
        self.assertEqual(self.policy.title, "Updated Policy")

    def test_delete_policy(self):
        url = reverse("policy-detail", args=[self.policy.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)