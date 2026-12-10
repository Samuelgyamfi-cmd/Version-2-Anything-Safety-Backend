from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Notification
        fields = [
            "id",
            "user",
            "user_name",
            "message",
            "type",
            "attachment",
            "related_object_id",
            "related_object_type",
            "created_at",
            "is_read",
        ]
        read_only_fields = ["id", "created_at", "user"]

    def to_internal_value(self, data):
        # Make a mutable copy so we can normalize lowercase 'type' values
        # (e.g., "incident" -> "Incident") sent by the React Safety Alert form
        mutable_data = data.copy() if hasattr(data, "copy") else dict(data)
        if "type" in mutable_data and isinstance(mutable_data["type"], str):
            mutable_data["type"] = mutable_data["type"].strip().capitalize()
        return super().to_internal_value(mutable_data)

    def create(self, validated_data):
        request = self.context.get("request")
        if request and hasattr(request, "user") and request.user.is_authenticated:
            validated_data["user"] = request.user
        return super().create(validated_data)

