from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class Incident(models.Model):
    SEVERITY_CHOICES = [
        ("Minor", "Minor"),
        ("Moderate", "Moderate"),
        ("Severe", "Severe"),
        ("Near-Miss", "Near-Miss"),
    ]

    STATUS_CHOICES = [
        ("Open", "Open"),
        ("Under Investigation", "Under Investigation"),
        ("CAPA Assigned", "CAPA Assigned"),
        ("Closed", "Closed"),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()

    category_type = models.CharField(max_length=100, default="General")
    location = models.CharField(max_length=255, default="Unknown")
    severity = models.CharField(
        max_length=50,
        choices=SEVERITY_CHOICES,
        default="Minor",
    )
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default="Open",
    )

    # NEBOSH / HSE Investigation & Statutory Fields
    is_riddor_reportable = models.BooleanField(
        default=False,
        help_text="Flag if incident requires statutory regulatory reporting",
    )
    lost_time_days = models.PositiveIntegerField(default=0)
    root_cause = models.TextField(blank=True, default="")
    witness_notes = models.TextField(blank=True, default="")

    immediate_action = models.TextField(default="None")
    follow_up_action = models.TextField(default="None")

    reported_by = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="incidents"
    )
    closed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="closed_incidents",
        blank=True,
        null=True,
    )
    closed_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # Optional file attachment
    attachment = models.FileField(
        upload_to="attachments/incidents/", blank=True, null=True
    )

    def __str__(self):
        return f"{self.title} [{self.status}]"

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Incidents"

class CorrectiveAction(models.Model):
    """
    NEBOSH / ISO 9001 Clause 10.2: Corrective and Preventive Action (CAPA)
    assigned to resolve root causes and prevent recurrence.
    """
    PRIORITY_CHOICES = [
        ("Low", "Low"),
        ("Medium", "Medium"),
        ("High", "High"),
        ("Critical", "Critical"),
    ]

    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("In Progress", "In Progress"),
        ("Completed", "Completed"),
        ("Verified", "Verified"),
    ]

    incident = models.ForeignKey(
        Incident, on_delete=models.CASCADE, related_name="capa_actions"
    )
    action_title = models.CharField(max_length=255)
    action_details = models.TextField(blank=True, default="")
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="assigned_capas",
        blank=True,
        null=True,
    )
    priority = models.CharField(
        max_length=20, choices=PRIORITY_CHOICES, default="Medium"
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="Pending"
    )
    due_date = models.DateField(blank=True, null=True)
    completion_notes = models.TextField(blank=True, default="")
    proof_attachment = models.FileField(
        upload_to="attachments/capa/", blank=True, null=True
    )
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="verified_capas",
        blank=True,
        null=True,
    )
    completed_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_overdue(self):
        if self.due_date and self.status not in ("Completed", "Verified"):
            return timezone.now().date() > self.due_date
        return False

    def __str__(self):
        return f"CAPA: {self.action_title} ({self.status})"

    class Meta:
        ordering = ["due_date", "-created_at"]

