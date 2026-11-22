from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import CustomTokenObtainPairSerializer, StaffUserSerializer
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from .permissions import IsAdminOnly, IsStaffOrAdmin  # ✅ new custom permissions

User = get_user_model()

# ✅ JWT view
class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


# ✅ Staff list + create
@api_view(["GET", "POST"])
@permission_classes([IsAdminOnly])  # only Admins can manage staff
def list_staff_users(request):
    if request.method == "GET":
        query = request.GET.get("search", "")
        staff_users = User.objects.filter(is_staff=True)

        # ✅ Expanded search: email, first_name, last_name
        if query:
            staff_users = staff_users.filter(
                Q(email__icontains=query) |
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query)
            )

        # ✅ Pagination with flexible page size
        paginator = PageNumberPagination()
        paginator.page_size = 10
        paginator.page_size_query_param = "page_size"
        paginator.max_page_size = 100

        result_page = paginator.paginate_queryset(staff_users, request)
        serializer = StaffUserSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)

    elif request.method == "POST":
        serializer = StaffUserSerializer(data=request.data, context={"created": True})
        if serializer.is_valid():
            user = serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ✅ Staff retrieve, update, delete
@api_view(["GET", "PUT", "DELETE"])
@permission_classes([IsAdminOnly])  # only Admins can manage staff accounts
def staff_detail(request, pk):
    try:
        user = User.objects.get(pk=pk, is_staff=True)
    except User.DoesNotExist:
        return Response({"error": "Staff user not found"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == "GET":
        serializer = StaffUserSerializer(user)
        return Response(serializer.data)

    elif request.method == "PUT":
        serializer = StaffUserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == "DELETE":
        user.delete()
        return Response({"message": "Staff user deleted successfully"}, status=status.HTTP_204_NO_CONTENT)


# ✅ Bulk delete staff
@api_view(["POST"])
@permission_classes([IsAdminOnly])  # only Admins can bulk delete
def bulk_delete_staff(request):
    ids = request.data.get("ids", [])
    if not ids:
        return Response({"error": "No staff IDs provided"}, status=status.HTTP_400_BAD_REQUEST)

    users = User.objects.filter(id__in=ids, is_staff=True)
    count = users.count()
    users.delete()
    return Response({"message": f"{count} staff users deleted successfully"}, status=status.HTTP_200_OK)
