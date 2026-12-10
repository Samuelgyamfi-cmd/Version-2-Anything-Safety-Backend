from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework import serializers
from django.contrib.auth import get_user_model
import re

User = get_user_model()


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        data["email"] = self.user.email
        data["username"] = self.user.username
        data["is_staff"] = self.user.is_staff
        data["is_superuser"] = self.user.is_superuser
        return data


def validate_password_strength(password):
    regex = r'^(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*()_+{}[\]:;<>,.?~\\/-]).{8,}$'
    return re.match(regex, password)


class StaffUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, required=False, allow_blank=True
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "password",
            "is_staff",
            "is_superuser",
        ]
        extra_kwargs = {
            "is_superuser": {"write_only": True},
        }

    def validate_email(self, value):
        # Allow same email when updating current instance
        if self.instance:
            if User.objects.exclude(pk=self.instance.pk).filter(email=value).exists():
                raise serializers.ValidationError("Email already exists")
        else:
            if User.objects.filter(email=value).exists():
                raise serializers.ValidationError("Email already exists")
        return value

    def validate_password(self, value):
        # Password is required on create, optional on update
        if not self.instance and not value:
            raise serializers.ValidationError("Password is required.")
        if value and not validate_password_strength(value):
            raise serializers.ValidationError(
                "Password must be at least 8 characters, include a capital letter, number, and special character."
            )
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        validated_data.setdefault("is_staff", True)

        if "username" not in validated_data or not validated_data["username"]:
            base_username = validated_data["email"].split("@")[0]
            username = base_username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1
            validated_data["username"] = username

        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        return {
            "id": rep["id"],
            "email": rep["email"],
            "first_name": rep.get("first_name", ""),
            "last_name": rep.get("last_name", ""),
            "is_staff": instance.is_staff,
            "is_superuser": instance.is_superuser,
            "role": "Admin" if instance.is_superuser else "Staff",
        }
