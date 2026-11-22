# blog/management/commands/seed_data.py
from django.core.management.base import BaseCommand
from blog.models import Incident, Policy, Notification

class Command(BaseCommand):
    help = "Seed the database with sample incidents, policies, and notifications"

    def handle(self, *args, **kwargs):
        # Clear old data
        Incident.objects.all().delete()
        Policy.objects.all().delete()
        Notification.objects.all().delete()

        # Seed Incidents
        Incident.objects.create(
            title="Equipment Failure",
            description="Excavator malfunctioned during operation.",
            reported_by="John Doe"
        )
        Incident.objects.create(
            title="Minor Injury",
            description="Worker sustained a cut while handling tools.",
            reported_by="Jane Smith"
        )

        # Seed Policies
        Policy.objects.create(
            name="Safety Gear Policy",
            content="All workers must wear helmets and gloves at all times."
        )
        Policy.objects.create(
            name="Emergency Response Policy",
            content="In case of accidents, report immediately to the supervisor."
        )

        # Seed Notifications
        Notification.objects.create(message="Weekly safety meeting scheduled.")
        Notification.objects.create(message="New policy update available.")

        self.stdout.write(self.style.SUCCESS("✅ Seed data created successfully!"))