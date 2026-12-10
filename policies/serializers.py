from django.db.models import Q
from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Policy, PolicyAcknowledgment

User = get_user_model()

class PolicyAcknowledgmentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = PolicyAcknowledgment
        fields = [
            "id",
            "user",
            "username",
            "email",
            "full_name",
            "version_signed",
            "acknowledged_at",
            "ip_address",
        ]
        read_only_fields = fields

    def get_full_name(self, obj):
        name = f"{obj.user.first_name} {obj.user.last_name}".strip()
        return name or obj.user.username

class PolicySerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.username", read_only=True)
    approved_by_name = serializers.CharField(
        source="approved_by.username", read_only=True, default=None
    )
    is_review_overdue = serializers.BooleanField(read_only=True)
    user_acknowledged = serializers.SerializerMethodField()
    user_acknowledged_at = serializers.SerializerMethodField()
    acknowledgment_count = serializers.SerializerMethodField()
    total_staff_count = serializers.SerializerMethodField()
    compliance_percentage = serializers.SerializerMethodField()

    class Meta:
        model = Policy
        fields = [
            "id",
            "title",
            "document_code",
            "version",
            "status",
            "description",
            "author",
            "author_name",
            "approved_by",
            "approved_by_name",
            "effective_date",
            "next_review_date",
            "is_review_overdue",
            "created_at",
            "updated_at",
            "attachment",
            "user_acknowledged",
            "user_acknowledged_at",
            "acknowledgment_count",
            "total_staff_count",
            "compliance_percentage",
        ]
        read_only_fields = [
            "id",
            "author",
            "approved_by",
            "created_at",
            "updated_at",
            "is_review_overdue",
        ]

    def _get_user_ack(self, obj):
        request = self.context.get("request")
        if request and getattr(request, "user", None) and request.user.is_authenticated:
            return obj.acknowledgments.filter(
                user=request.user, version_signed=obj.version
            ).first()
        return None

    def get_user_acknowledged(self, obj):
        return self._get_user_ack(obj) is not None

    def get_user_acknowledged_at(self, obj):
        ack = self._get_user_ack(obj)
        return ack.acknowledged_at if ack else None

    def get_acknowledgment_count(self, obj):
        return obj.acknowledgments.filter(version_signed=obj.version).count()

    def get_total_staff_count(self, obj):
        return (
            User.objects.filter(is_active=True)
            .filter(Q(is_staff=True) | Q(is_superuser=True))
            .distinct()
            .count()
        )

    def get_compliance_percentage(self, obj):
        total = self.get_total_staff_count(obj)
        if total == 0:
            return 100
        signed = self.get_acknowledgment_count(obj)
        return round((signed / total) * 100, 1)

    def create(self, validated_data):
        request = self.context.get("request")
        if request and hasattr(request, "user") and request.user.is_authenticated:
            validated_data["author"] = request.user
            if validated_data.get("status", "Approved") == "Approved":
                validated_data["approved_by"] = request.user
        return super().create(validated_data)

    def update(self, instance, validated_data):
        request = self.context.get("request")
        new_status = validated_data.get("status", instance.status)
        if (
            new_status == "Approved"
            and request
            and hasattr(request, "user")
            and request.user.is_authenticated
        ):
            validated_data["approved_by"] = request.user
        return super().update(instance, validated_data)

