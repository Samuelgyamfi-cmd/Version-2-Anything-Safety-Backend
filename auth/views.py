from django.core.mail import send_mail
from django.contrib.auth import get_user_model
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsAdminOnly
from core.serializers import CustomTokenObtainPairSerializer, StaffUserSerializer
from core.views import CustomTokenObtainPairView
from .serializers import PasswordResetRequestSerializer, PasswordResetConfirmSerializer

User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("-date_joined")
    serializer_class = StaffUserSerializer
    permission_classes = [IsAdminOnly]


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = User.objects.get(email=email)
        code = serializer.create_code(user)

        # Send code via email
        send_mail(
            subject="Your Password Reset Code",
            message=f"Use this code to reset your password: {code}",
            from_email="noreply@anythingsafety.com",
            recipient_list=[email],
            fail_silently=False,
        )
        return Response({"detail": "Reset code sent to email."}, status=status.HTTP_200_OK)


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"detail": "Password reset successful."}, status=status.HTTP_200_OK)
