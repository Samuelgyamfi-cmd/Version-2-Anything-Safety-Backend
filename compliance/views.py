import csv
from django.http import HttpResponse
from rest_framework import viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import serializers

from .models import AuditLog
from core.permissions import IsAdminOnly, IsStaffOrAdmin
from policies.models import Policy
from incidents.models import Incident, CorrectiveAction
from assessments.models import RiskAssessment

class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor_username",
            "action",
            "module",
            "object_id",
            "summary",
            "record_hash",
            "timestamp",
        ]

class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAdminOnly]

@api_view(["GET"])
@permission_classes([IsStaffOrAdmin])
def compliance_summary(request):
    total_policies = Policy.objects.filter(status="Approved").count()
    open_incidents = Incident.objects.exclude(status="Closed").count()
    riddor_count = Incident.objects.filter(is_riddor_reportable=True).count()
    open_capas = CorrectiveAction.objects.exclude(status__in=["Completed", "Verified"]).count()
    overdue_capas = sum(
        1 for c in CorrectiveAction.objects.exclude(status__in=["Completed", "Verified"]) if c.is_overdue
    )
    active_assessments = RiskAssessment.objects.filter(status="Active").count()
    high_critical_risks = sum(
        1 for a in RiskAssessment.objects.filter(status="Active")
        if a.residual_risk_level in ("High", "Critical")
    )

    return Response({
        "approved_policies": total_policies,
        "open_incidents": open_incidents,
        "riddor_reportable_incidents": riddor_count,
        "open_capas": open_capas,
        "overdue_capas": overdue_capas,
        "active_risk_assessments": active_assessments,
        "high_or_critical_residual_risks": high_critical_risks,
    })

@api_view(["GET"])
@permission_classes([IsAdminOnly])
def export_audit_csv(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="iso_hse_audit_trail.csv"'

    writer = csv.writer(response)
    writer.writerow(["ID", "Timestamp", "Actor", "Module", "Action", "Object ID", "Summary", "SHA256 Hash"])

    for log in AuditLog.objects.all()[:500]:
        writer.writerow([
            log.id,
            log.timestamp.isoformat(),
            log.actor_username,
            log.module,
            log.action,
            log.object_id,
            log.summary,
            log.record_hash,
        ])
    return response
