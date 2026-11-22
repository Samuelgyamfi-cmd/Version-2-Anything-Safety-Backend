from rest_framework.test import APITestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Category, Post

User = get_user_model()

class BlogTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="tester", password="pass123")
        cls.category = Category.objects.create(name="Safety", description="Safety posts")
        cls.post = Post.objects.create(title="Old Post", content="Initial content", author=cls.user, category=cls.category)

    def setUp(self):
        self.client.force_authenticate(user=self.user)

    def test_create_post(self):
        url = reverse("post-list")
        data = {"title": "First Post", "content": "Hello world", "category_id": self.category.id}
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, 201)

    def test_read_post(self):
        url = reverse("post-detail", args=[self.post.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_update_post(self):
        url = reverse("post-detail", args=[self.post.id])
        data = {"title": "Updated Post", "content": "Updated content", "category_id": self.category.id}
        response = self.client.put(url, data, format="json")
        self.assertEqual(response.status_code, 200)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Updated Post")

    def test_delete_post(self):
        url = reverse("post-detail", args=[self.post.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)