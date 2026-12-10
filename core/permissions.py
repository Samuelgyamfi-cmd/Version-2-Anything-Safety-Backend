from rest_framework.permissions import BasePermission


class IsAdminOnly(BasePermission):
    """
    Allows access only to authenticated users who are superusers (Admins).
    Use this for staff management endpoints (create/delete staff, reset passwords).
    """
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_superuser
        )


class IsStaffOrAdmin(BasePermission):
    """
    Allows access to authenticated users who are staff (is_staff=True) or superusers.
    Use this for endpoints like posts, policies, incidents, notifications.
    """
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.is_staff or request.user.is_superuser)
        )
