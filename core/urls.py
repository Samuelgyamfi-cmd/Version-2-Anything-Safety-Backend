from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from core.views import CustomTokenObtainPairView, list_staff_users, staff_detail

urlpatterns = [
    path("admin/", admin.site.urls),

    # ✅ JWT authentication endpoints
    path("api/token/", CustomTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # ✅ Staff users endpoints
    path("api/auth/staff/", list_staff_users, name="list_staff_users"),
    path("api/auth/staff/<int:pk>/", staff_detail, name="staff_detail"),

    # ✅ Include app routers
    path("api/blog/", include("blog.urls")),
    path("api/incidents/", include("incidents.urls")),
    path("api/policies/", include("policies.urls")),
    path("api/notifications/", include("notifications.urls")),
    path("api/dashboard/", include("dashboard.urls")),
]
