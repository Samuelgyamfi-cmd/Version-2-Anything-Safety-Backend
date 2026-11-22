from rest_framework import serializers
from .models import Incident

class IncidentSerializer(serializers.ModelSerializer):
    reported_by_name = serializers.CharField(source="reported_by.username", read_only=True)

    class Meta:
        model = Incident
        fields = [
            "id",
            "title",
            "description",
            "category_type",
            "location",
            "severity",
            "immediate_action",
            "follow_up_action",
            "reported_by",
            "reported_by_name",
            "created_at",
            "attachment",   # ✅ new optional field
        ]
        read_only_fields = ["id", "created_at", "reported_by"]

    def create(self, validated_data):
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            validated_data["reported_by"] = request.user
        return super().create(validated_data)
