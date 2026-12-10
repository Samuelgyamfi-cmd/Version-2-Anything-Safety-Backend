from rest_framework import serializers
from .models import Incident, CorrectiveAction

class CorrectiveActionSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(
        source="assigned_to.username", read_only=True, default=None
    )
    assigned_to_email = serializers.EmailField(
        source="assigned_to.email", read_only=True, default=None
    )
    verified_by_name = serializers.CharField(
        source="verified_by.username", read_only=True, default=None
    )
    incident_title = serializers.CharField(
        source="incident.title", read_only=True
    )
    is_overdue = serializers.BooleanField(read_only=True)

    class Meta:
        model = CorrectiveAction
        fields = [
            "id",
            "incident",
            "incident_title",
            "action_title",
            "action_details",
            "assigned_to",
            "assigned_to_name",
            "assigned_to_email",
            "priority",
            "status",
            "due_date",
            "is_overdue",
            "completion_notes",
            "proof_attachment",
            "verified_by",
            "verified_by_name",
            "completed_at",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "verified_by",
            "completed_at",
            "created_at",
            "is_overdue",
        ]

class IncidentSerializer(serializers.ModelSerializer):
    reported_by_name = serializers.CharField(
        source="reported_by.username", read_only=True
    )
    closed_by_name = serializers.CharField(
        source="closed_by.username", read_only=True, default=None
    )
    capa_actions = CorrectiveActionSerializer(many=True, read_only=True)
    open_capa_count = serializers.SerializerMethodField()

    class Meta:
        model = Incident
        fields = [
            "id",
            "title",
            "description",
            "category_type",
            "location",
            "severity",
            "status",
            "is_riddor_reportable",
            "lost_time_days",
            "root_cause",
            "witness_notes",
            "immediate_action",
            "follow_up_action",
            "reported_by",
            "reported_by_name",
            "closed_by",
            "closed_by_name",
            "closed_at",
            "created_at",
            "attachment",
            "capa_actions",
            "open_capa_count",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "reported_by",
            "closed_by",
            "closed_at",
        ]

    def get_open_capa_count(self, obj):
        return obj.capa_actions.exclude(status__in=["Completed", "Verified"]).count()

    def create(self, validated_data):
        request = self.context.get("request")
        if request and hasattr(request, "user") and request.user.is_authenticated:
            validated_data["reported_by"] = request.user
        return super().create(validated_data)

