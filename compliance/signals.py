from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import AuditLog
from policies.models import Policy, PolicyAcknowledgment
from incidents.models import Incident, CorrectiveAction
from assessments.models import RiskAssessment

def _log_event(actor, action, module, obj_id, summary):
    AuditLog.objects.create(
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        actor_username=getattr(actor, "username", "system") or "system",
        action=action,
        module=module,
        object_id=str(obj_id),
        summary=summary,
    )

@receiver(post_save, sender=Policy)
def log_policy_save(sender, instance, created, **kwargs):
    _log_event(
        instance.author,
        "CREATED" if created else "UPDATED",
        "Policy",
        instance.id,
        f"Policy '{instance.title}' (v{instance.version}, status={instance.status})",
    )

@receiver(post_save, sender=PolicyAcknowledgment)
def log_policy_ack(sender, instance, created, **kwargs):
    if created:
        _log_event(
            instance.user,
            "ACKNOWLEDGED",
            "Policy",
            instance.policy_id,
            f"{instance.user.username} digitally signed '{instance.policy.title}' v{instance.version_signed}",
        )

@receiver(post_save, sender=Incident)
def log_incident_save(sender, instance, created, **kwargs):
    actor = instance.closed_by if instance.status == "Closed" and instance.closed_by else instance.reported_by
    _log_event(
        actor,
        "CREATED" if created else f"STATUS_{instance.status.upper()}",
        "Incident",
        instance.id,
        f"Incident '{instance.title}' (Severity={instance.severity}, Status={instance.status})",
    )

@receiver(post_save, sender=CorrectiveAction)
def log_capa_save(sender, instance, created, **kwargs):
    actor = instance.verified_by or instance.assigned_to
    _log_event(
        actor,
        "CAPA_CREATED" if created else f"CAPA_{instance.status.upper()}",
        "CAPA",
        instance.id,
        f"CAPA '{instance.action_title}' for Incident #{instance.incident_id} ({instance.status})",
    )

@receiver(post_save, sender=RiskAssessment)
def log_assessment_save(sender, instance, created, **kwargs):
    actor = instance.approved_by or instance.assessor
    _log_event(
        actor,
        "CREATED" if created else "UPDATED",
        "RiskAssessment",
        instance.id,
        f"Risk Assessment '{instance.title}' ({instance.initial_risk_level} -> {instance.residual_risk_level})",
    )

@receiver(post_delete, sender=Incident)
def log_incident_delete(sender, instance, **kwargs):
    _log_event(None, "DELETED", "Incident", instance.id, f"Incident '{instance.title}' deleted")
