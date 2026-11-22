from rest_framework import viewsets
from .models import Incident
from .serializers import IncidentSerializer
from core.permissions import IsStaffOrAdmin

class IncidentViewSet(viewsets.ModelViewSet):
    serializer_class = IncidentSerializer
    permission_classes = [IsStaffOrAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:  # Admin sees all incidents
            return Incident.objects.all().order_by("-created_at")
        return Incident.objects.filter(reported_by=user).order_by("-created_at")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({"request": self.request})
        return context

    def perform_create(self, serializer):
        serializer.save(reported_by=self.request.user)

    def perform_update(self, serializer):
        # ✅ Staff can only update their own incidents
        if not self.request.user.is_superuser and serializer.instance.reported_by != self.request.user:
            raise PermissionError("You can only update your own incidents.")
        serializer.save()

    def perform_destroy(self, instance):
        # ✅ Staff can only delete their own incidents
        if not self.request.user.is_superuser and instance.reported_by != self.request.user:
            raise PermissionError("You can only delete your own incidents.")
        instance.delete()
