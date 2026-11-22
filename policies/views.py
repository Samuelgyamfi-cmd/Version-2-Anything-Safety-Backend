from rest_framework import viewsets
from .models import Policy
from .serializers import PolicySerializer
from core.permissions import IsStaffOrAdmin

class PolicyViewSet(viewsets.ModelViewSet):
    serializer_class = PolicySerializer
    permission_classes = [IsStaffOrAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:  # Admin sees all policies
            return Policy.objects.all().order_by("-created_at")
        return Policy.objects.filter(author=user).order_by("-created_at")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({"request": self.request})
        return context

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def perform_update(self, serializer):
        # ✅ Staff can only update their own policies
        if not self.request.user.is_superuser and serializer.instance.author != self.request.user:
            raise PermissionError("You can only update your own policies.")
        serializer.save()

    def perform_destroy(self, instance):
        # ✅ Staff can only delete their own policies
        if not self.request.user.is_superuser and instance.author != self.request.user:
            raise PermissionError("You can only delete your own policies.")
        instance.delete()
