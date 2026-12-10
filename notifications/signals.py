from django.db.models import Q
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

from .models import Notification
from incidents.models import Incident
from policies.models import Policy
from blog.models import Post

User = get_user_model()


def _notify_all_staff(message, notification_type, related_id, related_type):
    recipients = User.objects.filter(is_active=True).filter(
        Q(is_staff=True) | Q(is_superuser=True)
    ).distinct()

    notifications = [
        Notification(
            user=recipient,
            message=message,
            type=notification_type,
            related_object_id=related_id,
            related_object_type=related_type,
        )
        for recipient in recipients
    ]
    if notifications:
        Notification.objects.bulk_create(notifications)


@receiver(post_save, sender=Incident)
def create_incident_notification(sender, instance, created, **kwargs):
    if created:
        severity = getattr(instance, "severity", "")
        location = getattr(instance, "location", "")
        details = f" ({severity}" + (f" at {location})" if location else ")") if severity else ""
        _notify_all_staff(
            message=f"New incident reported: {instance.title}{details}",
            notification_type="Incident",
            related_id=instance.id,
            related_type="incident",
        )


@receiver(post_save, sender=Policy)
def create_policy_notification(sender, instance, created, **kwargs):
    if created:
        _notify_all_staff(
            message=f"New safety policy published: {instance.title}",
            notification_type="Policy",
            related_id=instance.id,
            related_type="policy",
        )


@receiver(post_save, sender=Post)
def create_post_notification(sender, instance, created, **kwargs):
    if created:
        _notify_all_staff(
            message=f"New safety blog post published: {instance.title}",
            notification_type="Post",
            related_id=instance.id,
            related_type="post",
        )


