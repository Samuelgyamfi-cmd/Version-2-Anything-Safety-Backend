from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenRefreshView
from core.views import (
    CustomTokenObtainPairView,
    list_staff_users,
    staff_detail,
    bulk_delete_staff,
)

urlpatterns = [
    path("admin/", admin.site.urls),

    # JWT authentication endpoints
    path("api/token/", CustomTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # Staff users endpoints (Superuser only)
    path("api/auth/staff/", list_staff_users, name="list_staff_users"),
    path("api/auth/staff/<int:pk>/", staff_detail, name="staff_detail"),
    path("api/auth/staff/bulk-delete/", bulk_delete_staff, name="bulk_delete_staff"),

    # Password reset endpoints from auth app
    path("api/auth/", include("auth.urls")),

    # Include app routers
    path("api/blog/", include("blog.urls")),
    path("api/incidents/", include("incidents.urls")),
    path("api/policies/", include("policies.urls")),
    path("api/notifications/", include("notifications.urls")),
    path("api/dashboard/", include("dashboard.urls")),
    path("api/assessments/", include("assessments.urls")),
    path("api/compliance/", include("compliance.urls")),
]

# Serve uploaded media attachments during development (DEBUG = True)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    # Fallback so existing files saved under /attachments/... before MEDIA_URL was set still open
    urlpatterns += static("/attachments/", document_root=settings.MEDIA_ROOT / "attachments")
