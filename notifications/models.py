from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Notification(models.Model):
    TYPE_CHOICES = [
        ("Post", "Post"),
        ("Policy", "Policy"),
        ("Incident", "Incident"),
        ("System", "System"),
        ("General", "General"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    message = models.TextField()
    type = models.CharField(max_length=50, choices=TYPE_CHOICES, default="General")

    # ✅ Optional file attachment
    attachment = models.FileField(upload_to="attachments/notifications/", blank=True, null=True)

    # ✅ Link to related object (post, policy, incident, etc.)
    related_object_id = models.PositiveIntegerField(blank=True, null=True)
    related_object_type = models.CharField(max_length=50, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.type}: {self.message[:50]}"

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Notifications"
