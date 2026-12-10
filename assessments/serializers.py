from rest_framework import serializers
from .models import RiskAssessment

class RiskAssessmentSerializer(serializers.ModelSerializer):
    assessor_name = serializers.CharField(source="assessor.username", read_only=True)
    approved_by_name = serializers.CharField(
        source="approved_by.username", read_only=True, default=None
    )
    initial_risk_score = serializers.IntegerField(read_only=True)
    initial_risk_level = serializers.CharField(read_only=True)
    residual_risk_score = serializers.IntegerField(read_only=True)
    residual_risk_level = serializers.CharField(read_only=True)
    is_review_overdue = serializers.BooleanField(read_only=True)

    class Meta:
        model = RiskAssessment
        fields = [
            "id",
            "title",
            "location",
            "task_or_activity",
            "hazard_description",
            "persons_at_risk",
            "likelihood",
            "severity",
            "initial_risk_score",
            "initial_risk_level",
            "control_measures",
            "residual_likelihood",
            "residual_severity",
            "residual_risk_score",
            "residual_risk_level",
            "status",
            "assessor",
            "assessor_name",
            "approved_by",
            "approved_by_name",
            "review_date",
            "is_review_overdue",
            "attachment",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "assessor",
            "approved_by",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        request = self.context.get("request")
        if request and hasattr(request, "user") and request.user.is_authenticated:
            validated_data["assessor"] = request.user
            if request.user.is_superuser and validated_data.get("status") == "Active":
                validated_data["approved_by"] = request.user
        return super().create(validated_data)
