from django.db.models import Q
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from .models import Incident, CorrectiveAction
from .serializers import IncidentSerializer, CorrectiveActionSerializer
from core.permissions import IsStaffOrAdmin, IsAdminOnly
from blog.models import Category
from notifications.models import Notification

DEFAULT_INCIDENT_CATEGORIES = [
    "Slip, Trip & Fall",
    "Fire & Emergency",
    "Electrical Hazard",
    "Chemical / Hazardous Spill",
    "Equipment & Machinery Failure",
    "PPE Non-Compliance",
    "Ergonomic / Manual Handling",
    "Vehicle / Transport Incident",
    "Near-Miss / Unsafe Condition",
    "General Safety",
]


@api_view(["GET"])
@permission_classes([IsStaffOrAdmin])
def incident_categories(request):
    db_names = list(Category.objects.values_list("name", flat=True))
    combined = list(dict.fromkeys(DEFAULT_INCIDENT_CATEGORIES + db_names))
    payload = [{"id": idx + 1, "name": name} for idx, name in enumerate(combined)]
    return Response(payload, status=status.HTTP_200_OK)


class IncidentViewSet(viewsets.ModelViewSet):
    serializer_class = IncidentSerializer
    permission_classes = [IsStaffOrAdmin]

    def get_queryset(self):
        queryset = Incident.objects.prefetch_related("capa_actions").order_by("-created_at")

        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(location__icontains=search)
                | Q(category_type__icontains=search)
            )

        severity = self.request.query_params.get("severity", "").strip()
        if severity:
            queryset = queryset.filter(severity__iexact=severity)

        incident_status = self.request.query_params.get("status", "").strip()
        if incident_status:
            queryset = queryset.filter(status__iexact=incident_status)

        riddor = self.request.query_params.get("riddor", "").strip().lower()
        if riddor == "true":
            queryset = queryset.filter(is_riddor_reportable=True)

        return queryset

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({"request": self.request})
        return context

    def perform_create(self, serializer):
        serializer.save(reported_by=self.request.user)

    def perform_update(self, serializer):
        if (
            not self.request.user.is_superuser
            and serializer.instance.reported_by != self.request.user
        ):
            raise PermissionDenied("You can only update your own incidents.")
        serializer.save()

    def perform_destroy(self, instance):
        if (
            not self.request.user.is_superuser
            and instance.reported_by != self.request.user
        ):
            raise PermissionDenied("You can only delete your own incidents.")
        instance.delete()

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOnly])
    def close(self, request, pk=None):
        """
        NEBOSH / HSE Closed-Loop Sign-Off:
        Prevents closing an incident while any linked CAPA task remains open.
        """
        incident = self.get_object()
        open_capas = incident.capa_actions.exclude(
            status__in=["Completed", "Verified"]
        ).count()
        if open_capas > 0:
            return Response(
                {
                    "detail": f"Cannot close incident: {open_capas} corrective action(s) are still pending completion."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        root_cause = request.data.get("root_cause")
        if root_cause:
            incident.root_cause = root_cause

        incident.status = "Closed"
        incident.closed_by = request.user
        incident.closed_at = timezone.now()
        incident.save()

        return Response(
            {
                "detail": "Incident investigation verified and closed.",
                "incident": self.get_serializer(incident).data,
            },
            status=status.HTTP_200_OK,
        )


class CorrectiveActionViewSet(viewsets.ModelViewSet):
    serializer_class = CorrectiveActionSerializer
    permission_classes = [IsStaffOrAdmin]

    def get_queryset(self):
        queryset = CorrectiveAction.objects.select_related(
            "incident", "assigned_to", "verified_by"
        ).order_by("due_date", "-created_at")

        incident_id = self.request.query_params.get("incident")
        if incident_id:
            queryset = queryset.filter(incident_id=incident_id)

        capa_status = self.request.query_params.get("status", "").strip()
        if capa_status:
            queryset = queryset.filter(status__iexact=capa_status)

        return queryset

    def perform_create(self, serializer):
        capa = serializer.save()

        # Automatically advance incident status from Open -> CAPA Assigned
        incident = capa.incident
        if incident.status == "Open":
            incident.status = "CAPA Assigned"
            incident.save(update_fields=["status"])

        # Notify the assigned staff member immediately
        if capa.assigned_to:
            due_str = f" (Due: {capa.due_date})" if capa.due_date else ""
            Notification.objects.create(
                user=capa.assigned_to,
                type="Incident",
                message=f"CAPA Assigned: '{capa.action_title}' for incident '{incident.title}'{due_str}",
                related_object_id=incident.id,
                related_object_type="incident",
            )

    def perform_update(self, serializer):
        new_status = serializer.validated_data.get("status", serializer.instance.status)
        extra_kwargs = {}

        if new_status == "Completed" and not serializer.instance.completed_at:
            extra_kwargs["completed_at"] = timezone.now()
        elif new_status == "Verified":
            if not self.request.user.is_superuser:
                raise PermissionDenied("Only a Superuser Admin can verify completed CAPAs.")
            extra_kwargs["verified_by"] = self.request.user
            if not serializer.instance.completed_at:
                extra_kwargs["completed_at"] = timezone.now()

        serializer.save(**extra_kwargs)
