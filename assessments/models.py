from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

User = get_user_model()

def calculate_risk_level(score):
    if score >= 15:
        return "Critical"
    elif score >= 10:
        return "High"
    elif score >= 5:
        return "Medium"
    return "Low"

class RiskAssessment(models.Model):
    STATUS_CHOICES = [
        ("Draft", "Draft"),
        ("Active", "Active"),
        ("Review Due", "Review Due"),
        ("Archived", "Archived"),
    ]

    # Step 1: Identify Hazards
    title = models.CharField(max_length=200)
    location = models.CharField(max_length=255)
    task_or_activity = models.CharField(max_length=255, blank=True, default="")
    hazard_description = models.TextField()

    # Step 2: Decide Who Might Be Harmed & How
    persons_at_risk = models.CharField(
        max_length=255,
        default="All Operational Staff & Visitors",
    )

    # Step 3A: Initial Risk Evaluation (5x5 Matrix)
    likelihood = models.PositiveSmallIntegerField(
        default=3, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    severity = models.PositiveSmallIntegerField(
        default=3, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )

    # Step 3B: Control Measures & Residual Risk
    control_measures = models.TextField()
    residual_likelihood = models.PositiveSmallIntegerField(
        default=1, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    residual_severity = models.PositiveSmallIntegerField(
        default=2, validators=[MinValueValidator(1), MaxValueValidator(5)]
    )

    # Step 4 & 5: Governance, Sign-Off & Review
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="Active"
    )
    assessor = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="created_assessments"
    )
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="approved_assessments",
        blank=True,
        null=True,
    )
    review_date = models.DateField(blank=True, null=True)
    attachment = models.FileField(
        upload_to="attachments/assessments/", blank=True, null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def initial_risk_score(self):
        return self.likelihood * self.severity

    @property
    def initial_risk_level(self):
        return calculate_risk_level(self.initial_risk_score)

    @property
    def residual_risk_score(self):
        return self.residual_likelihood * self.residual_severity

    @property
    def residual_risk_level(self):
        return calculate_risk_level(self.residual_risk_score)

    @property
    def is_review_overdue(self):
        if self.review_date and self.status == "Active":
            return timezone.now().date() > self.review_date
        return False

    def __str__(self):
        return f"{self.title} ({self.initial_risk_level} -> {self.residual_risk_level})"

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Risk Assessments"
