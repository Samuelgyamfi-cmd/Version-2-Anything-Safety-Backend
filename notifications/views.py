from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Notification
from .serializers import NotificationSerializer
from core.permissions import IsStaffOrAdmin, IsAdminOnly
from django.contrib.auth import get_user_model

User = get_user_model()

class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsStaffOrAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:  # Admin sees all
            return Notification.objects.all().order_by("-created_at")
        return Notification.objects.filter(user=user).order_by("-created_at")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({"request": self.request})
        return context

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    # ✅ Custom action: mark notification as read/unread
    @action(detail=True, methods=["post"], permission_classes=[IsStaffOrAdmin])
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({"status": "marked as read"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], permission_classes=[IsStaffOrAdmin])
    def mark_unread(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = False
        notification.save()
        return Response({"status": "marked as unread"}, status=status.HTTP_200_OK)

    # ✅ Custom action: broadcast notification (Admin only)
    @action(detail=False, methods=["post"], permission_classes=[IsAdminOnly])
    def broadcast(self, request):
        message = request.data.get("message")
        type = request.data.get("type", "System")
        attachment = request.data.get("attachment", None)

        if not message:
            return Response({"error": "Message is required"}, status=status.HTTP_400_BAD_REQUEST)

        staff_users = User.objects.filter(is_staff=True)
        for staff in staff_users:
            Notification.objects.create(
                user=staff,
                message=message,
                type=type,
                attachment=attachment if attachment else None,
            )

        return Response({"status": "broadcast sent"}, status=status.HTTP_201_CREATED)
