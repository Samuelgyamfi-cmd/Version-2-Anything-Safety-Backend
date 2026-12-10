from django.db.models import Q
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from .models import RiskAssessment
from .serializers import RiskAssessmentSerializer
from core.permissions import IsStaffOrAdmin, IsAdminOnly

class RiskAssessmentViewSet(viewsets.ModelViewSet):
    serializer_class = RiskAssessmentSerializer
    permission_classes = [IsStaffOrAdmin]

    def get_queryset(self):
        queryset = RiskAssessment.objects.select_related(
            "assessor", "approved_by"
        ).order_by("-created_at")

        search = self.request.query_params.get("search", "").strip()
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(location__icontains=search)
                | Q(hazard_description__icontains=search)
            )

        status_filter = self.request.query_params.get("status", "").strip()
        if status_filter:
            queryset = queryset.filter(status__iexact=status_filter)

        return queryset

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({"request": self.request})
        return context

    def perform_create(self, serializer):
        serializer.save(assessor=self.request.user)

    def perform_update(self, serializer):
        if (
            not self.request.user.is_superuser
            and serializer.instance.assessor != self.request.user
        ):
            raise PermissionDenied("You can only edit risk assessments you created.")
        serializer.save()

    def perform_destroy(self, instance):
        if not self.request.user.is_superuser:
            raise PermissionDenied("Only a Superuser Admin can delete risk assessments.")
        instance.delete()

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOnly])
    def approve(self, request, pk=None):
        assessment = self.get_object()
        assessment.status = "Active"
        assessment.approved_by = request.user
        assessment.save(update_fields=["status", "approved_by", "updated_at"])
        return Response(
            {
                "detail": "Risk assessment formally approved.",
                "assessment": self.get_serializer(assessment).data,
            },
            status=status.HTTP_200_OK,
        )
