from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Category, Post
from .serializers import CategorySerializer, PostSerializer
from core.permissions import IsStaffOrAdmin, IsAdminOnly

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().order_by("-created_at")
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOnly]  # ✅ Only Admins manage categories
    pagination_class = None  # returns plain array


class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer
    permission_classes = [IsStaffOrAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:  # Admin sees all posts
            return Post.objects.all().order_by("-published_date")
        return Post.objects.filter(author=user).order_by("-published_date")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({"request": self.request})
        return context

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def perform_update(self, serializer):
        # ✅ Staff can only update their own posts
        if not self.request.user.is_superuser and serializer.instance.author != self.request.user:
            raise PermissionError("You can only update your own posts.")
        serializer.save()

    def perform_destroy(self, instance):
        # ✅ Staff can only delete their own posts
        if not self.request.user.is_superuser and instance.author != self.request.user:
            raise PermissionError("You can only delete your own posts.")
        instance.delete()
