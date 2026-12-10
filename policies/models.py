from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class Policy(models.Model):
    STATUS_CHOICES = [
        ("Draft", "Draft"),
        ("Approved", "Approved"),
        ("Under Review", "Under Review"),
        ("Archived", "Archived"),
    ]

    title = models.CharField(max_length=200)
    document_code = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="ISO/HSE Document Reference Code (e.g., POL-HSE-001)",
    )
    version = models.CharField(max_length=20, default="1.0")
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Approved",
    )
    description = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="policies")
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="approved_policies",
        blank=True,
        null=True,
    )
    effective_date = models.DateField(default=timezone.now)
    next_review_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Optional file attachment
    attachment = models.FileField(upload_to="attachments/policies/", blank=True, null=True)

    @property
    def is_review_overdue(self):
        if self.next_review_date and self.status == "Approved":
            return timezone.now().date() > self.next_review_date
        return False

    def __str__(self):
        return f"{self.title} (v{self.version})"

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Policies"

class PolicyAcknowledgment(models.Model):
    """
    ISO 9001 Clause 7.3 & 7.5: Tamper-evident record proving a staff member
    has read and understood a specific version of a safety policy.
    """
    policy = models.ForeignKey(
        Policy, on_delete=models.CASCADE, related_name="acknowledgments"
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="policy_acknowledgments"
    )
    version_signed = models.CharField(max_length=20)
    acknowledged_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)

    class Meta:
        ordering = ["-acknowledged_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["policy", "user", "version_signed"],
                name="unique_policy_version_acknowledgment",
            )
        ]

    def __str__(self):
        return f"{self.user.username} acknowledged {self.policy.title} v{self.version_signed}"
