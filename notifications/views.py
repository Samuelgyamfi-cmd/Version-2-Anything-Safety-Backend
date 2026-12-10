from django.db.models import Q
from django.contrib.auth import get_user_model
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Notification
from .serializers import NotificationSerializer
from core.permissions import IsStaffOrAdmin, IsAdminOnly

User = get_user_model()


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsStaffOrAdmin]

    def get_queryset(self):
        # Every user (including superusers) views their own inbox copy
        # so 1 broadcast alert displays once instead of once per recipient
        return Notification.objects.filter(user=self.request.user).order_by("-created_at")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({"request": self.request})
        return context

    def perform_create(self, serializer):
        """
        When a Safety Alert is published via POST /api/notifications/,
        deliver it to all active staff and admin users so everyone sees it.
        """
        validated_data = dict(serializer.validated_data)
        validated_data.pop("user", None)

        recipients = User.objects.filter(is_active=True).filter(
            Q(is_staff=True) | Q(is_superuser=True)
        ).distinct()

        created_for_sender = None
        for recipient in recipients:
            note = Notification.objects.create(user=recipient, **validated_data)
            if recipient.id == self.request.user.id:
                created_for_sender = note

        # Ensure serializer.instance is set for DRF's 201 response payload
        serializer.instance = created_for_sender or Notification.objects.create(
            user=self.request.user, **validated_data
        )

    # Mark a single notification as read
    @action(detail=True, methods=["post"], permission_classes=[IsStaffOrAdmin])
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({"status": "marked as read"}, status=status.HTTP_200_OK)

    # Mark a single notification as unread
    @action(detail=True, methods=["post"], permission_classes=[IsStaffOrAdmin])
    def mark_unread(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = False
        notification.save()
        return Response({"status": "marked as unread"}, status=status.HTTP_200_OK)

    # Mark all unread notifications for the current user as read
    @action(
        detail=False,
        methods=["post"],
        url_path="mark-all-read",
        permission_classes=[IsStaffOrAdmin],
    )
    def mark_all_read(self, request):
        updated_count = self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response(
            {"status": "all marked as read", "updated": updated_count},
            status=status.HTTP_200_OK,
        )

    # Broadcast notification (Admin only)
    @action(detail=False, methods=["post"], permission_classes=[IsAdminOnly])
    def broadcast(self, request):
        message = request.data.get("message")
        alert_type = (request.data.get("type") or "System").strip().capitalize()
        attachment = request.data.get("attachment", None)

        if not message:
            return Response(
                {"error": "Message is required"}, status=status.HTTP_400_BAD_REQUEST
            )

        staff_users = User.objects.filter(is_active=True).filter(
            Q(is_staff=True) | Q(is_superuser=True)
        ).distinct()
        for staff in staff_users:
            Notification.objects.create(
                user=staff,
                message=message,
                type=alert_type,
                attachment=attachment if attachment else None,
            )

        return Response({"status": "broadcast sent"}, status=status.HTTP_201_CREATED)
