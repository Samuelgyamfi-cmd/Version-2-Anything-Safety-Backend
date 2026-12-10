from django.db.models import Q
from django.contrib.auth import get_user_model
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from .models import Policy, PolicyAcknowledgment
from .serializers import PolicySerializer, PolicyAcknowledgmentSerializer
from core.permissions import IsStaffOrAdmin

User = get_user_model()

def _get_client_ip(request):
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")

class PolicyViewSet(viewsets.ModelViewSet):
    serializer_class = PolicySerializer
    permission_classes = [IsStaffOrAdmin]

    def get_queryset(self):
        queryset = Policy.objects.all().order_by("-created_at")

        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(document_code__icontains=search)
            )

        policy_status = self.request.query_params.get("status", "").strip()
        if policy_status:
            queryset = queryset.filter(status__iexact=policy_status)

        return queryset

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({"request": self.request})
        return context

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def perform_update(self, serializer):
        if (
            not self.request.user.is_superuser
            and serializer.instance.author != self.request.user
        ):
            raise PermissionDenied("You can only update your own policies.")
        serializer.save()

    def perform_destroy(self, instance):
        if (
            not self.request.user.is_superuser
            and instance.author != self.request.user
        ):
            raise PermissionDenied("You can only delete your own policies.")
        instance.delete()

    @action(detail=True, methods=["post"], permission_classes=[IsStaffOrAdmin])
    def acknowledge(self, request, pk=None):
        """
        ISO 9001 Clause 7.3: Record digital staff read-receipt for the current
        policy version along with timestamp and IP address.
        """
        policy = self.get_object()
        ack, created = PolicyAcknowledgment.objects.get_or_create(
            policy=policy,
            user=request.user,
            version_signed=policy.version,
            defaults={"ip_address": _get_client_ip(request)},
        )
        serializer = self.get_serializer(policy)
        return Response(
            {
                "detail": "Policy acknowledged and signed."
                if created
                else "You have already signed this version.",
                "acknowledged_at": ack.acknowledged_at,
                "policy": serializer.data,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    @action(detail=True, methods=["get"], permission_classes=[IsStaffOrAdmin])
    def compliance(self, request, pk=None):
        """
        ISO 9001 Clause 9.1: Returns signed read-receipts and list of pending
        staff members for audit review.
        """
        policy = self.get_object()
        signed_qs = policy.acknowledgments.filter(
            version_signed=policy.version
        ).select_related("user")
        signed_user_ids = set(signed_qs.values_list("user_id", flat=True))

        all_staff = (
            User.objects.filter(is_active=True)
            .filter(Q(is_staff=True) | Q(is_superuser=True))
            .distinct()
        )
        pending_staff = [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "full_name": f"{u.first_name} {u.last_name}".strip() or u.username,
            }
            for u in all_staff
            if u.id not in signed_user_ids
        ]

        return Response(
            {
                "policy_id": policy.id,
                "title": policy.title,
                "document_code": policy.document_code,
                "version": policy.version,
                "signed_count": signed_qs.count(),
                "total_staff": all_staff.count(),
                "signed_users": PolicyAcknowledgmentSerializer(signed_qs, many=True).data,
                "pending_users": pending_staff,
            },
            status=status.HTTP_200_OK,
        )
