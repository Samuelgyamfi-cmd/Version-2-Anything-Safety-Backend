from rest_framework.permissions import BasePermission

# ✅ Admin-only permission
class IsAdminOnly(BasePermission):
    """
    Allows access only to authenticated users who are superusers (Admins).
    Use this for staff management endpoints (create/delete staff, reset passwords).
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_superuser


# ✅ Staff or Admin permission
class IsStaffOrAdmin(BasePermission):
    """
    Allows access to authenticated users who are staff (is_staff=True).
    Admins (is_superuser=True) are also included since they are staff by default.
    Use this for endpoints like posts, policies, incidents, notifications.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_staff
