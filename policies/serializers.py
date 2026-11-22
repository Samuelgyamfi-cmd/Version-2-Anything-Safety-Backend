from rest_framework import serializers
from .models import Policy

class PolicySerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.username", read_only=True)

    class Meta:
        model = Policy
        fields = [
            "id",
            "title",
            "description",
            "author",
            "author_name",
            "created_at",
            "updated_at",
            "attachment",   # ✅ new optional field
        ]
        read_only_fields = ["id", "author", "created_at", "updated_at"]

    def create(self, validated_data):
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            validated_data["author"] = request.user
        return super().create(validated_data)
