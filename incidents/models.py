from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Incident(models.Model):
    SEVERITY_CHOICES = [
        ("Minor", "Minor"),
        ("Moderate", "Moderate"),
        ("Severe", "Severe"),
        ("Near-Miss", "Near-Miss"),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()

    category_type = models.CharField(max_length=100, default="General")
    location = models.CharField(max_length=255, default="Unknown")
    severity = models.CharField(
        max_length=50,
        choices=SEVERITY_CHOICES,
        default="Minor"
    )
    immediate_action = models.TextField(default="None")
    follow_up_action = models.TextField(default="None")

    reported_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="incidents")
    created_at = models.DateTimeField(auto_now_add=True)

    # ✅ Optional file attachment
    attachment = models.FileField(upload_to="attachments/incidents/", blank=True, null=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Incidents"
