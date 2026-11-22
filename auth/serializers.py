from django.contrib.auth.models import User
from rest_framework import serializers
from .models import PasswordResetCode
import random

class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        try:
            user = User.objects.get(email=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("No user with this email found.")
        return value

    def create_code(self, user):
        code = str(random.randint(100000, 999999))  # 6-digit code
        PasswordResetCode.objects.create(user=user, code=code)
        return code


class PasswordResetConfirmSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=6)
    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, data):
        if data["new_password"] != data["confirm_password"]:
            raise serializers.ValidationError("Passwords do not match.")
        if len(data["new_password"]) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters.")
        return data

    def save(self):
        user = User.objects.get(email=self.validated_data["email"])
        reset_code = PasswordResetCode.objects.filter(
            user=user, code=self.validated_data["code"], is_used=False
        ).first()
        if not reset_code:
            raise serializers.ValidationError("Invalid or expired code.")

        user.set_password(self.validated_data["new_password"])
        user.save()
        reset_code.is_used = True
        reset_code.save()
        return user