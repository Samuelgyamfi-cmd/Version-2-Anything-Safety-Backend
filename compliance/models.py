import hashlib
import json
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class AuditLog(models.Model):
    """
    ISO 9001 Clause 7.5.3 & 9.2: Immutable, tamper-evident audit log
    with SHA-256 hash chaining across compliance events.
    """
    actor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="audit_logs",
        blank=True,
        null=True,
    )
    actor_username = models.CharField(max_length=150, default="system")
    action = models.CharField(max_length=50)
    module = models.CharField(max_length=50)
    object_id = models.CharField(max_length=50, blank=True, default="")
    summary = models.TextField()
    previous_hash = models.CharField(max_length=64, blank=True, default="0" * 64)
    record_hash = models.CharField(max_length=64, editable=False)
    timestamp = models.DateTimeField(default=timezone.now)

    def save(self, *args, **kwargs):
        if not self.pk:
            last_entry = AuditLog.objects.order_by("-id").first()
            self.previous_hash = last_entry.record_hash if last_entry else "0" * 64
            payload = json.dumps(
                {
                    "actor": self.actor_username,
                    "action": self.action,
                    "module": self.module,
                    "object_id": str(self.object_id),
                    "summary": self.summary,
                    "previous_hash": self.previous_hash,
                    "timestamp": self.timestamp.isoformat(),
                },
                sort_keys=True,
            )
            self.record_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.module}] {self.action} by {self.actor_username}"

    class Meta:
        ordering = ["-timestamp", "-id"]
